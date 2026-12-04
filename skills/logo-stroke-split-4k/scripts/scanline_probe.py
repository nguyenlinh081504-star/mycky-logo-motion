#!/usr/bin/env python3
"""
scanline_probe.py (v3) — Dual-axis & auto-axis scanline auditor for logo-stroke-split-4k.

Capabilities:
  - Supports --axis h (horizontal rows, x(y)), --axis v (vertical cols, y(x)),
    or --axis auto (evaluates both axes and selects the cleaner separated-to-merged axis).
  - Flags MERGED (single run), NARROW_TIP (isolated thin run <= tip-max-w),
    and WIDTH_JUMP (sharp width spike indicating exact merge entry/exit lines).

Usage:
    python3 scripts/scanline_probe.py <logo.png> --roi x0,y0,x1,y1 --axis auto --step 1
"""

import argparse
import os
import sys
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from audit_logo import load_ink_mask


def extract_runs(line_1d: np.ndarray, offset: int):
    xs = np.flatnonzero(line_1d)
    if xs.size == 0:
        return []
    splits = np.where(np.diff(xs) > 1)[0] + 1
    runs = []
    for grp in np.split(xs, splits):
        s = int(grp[0]) + offset
        e = int(grp[-1]) + offset
        runs.append((s, e, e - s + 1))
    return runs


def score_axis(crop: np.ndarray, axis: str):
    """Score how cleanly an axis separates a crossing (prefers both >=2-run flanks and a compact 1-run merged band)."""
    n_lines = crop.shape[0] if axis == "h" else crop.shape[1]
    counts = []
    for i in range(n_lines):
        line = crop[i, :] if axis == "h" else crop[:, i]
        counts.append(len(extract_runs(line, 0)))
    n_sep = sum(1 for c in counts if c >= 2)
    n_merged = sum(1 for c in counts if c == 1)
    # Best axis has both separated flanks AND a merged band (neither all-merged nor all-empty)
    return (min(n_sep, n_merged) * 2 + n_sep), n_sep, n_merged


def main():
    parser = argparse.ArgumentParser(description="Probe ink runs across a junction ROI.")
    parser.add_argument("image", help="Path to full-resolution logo PNG")
    parser.add_argument("--roi", required=True, help="ROI as x0,y0,x1,y1")
    parser.add_argument("--axis", choices=["h", "v", "auto"], default="auto", help="h=horizontal (x(y)), v=vertical (y(x)), auto=pick best")
    parser.add_argument("--step", type=int, default=1, help="Row/column step")
    parser.add_argument("--tip-max-w", type=int, default=10, help="Flag narrow isolated runs <= this width as potential exit tips")
    parser.add_argument("--jump-thresh", type=int, default=8, help="Flag total-width jump >= this px between adjacent sampled lines")
    args = parser.parse_args()

    x0, y0, x1, y1 = [int(v.strip()) for v in args.roi.split(",")]
    _, ink, _ = load_ink_mask(args.image)
    h, w = ink.shape
    x0, y0 = max(0, x0), max(0, y0)
    x1, y1 = min(w - 1, x1), min(h - 1, y1)
    crop = ink[y0 : y1 + 1, x0 : x1 + 1]

    axis = args.axis
    if axis == "auto":
        sh, sep_h, m_h = score_axis(crop, "h")
        sv, sep_v, m_v = score_axis(crop, "v")
        axis = "h" if sh >= sv else "v"
        print(f"Auto-axis selected: {axis} (h: sep={sep_h}, merged={m_h} | v: sep={sep_v}, merged={m_v})")

    axis_label = "y" if axis == "h" else "x"
    coord_offset = x0 if axis == "h" else y0
    start_idx = y0 if axis == "h" else x0
    length = crop.shape[0] if axis == "h" else crop.shape[1]

    print(f"ROI=[{x0},{y0},{x1},{y1}] axis={axis} ({axis_label}-scan) step={args.step}")
    run_counts = []
    prev_max_w = None
    for i in range(0, length, args.step):
        line = crop[i, :] if axis == "h" else crop[:, i]
        runs = extract_runs(line, coord_offset)
        coord = start_idx + i
        run_counts.append((coord, len(runs)))
        max_w = max((r[2] for r in runs), default=0)
        flags = []
        if len(runs) == 1:
            flags.append("MERGED")
        elif len(runs) >= 2 and any(r[2] <= args.tip_max_w for r in runs):
            flags.append("NARROW_TIP")
        if prev_max_w is not None and abs(max_w - prev_max_w) >= args.jump_thresh:
            flags.append(f"WIDTH_JUMP({max_w - prev_max_w:+d})")
        prev_max_w = max_w

        flag_str = f"  [{','.join(flags)}]" if flags else ""
        runs_str = ", ".join([f"({s}..{e}:w={rw})" for s, e, rw in runs])
        print(f"{axis_label}={coord:4d} | n={len(runs)} | {runs_str}{flag_str}")

    merged = [c for c, n in run_counts if n == 1]
    if merged:
        print(f"\nSummary: single-run (merged) {axis_label} span = [{merged[0]}..{merged[-1]}] ({len(merged)} sampled lines)")
    else:
        print(f"\nSummary: no single-run merged lines found along axis={axis}.")


if __name__ == "__main__":
    main()
