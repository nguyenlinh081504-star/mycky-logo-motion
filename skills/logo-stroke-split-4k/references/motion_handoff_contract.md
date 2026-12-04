# Ownership and motion handoff

The packer writes full **source-canvas** PNGs; no implicit crop, resize or recentering. Coordinates use top-left origin and original pixel centers. A core centroid is a measured statistic, not an approved optical/animation pivot.

## Two asset sets with different composition rules

- `<CLASS>_exclusive.png`: exactly one observed owner per retained alpha pixel. These files are reloaded for the automated lockup reconstruction. `exclusive_masks.npz` preserves the core boolean class masks; soft-alpha ownership is reflected in PNGs and `alpha_export` metadata.
- `<ROLE>_target_pure.png`: union of the role's configured exclusive pieces, including shared bars. The same shared bar may appear in multiple role files. **Do not stack all pure files to claim exact reconstruction**; their shared alpha can accumulate. At rest, render each shared class once, mask duplicate role copies, or define one visible owner at that moment.

For transparent inputs, the full-scope reference is independently built from all source pixels with alpha >0, retaining original RGB and alpha. Hidden RGB at alpha=0 is normalized to zero. For a subset scope, source-core seeds outside it block AA inheritance; the scoped reference includes only AA inherited by scope seeds. Opaque inputs are compared to binary source segmentation, not a recovered transparent original.

## Outputs and proof

`geometry_spec.json` includes source/config/mask SHA-256, source metadata, all three conservation counts, class stats, inferred class assignments, shared ownership, alpha policy, legacy geometry plus provenance-aware boundaries, role exports, and roundtrip metrics.

`qa_roundtrip.json` records exact RGBA mismatch count, maximum channel error, positive-alpha overlap count and four background comparisons. `qa_reconstructed.png` is reconstructed from reloaded exclusive PNGs. Every mismatch/overlap fails packaging. This proves source fidelity within scope; wrong semantic ownership can still pass.

`stroke_split_debug.png` and `qa_junction_zooms.png` (when ROIs exist) support visual QA. Small components are warnings; a legitimate accent should not be automatically reassigned by majority. `MANIFEST_SHA256.txt` hashes this run's output files when `--sha256` is used. Existing output directories are refused to avoid overwriting another result or mixing stale evidence. A failed run cleans only its generated sibling staging directory and produces no final folder.

## Motion metadata

`motion_handoff.json` follows [motion_handoff.schema.json](../templates/motion_handoff.schema.json). Each role carries:

- `owner`: stable semantic owner ID, `pieces`: exclusive class IDs, `file`: full-canvas pure PNG.
- `provenance`: `measured`, `inferred`, or `reconstructed` for role interpretation. Defaults to `inferred`.
- `pivot`: `xy`, `provenance` and optional `basis`. A missing config pivot defaults to the measured core centroid but is labeled `inferred`, because its suitability for motion is unverified.
- `occlusion`: per-junction `junction_id`, `other_role`, `relation` (`over`, `under`, `shared`, `unknown`) and `provenance`; optional evidence explains the decision. An empty list yields `occlusion_status: unspecified`; never read that as “no occlusion.”

Top-level `junctions` supplies the IDs and ROIs. `boundaries` keeps fitted equations/ROIs and evidence. `shared_owners` defines duplication semantics. `reconstructed_assets` lists separate hidden-contour assets with a role, path and evidence; these are declared external references, not generated, copied or pixel-verified by the packer. Deliver the actual referenced source asset separately when the task calls for it. Label the file's path as portable relative to the handoff package when possible.

For new work, state provenance for each boundary. Legacy `geometry` is preserved unchanged and explicitly labeled unspecified in `geometry_spec.json`; its contents are not automatically upgraded to measured evidence. The schema is a downstream interface; the packer also validates IDs and references that JSON Schema alone cannot resolve. No timeline or animation is invented by this static splitting step.
