"""V9 Independent VLM Visual Critic Gate & Lesson Compliance Verifier (API + Zero-Key Agent-Native modes)."""
from __future__ import annotations

import argparse
import base64
import json
import math
import os
from pathlib import Path
import sys
import urllib.request

if __package__ in (None, ''):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
    __package__ = 'agent'

from .common import get_lab, load_json, write_json
from .memory_store import MemoryStore, validate_finite

RUBRIC_SPECS = [
    {
        'dimension': 'stroke_cleanliness',
        'question': 'Các thân thẳng (D, A, H, B) có thẳng tắp không? Đường cong có mượt không hay bị gợn cao su/răng cưa/vạch tách trắng?',
        'hard_failures': ['rubber_sdf_edge', 'white_seam_split', 'jagged_contour'],
    },
    {
        'dimension': 'junction_and_halo_clarity',
        'question': 'Tại giao điểm và khe cắt âm, nét có sạch không? Có dính cục đen, thò mẩu thừa hay tai serif đáy không có trong logo gốc không?',
        'hard_failures': ['black_blob_overlap', 'extra_unrequested_serif', 'broken_halo_gap'],
    },
    {
        'dimension': 'logical_sequence_and_causality',
        'question': 'Thứ tự thu/vẽ có logic nguyên nhân–kết quả không (chân trụ thu gọn xong 100% rồi nét ngang mới chạy; vòng vẽ đúng 1 chiều mượt mà)?',
        'hard_failures': ['abrupt_vanish', 'wrong_reveal_order', 'teleport_jump', 'early_swash_before_pull_complete'],
    },
    {
        'dimension': 'composition_and_breathing_room',
        'question': 'Hai chữ mở đầu có cân đối không? Khoảng thở giữa monogram, khung bao và wordmark có sang trọng, đúng tâm Safe Box không?',
        'hard_failures': ['unequal_opening_letters', 'cramped_lockup', 'off_center_framing'],
    },
    {
        'dimension': 'brand_identity_and_restraint',
        'question': 'Frame cuối có khớp 100% thần thái logo đích không? Có giữ 0% bounce luxury và wordmark fade-lift tinh tế thay vì hiệu ứng rẻ tiền không?',
        'hard_failures': ['identity_drift', 'cheap_horizontal_blur_wordmark', 'unwanted_bounce'],
    },
]

DIMENSION_NAMES = tuple(item['dimension'] for item in RUBRIC_SPECS)
KNOWN_HARD_FAILURES = {hf for item in RUBRIC_SPECS for hf in item['hard_failures']}


def _to_pil_rgb(item, Image, cv2, np):
    if isinstance(item, Image.Image):
        if item.mode == 'RGBA':
            arr = np.asarray(item).astype(np.float32)
            rgb = arr[:, :, :3] * (arr[:, :, 3:4] / 255.0) + 255.0 * (1.0 - arr[:, :, 3:4] / 255.0)
            return Image.fromarray(np.uint8(np.rint(rgb)))
        return item.convert('RGB')
    if isinstance(item, (str, os.PathLike, Path)):
        with Image.open(item) as im:
            return _to_pil_rgb(im.copy(), Image, cv2, np)
    arr = np.asarray(item)
    if arr.ndim == 2:
        return Image.fromarray(arr).convert('RGB')
    if arr.shape[2] == 4:
        rgba = arr.astype(np.float32)
        rgb = rgba[:, :, :3] * (rgba[:, :, 3:4] / 255.0) + 255.0 * (1.0 - rgba[:, :, 3:4] / 255.0)
        return Image.fromarray(np.uint8(np.rint(rgb)))
    return Image.fromarray(arr[:, :, :3])


def _paste_fitted(canvas, draw, img, box, title, border='#cbd5e1', Image=None):
    x0, y0, x1, y1 = box
    draw.rectangle((x0, y0, x1, y1), fill='white', outline=border, width=1)
    draw.rectangle((x0, y0, x1, y0 + 22), fill='#f1f5f9', outline=border, width=1)
    draw.text((x0 + 8, y0 + 5), title, fill='#0f172a')
    if img is None:
        return
    avail_w = max(8, (x1 - x0) - 16)
    avail_h = max(8, (y1 - (y0 + 24)) - 12)
    thumb = img.copy()
    thumb.thumbnail((avail_w, avail_h), Image.Resampling.LANCZOS)
    px = x0 + ((x1 - x0) - thumb.width) // 2
    py = y0 + 24 + ((y1 - (y0 + 24)) - thumb.height) // 2
    canvas.paste(thumb, (px, py))


