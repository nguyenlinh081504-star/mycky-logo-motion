"""Measure visible raster anatomy; semantic ownership remains a proposal."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import math
import sys

if __package__ in (None, ''):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
    __package__ = 'agent'

from .common import file_sha256, get_lab, load_json, write_json
from .memory_store import validate_finite


MAX_IMAGE_PIXELS = 16_000_000


def _iou(left, right, np):
    union = int(np.count_nonzero(left | right))
    return float(np.count_nonzero(left & right) / union) if union else 0.0


def _symmetry(mask, cv2, np):
    ys, xs = np.where(mask)
    if not len(xs):
        return {'rot90_iou': 0.0, 'rot120_iou': 0.0, 'rot180_iou': 0.0, 'flip_x_iou': 0.0, 'flip_y_iou': 0.0}
    crop = mask[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    h, w = crop.shape
    # A padded square prevents off-canvas clipping from falsely inflating IoU.
    side = int(math.ceil(math.hypot(w, h))) + 6
    canvas = np.zeros((side, side), np.uint8)
    x, y = (side - w) // 2, (side - h) // 2
    canvas[y:y + h, x:x + w] = crop
    pivot = (x + (w - 1) / 2.0, y + (h - 1) / 2.0)
    result = {}
    for degree in (90, 120, 180):
        matrix = cv2.getRotationMatrix2D(pivot, degree, 1.0)
        rotated = cv2.warpAffine(canvas, matrix, (side, side), flags=cv2.INTER_NEAREST, borderValue=0)
        result[f'rot{degree}_iou'] = round(_iou(canvas > 0, rotated > 0, np), 6)
    result['flip_x_iou'] = round(_iou(crop > 0, np.fliplr(crop) > 0, np), 6)
    result['flip_y_iou'] = round(_iou(crop > 0, np.flipud(crop) > 0, np), 6)
    return result


def _angles(mask, cv2, np):
    gray = np.uint8(255 * (1 - mask))
    gx = cv2.Sobel(gray, cv2.CV_32F, 1, 0, ksize=5)
    gy = cv2.Sobel(gray, cv2.CV_32F, 0, 1, ksize=5)
    magnitude = cv2.magnitude(gx, gy)
    edge = magnitude > 0
    # A boundary normal measured from X equals its tangent angle from vertical.
    # Fold undirected tangents into [-90,90); 0 is an upright stem.
    angle = (np.degrees(np.arctan2(gy, gx)) + 90.0) % 180.0 - 90.0
    bins = np.mod(np.floor((angle[edge] + 92.5) / 5.0).astype(int), 36)
    weights = np.bincount(bins, weights=magnitude[edge].astype(float), minlength=36)
    total = float(weights.sum())
    shares = weights / total if total else weights
    histogram = [{'angle_deg': int(i * 5 - 90), 'weight_fraction': round(float(v), 6)} for i, v in enumerate(shares)]
    # Keep supported bins, including long verticals beside dominant horizontal bars.
    threshold = max(.035, float(shares.max()) * .12) if len(shares) else .035
    dominant = [row['angle_deg'] for row in histogram if row['weight_fraction'] >= threshold]
    vertical_share = float(sum(shares[i] for i in (17, 18, 19)))
    return dominant, [x for x in dominant if 15 <= abs(x) <= 40], vertical_share >= .10, histogram, vertical_share


def _halo_gaps(mask, cv2, np):
    """Bounded white runs with ink on both ends are candidates, not semantic cuts."""
    gaps = []
    for orientation, scan in [('horizontal', mask), ('vertical', mask.T)]:
        marked = np.zeros_like(scan)
        widths = np.zeros_like(scan, dtype=np.uint8)
        for row_index, row in enumerate(scan):
            changes = np.diff(np.pad(row.astype(np.int16), (1, 1)))
            starts = np.flatnonzero(changes == 1)
            ends = np.flatnonzero(changes == -1)
            for left, right in zip(ends[:-1], starts[1:]):
                width = int(right - left)
                if 2 <= width <= 14:
                    marked[row_index, left:right] = 1
                    widths[row_index, left:right] = width
        count, labels, stats, _ = cv2.connectedComponentsWithStats(marked, 8)
        for label in range(1, count):
            x, y, w, h, area = map(int, stats[label])
            support = h
            if support < 3 or area < 6:
                continue
            values = widths[labels == label]
            bbox = [x, y, w, h] if orientation == 'horizontal' else [y, x, h, w]
            gaps.append({'id': f'halo_{len(gaps) + 1}', 'bbox': bbox,
                         'gap_width_px': round(float(np.median(values)), 3),
                         'width_range_px': [int(values.min()), int(values.max())],
                         'scan_direction': orientation, 'support_pixels': int(area),
                         'status': 'measured_white_run_candidate',
                         'evidence': 'white run bounded by ink at both endpoints', 'protect': True})
            if len(gaps) >= 256:
                return gaps
    return gaps


def _style(mask, contours, cv2, np):
    distance = cv2.distanceTransform(mask, cv2.DIST_L2, 5)
    local_maxima = (distance >= cv2.dilate(distance, np.ones((3, 3), np.uint8)) - 1e-5) & (distance > 0)
    widths = 2.0 * distance[local_maxima]
    if len(widths):
        p20, p90 = map(float, np.percentile(widths, [20, 90]))
        contrast = p90 / max(p20, 1.0)
    else:
        p20 = p90 = 0.0
        contrast = 1.0
    sharp, total = 0, 0
    for contour in contours:
        if cv2.contourArea(contour) < 9:
            continue
        polygon = cv2.approxPolyDP(contour, max(1.0, .008 * cv2.arcLength(contour, True)), True)[:, 0, :].astype(float)
        for i, point in enumerate(polygon):
            u, v = polygon[i - 1] - point, polygon[(i + 1) % len(polygon)] - point
            norm = float(np.linalg.norm(u) * np.linalg.norm(v))
            if norm <= 0:
                continue
            degrees = math.degrees(math.acos(float(np.clip(np.dot(u, v) / norm, -1, 1))))
            sharp += int(degrees <= 125)
            total += 1
    corner = sharp / total if total else 0.0
    # Declared, observable heuristic thresholds; this is not brand recognition.
    vibe = 'luxury_serif' if contrast >= 2.0 else ('bold_crest' if corner >= .70 and p20 >= 12 else 'modern_minimal')
    return contrast, corner, vibe, {'width_p20_px': p20, 'width_p90_px': p90,
                                  'sharp_corner_count': sharp, 'polygon_corner_count': total,
                                  'rule': 'contrast>=2: luxury_serif; else sharp_fraction>=.70 and p20>=12px: bold_crest; else modern_minimal',
                                  'classification_status': 'geometry_heuristic_requires_visual_review'}


def _empty_runs(row_ink, np):
    """Trả về danh sách các dải hàng trống liên tiếp [start, end) trên hình chiếu ngang."""
    zero = (row_ink == 0).astype(np.int8)
    diff = np.diff(np.pad(zero, (1, 1)))
    starts = np.flatnonzero(diff == 1)
    ends = np.flatnonzero(diff == -1)
    return [(int(s), int(e)) for s, e in zip(starts, ends)]


def _segment_ink_mask(rgba, cv2, np):
    """Tách mask mực tất định: ưu tiên kênh alpha thật, tương thích ngược gray<200,
    và tự mở rộng cho logo đa sắc sáng trên nền trắng hoặc logo sáng trên nền tối."""
    alpha = rgba[:, :, 3].astype(float) / 255.0
    transparent = bool(np.mean(alpha < 250 / 255) > .01)
    if transparent:
        return np.uint8(alpha > 24 / 255), 'alpha>24'
    rgb = rgba[:, :, :3].astype(float) * alpha[:, :, None] + 255 * (1 - alpha[:, :, None])
    rgb_u8 = np.uint8(np.rint(rgb))
    gray = cv2.cvtColor(rgb_u8, cv2.COLOR_RGB2GRAY)
    border = np.vstack([rgb_u8[0, :, :], rgb_u8[-1, :, :], rgb_u8[:, 0, :], rgb_u8[:, -1, :]]).astype(float)
    bg_rgb = np.median(border, axis=0)
    bg_luma = float(0.299 * bg_rgb[0] + 0.587 * bg_rgb[1] + 0.114 * bg_rgb[2])
    color_dist = np.linalg.norm(rgb - bg_rgb[None, None, :], axis=2)
    if bg_luma < 128.0:
        # Logo sáng hoặc vàng kim đặt trên nền tối
        light_mask = np.uint8((gray > bg_luma + 55.0) | (color_dist > 45.0))
        return light_mask, 'light_on_dark_bg_contrast'
    luma_mask = np.uint8(gray < 200)
    color_mask = np.uint8(color_dist > 45.0)
    # Chỉ nâng cấp sang khoảng cách màu khi mực màu sáng (vàng/ngọc/lục) bị gray<200 bỏ sót đáng kể
    if int(color_mask.sum()) > max(16, int(luma_mask.sum() * 1.15)):
        return np.uint8((luma_mask > 0) | (color_mask > 0)), 'color_bg_distance>45'
    return luma_mask, 'composited_gray<200'


def _partition_regions(mask, components, cv2, np, labels=None):
    """Tách tất định 4 vùng giải phẫu độc lập: wordmark (line1/line2), outer_frame, accent, emblem_core."""
    height, width = mask.shape
    if labels is None:
        _, labels, _, _ = cv2.connectedComponentsWithStats(mask, 8)
    by_id = {int(c['id']): c for c in components}

    # Bước 1: Tách wordmark_components (line 1 & line 2) theo hình chiếu ngang
    row_ink = mask.sum(axis=1)
    ink_rows = np.flatnonzero(row_ink > 0)
    y_wm_split = None
    wordmark_ids = []
    wordmark_line1_ids = []
    wordmark_line2_ids = []

    if len(ink_rows) and len(components) >= 4:
        y_ink_min = int(ink_rows[0])
        y_ink_max = int(ink_rows[-1]) + 1
        ink_h = max(1, y_ink_max - y_ink_min)
        # Hiệu chuẩn ngưỡng khe trắng theo cả chiều cao khung ảnh và chiều cao vùng mực thực tế
        min_gap_h = max(10, min(max(12, int(0.035 * height)), max(10, int(0.025 * ink_h))))
        candidates = []
        for g0, g1 in _empty_runs(row_ink, np):
            if g0 <= y_ink_min or g1 >= y_ink_max:
                continue
            gap_h = g1 - g0
            if gap_h < min_gap_h:
                continue
            y_mid = (g0 + g1) // 2
            in_canvas_band = (0.48 * height <= y_mid <= 0.85 * height)
            in_ink_band = (y_ink_min + 0.45 * ink_h <= y_mid <= y_ink_min + 0.85 * ink_h)
            if not (in_canvas_band or in_ink_band):
                continue
            above = [c for c in components if float(c['center'][1]) <= y_mid]
            below = [c for c in components if float(c['center'][1]) > y_mid]
            if len(above) >= 1 and len(below) >= 3:
                candidates.append((g0, g1, gap_h, y_mid))

        if candidates:
            # Nếu có nhiều dải trắng hợp lệ (VD khe trên dòng 1 và khe giữa dòng 1 - dòng 2),
            # chọn dải cao nhất mà dải ngay bên dưới nó đã là chữ wordmark thực sự (không phải chấm accent đơn lẻ 6h).
            chosen = None
            for idx, (g0, g1, gap_h, y_mid) in enumerate(candidates):
                if idx + 1 < len(candidates):
                    next_mid = candidates[idx + 1][3]
                    strip = [c for c in components if y_mid < float(c['center'][1]) <= next_mid]
                    above_max = max((int(c['area']) for c in components if float(c['center'][1]) <= y_mid), default=1)
                    strip_area = sum(int(c['area']) for c in strip)
                    if len(strip) <= 2 and strip_area < 0.12 * above_max:
                        continue
                    chosen = (g0, g1, gap_h, y_mid)
                    break
            if chosen is None:
                chosen = max(candidates, key=lambda item: (item[2], -item[0]))
            y_wm_split = int(chosen[3])
            wordmark_ids = [int(c['id']) for c in components if float(c['center'][1]) > y_wm_split]

    if wordmark_ids:
        wm_mask = np.isin(labels, wordmark_ids).astype(np.uint8)
        wm_row_ink = wm_mask.sum(axis=1)
        wm_rows = np.flatnonzero(wm_row_ink > 0)
        internal_gaps = []
        if len(wm_rows):
            wy0, wy1 = int(wm_rows[0]), int(wm_rows[-1]) + 1
            min_internal = 6 if height >= 240 else 4
            for g0, g1 in _empty_runs(wm_row_ink, np):
                if g0 <= wy0 or g1 >= wy1 or (g1 - g0) < min_internal:
                    continue
                y_line_mid = (g0 + g1) // 2
                l1 = [cid for cid in wordmark_ids if float(by_id[cid]['center'][1]) <= y_line_mid]
                l2 = [cid for cid in wordmark_ids if float(by_id[cid]['center'][1]) > y_line_mid]
                if l1 and l2:
                    internal_gaps.append((g1 - g0, y_line_mid, l1, l2))
        if internal_gaps:
            _, _, wordmark_line1_ids, wordmark_line2_ids = max(internal_gaps, key=lambda item: item[0])
        else:
            wordmark_line1_ids = list(wordmark_ids)
            wordmark_line2_ids = []

    wordmark_set = set(wordmark_ids)
    emblem_zone = [c for c in components if int(c['id']) not in wordmark_set]

    # Bước 2: Tách outer_frame_components (khung đơn / khung đôi / vòng bao)
    outer_frames = []
    for c in emblem_zone:
        cid = int(c['id'])
        x, y, bw, bh = c['bbox']
        bbox_area = max(1, int(bw) * int(bh))
        if float(c['area']) / bbox_area >= 0.25:
            continue
        contains_inner = any(
            int(other['id']) != cid
            and x <= float(other['center'][0]) <= x + bw
            and y <= float(other['center'][1]) <= y + bh
            for other in emblem_zone
        )
        if not contains_inner:
            continue
        sub = np.pad((labels[y:y + bh, x:x + bw] == cid).astype(np.uint8), 1)
        cnts, hier = cv2.findContours(sub, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_SIMPLE)
        max_hole = 0.0
        if hier is not None:
            for idx, cnt in enumerate(cnts):
                if hier[0, idx, 3] >= 0:
                    max_hole = max(max_hole, float(cv2.contourArea(cnt)))
        if max_hole > 0.55 * bbox_area:
            outer_frames.append((bbox_area, cid))

    outer_frames.sort(key=lambda item: (-item[0], item[1]))
    outer_frame_ids = [cid for _, cid in outer_frames]
    outer_frame_set = set(outer_frame_ids)

    # Bước 3: Tách accent_components (chấm tròn / ngôi sao / điểm nhấn)
    remaining = [c for c in emblem_zone if int(c['id']) not in outer_frame_set]
    accent_ids = []
    if remaining:
        max_core_area = max(float(c['area']) for c in remaining)
        core_anchors = [c for c in remaining if float(c['area']) >= 0.12 * max_core_area]
        for c in remaining:
            cid = int(c['id'])
            area = float(c['area'])
            if area >= 0.12 * max_core_area:
                continue
            x, y, bw, bh = c['bbox']
            min_dist = float('inf')
            for core in core_anchors:
                if int(core['id']) == cid:
                    continue
                cx0, cy0, cw, ch = core['bbox']
                dx = max(0.0, float(cx0 - (x + bw)), float(x - (cx0 + cw)))
                dy = max(0.0, float(cy0 - (y + bh)), float(y - (cy0 + ch)))
                min_dist = min(min_dist, math.hypot(dx, dy))
            sub = np.pad((labels[y:y + bh, x:x + bw] == cid).astype(np.uint8), 1)
            cnts, _ = cv2.findContours(sub, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            perimeter = sum(float(cv2.arcLength(cnt, True)) for cnt in cnts)
            circularity = (4.0 * math.pi * area / (perimeter * perimeter)) if perimeter > 0 else 0.0
            if min_dist >= 4.0 or circularity >= 0.72:
                accent_ids.append(cid)

    accent_set = set(accent_ids)

    # Bước 4: Dựng emblem_core_mask sạch (fallback an toàn về toàn bộ mask nếu rỗng)
    emblem_core_ids = [int(c['id']) for c in remaining if int(c['id']) not in accent_set]
    if emblem_core_ids:
        emblem_core_mask = np.isin(labels, emblem_core_ids).astype(np.uint8)
        if not emblem_core_mask.any():
            emblem_core_mask = mask.copy()
    else:
        emblem_core_mask = mask.copy()

    core_pts = cv2.findNonZero(emblem_core_mask)
    core_bbox = list(map(int, cv2.boundingRect(core_pts))) if core_pts is not None else [0, 0, int(width), int(height)]
    regions = {
        'y_wordmark_split': y_wm_split,
        'emblem_core_ids': emblem_core_ids,
        'emblem_core_bbox': core_bbox,
        'emblem_core_ink_area': int(emblem_core_mask.sum()),
        'outer_frame_ids': outer_frame_ids,
        'outer_ring_count': len(outer_frame_ids),
        'accent_ids': accent_ids,
        'wordmark_line1_ids': wordmark_line1_ids,
        'wordmark_line2_ids': wordmark_line2_ids,
    }
    return emblem_core_mask, regions


def analyze_logo(path, out_dir=None, letters='', annotations=None):
    lab = get_lab()
    cv2, np = lab.cv2, lab.np
    path = Path(path).resolve()
    if not path.is_file():
        raise ValueError('Logo file does not exist: ' + str(path))
    if annotations is None:
        annotations = {}
    if not isinstance(annotations, dict):
        raise ValueError('annotations must be a JSON object')
    validate_finite(annotations)
    if not isinstance(letters, str) or len(letters) > 200:
        raise ValueError('letters must be a string of at most 200 characters')
    with lab.Image.open(path) as source:
        width, height = source.size
        if width < 2 or height < 2 or width * height > MAX_IMAGE_PIXELS:
            raise ValueError('Logo must contain 2..16000000 pixels with both dimensions >=2')
        rgba = np.asarray(source.convert('RGBA'))
    mask, ink_method = _segment_ink_mask(rgba, cv2, np)
    if not mask.any():
        raise ValueError('Logo contains no visible ink at the declared threshold')
    count, labels, stats, centers = cv2.connectedComponentsWithStats(mask, 8)
    components = [{'id': i, 'area': int(stats[i, 4]), 'bbox': list(map(int, stats[i, :4])),
                   'center': list(map(float, centers[i]))} for i in range(1, count)]
    if len(components) > 10000:
        raise ValueError('Logo has more than 10000 components; denoise explicitly before analysis')
    points = cv2.findNonZero(mask)
    emblem_core_mask, regions = _partition_regions(mask, components, cv2, np, labels=labels)

    contours, hierarchy = cv2.findContours(emblem_core_mask, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_SIMPLE)
    holes = []
    if hierarchy is not None:
        for index, contour in enumerate(contours):
            if hierarchy[0, index, 3] >= 0:
                area = float(cv2.contourArea(contour))
                if area >= 4.0:
                    holes.append(area)
    dominant, slanted, vertical, histogram, vertical_share = _angles(emblem_core_mask, cv2, np)
    proof = _symmetry(emblem_core_mask, cv2, np)
    gaps = _halo_gaps(emblem_core_mask, cv2, np)
    contrast, corner, vibe, style_basis = _style(emblem_core_mask, contours, cv2, np)

    has_wm_l1 = len(regions['wordmark_line1_ids']) > 0
    has_wm_l2 = len(regions['wordmark_line2_ids']) > 0
    dna_flags = {
        'has_outer_frame': bool(regions['outer_ring_count'] > 0),
        'has_double_frame': bool(regions['outer_ring_count'] >= 2),
        'outer_ring_count': int(regions['outer_ring_count']),
        'has_accent_elements': bool(len(regions['accent_ids']) > 0),
        'has_wordmark': bool(has_wm_l1 or has_wm_l2),
        'has_two_line_wordmark': bool(has_wm_l1 and has_wm_l2),
        'has_closed_counters': bool(len(holes) > 0),
        'has_protected_halo_gaps': bool(len(gaps) > 0),
        'has_rot90_symmetry': bool(float(proof.get('rot90_iou', 0.0)) >= 0.90),
        'has_rot120_symmetry': bool(float(proof.get('rot120_iou', 0.0)) >= 0.90),
        'has_rot180_symmetry': bool(float(proof.get('rot180_iou', 0.0)) >= 0.90),
        'has_mirror_y_symmetry': bool(float(proof.get('flip_x_iou', 0.0)) >= 0.88),
        'is_high_contrast_serif': bool(contrast >= 2.0),
    }

    report = {'letters': letters, 'source': str(path), 'source_sha256': file_sha256(path),
              'width': width, 'height': height, 'ink_bbox': list(map(int, cv2.boundingRect(points))),
              'ink_area': int(mask.sum()), 'connected_components': components,
              'regions': regions, 'dna_flags': dna_flags,
              'dominant_angles_deg': dominant, 'has_vertical_stem': vertical,
              'slanted_angles_deg': slanted, 'angle_histogram': histogram,
              'vertical_tangent_fraction': round(vertical_share, 6),
              'angle_method': 'Sobel ksize=5 on emblem_core ink boundary; 5-degree undirected tangent bins; 0deg vertical',
              'symmetry_proof': proof, 'has_repeated_module': any(value >= .90 for value in proof.values()),
              'symmetry_method': 'tight emblem_core ink bbox; padded centered rotations without clipping; nearest-neighbor binary IoU',
              'counters_count': len(holes), 'counters_areas': holes,
              'halo_gaps': gaps, 'protected_halo_gaps': [dict(g) for g in gaps],
              'stroke_contrast_ratio': round(contrast, 6), 'corner_sharpness': round(corner, 6),
              'brand_vibe': vibe, 'brand_vibe_basis': style_basis, 'annotations': annotations,
              'ink_method': ink_method,
              'claim_boundary': 'Visible raster geometry only; region partitioning isolates emblem_core from rings/accents/wordmarks without inferring hidden contours.',
              'reference_paths': ['agent/anatomy_vision.py']}
    validate_finite(report)
    if out_dir is not None:
        write_json(Path(out_dir) / '01_anatomy_report.json', report)
    return report


def main(argv=None):
    parser = argparse.ArgumentParser(description='V8 Anatomy Vision: partition emblem_core/rings/accents/wordmark and measure geometry.')
    parser.add_argument('logo', help='Path to input logo PNG/JPG/WebP')
    parser.add_argument('--out-dir', '--out', dest='out_dir', default=None, help='Directory to write 01_anatomy_report.json')
    parser.add_argument('--letters', default='', help='Optional declared monogram letters (e.g. DA, JB, KD)')
    parser.add_argument('--annotations', default=None, help='Optional JSON file with caller annotations')
    args = parser.parse_args(argv)
    ann = load_json(args.annotations) if args.annotations else None
    report = analyze_logo(args.logo, out_dir=args.out_dir, letters=args.letters, annotations=ann)
    print(json.dumps(report, ensure_ascii=False, indent=2, allow_nan=False))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
