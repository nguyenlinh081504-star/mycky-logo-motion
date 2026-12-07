"""Bounded, append-only technical episodes, V9 conditional reflections, and damped EMA taste profiles."""
from __future__ import annotations

import datetime as dt
import json
import math
import os
from pathlib import Path
import re
import shutil
import tempfile


SEED_DIRECTORY = Path(__file__).resolve().parent / 'memory'
MAX_RECORD_BYTES = 1_000_000
MAX_MEMORY_BYTES = 64_000_000
SERIF_COUNTER_FAMILY = {'ARCH_D_INTERLOCK_SWASH_HALO', 'ARCH_E_TWO_LETTER_SERIF_CLEAN', 'ARCH_F_SHARED_STEM_ABSORB'}


def _now_iso():
    return dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat().replace('+00:00', 'Z')


def validate_finite(value, depth=0):
    """Reject non-JSON numbers and unbounded user-supplied structures early."""
    if depth > 30:
        raise ValueError('JSON nesting exceeds 30 levels')
    if isinstance(value, float) and not math.isfinite(value):
        raise ValueError('All numeric values must be finite')
    if isinstance(value, (list, tuple, dict)):
        if len(value) > 10000:
            raise ValueError('JSON collection exceeds 10000 entries')
        for item in (value.values() if isinstance(value, dict) else value):
            validate_finite(item, depth + 1)
    elif isinstance(value, str) and len(value) > MAX_RECORD_BYTES:
        raise ValueError('JSON string exceeds size limit')


def _letters(anatomy):
    return ''.join(re.findall('[A-Z]', str(anatomy.get('letters', '')).upper()))


def _bounded_number(value, name, low=0.0, high=1e9):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not low <= value <= high:
        raise ValueError(name + ' is outside finite bounds')
    return float(value)


def _atomic_write_text(path: Path, text: str, backup: bool = False):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    bak_path = path.with_suffix(path.suffix + '.bak')
    if backup and path.is_file():
        shutil.copy2(path, bak_path)
    fd, tmp_name = tempfile.mkstemp(prefix='.' + path.name + '-', suffix='.tmp', dir=path.parent)
    try:
        with os.fdopen(fd, 'w', encoding='utf-8', newline='\n') as handle:
            handle.write(text)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(tmp_name, path)
    except Exception:
        if os.path.exists(tmp_name):
            os.unlink(tmp_name)
        if backup and bak_path.is_file():
            shutil.copy2(bak_path, path)
        raise
    return str(path.resolve())


def _read_lines(path):
    if not path.exists():
        return []
    if path.stat().st_size > MAX_MEMORY_BYTES:
        raise ValueError('Memory file exceeds 64 MB; select a bounded archive')
    records = []
    with path.open(encoding='utf-8') as handle:
        for index, line in enumerate(handle, 1):
            if not line.strip():
                continue
            if len(line.encode('utf-8')) > MAX_RECORD_BYTES:
                raise ValueError('Memory record exceeds 1 MB')
            try:
                value = json.loads(line)
                validate_finite(value)
            except (ValueError, TypeError) as error:
                raise ValueError(f'Invalid memory record at {path.name}:{index}') from error
            if not isinstance(value, dict):
                raise ValueError('Memory records must be JSON objects')
            records.append(value)
            if len(records) > 100000:
                raise ValueError('Memory exceeds 100000 records')
    return records


def _core_bbox(anatomy):
    regions = anatomy.get('regions')
    if isinstance(regions, dict) and isinstance(regions.get('emblem_core_bbox'), list) and len(regions['emblem_core_bbox']) == 4:
        return regions['emblem_core_bbox']
    return anatomy.get('ink_bbox') or [0, 0, 1, 1]


def _core_component_count(anatomy):
    regions = anatomy.get('regions')
    if isinstance(regions, dict) and isinstance(regions.get('emblem_core_ids'), list) and regions['emblem_core_ids']:
        return len(regions['emblem_core_ids'])
    return len(anatomy.get('connected_components', []))


