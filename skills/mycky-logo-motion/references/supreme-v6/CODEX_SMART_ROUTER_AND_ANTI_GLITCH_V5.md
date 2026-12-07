# CODEX V5 UPGRADE SPEC: SMART LESSON ROUTER & ZERO-GLITCH LOGIC GATEKEEPER

**Target Repo:** `mycky-logo-motion` (upgrades V4.5 Cognitive Agent -> **V5.0 Intelligent Selector & Continuity Auditor**).

**Core Goal:** Whenever a user drops ANY new logo into Codex, Codex MUST NOT guess or force a generic morph. Instead, it:

1. **Fingerprints** the logo's real geometry (`LogoTopologyFingerprint`).

2. **Filters & Scores** the full lesson bank (`L01–L34`) using compatibility weights + **Hard Veto Rules** so illogical or tangled morphs are mathematically impossible.

3. **Audits** every rendered frame with **4 Zero-Jump / Zero-Blink Gates** before delivering the final 60fps MP4.

## 1. Stage 1 — Automatic `LogoTopologyFingerprint` (Measured, Never Guessed)

Before picking any lesson, Codex runs `analyze_logo_topology(target_png, source_letters)` and outputs a deterministic JSON fingerprint:

```
{
  "letter_count": 2,
  "n_components": 4,
  "crossing_count": 2,
  "has_precarved_halo_gaps": true,
  "stroke_contrast_ratio": 3.4,
  "angularity_score": 0.78,
  "curvature_score": 0.22,
  "symmetry": {"vertical": 0.12, "horizontal": 0.08, "rot180": 0.05},
  "negative_space_holes": 1,
  "source_closed_loops": 1,
  "target_closed_loops": 0,
  "is_monoline": false,
  "aspect_ratio": 1.15
}

```

### Exact Feature Definitions

* **`n_components`:** Connected components with area `>= 0.4%` of total ink area (excludes tiny punctuation dots unless marked as accent).

* **`crossing_count`:** Count of stroke-over-stroke junctions or parallel narrow white halo cuts (`gap_w <= 0.35 * median_stroke_w`) separating adjacent dark ink lobes.

* **`stroke_contrast_ratio`:** `percentile_90(distance_transform_ridge) / percentile_15(distance_transform_ridge)` — `>= 2.2` indicates high-contrast Didone/Luxury Serif; `<= 1.45` indicates geometric/monoline.

* **`angularity_score`:** Fraction of contour perimeter lying on straight line segments (`approxPolyDP` error `<= 1.5px`) with acute/sharp corners (`< 110°`).

* **`loop_topology_delta`:** `abs(source_closed_loops - target_closed_loops)` — detects when a closed letter (`D`, `B`, `O`, `P`, `R`, `A`) opens up or gains a hidden negative-space hole!

## 2. Stage 2 — Smart Lesson-Bank Filter & Hard Veto Rules (`L01–L34`)

Codex evaluates every candidate lesson pipeline in `lesson_registry.json` (`L01–L34`), applies **Hard Veto Rules FIRST**, then ranks surviving candidates by weighted topology match score (`0–100`):

### Mandatory Hard Veto Rules (Eliminates Illogical / Glitchy Animations)

| Veto ID | Trigger Condition | VETOED (Forbidden) Operator | REQUIRED Safe Alternative | Why (Prevents Glitch) | 
| ----- | ----- | ----- | ----- | ----- | 
| **`VETO_01`** | `crossing_count >= 1` or `has_precarved_halo_gaps == true` | Raw full-logo SDF morph or single-contour morph | **`L25`** (`OP_TRIM_PATH_INTERLOCK`) or `logo-stroke-split-4k` per-letter decomposition | Prevents strokes tangling, melting across halo gaps, or jumping over/under mid-frame | 
| **`VETO_02`** | `stroke_contrast_ratio >= 2.2` (Luxury Didone Serif) | Polygon vertex-to-vertex morph from sans font | **`L27`** (`OP_SANS_TO_LUXURY_SERIF_SCULPT` via per-letter SDF + optical slit) | Prevents twisted triangles and jagged serif kinks when sprouting new sharp terminals | 
| **`VETO_03`** | `source_closed_loops > target_closed_loops` AND `angularity_score >= 0.60` | Direct whole-letter morph (`D -> 7` or `W -> shards`) | **`L28`** (`OP_SUBTRACTIVE_SHARD_CARVE` stem-dissolve FIRST + `OP_ARC_TO_WEDGE_MORPH`) -> **`L29`** (`OP_SHARD_MAGNETIC_LOCK`) | Prevents ugly loop-collapse "blob soup"; shows clear design logic step-by-step | 
| **`VETO_04`** | `n_components >= 4` AND `angularity_score >= 0.65` | Single-blob morph of all pieces together | **`L34`** (`OP_STAGGERED_SHARD_ASSEMBLY`) or **`L28 + L29`** | Prevents floating shards teleporting or snapping randomly | 
| **`VETO_05`** | `symmetry.rot180 >= 0.88` or `symmetry.vertical >= 0.88` | Asymmetric arbitrary morph | **`L06 / L18`** (Mirror Unfold / 180° Rotational Clone) | Preserves mathematical symmetry logic — viewer instantly sees the mirror rule | 
| **`VETO_06`** | Hidden negative-space icon/letter detected (`negative_space_holes >= 1` formed between 2 letters) | Plain solid fade without highlighting counter | **`L29/L24`** + **`L32`** (`OP_NEGATIVE_SPACE_WINDOW_WIPE` brief accent pulse) | Makes hidden negative-space cleverness immediately readable | 

