#!/usr/bin/env python3
"""V4.5/V8 measured orchestration. Default stdout is a compact JSON route, not a manual."""
from __future__ import annotations
import argparse, contextlib, datetime as dt, json, math, os, re, subprocess, sys, uuid
from pathlib import Path
if __package__ in (None, ''):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
    __package__ = 'agent'
from .common import load_json, write_json, file_sha256, skill_root, get_lab
from .state_validation import validate_state

VERSION = '4.5'


def now():
    return dt.datetime.now(dt.timezone.utc).isoformat()


def _job_file(path):
    path = Path(path).resolve()
    return path / 'job_state.json' if path.is_dir() else path


def _save(path, state):
    state['revision'] += 1
    state['updated_at'] = now()
    validate_state(state)
    write_json(path, state)


def _event(state, message):
    state['events'].append({'time': now(), 'stage': state['stage'], 'status': state['status'], 'message': message})


def _extract_archetype_route(contract_path):
    if not contract_path or not Path(contract_path).is_file():
        return None
    data = load_json(contract_path)
    arch = data.get('selected_archetype')
    if not isinstance(arch, dict) or not arch.get('id'):
        return None
    return {
        'archetype_id': arch.get('id'),
        'precision_section': arch.get('precision_ref_section'),
        'matched_case_lessons': list(arch.get('matched_case_lessons', [])),
        'recommended_duration_s': arch.get('recommended_duration_s'),
        'hard_vetoes': list(arch.get('hard_vetoes', [])),
        'channel': data.get('channel'),
        'recalled_reflection_ids': [r.get('id') for r in data.get('recalled_reflections', []) if isinstance(r, dict) and r.get('id')],
    }


def _refs(state, candidate_id=None):
    """Chỉ bơm đúng 3 tài liệu định tuyến tinh gọn V8 để chống quá tải ngữ cảnh cho agent."""
    v8_priority = [
        'skills/mycky-logo-motion/references/ROUTER_MATRIX.md',
        'skills/mycky-logo-motion/references/precision-refinements.md',
        'skills/mycky-logo-motion/references/case-lessons.md',
    ]
    refs = list(v8_priority)
    contract = state['artifacts'].get('motion_contract')
    if contract and Path(contract).is_file():
        data = load_json(contract)
        arch = data.get('selected_archetype')
        if isinstance(arch, dict) and arch.get('id') == 'ARCH_B_RADIAL_CLONE':
            refs = [
                'skills/mycky-logo-motion/references/ROUTER_MATRIX.md',
                'skills/mycky-logo-motion/references/precision-refinements.md',
                'skills/mycky-logo-motion/references/radial-math.md',
            ]
        elif not isinstance(arch, dict):
            candidates = data.get('candidates', [])
            candidate = next((x for x in candidates if x.get('id') == candidate_id), candidates[0] if candidates else {})
            catalog = load_json(skill_root() / 'references/formulas.json')
            by_id = {x['id']: x for x in catalog['formulas']}
            for fid in candidate.get('formula_ids', []):
                formula = by_id.get(fid, {})
                guide = 'references/radial-math.md' if fid in ['F24', 'F25', 'F40'] else formula.get('lesson_guide')
                if guide and guide not in refs:
                    refs.append(guide)
    elif state['status'] in ['AWAITING_RENDER_INPUT', 'NEEDS_RENDER_INPUT']:
        refs = [
            'skills/mycky-logo-motion/references/ROUTER_MATRIX.md',
            'skills/mycky-logo-motion/references/precision-refinements.md',
            'references/geometry-morph-contract.md',
        ]
    result = []
    for ref in refs:
        p = Path(ref)
        options = [p] if p.is_absolute() else [
            skill_root() / Path(str(p).replace('skills/mycky-logo-motion/', '', 1)),
            Path(__file__).resolve().parent.parent / p,
        ]
        found = next((x.resolve() for x in options if x.is_file()), None)
        if found is not None and str(found) not in result:
            result.append(str(found))
    return result[:3]


def lookup_candidate(job, candidate_id):
    path = _job_file(job)
    state = validate_state(load_json(path))
    contract_path = state['artifacts'].get('motion_contract')
    if not contract_path:
        raise ValueError('Run through stage3 before candidate lookup')
    contract = load_json(contract_path)
    candidate = next((x for x in contract.get('candidates', []) if x['id'] == candidate_id), None)
    if candidate is None:
        raise ValueError('Candidate ID is not in this job contract')
    compact = {k: candidate[k] for k in ['id', 'name', 'formula_ids', 'score', 'scores', 'operators', 'status'] if k in candidate}
    payload = {
        'job_id': state['job_id'],
        'candidate': compact,
        'stroke_map_report': str(contract_path),
        'references_to_read': _refs(state, candidate_id),
        'claim_boundary': 'Selection proposal; native correspondence and actual motion need separate review.',
    }
    arch_route = _extract_archetype_route(contract_path)
    if arch_route is not None:
        payload['archetype_route'] = arch_route
    return payload