def extract_emblem_signature(anatomy: dict) -> dict:
    """Trích chữ ký hình học nhỏ gọn của emblem_core để so khớp bài học Reflexion chính xác."""
    if not isinstance(anatomy, dict):
        return {}
    box = _core_bbox(anatomy)
    aspect = float(box[2]) / max(float(box[3]), 1.0)
    return {
        'counters_count': int(anatomy.get('counters_count', 0)),
        'halo_gap_count': len(anatomy.get('protected_halo_gaps', [])),
        'stroke_contrast_ratio': round(float(anatomy.get('stroke_contrast_ratio', 1.0)), 4),
        'aspect_ratio': round(aspect, 4),
        'has_vertical_stem': bool(anatomy.get('has_vertical_stem', False)),
        'brand_vibe': str(anatomy.get('brand_vibe', 'modern_minimal')),
    }


def _signature_similarity(anatomy: dict, sig: dict | None, fallback_score: float) -> float:
    if not isinstance(sig, dict) or not sig:
        return fallback_score

    def rel(a, b):
        return 1.0 - min(1.0, abs(a - b) / max(abs(a), abs(b), 1.0))

    cur = extract_emblem_signature(anatomy)
    parts = [
        0.25 * rel(float(cur['counters_count']), float(sig.get('counters_count', 0))),
        0.25 * rel(float(cur['stroke_contrast_ratio']), float(sig.get('stroke_contrast_ratio', 1.0))),
        0.20 * rel(float(cur['aspect_ratio']), float(sig.get('aspect_ratio', 1.0))),
        0.15 * float(bool(cur['halo_gap_count'] > 0) == bool(int(sig.get('halo_gap_count', 0)) > 0)),
        0.15 * float(bool(cur['has_vertical_stem']) == bool(sig.get('has_vertical_stem', False))),
    ]
    return max(0.0, min(1.0, sum(parts)))


def _effective_dna_flags(anatomy: dict) -> dict:
    """ Chuẩn hóa dna_flags ngay cả khi caller truyền dict anatomy kiểu cũ chưa có trường dna_flags."""
    raw = anatomy.get('dna_flags') if isinstance(anatomy.get('dna_flags'), dict) else {}
    regions = anatomy.get('regions') if isinstance(anatomy.get('regions'), dict) else {}
    proof = anatomy.get('symmetry_proof') if isinstance(anatomy.get('symmetry_proof'), dict) else {}
    ring_count = int(raw.get('outer_ring_count', regions.get('outer_ring_count', 0)))
    wm_l1 = regions.get('wordmark_line1_ids', [])
    wm_l2 = regions.get('wordmark_line2_ids', [])
    return {
        'has_outer_frame': bool(raw.get('has_outer_frame', ring_count > 0)),
        'has_double_frame': bool(raw.get('has_double_frame', ring_count >= 2)),
        'outer_ring_count': ring_count,
        'has_accent_elements': bool(raw.get('has_accent_elements', len(regions.get('accent_ids', [])) > 0)),
        'has_wordmark': bool(raw.get('has_wordmark', bool(wm_l1 or wm_l2))),
        'has_two_line_wordmark': bool(raw.get('has_two_line_wordmark', bool(wm_l1 and wm_l2))),
        'has_closed_counters': bool(raw.get('has_closed_counters', int(anatomy.get('counters_count', 0)) > 0)),
        'has_protected_halo_gaps': bool(raw.get('has_protected_halo_gaps', len(anatomy.get('protected_halo_gaps', [])) > 0)),
        'has_rot90_symmetry': bool(raw.get('has_rot90_symmetry', float(proof.get('rot90_iou', 0.0)) >= 0.90)),
        'has_rot120_symmetry': bool(raw.get('has_rot120_symmetry', float(proof.get('rot120_iou', 0.0)) >= 0.90)),
        'has_rot180_symmetry': bool(raw.get('has_rot180_symmetry', float(proof.get('rot180_iou', 0.0)) >= 0.90)),
        'has_mirror_y_symmetry': bool(raw.get('has_mirror_y_symmetry', float(proof.get('flip_x_iou', 0.0)) >= 0.88)),
        'is_high_contrast_serif': bool(raw.get('is_high_contrast_serif', float(anatomy.get('stroke_contrast_ratio', 1.0)) >= 2.0)),
    }


