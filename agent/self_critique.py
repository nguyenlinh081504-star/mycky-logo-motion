"""Streaming, threshold-based motion QA with V8 Zero-Drift sensors. A technical pass is not visual approval.

Velocity i is the native-resolution mean absolute gray difference f[i] -> f[i+1]
in 0..255 units. Windows are half-open frame ranges containing both endpoints;
their motion duration is (end_frame - start_frame - 1) / fps.
"""
from __future__ import annotations

import math
from pathlib import Path

from .common import get_lab, write_json


def _deps():
    lab = get_lab()
    return lab, lab.cv2, lab.np


def _bbox(gray, threshold=250):
    _, cv2, np = _deps()
    points = cv2.findNonZero(np.uint8(gray < threshold))
    if points is None:
        return None
    x, y, w, h = map(int, cv2.boundingRect(points))
    return [x, y, x + w, y + h]


def _union(a, b):
    if a is None:
        return b
    if b is None:
        return a
    return [min(a[0], b[0]), min(a[1], b[1]), max(a[2], b[2]), max(a[3], b[3])]


def _contrast_mask(image, threshold=None):
    """Measure visible ink on white regardless of the ink's luminance."""
    _, _, np = _deps()
    contrast = 255 - np.min(image, axis=2) if image.ndim == 3 else 255 - image
    if threshold is None:
        visible = contrast[contrast > 8]
        threshold = float(np.median(visible) / 2) if len(visible) else 8.
    return contrast > threshold, contrast, threshold


def _counter_count(mask):
    _, cv2, np = _deps()
    mask = np.uint8(mask)
    contours, hierarchy = cv2.findContours(mask, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_SIMPLE)
    if hierarchy is None:
        return 0
    return sum(1 for i, c in enumerate(contours)
               if hierarchy[0, i, 3] >= 0 and cv2.contourArea(c) >= 4)


def _window(value, count, velocity, fps):
    if value is not None:
        if isinstance(value, dict):
            start, end = value.get('start_frame'), value.get('end_frame')
        elif isinstance(value, (list, tuple)) and len(value) == 2:
            start, end = value
        else:
            raise ValueError('morph_window must be [start_frame,end_frame] or an object with those keys.')
        if any(isinstance(x, bool) or not isinstance(x, (int, float)) or
               not math.isfinite(x) or int(x) != x for x in (start, end)):
            raise ValueError('Morph frame indices must be finite integers.')
        start, end = int(start), int(end)
        if not 0 <= start < end <= count or end - start < 2:
            raise ValueError('Morph window must contain at least two decoded frames and stay inside the video.')
        source = 'explicit'
    else:
        active = [i for i, v in enumerate(velocity) if v > .35]
        if not active:
            start, end, source = 0, count, 'no_active_motion'
        else:
            runs = [[active[0]]]
            for index in active[1:]:
                if index - runs[-1][-1] <= max(1, round(fps * .10)):
                    runs[-1].append(index)
                else:
                    runs.append([index])
            run = max(runs, key=lambda r: (len(r), r[-1] - r[0]))
            start, end, source = run[0], run[-1] + 2, 'longest_active_run'
    active_count = sum(v > .35 for v in velocity[start:max(start, end - 1)])
    return {'start_frame': start, 'end_frame': end,
            'duration_s': active_count / fps, 'window_duration_s': max(0, end - start - 1) / fps,
            'active_transitions': active_count, 'source': source,
            'indexing': 'half-open frames; velocity[i] compares frame i with frame i+1'}


