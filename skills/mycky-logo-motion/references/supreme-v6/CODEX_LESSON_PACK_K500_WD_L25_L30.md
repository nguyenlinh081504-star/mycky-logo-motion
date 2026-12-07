# CODEX DEEP LESSON PACK: K500 `W+D` & NEXT-GEN OPERATORS (`L25–L34`)

**Source Reference:** `1796652737477_208552470073377573_443732730724764649.mp4` (`576x1024 @ 30fps`, `21.80s`, 3 distinct `W+D` systems for **WAKE&DRUNK COFFEE BAR**).

**Target Repo:** `mycky-logo-motion` (V4.5+ Cognitive Logo Motion Agent — extends `L01–L24` with **6 directly observed K500 operators `L25–L30`** + **4 generalized next-gen operators `L31–L34`**, complete with math, easing formulas, anti-glitch guardrails, and Python/OpenCV/Cairo implementation kernels).

## 1. Master Timeline Map of the 3 `W+D` Systems

| Case | Time Window | Style Archetype | Core Motion Pipeline | 
| ----- | ----- | ----- | ----- | 
| **Case 1** | `00.00s – 04.26s` | Gothic Interlocking Monogram (`W+D`) | `L25` Trim-path write-on `D` (with pre-carved 45° gap) -> `L25` weave `W` through gap -> `L26A` Split-slide blur wordmark -> `L30` Radial whip into cocktail glass | 
| **Case 2** | `04.44s – 09.24s` | High-Contrast Didone Luxury Serif (`WD`) | `L27` Sans `W D` converge -> 3.5:1 Didone contrast morph + serif sprout + optical slit -> `L26B` Counter-slide wordmark -> `L30` Radial whip into roasted coffee beans | 
| **Case 3** | `09.46s – 20.40s` | Brutalist Angular Negative-Space (`W+D`) | `L28` Stacked `W`/`D` -> stem fade-out on `D` + diagonal white channel slice on `W` + curve-to-`7` wedge morph -> `L29` Magnetic diagonal snap-lock -> `L26B` Counter-slide wordmark -> `L31` Dual-mockup locked-logo match cut | 

## 2. Deep Engineering Specs for `L25–L30` (Direct from K500)

### `L25` — Trim-Path Interlock Write-On with Pre-Carved Halo Gap (`OP_TRIM_PATH_INTERLOCK`)

* **Observed in:** Case 1 (`00.00s – 01.65s`, `f0–f50`).