def _decode_board_frames_single_pass(video_path: Path, need_mid10: bool, morph_window=None):
    """Giải mã tuần tự đúng 1 lượt qua video để lấy 16 frame timeline + 10 frame morph + frame cuối."""
    lab = get_lab()
    cv2 = lab.cv2
    from PIL import Image
    meta = lab.probe(video_path)
    fps = max(1.0, float(meta.get('fps') or 60.0))
    total = int(meta.get('declared_frames') or max(2, round(float(meta.get('duration', 1.0)) * fps)))

    cap = lab.open_video_capture(video_path)
    raw_count = 0
    # Đếm nhanh nếu declared_frames không có sẵn
    if not meta.get('declared_frames'):
        try:
            while cap.grab():
                raw_count += 1
        finally:
            cap.release()
        total = max(2, raw_count)
        cap = lab.open_video_capture(video_path)

    tl_indices = [int(round(k * (total - 1) / 15.0)) for k in range(16)]
    if morph_window and len(morph_window) == 2:
        m0, m1 = max(0, int(morph_window[0])), min(total, int(morph_window[1]))
    else:
        m0, m1 = int(round(total * 0.15)), max(int(round(total * 0.15)) + 2, int(round(total * 0.70)))
    mid_indices = [int(round(m0 + (max(m0 + 1, m1) - m0 - 1) * k / 9.0)) for k in range(10)] if need_mid10 else []
    wanted = set(tl_indices) | set(mid_indices) | {total - 1}

    captured = {}
    last_pil = None
    idx = 0
    try:
        while True:
            ok, frame = cap.read()
            if not ok:
                break
            if idx in wanted:
                rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                pil = Image.fromarray(rgb)
                pil.thumbnail((420, 420), Image.Resampling.LANCZOS)
                captured[idx] = pil
                last_pil = pil
            idx += 1
    finally:
        cap.release()

    actual_last = max(0, idx - 1)
    if (total - 1) not in captured and last_pil is not None:
        captured[actual_last] = last_pil
    tl_out = [(f, round(f / fps, 2), captured.get(f, last_pil)) for f in tl_indices]
    mid_out = [(f, round(k / 9.0, 2), captured.get(f, last_pil)) for k, f in enumerate(mid_indices)]
    final_img = captured.get(total - 1) or captured.get(actual_last) or last_pil
    return final_img, mid_out, tl_out


