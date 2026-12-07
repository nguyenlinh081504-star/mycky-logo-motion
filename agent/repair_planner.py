"""Bounded, auditable repair prescriptions backed by actual legacy operations and V8 Zero-Drift rules."""
from __future__ import annotations

import hashlib
import json
import math
import subprocess
from argparse import Namespace
from pathlib import Path

from .common import get_lab, write_json
from .self_critique import analyze_video


def _fingerprint(code, prescription, parameters):
    payload = json.dumps({'code': code, 'prescription': prescription, 'parameters': parameters},
                         sort_keys=True, separators=(',', ':'), allow_nan=False)
    return hashlib.sha256(payload.encode('utf8')).hexdigest()


def _history_actions(history):
    for record in history or []:
        if not isinstance(record, dict):
            continue
        action = record.get('action', record)
        if isinstance(action, dict) and action.get('fingerprint'):
            yield dict(action, status=record.get('status', action.get('status', 'FAILED')),
                       passed=record.get('passed', action.get('passed')))
        for child in record.get('actions', []):
            if isinstance(child, dict):
                yield dict(child, status=child.get('status', record.get('status', 'FAILED')))


def _evidence(qa):
    """Save a 4x nearest-pixel crop of the exact failing decoded frame."""
    lab = get_lab()
    from PIL import Image
    video = qa.get('video')
    if not video or not Path(video).is_file():
        return []
    references = qa.get('reference_paths', [])
    destination = Path(references[0]).parent if references else Path(video).parent
    failures = qa.get('failures', [])
    if not failures:
        return []
    cap = lab.open_video_capture(video)
    frames = {max(0, min(int(item.get('frame', 0)), int(qa.get('frames', 1)) - 1)): [] for item in failures}
    for item in failures:
        f = max(0, min(int(item.get('frame', 0)), int(qa.get('frames', 1)) - 1))
        frames[f].append(item.get('code', 'UNKNOWN'))
    result, index = [], 0
    try:
        while True:
            ok, frame = cap.read()
            if not ok:
                break
            if index in frames:
                gray = lab.cv2.cvtColor(frame, lab.cv2.COLOR_BGR2GRAY)
                points = lab.cv2.findNonZero(lab.np.uint8(gray < 250))
                if points is None:
                    h, w = frame.shape[:2]
                    x, y, bw, bh = max(0, w // 2 - 64), max(0, h // 2 - 64), min(128, w), min(128, h)
                else:
                    x, y, bw, bh = map(int, lab.cv2.boundingRect(points))
                h, w = frame.shape[:2]
                crop = frame[max(0, y - 12):min(h, y + bh + 12), max(0, x - 12):min(w, x + bw + 12)]
                image = Image.fromarray(lab.cv2.cvtColor(crop, lab.cv2.COLOR_BGR2RGB))
                image = image.resize((image.width * 4, image.height * 4), Image.Resampling.NEAREST)
                destination.mkdir(parents=True, exist_ok=True)
                codes = '-'.join(sorted(set(frames[index])))
                path = destination / f'escalation_{codes}_f{index:06d}_4x.png'
                image.save(path)
                result.append(str(path.resolve()))
            index += 1
            if index > max(frames):
                break
    finally:
        cap.release()
    return result


def _forbid_sdf_for_ghosting(qa):
    """Khóa cấm SDF trên GHOSTING_DETECTED khi logo có khoang âm kín, thân thẳng hoặc chưa xác minh không khoang âm."""
    samples = qa.get('metrics', {}).get('counter_stability', {}).get('samples', [])
    if any(isinstance(s, dict) and int(s.get('counters', 0)) > 0 for s in samples):
        return True
    expected = qa.get('qa_context', {}).get('expected_counters')
    if isinstance(expected, int) and expected > 0:
        return True
    flags = qa.get('dna_flags', {})
    if isinstance(flags, dict) and (flags.get('has_closed_counters') or flags.get('is_high_contrast_serif')):
        return True
    if flags.get('explicitly_no_counters_no_stems') is True:
        return False
    return True


def plan_repairs(qa, history=None, max_rounds=3):
    if isinstance(max_rounds, bool) or not isinstance(max_rounds, int) or max_rounds < 1:
        raise ValueError('max_rounds must be a positive integer (at most 3 is enforced).')
    max_rounds = min(3, max_rounds)
    history = list(history or [])
    previous = list(_history_actions(history))
    failed = {(a.get('code'), a['fingerprint']) for a in previous
              if a.get('passed') is not True and str(a.get('status', '')).upper() not in {'PASS', 'REPAIRED', 'SUCCESS'}}
    rounds = len({item.get('round', i + 1) for i, item in enumerate(history)})
    failures = qa.get('failures', [])
    if not failures:
        return {'status': 'PASS', 'actions': [], 'round': rounds, 'reference_paths': [],
                'visual_acceptance': qa.get('visual_acceptance', 'PENDING')}
    actions, exhausted = [], []
    for failure in failures:
        code = failure.get('code') if isinstance(failure, dict) else failure
        variants = []
        if code == 'MORPH_TOO_FAST':
            window = qa.get('morph_window', {})
            duration = window.get('duration_s', qa.get('metrics', {}).get('morph_duration_check', {}).get('duration_s'))
            if isinstance(duration, (int, float)) and math.isfinite(duration) and duration > 0:
                factor = min(5., max(1.5, 1.10 / duration))
                parameters = {'start_frame': window.get('start_frame'), 'end_frame': window.get('end_frame'),
                              'factor': factor, 'fps': qa.get('fps', 60), 'crf': 12,
                              'method': 'sdf', 'duration_basis_s': duration}
                variants = [('retime-morph', parameters, True)]
            else:
                variants = [('render-active-morph', {'minimum_duration_s': 1.10,
                            'reason': 'No measurable active morph window to retime.'}, False)]
        elif code in {'F000_NOT_BLANK', 'TWO_TONE_WHITE_BG'}:
            blank = qa.get('metrics', {}).get('entry_blank_check', {}).get('f000_ink_px') == 0
            variants = [('pack-tiktok', {'max_box': 650, 'center_x': 540, 'center_y': 820,
                         'fps': 60, 'crf': 12, 'letters': 1,
                         'f_hold': 0 if blank else min(21, max(1, qa.get('frames', 2) - 1)),
                         'background': '#FFFFFF', 'color_mode': 'preserve_ink'}, True)]
        elif code == 'GHOSTING_DETECTED':
            render_mode = 'native_vector_only' if _forbid_sdf_for_ghosting(qa) else 'native_vector_or_sdf'
            variants = [('rerender-native', {'render_mode': render_mode,
                         'forbidden': ['minterpolate', 'alpha_crossfade', 'sdf_on_closed_counters'],
                         'window': failure.get('window', qa.get('morph_window')) if isinstance(failure, dict) else qa.get('morph_window')}, False)]
        elif code == 'COUNTER_COLLAPSE':
            variants = [('pair-counter-anchors', {'operation': 'pair', 'protocol': 'b_counter_example',
                         'separate_outer_and_each_counter': True, 'window': failure.get('window') if isinstance(failure, dict) else None}, False)]
        elif code == 'ORPHAN_FRINGE':
            details = failure.get('details', {}) if isinstance(failure, dict) else {}
            models = ['linear', 'local_cubic', 'run_identity']
            current = details.get('boundary_model', details.get('current_model', 'linear'))
            upgrades = models[models.index(current) + 1:] if current in models else models[1:]
            for model in upgrades:
                variants.append(('upgrade-local-boundary', {'boundary_model': model,
                                  'junction': details.get('junction', details.get('junction_id')),
                                  'upgrade_path': ['linear', 'local_cubic', 'run_identity']}, False))
        elif code in {'TELEPORT_SWAP_JUMP', 'LOW_TARGET_IOU'}:
            variants = [('densify-anchor-correspondence', {'anchor_density_multiplier': density,
                         'lock_original_target': True,
                         'window': failure.get('window', qa.get('morph_window')) if isinstance(failure, dict) else qa.get('morph_window')}, False)
                        for density in (2, 4, 8)]
        elif code == 'OPENING_FREEZE':
            variants = [('rerender-entry', {'maximum_frozen_frames': 6, 'f000_blank': True,
                         'entry_motion_from_frame': 1}, False)]
        elif code == 'STEM_BOWL_WHITE_SEAM':
            variants = [('increase-polar-overlap', {'min_overlap_px': 18, 'origin_inside_stem': True}, False)]
        elif code == 'UNEQUAL_OPENING_LETTERS':
            variants = [('lock-equal-opening-font', {'font': 'SPOTIFYMIXUI BOLD.TTF', 'cap_height_px': 290, 'shared_baseline': True}, False)]
        elif code == 'TV_RANGE_WHITE_CLIP':
            variants = [('reencode-full-range-bt709', {
                'vf': 'scale=in_range=full:out_range=full',
                'color_range': 'pc',
                'colorspace': 'bt709',
                'crf': 3,
            }, True)]
        elif str(code).startswith('REPEAT_OFFENSE:'):
            details = (failure.get('details') if isinstance(failure.get('details'), dict) else failure) if isinstance(failure, dict) else {}
            ref_id = str(code).split(':', 1)[1]
            rule_txt = details.get('transferable_rule') or ''
            variants = [('enforce-recalled-reflection', {
                'priority': 'CRITICAL',
                'banner': f"[CRITICAL REPEAT OFFENSE] Violated recalled reflection {ref_id}: {rule_txt}".strip(),
                'reflection_id': ref_id,
                'defect_tag': details.get('defect_tag'),
                'mandatory_rule': details.get('transferable_rule'),
                'verification_hook': details.get('verification_hook'),
            }, False)]
        elif code == 'VLM_CRITIC_REJECT':
            details = (failure.get('details') if isinstance(failure.get('details'), dict) else failure) if isinstance(failure, dict) else {}
            variants = [('fix-vlm-visual-defects', {
                'defect_tags': details.get('defect_tags', []),
                'hard_failures': details.get('hard_failures', []),
                'frame_indices': details.get('frame_indices', []),
                'min_dimension': details.get('min_dimension'),
                'min_score': details.get('min_score'),
                'average_score': details.get('average_score'),
            }, False)]
        else:
            variants = [('request-render-input', {'reason': 'No validated automatic operator for ' + str(code)}, False)]
        selected = None
        for prescription, parameters, automatic in variants:
            fingerprint = _fingerprint(code, prescription, parameters)
            if (code, fingerprint) not in failed:
                selected = {'code': code, 'prescription': prescription, 'parameters': parameters,
                            'fingerprint': fingerprint, 'automatic': automatic}
                if str(code).startswith('REPEAT_OFFENSE:'):
                    selected['priority'] = 'CRITICAL'
                    selected['banner'] = parameters.get('banner')
                    selected['details'] = parameters.get('banner')
                break
        if selected is None:
            exhausted.append(code)
        else:
            actions.append(selected)
    # Khóa 3 V9: Đẩy mọi lỗi tái phạm REPEAT_OFFENSE lên dòng đầu tiên của repair_plan
    actions.sort(key=lambda a: (0 if str(a.get('code', '')).startswith('REPEAT_OFFENSE:') else 1))
    if rounds >= max_rounds or exhausted:
        return {'status': 'ESCALATED_TO_USER', 'actions': [], 'round': rounds,
                'reason': 'Repair round limit reached.' if rounds >= max_rounds else 'Available prescription already failed; never repeat it.',
                'exhausted_codes': exhausted, 'failures': failures, 'reference_paths': _evidence(qa)}
    plan_out = {'status': 'REPAIR_PLANNED', 'actions': actions, 'round': rounds + 1, 'reference_paths': [],
                'requires_render_input': any(not a['automatic'] for a in actions)}
    if actions and str(actions[0].get('code', '')).startswith('REPEAT_OFFENSE:'):
        plan_out['critical_banner'] = actions[0].get('banner')
    return plan_out


def _unique_output(out, stem):
    candidate, version = out / (stem + '.mp4'), 1
    while (candidate.exists() or candidate.with_suffix('.qa.json').exists() or
           (out / (candidate.stem + '_result.json')).exists() or
           (out / (candidate.stem + '_recheck')).exists()):
        version += 1
        candidate = out / f'{stem}_v{version}.mp4'
    return candidate


def _reencode_full_range_bt709(source, target, meta, parameters):
    """Chuẩn hóa nền trắng TV-range (230..254 -> 255) và xuất full-range BT.709 (-color_range pc)."""
    lab = get_lab()
    cap = lab.open_video_capture(source)
    width, height = int(meta['width']), int(meta['height'])
    fps = float(meta['fps'])
    crf = int(parameters.get('crf', 3))
    vf = str(parameters.get('vf', 'scale=in_range=full:out_range=full'))
    cmd = [
        lab.executable('ffmpeg'), '-v', 'error', '-nostdin',
        '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{width}x{height}', '-r', str(fps), '-i', 'pipe:0',
    ]
    if meta.get('audio'):
        cmd += ['-i', str(source), '-map', '0:v:0', '-map', '1:a:0', '-c:a', 'copy']
    else:
        cmd += ['-an']
    cmd += [
        '-vf', vf,
        '-color_range', str(parameters.get('color_range', 'pc')),
        '-colorspace', str(parameters.get('colorspace', 'bt709')),
        '-color_primaries', 'bt709',
        '-color_trc', 'bt709',
        '-c:v', 'libx264', '-preset', 'medium', '-crf', str(crf),
        '-pix_fmt', 'yuv420p', '-movflags', '+faststart', str(target),
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    frames_written = 0
    try:
        while True:
            ok, frame = cap.read()
            if not ok:
                break
            norm = lab.pure_white_normalize_bgr(frame)
            proc.stdin.write(lab.np.ascontiguousarray(norm).tobytes())
            frames_written += 1
        proc.stdin.close()
        err = proc.stderr.read().decode('utf8', 'replace')
        proc.stderr.close()
        if proc.wait() != 0:
            raise RuntimeError('reencode-full-range-bt709 failed: ' + err)
    finally:
        cap.release()
    return {'command': 'reencode-full-range-bt709', 'frames': frames_written, 'color_range': 'pc', 'colorspace': 'bt709', 'crf': crf}


def execute_repair(video, prescription, out_dir, qa_context=None):
    """Execute actual SDF/pack/full-range operations and measure their decoded output."""
    if not isinstance(prescription, dict):
        raise ValueError('prescription must be a planned action object.')
    action = prescription.get('prescription')
    parameters = dict(prescription.get('parameters', {}))
    json.dumps(parameters, allow_nan=False)
    if action not in {'retime-morph', 'pack-tiktok', 'reencode-full-range-bt709'}:
        return {'output': None, 'status': 'NEEDS_RENDER_INPUT', 'report': {
                'passed': False, 'code': prescription.get('code'), 'prescription': action,
                'parameters': parameters, 'reason': 'Provide original vector/contour geometry and renderer command to perform and recheck this prescription.'}}
    lab = get_lab()
    source = Path(video).resolve()
    out = Path(out_dir).resolve()
    context = dict(qa_context or {})
    original = context.get('qa', context)
    inherited = dict(original.get('qa_context', {}))
    for key in ('target_logo', 'expected_counters', 'require_blank'):
        if key in context:
            inherited[key] = context[key]
    kwargs = {key: inherited[key] for key in ('target_logo', 'expected_counters', 'require_blank') if key in inherited}
    meta = lab.probe(source)
    if action == 'retime-morph' and meta['audio']:
        return {'output': None, 'status': 'NEEDS_AUDIO_PLAN', 'report': {'passed': False,
                'reason': 'SDF retime changes one frame window. Supply a silent source and an explicit segment audio plan; source audio was not discarded.'}}
    out.mkdir(parents=True, exist_ok=True)
    target = _unique_output(out, 'repair_' + action.replace('-', '_'))
    try:
        if action == 'retime-morph':
            args = Namespace(input=str(source), output=str(target), start_frame=parameters.get('start_frame'),
                             end_frame=parameters.get('end_frame'), factor=parameters.get('factor'),
                             fps=parameters.get('fps', 60), crf=parameters.get('crf', 12), qa_json=None)
            operation = lab.retime_morph(args)
            new_end = args.start_frame + operation['morph_out_frames']
            kwargs['morph_window'] = {'start_frame': args.start_frame, 'end_frame': new_end}
        elif action == 'reencode-full-range-bt709':
            operation = _reencode_full_range_bt709(source, target, meta, parameters)
        else:
            args = Namespace(input=str(source), output=str(target), max_box=parameters.get('max_box', 650),
                             center_x=parameters.get('center_x', 540), center_y=parameters.get('center_y', 820),
                             f_hold=parameters.get('f_hold', 0), letters=parameters.get('letters', 1),
                             fps=parameters.get('fps', 60), crf=parameters.get('crf', 12),
                             capcut=context.get('target') == 'capcut', fade_out_frames=0, qa_json=None)
            operation = lab.pack_tiktok(args)
            kwargs['require_blank'] = True
        recheck = analyze_video(target, out_dir=out / (target.stem + '_recheck'), **kwargs)
        recheck['repair_operation'] = operation
        status = 'PASS' if recheck['passed'] else 'FAILED'
        result = {'output': str(target), 'report': recheck, 'status': status,
                  'fingerprint': prescription.get('fingerprint'), 'code': prescription.get('code')}
    except (ValueError, OSError, RuntimeError, subprocess.SubprocessError) as error:
        result = {'output': str(target) if target.is_file() else None, 'status': 'FAILED',
                  'report': {'passed': False, 'error': str(error), 'prescription': action},
                  'fingerprint': prescription.get('fingerprint'), 'code': prescription.get('code')}
    write_json(out / (target.stem + '_result.json'), result)
    return result
