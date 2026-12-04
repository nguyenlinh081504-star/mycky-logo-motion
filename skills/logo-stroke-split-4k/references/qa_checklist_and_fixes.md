# Visual and numeric QA

Inspect full-view debug, reconstructed source, and local raw/split zooms. Verify letter readability and over/under order separately from source-pixel conservation.

| Observation | Inspect before correcting |
|---|---|
| Triangular stub across an arc | Linear extrapolation beyond visible straight evidence; local curve and merged-band extent |
| 1px fringe along a separated stem | A global cut shaved a whole run; use run identity outside the merged band |
| Miscolored hairline exit | Visible far-side run and actual passing owner; tip-width heuristic alone is insufficient |
| Shallow diagonal steps | Wrong independent axis, sparse samples, or a source that is itself low resolution |
| Tiny isolated island | Reported class/center and original source; distinguish a cut sliver from a deliberate dot/serif |
| Jagged binary edge on RGB input | Original alpha was flattened; request transparent/vector original if needed, or explicitly agree an estimated matte recovery outside this exporter |
| White/colored fringe on a transparent source | Source may already contain matte-contaminated RGB; preserving original RGBA does not remove that contamination |
| Poor twin-half symmetry | Pivot compatibility, source IoU, seam pair mismatch and fixed center pixel; the half-plane may also be semantically wrong |
| Shared bar too dark in a motion lockup | Pure role PNGs were stacked with duplicated shared alpha; compose exclusive assets once per class |

Do not replace an unmeasured edge with an “exact” equation because it looks smooth. Update only the evidence-supported local region, rerun the packer into a new output version, and re-inspect the affected junction plus the full lockup.

## Regression scope

Run `python -B scripts/self_test.py --scratch WORK/split-tests -v`. Tests create real synthetic PNG/NPZ/config fixtures under that work directory and clean only their temporary test folders. They exercise Unicode paths and CLI outputs, invalid mask/config cases, shared and scoped alpha assignment, failed writes, exact reconstruction (including tampering/duplicate-layer rejection), 4096-pixel-wide export, model holdouts and odd-center symmetry limits. They do not establish performance at every 4K aspect ratio, correct interpretation of arbitrary logos, hidden-contour recovery, or all color-matte cases.

`--scripts PATH --baseline` runs three original numeric regressions through real Unicode PNG I/O adapters in the harness, so the original Windows path defect does not hide them. Baseline v3: outside_ink=1 still reports PASS, a tied alpha80 sample is dropped, and a 9px opaque BGRA mask exports 37 nonzero-alpha pixels. v4 makes all three tests pass. Other runtime behavior uses the actual unadapted CLI.