def build_vlm_critic_board(out_dir: str | Path, target_logo=None, video: str | Path | None = None,
                           mid_morph_path: str | Path | None = None, morph_window=None,
                           final_frame=None, mid_morph_frames: list | None = None,
                           timeline_frames: list | None = None) -> str:
    """Ghép bảng thẩm định thị giác 3 tầng (Hàng 1: Target vs Final, Hàng 2: Mid-Morph 10f, Hàng 3: 16f Timeline)."""
    lab = get_lab()
    cv2, np = lab.cv2, lab.np
    from PIL import Image, ImageDraw

    out = Path(out_dir).resolve()
    out.mkdir(parents=True, exist_ok=True)
    target_pil = _to_pil_rgb(target_logo, Image, cv2, np) if target_logo is not None else None
    mid_sheet_pil = _to_pil_rgb(mid_morph_path, Image, cv2, np) if (mid_morph_path and Path(mid_morph_path).is_file()) else None

    final_pil = _to_pil_rgb(final_frame, Image, cv2, np) if final_frame is not None else None
    mid_list = []
    tl_list = []

    if video is not None and Path(video).is_file():
        dec_final, dec_mid, dec_tl = _decode_board_frames_single_pass(
            Path(video).resolve(), need_mid10=(mid_sheet_pil is None and not mid_morph_frames), morph_window=morph_window
        )
        if final_pil is None:
            final_pil = dec_final
        mid_list = dec_mid
        tl_list = dec_tl

    if mid_morph_frames:
        mid_list = [(k, round(k / max(1, len(mid_morph_frames) - 1), 2), _to_pil_rgb(fr, Image, cv2, np))
                    for k, fr in enumerate(mid_morph_frames[:10])]
    if timeline_frames:
        tl_list = [(k, round(k * 0.25, 2), _to_pil_rgb(fr, Image, cv2, np))
                   for k, fr in enumerate(timeline_frames[:16])]
    if final_pil is None and tl_list:
        final_pil = tl_list[-1][2]
    if target_pil is None:
        target_pil = final_pil

    board_w = 1360
    row1_y, row1_h = 46, 300
    row2_y, row2_h = row1_y + row1_h + 38, 360
    row3_y, row3_h = row2_y + row2_h + 38, 360
    board_h = row3_y + row3_h + 20

    board = Image.new('RGB', (board_w, board_h), '#f8fafc')
    draw = ImageDraw.Draw(board)
    draw.rectangle((0, 0, board_w - 1, 36), fill='#0f172a')
    draw.text((16, 11), 'MYCKY V9 INDEPENDENT VLM VISUAL CRITIC BOARD — COMPARE TARGET vs CURRENT BY FRAME', fill='white')

    # Hàng 1: TARGET ARTWORK cạnh FINAL LOCKUP
    half_w = (board_w - 48) // 2
    _paste_fitted(board, draw, target_pil, (16, row1_y, 16 + half_w, row1_y + row1_h),
                  'ROW 1A: TARGET ARTWORK (4K REFERENCE)', Image=Image)
    _paste_fitted(board, draw, final_pil, (32 + half_w, row1_y, 32 + half_w * 2, row1_y + row1_h),
                  'ROW 1B: FINAL DECODED LOCKUP (LAST MP4 FRAME)', Image=Image)

    # Hàng 2: MID-MORPH 10 FRAMES (2x5)
    draw.text((16, row2_y - 22), 'ROW 2: MID-MORPH 10 FRAMES (INSPECT STEMS, COUNTERS, HALO GAPS & SWASH CAUSALITY)', fill='#0f172a')
    if mid_sheet_pil is not None:
        _paste_fitted(board, draw, mid_sheet_pil, (16, row2_y, board_w - 16, row2_y + row2_h),
                      'MID_MORPH_10F COMPOSITE', Image=Image)
    else:
        cols, rows = 5, 2
        cell_w = (board_w - 32) // cols
        cell_h = row2_h // rows
        for k in range(10):
            c, r = k % cols, k // cols
            bx = (16 + c * cell_w, row2_y + r * cell_h, 16 + (c + 1) * cell_w - 4, row2_y + (r + 1) * cell_h - 4)
            f_no, q_val, img = mid_list[k] if k < len(mid_list) else (k, round(k / 9.0, 2), None)
            _paste_fitted(board, draw, img, bx, f'M{k + 1} f{f_no:04d} q={q_val:.2f}', Image=Image)

    # Hàng 3: 16-FRAME FULL TIMELINE (2x8)
    draw.text((16, row3_y - 22), 'ROW 3: 16-FRAME FULL TIMELINE (f000 BLANK -> ENTRY -> MORPH -> RING/WORDMARK -> HOLD)', fill='#0f172a')
    cols3, rows3 = 8, 2
    cell_w3 = (board_w - 32) // cols3
    cell_h3 = row3_h // rows3
    for k in range(16):
        c, r = k % cols3, k // cols3
        bx = (16 + c * cell_w3, row3_y + r * cell_h3, 16 + (c + 1) * cell_w3 - 4, row3_y + (r + 1) * cell_h3 - 4)
        f_no, t_val, img = tl_list[k] if k < len(tl_list) else (k, round(k * 0.25, 2), None)
        _paste_fitted(board, draw, img, bx, f'T{k + 1:02d} f{f_no:03d} {t_val:.2f}s', Image=Image)

    board_path = out / 'vlm_critic_board.png'
    board.save(board_path)
    return str(board_path.resolve())