def summary(path, state=None):
    path = _job_file(path)
    state = validate_state(state or load_json(path))
    candidate_ids = []
    contract = state['artifacts'].get('motion_contract')
    if contract and Path(contract).is_file():
        candidate_ids = [x.get('id') for x in load_json(contract).get('candidates', [])][:3]
    arch_route = _extract_archetype_route(contract)
    out = {
        'version': VERSION,
        'job_id': state['job_id'],
        'job_state': str(path),
        'status': state['status'],
        'stage': state['stage'],
        'mode': state['mode'],
        'revision': state['revision'],
        'candidate_ids': candidate_ids,
        'archetype_route': arch_route,
        'reports': {k: v for k, v in state['artifacts'].items() if not k.endswith('_sha256')},
        'repair_attempts': len(state['repair_history']),
        'references_to_read': _refs(state),
        'next_action': {
            'AWAITING_USER_SELECTION': 'lookup --job JOB --candidate CANDIDATE_ID, then resume --selection CANDIDATE_ID',
            'AWAITING_RENDER_INPUT': 'Supply a fitted native render with resume --job JOB --candidate VIDEO',
            'AWAITING_VISUAL_CRITIC': 'Open 04_morph_qa/vlm_critic_board.png, score 5 axes into vlm_critic_verdict.json, then resume --job JOB --visual-verdict VERDICT_JSON',
            'NEEDS_RENDER_INPUT': 'Read the exact repair report and provide repaired native geometry/render',
            'ESCALATED_TO_USER': 'Inspect 4x failure evidence; resolve the localized geometry issue before a new job',
            'COMPLETED': 'Deliver the verified files; visual/client acceptance remains separate',
            'FAILED': 'Inspect error in job_state; repair inputs before resume',
        }.get(state['status'], 'run --job JOB'),
    }
    return out


def init_job(logo, out, candidate=None, letters='', mode='auto', target='capcut', memory_dir=None,
             annotations=None, letter_count=None, morph_window=None, require_blank=True,
             channel='@mycky1508', require_vlm_critic=False):
    logo = Path(logo).resolve()
    out = Path(out).resolve()
    if not logo.is_file():
        raise ValueError('Logo file is missing')
    if candidate is not None and not Path(candidate).is_file():
        raise ValueError('Candidate video is missing')
    if mode not in ['auto', 'ideation'] or target not in ['tiktok', 'capcut']:
        raise ValueError('Unknown mode or delivery target')
    if not isinstance(letters, str) or len(letters) > 100:
        raise ValueError('letters must be text up to100 characters')
    if letter_count is None:
        letter_count = 1 if len(re.sub(r'[^A-Za-z0-9]', '', letters)) <= 1 else 2
    if type(letter_count) is not int or letter_count not in (1, 2):
        raise ValueError('letter_count must be1 or2')
    if annotations is not None and not isinstance(annotations, dict):
        raise ValueError('annotations must be an object')
    if out.exists():
        raise ValueError('Job output exists; use a new directory or resume its job_state')
    memory = Path(memory_dir or os.environ.get('MYCKY_AGENT_MEMORY_DIR') or out.parent / '.mycky-agent-memory').resolve()
    stamp = now()
    state = {
        'version': VERSION,
        'job_id': 'job_' + uuid.uuid4().hex[:16],
        'revision': 0,
        'mode': mode,
        'status': 'NEW',
        'stage': 0,
        'config': {
            'logo': str(logo),
            'logo_sha256': file_sha256(logo),
            'candidate': str(Path(candidate).resolve()) if candidate else None,
            'letters': letters,
            'letter_count': letter_count,
            'target': target,
            'memory_dir': str(memory),
            'annotations': annotations or {},
            'selected_candidate': None,
            'require_blank': bool(require_blank),
            'morph_window': morph_window,
            'working_morph_window': morph_window,
            'channel': str(channel or '@mycky1508').strip(),
            'require_vlm_critic': bool(require_vlm_critic),
        },
        'artifacts': {},
        'repair_history': [],
        'events': [],
        'created_at': stamp,
        'updated_at': stamp,
        'error': None,
    }
    validate_state(state)
    out.mkdir(parents=True)
    path = out / 'job_state.json'
    _event(state, 'Initialized with source SHA-256; no source code or old tests changed')
    write_json(path, state)
    return summary(path, state)


@contextlib.contextmanager
def _job_lock(path):
    lock = path.with_suffix('.lock')
    try:
        fd = os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
    except FileExistsError:
        raise ValueError('Job is locked by another run; inspect ' + str(lock) + ' before recovery')
    try:
        os.write(fd, str(os.getpid()).encode('ascii'))
        os.close(fd)
        yield
    finally:
        lock.unlink(missing_ok=True)


