# CODEX UPGRADE SPEC V3 (FULL BLUEPRINT) — RUNTIME OPERATORS `L13–L24`, `pack-tiktok` & `retime-morph` (SDF)

> **Repo đích:** `D:/Codex/skills/mycky-logo-motion`
> **GitHub:** `https://github.com/nguyenlinh081504-star/mycky-logo-motion.git`
> **Nguyên tắc bắt buộc:** Giữ nguyên 100% các hàm, CLI subcommand và unit test đã có. Mọi tính năng mới đều phải có **guardrail chống lỗi**, **xuất báo cáo QA tự động**, và **pass toàn bộ test Node + Python** trước khi commit & push.

---

## TỔNG QUAN DANH SÁCH FILE SẼ THÊM / SỬA

| STT | Đường dẫn trong `skills/mycky-logo-motion/` | Hành động | Vai trò |
| :--- | :--- | :--- | :--- |
| 1 | `scripts/video-recipes.cjs` | **Sửa (bổ sung)** | Thêm 7 hàm toán tử `L13–L24` + export vào `MyckyVideoRecipes`. |
| 2 | `scripts/test-morph-shared-recipes.cjs` | **Tạo mới** | Unit test Node kiểm 7 hàm toán tử + mọi guardrail báo lỗi. |
| 3 | `references/video-recipe-lab.html` | **Sửa (bổ sung)** | Thêm 6 thẻ demo tương tác có thanh kéo `q ∈ [0..1]` cho `F43–F48`. |
| 4 | `scripts/logo_lab.py` | **Sửa (bổ sung)** | Thêm 2 subcommand CLI: `pack-tiktok` (hỗ trợ cả logo đen trắng lẫn logo có màu) và `retime-morph` (SDF không bóng mờ). |
| 5 | `scripts/test_delivery_and_sdf_morph.py` | **Tạo mới** | Unit test Python kiểm `pack-tiktok`, `--capcut`, nền trắng `255/255`, `f000 = 0 px`, và `retime-morph` SDF. |
| 6 | `scripts/self_test.py` | **Sửa (bổ sung)** | Import `DeliveryAndSdfMorphTests` vào suite tổng. |
| 7 | `SKILL.md` | **Sửa (bổ sung)** | Cập nhật mục `2. Công cụ thực thi có sẵn` với ví dụ PowerShell của `pack-tiktok` và `retime-morph`. |

---

## MÔ-ĐUN 1 — 7 HÀM TOÁN TỬ CHẠY THẬT TRONG `scripts/video-recipes.cjs`

Thêm vào trước `return { ... }` của `scripts/video-recipes.cjs` và export đầy đủ 7 hàm. Tất cả phải gọi `finite(...)` để chặn `NaN`/`Infinity` và dùng sẵn hàm `clamp()`, `smooth()`, `mix()` của file.

### 1.1. Đặc tả hàm & code chuẩn tham chiếu (JavaScript)