def evaluate_verdict(verdict_data: dict, require_observed_frames: bool = False) -> dict:
    """Chấm ngưỡng khóa bàn giao V9: PASS khi và chỉ khi 0 hard_failures, min >= 8.0, avg >= 8.5."""
    if not isinstance(verdict_data, dict):
        raise ValueError('VLM verdict must be a JSON object')
    validate_finite(verdict_data)

    raw_scores = verdict_data.get('scores')
    raw_dims = verdict_data.get('dimensions')
    scores: dict[str, float] = {}
    observed_by_dim: dict[str, list] = {}
    defect_tags: list[str] = list(verdict_data.get('defect_tags', [])) if isinstance(verdict_data.get('defect_tags'), list) else []

    if isinstance(raw_dims, dict):
        for dim in DIMENSION_NAMES:
            entry = raw_dims.get(dim)
            if not isinstance(entry, dict) or 'score' not in entry:
                raise ValueError(f'Missing VLM rubric dimension: {dim}')
            val = entry['score']
            if isinstance(val, bool) or not isinstance(val, (int, float)) or not (0.0 <= float(val) <= 10.0):
                raise ValueError(f'Dimension {dim} score must be in [0.0, 10.0]')
            scores[dim] = round(float(val), 4)
            obs = entry.get('observed_frames', [])
            if isinstance(obs, list):
                observed_by_dim[dim] = obs
            for dtag in entry.get('defects', []) if isinstance(entry.get('defects'), list) else []:
                if str(dtag) not in defect_tags:
                    defect_tags.append(str(dtag))
    elif isinstance(raw_scores, dict):
        for dim in DIMENSION_NAMES:
            if dim not in raw_scores:
                raise ValueError(f'Missing VLM rubric score: {dim}')
            val = raw_scores[dim]
            if isinstance(val, bool) or not isinstance(val, (int, float)) or not (0.0 <= float(val) <= 10.0):
                raise ValueError(f'Dimension {dim} score must be in [0.0, 10.0]')
            scores[dim] = round(float(val), 4)
        raw_obs = verdict_data.get('observed_frames')
        if isinstance(raw_obs, dict):
            for dim in DIMENSION_NAMES:
                if isinstance(raw_obs.get(dim), list):
                    observed_by_dim[dim] = raw_obs[dim]
        elif isinstance(raw_obs, list):
            for dim in DIMENSION_NAMES:
                observed_by_dim[dim] = list(raw_obs)
    else:
        raise ValueError("VLM verdict must provide 'scores' or 'dimensions' across all 5 rubric axes")

    if require_observed_frames or ('observed_frames' in verdict_data and not any(observed_by_dim.values())):
        missing_obs = [d for d in DIMENSION_NAMES if not observed_by_dim.get(d)]
        if missing_obs and require_observed_frames:
            raise ValueError('Each rubric dimension must cite concrete observed_frames: missing ' + ', '.join(missing_obs))

    hard_failures_raw = verdict_data.get('hard_failures', [])
    if not isinstance(hard_failures_raw, list):
        raise ValueError('hard_failures must be a list')
    hard_failures = [str(x).strip() for x in hard_failures_raw if str(x).strip()]
    for hf in hard_failures:
        if hf not in defect_tags:
            defect_tags.append(hf)

    min_dim = min(scores, key=scores.get)
    min_score = scores[min_dim]
    avg_score = round(sum(scores.values()) / len(DIMENSION_NAMES), 4)

    rejection_reasons = []
    if hard_failures:
        rejection_reasons.append('hard_failures:' + ','.join(hard_failures))
    low_dims = [f'{d}={scores[d]:.2f}<8.0' for d in DIMENSION_NAMES if scores[d] < 8.0]
    failed_dimensions = [{'dimension': d, 'score': scores[d]} for d in DIMENSION_NAMES if scores[d] < 8.0]
    if low_dims:
        rejection_reasons.append('dimension_below_8.0:' + ','.join(low_dims))
    if avg_score < 8.5:
        rejection_reasons.append(f'average_below_8.5:{avg_score:.4f}')
    if 'observed_frames' in verdict_data and not any(observed_by_dim.values()):
        rejection_reasons.append('missing_observed_frames_evidence')

    passed = (len(hard_failures) == 0) and (min_score >= 8.0) and (avg_score >= 8.5) and (len(rejection_reasons) == 0)
    frame_indices = verdict_data.get('frame_indices', [])
    if not frame_indices:
        flat_frames = []
        for obs in observed_by_dim.values():
            for f in obs:
                if isinstance(f, int) and not isinstance(f, bool) and f not in flat_frames:
                    flat_frames.append(f)
        frame_indices = flat_frames

    return {
        'passed': passed,
        'verdict': 'PASS' if passed else 'REJECT',
        'scores': scores,
        'min_score': min_score,
        'min_dimension': min_dim,
        'average_score': avg_score,
        'failed_dimensions': failed_dimensions,
        'thresholds': {'min_dimension_gte': 8.0, 'average_gte': 8.5, 'max_hard_failures': 0},
        'hard_failures': hard_failures,
        'defect_tags': defect_tags,
        'observed_frames': observed_by_dim,
        'frame_indices': frame_indices,
        'rejection_reasons': rejection_reasons,
        'reasons': rejection_reasons,
        'notes': str(verdict_data.get('notes', '')),
    }