def _detect_emblem_junctions(core_mask, cv2, np):
    """Đo tất định các vùng giao nét (junction hubs) trên emblem_core_mask để kích hoạt logo-stroke-split-4k."""
    binary = np.uint8(core_mask > 0)
    if not binary.any():
        return [], 0.0
    dist = cv2.distanceTransform(binary, cv2.DIST_L2, 5)
    dilated = cv2.dilate(dist, np.ones((5, 5), np.uint8))
    ridge = (dist == dilated) & (dist > 2.0)
    ridge_vals = dist[ridge]
    if ridge_vals.size == 0:
        return [], 0.0
    med_r = float(np.median(ridge_vals))
    hub_mask = cv2.morphologyEx(np.uint8(dist > med_r * 1.25), cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8))
    n_hubs, _, stats, centroids = cv2.connectedComponentsWithStats(hub_mask, 8)
    h, w = binary.shape
    total_area = int(binary.sum())
    rois = []
    for idx in range(1, n_hubs):
        area = int(stats[idx, cv2.CC_STAT_AREA])
        if area < 16:
            continue
        x, y, bw, bh = map(int, stats[idx, :4])
        aspect = max(bw, bh) / max(1, min(bw, bh))
        if aspect > 4.5 and area > 0.15 * total_area:
            continue
        pad = 24
        rois.append({
            'id': f'J{len(rois) + 1}',
            'center': [round(float(centroids[idx][0]), 1), round(float(centroids[idx][1]), 1)],
            'roi': [max(0, x - pad), max(0, y - pad), min(w - 1, x + bw + pad), min(h - 1, y + bh + pad)],
            'hub_area_px': area,
        })
    return rois[:32], round(med_r * 2.0, 2)


def _geometry_report(root, state, anatomy):
    lab = get_lab()
    from PIL import Image
    import numpy as np
    cv2 = lab.cv2
    image = Image.open(state['config']['logo']).convert('RGBA')
    mask = lab.ink_mask(np.array(image))
    dest = root / '02_geometry'
    dest.mkdir(exist_ok=True)
    Image.fromarray(np.uint8(mask > 0) * 255).save(dest / 'observed_ink_mask.png')

    regions = anatomy.get('regions', {}) if isinstance(anatomy, dict) and isinstance(anatomy.get('regions'), dict) else {}
    core_ids = list(regions.get('emblem_core_ids', []))
    _, labels, _, _ = cv2.connectedComponentsWithStats(np.uint8(mask > 0), 8)
    core_mask = np.isin(labels, core_ids).astype(np.uint8) if core_ids else np.uint8(mask > 0)
    if not core_mask.any():
        core_mask = np.uint8(mask > 0)
    core_mask_path = dest / 'emblem_core_mask.png'
    Image.fromarray(core_mask * 255).save(core_mask_path)

    junctions, est_stroke_w = _detect_emblem_junctions(core_mask, cv2, np)
    letter_count = int(state['config']['letter_count'])
    core_comp_count = len(core_ids) if core_ids else int(lab.mask_metrics(core_mask)['components'])
    halo_count = len(anatomy.get('protected_halo_gaps', [])) if isinstance(anatomy, dict) else 0
    split_needed = bool(
        (letter_count >= 2 and core_comp_count < letter_count)
        or len(junctions) > 0
        or (letter_count >= 2 and halo_count > 0)
    )
    split_skill_dir = Path(__file__).resolve().parent.parent / 'skills/logo-stroke-split-4k'
    report = {
        'status': 'MEASURED_SOURCE_READY',
        'source': state['config']['logo'],
        'source_sha256': state['config']['logo_sha256'],
        'source_metrics': lab.mask_metrics(mask),
        'emblem_core_metrics': lab.mask_metrics(core_mask),
        'mask': str(dest / 'observed_ink_mask.png'),
        'emblem_core_mask': str(core_mask_path),
        'ownership_status': 'not_inferred_from_pixels_or_letter_names',
        'split_verified': False,
        'native_render_required': True,
        'reconstructed_hidden_pixels': 0,
        'stroke_split_4k': {
            'required': split_needed,
            'declared_letter_count': letter_count,
            'emblem_core_component_count': core_comp_count,
            'estimated_core_stroke_width_px': est_stroke_w,
            'candidate_junctions': junctions,
            'toolkit_available': split_skill_dir.is_dir(),
            'audit_script': str((split_skill_dir / 'scripts/audit_logo.py').resolve()) if (split_skill_dir / 'scripts/audit_logo.py').is_file() else None,
            'verify_pack_script': str((split_skill_dir / 'scripts/verify_and_pack.py').resolve()) if (split_skill_dir / 'scripts/verify_and_pack.py').is_file() else None,
        },
        'reference_paths': ['references/geometry-morph-contract.md', 'skills/logo-stroke-split-4k/SKILL.md'],
        'limits': 'Source ink measurement is not a completed letter split. Supplied candidate must embody fitted source-to-target geometry; Codex reviews that render separately.',
    }
    path = dest / '02_geometry_report.json'
    write_json(path, report)
    return str(path)