def _border_regions(frame, ink_bbox=None):
    h, w = frame.shape[:2]
    p = max(1, min(8, h // 4, w // 4))
    x, y = max(0, (w - p) // 2), max(0, (h - p) // 2)
    boxes = {'top_left': (0, 0, p, p), 'top_right': (w - p, 0, w, p),
             'bottom_left': (0, h - p, p, h), 'bottom_right': (w - p, h - p, w, h),
             'top': (x, 0, x + p, p), 'bottom': (x, h - p, x + p, h),
             'left': (0, y, p, y + p), 'right': (w - p, y, w, y + p)}
    result = {}
    for name, (a, b, c, d) in boxes.items():
        patch = frame[b:d, a:c]
        if name in {'top', 'bottom', 'left', 'right'} and ink_bbox is not None:
            _, _, np = _deps()
            x0, y0, x1, y1 = ink_bbox
            yy, xx = np.ogrid[b:d, a:c]
            outside = (xx < x0) | (xx >= x1) | (yy < y0) | (yy >= y1)
            result[name] = int(patch[outside].min()) if outside.any() else None
        else:
            result[name] = int(patch.min())
    return result


def _registered_iou(frame, artwork):
    lab, cv2, np = _deps()
    from PIL import Image
    source = Image.open(artwork).convert('RGBA')
    rgba = np.asarray(source).astype(np.float32)
    rgb = rgba[:, :, :3] * rgba[:, :, 3:4] / 255 + 255 * (1 - rgba[:, :, 3:4] / 255)
    target_mask, _, contrast_threshold = _contrast_mask(rgb)
    candidate_mask, candidate_contrast, _ = _contrast_mask(frame, contrast_threshold)
    candidate_contrast = candidate_contrast.astype(np.float32)

    def mask_bbox(mask):
        points = cv2.findNonZero(np.uint8(mask))
        if points is None:
            return None
        x, y, w, h = map(int, cv2.boundingRect(points))
        return [x, y, x + w, y + h]

    tb, cb = mask_bbox(target_mask), mask_bbox(candidate_mask)
    if tb is None or cb is None:
        return 0., {'status': 'EMPTY_TARGET_OR_LOCKUP', 'target_bbox': tb, 'candidate_bbox': cb}
    tx0, ty0, tx1, ty1 = tb
    cx0, cy0, cx1, cy1 = cb
    scale = min((tx1 - tx0) / (cx1 - cx0), (ty1 - ty0) / (cy1 - cy0))
    margin = 4
    tw, th = tx1 - tx0 + margin * 2, ty1 - ty0 + margin * 2
    target = np.zeros((th, tw), np.uint8)
    target[margin:th - margin, margin:tw - margin] = target_mask[ty0:ty1, tx0:tx1]
    crop = candidate_contrast[cy0:cy1, cx0:cx1]
    dx = (tw - scale * crop.shape[1]) / 2
    dy = (th - scale * crop.shape[0]) / 2
    best, offset = 0., [0, 0]
    for ox in (-1, 0, 1):
        for oy in (-1, 0, 1):
            registered = cv2.warpAffine(crop, np.array([[scale, 0, dx + ox], [0, scale, dy + oy]], float),
                                        (tw, th), flags=cv2.INTER_LINEAR, borderValue=0) > contrast_threshold
            union = int(np.logical_or(target, registered).sum())
            score = float(np.logical_and(target, registered).sum() / union) if union else 0.
            if score > best:
                best, offset = score, [ox, oy]
    return best, {'status': 'MEASURED', 'uniform_scale': scale, 'translation_adjustment_px': offset,
                  'target_bbox': tb, 'candidate_bbox': cb, 'white_contrast_threshold': contrast_threshold,
                  'segmentation': 'same source-derived max-channel contrast threshold; source RGBA composited on white',
                  'registration': 'bbox uniform scale plus translation only; no rotation or anisotropic fit'}


def _plot_velocity(values, fps, window, path):
    from PIL import Image, ImageDraw
    width, height, pad = 1000, 320, 42
    image = Image.new('RGB', (width, height), 'white')
    draw = ImageDraw.Draw(image)
    ymax = max([.5] + values) * 1.08
    px = lambda i: pad + (width - pad * 2) * i / max(1, len(values) - 1)
    py = lambda v: height - pad - (height - pad * 2) * v / ymax
    a, b = window['start_frame'], max(window['start_frame'], window['end_frame'] - 2)
    draw.rectangle((px(a), pad, px(b), height - pad), fill='#edf5fa')
    draw.line((pad, py(.35), width - pad, py(.35)), fill='#df7040', width=1)
    if len(values) > 1:
        draw.line([(px(i), py(v)) for i, v in enumerate(values)], fill='#145b89', width=2)
    draw.line((pad, pad, pad, height - pad, width - pad, height - pad), fill='black', width=1)
    draw.text((pad, 8), 'Native-frame mean absolute gray difference; active > 0.35', fill='black')
    draw.text((pad, height - 25), f'0s    selected f{a}..f{window["end_frame"]} (end exclusive)', fill='black')
    draw.text((width - 150, height - 25), f'{len(values) / fps:.3f}s', fill='black')
    image.save(path)


def _save_mid_morph_grid(tiles, indices, path):
    """Lưu bảng ghép 2x5 (10 frame giữa morph_window) bằng PIL an toàn đường dẫn Unicode."""
    from PIL import Image, ImageDraw
    cols, rows = 5, 2
    tile_w, tile_h = 260, 260
    sheet = Image.new('RGB', (cols * tile_w, rows * tile_h), '#f3f4f6')
    draw = ImageDraw.Draw(sheet)
    for k in range(10):
        f_idx = indices[k]
        rgb = tiles.get(f_idx)
        col, row = k % cols, k // cols
        ox, oy = col * tile_w, row * tile_h
        draw.rectangle((ox, oy, ox + tile_w - 1, oy + tile_h - 1), fill='white', outline='#d1d5db')
        if rgb is not None:
            im = Image.fromarray(rgb)
            im.thumbnail((tile_w - 12, tile_h - 32), Image.Resampling.LANCZOS)
            sheet.paste(im, (ox + (tile_w - im.width) // 2, oy + 26 + (tile_h - 32 - im.height) // 2))
        draw.text((ox + 6, oy + 6), f'f{f_idx:04d} q={k / 9.0:.2f}', fill='black')
    sheet.save(path)


def _detect_stem_bowl_seam(large_boxes):
    """Kiểm tra có 2 component lớn (area >= 400px) kề ngang cách nhau đúng 1..4px và chồng lấn dọc hay không."""
    for i in range(len(large_boxes)):
        x1, y1, w1, h1, a1 = large_boxes[i]
        for j in range(i + 1, len(large_boxes)):
            x2, y2, w2, h2, a2 = large_boxes[j]
            overlap_y = min(y1 + h1, y2 + h2) - max(y1, y2)
            if overlap_y < min(16, min(h1, h2) // 2):
                continue
            gap_x = max(x2 - (x1 + w1), x1 - (x2 + w2))
            if 1 <= gap_x <= 4:
                return {'gap_x_px': int(gap_x), 'overlap_y_px': int(overlap_y),
                        'left_bbox': [x1, y1, w1, h1], 'right_bbox': [x2, y2, w2, h2]}
    return None


def _expected_at(annotation, sample, frame):
    if annotation is None:
        return None, False
    if isinstance(annotation, bool):
        raise ValueError('expected_counters must be an integer, 11 counts, or topology annotations.')
    if isinstance(annotation, int):
        if annotation < 0:
            raise ValueError('expected_counters must not be negative.')
        return annotation, False
    if isinstance(annotation, (list, tuple)):
        if len(annotation) != 11 or any(isinstance(x, bool) or not isinstance(x, int) or x < 0 for x in annotation):
            raise ValueError('expected_counters sample counts must contain 11 nonnegative integers.')
        return annotation[sample], False
    if isinstance(annotation, dict):
        counts = annotation.get('samples')
        expected = _expected_at(counts if counts is not None else annotation.get('count', 0), sample, frame)[0]
        intentional = frame in annotation.get('intentional_empty_frames', [])
        intentional |= any(lo <= frame < hi for lo, hi in annotation.get('intentional_empty_ranges', []))
        reveal = annotation.get('intentional_reveal_until_frame')
        intentional |= reveal is not None and frame <= reveal
        return expected, intentional
    raise ValueError('Unsupported expected_counters annotation.')


def analyze_video(video, target_logo=None, out_dir=None, morph_window=None,
                  expected_counters=None, require_blank=True):
    """Measure the 8 baseline sensors + 3 V8 Zero-Drift sensors using bounded streaming decode passes."""
    lab, cv2, np = _deps()
    video = Path(video).resolve()
    meta = lab.probe(video)
    fps = float(meta['fps'])
    if not math.isfinite(fps) or fps <= 0:
        raise ValueError('Video FPS must be finite and positive.')
    cap = lab.open_video_capture(video)
    velocity, previous, first, last, count = [], None, None, None, 0
    frame_has_ink = []
    border_min = {key: 255 for key in _border_regions(np.full((16, 16, 3), 255, np.uint8))}
    border_frames = {key: 0 for key in border_min}
    border_excluded = {key: 0 for key in border_min}
    try:
        while True:
            ok, frame = cap.read()
            if not ok:
                break
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            if previous is not None:
                velocity.append(float(cv2.absdiff(gray, previous).mean()))
            if first is None:
                first = gray.copy()
            box = _bbox(gray, threshold=240)
            frame_has_ink.append(box is not None)
            for key, value in _border_regions(frame, _bbox(gray)).items():
                if value is None:
                    border_excluded[key] += 1
                    continue
                if value < border_min[key]:
                    border_min[key], border_frames[key] = value, count
            previous, last = gray, frame
            count += 1
    finally:
        cap.release()
    if count < 2:
        raise ValueError('At least two decoded frames are required for motion QA.')
    window = _window(morph_window, count, velocity, fps)
    start, end = window['start_frame'], window['end_frame']
    sample_indices = [round(start + (end - start - 1) * q / 10) for q in range(11)]
    mid10_indices = [int(round(start + (end - start - 1) * k / 9.0)) for k in range(10)]
    tv16_indices = sorted({int(round(k * (count - 1) / 15.0)) for k in range(16)})

    # Xác định frame đầu của read_hold (sau entry, trong nửa đầu video, có velocity < 0.25 và có mực)
    opening_limit = min(count - 2, max(1, min(count // 2, int(round(fps * 0.95)))))
    saw_entry_motion = False
    read_hold_frame = None
    fallback_hold_frame = None
    for idx in range(0, opening_limit + 1):
        v_idx = velocity[idx] if idx < len(velocity) else 0.0
        if v_idx >= 0.25:
            saw_entry_motion = True
        elif frame_has_ink[idx]:
            if saw_entry_motion:
                read_hold_frame = idx
                break
            if fallback_hold_frame is None and (idx > 0 or not require_blank):
                fallback_hold_frame = idx
    if read_hold_frame is None:
        read_hold_frame = fallback_hold_frame

    samples, roi = {}, None
    mid10_tiles = {}
    mid10_large_boxes = {}
    tv_white_ratios = {}
    opening_letter_boxes = []
    # Loại trừ biên 16px (1 macroblock H.264 16x16) quanh nét mực để nhiễu ringing cạnh chữ trên clip nhỏ không bị tính nhầm là nền TV-range
    halo_kernel = np.ones((33, 33), np.uint8)
    needed_pass2 = set(sample_indices) | set(mid10_indices) | set(tv16_indices)
    if read_hold_frame is not None:
        needed_pass2.add(read_hold_frame)

    cap = lab.open_video_capture(video)
    index = 0
    try:
        while True:
            ok, frame = cap.read()
            if not ok:
                break
            gray = None
            if start <= index < end:
                gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
                roi = _union(roi, _bbox(gray))
            if index in needed_pass2:
                if gray is None:
                    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
                if index in sample_indices:
                    mask, _, contrast_threshold = _contrast_mask(frame)
                    samples[index] = {'frame': index, 'counters': _counter_count(mask),
                                      'ink_px': int(mask.sum()), 'white_contrast_threshold': contrast_threshold}
                if index in mid10_indices:
                    ink_bin = np.uint8(gray < 240)
                    n_cc, _, stats_cc, _ = cv2.connectedComponentsWithStats(ink_bin, 8)
                    boxes = [
                        (int(stats_cc[i, 0]), int(stats_cc[i, 1]), int(stats_cc[i, 2]), int(stats_cc[i, 3]), int(stats_cc[i, 4]))
                        for i in range(1, n_cc) if int(stats_cc[i, 4]) >= 400
                    ]
                    boxes.sort(key=lambda b: b[0])
                    mid10_large_boxes[index] = boxes
                    if out_dir is not None:
                        crop_box = _bbox(gray, threshold=240)
                        if crop_box is not None:
                            fh, fw = frame.shape[:2]
                            cx0, cy0, cx1, cy1 = crop_box
                            pad = 24
                            patch = frame[max(0, cy0 - pad):min(fh, cy1 + pad), max(0, cx0 - pad):min(fw, cx1 + pad)]
                        else:
                            patch = frame
                        mid10_tiles[index] = cv2.cvtColor(patch, cv2.COLOR_BGR2RGB)
                if index in tv16_indices:
                    ink_halo = cv2.dilate(np.uint8(gray <= 240), halo_kernel)
                    bg = gray[(gray > 240) & (ink_halo == 0)]
                    if bg.size == 0:
                        bg = gray[gray > 240]
                    if bg.size > 0:
                        tv_white_ratios[index] = float((bg >= 254).mean())
                if read_hold_frame is not None and index == read_hold_frame:
                    ink_bin = np.uint8(gray < 240)
                    n_cc, _, stats_cc, _ = cv2.connectedComponentsWithStats(ink_bin, 8)
                    opening_letter_boxes = [
                        (int(stats_cc[i, 0]), int(stats_cc[i, 1]), int(stats_cc[i, 2]), int(stats_cc[i, 3]), int(stats_cc[i, 4]))
                        for i in range(1, n_cc) if int(stats_cc[i, 4]) >= 2000
                    ]
                    opening_letter_boxes.sort(key=lambda b: b[0])
            index += 1
    finally:
        cap.release()

    ghost_ratio, ghost_frame, colored_pixels, ink_pixels = 0., start, 0, 0
    if roi:
        x0, y0, x1, y1 = roi
        cap = lab.open_video_capture(video)
        index = 0
        try:
            while True:
                ok, frame = cap.read()
                if not ok:
                    break
                if start <= index < end:
                    crop = frame[y0:y1, x0:x1]
                    gray = cv2.cvtColor(crop, cv2.COLOR_BGR2GRAY)
                    ratio = float(np.mean((gray >= 60) & (gray <= 195)))
                    if ratio > ghost_ratio:
                        ghost_ratio, ghost_frame = ratio, index
                    ink = gray < 245
                    ink_pixels += int(ink.sum())
                    colored_pixels += int(((crop.max(axis=2).astype(int) - crop.min(axis=2).astype(int) > 12) & ink).sum())
                index += 1
        finally:
            cap.release()

    failures, metrics, v8_metrics = [], {}, {}

    def fail(code, details, frame=None):
        item = {'code': code, 'severity': 'error', 'details': details,
                'window': {'start_frame': start, 'end_frame': end}}
        if frame is not None:
            item['frame'] = int(frame)
        failures.append(item)

    ink_first = int((first < 250).sum())
    metrics['entry_blank_check'] = {'status': 'PASS' if ink_first == 0 else ('FAIL' if require_blank else 'SKIPPED'),
                                    'f000_ink_px': ink_first, 'threshold': 'gray < 250', 'required': bool(require_blank)}
    if require_blank and ink_first:
        fail('F000_NOT_BLANK', {'ink_px': ink_first, 'threshold': 250}, 0)
    frozen = 0
    for v in velocity:
        if v >= .05:
            break
        frozen += 1
    metrics['opening_freeze_check'] = {'status': 'PASS' if frozen <= 6 else 'FAIL', 'frozen_transitions': frozen,
                                       'limit_frames': 6, 'difference_threshold': .05}
    if frozen > 6:
        fail('OPENING_FREEZE', {'frozen_transitions': frozen, 'maximum': 6}, min(frozen, count - 1))
    morph_velocity = velocity[start:end - 1]
    median = float(np.median(morph_velocity)) if morph_velocity else 0.
    peak = max(velocity)
    ratio = peak / median if median else None
    jump = (ratio is not None and ratio > 4.5) or (median == 0 and peak > 0)
    metrics['swap_jump_detector'] = {'status': 'FAIL' if jump else ('PASS' if median else 'NO_ACTIVE_MOTION'),
                                     'max_velocity': peak, 'morph_median': median, 'ratio': ratio, 'maximum_ratio': 4.5}
    if jump:
        fail('TELEPORT_SWAP_JUMP', {'ratio': ratio, 'maximum_ratio': 4.5,
                                    'zero_median_baseline': median == 0}, velocity.index(peak) + 1)
    duration = window['duration_s']
    metrics['morph_duration_check'] = {'status': 'PASS' if duration >= .85 else 'FAIL',
                                       'duration_s': duration, 'minimum_s': .85, 'active_threshold': .35,
                                       'velocity_units': 'native full-frame mean absolute gray difference, 0..255'}
    if duration < .85:
        fail('MORPH_TOO_FAST', {'duration_s': duration, 'minimum_s': .85, 'active_threshold': .35}, start)
    checkpoints, collapsed = [], []
    counts = [samples[f]['counters'] for f in sample_indices]
    for q, f in enumerate(sample_indices):
        item = dict(samples[f], q=q / 10)
        expected, intentional = _expected_at(expected_counters, q, f)
        empty_entry = item['ink_px'] == 0 and not any(counts[:q])
        inferred = expected is None and item['counters'] == 0 and any(counts[:q]) and any(counts[q + 1:])
        lost = (expected is not None and expected > 0 and item['counters'] == 0) or inferred
        if lost and not intentional and not empty_entry:
            collapsed.append(f)
        item.update(expected=expected, intentional_empty=bool(intentional or empty_entry))
        checkpoints.append(item)
    metrics['counter_stability'] = {'status': 'FAIL' if collapsed else 'PASS', 'samples': checkpoints,
                                    'basis': 'annotated expected topology' if expected_counters is not None else 'interior disappearance between measured counters only',
                                    'mask_basis': 'per-sample max-channel white contrast at half measured median ink contrast, matching registered IoU segmentation',
                                    'minimum_counter_area_px': 4}
    if collapsed:
        fail('COUNTER_COLLAPSE', {'frames': collapsed, 'checkpoints': checkpoints}, collapsed[0])
    colored_fraction = colored_pixels / ink_pixels if ink_pixels else 0.
    gray_applicable = colored_fraction <= .01
    metrics['ghost_midgray_ratio'] = {'status': ('PASS' if ghost_ratio < .025 else 'FAIL') if gray_applicable else 'PENDING_COLOR_REVIEW',
                                      'ratio': ghost_ratio, 'maximum_exclusive': .025, 'roi': roi,
                                      'applicable': gray_applicable, 'colored_ink_fraction': colored_fraction,
                                      'frame': ghost_frame, 'note': 'Gray-band occupancy includes legitimate antialiasing; not proof of perceptual ghosting.'}
    if gray_applicable and ghost_ratio >= .025:
        fail('GHOSTING_DETECTED', {'ratio': ghost_ratio, 'maximum_exclusive': .025, 'roi': roi}, ghost_frame)
    iou, registration = _registered_iou(last, target_logo) if target_logo else (None, {'status': 'NOT_SUPPLIED'})
    metrics['target_lockup_iou'] = {'status': 'SKIPPED' if iou is None else ('PASS' if iou >= .985 else 'FAIL'),
                                    'iou': iou, 'minimum': .985, 'registration': registration}
    if iou is not None and iou < .985:
        fail('LOW_TARGET_IOU', {'iou': iou, 'minimum': .985, 'registration': registration}, count - 1)
    bg_good = all(value == 255 for value in border_min.values())
    metrics['bg_uniformity_check'] = {'status': 'PASS' if bg_good else 'FAIL', 'region_minima': border_min,
                                      'minimum': min(border_min.values()), 'required': 255,
                                      'excluded_logo_roi_samples': border_excluded,
                                      'basis': 'all BGR channels; four corners always strict, four edge patches outside per-frame measured logo bbox'}
    if not bg_good:
        key = min(border_min, key=border_min.get)
        fail('TWO_TONE_WHITE_BG', {'region_minima': border_min, 'required': 255}, border_frames[key])

    # [S9] V8 Sensor 9: mid_morph_10f & STEM_BOWL_WHITE_SEAM
    cc_counts = [len(mid10_large_boxes.get(f, [])) for f in mid10_indices]
    non_empty_cc = [c for c in cc_counts if c > 0]
    cc_start = non_empty_cc[0] if non_empty_cc else 0
    cc_end = cc_counts[-1] if cc_counts[-1] > 0 else (non_empty_cc[-1] if non_empty_cc else 0)
    cc_baseline = max(cc_start, cc_end)
    seam_hits = []
    for k, f_idx in enumerate(mid10_indices):
        q = k / 9.0
        if 0.10 <= q <= 0.85 and len(mid10_large_boxes.get(f_idx, [])) > cc_baseline and cc_baseline > 0:
            seam = _detect_stem_bowl_seam(mid10_large_boxes[f_idx])
            if seam is not None:
                seam_hits.append({'frame': f_idx, 'q': round(q, 4), 'component_count': len(mid10_large_boxes[f_idx]),
                                  'baseline_max_cc': cc_baseline, **seam})
    v8_metrics['stem_bowl_seam_check'] = {
        'status': 'FAIL' if seam_hits else 'PASS',
        'sampled_frames': mid10_indices,
        'component_counts': cc_counts,
        'baseline_max_cc': cc_baseline,
        'seam_hits': seam_hits,
    }
    if seam_hits:
        fail('STEM_BOWL_WHITE_SEAM', {'hits': seam_hits, 'baseline_max_cc': cc_baseline}, seam_hits[0]['frame'])

    # [S10] V8 Sensor 10: UNEQUAL_OPENING_LETTERS
    if read_hold_frame is not None and len(opening_letter_boxes) == 2:
        b1, b2 = opening_letter_boxes[0], opening_letter_boxes[1]
        h1, h2 = b1[3], b2[3]
        base1, base2 = b1[1] + b1[3], b2[1] + b2[3]
        dh, dbase = abs(h1 - h2), abs(base1 - base2)
        unequal = dh > 3 or dbase > 3
        v8_metrics['opening_letters_check'] = {
            'status': 'FAIL' if unequal else 'PASS',
            'frame': read_hold_frame,
            'heights_px': [h1, h2],
            'baselines_px': [base1, base2],
            'height_diff_px': dh,
            'baseline_diff_px': dbase,
            'tolerance_px': 3,
        }
        if unequal:
            fail('UNEQUAL_OPENING_LETTERS', {
                'frame': read_hold_frame,
                'heights_px': [h1, h2],
                'baselines_px': [base1, base2],
                'height_diff_px': dh,
                'baseline_diff_px': dbase,
                'tolerance_px': 3,
            }, read_hold_frame)
    else:
        v8_metrics['opening_letters_check'] = {
            'status': 'NOT_TWO_SEPARATED_LETTERS',
            'frame': read_hold_frame,
            'large_component_count': len(opening_letter_boxes),
        }

    # [S11] V8 Sensor 11: TV_RANGE_WHITE_CLIP
    if tv_white_ratios:
        worst_tv_frame = min(tv_white_ratios, key=tv_white_ratios.get)
        min_white_ratio = tv_white_ratios[worst_tv_frame]
    else:
        worst_tv_frame = 0
        min_white_ratio = 1.0
    tv_clipped = min_white_ratio < 0.999
    v8_metrics['tv_range_white_check'] = {
        'status': 'FAIL' if tv_clipped else 'PASS',
        'min_white_ratio': round(min_white_ratio, 6),
        'required_minimum': 0.999,
        'worst_frame': worst_tv_frame,
        'sampled_frames': tv16_indices,
    }
    if tv_clipped:
        fail('TV_RANGE_WHITE_CLIP', {
            'min_white_ratio': round(min_white_ratio, 6),
            'required_minimum': 0.999,
            'worst_frame': worst_tv_frame,
        }, worst_tv_frame)

    pending = [] if gray_applicable else ['ghost_midgray_ratio: colored ink requires visual review']
    report = {'video': str(video), 'passed': not failures, 'failures': failures, 'metrics': metrics,
              'v8_metrics': v8_metrics,
              'velocity_curve': velocity, 'morph_window': window, 'fps': fps, 'frames': count,
              'reference_paths': [], 'validation_status': 'TECHNICAL_QA_ONLY', 'pending_reviews': pending,
              'visual_acceptance': 'PENDING: inspect actual frames and playback; measurements do not certify aesthetics.',
              'qa_context': {'target_logo': str(Path(target_logo).resolve()) if target_logo else None,
                             'expected_counters': expected_counters, 'require_blank': bool(require_blank)}}
    if out_dir is not None:
        out = Path(out_dir).resolve()
        out.mkdir(parents=True, exist_ok=True)
        curve = out / 'velocity_curve.png'
        _plot_velocity(velocity, fps, window, curve)
        mid_grid = out / 'mid_morph_10f.png'
        _save_mid_morph_grid(mid10_tiles, mid10_indices, mid_grid)
        v8_metrics['mid_morph_10f'] = str(mid_grid)
        report_path = out / 'self_critique.json'
        report['reference_paths'] = [str(report_path), str(curve), str(mid_grid)]
        write_json(report_path, report)
    return report
