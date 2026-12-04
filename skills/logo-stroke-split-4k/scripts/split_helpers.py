#!/usr/bin/env python3
"""
split_helpers.py — Reusable mathematical stroke-splitting primitives for logo-stroke-split-4k.

Import directly inside project split scripts to keep per-logo code concise,
readable. Helpers partition measured masks; they do not infer hidden letters.
"""

import cv2
import numpy as np
from fit_boundary import eval_model


def _make_grid(shape):
    h, w = shape
    yy, xx = np.indices((h, w), dtype=np.float64)
    return xx, yy


def apply_poly_cut(mask: np.ndarray, roi, model_dict: dict, axis: str = "h", keep_side: str = "le"):
    """
    Split `mask` inside `roi=[x0, y0, x1, y1]` using a fitted linear or cubic model.
      - axis="h": boundary is x = f(y); keep_side "le" keeps x <= f(y), "gt" keeps x > f(y)
      - axis="v": boundary is y = f(x); keep_side "le" keeps y <= f(x), "gt" keeps y > f(x)
    Returns (side_a_mask, side_b_mask) strictly inside `roi` (zeros outside `roi`).
    """
    x0, y0, x1, y1 = roi
    sub = mask[y0 : y1 + 1, x0 : x1 + 1].astype(bool)
    sh, sw = sub.shape
    yy, xx = np.indices((sh, sw), dtype=np.float64)
    xx += x0
    yy += y0

    if axis == "h":
        bound = eval_model(model_dict, yy)
        cond = (xx <= bound) if keep_side == "le" else (xx > bound)
    else:
        bound = eval_model(model_dict, xx)
        cond = (yy <= bound) if keep_side == "le" else (yy > bound)

    a = np.zeros_like(mask, dtype=bool)
    b = np.zeros_like(mask, dtype=bool)
    a[y0 : y1 + 1, x0 : x1 + 1] = sub & cond
    b[y0 : y1 + 1, x0 : x1 + 1] = sub & (~cond)
    return a, b


def apply_linear_cut(mask: np.ndarray, roi, model_dict: dict, axis: str = "h", keep_side: str = "le"):
    return apply_poly_cut(mask, roi, model_dict, axis=axis, keep_side=keep_side)


def apply_cubic_cut(mask: np.ndarray, roi, model_dict: dict, axis: str = "h", keep_side: str = "le"):
    return apply_poly_cut(mask, roi, model_dict, axis=axis, keep_side=keep_side)


def apply_arc_cut(mask: np.ndarray, roi, circle_model: dict, keep_inside: bool = True):
    """Split `mask` inside `roi=[x0, y0, x1, y1]` by radial distance to a fitted circle (cx, cy, r)."""
    x0, y0, x1, y1 = roi
    sub = mask[y0 : y1 + 1, x0 : x1 + 1].astype(bool)
    sh, sw = sub.shape
    yy, xx = np.indices((sh, sw), dtype=np.float64)
    xx += x0
    yy += y0
    dist = np.hypot(xx - circle_model["cx"], yy - circle_model["cy"])
    cond = (dist <= circle_model["r"]) if keep_inside else (dist > circle_model["r"])

    a = np.zeros_like(mask, dtype=bool)
    b = np.zeros_like(mask, dtype=bool)
    a[y0 : y1 + 1, x0 : x1 + 1] = sub & cond
    b[y0 : y1 + 1, x0 : x1 + 1] = sub & (~cond)
    return a, b


def classify_separated_runs(mask: np.ndarray, roi, expected_center_fn, axis: str = "h", center_tol_factor: float = 0.75):
    """
    On separated scanlines inside `roi`, classify whole contiguous ink runs by proximity
    to `expected_center_fn(t)` (preventing 1-2px edge fringes along thick strokes).
    Returns (primary_mask, secondary_mask) inside `roi`.
    """
    x0, y0, x1, y1 = roi
    primary = np.zeros_like(mask, dtype=bool)
    secondary = np.zeros_like(mask, dtype=bool)

    if axis == "h":
        for y in range(y0, y1 + 1):
            xs = np.flatnonzero(mask[y, x0 : x1 + 1]) + x0
            if xs.size == 0:
                continue
            runs = np.split(xs, np.where(np.diff(xs) > 1)[0] + 1)
            exp_x = float(expected_center_fn(y))
            for r in runs:
                cx = 0.5 * (r[0] + r[-1])
                rw = len(r)
                if abs(cx - exp_x) <= max(rw * center_tol_factor, 6.0):
                    primary[y, r[0] : r[-1] + 1] = True
                else:
                    secondary[y, r[0] : r[-1] + 1] = True
    else:
        for x in range(x0, x1 + 1):
            ys = np.flatnonzero(mask[y0 : y1 + 1, x]) + y0
            if ys.size == 0:
                continue
            runs = np.split(ys, np.where(np.diff(ys) > 1)[0] + 1)
            exp_y = float(expected_center_fn(x))
            for r in runs:
                cy = 0.5 * (r[0] + r[-1])
                rw = len(r)
                if abs(cy - exp_y) <= max(rw * center_tol_factor, 6.0):
                    primary[r[0] : r[-1] + 1, x] = True
                else:
                    secondary[r[0] : r[-1] + 1, x] = True

    return primary, secondary


