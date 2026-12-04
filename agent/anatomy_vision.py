"""Measure visible raster anatomy; semantic ownership remains a proposal."""
from __future__ import annotations

from pathlib import Path
import math

from .common import file_sha256, get_lab, write_json
from .memory_store import validate_finite


MAX_IMAGE_PIXELS = 16_000_000


def _iou(left, right, np):
    union = int(np.count_nonzero(left | right))
    return float(np.count_nonzero(left & right) / union) if union else 0.0


def _symmetry(mask, cv2, np):
    ys, xs = np.where(mask)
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
    threshold = max(.035, float(shares.max()) * .12)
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
            support = h if orientation == 'horizontal' else h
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
    alpha = rgba[:, :, 3].astype(float) / 255.0
    rgb = rgba[:, :, :3].astype(float) * alpha[:, :, None] + 255 * (1 - alpha[:, :, None])
    gray = cv2.cvtColor(np.uint8(np.rint(rgb)), cv2.COLOR_RGB2GRAY)
    transparent = bool(np.mean(alpha < 250 / 255) > .01)
    # Real transparency defines the silhouette; transparent RGB payload is ignored.
    mask = np.uint8(alpha > 24 / 255) if transparent else np.uint8(gray < 200)
    if not mask.any():
        raise ValueError('Logo contains no visible ink at the declared threshold')
    count, _, stats, centers = cv2.connectedComponentsWithStats(mask, 8)
    components = [{'id': i, 'area': int(stats[i, 4]), 'bbox': list(map(int, stats[i, :4])),
                   'center': list(map(float, centers[i]))} for i in range(1, count)]
    if len(components) > 10000:
        raise ValueError('Logo has more than 10000 components; denoise explicitly before analysis')
    points = cv2.findNonZero(mask)
    contours, hierarchy = cv2.findContours(mask, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_SIMPLE)
    holes = []
    if hierarchy is not None:
        for index, contour in enumerate(contours):
            if hierarchy[0, index, 3] >= 0:
                holes.append(float(cv2.contourArea(contour)))
    dominant, slanted, vertical, histogram, vertical_share = _angles(mask, cv2, np)
    proof = _symmetry(mask, cv2, np)
    gaps = _halo_gaps(mask, cv2, np)
    contrast, corner, vibe, style_basis = _style(mask, contours, cv2, np)
    report = {'letters': letters, 'source': str(path), 'source_sha256': file_sha256(path),
              'width': width, 'height': height, 'ink_bbox': list(map(int, cv2.boundingRect(points))),
              'ink_area': int(mask.sum()), 'connected_components': components,
              'dominant_angles_deg': dominant, 'has_vertical_stem': vertical,
              'slanted_angles_deg': slanted, 'angle_histogram': histogram,
              'vertical_tangent_fraction': round(vertical_share, 6),
              'angle_method': 'Sobel ksize=5 on ink boundary; 5-degree undirected tangent bins; 0deg vertical',
              'symmetry_proof': proof, 'has_repeated_module': any(value >= .90 for value in proof.values()),
              'symmetry_method': 'tight ink bbox; padded centered rotations without clipping; nearest-neighbor binary IoU',
              'counters_count': len(holes), 'counters_areas': holes,
              'halo_gaps': gaps, 'protected_halo_gaps': [dict(g) for g in gaps],
              'stroke_contrast_ratio': round(contrast, 6), 'corner_sharpness': round(corner, 6),
              'brand_vibe': vibe, 'brand_vibe_basis': style_basis, 'annotations': annotations,
              'ink_method': 'alpha>24' if transparent else 'composited_gray<200',
              'claim_boundary': 'Visible raster geometry only; no letter ownership or obscured contour reconstruction is inferred.',
              'reference_paths': ['agent/anatomy_vision.py']}
    validate_finite(report)
    if out_dir is not None:
        write_json(Path(out_dir) / '01_anatomy_report.json', report)
    return report
