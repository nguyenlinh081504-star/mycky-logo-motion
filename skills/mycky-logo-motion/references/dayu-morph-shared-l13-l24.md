# BÓC TÁCH KỸ THUẬT CHUYÊN SÂU V2 — GIẢI PHẪU TỪNG NÉT, TOÁN TỬ BIẾN MẤT & DI CHUYỂN (DAYU L13–L24)

> **Mục tiêu cho Codex (`@mycky-logo-motion`):** Cung cấp bản đặc tả đủ chi tiết ở cấp độ **từng nét con (sub-stroke)**, **toán tử vòng đời nét (Stroke Lifecycle Operators)**, **mốc thời gian theo mili-giây**, **hướng di chuyển/nghiêng/lật** và **bẫy lỗi cần chặn** để Codex tự sinh motion contract và code render chính xác mà không đoán mò.

---

## PHẦN 1 — 10 TOÁN TỬ VÒNG ĐỜI NÉT CHUẨN (ATOMIC STROKE LIFECYCLE OPERATORS)

Mọi phép biến chữ thường thành logo trong 12 bài học đều tổ hợp từ đúng **10 toán tử nguyên tử** sau:

| Mã toán tử | Tên cơ chế | Bản chất hình học & cách code cho Codex | Lỗi cấm phạm |
| :--- | :--- | :--- | :--- |
| `KEEP_MORPH` | Giữ nét & biến dáng | Giữ nguyên topology nét, nội suy contour sang serif tương phản dày–mỏng hoặc bẻ góc 120°/90°. | Không đổi số đỉnh đột ngột gây gãy/xoắn nét. |
| `SLIDE_ABSORB` | Trượt tịnh tiến đè khít 100% | Nét B trượt ngang đè khít 100% lên nét A cùng phương (`dx → 0`), hợp nhất bằng union (`max`/`min` mask), sau đó nét B ngừng vẽ riêng. | Không xóa nét B trước khi `dx == 0`; không cộng alpha gây đậm gấp đôi. |
| `SHEAR_THEN_ABSORB` | Nghiêng góc rồi hấp thụ | Áp biến đổi shear `x' = x + k*(y - cy)` cho chữ đứng nghiêng trùng góc chữ xiên (`Δθ < 1°`) trước, rồi mới `SLIDE_ABSORB`. | Không trượt vào khi góc chưa khớp (sẽ tạo hình chữ X xấu ở giữa). |
| `RETRACT_TO_SERIF` | Thu hồi trụ biên → mấu serif | Kéo rút đầu trên của trụ dư thừa trượt dọc xuống đáy (`y_top → y_bottom - h_serif`), dừng lại ở **1 mấu chân serif nhọn** để cân bằng đáy. | Không fade mờ cả thanh trụ; phải rút có hướng từ trên xuống dưới. |
| `RETRACT_TO_ZERO` | Thu hồi thân ngắn → 0 | Nghiêng nhẹ thân ngắn (`Y` dưới) và kéo co độ dài `L → 0` chui gọn vào đường chéo dùng chung (`/` của `X`). | Không cắt cụt đột ngột trong 1 frame. |
| `DETACH_MIGRATE` | Tách nét & di cư sang vị trí mới | Tách trụ đứng khỏi bụng cong thành 2 layer độc lập (`D_stem`, `D_bowl`), giữ nguyên nét trụ và dịch sang ghép đôi với trụ chữ kia. | Phải đảm bảo vết cắt tách không để lại mấu thừa ở bụng chữ. |
| `FLIP_3D_Y` | Lật 3D trục Y một chiều | Chiếu trực giao `x' = cx + cos(π*u)*(x - cx)` với `u: 0 → 1`. Tại `u = 0.5` thấy nét mỏng chiếu cạnh rồi mở sang mặt lật. | Tuyệt đối không nhảy `scale_x: +1 → -1` tức thời. |
| `ROTATE_Z_180` | Xoay phẳng quanh tâm 180° | Xoay `θ(u) = π * ease(u)` quanh đúng trọng tâm nét thực `pivot = (cx, cy)`. | Chỉ xoay sau khi nét thư pháp đã hoàn thành 100%. |
| `FADE_SWAP_DRAWON` | Thay da chữ khối → nét bút đơn | Chữ sans-serif khối fade trắng (`alpha: 1→0` trong `0.18–0.25s`) đồng thời 1 nét thư pháp đơn vẽ liền mạch theo arc-length (`trimPath: 0→1`). | Không morph cưỡng ép từ chữ khối vuông sang đường bút mảnh có vòng lặp. |
| `PUNCH_HOLLOW` | Khoét rỗng lõi trụ sau hợp nhất | Sau khi 2 trụ đã `SLIDE_ABSORB` hoàn toàn, mở một khe trắng hình chữ nhật/vát từ tâm trụ ra (`w_hole: 0 → w_target`). | Cấm khoét rỗng khi 2 trụ chưa nhập làm 1. |