def _flag_value_matches(actual_flags: dict, key: str, expected) -> bool:
    actual = actual_flags.get(key)
    if isinstance(expected, bool):
        return bool(actual) is expected
    return actual == expected


def _normalize_reflection(record: dict) -> dict:
    rec = dict(record)
    cond = rec.get('condition_dna_flags')
    if not isinstance(cond, dict):
        cond = {}
    must = rec.get('must_match_flags')
    if not isinstance(must, dict):
        must = {k: v for k, v in cond.items() if v is True}
    forbid = rec.get('forbid_flags')
    if not isinstance(forbid, dict):
        forbid = {}
    stats = rec.get('stats') if isinstance(rec.get('stats'), dict) else {}
    rec['condition_dna_flags'] = cond
    rec['must_match_flags'] = must
    rec['forbid_flags'] = forbid
    rec['verification_hook'] = str(rec.get('verification_hook') or 'vlm_critic:logical_sequence_and_causality')
    rec['occurrences'] = max(1, int(rec.get('occurrences', 1)))
    rec['promoted_to_ap_id'] = rec.get('promoted_to_ap_id')
    rec['archived'] = bool(rec.get('archived', False))
    rec['stats'] = {
        'times_recalled': max(0, int(stats.get('times_recalled', 0))),
        'times_prevented_defect': max(0, int(stats.get('times_prevented_defect', 0))),
        'times_repeated_anyway': max(0, int(stats.get('times_repeated_anyway', 0))),
    }
    tokens = rec.get('_eval_tokens')
    if isinstance(tokens, list):
        rec['_eval_tokens'] = [str(x) for x in tokens[-64:]]
    return rec


def _similarity(left, right):
    def relative(a, b):
        return 1.0 - min(1.0, abs(a - b) / max(abs(a), abs(b), 1.0))

    def aspect(a):
        box = _core_bbox(a)
        return float(box[2]) / max(float(box[3]), 1.0)

    a_angles = set(left.get('dominant_angles_deg', []))
    b_angles = set(right.get('dominant_angles_deg', []))
    union = a_angles | b_angles
    a_halo = bool(left.get('protected_halo_gaps'))
    b_halo = bool(right.get('protected_halo_gaps'))
    basis = {
        'letters': float(bool(_letters(left)) and _letters(left) == _letters(right)),
        'counter_count': relative(float(left.get('counters_count', 0)), float(right.get('counters_count', 0))),
        'component_count': relative(float(_core_component_count(left)), float(_core_component_count(right))),
        'aspect_ratio': relative(aspect(left), aspect(right)),
        'stroke_contrast': relative(float(left.get('stroke_contrast_ratio', 1)), float(right.get('stroke_contrast_ratio', 1))),
        'angles': len(a_angles & b_angles) / len(union) if union else 0.0,
        'brand_vibe': float(left.get('brand_vibe') == right.get('brand_vibe')),
        'halo_parity': float(a_halo == b_halo),
        'emblem_core_scoped': bool(isinstance(left.get('regions'), dict) or isinstance(right.get('regions'), dict)),
    }
    weights = {
        'letters': .15,
        'counter_count': .20,
        'component_count': .10,
        'aspect_ratio': .15,
        'stroke_contrast': .15,
        'angles': .12,
        'brand_vibe': .08,
        'halo_parity': .05,
    }
    return sum(basis[key] * weight for key, weight in weights.items()), basis