```js
// 1. SLIDE_ABSORB — L15 (KD), L19 (DD), L24 (KM)
// Guardrail: không cho phép renderB=false trước khi 2 trụ trùng khít (|dx| <= 0.25 và q >= 0.98)
function slideAbsorbStem(stemA, stemB, q, opts = {}) {
  finite(stemA.x, stemB.x, q);
  const u = clamp(q);
  const t = smooth(u);
  const tol = opts.absorbTolerance ?? 0.25;
  const xB = mix(stemB.x, stemA.x, t);
  const dx = Math.abs(xB - stemA.x);
  const absorbed = u >= 0.98 && dx <= tol;
  return {
    q: u, t,
    xA: stemA.x,
    xB: absorbed ? stemA.x : xB,
    dx,
    absorbed,
    renderA: true,
    renderB: !absorbed,
    highlightShared: Boolean(opts.showSharedHighlight && absorbed)
  };
}

// 2. SHEAR_THEN_ABSORB — L21 (HA)
// Pha 1 [0..split]: nghiêng khớp góc trước (dx=0). Pha 2 [split..1]: giữ nguyên góc, trượt hấp thụ.
function shearThenAbsorb(glyphH, targetAngleDeg, targetX, q, opts = {}) {
  finite(glyphH.x, glyphH.cy, targetAngleDeg, targetX, q);
  const u = clamp(q);
  const split = clamp(opts.split ?? 0.45, 0.2, 0.8);
  const uShear = clamp(u / split);
  const uSlide = u <= split ? 0 : clamp((u - split) / (1 - split));
  const angleDeg = targetAngleDeg * smooth(uShear);
  const angleDeltaDeg = Math.abs(targetAngleDeg - angleDeg);
  const shearK = Math.tan((angleDeg * Math.PI) / 180);
  const x = u <= split ? glyphH.x : mix(glyphH.x, targetX, smooth(uSlide));
  const dx = Math.abs(x - targetX);
  const absorbed = u >= 0.98 && angleDeltaDeg <= 0.5 && dx <= (opts.absorbTolerance ?? 0.25);
  return {
    q: u, phase: u <= split ? 'shear' : 'absorb',
    angleDeg, angleDeltaDeg, shearK,
    x: absorbed ? targetX : x,
    dx, absorbed,
    renderDuplicateStem: !absorbed
  };
}

// 3. RETRACT_TO_SERIF — L20 (VM)
// Rút trụ biên trái M từ trên xuống nhưng BẮT BUỘC chừa mấu chân serif >= serifHeightRatio
function retractStemToSerif(stem, q, opts = {}) {
  finite(stem.x, stem.yTop, stem.yBottom, stem.w, q);
  if (stem.yBottom <= stem.yTop) throw Error('stem.yBottom must be greater than stem.yTop');
  const ratio = clamp(opts.serifHeightRatio ?? 0.14, 0.06, 0.35);
  const u = clamp(q);
  const fullH = stem.yBottom - stem.yTop;
  const serifH = fullH * ratio;
  const yTopCurr = mix(stem.yTop, stem.yBottom - serifH, smooth(u));
  const remainingHeight = stem.yBottom - yTopCurr;
  return {
    q: u, x: stem.x, w: stem.w,
    yTop: yTopCurr, yBottom: stem.yBottom,
    remainingHeight, minSerifHeight: serifH,
    serifPreserved: remainingHeight >= serifH - 1e-6
  };
}

// 4. RETRACT_TO_ZERO — L22 (XY)
// Nghiêng nhẹ thân dọc dưới của Y và co chiều dài đơn điệu về 0 chui gọn vào chéo '/' của X
function retractShortStemToZero(stem, targetDiagAngleDeg, q) {
  finite(stem.length, targetDiagAngleDeg, q);
  if (stem.length < 0) throw Error('stem.length must be non-negative');
  const u = clamp(q);
  const t = smooth(u);
  return {
    q: u,
    angleDeg: targetDiagAngleDeg * t,
    length: stem.length * (1 - t),
    visible: u < 0.995
  };
}

// 5. DETACH_MIGRATE + FLIP_3D_Y — L19 (DD), L23 (DL)
// Phải đi qua trạng thái chiếu cạnh mỏng (cos(pi/2) = 0), không nhảy scale_x tức thời
function detachMigrateAndFlipY(bowlPts, stemRect, targetStemX, pivotX, q, opts = {}) {
  finite(stemRect.x, targetStemX, pivotX, q);
  const u = clamp(q);
  const uDetach = clamp(u / 0.20);
  const uFlip   = u <= 0.20 ? 0 : clamp((u - 0.20) / 0.55);
  const uSlide  = u <= 0.55 ? 0 : clamp((u - 0.55) / 0.45);
  const cosTheta = Math.cos(Math.PI * smooth(uFlip));
  const transformedBowl = bowlPts.map(([px, py]) => [pivotX + cosTheta * (px - pivotX), py]);
  const stemX = mix(stemRect.x, targetStemX, smooth(uSlide));
  return {
    q: u,
    detached: uDetach > 0,
    cosTheta,
    edgeOnWidthRatio: Math.abs(cosTheta),
    bowlPts: transformedBowl,
    stemX
  };
}

// 6. PUNCH_HOLLOW — L15 (KD)
// Guardrail cứng: ném lỗi nếu chưa absorbed=true
function punchHollowCore(sharedStem, q, opts = {}) {
  finite(sharedStem.x, sharedStem.w, q);
  if (opts.absorbed !== true) {
    throw Error('Cannot punch hollow core before collinear stems are 100% absorbed');
  }
  const u = clamp(q);
  const ratio = clamp(opts.holeWidthRatio ?? 0.34, 0.12, 0.65);
  const holeWidth = sharedStem.w * ratio * smooth(u);
  return {
    q: u,
    centerX: sharedStem.x,
    holeWidth,
    wallWidthEachSide: (sharedStem.w - holeWidth) / 2
  };
}

// 7. FADE_SWAP_DRAWON + ROTATE_Z_180 — L18 (L -> NVSE)
// Guardrail cứng: rotateDeg PHẢI bằng 0 khi strokeTrim < 1
function fadeSwapSingleStroke180(q, opts = {}) {
  finite(q);
  const u = clamp(q);
  const fadeEnd = opts.fadeEnd ?? 0.25;
  const drawStart = opts.drawStart ?? 0.05;
  const drawEnd = opts.drawEnd ?? 0.65;
  const rotateEnd = opts.rotateEnd ?? 1.0;
  if (!(drawEnd < rotateEnd)) throw Error('drawEnd must be strictly less than rotateEnd');
  const blockAlpha = u >= fadeEnd ? 0 : 1 - smooth(u / fadeEnd);
  const strokeTrim = u <= drawStart ? 0 : (u >= drawEnd ? 1 : smooth((u - drawStart) / (drawEnd - drawStart)));
  const rotateDeg  = u <= drawEnd ? 0 : 180 * smooth((u - drawEnd) / (rotateEnd - drawEnd));
  return { q: u, blockAlpha, strokeTrim, rotateDeg };
}
```