def _failure_codes(qa):
    return {x.get('code') if isinstance(x, dict) else x for x in qa.get('failures', [])}


def _zoom_failure(video, qa, dest):
    from PIL import Image
    lab = get_lab()
    cv2 = lab.cv2
    cap = lab.open_video_capture(video)
    first = next((x for x in qa.get('failures', []) if isinstance(x, dict)), {})
    frame_no = first.get('frame', first.get('frame_index', 0))
    if type(frame_no) is not int:
        frame_no = 0
    frame_no = max(0, frame_no)
    cap.set(cv2.CAP_PROP_POS_FRAMES, frame_no)
    try:
        ok, frame = cap.read()
    finally:
        cap.release()
    if not ok:
        return None
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    ys, xs = lab.np.where(gray < 240)
    h, w = gray.shape
    cx = int(lab.np.median(xs)) if len(xs) else w // 2
    cy = int(lab.np.median(ys)) if len(ys) else h // 2
    x0 = max(0, min(w - 256, cx - 128))
    y0 = max(0, min(h - 256, cy - 128))
    crop = frame[y0:min(h, y0 + 256), x0:min(w, x0 + 256)]
    image = Image.fromarray(cv2.cvtColor(crop, cv2.COLOR_BGR2RGB))
    image.resize((image.width * 4, image.height * 4), Image.Resampling.NEAREST).save(dest)
    return str(dest)


def _apply_v9_qa_gates(state, root, current, qa, out_dir, eval_round=0):
    """Chạy Cổng soi thẩm mỹ VLM (board 3 tầng + 5 trục) và Khóa 4 verify_lesson_compliance()."""
    from . import vlm_critic, feedback_loop
    config = state['config']
    contract_path = state['artifacts'].get('motion_contract')
    contract = load_json(contract_path) if (contract_path and Path(contract_path).is_file()) else {}
    recalled = contract.get('recalled_reflections', []) if isinstance(contract, dict) else []
    arch = contract.get('selected_archetype', {}) if isinstance(contract, dict) else {}
    hard_vetoes = contract.get('hard_vetoes', []) if isinstance(contract, dict) else []
    verdict_input = state['artifacts'].get('visual_verdict_input') or config.get('annotations', {}).get('visual_verdict')

    if 'v8_metrics' in qa:
        vlm_res = vlm_critic.run_vlm_critic(
            out_dir=out_dir,
            video=current,
            target_logo=config['logo'],
            mid_morph_path=state['artifacts'].get('mid_morph_10f'),
            morph_window=config.get('working_morph_window', config['morph_window']),
            selected_archetype=arch,
            hard_vetoes=hard_vetoes,
            recalled_reflections=recalled,
            mode='auto' if config.get('require_vlm_critic') else 'agent_native',
            verdict_input=verdict_input,
        )
        if vlm_res.get('board_path'):
            state['artifacts']['vlm_critic_board'] = vlm_res['board_path']
        if vlm_res.get('request_path'):
            state['artifacts']['vlm_critic_request'] = vlm_res['request_path']
        if vlm_res.get('verdict_path'):
            state['artifacts']['vlm_critic_verdict'] = vlm_res['verdict_path']
    elif verdict_input is not None:
        raw_v = load_json(verdict_input) if isinstance(verdict_input, (str, os.PathLike, Path)) else dict(verdict_input)
        vlm_res = vlm_critic.evaluate_verdict(raw_v)
    else:
        vlm_res = {'status': 'SKIPPED_MOCK_VIDEO', 'passed': None}

    evaluated_verdict = vlm_res if vlm_res.get('passed') is not None else None
    eval_tok = f"{state['job_id']}_r{eval_round}_{'vlm' if evaluated_verdict else 'tech'}"
    compliance = vlm_critic.verify_lesson_compliance(
        recalled,
        qa_report=qa,
        vlm_verdict=evaluated_verdict,
        memory_dir=config['memory_dir'],
        eval_token=eval_tok,
    )
    comp_path = out_dir / 'lesson_compliance.json'
    write_json(comp_path, compliance)
    state['artifacts']['lesson_compliance'] = str(comp_path.resolve())

    existing_codes = _failure_codes(qa)
    changed = False
    if not compliance['passed']:
        for ro in compliance['repeat_offenses']:
            if ro['code'] not in existing_codes:
                qa.setdefault('failures', []).append(dict(ro))
                existing_codes.add(ro['code'])
                changed = True
        qa['passed'] = False

    if vlm_res.get('passed') is False:
        if 'VLM_CRITIC_REJECT' not in existing_codes:
            failed_dims = [x['dimension'] for x in vlm_res.get('failed_dimensions', [])]
            qa.setdefault('failures', []).append({
                'code': 'VLM_CRITIC_REJECT',
                'failed_dimensions': failed_dims,
                'hard_failures': vlm_res.get('hard_failures', []),
                'defect_tags': vlm_res.get('defect_tags', []),
                'min_score': vlm_res.get('min_score'),
                'average_score': vlm_res.get('average_score'),
                'reasons': vlm_res.get('reasons', []),
                'notes': vlm_res.get('notes', ''),
            })
            changed = True
        qa['passed'] = False
        # Tự động ghi nhận bản nháp reflection khi cổng VLM đánh trượt (idempotent theo vòng)
        draft_key = f'vlm_draft_r{eval_round}'
        if state['artifacts'].get('last_vlm_draft_round') != draft_key:
            first_tag = (
                (vlm_res.get('hard_failures') or [None])[0]
                or (vlm_res.get('defect_tags') or [None])[0]
                or ((failed_dims[0] + '_below_8') if failed_dims else 'vlm_visual_reject')
            )
            first_dim = failed_dims[0] if failed_dims else 'brand_identity_and_restraint'
            draft = feedback_loop.record(
                verdict='reject',
                job=root,
                channel=config.get('channel', '@mycky1508'),
                memory_dir=config['memory_dir'],
                defect_tag=first_tag,
                root_cause='; '.join(vlm_res.get('reasons', [])) or 'VLM Visual Critic gate rejection',
                rule=vlm_res.get('notes') or f'Fix {first_tag} on {first_dim} so all 5 VLM rubric axes score >= 8.0 (avg >= 8.5).',
                verification_hook=f'vlm_critic:{first_dim}:{first_tag}',
            )
            state['artifacts']['last_vlm_draft_round'] = draft_key
            state['artifacts']['draft_reflection_id'] = draft.get('reflection_id')
    elif vlm_res.get('passed') is True:
        qa['vlm_critic_passed'] = True
        changed = True

    if changed:
        write_json(out_dir / 'qa.json', qa)
    return vlm_res


