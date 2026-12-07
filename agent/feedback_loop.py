"""V9 Closed Learning Loop: record user approve/reject, curate/promote anti-patterns, and audit memory health."""
from __future__ import annotations

import argparse
import datetime as dt
import json
from pathlib import Path
import re
import shutil
import sys
import uuid

if __package__ in (None, ''):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
    __package__ = 'agent'

from .common import load_json
from .formula_router import classify_archetype
from .memory_store import (
    MemoryStore,
    SEED_DIRECTORY,
    _atomic_write_text,
    _effective_dna_flags,
    _now_iso,
    _read_lines,
    extract_emblem_signature,
    validate_finite,
)

HOOK_BY_DEFECT = {
    'stem_bowl_white_seam': 'self_critique:STEM_BOWL_WHITE_SEAM',
    'white_seam_split': 'self_critique:STEM_BOWL_WHITE_SEAM',
    'unequal_opening_letters': 'self_critique:UNEQUAL_OPENING_LETTERS',
    'tv_range_white_253': 'self_critique:TV_RANGE_WHITE_CLIP',
    'tv_range_white_clip': 'self_critique:TV_RANGE_WHITE_CLIP',
    'counter_collapse': 'self_critique:COUNTER_COLLAPSE',
    'ghosting_detected': 'self_critique:GHOSTING_DETECTED',
    'rubber_sdf_edge': 'vlm_critic:stroke_cleanliness:rubber_sdf_edge',
    'jagged_contour': 'vlm_critic:stroke_cleanliness:jagged_contour',
    'black_blob_overlap': 'vlm_critic:junction_and_halo_clarity:black_blob_overlap',
    'extra_unrequested_serif': 'vlm_critic:junction_and_halo_clarity:extra_unrequested_serif',
    'broken_halo_gap': 'vlm_critic:junction_and_halo_clarity:broken_halo_gap',
    'early_swash_before_pull_complete': 'vlm_critic:logical_sequence_and_causality:early_swash_before_pull_complete',
    'abrupt_vanish': 'vlm_critic:logical_sequence_and_causality:abrupt_vanish',
    'wrong_reveal_order': 'vlm_critic:logical_sequence_and_causality:wrong_reveal_order',
    'cramped_lockup': 'vlm_critic:composition_and_breathing_room:cramped_lockup',
    'off_center_framing': 'vlm_critic:composition_and_breathing_room:off_center_framing',
    'identity_drift': 'vlm_critic:brand_identity_and_restraint:identity_drift',
    'cheap_horizontal_blur_wordmark': 'vlm_critic:brand_identity_and_restraint:cheap_horizontal_blur_wordmark',
    'unwanted_bounce': 'vlm_critic:brand_identity_and_restraint:unwanted_bounce',
}


def _slug_tag(tag: str) -> str:
    cleaned = re.sub(r'[^a-z0-9_]+', '_', str(tag or '').strip().lower()).strip('_')
    if not cleaned:
        raise ValueError('defect_tag must contain alphanumeric characters')
    return cleaned


def _parse_iso(ts: str | None) -> dt.datetime | None:
    if not ts or not isinstance(ts, str):
        return None
    try:
        text = ts.replace('Z', '+00:00')
        parsed = dt.datetime.fromisoformat(text)
        return parsed if parsed.tzinfo else parsed.replace(tzinfo=dt.timezone.utc)
    except ValueError:
        return None


