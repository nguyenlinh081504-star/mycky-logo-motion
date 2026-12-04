# Measured boundary models and helper limits

All ROIs are inclusive `[x0,y0,x1,y1]` in original pixel-center coordinates. A fit measures visible samples. Its continuation through an occlusion is inferred even if residuals are zero.

## Choosing a local model

`fit_boundary.py --model auto --axis auto` accepts at least 12 finite `[x,y]` visible edge samples, one point per scanline. Auto axis uses the longer sample span: `h` means `x=f(y)`, `v` means `y=f(x)`. Override it when the edge doubles back or its tangent makes that choice unsuitable.

The selector sorts samples along the independent coordinate, holds out every fourth sample, and evaluates linear, single-branch circular and centered cubic candidates. It chooses the fewest parameters among models that meet **training, held-out and full-refit maximum dependent-coordinate error** gates. The output retains all candidate scores and the sample domain. Default 1px is a starting budget; set an appropriate `--max-err` for the source and intended junction. This is deterministic model selection, not automatic recognition of a logo.

| Evidence | Candidate | Application |
|---|---|---|
| Straight visible edge on both sides | Linear | Cut only the merged band; typical target ≤0.6px visible-edge error |
| Smooth local hook/serif | Centered cubic | Use samples immediately before and after crossing; check seam continuity; typical target ≤1px |
| Circular bowl with a stable single branch | Circle | Reject collinear/degenerate samples; inspect radial and dependent-coordinate error; typical radial target ≤0.8px |
| Already separated scanline runs | Run identity | Assign whole contiguous runs; a global curve can shave a fringe off the neighboring stroke |
| Thin visible exit beyond a thick stroke | Local tip transfer | Inspect the far-side runs and transfer only the confirmed tip |

Holdout points are from visible bands. Passing them does **not** validate the unseen middle, extrapolation outside `domain`, an elliptical bowl fitted as a circle, or a wrong owner. If every model fails, inspect that ROI, correct noisy/mixed samples, split a genuinely piecewise edge into local bands, or ask about that local ambiguity. Do not silently relax gates until one model passes.

The explicit `fit_linear`, `fit_cubic`, `fit_circle`, `eval_model` APIs remain available. The linear/cubic model evaluator does not evaluate circles: use radial classification with `apply_arc_cut`. Auto-selector circle output includes `axis` and `branch` for inspection. Center/radius are rounded to four decimals by the legacy fitter; pixel-level cut QA remains necessary.

## Geometric helper boundaries

- `apply_linear_cut`, `apply_cubic_cut`, `apply_arc_cut` return two complementary masks **inside the ROI only**, both zero outside it. Merge them into the project masks explicitly; never replace an entire class with a local return value. Supply valid source-canvas ROIs and the correct axis/keep side.
- `classify_separated_runs` and `recover_exit_tips` are geometric proposals, not semantic letter classifiers. Their tolerance and tip width are source-pixel values; inspect local results.
- `detect_shared_bar` returns a projection-based bounding box. It can bridge separated dense bands, so intersect any proposed bar with observed ink and inspect it. Shared semantics come from the user/reference or clear letter evidence, not from a box alone.
- `measure_halo_gap` reports approximate minimum and 10th-percentile center-to-center Euclidean distances minus 1px, using OpenCV's distance transform. It is **not** a perpendicular gap profile or a median gap. Record that measurement definition; use local normal samples when perpendicular spacing matters.
- `symmetry_180_split` uses the tight-bbox center, or a supplied pivot, and a half-plane. On-seam rotational pairs are split deterministically. It reports source rotational IoU, pair mismatch, lattice compatibility and any fixed center pixel. The pivot is **not optimized**, and a central pixel cannot belong to two exclusive partners. No area-balance guarantee is made. An asymmetric shape or a letter crossing the dividing line may need a different ownership boundary despite a good IoU.

Keep equation, axis, ROI, visible sample evidence and `measured`/`inferred` provenance together in `boundaries`. Hidden reconstruction belongs in `reconstructed_assets` and outside conservation masks.