def _candidate_qa(path, state, root):
    from . import self_critique, repair_planner
    config = state['config']
    current = state['artifacts'].get('working_candidate') or config['candidate']
    context = {
        'target_logo': config['logo'],
        'expected_counters': config['annotations'].get('expected_counters'),
        'require_blank': config['require_blank'],
    }
    state['artifacts']['working_candidate'] = str(current)
    initial_out = root / '04_morph_qa'
    initial_out.mkdir(exist_ok=True)
    qa = self_critique.analyze_video(
        current,
        out_dir=initial_out,
        morph_window=config.get('working_morph_window', config['morph_window']),
        **context,
    )
    write_json(initial_out / 'qa.json', qa)
    state['artifacts']['candidate_qa'] = str(initial_out / 'qa.json')
    if (initial_out / 'mid_morph_10f.png').is_file():
        state['artifacts']['mid_morph_10f'] = str((initial_out / 'mid_morph_10f.png').resolve())
    rounds = max((x.get('round', 0) for x in state['repair_history']), default=0)
    vlm_res = _apply_v9_qa_gates(state, root, current, qa, initial_out, eval_round=rounds)
    if qa.get('passed') and vlm_res.get('status') == 'AWAITING_VISUAL_CRITIC' and config.get('require_vlm_critic'):
        state['status'] = 'AWAITING_VISUAL_CRITIC'
        return None, qa
    while not qa.get('passed'):
        plan = repair_planner.plan_repairs(qa, state['repair_history'], max_rounds=3)
        plan_path = initial_out / f'repair_plan_{rounds + 1}.json'
        write_json(plan_path, plan)
        state['artifacts']['repair_plan'] = str(plan_path)
        if plan.get('status') == 'ESCALATED_TO_USER' or rounds >= 3 or not plan.get('actions'):
            state['status'] = 'ESCALATED_TO_USER'
            zoom = _zoom_failure(current, qa, initial_out / 'failure_zoom_4x.png')
            if zoom:
                state['artifacts']['failure_zoom_4x'] = zoom
            return None, qa
        rounds += 1
        action = plan['actions'][0]
        attempt = {
            **action,
            'code': action.get('code', 'UNKNOWN'),
            'prescription': action.get('prescription', 'unknown'),
            'fingerprint': action.get('fingerprint', 'missing'),
            'parameters': action.get('parameters', {}),
            'status': 'planned',
            'round': rounds,
            'input': current,
        }
        state['repair_history'].append(attempt)
        _save(path, state)
        result = repair_planner.execute_repair(current, action, initial_out / f'repair_{rounds}', qa_context=context)
        if result.get('status') in ['NEEDS_RENDER_INPUT', 'NEEDS_AUDIO_PLAN'] or not result.get('output'):
            attempt['status'] = 'needs_render_input' if result.get('status') in ['NEEDS_RENDER_INPUT', 'NEEDS_AUDIO_PLAN'] else 'failed'
            attempt['result'] = result
            state['status'] = 'NEEDS_RENDER_INPUT' if result.get('status') in ['NEEDS_RENDER_INPUT', 'NEEDS_AUDIO_PLAN'] else 'RUNNING'
            if state['status'] == 'NEEDS_RENDER_INPUT':
                return None, qa
            continue
        repaired = str(result['output'])
        state['artifacts']['visual_verdict_input'] = None
        after_out = initial_out / f'recheck_{rounds}'
        adjusted = result.get('report', {}).get('morph_window')
        working_window = [adjusted['start_frame'], adjusted['end_frame']] if adjusted and 'start_frame' in adjusted and 'end_frame' in adjusted else None
        after = self_critique.analyze_video(repaired, out_dir=after_out, morph_window=working_window, **context)
        config['working_morph_window'] = working_window
        vlm_res = _apply_v9_qa_gates(state, root, repaired, after, after_out, eval_round=rounds)
        fixed = action['code'] not in _failure_codes(after)
        attempt['status'] = 'success' if fixed else 'failed'
        attempt['output'] = repaired
        attempt['before_codes'] = sorted(_failure_codes(qa))
        attempt['after_codes'] = sorted(_failure_codes(after))
        current = repaired
        state['artifacts']['working_candidate'] = current
        qa = after
        write_json(after_out / 'qa.json', qa)
        state['artifacts']['candidate_qa'] = str(after_out / 'qa.json')
        if (after_out / 'mid_morph_10f.png').is_file():
            state['artifacts']['mid_morph_10f'] = str((after_out / 'mid_morph_10f.png').resolve())
        _save(path, state)
        if qa.get('passed') and vlm_res.get('status') == 'AWAITING_VISUAL_CRITIC' and config.get('require_vlm_critic'):
            state['status'] = 'AWAITING_VISUAL_CRITIC'
            return None, qa
    state['artifacts']['verified_candidate'] = str(current)
    state['artifacts']['verified_candidate_sha256'] = file_sha256(current)
    return current, qa