def recover_exit_tips(thick_mask: np.ndarray, passing_mask: np.ndarray, roi, exit_side: str = "left", max_tip_w: int = 12, axis: str = "h"):
    """
    Detect narrow isolated runs (<= max_tip_w px) inside `roi` currently assigned to `thick_mask`
    that sit separated on `exit_side` ('left'/'right' for axis='h', 'top'/'bottom' for axis='v')
    of the main thick run, and transfer them to `passing_mask`.
    """
    x0, y0, x1, y1 = roi
    new_thick = thick_mask.copy()
    new_pass = passing_mask.copy()
    moved = 0

    if axis == "h":
        for y in range(y0, y1 + 1):
            xs = np.flatnonzero(new_thick[y, x0 : x1 + 1]) + x0
            if xs.size == 0:
                continue
            runs = np.split(xs, np.where(np.diff(xs) > 1)[0] + 1)
            if len(runs) < 2:
                continue
            widest = max(runs, key=len)
            w_start, w_end = int(widest[0]), int(widest[-1])
            for r in runs:
                if len(r) > max_tip_w:
                    continue
                if exit_side == "left" and int(r[-1]) < w_start:
                    new_thick[y, r[0] : r[-1] + 1] = False
                    new_pass[y, r[0] : r[-1] + 1] = True
                    moved += len(r)
                elif exit_side == "right" and int(r[0]) > w_end:
                    new_thick[y, r[0] : r[-1] + 1] = False
                    new_pass[y, r[0] : r[-1] + 1] = True
                    moved += len(r)
    else:
        for x in range(x0, x1 + 1):
            ys = np.flatnonzero(new_thick[y0 : y1 + 1, x]) + y0
            if ys.size == 0:
                continue
            runs = np.split(ys, np.where(np.diff(ys) > 1)[0] + 1)
            if len(runs) < 2:
                continue
            widest = max(runs, key=len)
            w_start, w_end = int(widest[0]), int(widest[-1])
            for r in runs:
                if len(r) > max_tip_w:
                    continue
                if exit_side == "top" and int(r[-1]) < w_start:
                    new_thick[r[0] : r[-1] + 1, x] = False
                    new_pass[r[0] : r[-1] + 1, x] = True
                    moved += len(r)
                elif exit_side == "bottom" and int(r[0]) > w_end:
                    new_thick[r[0] : r[-1] + 1, x] = False
                    new_pass[r[0] : r[-1] + 1, x] = True
                    moved += len(r)

    return new_thick, new_pass, moved


def measure_halo_gap(mask_a: np.ndarray, mask_b: np.ndarray):
    """Measure exact minimum and median negative-space halo gap in pixels between two separated strokes."""
    dist_a = cv2.distanceTransform((~mask_a).astype(np.uint8), cv2.DIST_L2, 5)
    vals = dist_a[mask_b]
    if vals.size == 0:
        return {"min_gap_px": None, "p10_gap_px": None}
    # Subtract 1.0 because adjacent pixels have Euclidean distance 1.0 (0px gap)
    gaps = np.maximum(0.0, vals - 1.0)
    return {
        "min_gap_px": round(float(np.min(gaps)), 2),
        "p10_gap_px": round(float(np.percentile(gaps, 10)), 2),
    }