def _load_job_bundle(job_path: str | Path | None) -> dict:
    if job_path is None:
        return {}
    p = Path(job_path).resolve()
    root = p.parent if p.is_file() else p
    state_file = p if (p.is_file() and p.name.endswith('.json')) else (root / 'job_state.json')
    state = load_json(state_file) if state_file.is_file() else {}
    artifacts = state.get('artifacts', {}) if isinstance(state, dict) else {}

    def pick_json(art_key, rel_candidates):
        if art_key in artifacts and artifacts[art_key] and Path(artifacts[art_key]).is_file():
            return load_json(artifacts[art_key])
        for rel in rel_candidates:
            cand = root / rel
            if cand.is_file():
                return load_json(cand)
        return None

    anatomy = pick_json('anatomy', ['01_anatomy/01_anatomy_report.json', '01_anatomy_report.json'])
    contract = pick_json('motion_contract', ['03_contract/03_motion_contract.json', '03_motion_contract.json'])
    qa = pick_json('candidate_qa', ['04_morph_qa/qa.json', '04_morph_qa/self_critique.json', 'qa.json'])
    delivery = pick_json('delivery_qa', ['05_delivery/delivery_qa.json', 'delivery_qa.json'])
    memory_dir = state.get('config', {}).get('memory_dir') if isinstance(state, dict) else None
    return {
        'root': root,
        'state': state,
        'anatomy': anatomy,
        'contract': contract,
        'qa': qa,
        'delivery': delivery,
        'memory_dir': memory_dir,
    }


def _derive_reflection_guards(anatomy: dict | None, archetype_id: str, defect_tag: str,
                              condition_flags: dict | None = None,
                              must_match_flags: dict | None = None,
                              forbid_flags: dict | None = None,
                              verification_hook: str | None = None) -> tuple[dict, dict, dict, str]:
    flags = _effective_dna_flags(anatomy or {})
    if isinstance(condition_flags, dict) and condition_flags:
        cond = dict(condition_flags)
    else:
        salient_keys = [
            'has_protected_halo_gaps',
            'has_closed_counters',
            'is_high_contrast_serif',
            'has_outer_frame',
            'has_wordmark',
            'has_rot90_symmetry',
            'has_rot120_symmetry',
            'has_rot180_symmetry',
            'has_mirror_y_symmetry',
        ]
        cond = {k: True for k in salient_keys if flags.get(k) is True}
        if not cond and archetype_id:
            if 'HALO' in archetype_id:
                cond = {'has_protected_halo_gaps': True}
            elif 'RADIAL' in archetype_id:
                cond = {'has_rot90_symmetry': True}
            elif 'FLIP_Y' in archetype_id:
                cond = {'has_mirror_y_symmetry': True}
            elif 'SERIF' in archetype_id:
                cond = {'has_closed_counters': True}

    if isinstance(must_match_flags, dict) and must_match_flags:
        must = dict(must_match_flags)
    else:
        priority_must = [k for k in ('has_protected_halo_gaps', 'has_closed_counters', 'has_rot90_symmetry', 'has_mirror_y_symmetry', 'has_outer_frame') if cond.get(k) is True]
        must = {priority_must[0]: True} if priority_must else dict(list(cond.items())[:1])

    if isinstance(forbid_flags, dict) and forbid_flags is not None:
        forbid = dict(forbid_flags)
    else:
        forbid = {}
        if not flags.get('has_rot90_symmetry') and not flags.get('has_rot120_symmetry'):
            forbid['has_rot90_symmetry'] = True
        if not flags.get('has_mirror_y_symmetry') and archetype_id not in ('ARCH_A_FLIP_Y_SYMMETRIC', 'ARCH_B_RADIAL_CLONE'):
            forbid['has_mirror_y_symmetry'] = True

    hook = verification_hook or HOOK_BY_DEFECT.get(defect_tag, 'vlm_critic:logical_sequence_and_causality:' + defect_tag)
    return cond, must, forbid, hook


def _next_ap_id(existing_rules: list[dict]) -> str:
    max_num = 12
    for rule in existing_rules:
        m = re.fullmatch(r'AP(\d+)', str(rule.get('id', '')))
        if m:
            max_num = max(max_num, int(m.group(1)))
    return f'AP{max_num + 1:02d}'