---

## PHẦN 2 — BÓC TÁCH TỪNG BÀI HỌC CẤP ĐỘ SUB-STROKE (L13 – L24)

### L13 — `J + Y` → **JUNYUNJIANGKANG** (Video 1, `01.15s – 03.80s`)
- **Bằng chứng:** `evidence/MICRO_V1_JY_SF.png` (hàng 1).
- **Giải phẫu nét & Toán tử:**
  - `J_shaft` (thân đứng J): `KEEP_MORPH` + **nghiêng ngược `-30°`** (`1.89s → 2.08s`) để song song tuyệt đối với `Y_left_arm` (`\`), sau đó trượt sang phải cắt chéo qua thân `Y` tạo thành **cặp song song `\`**.
  - `J_hook` (móc đáy J): `KEEP_MORPH` → mở rộng sang trái và vuốt mảnh thành móc serif nằm ngang ôm lấy chân trụ `Y` (`2.08s → 2.27s`).
  - `Y_left_arm`, `Y_right_arm`, `Y_stem`: `KEEP_MORPH` → chuyển từ sans-serif đều nét sang serif tương phản dày–mỏng (nhánh trái dày, nhánh phải mảnh, đế loe serif).
- **Nét biến mất:** **0 nét biến mất.**
- **Điểm đắt giá & Bẫy lỗi:** Cố tình tạo **khe hở âm (halo gap)** tại giao điểm khi `J_shaft` cắt qua `Y_right_arm` để người xem đọc ra ngay 2 chữ đan nhau. Nếu nghiêng `J` sai góc (không song song `Y_left_arm`), bố cục sẽ bị loạn góc.

### L14 — `S + F` → **FASAINI** (Video 1, `04.95s – 09.60s`)
- **Bằng chứng:** `evidence/MICRO_V1_JY_SF.png` (hàng 2) & `V1_L13_L18_part1.png`.
- **Giải phẫu nét & Toán tử:**
  - `S_upper_arc` (nửa trên S): `KEEP_MORPH` → mở rộng cong thanh mảnh, thu gọn nhẹ đầu mút trên phải để nhường chỗ cho vương miện.
  - `S_lower_stem` (bụng dưới S): `KEEP_MORPH` → bẻ thành một thân cong đổ xuống **ôm sát cạnh trái của `F_stem`**, ngăn cách bằng một **khe trắng mỏng sắc nét**, rồi loe chân serif sang trái đối xứng với chân phải `F` (`6.47s → 6.83s`).
  - `F_stem` & `F_top_bar`: `KEEP_MORPH` → thân đứng vuốt serif đáy loe đối xứng; thanh ngang trên uốn cong nhẹ.
  - `F_mid_bar` (thanh ngang giữa F): `KEEP_MORPH` → uốn cong dạng sóng nhỏ (`6.59s`), sau đó **đầu mút bên phải thay/nở thành viên kim cương** (`8.27s`).
  - `Crown` (vương miện): `DRAW_ON_ACCENT` — nở từ trên xuống **SAU** khi cặp `SF` đã khóa xong (`7.20s → 7.61s`).
- **Nét biến mất:** Không xóa nét lớn; chỉ chuyển hóa đầu mút phải của `F_mid_bar` thành hình kim cương.

### L15 — `K + D` → **CARTNEEN** (Video 1, `13.00s – 17.60s`)
- **Bằng chứng:** `evidence/MICRO_V1_KD_MT_CL_L.png` (hàng 1) & `V1_L13_L18_part1.png`.
- **Timeline chi tiết:**
  - `13.66s`: Hiện `K D` sans-serif bold.
  - `14.31s → 14.97s`: **Tô màu ĐỎ** đúng 2 nét: `K_stem` (trụ đứng trái K) và `D_stem` (trụ đứng trái D) để dạy mắt người xem nhận diện nét chung.
  - `15.63s → 16.01s`: Màu đỏ tắt về đen; `D` trượt tịnh tiến sang trái cho đến khi `D_stem` đè khít 100% lên `K_stem` (`SLIDE_ABSORB`).
  - `16.13s → 16.50s`: Sau khi 2 trụ trùng khít, áp dụng `PUNCH_HOLLOW` **khoét rỗng lõi dọc ở giữa trụ chung** tạo thành trụ khung đôi sang trọng kiểu đồng hồ; đồng thời `K_upper_arm` và `K_lower_leg` biến sang serif mảnh nằm gọn trong bụng `D`, đuôi chân dưới `K` vươn qua đáy `D` tạo nét nhấn.
- **Nét biến mất:** `D_stem` biến mất bằng hấp thụ đồng trục vào `K_stem`, rồi chuyển thành khoảng âm rỗng ở lõi trụ.

### L16 — `C + L` → **C·L STONE ORE** (Video 1, `18.80s – 23.00s`)
- **Bằng chứng:** `evidence/MICRO_V1_KD_MT_CL_L.png` (hàng 2).
- **Giải phẫu nét & Toán tử:**
  - `C_curve` → `KEEP_MORPH` (`20.10s → 20.60s`): Bẻ toàn bộ cung tròn `C` thành **3 đoạn thẳng gập góc 120°** (nửa trái lục giác đứng).
  - `L_stem` & `L_base` → `KEEP_MORPH`: Trụ đứng giữ nguyên, chân ngang `L` nhấc nghiêng lên `+30°` để tạo góc 120° đối xứng với `C`.
  - `Outer_Hex_3D` → `DRAW_ON_ACCENT` (`20.93s → 21.60s`): Vẽ vỏ lục giác 3D bọc ngoài từ đỉnh trên tỏa xuống 2 bên và khép ở đáy, giữ khoảng khe trắng đều nhau giữa lõi `CL` và vỏ ngoài.
- **Nét biến mất:** **0 nét biến mất.**

### L17 — `M + T` → **ONLY THE MEMBERS** (Video 1, `24.00s – 28.60s`)
- **Bằng chứng:** `evidence/MICRO_V1_KD_MT_CL_L.png` (hàng 3).
- **Giải phẫu nét & Toán tử:**
  - `T_whole` (`25.40s → 25.56s`): Trượt tịnh tiến sang trái đến đúng trục tâm đối xứng `x = cx` của `M`, sao cho `T_stem` cắm thẳng xuyên qua đáy đỉnh chữ V giữa của `M`.
  - `T_crossbar` (`26.18s → 26.80s`): `KEEP_MORPH` → bẻ vát 2 đầu lên nhẹ tạo đỉnh vương miện/khiên cứng.
  - `T_stem`: Kéo dài xuống thấp hơn đáy chân `M` và vát nhọn thành mũi giáo trung tâm.
  - `M_legs` & `M_inner_V`: Vuốt nhọn 2 chân ngoài đối xứng; thanh V giữa nối khớp cứng vào thân `T`.
- **Nét biến mất:** **0 nét biến mất** (`T_stem` đóng vai trò xương sống đối xứng trung tâm).

### L18 — `L` → **NVSE · 女奢** (Video 1, `31.83s – 38.00s`)
- **Bằng chứng:** `evidence/MICRO_V1_KD_MT_CL_L.png` (hàng 4) & `V1_L13_L18_part2.png`.
- **Timeline chi tiết:**
  - `31.83s → 32.10s`: `FADE_SWAP_DRAWON` — chữ `L` khối vuông **fade trắng sạch**, đồng thời 1 đường bút thư pháp mảnh–dày bắt đầu vẽ từ đầu trên vòng xuống tạo vòng lặp đáy chữ `L` cách điệu (`32.10s → 32.99s`).
  - `33.21s → 33.43s`: `ROTATE_Z_180` — xoay phẳng cả nét thư pháp đúng **180°** quanh tâm → vòng lặp đáy nay lên trên thành cánh tay & vai vũ công, thân cong thành dáng người!
  - `34.91s`: Chấm tròn (đầu vũ công) pop-in ngay phía trên hõm cổ.
  - `35.94s → 36.97s`: Vòng tròn nét cọ vẽ bao ngoài (draw-on ngược chiều kim đồng hồ) hoàn thiện biểu tượng.
- **Nét biến mất:** Toàn bộ chữ `L` khối vuông fade biến mất ở `32.10s`.

### L19 — `D + D` → **DUDHI** (Video 2, `00.90s – 04.70s`)
- **Bằng chứng:** `evidence/MICRO_V2_SHARED_STROKE_6.png` (hàng 1).
- **Giải phẫu nét & Toán tử:**
  - `D1` (chữ D trái): Thu mảnh thành dáng thư pháp (`1.77s → 1.89s`), sau đó thực hiện **`FLIP_3D_Y` + đảo chiều đối xứng điểm (`2.02s` thấy rõ nét dựng cạnh mỏng!)** để bụng cong xoay sang trái còn trụ đứng chuyển sang phải.
  - `D1_stem` & `D2_stem` (`2.14s → 2.51s`): `SLIDE_ABSORB` — hai trụ đứng trượt đè khít 100% lên nhau tại trục giữa màn hình → tô **màu XANH DƯƠNG (`2.75s – 3.07s`)** chứng minh nét dùng chung.
  - `D1_bowl` & `D2_bowl`: Hai bụng cong móc lồng vào nhau thành hình vô cực/khóa trang sức, có khe âm trắng tách lớp tại giao điểm.
- **Nét biến mất:** Trụ đứng thứ 2 (`D1_stem`) biến mất bằng hấp thụ đồng trục vào `D2_stem`.

### L20 — `V + M` → **VMAN YING** (Video 2, `06.49s – 10.60s`)
- **Bằng chứng:** `evidence/MICRO_V2_SHARED_STROKE_6.png` (hàng 2).
- **Giải phẫu nét & Toán tử (Case mẫu mực nhất về rút nét biên!):**
  - `V_left` & `V_right` (`7.15s → 7.38s`): Trượt sang phải phủ khớp 100% lên 2 cánh chữ V bên trong của `M` (`SLIDE_ABSORB`) → toàn bộ chữ `V` này về sau được tô **XANH DƯƠNG (`8.54s`)** là cụm nét dùng chung.
  - **`M_left_stem` (trụ đứng trái của M — NÉT BIẾN MẤT):** Áp dụng **`RETRACT_TO_SERIF`** (`7.38s → 7.62s`) — toàn bộ thân dọc bên trái của `M` **rút tiêu biến từ trên xuống dưới**, nhưng **giữ lại đúng một mấu chân serif nhọn nhỏ ở góc đáy trái (`7.73s`)** để giữ dáng chữ `M` và tạo đế vững cho chữ `V`!
  - `M_right_stem`: `KEEP_MORPH` → giữ nguyên làm trụ đứng chính dày sắc bên phải.
  - `Teardrop_curl` (`7.85s → 8.20s`): `DRAW_ON_ACCENT` — một vòng cong giọt nước mảnh nở từ đỉnh phải của nét `V_right` cuộn nhẹ vào trong, tăng chất nghệ thuật nhiếp ảnh/thời trang.
- **Bẫy lỗi cho Codex:** Không được xóa sạch 100% góc đáy trái (mất cân bằng đế); không rút `M_left_stem` trước khi `V` chạm vào lõi `M`.

### L21 — `H + A` → **HOEI ALITE** (Video 2, `14.40s – 18.00s`)
- **Bằng chứng:** `evidence/MICRO_V2_SHARED_STROKE_6.png` (hàng 3).
- **Giải phẫu nét & Toán tử:**
  - `H_whole` (`15.05s → 15.27s`): Áp dụng **`SHEAR_THEN_ABSORB`** — toàn bộ chữ `H` nghiêng sang phải khoảng **`+20°`** cho đến khi `H_right_stem` song song tuyệt đối với chân trái `A_left_leg` (`/`).
  - `H_right_stem` + `A_left_leg` (`15.38s → 15.61s`): Trượt khít vào nhau thành **1 chân xiên dùng chung** (tô **XANH DƯƠNG** ở `16.05s – 16.80s`).
  - `H_crossbar` + `A_crossbar`: `A_crossbar` tiêu biến/hòa nhập vào `H_crossbar`, uốn thành **1 đường cầu vồng cong mảnh duy nhất** vắt liền mạch từ chân trái `H` xuyên qua chân chung sang chân phải `A`.
- **Nét biến mất:** `H_right_stem` hấp thụ vào `A_left_leg`; thanh ngang thẳng của `A` hòa nhập vào cầu cong của `H`.

### L22 — `X + Y` → **HUAXIYU** (Video 2, `19.69s – 23.80s`)
- **Bằng chứng:** `evidence/MICRO_V2_SHARED_STROKE_6.png` (hàng 4).
- **Giải phẫu nét & Toán tử:**
  - `Y_whole` trượt sang trái lồng vào `X` (`20.35s → 20.58s`).
  - **`Y_lower_stem` (thân đứng dưới của Y — NÉT BIẾN MẤT):** Áp dụng **`RETRACT_TO_ZERO`** (`20.58s → 20.82s`) — nghiêng nhẹ và rút dần vào bên trong đường chéo `/` của `X` cho tới khi tiêu biến hoàn toàn.
  - `Y_right_arm` + `X_slash_diag` (`/`): Hợp nhất thành **1 đường chéo `/` dùng chung duy nhất** (tô **XANH DƯƠNG** ở `21.74s – 22.43s`).
  - `Y_left_arm` (`\`): Giữ nguyên làm một thanh chéo ngắn dày đặt **song song** bên trái đường chéo `\` chính của `X`, tách bởi khe trắng đều (tạo cảm giác vừa đọc ra `X` vừa đọc ra `Y`).
- **Bẫy lỗi cho Codex:** Khe trắng giữa `Y_left_arm` và `X_backslash_diag` phải luôn mở; nếu dính vào nhau sẽ mất chữ `Y`.

### L23 — `D + L` → **DALIT LIERO** (Video 2, `26.43s – 30.20s`)
- **Bằng chứng:** `evidence/MICRO_V2_SHARED_STROKE_6.png` (hàng 5).
- **Giải phẫu nét & Toán tử:**
  - `D_stem` & `D_bowl` (`26.77s → 26.88s`): Áp dụng **`DETACH_MIGRATE`** — tách đôi trụ đứng `D` rời hẳn khỏi bụng cong `D`.
  - `D_bowl` (`26.88s → 27.12s`): Áp dụng **`FLIP_3D_Y`** — bụng cong `D` lật 3D theo trục Y đúng 180° (ở `27.00s` thấy rõ dạng elip dựng cạnh mỏng!), quay mặt cong sang trái thành dáng bán nguyệt `(`.
  - `D_stem` + `L_stem` (`27.12s → 27.47s`): Trụ đứng `D` ghép song song sát cạnh trái của trụ đứng `L`, chừa **1 khe trắng mảnh thẳng tắp** ở giữa → cặp trụ đôi này được tô **XANH DƯƠNG (`28.31s – 28.94s`)**.
- **Nét biến mất:** **0 nét bị xóa** — chỉ tách trụ và lật bụng 3D.

### L24 — `K + M` → **KAIMANN** (Video 2, `32.00s – 36.20s`)
- **Bằng chứng:** `evidence/MICRO_V2_SHARED_STROKE_6.png` (hàng 6).
- **Giải phẫu nét & Toán tử:**
  - `K` và `M` trượt sát vào nhau (`32.70s → 33.07s`).
  - **`M_left_stem` (trụ đứng trái của M — NÉT BIẾN MẤT):** Áp dụng **`SLIDE_ABSORB`** (`33.07s → 33.19s`) — hòa biến hoàn toàn vào trụ đứng `K_stem` (chỉ để lại 1 trụ đứng serif duy nhất bên trái).
  - `K_lower_leg` (`\`) + `M_left_diag` (`\`): Nhập làm **1 đường chéo `\` dùng chung duy nhất** (tô **XANH DƯƠNG** ở `34.80s`).
  - `K_upper_arm` (`/`): Thu mảnh kéo dài lên nối góc trên với đỉnh đầu chữ `K` và `M`.
  - `M_right_inline` (`33.56s → 33.80s`): `DRAW_ON_ACCENT` — vẽ thêm một đường kẻ mảnh song song bên trong trụ phải `M` để tạo chất đồng hồ cao cấp.