def detect_shared_bar(mask: np.ndarray, roi, axis: str = "h", coverage_ratio: float = 0.85):
    """Measure exact [x0, y0, x1, y1] bounds of a shared horizontal or vertical bar inside `roi`."""
    x0, y0, x1, y1 = roi
    sub = mask[y0 : y1 + 1, x0 : x1 + 1] > 0
    if axis == "h":
        row_cov = np.mean(sub, axis=1)
        rows = np.flatnonzero(row_cov >= coverage_ratio)
        if rows.size == 0:
            return None
        ry0, ry1 = int(rows[0]) + y0, int(rows[-1]) + y0
        cols = np.flatnonzero(np.any(mask[ry0 : ry1 + 1, x0 : x1 + 1], axis=0))
        rx0, rx1 = int(cols[0]) + x0, int(cols[-1]) + x0
    else:
        col_cov = np.mean(sub, axis=0)
        cols = np.flatnonzero(col_cov >= coverage_ratio)
        if cols.size == 0:
            return None
        rx0, rx1 = int(cols[0]) + x0, int(cols[-1]) + x0
        rows = np.flatnonzero(np.any(mask[y0 : y1 + 1, rx0 : rx1 + 1], axis=1))
        ry0, ry1 = int(rows[0]) + y0, int(rows[-1]) + y0
    return [rx0, ry0, rx1, ry1]


def symmetry_180_split(mask: np.ndarray, angle_deg: float = 0.0, pivot=None):
    """
    Half-plane proposal, not a letter classifier or pivot optimizer. Uses the
    tight-bbox center (or supplied pivot), pairs on-seam pixels lexicographically,
    and reports measured rotational mismatch. An odd center pixel cannot have
    a distinct 180-degree partner and belongs to A.
    Returns (half_a, half_b, info_dict).
    """
    mask=np.asarray(mask)
    if mask.dtype!=np.bool_ or mask.ndim!=2 or not np.any(mask):
        raise ValueError('symmetry_180_split needs a nonempty 2D boolean mask')
    if not np.isfinite(angle_deg): raise ValueError('angle_deg must be finite')
    ys,xs=np.nonzero(mask)
    if pivot is None:
        cx,cy=(xs.min()+xs.max())/2.,(ys.min()+ys.max())/2.
        pivot_method='tight bbox center; not optimized'
    else:
        cx,cy=map(float,pivot)
        if not np.isfinite(cx+cy): raise ValueError('pivot must be finite')
        pivot_method='supplied pivot; not optimized'
    rad = np.deg2rad(angle_deg)
    # Signed distance to line passing through (cx, cy) with direction (cos, sin)
    nx, ny = -np.sin(rad), np.cos(rad)
    xx, yy = _make_grid(mask.shape)
    signed = (xx - cx) * nx + (yy - cy) * ny
    seam=np.abs(signed)<1e-9
    seam_a=(yy<cy-1e-9)|((np.abs(yy-cy)<1e-9)&(xx<=cx))
    half_a=mask&((signed< -1e-9)|(seam&seam_a))
    half_b=mask&~half_a
    pa, pb = int(np.sum(half_a)), int(np.sum(half_b))
    delta_pct = abs(pa - pb) / max(1, pa + pb) * 100.0
    rx=np.rint(2*cx-xs).astype(int); ry=np.rint(2*cy-ys).astype(int)
    integral=np.allclose(2*cx-xs,rx,rtol=0,atol=1e-9) and np.allclose(2*cy-ys,ry,rtol=0,atol=1e-9)
    valid=(rx>=0)&(rx<mask.shape[1])&(ry>=0)&(ry<mask.shape[0])
    rotated=np.zeros_like(mask)
    if integral: rotated[ry[valid],rx[valid]]=half_a[ys[valid],xs[valid]]
    fullrot=np.zeros_like(mask)
    if integral: fullrot[ry[valid],rx[valid]]=True
    union=int(np.count_nonzero(mask|fullrot))
    return half_a, half_b, {
        "pivot": [float(cx), float(cy)],
        "angle_deg": angle_deg,
        "pixels_a": pa,
        "pixels_b": pb,
        "area_delta_pct": round(delta_pct, 4),
        "pivot_method":pivot_method,
        "lattice_preserving_pivot":bool(integral),
        "rotated_pair_mismatch_pixels":int(np.count_nonzero(rotated^half_b)) if integral else None,
        "source_rot180_iou":float(np.count_nonzero(mask&fullrot)/union) if integral and union else None,
        "unpaired_center_pixels":int(np.count_nonzero(mask&(np.abs(xx-cx)<1e-9)&(np.abs(yy-cy)<1e-9))),
        "semantic_ownership":"unverified; inspect letter topology and junction order",
    }