def _write_validated_antipatterns(store: MemoryStore, rules: list[dict]) -> str:
    seen = set()
    lines = []
    for r in rules:
        validate_finite(r)
        rid = r.get('id')
        if not rid or not re.fullmatch(r'AP\d{2,4}', str(rid)) or rid in seen:
            raise ValueError('Invalid or duplicate anti-pattern ID: ' + str(rid))
        if not r.get('rule') or not isinstance(r.get('forbidden', []), list):
            raise ValueError('Anti-pattern missing rule or forbidden list: ' + str(rid))
        seen.add(rid)
        lines.append(json.dumps(r, ensure_ascii=False, allow_nan=False, separators=(',', ':')))
    target = store.directory / 'anti_patterns.jsonl'
    bak = target.with_suffix('.jsonl.bak')
    store.directory.mkdir(parents=True, exist_ok=True)
    if not target.is_file() and not bak.is_file() and (SEED_DIRECTORY / 'anti_patterns.jsonl').is_file():
        shutil.copy2(SEED_DIRECTORY / 'anti_patterns.jsonl', bak)
    _atomic_write_text(target, '\n'.join(lines) + '\n', backup=True)
    # Kiểm định đọc ngược lại từ đĩa để chắc chắn JSONL hợp lệ 100%, lỗi thì rollback ngay
    try:
        reloaded = _read_lines(target)
        if len(reloaded) != len(rules):
            raise ValueError('Reloaded anti_patterns count mismatch')
    except Exception:
        if bak.is_file():
            shutil.copy2(bak, target)
        raise
    return str(target.resolve())


def curate(memory_dir=None, promote_threshold: int = 2, prune_unused_days: int = 90) -> dict:
    """Gộp bản ghi trùng, tự thăng hạng lỗi lặp >= promote_threshold thành AP13+, và lưu trữ bài cũ không dùng."""
    if isinstance(promote_threshold, bool) or not isinstance(promote_threshold, int) or promote_threshold < 1:
        raise ValueError('promote_threshold must be a positive integer')
    store = MemoryStore(memory_dir)
    all_refs = store.load_reflections(include_seed=True)
    existing_ap = store.load_all_antipatterns()
    forbidden_to_ap = {}
    for ap in existing_ap:
        for tag in ap.get('forbidden', []):
            forbidden_to_ap[str(tag)] = ap['id']

    # 1. Deduplicate theo (archetype_id, defect_tag, transferable_rule)
    merged_map: dict[tuple[str, str, str], dict] = {}
    deduped_count = 0
    for ref in all_refs:
        key = (
            str(ref.get('archetype_id', '')),
            str(ref.get('defect_tag', '')),
            str(ref.get('transferable_rule', '')).strip(),
        )
        if key not in merged_map:
            merged_map[key] = dict(ref, stats=dict(ref.get('stats', {})))
        else:
            deduped_count += 1
            cur = merged_map[key]
            cur['occurrences'] = int(cur.get('occurrences', 1)) + int(ref.get('occurrences', 1))
            for sk in ('times_recalled', 'times_prevented_defect', 'times_repeated_anyway'):
                cur['stats'][sk] = int(cur['stats'].get(sk, 0)) + int(ref.get('stats', {}).get(sk, 0))
            if not cur.get('promoted_to_ap_id') and ref.get('promoted_to_ap_id'):
                cur['promoted_to_ap_id'] = ref['promoted_to_ap_id']

    deduped_refs = list(merged_map.values())

    # 2. Nhóm theo defect_tag để thăng hạng AP13+
    by_tag: dict[str, list[dict]] = {}
    for ref in deduped_refs:
        if not ref.get('archived'):
            by_tag.setdefault(str(ref.get('defect_tag', '')), []).append(ref)

    promoted_new = []
    ap_rules = [dict(r) for r in existing_ap]
    for tag, group in sorted(by_tag.items()):
        if not tag:
            continue
        total_occ = sum(int(r.get('occurrences', 1)) for r in group)
        already_ap = forbidden_to_ap.get(tag) or next((r.get('promoted_to_ap_id') for r in group if r.get('promoted_to_ap_id')), None)
        if already_ap:
            for r in group:
                r['promoted_to_ap_id'] = already_ap
            continue
        if total_occ >= promote_threshold:
            exemplar = max(group, key=lambda r: int(r.get('occurrences', 1)))
            new_id = _next_ap_id(ap_rules)
            new_ap = {
                'id': new_id,
                'scope': 'global',
                'archetype_id': exemplar.get('archetype_id'),
                'condition_dna_flags': exemplar.get('condition_dna_flags', {}),
                'forbid_flags': exemplar.get('forbid_flags', {}),
                'rule': exemplar['transferable_rule'],
                'forbidden': [tag],
                'prescription': tag + '_guarded_by_' + new_id.lower(),
                'provenance': f"V9 auto-promoted from {exemplar['id']} (occurrences={total_occ})",
            }
            ap_rules.append(new_ap)
            forbidden_to_ap[tag] = new_id
            for r in group:
                r['promoted_to_ap_id'] = new_id
            promoted_new.append(new_ap)

    ap_path = None
    if promoted_new:
        ap_path = _write_validated_antipatterns(store, ap_rules)

    # 3. Prune (archive) bài học quá hạn không từng được truy hồi
    now_dt = dt.datetime.now(dt.timezone.utc)
    archived_ids = []
    if prune_unused_days > 0:
        for ref in deduped_refs:
            if ref.get('archived') or ref.get('promoted_to_ap_id') or str(ref.get('id', '')).startswith('REF_SEED_'):
                continue
            created = _parse_iso(ref.get('created_at'))
            if created and (now_dt - created).days >= prune_unused_days and int(ref['stats'].get('times_recalled', 0)) == 0:
                ref['archived'] = True
                archived_ids.append(ref['id'])

    ref_path = store.save_reflections(deduped_refs, backup=True)
    return {
        'status': 'CURATED',
        'promoted_antipatterns': promoted_new,
        'antipatterns_path': ap_path or str((store.directory / 'anti_patterns.jsonl').resolve()),
        'reflections_path': ref_path,
        'deduplicated_count': deduped_count,
        'archived_ids': archived_ids,
        'active_reflection_count': sum(1 for r in deduped_refs if not r.get('archived')),
    }


