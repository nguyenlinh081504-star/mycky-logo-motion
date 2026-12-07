# V8/V9 Smart Archetype Router & VLM Critic Matrix (1-Page Quick Route)

> **Quy tắc bắt buộc (V9):** Chạy `python3 -m agent.preflight <logo.png> --letters <...> --channel @mycky1508 --out <job_dir>` → đọc `03_active_brief_FOR_AGENT.md` (`<= 60` dòng) + **đúng 1 mục** `precision-refinements.md` + **1–2 ca mẫu** `case-lessons.md` khớp Archetype bên dưới. Không đọc tràn toàn bộ catalog.

## 1. Cây Quyết Định 8 Archetype (First-Match-Wins trên `emblem_core_mask`)

| Ưu tiên | Mã Archetype | Điều kiện đo trên `emblem_core` (`symmetry_proof` / `dna_flags`) | Công thức ưu tiên (`+20đ`) | Mục `precision` | Ca chuẩn `case-lessons.md` | Thời lượng | Vetoes cứng |
|---|---|---|---|---|---|---|---|
| 1 | `ARCH_B_RADIAL_CLONE` | `rot90_iou >= 0.90` hoặc `rot120_iou >= 0.90` | `F24, F25, F40, F68, F70` | `A` | `FANTASHION V7` | `3.80–4.20s` | `AP01, AP04, AP05, AP12` |
| 2 | `ARCH_A_FLIP_Y_SYMMETRIC` | `flip_x_iou >= 0.88` và `rot90_iou < 0.85` | `F23, F63, F66, F78` | `G` | `GX STUDIO V17 + sửa user`, `BÍCH BELLA V22/biến thể` | `3.80–4.20s` | `AP01, AP04, AP05, AP07, AP12` |
| 3 | `ARCH_C_ROT180_TWIN` | `rot180_iou >= 0.90` và `rot90_iou < 0.85` | `F22, F26, F64, F65, F67` | `G` | `LUMI V14 + sửa user`, `GX STUDIO V17 + sửa user` | `3.80–4.20s` | `AP01, AP04, AP05, AP07, AP12` |
| 4 | `ARCH_D_INTERLOCK_SWASH_HALO` | `halo_gaps >= 1` và (`contrast >= 2.0` hoặc `has_outer_frame` hoặc `slanted`) | `F10, F19, F27, F01, F02` | `H` | `DANILOVA ANNA V7.5`, `NAIL ART THEORY V12` | `4.20–4.45s` | `AP01, AP04, AP05, AP07, AP08, AP09, AP10, AP11, AP12` |
| 5 | `ARCH_F_SHARED_STEM_ABSORB` | `has_vertical_stem` và `letters ∈ {KD,HA,MT,KM,TH,VH,DL,DD}` (hoặc 2 trụ song hành) | `F74, F76, F78, F79, F16, F18, F43` | `G` | `PHONG LAN V14`, `OHANA V10` | `3.80–4.20s` | `AP01, AP03, AP04, AP05, AP07, AP08, AP12` |
| 6 | `ARCH_E_TWO_LETTER_SERIF_CLEAN` | `counters >= 1` và (`contrast >= 1.8` hoặc `len(letters) >= 2`) | `F01, F02, F19, F32, F43` | `B` | `JIA V24–V26`, `KANJO V4 + sửa nhịp` | `3.80–4.20s` | `AP01, AP04, AP05, AP07, AP08, AP12` |
| 7 | `ARCH_G_ONE_PEN_CALLIGRAPHY` | `contrast < 1.8` và `counters == 0` | `F28, F27, F77, F06, F07` | `D` | `THE PHIA`, `HOA ĐỎ V3` | `3.80–4.10s` | `AP01, AP04, AP05, AP12` |
| 8 | `ARCH_H_CUSTOM_ANATOMY` | Fallback an toàn (bắt buộc khai bảng vai nét & ownership) | `F01, F16, F17` | `C` | `DR.SHE V2`, `KANJO V4 + sửa nhịp` | `3.80–4.20s` | `AP01, AP03, AP04, AP05, AP07, AP12` |

## 2. Lắp Ghép `phase_blueprint` Tự Động Theo `dna_flags`