* **Exact Choreography & Timing (at 60fps):**

  * `t = 0.00s → 0.75s` (`45f`, `cubicInOut`): Letter 1 (`D`) draws progressively along its continuous contour/centerline arc-length $s \in [0, L_1]$.

  * **Pre-Carved Crossing Slit (Key Detail):** At every over/under intersection where Letter 2 will pass *over* Letter 1, apply a **static boolean halo cutout** on Letter 1 (`gap_width = 0.22 * stroke_w`, oriented parallel to Letter 2's crossing tangent $\vec{t}_2$, e.g. `45°`) *before* write-on starts. That way the viewer sees the clean diagonal slit appear naturally as Letter 1 draws.

  * `t = 0.65s → 1.65s` (`60f`, `cubicInOut`, overlapping Letter 1 by `0.10s`): Letter 2 (`W`) draws continuously from outer left spear tip → down-left → up-right diagonal threading straight through the pre-carved gap → down-right → up-right spear.

* **Implementation Kernel (Arc-Length Masking):**

  ```
  # Parameterize ordered centerline/ribbon segments by cumulative arc length s in [0, 1]
  # Render polygon/stroke segments up to progress p = cubic_in_out(u), subtract static crossing_halo_mask from Layer 1
  def ease_cubic_in_out(u):
      return 4*u*u*u if u < 0.5 else 1 - ((-2*u + 2)**3) / 2
  
  ```

* **Anti-Glitch Guardrails:**

  * Never morph a generic sans-serif font into a Gothic interlocking monogram (causes tangled crossings).

  * Keep `stroke_width` constant along straight stems and taper only at pointed spear terminals using exact target vector polygons masked by progressive distance-field sweep (`d_along_path <= p * L`).

### `L26` — Split-Slide / Counter-Slide Wordmark Entry with Velocity-Locked Blur (`OP_WORDMARK_SPLIT_BLUR_SNAP`)

* **Observed in:** Case 1 (`02.10s – 02.40s`), Case 2 (`06.78s – 07.14s`), Case 3 (`13.86s – 14.08s`).

* **Exact Choreography & Math (at 60fps):**

  * **Counterweight Lift (`t0 → t0 + 0.25s`, `quintOut`):** Icon glides gently up by `dy = -0.025 * H` (`-48px` on 1920p) to open clean visual space below.

  * **Wordmark Snap (`t0 → t0 + 0.28s`, `expoOut`):**

    * Easing: $e(u) = 1 - 2^{-10u}$ (clamped $e(1) = 1$).

    * Offset: $\Delta x(u) = D_0 \cdot (1 - e(u))$ where $D_0 = \pm 360\text{px}$.

    * Instantaneous velocity: $v(u) = \vert{}D_0\vert{} \cdot 10 \ln(2) \cdot 2^{-10u}$.

    * Directional horizontal blur kernel size: $k_x(u) = \text{clamp}(\text{odd}(\lfloor v(u) \cdot 0.016 \rfloor), 1, 39)$ (decays smoothly to `1` = razor sharp at rest!).

  * **Two Production Variants:**

    * **Variant A (`split_horizontal`):** Split wordmark at center/symbol (`WAKE&` from `-360px`, `DRUNK` from `+360px`), tagline fades in (`alpha: 0 -> 1`).

    * **Variant B (`counter_slide_2line`):** Main wordmark (`WAKE&DRUNK`) slides from LEFT (`-320px -> 0`), tagline (`COFFEE BAR`) slides from RIGHT (`+320px -> 0`).

* **Anti-Glitch Guardrail (Zero Gray Halo on `#FFFFFF`):**

  * Apply the 1D horizontal blur kernel `np.ones((1, k_x)) / k_x` strictly to the **alpha channel** (or premultiplied RGBA), then composite over pure `#FFFFFF`. Never blur black text on white BGR and paste a bounding box!

### `L27` — Sans-to-Didone Luxury Contrast Sculpt + Optical Slit (`OP_SANS_TO_LUXURY_SERIF_SCULPT`)

* **Observed in:** Case 2 (`04.44s – 06.60s`, `f133–f198`).

* **Exact 4-Phase Choreography:**

  1. **Clean Sans Anchor (`0.00s → 0.50s`):** Bold uniform geometric sans-serif letters (`W`, `D`) sit side-by-side (`tracking = 18%` glyph width) so the viewer instantly reads the raw letters.

  2. **Horizontal Convergence (`0.50s → 1.20s`, `cubicInOut`):** Letters slide inward until adjacent outer bounds reach `overlap = +0.03 * glyph_w` (just kissing).

  3. **Contrast Sculpt + Serif Sprout + Optical Slit (`1.20s → 1.75s`, `quintInOut`):**

     * Interpolate each letter independently from its **Sans SDF** ($\Phi_{\text{sans}}$) to its **Didone Luxury Serif SDF** ($\Phi_{\text{serif}}$, `thick:thin = 3.5:1`) with aligned centroids:
       

       $$
       \Phi(x,y;u) = (1 - e(u))\,\Phi_{\text{sans}}(x,y) + e(u)\,\Phi_{\text{serif}}(x,y)
       $$

     * Render crisp anti-aliased alpha: $\alpha = \text{clamp}(0.5 - \Phi / 1.2, 0, 1)$.

     * Simultaneously animate an **optical white slit cutter** (`width: 0px -> 8px`) along the `W–D` junction line so the monogram breathes cleanly with zero black clumping.

  4. **Luxury Hold (`1.75s → 2.25s`)** -> trigger `L26B` counter-slide wordmark.

* **Why SDF Morph Beats Polygon Vertex Morph Here:**

  * Going from a 0-serif sans letter to a flared Didone serif adds new sharp vertices. Signed Distance Field (`cv2.distanceTransform`) interpolation sprouts serifs and thins hairlines **organically with zero self-intersection or vertex crossing**!

### `L28` — Subtractive Stem-Dissolve + Diagonal Shard Carving + Arc-to-Wedge Morph (`OP_SUBTRACTIVE_SHARD_CARVE` + `OP_ARC_TO_WEDGE_MORPH`)

* **Observed in:** Case 3 (`09.46s – 11.44s`, `f284–f343`).

* **Exact 3-Step Subtractive Pipeline:**

  1. **Isolated Top/Bottom Staging (`0.00s → 0.65s`):** Place Letter 1 (`W`) at `y = 32%` and Letter 2 (`D`) at `y = 66%` so both letters can be sculpted simultaneously in full view with zero visual overlap.

  2. **Parallel Subtractive Reduction (`0.65s → 1.30s`):**

     * **Stem Dissolve (Bottom `D`):** Split `D` at `x_split = x_left + 1.08 * stem_w`. Fade the left vertical stem alpha `1.0 -> 0.0` (`quadIn`, `0.35s`), leaving ONLY the clean curved bowl `)`.

     * **Diagonal Negative-Space Slicing (Top `W`):** Sweep 1–2 white parallelogram cutters oriented at $\theta \in [58^\circ, 62^\circ]$ (`width: 0 -> target_channel_w`, `cubicOut`, `0.45s`) straight across `W` to carve crisp angular shards while keeping `W` readable.

  3. **Arc-to-Wedge Straightening (`1.10s → 1.75s`, `cubicInOut`):**

     * Resample the remaining curved `)` contour into `N = 64` arc-length-uniform vertices with **3 pinned landmarks** (`top-left end`, `outer-right apex`, `bottom-left tip`), and linearly interpolate vertices directly onto the sharp 6-vertex **`7`-wedge** polygon (`top horizontal bar` + `acute right corner` + `tapered diagonal leg`).

* **Anti-Glitch Guardrail:**

  * Always fade out redundant stems *before* straightening curves — never try to collapse a closed loop (`D`) into an open wedge (`7`) in a single morph!

### `L29` — Vertical-to-Diagonal Magnetic Snap Convergence (`OP_SHARD_MAGNETIC_LOCK`)

* **Observed in:** Case 3 (`11.44s – 13.42s`, `f343–f403`).

* **Exact Choreography:**

  * `t = 0.00s → 0.80s` (`cubicInOut`): Top sculpted shard group (`W`) glides down into final center-left anchor `(x_W_final, y_final)`.

  * `t = 0.95s → 1.55s` (`expoOut`): Bottom wedge (`D`) launches along diagonal vector $\vec{d} = (x_{D,\text{final}} - x_{D,\text{start}},\; y_{D,\text{final}} - y_{D,\text{start}})$ with **angle-aligned directional motion blur** ($\theta = \text{atan2}(d_y, d_x)$) decaying to `0px`, snapping magnetically flush onto `W` to complete the inverted-triangle V-monogram!

  * Optional micro-settle: entire locked monogram pulses `1.000 -> 1.022 -> 1.000` over `0.14s` on lock-in impact.

### `L30` — Radial Zoom-Blur Whip Cut into Dark Editorial Mockup (`OP_RADIAL_WHIP_REVEAL`)

* **Observed in:** Case 1 (`02.70s`), Case 2 (`07.50s`), Case 3 (`17.50s`).

* **Exact Math & Fast Implementation (`< 6ms/frame`):**

  * Duration: `0.26s` (`16f @ 60fps`), `expoOut`.

  * Scale curve: $s(u) = 0.62 + 0.38 \cdot e_{\text{expoOut}}(u)$.

  * Radial blur strength: $b(u) = 0.14 \cdot (1 - e_{\text{expoOut}}(u))^2$ (decays to `0.0` at `u = 1`).

  * Fast 7-tap radial zoom blur in OpenCV: average 7 concentric scaled versions of the composite frame at scales `1.0 + k * b(u)` (`k = -3..+3`) centered at `(540, 860)`. Zero halo, silky cinematic whip-in synced to `Whoosh + Sub-hit`!

## 3. Four Next-Gen Generalized Operators (`L31–L34`) Derived for Codex

To make Codex truly versatile across **all future client logos** (not just `W+D`), add these 4 generalized evolutions:

### `L31` — Locked-Logo Dual-Mockup Match Cut (`OP_DUAL_MOCKUP_MATCH_CUT`)

* **Inspired by:** Case 3 (`17.50s` iced coffee macro → `18.80s` dark bar interior).

* **Mechanic:** Keep the white logo + wordmark locked at the **exact same `(cx, cy, scale)`** across 2 contrasting brand environments (e.g., `Close-up Product Texture` → `Wide Architectural / Interior Mood`) and cut ONLY the background using a `0.20s` radial whip or beat-synced dip. Instantly doubles perceived brand value in 2.5 seconds.

### `L32` — Negative-Space Spotlight Reveal Pulse (`OP_NEGATIVE_SPACE_WINDOW_WIPE`)

* **Use Case:** Logos with hidden negative-space icons/letters (`LHS`, `JOY ELEPHANT`, `LYT` coffee bean, hidden arrows/animals).

* **Mechanic:** Once outer letters lock (`t_lock`), briefly fill ONLY the hidden negative-space counter contour with a high-contrast accent color (`#FF4D4D` or `#00D4AA`, `alpha: 0 -> 0.90 -> 0` over `0.55s`) while outer strokes stay crisp black. Viewers catch the hidden cleverness in 0.3 seconds.

### `L33` — Continuous SDF Stroke-Weight Breathing (`OP_STROKE_WEIGHT_BREATHE`)

* **Use Case:** Monoline or geometric logos transforming from chunky heavy sans letters into ultra-sleek luxury thin-line emblems.

* **Mechanic:** Shift the SDF zero-level set continuously from $\Phi \le +r_{\text{thick}}$ to $\Phi \le -r_{\text{thin}}$ (`cubicInOut`, `0.45s`), thinning all strokes uniformly with zero corner kinks or self-intersections.

### `L34` — Axis-Aligned Staggered Shard Assembly (`OP_STAGGERED_SHARD_ASSEMBLY`)

* **Use Case:** Geometric marks made of `4–7` disconnected polygon shards (abstract `W`, `M`, `N`, `A`, `K`, wings, crystals).

* **Mechanic:** Compute each shard's dominant principal axis via PCA (`cv2.PCACompute`). Slide each shard in from `180px` along its own principal axis with directional blur, staggered by `35ms` per shard (`expoOut`, total `< 0.55s`), snapping cleanly into the final silhouette.

## 4. Codex Planner Decision Matrix (`L25–L34`)

| Target Logo Topology & Brand Vibe | Exact Recommended Pipeline | 
| ----- | ----- | 
| Gothic / ribbon / interwoven strokes with over-under crossings | **`L25`** (`OP_TRIM_PATH_INTERLOCK`) -> **`L26A`** (`Split-Slide Blur`) -> **`L30`** (`Radial Whip`) | 
| Luxury serif / Didone / high-contrast ligature (`WD`, `ED`, `RA`, fashion/beauty) | **`L27`** (`Sans-to-Serif SDF Sculpt + Optical Slit`) -> **`L26B`** (`Counter-Slide`) -> **`L30`** (`Radial Whip`) | 
| Sharp angular / polygon / sliced negative-space mark (`W+D`, tech/sport/bar) | **`L28`** (`Stem-Dissolve + Diagonal Slice + Arc-to-Wedge`) -> **`L29`** (`Magnetic Lock`) -> **`L26B`** -> **`L31`** (`Dual-Mockup Match Cut`) | 
| Hidden negative-space letter or icon inside monogram (`LHS`, `J+Elephant`) | **`L28/L29`** -> **`L32`** (`Negative-Space Spotlight Pulse`) -> **`L30`** | 
| Heavy sans -> ultra-thin luxury monoline icon | **`L33`** (`SDF Stroke-Weight Breathe`) -> **`L26B`** -> **`L30`** | 
| Multi-shard geometric emblem (4–7 polygon pieces) | **`L34`** (`Axis-Aligned Staggered Shard Assembly`) -> **`L26A/B`** -> **`L31`** | 

## 5. Prompt Ready-to-Paste for Codex (`mycky-logo-motion`)

```
Read `CODEX_LESSON_PACK_K500_WD_L25_L30.md` and upgrade `mycky-logo-motion` with Lessons L25–L34:
1. Implement & register runtime operators with full anti-glitch guardrails:
   - L25: OP_TRIM_PATH_INTERLOCK (arc-length write-on + pre-carved crossing halo cutout)
   - L26: OP_WORDMARK_SPLIT_BLUR_SNAP (split-slide & counter-slide with premultiplied-alpha velocity x-blur)
   - L27: OP_SANS_TO_LUXURY_SERIF_SCULPT (horizontal convergence -> SDF Didone contrast morph + optical slit)
   - L28: OP_SUBTRACTIVE_SHARD_CARVE + OP_ARC_TO_WEDGE_MORPH (stem fade-out, diagonal channel cutters, landmark-pinned curve-to-wedge morph)
   - L29: OP_SHARD_MAGNETIC_LOCK (isolated top/bottom sculpt -> angle-aligned blurred diagonal snap-lock)
   - L30: OP_RADIAL_WHIP_REVEAL (0.26s 0.62x->1.00x scale punch + 7-tap radial zoom blur)
   - L31–L34: OP_DUAL_MOCKUP_MATCH_CUT, OP_NEGATIVE_SPACE_WINDOW_WIPE, OP_STROKE_WEIGHT_BREATHE, OP_STAGGERED_SHARD_ASSEMBLY
2. Update the Cognitive Agent Planner routing matrix so it automatically selects L25–L34 based on logo topology (interlock crossings, luxury serif contrast, angular shards, negative-space counters, monoline weight).
3. Add unit tests covering all 10 new operators (L25–L34) and planner selection routes, and verify 100% of existing & new tests pass.

```