### 1.2. Các ca test bắt buộc trong `scripts/test-morph-shared-recipes.cjs`
1. `slideAbsorbStem`: tại `q = 0.5` phải có `renderB === true, absorbed === false`; tại `q = 1.0` phải có `dx === 0, absorbed === true, renderB === false`.
2. `shearThenAbsorb`: tại `q = 0.30` (trong pha shear) phải có `x === glyphH.x` (chưa trượt); tại `q = 1.0` phải có `angleDeltaDeg === 0, absorbed === true`.
3. `retractStemToSerif`: tại `q = 1.0` phải có `remainingHeight >= minSerifHeight` và `serifPreserved === true`.
4. `retractShortStemToZero`: kiểm tính đơn điệu giảm `len(q_i) >= len(q_{i+1})` trên 21 mốc `q = 0..1` và `len(1) === 0`.
5. `detachMigrateAndFlipY`: tồn tại điểm giữa pha lật (`uFlip = 0.5`) có `edgeOnWidthRatio < 0.02`; tại `q = 1` có `cosTheta === -1`.
6. `punchHollowCore`: ném `Error` khi gọi với `{ absorbed: false }`; trả về `holeWidth > 0` và `wallWidthEachSide > 0` khi `{ absorbed: true }`.
7. `fadeSwapSingleStroke180`: với mọi `q < drawEnd`, khẳng định `rotateDeg === 0`; tại `q = 1`, `blockAlpha === 0, strokeTrim === 1, rotateDeg === 180`.

### 1.3. Cập nhật `references/video-recipe-lab.html`
- Thêm 6 thẻ tương tác đại diện cho `F43 (KD/HA)`, `F44 (CL)`, `F45 (MT)`, `F46 (L 180°)`, `F47 (DD/DL 3D Flip)`, `F48 (VM/XY/KM)` dùng trực tiếp `window.MyckyVideoRecipes`, có thanh kéo `q` (`0.00 → 1.00`) và nút bật/tắt tô màu **Đỏ/Xanh nét dùng chung**.

---

## MÔ-ĐUN 2 — SUBCOMMAND `pack-tiktok` TRONG `scripts/logo_lab.py`

### 2.1. Chữ ký CLI & tham số
```powershell
python scripts/logo_lab.py pack-tiktok <input.mp4> <output.mp4> `
  --max-box 650 `
  --center-x 540 `
  --center-y 820 `
  --f-hold 21 `
  --letters 2 `
  --fps 60 `
  --crf 12 `
  --capcut `
  --fade-out-frames 0 `
  --qa-json <optional_report.json>
```