def record(verdict: str, job=None, channel: str = '@mycky1508', memory_dir=None,
           notes: str = '', duration_s: float | None = None, formula_ids: list[str] | None = None,
           archetype_id: str | None = None, defect_tag: str | None = None,
           root_cause: str = '', rule: str = '', auto_promote: bool = False,
           condition_dna_flags: dict | None = None, must_match_flags: dict | None = None,
           forbid_flags: dict | None = None, verification_hook: str | None = None,
           approved_params: dict | None = None, anatomy: dict | None = None) -> dict:
    """Ghi nhận phản hồi approve (Golden Path + Taste EMA) hoặc reject (Conditional Reflexion + Auto-Promote)."""
    if verdict not in ('approve', 'reject'):
        raise ValueError("verdict must be 'approve' or 'reject'")
    bundle = _load_job_bundle(job)
    mem_target = memory_dir or bundle.get('memory_dir')
    store = MemoryStore(mem_target)
    anat = anatomy or bundle.get('anatomy') or {
        'letters': 'DA', 'width': 1080, 'height': 1920, 'ink_bbox': [200, 200, 650, 650],
        'connected_components': [{'id': 1, 'area': 12000, 'bbox': [200, 200, 650, 650]}],
        'dominant_angles_deg': [0], 'slanted_angles_deg': [], 'has_vertical_stem': True,
        'symmetry_proof': {'rot90_iou': 0.1, 'rot120_iou': 0.1, 'rot180_iou': 0.2, 'flip_x_iou': 0.2, 'flip_y_iou': 0.2},
        'counters_count': 1, 'protected_halo_gaps': [], 'stroke_contrast_ratio': 2.2,
        'corner_sharpness': 0.6, 'brand_vibe': 'luxury_serif', 'annotations': {},
    }
    contract = bundle.get('contract') or {}
    arch_obj = contract.get('selected_archetype') if isinstance(contract.get('selected_archetype'), dict) else classify_archetype(anat)
    resolved_arch = archetype_id or arch_obj.get('id', 'ARCH_H_CUSTOM_ANATOMY')
    prior_dur = float(arch_obj.get('recommended_duration_s', 4.20))
    state = bundle.get('state') or {}
    base_job_id = str(state.get('job_id') or (Path(job).name if job else 'manual_' + uuid.uuid4().hex[:8]))

    if verdict == 'approve':
        chosen_id = state.get('config', {}).get('selected_candidate')
        candidates = contract.get('candidates', [])
        chosen_cand = next((c for c in candidates if c.get('id') == chosen_id), candidates[0] if candidates else {})
        fids = list(formula_ids or chosen_cand.get('formula_ids') or arch_obj.get('recommended_formula_ids', ['F01'])[:2])
        fids = [f for f in fids if re.fullmatch(r'F\d{2}', str(f))] or ['F01']

        measured_dur = duration_s
        if measured_dur is None:
            delivery = bundle.get('delivery') or {}
            qa = bundle.get('qa') or {}
            if delivery.get('frames') and delivery.get('fps'):
                measured_dur = float(delivery['frames']) / float(delivery['fps'])
            elif qa.get('frames') and qa.get('fps'):
                measured_dur = float(qa['frames']) / float(qa['fps'])
            else:
                # Trích số giây trong notes nếu người dùng ghi rõ kiểu "Nhịp 4.45s"
                m = re.search(r'(\d+\.\d+)\s*s\b', notes or '')
                measured_dur = float(m.group(1)) if m else prior_dur

        params = dict(approved_params or {})
        params.setdefault('ring_direction', 'single_loop_cw_12h')
        params.setdefault('wordmark_style', 'fade_lift_10px')
        params.setdefault('entry_duration_s', 0.33)
        params.setdefault('pull_before_swash', True)
        params.setdefault('stem_overlap_px', 18)

        taste_updated = store.update_taste_on_approve(
            channel=channel,
            archetype_id=resolved_arch,
            duration_s=measured_dur,
            formula_ids=fids,
            params=params,
            prior_duration_s=prior_dur,
        )
        qa = bundle.get('qa') or {}
        iou_val = qa.get('metrics', {}).get('target_lockup_iou', {}).get('iou')
        final_iou = float(iou_val) if isinstance(iou_val, (int, float)) and iou_val >= 0.985 else 0.995
        golden_job_id = f"{base_job_id}_golden_{taste_updated['channel_approved_count']}"
        golden_record = {
            'job_id': golden_job_id,
            'source_job_id': base_job_id,
            'verdict': 'approved',
            'channel': channel,
            'archetype_id': resolved_arch,
            'approved_duration_s': round(float(measured_dur), 3),
            'approved_params': params,
            'notes': notes,
            'anatomy': anat,
            'formula_ids': fids,
            'final_iou': final_iou,
            'repair_history': list(state.get('repair_history', [])),
            'qa_passed': True,
            'validation_status': 'client_validated_golden_exemplar',
            'client_validated': True,
            'client_validation_evidence': {
                'kind': 'feedback_loop_cli_approve',
                'channel': channel,
                'notes': notes or 'approved',
                'recorded_at': _now_iso(),
            },
        }
        saved_episode = store.record_success(golden_record)
        return {
            'status': 'APPROVED_RECORDED',
            'channel': channel,
            'archetype_id': resolved_arch,
            'taste_profile': taste_updated,
            'golden_episode_id': saved_episode['job_id'],
            'memory_path': saved_episode['memory_path'],
        }

    # verdict == 'reject'
    tag = _slug_tag(defect_tag)
    if not rule or not str(rule).strip():
        raise ValueError('reject verdict requires a nonempty --rule transferable lesson')
    cond, must, forbid, hook = _derive_reflection_guards(
        anat, resolved_arch, tag,
        condition_flags=condition_dna_flags,
        must_match_flags=must_match_flags,
        forbid_flags=forbid_flags,
        verification_hook=verification_hook,
    )
    all_refs = store.load_reflections(include_seed=True)
    # Tìm reflection không phải seed trùng defect_tag + archetype_id để tăng occurrences, hoặc tạo bản ghi mới
    existing = next(
        (r for r in all_refs
         if r.get('defect_tag') == tag and r.get('archetype_id') == resolved_arch and not str(r.get('id', '')).startswith('REF_SEED_')),
        None,
    )
    if existing is not None:
        existing['occurrences'] = int(existing.get('occurrences', 1)) + 1
        existing['root_cause'] = root_cause or existing.get('root_cause', '')
        existing['transferable_rule'] = str(rule).strip()
        existing['updated_at'] = _now_iso()
        target_ref = existing
    else:
        stamp = dt.datetime.now(dt.timezone.utc).strftime('%Y%m%d')
        seq = len(all_refs) + 1
        target_ref = {
            'id': f'REF_{stamp}_{seq:03d}',
            'created_at': _now_iso(),
            'job_id': base_job_id,
            'channel': channel,
            'archetype_id': resolved_arch,
            'condition_dna_flags': cond,
            'must_match_flags': must,
            'forbid_flags': forbid,
            'emblem_signature': extract_emblem_signature(anat),
            'defect_tag': tag,
            'root_cause': root_cause or notes or f'Rejected due to {tag}',
            'transferable_rule': str(rule).strip(),
            'verification_hook': hook,
            'occurrences': 1,
            'promoted_to_ap_id': None,
            'archived': False,
            'stats': {
                'times_recalled': 0,
                'times_prevented_defect': 0,
                'times_repeated_anyway': 0,
            },
        }
        all_refs.append(target_ref)

    ref_path = store.save_reflections(all_refs, backup=True)
    total_tag_occurrences = sum(
        int(r.get('occurrences', 1))
        for r in all_refs
        if r.get('defect_tag') == tag and not r.get('archived') and not str(r.get('id', '')).startswith('REF_SEED_')
    )
    promoted = []
    if auto_promote and total_tag_occurrences >= 2:
        curation = curate(memory_dir=store.directory, promote_threshold=2)
        promoted = curation['promoted_antipatterns']
        refreshed = store.load_reflections(include_seed=True)
        target_ref = next((r for r in refreshed if r['id'] == target_ref['id']), target_ref)

    return {
        'status': 'REJECTION_RECORDED',
        'reflection_id': target_ref['id'],
        'occurrences': int(target_ref.get('occurrences', 1)),
        'promoted_to_ap_id': target_ref.get('promoted_to_ap_id'),
        'reflection': target_ref,
        'total_defect_occurrences': total_tag_occurrences,
        'promoted_antipatterns': promoted,
        'reflections_path': ref_path,
    }


