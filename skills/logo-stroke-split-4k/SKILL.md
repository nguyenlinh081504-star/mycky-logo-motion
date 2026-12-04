---
name: logo-stroke-split-4k
description: Use when separating visible strokes, shared bars, or overlapping letters in a raster logo or monogram; preparing per-letter PNGs, a stroke_split_debug map, or measured geometry for animation; or handling tách nét logo, tách giao điểm, chia màu nét. Provides strict pixel conservation, transparent alpha preservation, exclusive-layer reconstruction QA, and motion ownership metadata. Does not recover hidden strokes automatically or perform full vectorization or video rendering.
---
# Logo Stroke Split 4K — v4

Separate observed source pixels into exclusive classes, preserve their color and alpha, and distinguish measured evidence from inferred ownership. A pixel-perfect reconstruction proves fidelity to the source scope; it does not prove that a letter interpretation is correct.

Use the highest-resolution supplied original. A 4K canvas is supported, not a reason to upscale a small screenshot. Keep working data and final files at the locations authorized by the user.

## Choose the right work

- Visible stroke ownership and junction cuts: use this toolkit.
- Reconstructing obscured contours: explicitly mark those assets `reconstructed`, keep them outside the observed-pixel proof, and use `logo-unweave` if available and relevant.
- Letter-to-icon animation or a Mycky motion reference: pair with `mycky-logo-motion` only when the task includes that motion work. Static splitting alone does not require it.

## Workflow

1. **Audit and inspect.** Run `scripts/audit_logo.py SOURCE --out-dir WORK/audit`. Inspect the source and component map. Alpha masks are measured from source alpha; opaque background segmentation and junction proposals are heuristics. Rings, dots, wordmarks and separate components need independent roles when appropriate. A high symmetry score is a clue, not a letter ownership decision.
2. **Resolve each local junction.** Run `scripts/scanline_probe.py SOURCE --roi x0,y0,x1,y1 --axis auto`. Inspect both axes and the entry/exit tips. A one-run scanline is only a merge candidate. Use whole-run assignment where a background gap already separates strokes. Fit visible edge samples with `scripts/fit_boundary.py --points points.json --model auto --axis auto --out fit.json`; read [boundary models](references/boundary_models.md) for model gates, assumptions and helper limits.
3. **Assign explicit ownership.** Write a project split script using `scripts/split_helpers.py`. Save full-canvas nonempty boolean class masks in `masks.npz`, and adapt [the config template](templates/split_config.template.json). A shared bar is one exclusive class; `shared_owners` duplicates it only in role exports. Do not paint background gaps or add unseen contours to exclusive masks. Record boundary evidence and role pivots/occlusions in the config.
4. **Verify and package.** Run the command below into a **new** output directory. All three conservation counts must be zero. The tool rejects wrong mask shapes/types, empty classes/scopes, unknown/duplicate IDs, unsafe export names and failed image writes. It then reloads exclusive PNGs and checks exact RGBA reconstruction plus black/white/gray/magenta composites. See [handoff contract](references/motion_handoff_contract.md).
5. **Inspect the result.** View `stroke_split_debug.png`, `qa_reconstructed.png`, and every junction in `qa_junction_zooms.png` at native size and 5× nearest-neighbor zoom. Check recognizable letter topology, shared bars, thin exits, counters and negative-space gaps. Review small-island warnings locally; legitimate dots/serifs can be whitelisted. Read [QA guidance](references/qa_checklist_and_fixes.md) if a defect appears. Numeric PASS alone is insufficient for semantic ownership.

```text
python -B scripts/verify_and_pack.py SOURCE.png --masks WORK/masks.npz --config WORK/split_config.json --out-dir NEW_DELIVERABLES --sha256
```

Transparent source pixels keep original RGB and alpha. A single labeled source-core seed owns each soft-alpha pixel, including distance ties; AA ownership is inferred. RGB or fully opaque BGRA sources get a binary transparent mask. Their original matte alpha cannot be uniquely recovered; do not describe that export as original AA recovery. A transparent logo with a faint detached mark still needs a visual ownership check.

Ask the user only when a **specific unresolved local region** changes letter identity or over/under order: show its ID/crop, the competing interpretations and the evidence that is missing. Continue measured work elsewhere. Do not ask for an entire logo interpretation because one junction is unclear, and do not invent a hidden path to avoid a local question.

## Runtime and regression checks

Python 3.10+ with [requirements.txt](requirements.txt); NumPy and OpenCV only. Raster I/O uses byte buffers for Windows Unicode paths. Set `TMP`, `TEMP` and dependency caches to the authorized work drive before installing/running. Scripts neither download dependencies nor configure machine-wide Python.

```text
python -B scripts/self_test.py --scratch AUTHORIZED_WORK/split-tests -v
```

The suite exercises original outside-scope/AA-tie/opaque-halo failures, malformed masks/configs, failed writes, scoped ownership, shared copies, tampered roundtrips, 4096-pixel-wide exports, boundary holdouts and odd-center symmetry limits. `--scripts OTHER/scripts --baseline` isolates the three original numeric regressions using Unicode I/O adapters only in the test harness. Read [QA guidance](references/qa_checklist_and_fixes.md) for the scope of these synthetic checks.