def verify_lesson_compliance(recalled_reflections: list[dict], qa_result: dict | None = None,
                             vlm_verdict: dict | None = None, memory_dir=None,
                             eval_token: str | None = None, qa_report: dict | None = None) -> dict:
    """Khóa 3 V9: Đối chiếu video với các bài học đã nạp ở Stage 3, chống false-positive và gắn cờ REPEAT_OFFENSE."""
    if qa_result is None and qa_report is not None:
        qa_result = qa_report
    store = MemoryStore(memory_dir) if memory_dir is not None else None
    qa_codes = set()
    if isinstance(qa_result, dict):
        for f in qa_result.get('failures', []):
            qa_codes.add(f.get('code') if isinstance(f, dict) else str(f))

    evaluated_vlm = None
    if isinstance(vlm_verdict, dict):
        evaluated_vlm = vlm_verdict if ('verdict' in vlm_verdict and 'scores' in vlm_verdict) else evaluate_verdict(vlm_verdict)

    repeat_offenses = []
    items = []
    for ref in (recalled_reflections or []):
        if not isinstance(ref, dict) or not ref.get('id'):
            continue
        ref_id = str(ref['id'])
        hook = str(ref.get('verification_hook') or '')
        ref_tag = str(ref.get('defect_tag') or '').strip()
        violated = False
        verified = False
        evidence = ''

        if hook.startswith('self_critique:'):
            target_code = hook.split(':', 1)[1].strip()
            if qa_result is not None:
                verified = True
                violated = target_code in qa_codes
                evidence = f'self_critique code {target_code} ' + ('PRESENT' if violated else 'ABSENT')
            else:
                evidence = 'qa_result not supplied'
        elif hook.startswith('vlm_critic:'):
            parts = hook.split(':')
            dim_name = parts[1].strip() if len(parts) >= 2 else ''
            hook_tag = parts[2].strip() if len(parts) >= 3 else ref_tag
            if evaluated_vlm is not None and dim_name in evaluated_vlm.get('scores', {}):
                verified = True
                vlm_tags = set(evaluated_vlm.get('hard_failures', [])) | set(evaluated_vlm.get('defect_tags', []))
                dim_score = float(evaluated_vlm['scores'][dim_name])
                if hook_tag and hook_tag in vlm_tags:
                    violated = True
                    evidence = f'VLM reported explicit defect_tag {hook_tag}'
                elif ref_tag and ref_tag in vlm_tags:
                    violated = True
                    evidence = f'VLM reported explicit defect_tag {ref_tag}'
                elif dim_score < 8.0:
                    # Chống false-positive: nếu VLM đã chỉ đích danh một lỗi khác hẳn trên cùng trục thì không quy chụp nhầm bài học này
                    if vlm_tags and hook_tag and (hook_tag not in vlm_tags) and (not ref_tag or ref_tag not in vlm_tags):
                        violated = False
                        evidence = f'{dim_name}={dim_score:.2f}<8.0 attributed to different tags {sorted(vlm_tags)}'
                    else:
                        violated = True
                        evidence = f'{dim_name}={dim_score:.2f}<8.0'
                else:
                    violated = False
                    evidence = f'{dim_name}={dim_score:.2f}>=8.0 clean'
            else:
                evidence = 'vlm_verdict pending'
        else:
            evidence = 'unsupported_hook:' + hook

        updated_stats = None
        if verified and store is not None:
            updated_ref = store.update_reflection_compliance(ref_id, prevented=(not violated), eval_token=eval_token)
            if updated_ref is not None:
                updated_stats = updated_ref.get('stats')

        code = f'REPEAT_OFFENSE:{ref_id}' if (verified and violated) else None
        if code:
            repeat_offenses.append({
                'code': code,
                'reflection_id': ref_id,
                'defect_tag': ref_tag,
                'transferable_rule': ref.get('transferable_rule', ''),
                'verification_hook': hook,
                'evidence': evidence,
                'severity': 'CRITICAL',
            })
        items.append({
            'reflection_id': ref_id,
            'defect_tag': ref_tag,
            'verification_hook': hook,
            'verified': verified,
            'status': 'REPEAT_OFFENSE' if (verified and violated) else ('COMPLIANT' if verified else 'PENDING_VERIFICATION'),
            'evidence': evidence,
            'stats': updated_stats,
        })

    return {
        'passed': len(repeat_offenses) == 0,
        'repeat_offense_codes': [x['code'] for x in repeat_offenses],
        'repeat_offenses': repeat_offenses,
        'items': items,
    }


