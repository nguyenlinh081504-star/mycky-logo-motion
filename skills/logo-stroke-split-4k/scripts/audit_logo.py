#!/usr/bin/env python3
"""
audit_logo.py (v3) — Automated 4K logo auditor for logo-stroke-split-4k.

Capabilities:
  1. Multi-mode polarity & background detection (transparent PNG, dark-on-light,
     light-on-dark, and color/metallic logo on solid background via border color distance).
  2. 8-connected component isolation with exact bboxes, centroids, and median stroke widths.
  3. Automatic 180-degree rotational, horizontal-mirror, and vertical-mirror symmetry IoU check.
  4. Multi-threshold distance-transform junction hub detection across top major components.

Usage:
    python3 scripts/audit_logo.py <logo.png> --out-dir ./work_audit
"""

import argparse
import json
import os
import cv2
import numpy as np
from raster_io import read_image, write_image


def load_ink_mask(img_path: str, alpha_thresh: int = 127, luma_thresh: int = 128, color_dist_thresh: float = 35.0):
    """Load full-res image and auto-detect binary ink mask + polarity metadata."""
    img = read_image(img_path)

    h, w = img.shape[:2]
    if img.ndim == 2:
        bgr = cv2.cvtColor(img, cv2.COLOR_GRAY2BGR)
        gray = img
        alpha = np.full((h, w), 255, dtype=np.uint8)
        has_transparency = False
    elif img.shape[2] == 3:
        bgr = img
        gray = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)
        alpha = np.full((h, w), 255, dtype=np.uint8)
        has_transparency = False
    else:
        bgr = img[:, :, :3]
        alpha = img[:, :, 3]
        gray = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)
        has_transparency = bool(np.any(alpha < 255))

    alpha_fallback = False
    if has_transparency:
        ink = alpha > alpha_thresh
        if not np.any(ink) and np.any(alpha > 0):
            ink = alpha > 0
            alpha_fallback = True
        mode = "alpha_mask"
    else:
        # Sample 4 borders to infer background BGR color accurately (handles colored/gold/gradient logos)
        border_bgr = np.vstack([bgr[0, :, :], bgr[-1, :, :], bgr[:, 0, :], bgr[:, -1, :]]).astype(np.float32)
        bg_bgr = np.median(border_bgr, axis=0)
        bg_luma = float(0.114 * bg_bgr[0] + 0.587 * bg_bgr[1] + 0.299 * bg_bgr[2])

        # Check if logo has significant chromaticity (colored/gold/gradient logo)
        dist = np.linalg.norm(bgr.astype(np.float32) - bg_bgr[None, None, :], axis=2)
        opaque = (alpha > alpha_thresh) if has_transparency else np.ones((h, w), dtype=bool)
        color_ink = opaque & (dist > color_dist_thresh)

        # Fallback monochrome luminance mask
        luma_ink = opaque & (gray < luma_thresh if bg_luma >= 128 else gray > luma_thresh)
        # Prefer color_dist if it captures meaningfully more chromatic ink (e.g. gold on white or red on dark)
        if np.sum(color_ink) > np.sum(luma_ink) * 1.05:
            ink = color_ink
            mode = "color_bg_distance"
        else:
            ink = luma_ink
            mode = ("dark_on_light" if bg_luma >= 128 else "light_on_dark") + ("_with_alpha" if has_transparency else "")

    return img, ink.astype(np.uint8), {
        "width": w,
        "height": h,
        "has_transparency": has_transparency,
        "polarity_mode": mode,
        "total_ink_pixels": int(np.sum(ink)),
        "alpha_core_threshold": 0 if alpha_fallback else alpha_thresh,
        "alpha_core_fallback": alpha_fallback,
        "segmentation_is_heuristic": not has_transparency,
    }


def check_component_symmetry(comp_mask: np.ndarray, bbox):
    """Compute 180-deg rotational, H-mirror, and V-mirror IoU on tight component crop."""
    x, y, bw, bh = bbox
    crop = (comp_mask[y : y + bh, x : x + bw] > 0)
    if crop.size == 0:
        return {"rot_180_iou": 0.0, "h_mirror_iou": 0.0, "v_mirror_iou": 0.0}

    def iou(a, b):
        inter = int(np.sum(a & b))
        union = int(np.sum(a | b))
        return round(inter / union, 4) if union > 0 else 0.0

    rot180 = np.rot90(crop, 2)
    hflip = np.fliplr(crop)
    vflip = np.flipud(crop)
    return {
        "rot_180_iou": iou(crop, rot180),
        "h_mirror_iou": iou(crop, hflip),
        "v_mirror_iou": iou(crop, vflip),
    }