def _record_memory(state):
    from .memory_store import MemoryStore
    anatomy = load_json(state['artifacts']['anatomy'])
    contract = load_json(state['artifacts']['motion_contract'])
    qa = load_json(state['artifacts']['candidate_qa'])
    delivery = load_json(state['artifacts']['delivery_qa'])
    if not qa.get('passed') or not delivery.get('passed'):
        raise ValueError('Memory requires candidate and delivery QA passes')
    chosen = state['config']['selected_candidate']
    candidate = next((x for x in contract.get('candidates', []) if x['id'] == chosen), None)
    if candidate is None:
        raise ValueError('Selected candidate is not in contract')
    metrics = qa.get('metrics', {})
    final_iou = metrics.get('target_lockup_iou')
    if isinstance(final_iou, dict):
        final_iou = final_iou.get('value', final_iou.get('iou'))
    record = {
        'job_id': state['job_id'],
        'anatomy': anatomy,
        'letters': state['config']['letters'],
        'archetype_id': contract.get('selected_archetype', {}).get('id') if isinstance(contract.get('selected_archetype'), dict) else None,
        'formula_ids': candidate['formula_ids'],
        'final_iou': final_iou,
        'repair_history': state['repair_history'],
        'qa_passed': True,
        'validation_status': 'technical_qa_with_pending_visual_review' if qa.get('pending_reviews') else 'technical_qa_only',
        'client_validated': False,
        'visual_acceptance': 'pending',
        'formula_selection_status': 'proposal_not_independently_proven_by_pixel_metrics',
        'pending_reviews': qa.get('pending_reviews', []),
        'unmeasured_sensors': [k for k, v in metrics.items() if isinstance(v, dict) and v.get('status', '').startswith(('PENDING', 'SKIPPED'))],
        'output': state['artifacts']['delivery_video'],
        'delivery_qa': state['artifacts']['delivery_qa'],
    }
    return MemoryStore(state['config']['memory_dir']).record_success(record)