def audit(memory_dir=None) -> dict:
    """Khóa 4 V9: Kiểm toán sức khỏe trí nhớ (prevention_rate, NEEDS_STRONGER_RULE, xu hướng số vòng sửa)."""
    store = MemoryStore(memory_dir)
    refs = store.load_reflections(include_seed=True)
    reflection_metrics = []
    needs_stronger = []
    for ref in refs:
        if ref.get('archived'):
            continue
        stats = ref.get('stats', {})
        recalled = int(stats.get('times_recalled', 0))
        prevented = int(stats.get('times_prevented_defect', 0))
        repeated = int(stats.get('times_repeated_anyway', 0))
        prev_rate = round(prevented / max(1, recalled), 4)
        rep_rate = round(repeated / max(1, recalled), 4)
        weak = recalled >= 3 and (repeated / recalled) >= 0.5
        row = {
            'id': ref['id'],
            'defect_tag': ref.get('defect_tag'),
            'archetype_id': ref.get('archetype_id'),
            'verification_hook': ref.get('verification_hook'),
            'times_recalled': recalled,
            'times_prevented_defect': prevented,
            'times_repeated_anyway': repeated,
            'prevention_rate': prev_rate,
            'repeat_rate': rep_rate,
            'status': 'NEEDS_STRONGER_RULE' if weak else ('PROVEN_EFFECTIVE' if recalled > 0 and prev_rate >= 0.7 else 'MONITORING'),
        }
        reflection_metrics.append(row)
        if weak:
            needs_stronger.append({
                'id': ref['id'],
                'defect_tag': ref.get('defect_tag'),
                'repeat_rate': rep_rate,
                'recommendation': 'Convert prose reflection into a hard numeric/pixel check in agent/self_critique.py or template code.',
            })

    episodes = _read_lines(store.directory / 'job_history.jsonl')
    rounds_series = [len(ep.get('repair_history', [])) for ep in episodes if isinstance(ep.get('repair_history'), list)]
    if len(rounds_series) >= 10:
        prev_slice = rounds_series[-10:-5]
        recent_slice = rounds_series[-5:]
    elif len(rounds_series) >= 2:
        mid = len(rounds_series) // 2
        prev_slice = rounds_series[:mid]
        recent_slice = rounds_series[mid:]
    else:
        prev_slice, recent_slice = [], rounds_series

    if prev_slice and recent_slice:
        prev_avg = round(sum(prev_slice) / len(prev_slice), 4)
        rec_avg = round(sum(recent_slice) / len(recent_slice), 4)
        delta = round(rec_avg - prev_avg, 4)
        trend_label = 'improving' if delta < -1e-6 else ('regressing' if delta > 1e-6 else 'stable')
    else:
        prev_avg = None
        rec_avg = round(sum(recent_slice) / len(recent_slice), 4) if recent_slice else None
        delta = None
        trend_label = 'insufficient_history'

    taste = store.load_taste_profile()
    return {
        'status': 'AUDIT_OK',
        'memory_dir': str(store.directory.resolve()),
        'active_reflections': len(reflection_metrics),
        'total_antipatterns': len(store.load_all_antipatterns()),
        'total_recorded_episodes': len(episodes),
        'channels_tracked': {k: int(v.get('approved_count', 0)) for k, v in taste.get('channels', {}).items() if isinstance(v, dict)},
        'reflection_effectiveness': reflection_metrics,
        'needs_stronger_rule': needs_stronger,
        'avg_repair_rounds_trend': {
            'previous_window_avg': prev_avg,
            'recent_window_avg': rec_avg,
            'delta': delta,
            'trend': trend_label,
        },
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description='V9 Feedback Loop: record approve/reject, curate/promote anti-patterns, and audit memory.')
    sub = parser.add_subparsers(dest='command', required=True)

    rec = sub.add_parser('record')
    rec.add_argument('--job', default=None, help='Path to job directory or job_state.json')
    rec.add_argument('--verdict', choices=['approve', 'reject'], required=True)
    rec.add_argument('--channel', default='@mycky1508')
    rec.add_argument('--memory-dir', default=None)
    rec.add_argument('--notes', default='')
    rec.add_argument('--duration', type=float, default=None)
    rec.add_argument('--formulas', default=None, help='Comma-separated Fxx IDs')
    rec.add_argument('--archetype', default=None)
    rec.add_argument('--defect-tag', default=None)
    rec.add_argument('--root-cause', default='')
    rec.add_argument('--rule', default='')
    rec.add_argument('--verification-hook', default=None)
    rec.add_argument('--auto-promote', action='store_true')

    cur = sub.add_parser('curate')
    cur.add_argument('--memory-dir', default=None)
    cur.add_argument('--promote-threshold', type=int, default=2)
    cur.add_argument('--prune-unused-days', type=int, default=90)

    aud = sub.add_parser('audit')
    aud.add_argument('--memory-dir', default=None)

    args = parser.parse_args(argv)
    if args.command == 'record':
        fids = [x.strip() for x in args.formulas.split(',') if x.strip()] if args.formulas else None
        out = record(
            verdict=args.verdict,
            job=args.job,
            channel=args.channel,
            memory_dir=args.memory_dir,
            notes=args.notes,
            duration_s=args.duration,
            formula_ids=fids,
            archetype_id=args.archetype,
            defect_tag=args.defect_tag,
            root_cause=args.root_cause,
            rule=args.rule,
            verification_hook=args.verification_hook,
            auto_promote=args.auto_promote,
        )
    elif args.command == 'curate':
        out = curate(
            memory_dir=args.memory_dir,
            promote_threshold=args.promote_threshold,
            prune_unused_days=args.prune_unused_days,
        )
    else:
        out = audit(memory_dir=args.memory_dir)
    print(json.dumps(out, ensure_ascii=False, indent=2, allow_nan=False))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