def detect_junction_candidates(ink: np.ndarray, comp_mask: np.ndarray, comp_tag: str, start_idx: int = 1, pad: int = 40):
    """Locate candidate crossing/junction ROIs via distance-transform local thickness peaks."""
    dist = cv2.distanceTransform(comp_mask, cv2.DIST_L2, 5)
    nz = dist[comp_mask > 0]
    if nz.size == 0:
        return [], 0.0

    kernel = np.ones((5, 5), np.uint8)
    dilated = cv2.dilate(dist, kernel)
    ridge = (dist == dilated) & (dist > 2.0)
    ridge_vals = dist[ridge]
    if ridge_vals.size == 0:
        return [], 0.0

    med_r = float(np.median(ridge_vals))
    # Use 1.25x median ridge half-width to catch thin-crossing-thick as well as thick-crossing-thick
    hub_mask = (dist > med_r * 1.25).astype(np.uint8)
    hub_mask = cv2.morphologyEx(hub_mask, cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8))
    n_hubs, _, stats, centroids = cv2.connectedComponentsWithStats(hub_mask, connectivity=8)

    h, w = ink.shape
    rois = []
    for idx in range(1, n_hubs):
        area = int(stats[idx, cv2.CC_STAT_AREA])
        if area < 16:
            continue
        x = int(stats[idx, cv2.CC_STAT_LEFT])
        y = int(stats[idx, cv2.CC_STAT_TOP])
        bw = int(stats[idx, cv2.CC_STAT_WIDTH])
        bh = int(stats[idx, cv2.CC_STAT_HEIGHT])
        # Skip elongated full-stem bands that are just uniformly thicker than a thin flourish
        aspect = max(bw, bh) / max(1, min(bw, bh))
        if aspect > 4.5 and area > 0.15 * int(np.sum(comp_mask)):
            continue
        rois.append({
            "id": f"J{start_idx + len(rois)}",
            "component": comp_tag,
            "center": [round(float(centroids[idx][0]), 1), round(float(centroids[idx][1]), 1)],
            "roi": [
                max(0, x - pad),
                max(0, y - pad),
                min(w - 1, x + bw + pad),
                min(h - 1, y + bh + pad),
            ],
            "hub_area": area,
        })
    return rois, round(med_r * 2.0, 2)


def main():
    parser = argparse.ArgumentParser(description="Audit 4K logo components, symmetry, and candidate junctions.")
    parser.add_argument("image", help="Path to full-resolution logo PNG")
    parser.add_argument("--out-dir", default="./work_audit", help="Output directory")
    parser.add_argument("--min-area", type=int, default=16, help="Ignore dust specks smaller than this")
    args = parser.parse_args()

    os.makedirs(args.out_dir, exist_ok=True)
    _, ink, meta = load_ink_mask(args.image)

    n_labels, labels, stats, centroids = cv2.connectedComponentsWithStats(ink, connectivity=8)
    components = []
    for i in range(1, n_labels):
        area = int(stats[i, cv2.CC_STAT_AREA])
        if area < args.min_area:
            continue
        bbox = [
            int(stats[i, cv2.CC_STAT_LEFT]),
            int(stats[i, cv2.CC_STAT_TOP]),
            int(stats[i, cv2.CC_STAT_WIDTH]),
            int(stats[i, cv2.CC_STAT_HEIGHT]),
        ]
        components.append({
            "comp_id": i,
            "area": area,
            "bbox": bbox,
            "centroid": [round(float(centroids[i][0]), 1), round(float(centroids[i][1]), 1)],
        })

    components.sort(key=lambda c: c["area"], reverse=True)

    junction_rois = []
    for rank, comp in enumerate(components[:6]):
        if comp["area"] < 300:
            continue
        comp_tag = f"C{rank + 1}"
        comp_mask = (labels == comp["comp_id"]).astype(np.uint8)
        comp["symmetry"] = check_component_symmetry(comp_mask, comp["bbox"])
        rois, est_w = detect_junction_candidates(ink, comp_mask, comp_tag, start_idx=len(junction_rois) + 1)
        comp["estimated_stroke_width_px"] = est_w
        junction_rois.extend(rois)

    h, w = ink.shape
    vis = np.full((h, w, 3), 255, dtype=np.uint8)
    palette = [
        (30, 80, 220),   # crimson
        (220, 110, 20),  # blue
        (30, 160, 40),   # green
        (180, 40, 180),  # purple
        (0, 140, 230),   # orange
        (160, 160, 20),  # teal
    ]
    for rank, comp in enumerate(components):
        color = palette[rank % len(palette)]
        vis[labels == comp["comp_id"]] = color
        x, y, bw, bh = comp["bbox"]
        cv2.rectangle(vis, (x, y), (x + bw, y + bh), color, max(2, w // 1000))
        cv2.putText(
            vis,
            f"C{rank + 1} ({comp['area']}px)",
            (x, max(28, y - 10)),
            cv2.FONT_HERSHEY_SIMPLEX,
            max(0.65, w / 2500.0),
            color,
            max(2, w // 1200),
            cv2.LINE_AA,
        )

    for j in junction_rois:
        x0, y0, x1, y1 = j["roi"]
        cv2.rectangle(vis, (x0, y0), (x1, y1), (0, 0, 0), max(2, w // 1200))
        cv2.putText(
            vis,
            f"{j['id']}({j['component']})",
            (x0 + 4, y0 + 24),
            cv2.FONT_HERSHEY_SIMPLEX,
            max(0.55, w / 2800.0),
            (0, 0, 0),
            max(2, w // 1400),
            cv2.LINE_AA,
        )

    map_path = os.path.join(args.out_dir, "components_map.png")
    write_image(map_path, vis)

    report = {
        "source": os.path.abspath(args.image),
        "meta": meta,
        "component_count": len(components),
        "components": components,
        "candidate_junctions": junction_rois,
    }
    report_path = os.path.join(args.out_dir, "audit_report.json")
    with open(report_path, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)

    print(f"Source: {w}x{h} | Polarity: {meta['polarity_mode']} | Ink: {meta['total_ink_pixels']} px")
    print(f"Components found: {len(components)} | Candidate junctions: {len(junction_rois)}")
    for rank, comp in enumerate(components[:6]):
        sym = comp.get("symmetry")
        if sym:
            print(f"  C{rank + 1}: area={comp['area']}px w~{comp.get('estimated_stroke_width_px', 0)}px "
                  f"sym(rot180={sym['rot_180_iou']}, h={sym['h_mirror_iou']}, v={sym['v_mirror_iou']})")
    for j in junction_rois:
        print(f"  {j['id']} [{j['component']}]: roi={j['roi']} center={j['center']}")
    print(f"Saved: {map_path} and {report_path}")


if __name__ == "__main__":
    main()