def _v8_antipattern_applicable(rule_id, anatomy, letters):
    """Lọc tinh gọn AP07..AP12 theo đúng giải phẫu đo được để không bơm nhầm luật khung/wordmark/bowl vào logo đơn nét."""
    flags = anatomy.get('dna_flags') if isinstance(anatomy.get('dna_flags'), dict) else {}
    regions = anatomy.get('regions') if isinstance(anatomy.get('regions'), dict) else {}
    has_v8_dna = bool(flags or regions)
    counters = int(anatomy.get('counters_count', 0))
    halo_n = len(anatomy.get('protected_halo_gaps', []))
    contrast = float(anatomy.get('stroke_contrast_ratio', 1.0))
    v_stem = bool(anatomy.get('has_vertical_stem', False))
    has_frame = bool(flags.get('has_outer_frame') or int(regions.get('outer_ring_count', 0)) > 0)
    has_wm = bool(
        flags.get('has_wordmark')
        or regions.get('wordmark_line1_ids')
        or anatomy.get('annotations', {}).get('wordmark')
    )
    is_serif_or_halo = bool(
        flags.get('is_high_contrast_serif')
        or flags.get('has_protected_halo_gaps')
        or contrast >= 1.8
        or halo_n >= 1
    )
    closed_letters = bool(set(letters) & set('DABHRNPOQG'))
    bowl_letters = bool(set(letters) & set('DBPR'))
    gates = {
        'AP07': (
            bool(flags.get('has_closed_counters') or is_serif_or_halo or (counters > 0 and closed_letters)),
            'dna:closed_counters_or_serif',
        ),
        'AP08': (
            bool(v_stem and (flags.get('has_closed_counters') or is_serif_or_halo or bowl_letters)),
            'dna:stem_bowl_polar_overlap',
        ),
        'AP09': (
            bool(is_serif_or_halo or has_frame),
            'dna:reconstructed_stem_lock',
        ),
        'AP10': (
            bool(is_serif_or_halo or halo_n >= 1),
            'dna:sequential_pull_before_swash',
        ),
        'AP11': (
            bool(has_frame),
            'dna:outer_frame_cw_12h',
        ),
        'AP12': (
            bool(has_wm or is_serif_or_halo or has_v8_dna),
            'dna:wordmark_and_full_range_bt709',
        ),
    }
    return gates.get(rule_id, (True, 'global'))