### Smart Scoring Formula (Tie-Breaker Among Non-Vetoed Candidates)

```
score = (
    0.30 * topology_match(fp, lesson.ideal_fp)
  + 0.25 * component_count_match(fp.n_components, lesson.component_range)
  + 0.20 * style_match(fp.stroke_contrast_ratio, fp.angularity_score, lesson.style_profile)
  + 0.15 * logic_readability_score(lesson)   # prefers step-by-step visible design transformations
  + 0.10 * transition_synergy(lesson, wordmark_type)
)

```

Codex MUST log a concise **`SelectionRationale`** before rendering:

> Example: `Fingerprint(letters=2, components=4, crossings=0, contrast=1.35, angularity=0.81, loop_delta=1) -> VETO_03 triggered (blocked raw morph) -> Selected Pipeline: L28 (Stem-Dissolve + Shard Carve + Arc-to-Wedge) + L29 (Magnetic Lock) + L26B (Counter-Slide Blur Wordmark) + L31 (Dual-Mockup Match Cut) [score=94.2]`.

## 3. Stage 3 — 4-Gate Zero-Jump / Zero-Blink Continuity Auditor (Mandatory Before Export)

Every rendered animation MUST pass all 4 mathematical QA gates in `audit_motion_continuity(frames, target_logo_mask)` before Codex exports the final MP4. If ANY gate fails, Codex **auto-repairs** (increases sub-steps, switches to fallback operator, or trims offending frame) and re-runs the audit (max 2 auto-repair loops):

| Gate | Metric Measured | Pass Threshold | What It Catches | 
| ----- | ----- | ----- | ----- | 
| **Gate 1 — Zero Stroke Jump** | Frame-to-frame mask IoU & Hausdorff distance on all non-cut motion frames | `IoU(f_t, f_{t+1}) >= 0.86` AND `centroid_jump <= 18px/frame` (unless inside explicit `L26/L29/L30` blur snap) | Sudden stroke teleports, broken morph jumps, missing interpolation frames | 
| **Gate 2 — Zero Blink / Orphan Flicker** | Per-frame connected-component count `C(t)` stability window (`3 frames`) | Zero 1–2 frame transient spikes (\` | C(t) - C(t-1) | 
| **Gate 3 — Exact Target Logo Lock** | Final settle frame vs. client's exact target logo PNG | `IoU(f_final, target) >= 0.992` AND \` | Δcx | 
| **Gate 4 — Pure Background & Clean Halo** | Background pixel audit on white animation scenes | `99.9%` of background pixels == `(255, 255, 255)` (zero gray blur box around moving text/shards) | Gray bounding boxes from naive BGR motion blur or uncleaned alpha | 

## 4. Prompt Ready-to-Paste for Codex (`mycky-logo-motion`)

```
Read both `CODEX_LESSON_PACK_K500_WD_L25_L30.md` and `CODEX_SMART_ROUTER_AND_ANTI_GLITCH_V5.md` and upgrade `mycky-logo-motion` to V5.0:
1. Implement `LogoTopologyFingerprint` (`analyze_logo_topology`) measuring real pixel/vector geometry: `n_components`, `crossing_count`, `has_precarved_halo_gaps`, `stroke_contrast_ratio`, `angularity_score`, `symmetry`, and `loop_topology_delta`.
2. Register Lessons L25–L34 into the unified lesson registry (`L01–L34`) and upgrade the Agent Planner with the Smart Lesson-Bank Scorer + all 6 Hard Veto Rules (`VETO_01` through `VETO_06`) so it automatically filters out illogical/tangled morphs and logs a clear `SelectionRationale`.
3. Implement `audit_motion_continuity` with all 4 mandatory QA gates (Gate 1 Zero Stroke Jump, Gate 2 Zero Blink/Orphan Flicker, Gate 3 Exact Target Lock >= 0.992 IoU, Gate 4 Pure `#FFFFFF` Background) with automatic fallback/repair before final MP4 delivery.
4. Add comprehensive unit & integration tests covering:
   - Fingerprint extraction on Gothic interlock, Didone luxury serif, and geometric shard logos
   - Every Hard Veto Rule (`VETO_01`–`VETO_06`) verifying forbidden operators are rejected
   - All 4 Continuity QA Gates (including synthetic jump/blink failure detection tests)
   - Verify 100% of existing and new tests pass cleanly.

```