def build_critic_request(board_path: str | Path, out_dir: str | Path,
                         selected_archetype: dict | None = None,
                         hard_vetoes: list[str] | None = None,
                         recalled_reflections: list[dict] | None = None) -> tuple[str, dict]:
    out = Path(out_dir).resolve()
    out.mkdir(parents=True, exist_ok=True)
    verdict_path = out / 'vlm_critic_verdict.json'
    arch = selected_archetype or {}
    payload = {
        'version': '9.0',
        'mode': 'agent_native',
        'status': 'AWAITING_VISUAL_CRITIC',
        'board_image_path': str(Path(board_path).resolve()),
        'expected_verdict_path': str(verdict_path.resolve()),
        'archetype_id': arch.get('id'),
        'hard_vetoes': list(hard_vetoes or arch.get('hard_vetoes', [])),
        'recalled_reflection_hooks': [
            {'id': r.get('id'), 'defect_tag': r.get('defect_tag'), 'rule': r.get('transferable_rule'), 'hook': r.get('verification_hook')}
            for r in (recalled_reflections or []) if isinstance(r, dict)
        ],
        'gate_policy': {
            'pass_requires_zero_hard_failures': True,
            'min_dimension_score': 8.0,
            'min_average_score': 8.5,
            'must_cite_observed_frames': True,
        },
        'rubric': RUBRIC_SPECS,
        'instructions_for_agent': (
            'Open board_image_path directly with your vision tool (read_file/view_file). '
            'Compare ROW 1A (Target) vs ROW 1B (Final Lockup), ROW 2 (Mid-Morph 10f), and ROW 3 (16f Timeline). '
            'Score all 5 dimensions strictly in [0.0, 10.0] with concrete observed_frames, list any hard_failures, '
            'write JSON to expected_verdict_path, and resume orchestrator with --visual-verdict.'
        ),
        'required_verdict_template': {
            'scores': {d: 9.0 for d in DIMENSION_NAMES},
            'observed_frames': {d: [0, 15, 30] for d in DIMENSION_NAMES},
            'hard_failures': [],
            'defect_tags': [],
            'notes': 'Concrete frame-by-frame visual comparison against target artwork.',
        },
    }
    req_path = out / 'vlm_critic_request.json'
    write_json(req_path, payload)
    return str(req_path.resolve()), payload


def _call_gemini_vision_api(board_path: Path, request_payload: dict, api_key: str) -> dict:
    model = os.environ.get('MYCKY_VLM_MODEL', 'gemini-2.5-flash')
    img_b64 = base64.b64encode(board_path.read_bytes()).decode('ascii')
    prompt = (
        'You are an uncompromising Luxury Motion Graphics Visual Critic. '
        'Inspect the 3-row composite board and return ONLY valid JSON matching required_verdict_template. '
        'Context: ' + json.dumps({
            'archetype_id': request_payload.get('archetype_id'),
            'hard_vetoes': request_payload.get('hard_vetoes'),
            'rubric': request_payload.get('rubric'),
            'required_verdict_template': request_payload.get('required_verdict_template'),
        }, ensure_ascii=False)
    )
    body = json.dumps({
        'contents': [{'parts': [
            {'text': prompt},
            {'inline_data': {'mime_type': 'image/png', 'data': img_b64}},
        ]}],
        'generationConfig': {'responseMimeType': 'application/json', 'temperature': 0.1},
    }).encode('utf-8')
    url = f'https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}'
    req = urllib.request.Request(url, data=body, headers={'Content-Type': 'application/json'}, method='POST')
    with urllib.request.urlopen(req, timeout=60) as resp:
        raw = json.loads(resp.read().decode('utf-8'))
    text = raw['candidates'][0]['content']['parts'][0]['text'].strip()
    if text.startswith('```'):
        text = text.strip('`').removeprefix('json').strip()
    return json.loads(text)


