# DAYU six lessons — study and implementation limits

Tác giả: 大鱼品牌设计 / Kuaishou; không gộp với @mycky1508.
Nguồn đầy đủ đã probe độc lập: 720×1556, 1428 frame, 42840/1441fps,
48,033333s. Clip crop L01–L06 là 720×960/30fps; không tự suy offset PTS.
Mọi observation/recipe mới vẫn engineering_status: not_client_validated.

## Bốn bước theo clip đã xem

Các cửa sổ dưới là mốc gần đúng từ clip, không phải keyframe source. q trong
helper là mô hình pha riêng, phải time-map từng pha nếu muốn theo nhịp mẫu.
Ảnh gói có10snapshot/bài; dải verified_6fps được trích lại đều từ clip30fps.

### DAYU L01

[MP4](../assets/lessons/dayu_6_secrets/clips/L01_NegativeSpace_Q_HAN_QUEEN.mp4) · [dải6fps](../assets/lessons/dayu_6_secrets/evidence/L01_verified_6fps.jpg)

- 0.00–0.80s: Source Q.
- 0.80–1.80s: Counter portrait / tail.
- 1.80–4.70s: Eye/crown + settle.
- 4.70–6.40s: Shrink / name / hold.

### DAYU L02

[MP4](../assets/lessons/dayu_6_secrets/clips/L02_SharedStroke_SK_JEWELRY.mp4) · [dải6fps](../assets/lessons/dayu_6_secrets/evidence/L02_verified_6fps.jpg)

- 0.00–1.00s: Read S/K.
- 1.00–2.60s: Teaching highlight only.
- 2.60–3.80s: Stem retirement / serif / docking.
- 3.80–5.60s: Shrink / name / hold.

### DAYU L03

[MP4](../assets/lessons/dayu_6_secrets/clips/L03_InterlockWeave_nS_NEW_SOAKC.mp4) · [dải6fps](../assets/lessons/dayu_6_secrets/evidence/L03_verified_6fps.jpg)

- 0.00–1.40s: Sans placement.
- 1.40–2.40s: Serif / local gap.
- 2.40–3.00s: Accent.
- 3.00–5.30s: Shrink / name / hold.

### DAYU L04

[MP4](../assets/lessons/dayu_6_secrets/clips/L04_Rotate4x90_W_WHITE_MOON.mp4) · [dải6fps](../assets/lessons/dayu_6_secrets/evidence/L04_verified_6fps.jpg)

- 0.00–1.40s: Title / W / ribbon morph.
- 1.40–2.10s: Orbit placement.
- 2.10–4.00s: Sequential quarter clones.
- 4.00–6.00s: Shrink / name / hold.

### DAYU L05

[MP4](../assets/lessons/dayu_6_secrets/clips/L05_SubtractiveArcStar_G_GLOBAL_COSMIC.mp4) · [dải6fps](../assets/lessons/dayu_6_secrets/evidence/L05_verified_6fps.jpg)

- 0.00–0.85s: Source / upper-right tilt.
- 0.85–2.50s: Arc reduction / hold.
- 2.50–3.90s: Black star bloom / hold.
- 3.90–5.70s: Shrink / name / hold.

### DAYU L06

[MP4](../assets/lessons/dayu_6_secrets/clips/L06_ProportionMirrorBud_G_GRACE_LOVELY.mp4) · [dải6fps](../assets/lessons/dayu_6_secrets/evidence/L06_verified_6fps.jpg)

- 0.00–1.35s: Source / monoline half.
- 1.35–2.50s: Half-target settle.
- 2.50–3.20s: One mirrored clone.
- 3.20–6.40s: Full bud hold / shrink / name.

## Corrections grounded in the visible clips

- L01: portrait opens the Q envelope; a closed outer ring is not a universal invariant.
- L02: initial presentation/highlight has a hold; no extra convergence should be invented there.
- L05: observed star is positive black. Negative carve is an engineering option, not an observed author boolean. Upper-right tilt is −45° in the SVG y-down convention.
- L06: exact mirror axis, cosine path and edge clamp are reconstruction choices. Original left half must be static in the engineering demo; source author code was not recovered.
- V21: projectionPts preserves literal cosine projection; gapOffsetX is an additional, disclosed translation. The clamped sign transition is not mathematically continuous. centerGapPx is a conservative hull/padding bound, not exact raster ink for arbitrary cubics.

See [recipes and five q gates](video-recipes-v22.md#dayu-recipes),
[visual lessons](visual-playbook.md#dayu-recipes-links),
[ledger](reference-video-ledger.json), [SVG lab](video-recipe-lab.html).