class MemoryStore:
    def __init__(self, directory=None):
        if directory is not None:
            self.directory = Path(directory)
        elif os.environ.get('MYCKY_AGENT_MEMORY_DIR'):
            self.directory = Path(os.environ['MYCKY_AGENT_MEMORY_DIR'])
        elif os.name == 'nt' and Path('D:/').is_dir():
            self.directory = Path('D:/DỮ LIỆU DÀNH CHO AI/_work/MYCKY_AGENT_MEMORY')
        else:
            self.directory = Path(os.environ.get('TMPDIR') or tempfile.gettempdir()) / 'mycky-agent-memory'

    def _is_seed_dir(self) -> bool:
        try:
            return self.directory.resolve() == SEED_DIRECTORY.resolve()
        except OSError:
            return False

    def find_similar_jobs(self, anatomy, limit=3):
        validate_finite(anatomy)
        if isinstance(limit, bool) or not isinstance(limit, int) or not 1 <= limit <= 20:
            raise ValueError('Memory retrieval limit must be 1..20')
        matches = []
        for record in _read_lines(self.directory / 'job_history.jsonl'):
            if record.get('qa_passed') is not True or not isinstance(record.get('anatomy'), dict):
                continue
            raw_score, basis = _similarity(anatomy, record['anatomy'])
            repairs = record.get('repair_history', [])
            failed_rounds = sum(
                1 for r in (repairs if isinstance(repairs, list) else [])
                if isinstance(r, dict) and str(r.get('status', '')).lower() in {'failed', 'needs_render_input'}
            )
            penalty = min(0.06, 0.02 * failed_rounds)
            golden_bonus = 0.03 if record.get('verdict') == 'approved' else 0.0
            adjusted = max(0.0, min(1.0, raw_score - penalty + golden_bonus))
            basis = dict(basis, failed_repair_rounds=failed_rounds, repair_penalty=round(penalty, 6),
                         golden_approved=record.get('verdict') == 'approved')
            matches.append(dict(record, similarity=round(adjusted, 6), similarity_basis=basis))
        return sorted(matches, key=lambda item: (-item['similarity'], str(item.get('job_id', ''))))[:limit]

    def load_all_antipatterns(self):
        custom_path = self.directory / 'anti_patterns.jsonl'
        rules = {r['id']: r for r in _read_lines(SEED_DIRECTORY / 'anti_patterns.jsonl')}
        if not self._is_seed_dir():
            rules.update({r['id']: r for r in _read_lines(custom_path)})
        return [rule for _, rule in sorted(rules.items())]

    def get_relevant_antipatterns(self, anatomy):
        validate_finite(anatomy)
        letters = _letters(anatomy)
        actual_flags = _effective_dna_flags(anatomy)
        selected = []
        for rule in self.load_all_antipatterns():
            rid = rule.get('id', '')
            scope = rule.get('scope')
            cond_flags = rule.get('condition_dna_flags')
            if isinstance(cond_flags, dict) and cond_flags:
                if not all(_flag_value_matches(actual_flags, k, v) for k, v in cond_flags.items()):
                    continue
                forbid_flags = rule.get('forbid_flags', {})
                if isinstance(forbid_flags, dict) and any(_flag_value_matches(actual_flags, k, v) for k, v in forbid_flags.items()):
                    continue
                selected.append(dict(rule, relevance_basis='promoted_conditional_dna'))
                continue
            if scope == 'letter_pair':
                if letters in rule.get('letter_pairs', []):
                    selected.append(dict(rule, relevance_basis='explicit_letter_pair:' + letters))
            elif scope == 'global':
                ok, basis = _v8_antipattern_applicable(rid, anatomy, letters)
                if ok:
                    selected.append(dict(rule, relevance_basis=basis))
        return selected

    # -------------------- V9 REFLECTIONS LAYER --------------------

    def load_reflections(self, include_seed: bool = True) -> list[dict]:
        by_id = {}
        if include_seed:
            for item in _read_lines(SEED_DIRECTORY / 'reflections.jsonl'):
                norm = _normalize_reflection(item)
                by_id[norm['id']] = norm
        if not self._is_seed_dir():
            for item in _read_lines(self.directory / 'reflections.jsonl'):
                norm = _normalize_reflection(item)
                by_id[norm['id']] = norm
        return [by_id[k] for k in sorted(by_id)]

    def save_reflections(self, reflections: list[dict], backup: bool = True) -> str:
        lines = []
        seen_ids = set()
        for item in reflections:
            norm = _normalize_reflection(item)
            validate_finite(norm)
            if not norm.get('id') or norm['id'] in seen_ids:
                raise ValueError('Duplicate or missing reflection id: ' + str(norm.get('id')))
            seen_ids.add(norm['id'])
            lines.append(json.dumps(norm, ensure_ascii=False, allow_nan=False, separators=(',', ':')))
        payload = ('\n'.join(lines) + '\n') if lines else ''
        return _atomic_write_text(self.directory / 'reflections.jsonl', payload, backup=backup)

    def score_reflection(self, reflection: dict, anatomy: dict, archetype_id: str, channel: str | None = None) -> tuple[float, dict]:
        """Khóa 1 V9: Lọc loại cứng 2 chiều (must_match_flags + forbid_flags) và chấm điểm khớp cấu trúc."""
        ref = _normalize_reflection(reflection)
        if ref.get('archived'):
            return 0.0, {'rejected': 'archived'}
        actual_flags = _effective_dna_flags(anatomy)
        for k, v in ref['must_match_flags'].items():
            if not _flag_value_matches(actual_flags, k, v):
                return 0.0, {'rejected': f'missing_must_match:{k}'}
        for k, v in ref['forbid_flags'].items():
            if _flag_value_matches(actual_flags, k, v):
                return 0.0, {'rejected': f'hit_forbid_flag:{k}'}

        ref_arch = str(ref.get('archetype_id') or '')
        exact_arch = bool(archetype_id and ref_arch == archetype_id)
        cond_map = dict(ref['condition_dna_flags'])
        cond_map.update(ref['must_match_flags'])

        if cond_map:
            matched_keys = [k for k, v in cond_map.items() if _flag_value_matches(actual_flags, k, v)]
            cond_ratio = len(matched_keys) / len(cond_map)
            if cond_ratio < 0.75 and not exact_arch:
                return 0.0, {'rejected': 'condition_dna_below_0.75', 'cond_ratio': round(cond_ratio, 4)}
            specificity = min(1.0, 0.80 + 0.10 * len(cond_map))
            cond_score = cond_ratio * specificity
        else:
            if not exact_arch:
                return 0.0, {'rejected': 'unconditioned_cross_archetype'}
            cond_ratio = 1.0
            cond_score = 0.85

        family_arch = (
            not exact_arch
            and ref_arch in SERIF_COUNTER_FAMILY
            and archetype_id in SERIF_COUNTER_FAMILY
            and len(cond_map) >= 2
            and cond_ratio >= 0.999
        )
        arch_score = 1.0 if exact_arch else (0.60 if family_arch else 0.0)
        fallback_geom = 0.92 if (exact_arch and cond_ratio >= 0.75) else (0.75 * cond_ratio)
        geom_score = _signature_similarity(anatomy, ref.get('emblem_signature'), fallback_geom)

        channel_bonus = 0.03 if (channel and ref.get('channel') == channel) else 0.0
        stats = ref['stats']
        eff_bonus = 0.02 if stats['times_prevented_defect'] > stats['times_repeated_anyway'] else 0.0
        total = min(1.0, 0.45 * arch_score + 0.35 * cond_score + 0.20 * geom_score + channel_bonus + eff_bonus)
        return round(total, 6), {
            'archetype_score': arch_score,
            'condition_score': round(cond_score, 4),
            'condition_match_ratio': round(cond_ratio, 4),
            'emblem_similarity': round(geom_score, 4),
            'channel_bonus': channel_bonus,
        }

    def recall_reflections(self, anatomy: dict, archetype_id: str, channel: str | None = None,
                           limit: int = 3, min_score: float = 0.70,
                           record_recall: bool = False, recall_token: str | None = None) -> list[dict]:
        validate_finite(anatomy)
        all_refs = self.load_reflections(include_seed=True)
        scored = []
        for ref in all_refs:
            score, basis = self.score_reflection(ref, anatomy, archetype_id, channel=channel)
            if score >= min_score:
                public = {k: v for k, v in ref.items() if not k.startswith('_')}
                public['recall_score'] = score
                public['recall_basis'] = basis
                scored.append(public)
        scored.sort(key=lambda r: (-r['recall_score'], -int(r.get('occurrences', 1)), r['id']))
        selected = scored[:max(1, min(limit, 3))]

        if record_recall and selected:
            chosen_ids = {r['id'] for r in selected}
            changed = False
            for ref in all_refs:
                if ref['id'] not in chosen_ids:
                    continue
                tokens = list(ref.get('_eval_tokens', []))
                tok = f'recall:{recall_token}' if recall_token else None
                if tok and tok in tokens:
                    continue
                ref['stats']['times_recalled'] += 1
                if tok:
                    tokens.append(tok)
                    ref['_eval_tokens'] = tokens[-64:]
                changed = True
            if changed:
                self.save_reflections(all_refs, backup=False)
                for item in selected:
                    updated = next((r for r in all_refs if r['id'] == item['id']), None)
                    if updated:
                        item['stats'] = dict(updated['stats'])
        return selected

    def update_reflection_compliance(self, ref_id: str, prevented: bool, eval_token: str | None = None) -> dict | None:
        all_refs = self.load_reflections(include_seed=True)
        target = next((r for r in all_refs if r['id'] == ref_id), None)
        if target is None:
            return None
        tokens = list(target.get('_eval_tokens', []))
        kind = 'prevented' if prevented else 'repeated'
        tok = f'{kind}:{eval_token}' if eval_token else None
        if tok and tok in tokens:
            return {k: v for k, v in target.items() if not k.startswith('_')}
        if prevented:
            target['stats']['times_prevented_defect'] += 1
        else:
            target['stats']['times_repeated_anyway'] += 1
        if tok:
            tokens.append(tok)
            target['_eval_tokens'] = tokens[-64:]
        self.save_reflections(all_refs, backup=False)
        return {k: v for k, v in target.items() if not k.startswith('_')}

    # -------------------- V9 TASTE PROFILE LAYER --------------------

    def load_taste_profile(self) -> dict:
        custom_path = self.directory / 'taste_profile.json'
        source = custom_path if custom_path.is_file() else (SEED_DIRECTORY / 'taste_profile.json')
        if not source.is_file():
            return {'version': '9.0', 'ema_prior_kappa': 2.0, 'ema_alpha_steady': 0.25, 'channels': {}}
        data = json.loads(source.read_text(encoding='utf-8-sig'))
        validate_finite(data)
        data.setdefault('channels', {})
        return data

    def save_taste_profile(self, profile: dict, backup: bool = True) -> str:
        validate_finite(profile)
        payload = json.dumps(profile, ensure_ascii=False, indent=2, allow_nan=False) + '\n'
        return _atomic_write_text(self.directory / 'taste_profile.json', payload, backup=backup)

    def get_channel_taste(self, channel: str | None, archetype_id: str) -> dict | None:
        if not channel:
            return None
        profile = self.load_taste_profile()
        ch = profile.get('channels', {}).get(channel)
        if not isinstance(ch, dict):
            return None
        pref = ch.get('archetype_preferences', {}).get(archetype_id)
        if not isinstance(pref, dict):
            return None
        return dict(pref, channel=channel, channel_approved_count=int(ch.get('approved_count', 0)))

    def update_taste_on_approve(self, channel: str, archetype_id: str, duration_s: float | None = None,
                                formula_ids: list[str] | None = None, params: dict | None = None,
                                prior_duration_s: float = 4.20) -> dict:
        """Cập nhật gu kênh bằng Damped Shrinkage EMA (chống lệch gu khi mới có 1-2 mẫu)."""
        if not channel or not channel.strip():
            raise ValueError('channel must be a nonempty string (e.g. @mycky1508)')
        profile = self.load_taste_profile()
        kappa = float(profile.get('ema_prior_kappa', 2.0))
        alpha_steady = float(profile.get('ema_alpha_steady', 0.25))
        channels = profile.setdefault('channels', {})
        ch = channels.setdefault(channel, {'approved_count': 0, 'archetype_preferences': {}})
        ch['approved_count'] = int(ch.get('approved_count', 0)) + 1
        prefs = ch.setdefault('archetype_preferences', {})
        cur = prefs.setdefault(archetype_id, {
            'sample_count': 0,
            'preferred_duration_s': round(float(prior_duration_s), 3),
            'entry_duration_s': 0.33,
            'ring_direction': 'single_loop_cw_12h',
            'wordmark_style': 'fade_lift_10px',
            'pull_before_swash': True,
            'preferred_formulas': [],
            'formula_approval_counts': {},
        })
        n = int(cur.get('sample_count', 0)) + 1
        cur['sample_count'] = n

        if duration_s is not None and math.isfinite(float(duration_s)):
            obs = max(2.40, min(6.50, float(duration_s)))
            prev = float(cur.get('preferred_duration_s', prior_duration_s))
            if n <= 2:
                # Shrinkage về prior chuẩn của Archetype khi mẫu còn ít (n=1 -> w=1/3; n=2 -> w=2/4)
                anchor = float(prior_duration_s) if n == 1 else prev
                w = n / (n + kappa)
                blended = (1.0 - w) * anchor + w * obs
            else:
                # Winsorize biên +/-0.60s quanh gu đã ổn định để 1 mẫu cá biệt không kéo lệch gu
                clipped = max(prev - 0.60, min(prev + 0.60, obs))
                blended = (1.0 - alpha_steady) * prev + alpha_steady * clipped
            cur['preferred_duration_s'] = round(blended, 3)

        counts = dict(cur.get('formula_approval_counts') or {})
        existing_order = list(cur.get('preferred_formulas') or [])
        for fid in (formula_ids or []):
            if re.fullmatch(r'F\d{2}', str(fid)):
                counts[fid] = int(counts.get(fid, 0)) + 1
                if fid not in existing_order:
                    existing_order.append(fid)
        if counts:
            ranked = sorted(existing_order, key=lambda f: (-int(counts.get(f, 0)), existing_order.index(f)))
            cur['preferred_formulas'] = ranked[:6]
            cur['formula_approval_counts'] = counts

        if isinstance(params, dict):
            for key in ('entry_duration_s', 'ring_direction', 'wordmark_style', 'pull_before_swash'):
                if key in params and params[key] is not None:
                    cur[key] = params[key]
        cur['updated_at'] = _now_iso()
        self.save_taste_profile(profile, backup=True)
        return dict(cur, channel=channel, channel_approved_count=ch['approved_count'])

    # -------------------- EPISODIC SUCCESS HISTORY --------------------

    def record_success(self, record):
        if not isinstance(record, dict):
            raise ValueError('Episode must be an object')
        validate_finite(record)
        required = {'job_id', 'anatomy', 'formula_ids', 'final_iou', 'repair_history', 'qa_passed', 'validation_status'}
        if not required.issubset(record):
            raise ValueError('Episode missing: ' + ', '.join(sorted(required - record.keys())))
        if record['qa_passed'] is not True:
            raise ValueError('Only qa_passed=true episodes may be appended')
        if not isinstance(record['anatomy'], dict) or not isinstance(record['repair_history'], list):
            raise ValueError('Episode anatomy/repair_history must be structured')
        if not isinstance(record['job_id'], str) or not record['job_id'].strip() or len(record['job_id']) > 200:
            raise ValueError('job_id must be a nonempty string up to 200 characters')
        if not isinstance(record['formula_ids'], list) or not record['formula_ids'] or any(not re.fullmatch(r'F\d{2}', str(x)) for x in record['formula_ids']):
            raise ValueError('formula_ids must contain explicit Fxx catalog IDs')
        _bounded_number(record['final_iou'], 'final_iou', .985, 1.0)
        if not isinstance(record['validation_status'], str) or not record['validation_status'].strip() or len(record['validation_status']) > 200:
            raise ValueError('validation_status must be an explicit nonempty status up to 200 characters')
        status = record['validation_status']
        client_claim = 'client' in status.lower() and status.lower() not in {'not_client_validated', 'client_validation_pending'}
        if (client_claim or record.get('client_validated') is True) and not (
                record.get('client_validated') is True and record.get('client_validation_evidence')):
            raise ValueError('Client validation requires an explicit flag and evidence')
        stored = {key: value for key, value in record.items() if key not in {'memory_path', 'already_recorded'}}
        stored.setdefault('client_validated', False)
        path = self.directory / 'job_history.jsonl'
        matching = [item for item in _read_lines(path) if item.get('job_id') == stored['job_id']]
        for existing in matching:
            existing.setdefault('client_validated', False)
            if existing != stored:
                raise ValueError('job_id already records a different successful episode; use a new job_id')
        if matching:
            return dict(matching[0], memory_path=str(path.resolve()), already_recorded=True)
        encoded = json.dumps(stored, ensure_ascii=False, allow_nan=False, separators=(',', ':')) + '\n'
        if len(encoded.encode('utf-8')) > MAX_RECORD_BYTES:
            raise ValueError('Episode exceeds 1 MB')
        self.directory.mkdir(parents=True, exist_ok=True)
        if path.exists() and path.stat().st_size + len(encoded.encode('utf-8')) > MAX_MEMORY_BYTES:
            raise ValueError('Memory would exceed 64 MB')
        with path.open('a', encoding='utf-8', newline='\n') as handle:
            handle.write(encoded)
            handle.flush()
        return dict(stored, memory_path=str(path.resolve()), already_recorded=False)


def find_similar_jobs(anatomy, directory=None, limit=3):
    return MemoryStore(directory).find_similar_jobs(anatomy, limit)


def get_relevant_antipatterns(anatomy, directory=None):
    return MemoryStore(directory).get_relevant_antipatterns(anatomy)


def recall_reflections(anatomy, archetype_id, directory=None, channel=None, limit=3,
                       record_recall=False, recall_token=None):
    return MemoryStore(directory).recall_reflections(
        anatomy, archetype_id, channel=channel, limit=limit,
        record_recall=record_recall, recall_token=recall_token,
    )