### 2.2. Logic xử lý chuẩn (bảo toàn màu logo + ép nền `#FFFFFF` tuyệt đối)
1. **Hàm chuẩn hóa nền `#FFFFFF` giữ nguyên màu mực (`pure_white_normalize_bgr`):**
   - Với ảnh màu BGR `fr` (`uint8`):
     - Tính độ sáng `lum = cv2.cvtColor(fr, cv2.COLOR_BGR2GRAY)` và độ bão hòa `sat = fr.max(axis=2) - fr.min(axis=2)`.
     - Nền trắng/xám nhạt (`(lum >= 246) & (sat <= 10)`) → gán trực tiếp `(255, 255, 255)`.
     - Kéo dải cận trắng (`lum ∈ [230..245]` và `sat <= 10`) tuyến tính lên `255` để loại bỏ hoàn toàn viền nền 2 tông mà **không làm bạc màu logo màu** (như tím VinHa hay xanh GIN FRUIT).
2. **Đo ink bbox & chuẩn hóa khung hình TikTok-Safe:**
   - Tại frame cuối `raw_frames[-1]`, lấy mask mực `ink = (cv2.cvtColor(last, cv2.COLOR_BGR2GRAY) < 220)`.
   - Tính `bw, bh, bcx, bcy`, scale đều `sc = min(max_box / bw, max_box / bh)`, dịch về `(center_x, center_y)` (mặc định `(540, 820)` — cao hơn giữa màn hình `140 px`, chừa lề 2 bên `>= 215 px` né sạch nút Tim/Cmt/Lưu/Chia sẻ).
   - Warp bằng `cv2.warpAffine(..., flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_CONSTANT, borderValue=(255, 255, 255))`.
3. **Tách chữ đi hẳn từ ngoài mép khung hình (`f000 = 0 px`):**
   - Warp `raw_frames[f_hold]` sang khung chuẩn.
   - Nếu `--letters 1`: toàn bộ mực là `left_img`, dịch từ `dx_L_max = -(hx.max() + 20)`.
   - Nếu `--letters 2`: chiếu tổng cột mực `col_ink = (gray_hold < 240).sum(axis=0)` tìm khe trắng ở khoảng giữa `[hx.min()+25 .. hx.max()-25]`, tách `left_img` & `right_img`, dịch lần lượt từ `-(lx.max() + 20)` và `+(W - rx.min() + 20)` bằng `smootherstep(f_idx / f_hold)`, ghép bằng `np.minimum(L_sh, R_sh)`.
   - Nếu `--f-hold 0`: bỏ qua pha tự dịch entry (dùng nguyên chuyển động của file nguồn).
4. **Xử lý cuối clip & xuất file:**
   - Nếu `--capcut`: bỏ qua mọi fade cuối (`fade_out_frames = 0`), giữ lockup sắc nét 100% đến frame cuối cùng, không kèm audio (`-an`).
   - Nếu không có `--capcut` và `--fade-out-frames N > 0`: pha mượt về `(255, 255, 255)` trong `N` frame cuối.
   - Xuất `H.264 High L4.2 yuv420p -crf <crf> -preset slow -vsync cfr -r <fps> -movflags +faststart`.
5. **Tự kiểm QA & xuất JSON (`--qa-json`):**
   - Kiểm `f000_ink_px == 0` (khi `f_hold > 0`), `bg_corners_min == 255`, `actual_center` lệch mục tiêu `<= 1.5 px`, số frame đầu ra khớp chính xác `len(raw_frames)`.

---

## MÔ-ĐUN 3 — SUBCOMMAND `retime-morph` BẰNG `SDF` TRONG `scripts/logo_lab.py`

### 3.1. Chữ ký CLI & tham số
```powershell
python scripts/logo_lab.py retime-morph <input.mp4> <output.mp4> `
  --start-frame 35 `
  --end-frame 75 `
  --factor 1.75 `
  --fps 60 `
  --crf 12 `
  --qa-json <optional_report.json>
```

### 3.2. Validate đầu vào bắt buộc
- Phải ném `ValueError` nếu:
  - `start_frame < 0` hoặc `end_frame <= start_frame + 1` hoặc `end_frame > len(frames)`
  - `factor <= 0` hoặc `factor > 5.0`

