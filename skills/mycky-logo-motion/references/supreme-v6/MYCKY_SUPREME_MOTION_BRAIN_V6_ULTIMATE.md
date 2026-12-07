# MYCKY SUPREME MOTION BRAIN V6.0 — ULTIMATE ARCHITECTURE FOR CODEX

**Target Repository:** `mycky-logo-motion` (evolves V4.5 -> **V6.0 Supreme Cognitive Motion Engine**).  
**Unified Synthesis of 7 Core Disciplines:**
1. `mycky-logo-motion` (TikTok 1080x1920 60fps safe framing, `#FFFFFF` purity, 0.70s settle hold, zero ghosting)
2. `logo-stroke-split-4k` (4K pixel-exact stroke & junction splitting, 5x zoom junction QA)
3. `logo-unweave` (obscured/shared contour restoration, compound counter preservation, open-hook integrity)
4. `logo-animation` (one clear technique per logo, <=2.5s reveal discipline, sound-logo peak settle sync)
5. `motion-art-direction` (motion personality lock, hierarchy Hero > Support > Texture, restraint & hold discipline)
6. `motion-animate` (4 anti-slop laws: zero linear easing, sequential stagger, subtle continuous camera breath, non-metronomic rhythm)
7. `motion-director` (deterministic timing tokens, stack routing, QA rubric)

---

## THE 5-LAYER SUPREME BRAIN PIPELINE

Every time a user submits ANY logo (`PNG` or `SVG`) + optional source letters/brand vibe, Codex executes these 5 deterministic layers in strict order:

### LAYER 1 — Art-Direction Personality Lock (`PersonalitySelector`)
Pick **EXACTLY ONE** Motion Personality from the brand brief & logo geometry and obey it across every frame (never mix personalities inside one logo):

| Personality | Brand Fit | Signature Ease | Overshoot Cap | Base Timing Unit | Reveal Budget |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **`PREMIUM_LUXURY`** | Fashion, jewelry, beauty, Didone serif, high-contrast monograms | `cubic-bezier(0.4, 0, 0.2, 1)` (`quintInOut` on SDF) | **`0%`** (strictly zero bounce) | `0.45s` | `2.0s – 2.5s` |
| **`MINIMAL_TECH`** | Modern SaaS, architecture, clean geometric monoline | `cubic-bezier(0.22, 1, 0.36, 1)` (`cubicInOut` draw) | `0% – 2%` | `0.35s` | `1.5s – 2.2s` |
| **`ENERGETIC_BRUTALIST`** | Coffee bar, sport, streetwear, angular polygon shards (`W+D` Case 3) | `expoOut` (`1 - 2^-10u`) | `2% – 5%` micro-impact | `0.26s` | `1.4s – 2.0s` |
| **`PLAYFUL_LIFESTYLE`** | Cute F&B, kids, friendly mascot/rounded marks | `backOut(1.06)` (capped `<= 1.06`) | `4% – 6%` | `0.32s` | `1.6s – 2.2s` |

**Restraint Rules (Mandatory):**
- **One Hero Per Frame:** Never animate icon, wordmark, and background simultaneously at peak velocity. Order: `Source Letters -> Icon Transformation (Hero) -> Micro Hold (0.15s) -> Wordmark Snap (Support) -> Settle Hold (0.70s)`.
- **Exits = 0.5x Entrances:** Any disappearing stem or transition exit runs at ~half the duration of an entrance (`inCubic`).

---

### LAYER 2 — 4K Topology Fingerprint & Unweave Decomposer (`TopologyAndUnweaveEngine`)
1. **Measure Real Geometry (`LogoTopologyFingerprint`):**
   - `n_components`, `crossing_count`, `has_precarved_halo_gaps`, `stroke_contrast_ratio`, `angularity_score`, `symmetry (vertical/horizontal/rot180)`, `negative_space_holes`, `loop_topology_delta`.
2. **Unweave & Restore Shared/Obscured Strokes (when `crossing_count >= 1` or overlapping letters):**
   - Do NOT just crop visible pixels. Reconstruct obscured segments smoothly along tangent/curvature continuity (`logo-unweave`).
   - **Shared stems belong to BOTH independent glyphs** so each letter reads cleanly before merging.
   - **Never close intentional open hooks** (e.g., `J` tail stays open, never forced into a closed loop).
   - **Preserve all inner counters** via proper compound paths / even-odd fill rules; never fake transparency with white paint.

---

### LAYER 3 — Smart Lesson-Bank Router (`L01–L34`) + 10 Hard Veto Rules
Score ALL 34 lessons in `supreme_brain_config.json` (`L01–L12` Core, `L13–L24` Dayu Shared-Stroke/Disappearance, `L25–L30` K500 Gothic/Didone/Brutalist, `L31–L34` Next-Gen Dual-Mockup/Negative-Space/SDF-Breathe/PCA-Shards) after applying **10 Non-Negotiable Hard Vetoes**:

1. **`VETO_01` (Interlock Crossing):** `crossing_count >= 1` or pre-carved halo gaps -> VETO raw full-logo morph; FORCE **`L25`** (`OP_TRIM_PATH_INTERLOCK`) or 4K stroke-split.
2. **`VETO_02` (Luxury Serif Contrast):** `stroke_contrast_ratio >= 2.2` -> VETO polygon vertex morph; FORCE **`L27`** (`OP_SANS_TO_LUXURY_SERIF_SCULPT` via SDF + optical slit).
3. **`VETO_03` (Loop-to-Wedge Collapse):** `source_closed_loops > target_closed_loops` & `angularity_score >= 0.60` -> VETO direct morph; FORCE **`L28`** (stem-dissolve + diagonal slice + arc-to-wedge) -> **`L29`** (magnetic lock).
4. **`VETO_04` (Multi-Shard Teleport):** `n_components >= 4` & `angularity_score >= 0.65` -> VETO single-blob morph; FORCE **`L34`** (PCA axis-aligned staggered shard assembly) or **`L28 + L29`**.
5. **`VETO_05` (Symmetry Logic):** `symmetry.rot180 >= 0.88` or `vertical >= 0.88` -> VETO asymmetric morph; FORCE **`L06 / L18`** mirror/rotational unfold.
6. **`VETO_06` (Hidden Negative-Space Counter):** Hidden letter/icon inside counter -> FORCE counter-preserving layers + optional **`L32`** spotlight pulse.
7. **`VETO_07` (Zero Linear Slop):** VETO any `linear` easing on visible transform, stroke draw, or opacity moves.
8. **`VETO_08` (Zero Simultaneous Soup):** VETO all elements entering on the exact same frame (`stagger >= 60ms` or sequential beat separation mandatory).
9. **`VETO_09` (Luxury Overshoot Guard):** Under `PREMIUM_LUXURY` or `MINIMAL_TECH`, VETO overshoot `> 1.02` (never bouncy).
10. **`VETO_10` (Deterministic Purity):** VETO `Math.random()`, unseeded noise, or un-parented drop shadows.

---

### LAYER 4 — Premium Motion Vocabulary & Beat Sync (`MotionChoreographer`)
- **Wordmark Entry:** Default to **`L26`** (`OP_WORDMARK_SPLIT_BLUR_SNAP` with premultiplied-alpha directional x-blur) or `pop-blur-fade` (`y: +18px -> 0, blur: 12px -> 0, expoOut, 480ms`).
- **Editorial Reveal:** Use **`L30`** (`OP_RADIAL_WHIP_REVEAL`, `0.26s`, `0.62x -> 1.00x`, 7-tap radial blur) or **`L31`** (`OP_DUAL_MOCKUP_MATCH_CUT` locking exact logo `(cx, cy, scale)` across 2 contrasting mockups).
- **Camera Life:** On mockup/editorial scenes, apply a gentle continuous camera push (`1.00 -> 1.05`, `out-sine`, over-scaled `6%` so edges never expose).
- **Sound-Logo Sync:** Align final logo settle frame within `±16ms` of the sonic accent peak (`Whoosh + Sub-hit` or `Check 4`).

---

### LAYER 5 — 6-Gate Zero-Glitch Continuity Auditor (Auto-Repair Before Export)
Before delivering any MP4, Codex MUST pass ALL 6 gates (auto-repairing up to 2 iterations if any gate fails):

| Gate | Requirement | Pass Threshold |
| :--- | :--- | :--- |
| **G1 — Zero Stroke Jump** | Frame-to-frame continuity on non-cut motion frames | `IoU(f_t, f_{t+1}) >= 0.86` & `centroid_jump <= 18px/f` |
| **G2 — Zero Blink / Orphan Flicker** | No 1–2 frame transient component count spikes | `0` rogue flicker frames |
| **G3 — Exact Target Logo Lock** | Final settle frame matches client PNG pixel-for-pixel | `IoU >= 0.992` & `|Δcx|, |Δcy| <= 1.5px` |
| **G4 — Pure `#FFFFFF` & Zero Gray Halo** | White scenes have zero motion-blur bounding boxes | `>= 99.9%` background == `(255, 255, 255)` |
| **G5 — TikTok Safe Framing & CFR** | Centered safe box `650x650 @ (540, 855)`, `1080x1920 @ 60.000fps CFR`, `>= 0.70s` settle hold | `0` clipped edge pixels, exact `60/1` fps |
| **G6 — Visual Logic Proof** | Emit `SelectionRationale` JSON + 16-frame 0.25x contact sheet (`qa_16frames.png`) | Visually verified before delivery |

---

### MANDATORY TYPOGRAPHY LOCK (`VETO_11` — Opening Base Letters Font)
- **Locked Primary Font (Opening Base Letters):** `assets/fonts/SPOTIFYMIXUI BOLD.TTF` (**SpotifyMixUI Bold**).
- **Locked Companion Font (Secondary/Regular UI):** `assets/fonts/SPOTIFYMIXUI REGULAR.TTF` (**SpotifyMixUI Regular**).
- **Rule:** Whenever a logo-motion video begins with plain starting letters (e.g., `W D`, `J`, `E D`, `L H S`, `R`, `S`) before transforming into the logo, Codex MUST render those starting letters using **`SPOTIFYMIXUI BOLD.TTF`** (100% locked — NEVER fall back to Arial, DejaVu Sans, Inter, or system default fonts). Copy both `.TTF` files into the repository's `assets/fonts/` directory and verify font loading in unit tests.