1. **`P1_ENTRY`** (`0.00–0.33s`): `f000 = 0px` mực, khóa font mở đầu `SPOTIFYMIXUI BOLD.TTF`, các chữ cao bằng nhau tuyệt đối (`290px`, chung baseline).
2. **`P2_READ_HOLD`** (`0.33–0.55s`): giữ tĩnh đọc rõ chữ nguồn.
3. **`core_phases`**: lấy trực tiếp từ `selected_archetype` (VD `ARCH_D`: `P3_RETRACT_BAR_AND_VECTOR_MORPH` → `P4_EXACT_ICON_LOCK` → `P5A_PULL_STEM_UP_100PCT` → `P5B_SWASH_DRAW_ON_1PX`).
4. **`P6_RING_DRAW_CW_12H`** *(nếu `has_outer_frame`)*: vẽ 1 vòng liên tục chiều kim đồng hồ từ cực `12h` (`cw_prog = mod(atan2(x-cx, -(y-cy)), 2pi)/(2pi)`), vòng trong trễ `+100ms` nếu `outer_ring_count == 2`, khóa chống lem qua mối nối `12h`.
5. **`P6B_ACCENT_BLOOM`** *(nếu `has_accent_elements`)*: `0.20s`, `0%` bounce, nở ngay sau khung bao và **trước** khi thu cụm.
6. **`P7_PARENT_SHRINK`** (`0.36s`): thu đồng bộ toàn cụm bằng **1 parent matrix** về hộp `650×650 @ (540, 820)`.
7. **`P8_WORDMARK_FADE_LIFT`** *(nếu `has_wordmark`)*: `WM_NAME` fade-in + nhích lên `+10px`; nếu `has_two_line_wordmark` thì `WM_SUB` trễ `+130ms` + nhích `+8px` (cấm trượt ngang motion blur).
8. **`P9_STATIC_HOLD`** (`>= 1.00s`): giữ tĩnh cuối khớp artwork gốc `IoU >= 0.992`.

## 3. Lệnh Cấm Toàn Cục `AP01–AP12` & Cổng Cảm Biến V8

- **`AP01`**: Cấm `minterpolate` / alpha crossfade khi nét va chạm; ưu tiên Vector Native Bézier.
- **`AP02`**: Với `VM`, `RETRACT_TO_SERIF` phải chừa mấu chân trái của `M`.
- **`AP03`**: Cấm `PUNCH_HOLLOW` trước khi `stem_overlap_iou == 1.0`.
- **`AP04`**: Cấm thay font mỏng/lệch chiều cao ở pha mở đầu (`S10 UNEQUAL_OPENING_LETTERS`: `|h1-h2| <= 3px`, `|base1-base2| <= 3px`).
- **`AP05` & `AP12`**: Cấm nền trắng hai tông / TV-range `253`; bắt buộc `-color_range pc -colorspace bt709` (`S11 TV_RANGE_WHITE_CLIP`: tỷ lệ nền `>= 254` đạt `>= 0.999`) và wordmark fade-lift.
- **`AP06`**: Bản Pure Beat-SFX không gộp nhạc nền trống.
- **`AP07`**: Cấm SDF trên chữ có khoang âm kín hoặc thân thẳng (`D, A, B, H, R, N`); bắt buộc tách bộ phận Vector Native.
- **`AP08`**: Tách `stem + bowl` phải đặt tâm cực sâu trong thân trụ (`>= 18px`) chống vạch trắng dọc (`S9 mid_morph_10f.png` / `STEM_BOWL_WHITE_SEAM`).
- **`AP09`**: Phục dựng trụ dọc chỉ nối thẳng cột từ `*_target_pure.png`, cấm bịa thêm tai serif đáy.
- **`AP10`**: Kéo thu chân trụ xong `100%` rồi mới vẽ dải lụa `projectArc` `1px` (cấm biến mất bụp hoặc vẽ lụa sớm).
- **`AP11`**: Vòng bao đôi vẽ 1 vòng CW từ `12h` (`cw_prog`), vòng trong trễ `+100ms`, chặn lem qua `12h`.

## 4. Cổng Thẩm Mỹ VLM & Vòng Học Gu V9 (`preflight` → `vlm_critic` → `feedback_loop`)

- **Cổng VLM (`agent/vlm_critic.py`)**: Ghép `04_morph_qa/vlm_critic_board.png` (3 hàng: `TARGET vs FINAL` / `MID_MORPH_10F` / `16F TIMELINE`). Chấm 5 trục (`stroke_cleanliness`, `junction_and_halo_clarity`, `logical_sequence_and_causality`, `composition_and_breathing_room`, `brand_identity_and_restraint`); **PASS** khi `min >= 8.0`, `avg >= 8.5`, `0 hard_failures` (hỗ trợ `api` và `agent_native` 0 API key).
- **4 Khóa Chống Quên**: Lọc cứng 2 chiều `must_match_flags` / `forbid_flags` (`score >= 0.70`, tối đa Top 3 bài từ `reflections.jsonl`) → ép vào `03_active_brief_FOR_AGENT.md` → đối soát `verify_lesson_compliance()` ở Stage 4 (`REPEAT_OFFENSE:<REF_ID>` chặn `COMPLETED`, đẩy lên dòng 1 `repair_plan`) → tự thăng hạng lỗi lặp `>= 2` lần thành `AP13+` qua `python3 -m agent.feedback_loop curate`.
- **Học Gu Kênh (`taste_profile.json`)**: Tách riêng `@mycky1508` và `@linhthietkelogo` bằng Damped Shrinkage EMA (`+8đ` cho `preferred_formulas`, học `preferred_duration_s`, `ring_direction`, `wordmark_style`).