### 3.3. Thuật toán nội suy Signed Distance Field (SDF) sắc nét 0% bóng mờ
1. Tách `seg = frames[start_frame:end_frame]` (`N` frame).
2. Quét hợp vùng mực (`gray < 240`) trên toàn bộ `seg` để xác định ROI `[y0:y1, x0:x1]` cộng lề `+60 px` (clamp trong khung `W×H`).
3. Tính SDF cho từng frame trong `seg`:
   ```python
   ink = (gray_roi < 128).astype(np.uint8)
   sdf = cv2.distanceTransform(1 - ink, cv2.DIST_L2, 5) - cv2.distanceTransform(ink, cv2.DIST_L2, 5)
   ```
4. Tạo `N_new = int(round(len(seg) * factor))` mốc thời gian `ts = np.linspace(0.0, len(seg) - 1.0, N_new)`.
5. Với mỗi `t`:
   - `k = int(np.floor(t))`, `a = t - k`.
   - Nếu `a < 1e-4` hoặc `k >= len(seg) - 1`: lấy nguyên frame gốc `seg[k]`.
   - Ngược lại:
     - `sdf_blend = (1.0 - a) * sdfs[k] + a * sdfs[k + 1]`
     - Alpha nền trắng `alpha_bg = np.clip((sdf_blend + 0.55) / 1.10, 0.0, 1.0)`
     - Nếu video đơn sắc: `roi_out = np.round(alpha_bg * 255.0).astype(np.uint8)` (nét đen `0` trên nền `255`, biên AA mịn đúng `1.1 px`, **0% bóng mờ xám**).
     - Nếu video có màu: lấy màu mực trung vị của vùng mực trong `seg` (`ink_bgr`) và trộn `roi_out = ink_bgr * (1 - alpha_bg) + 255 * alpha_bg`.
6. Ghép `frames[:start_frame] + morph_frames + frames[end_frame:]`, xuất `H.264 High L4.2 yuv420p CRF 12 60fps CFR +faststart`, và in/ghi QA report (`input_frames`, `output_frames`, `morph_in_frames`, `morph_out_frames`, `midgray_ghost_ratio`).

---

## MÔ-ĐUN 4 — BỘ TEST TỰ ĐỘNG & LỆNH NGHIỆM THU TRƯỚC KHI PUSH

### 4.1. Tạo `scripts/test_delivery_and_sdf_morph.py` và nối vào `scripts/self_test.py`
Tạo video fixture tổng hợp ngay trong `tempfile.TemporaryDirectory` (không cần file bên ngoài) và kiểm đủ **5 test case**:
1. `test_pack_tiktok_pure_white_and_offscreen_f000`: tạo video 2 chữ đen trên nền xám nhạt `249` → chạy `pack-tiktok --max-box 650 --center-y 820 --f-hold 12 --letters 2 --capcut` → kiểm `f000_ink_px == 0`, 4 góc `== 255`, tâm lockup cuối trong `[818..822]`.
2. `test_pack_tiktok_preserves_brand_color`: tạo logo màu tím trên nền `250` → chạy `pack-tiktok` → kiểm nền thành `(255,255,255)` trong khi kênh màu tím của mực vẫn được giữ nguyên (không bị chuyển xám).
3. `test_pack_tiktok_capcut_vs_fade_out`: `--capcut` giữ nguyên độ đậm lockup ở frame cuối; `--fade-out-frames 4` (không `--capcut`) làm frame cuối về trắng `>= 252`.
4. `test_retime_morph_sdf_frame_count_and_sharpness`: tạo clip hình vuông/nét trượt 20 frame → chạy `retime-morph --start-frame 4 --end-frame 14 --factor 1.8` → kiểm đúng tổng frame đầu ra `20 - 10 + 18 = 28`, nền 4 góc `== 255`, và tỷ lệ pixel xám trung gian `[60..195]` ở frame nội suy `< 2%` diện tích ROI.
5. `test_retime_morph_invalid_args_raise`: truyền `start >= end` hoặc `factor <= 0` → khẳng định ném `ValueError`.

### 4.2. Lệnh nghiệm thu Codex bắt buộc chạy trước khi commit
```powershell
node scripts/test-morph-shared-recipes.cjs
node scripts/test-video-recipes.cjs
python scripts/self_test.py
```
Tất cả phải trả về **exit code 0 (`OK`)**, sau đó commit & push:
```bash
git add -A
git commit -m "feat(runtime): add L13-L24 executable operators, pack-tiktok normalizer, and SDF retime-morph CLI"
git push origin main
```