def run_job(job, selection=None, candidate=None, visual_verdict=None):
    path = _job_file(job)
    with _job_lock(path):
        state = validate_state(load_json(path))
        root = path.parent
        config = state['config']
        if state['status'] == 'COMPLETED':
            return summary(path, state)
        if file_sha256(config['logo']) != config['logo_sha256']:
            raise ValueError('Source logo changed since init; create a new job')
        if state['status'] == 'ESCALATED_TO_USER':
            return summary(path, state)
        if candidate is not None:
            v = Path(candidate).resolve()
            if not v.is_file():
                raise ValueError('Resumed candidate does not exist')
            config['candidate'] = str(v)
            config['working_morph_window'] = None
            state['artifacts']['working_candidate'] = str(v)
            state['artifacts']['visual_verdict_input'] = None
            state['stage'] = min(state['stage'], 3)
        if visual_verdict is not None:
            vp = Path(visual_verdict).resolve()
            if not vp.is_file():
                raise ValueError('Visual verdict JSON does not exist')
            state['artifacts']['visual_verdict_input'] = str(vp)
            state['stage'] = min(state['stage'], 3)
        if selection is not None:
            contract = load_json(state['artifacts'].get('motion_contract', ''))
            if selection not in [x['id'] for x in contract.get('candidates', [])]:
                raise ValueError('Unknown candidate selection')
            config['selected_candidate'] = selection
        state['status'] = 'RUNNING'
        state['error'] = None
        _event(state, 'Run/resume requested')
        _save(path, state)
        try:
            if state['stage'] < 1:
                from .anatomy_vision import analyze_logo
                out = root / '01_anatomy'
                report = analyze_logo(config['logo'], out_dir=out, letters=config['letters'], annotations=config['annotations'])
                report_path = out / '01_anatomy_report.json'
                write_json(report_path, report)
                state['artifacts']['anatomy'] = str(report_path)
                state['stage'] = 1
                _event(state, 'Measured actual source anatomy and partitioned V8 regions')
                _save(path, state)
            if state['stage'] < 2:
                anatomy = load_json(state['artifacts']['anatomy'])
                state['artifacts']['geometry'] = _geometry_report(root, state, anatomy)
                state['stage'] = 2
                _event(state, 'Measured source ink and stroke-split junction hubs; native ownership remains a render prerequisite')
                _save(path, state)
            if state['stage'] < 3:
                from .formula_router import route_formulas
                from .preflight import render_active_brief_markdown
                anatomy_data = load_json(state['artifacts']['anatomy'])
                channel = config.get('channel', '@mycky1508')
                contract = route_formulas(
                    anatomy_data,
                    memory_dir=config['memory_dir'],
                    letters=config['letters'],
                    out_dir=root / '03_contract',
                    channel=channel,
                    record_recall=True,
                    job_id=state['job_id'],
                )
                cp = root / '03_contract/03_motion_contract.json'
                write_json(cp, contract)
                state['artifacts']['motion_contract'] = str(cp)
                bp = root / '03_contract/03_active_brief_FOR_AGENT.md'
                bp.write_text(render_active_brief_markdown(anatomy_data, contract, channel=channel), encoding='utf-8', newline='\n')
                state['artifacts']['active_brief'] = str(bp)
                state['stage'] = 3
                _event(state, 'Classified V8/V9 archetype, applied channel taste & recalled reflections, and wrote <=60-line active brief')
                _save(path, state)
            contract = load_json(state['artifacts']['motion_contract'])
            if state['mode'] == 'ideation' and not config['selected_candidate']:
                state['status'] = 'AWAITING_USER_SELECTION'
                _event(state, 'Ideation stopped after stage3 without rendering')
                _save(path, state)
                return summary(path, state)
            if not config['selected_candidate']:
                if not contract.get('candidates'):
                    raise ValueError('No anatomy-compatible candidate; inspect contract')
                config['selected_candidate'] = contract['candidates'][0]['id']
            if not config['candidate']:
                state['status'] = 'AWAITING_RENDER_INPUT'
                _event(state, 'Provide a fitted candidate; no font/artwork substitution or fake render')
                _save(path, state)
                return summary(path, state)
            if state['stage'] < 4:
                video, qa = _candidate_qa(path, state, root)
                if video is None:
                    _event(state, 'Stopped for localized repair/render evidence')
                    _save(path, state)
                    return summary(path, state)
                state['stage'] = 4
                _event(state, 'Actual decoded candidate passed measured sensors; visual acceptance separate')
                _save(path, state)
            if state['stage'] < 5:
                from .tiktok_packager import package_single
                if file_sha256(state['artifacts']['verified_candidate']) != state['artifacts'].get('verified_candidate_sha256'):
                    raise ValueError('Verified candidate changed after QA; supply the new candidate through resume')
                delivery = package_single(
                    state['artifacts']['verified_candidate'],
                    root / '05_delivery',
                    target=config['target'],
                    letters=config['letter_count'],
                    metadata={'letters': config['letters']},
                )
                if not delivery.get('passed'):
                    raise ValueError('Delivery packaging did not pass')
                state['artifacts']['delivery_video'] = str(delivery['output'])
                state['artifacts']['delivery_qa'] = str(delivery['delivery_qa'])
                state['artifacts']['safezone_qa'] = str(delivery['safezone_qa'])
                state['stage'] = 5
                _event(state, 'Published verified local delivery and safe-zone proof')
                _save(path, state)
            if state['stage'] < 6:
                record = _record_memory(state)
                rp = root / '06_memory_receipt.json'
                write_json(rp, record)
                state['artifacts']['memory_receipt'] = str(rp)
                state['stage'] = 6
            state['status'] = 'COMPLETED'
            _event(state, 'Six technical stages completed; client/visual approval not inferred')
            _save(path, state)
        except Exception as exc:
            state['status'] = 'FAILED'
            state['error'] = {'type': type(exc).__name__, 'message': str(exc)}
            _event(state, 'Stopped with actionable error; prior reports retained')
            _save(path, state)
            raise
        return summary(path, state)