def run_vlm_critic(out_dir: str | Path, video: str | Path | None = None, target_logo: str | Path | None = None,
                   mid_morph_path: str | Path | None = None, morph_window=None,
                   selected_archetype: dict | None = None, hard_vetoes: list[str] | None = None,
                   recalled_reflections: list[dict] | None = None,
                   mode: str = 'agent_native', verdict_input: dict | str | Path | None = None,
                   api_caller=None) -> dict:
    """Thực thi cổng VLM Critic ở chế độ 'agent_native' (0 API key) hoặc 'api'."""
    if mode not in ('agent_native', 'api', 'auto'):
        raise ValueError("mode must be 'agent_native', 'api', or 'auto'")
    out = Path(out_dir).resolve()
    out.mkdir(parents=True, exist_ok=True)
    board_path = out / 'vlm_critic_board.png'
    if not board_path.is_file() or video is not None or target_logo is not None:
        board_str = build_vlm_critic_board(
            out_dir=out, target_logo=target_logo, video=video,
            mid_morph_path=mid_morph_path, morph_window=morph_window,
        )
    else:
        board_str = str(board_path.resolve())

    req_path, req_payload = build_critic_request(
        board_str, out, selected_archetype=selected_archetype,
        hard_vetoes=hard_vetoes, recalled_reflections=recalled_reflections,
    )

    api_key = os.environ.get('GEMINI_API_KEY') or os.environ.get('GOOGLE_API_KEY')
    effective_mode = mode
    if mode == 'auto':
        effective_mode = 'api' if (api_caller is not None or api_key) else 'agent_native'

    raw_verdict = None
    if verdict_input is not None:
        raw_verdict = load_json(verdict_input) if isinstance(verdict_input, (str, os.PathLike, Path)) else dict(verdict_input)
    elif effective_mode == 'api':
        if api_caller is not None:
            raw_verdict = api_caller(board_str, req_payload)
        elif api_key:
            raw_verdict = _call_gemini_vision_api(Path(board_str), req_payload, api_key)
        else:
            effective_mode = 'agent_native'

    if raw_verdict is None:
        return {
            'status': 'AWAITING_VISUAL_CRITIC',
            'mode': 'agent_native',
            'passed': None,
            'board_path': board_str,
            'request_path': req_path,
            'expected_verdict_path': req_payload['expected_verdict_path'],
        }

    evaluated = evaluate_verdict(raw_verdict)
    evaluated['mode'] = effective_mode
    evaluated['status'] = evaluated['verdict']
    evaluated['board_path'] = board_str
    evaluated['request_path'] = req_path
    verdict_out = out / 'vlm_critic_verdict.json'
    write_json(verdict_out, evaluated)
    evaluated['verdict_path'] = str(verdict_out.resolve())
    return evaluated


def main(argv=None):
    parser = argparse.ArgumentParser(description='V9 VLM Visual Critic Gate (3-row board builder + 5-axis rubric evaluator).')
    parser.add_argument('--video', default=None, help='Decoded candidate MP4/MKV path')
    parser.add_argument('--logo', default=None, help='Target reference logo PNG path')
    parser.add_argument('--mid-morph', default=None, help='Existing mid_morph_10f.png path')
    parser.add_argument('--out-dir', '--out', dest='out_dir', required=True, help='QA output directory')
    parser.add_argument('--mode', choices=['agent_native', 'api', 'auto'], default='agent_native')
    parser.add_argument('--verdict', default=None, help='Optional JSON verdict file to evaluate')
    args = parser.parse_args(argv)
    res = run_vlm_critic(
        out_dir=args.out_dir,
        video=args.video,
        target_logo=args.logo,
        mid_morph_path=args.mid_morph,
        mode=args.mode,
        verdict_input=args.verdict,
    )
    print(json.dumps(res, ensure_ascii=False, indent=2, allow_nan=False))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