class JsonParser(argparse.ArgumentParser):
    def error(self, message):
        raise ValueError(message)


def main(argv=None):
    args_in = list(sys.argv[1:] if argv is None else argv)
    if args_in and args_in[0] == 'supreme':
        from .supreme_engine import main as supreme_main
        return supreme_main(args_in[1:])
    parser = JsonParser(description=__doc__)
    sub = parser.add_subparsers(dest='command', required=True)
    sub.add_parser('capabilities')
    a = sub.add_parser('init')
    a.add_argument('--logo', required=True)
    a.add_argument('--out', required=True)
    a.add_argument('--candidate')
    a.add_argument('--letters', default='')
    a.add_argument('--letter-count', type=int, choices=[1, 2])
    a.add_argument('--mode', choices=['auto', 'ideation'], default='auto')
    a.add_argument('--target', choices=['tiktok', 'capcut'], default='capcut')
    a.add_argument('--memory-dir')
    a.add_argument('--annotations')
    a.add_argument('--morph-window', nargs=2, type=int)
    a.add_argument('--channel', default='@mycky1508')
    a.add_argument('--require-vlm-critic', action='store_true')
    for name in ['run', 'resume']:
        a = sub.add_parser(name)
        a.add_argument('--job', required=True)
        a.add_argument('--selection')
        a.add_argument('--candidate')
        a.add_argument('--visual-verdict')
    a = sub.add_parser('status')
    a.add_argument('--job', required=True)
    a = sub.add_parser('record-memory')
    a.add_argument('--job', required=True)
    a = sub.add_parser('lookup')
    a.add_argument('--job', required=True)
    a.add_argument('--candidate', required=True)
    a = sub.add_parser('compile-reel')
    a.add_argument('--jobs', required=True, help='Comma-separated job_state paths')
    a.add_argument('--out', required=True)
    args = parser.parse_args(argv)
    if args.command == 'capabilities':
        return {
            'version': VERSION,
            'engine_version': '9.0.0-self-learning-vlm-critic',
            'legacy_job_schema': VERSION,
            'supreme_entry': 'python agent/orchestrator.py supreme capabilities',
            'commands': ['supreme', 'init', 'run', 'status', 'resume', 'compile-reel', 'record-memory', 'lookup'],
            'v9_entrypoints': ['python3 -m agent.preflight', 'python3 -m agent.vlm_critic', 'python3 -m agent.feedback_loop'],
            'workflow': 'CLI JSON first; preflight active brief (<=60 lines) + VLM 3-row visual critic + feedback_loop learning',
            'render_boundary': 'Provide actual fitted candidate; missing render stops explicitly',
            'validation': 'Measured technical QA + VLM 5-axis visual critic (api or zero-key agent_native) + verify_lesson_compliance',
            'reference_paths': [],
        }
    if args.command == 'init':
        return init_job(
            args.logo,
            args.out,
            args.candidate,
            args.letters,
            args.mode,
            args.target,
            args.memory_dir,
            load_json(args.annotations) if args.annotations else None,
            args.letter_count,
            args.morph_window,
            channel=args.channel,
            require_vlm_critic=args.require_vlm_critic,
        )
    if args.command in ['run', 'resume']:
        return run_job(args.job, args.selection, args.candidate, visual_verdict=args.visual_verdict)
    if args.command == 'status':
        return summary(args.job)
    if args.command == 'lookup':
        return lookup_candidate(args.job, args.candidate)
    if args.command == 'record-memory':
        path = _job_file(args.job)
        with _job_lock(path):
            state = validate_state(load_json(path))
            if state['status'] != 'COMPLETED':
                raise ValueError('Only completed technical jobs can enter success memory')
            record = _record_memory(state)
        return {'status': 'RECORDED', 'job_id': state['job_id'], 'memory': record}
    if args.command == 'compile-reel':
        from .tiktok_packager import compile_reel
        paths = [x.strip() for x in args.jobs.split(',') if x.strip()]
        jobs = []
        for p in paths:
            state = validate_state(load_json(_job_file(p)))
            if state['status'] != 'COMPLETED':
                raise ValueError('Only completed, packaged jobs can enter reel')
            jobs.append({'output': state['artifacts']['delivery_video'], 'letters': state['config']['letters']})
        result = compile_reel(jobs, args.out)
        return {'status': 'COMPLETED' if result.get('passed') else 'FAILED', 'reports': result, 'references_to_read': []}


if __name__ == '__main__':
    try:
        result = main()
        print(json.dumps(result, ensure_ascii=False, separators=(',', ':'), allow_nan=False))
    except (ValueError, OSError, KeyError, TypeError, RuntimeError, ImportError, subprocess.SubprocessError) as exc:
        print(json.dumps({'status': 'ERROR', 'error': type(exc).__name__, 'message': str(exc)}, ensure_ascii=False, separators=(',', ':')), file=sys.stderr)
        sys.exit(2)
