# Bản Phân Tích Kỹ Thuật Chuyên Sâu (25 Ca / 5 Video) & Lệnh Giao Codex Nâng Cấp Skill `mycky-logo-motion`

> **Trọng tâm tài liệu:** Bộ đặc tả vi mô (`0.067s – 0.167s/frame`) + **công thức toán học Pivot/Ma trận biến đổi** cho trọn bộ **25 ca biến hình chữ thường → logo cách điệu** thuộc **5 hệ phương pháp hoàn chỉnh** (cả 2 chữ ghép, 1 chữ đơn và đối xứng nhân bản). Bạn đặt file này cùng **5 file `.mp4` gốc** vào 1 thư mục cho **Codex** tự kiểm chứng frame thực tế, đóng gói nâng cấp vào kho GitHub [nguyenlinh081504-star/mycky-logo-motion](https://www.google.com/search?q=https://github.com/nguyenlinh081504-star/mycky-logo-motion) và tự suy nghĩ phương án biến hình chuẩn xác khi bạn thả bất kỳ logo mới nào vào.
> **Nguyên tắc kho công khai:** Tuyệt đối **không** commit 5 file `.mp4` gốc, ảnh frame cắt hay logo khách hàng lên repo GitHub công khai; chỉ commit tài liệu phân tích, `formulas.json`, `ideation-playbook.md`, `production-casebook.md`, `SKILL.md`, `README.md` và unit test.

---

## 1. Tài sản đầu vào (5 video mẫu đặt chung thư mục cho Codex)

| STT | File mẫu gốc | Thông số `ffprobe` | Hệ phương pháp & số ca |
|---|---|---|---|
| 1 | `1796147358302_208552470073377573_443732730724764649.mp4` | `720×864`, `30fps`, `43.633s`, `1306 frames` | **Hệ I — Tổ hợp Giao cắt (`交叉组合法`, 2 chữ)**: 6 ca (`ML`, `DQ`, `SJ`, `QX`, `CJ`, `CR`) |
| 2 | `1796148618637_208552470073377573_443732730724764649.mp4` | `720×874`, `30fps`, `49.667s`, `1486 frames` | **Hệ II — Lệch vị & Lược nét (`错位删减法`, 2 chữ)**: 6 ca (`TR`, `SX`, `AR`, `SG`, `ML2`, `WD`) |
| 3 | `AROFDIEM_FINAL_4_8S_1080x1920_60FPS.mp4` | `1080×1920`, `60fps`, `4.80s` | **Hệ III — Rút chữ lõi & Đan nét kiêm nhiệm (2 chữ)**: 1 ca (`AROFDIEM`) |
| 4 | `1796148591995_208552470073377573_443732730724764649.mp4` | `720×864`, `30fps`, `43.833s`, `1315 frames` | **Hệ IV — Biến hình chữ đơn (`形变法`, 1 chữ)**: 6 ca (`e`, `H1`, `M`, `Q`, `G`, `H2`) |
| 5 | `1796151340956_208552470073377573_443732730724764649.mp4` | `720×940`, `30fps`, `32.267s`, `927 frames` | **Hệ V — Đối xứng Nhân bản (`对称复制法`, 1 chữ → 2 module đối xứng)**: 6 ca (`P`, `B`, `L1`, `C`, `J`, `L2`) |

---

## 2. TRỌNG TÂM ĐẶC BIỆT: Tính Toán Toán Học & Cơ Chế Hệ V — Đối Xứng Nhân Bản (`对称复制法`, 6 ca)

Đây là nhóm dễ lỗi nhất nếu Codex ước lượng cảm tính (lộn ngược trên–dưới do nhầm Xoay Z với Lật gương Y, lệch tâm trục, đậm kép trụ giữa, hoặc vừa morph vừa xoay làm méo hình). Codex **bắt buộc khóa cứng** các định luật và công thức sau:

### 2.1. Thứ tự pha bất biến của Hệ V (100% ở cả 6 ca)
`Entry chữ đơn` → `Hold đọc` → **`Morph thành module cách điệu hoàn chỉnh 100%`** → **`Hold tĩnh đọc module (0.35s – 0.85s)`** → *(Nếu cần: `Pre-Rotate góc nghiêng θ_pre + Hold ngắn`)* → **`Spawn Clone trùng khít 100% lên bản gốc`** → **`Biến đổi hình học thuần (Rotation Z +180° HOẶC Flip Y 0→180°) + Căn tâm đồng bộ`** → `Thu Lockup` → `Wordmark`.
> **Cấm tuyệt đối:** Không vừa morph vừa xoay/lật cùng lúc; không để bản sao xoay ngược chiều hoặc nảy (yoyo/overshoot) ở cuối góc `180°`.

### 2.2. Công thức toán học bắt buộc phân biệt 2 phép đối xứng

1. **Phép Xoay Tâm 2D — Rotation Z `+180°` (Đối xứng tâm điểm — dùng cho `P`, `L1`, `C`, `L2`):**
   - Áp dụng khi nửa thứ 2 của logo đích **bị đảo ngược cả trái–phải lẫn trên–dưới** so với nửa gốc.
   - Phương trình tọa độ cho mọi điểm `P` của bản clone theo tiến độ `q ∈ [0, 1]` (dùng easing mượt đơn điệu `smootherstep` hoặc `motion_progress`):
     $$P_{\text{clone}}(q) = C_{\text{pivot}} + R(+\pi \cdot q) \cdot (P_{\text{orig}} - C_{\text{pivot}})$$
     trong đó $R(\theta) = \begin{bmatrix} \cos\theta & -\sin\theta \\ \sin\theta & \cos\theta \end{bmatrix}$ (xoay thuận chiều kim đồng hồ CW trên hệ tọa độ màn hình Y hướng xuống).
   - **Tính tọa độ tâm xoay $C_{\text{pivot}}$ từ artwork đích đã register:**
     Đo trung điểm của 1 cặp landmark đối xứng nhau giữa bản gốc ($A_{\text{orig}}$) và bản sao ở đích ($A_{\text{clone\_target}}$):
     $$C_{\text{pivot}} = \frac{A_{\text{orig}} + A_{\text{clone\_target}}}{2}$$
     Khi xoay quanh đúng $C_{\text{pivot}}$ này, bản clone sẽ **hạ cánh khớp chính xác 100%** vào vị trí đích mà không cần sửa tay hay dịch trượt bù ở frame cuối! Nếu muốn cả cụm giữ cân tâm khung hình, dịch đồng thời cả `orig` và `clone` theo vector $\Delta_{\text{center}} \cdot q$.

2. **Phép Lật Gương Trục Đứng — Mirror Flip Y `0° → 180°` (Đối xứng trục đứng — dùng cho `B`, `J`):**
   - Áp dụng khi nửa thứ 2 của logo đích **đối xứng trái–phải nhưng GIỮ NGUYÊN chiều trên–dưới** (VD: bụng nhỏ `B` vẫn ở trên, bụng lớn `B` vẫn ở dưới; 2 đầu giọt tròn `J` đều hướng lên trên).
   - Phương trình chiếu trực giao chuẩn theo tiến độ `q ∈ [0, 1]`:
     $$x_{\text{clone}}(q) = x_{\text{axis}} + \cos(\pi \cdot q) \cdot (x_{\text{orig}} - x_{\text{axis}}), \qquad y_{\text{clone}}(q) = y_{\text{orig}}$$
   - Tại $q = 0.5$ ($\theta = 90^\circ$), bề ngang bản clone bằng đúng `0` nằm trên trục $x = x_{\text{axis}}$ (đúng vật lý chiếu cạnh, không tráo hình sớm!).
   - **Phân biệt 2 dạng trục lật $x_{\text{axis}}$:**
     - **Dạng 1 — Dùng chung 1 trụ giữa (`BOHEMIA`):** $x_{\text{axis}} = x_{\text{center\_stem}}$. **Bắt buộc chỉ lật gương phần cánh/bụng (hoặc union/ẩn trụ clone)** để trụ giữa **KHÔNG bị chồng đậm kép hoặc nở dày 2×**!
     - **Dạng 2 — Hai trụ song song có khe trắng `gap` (`JINGMEIQI`):** $x_{\text{axis}} = x_{\text{inner\_edge\_orig}} + \frac{\text{gap}}{2}$. Sau khi lật, 2 trụ đứng song song cách nhau đúng `gap` tuyệt đối.

### 2.3. Mổ xẻ chi tiết `0.125s/frame` cả 6 ca Hệ V (`对称复制法`)

| Ca | Cửa sổ Morph → Hold | Phép biến đổi & thời gian | Tọa độ Pivot / Trục & Chi tiết hình học bắt buộc | Lỗi cấm gặp (QA `0.25x`) |
|---|---|---|---|---|
| **1. `P` → `POUPOUJES`** (Trang sức) | `0.90–1.25s` (`P` Sans → `P` Serif mảnh, bụng hở đáy, chân vát 45°) → **Hold `0.50s`** (`1.25–1.75s`) | **Rotation Z `+180°` (CW)** `1.75–2.15s` (`0.40s`) | $C_{\text{pivot}}$ nằm bên trái thân trụ `P_orig` cách mép trái `gap/2` và ở giữa chiều cao cụm đích. Sau xoay `+180°`, 2 thân song song cách nhau khe `gap`, bụng clone úp xuống dưới-trái, 2 chân vát ngược đầu nhau. | Không nhầm sang Flip Y; không để 2 thân trụ dính đè hoặc lệch khe `gap`. |
| **2. `B` → `BOHEMIA`** (Nội y) | `5.40–5.80s` (`B` Sans → `B` Serif **tách khe trắng dọc giữa trụ đứng và 2 bụng cong**) → **Hold `0.75s`** (`5.80–6.55s`) | **Mirror Flip Y `0→180°`** `6.55–6.80s` (`0.25s`) | **Trục lật $x_{\text{axis}}$ = đúng tâm trụ đứng `B`**. Chỉ lật gương cụm 2 bụng cong sang trái (giữ nguyên 1 trụ đứng duy nhất ở giữa) tạo hình đôi cánh bướm đối xứng hoàn hảo. | **CẤM dùng Rotation Z 180°** (sẽ lộn ngược bụng nhỏ/lớn); cấm nhân đôi trụ giữa gây đậm kép. |
| **3. `L` → `LISTUDIO`** (Nhiếp ảnh) | `12.65–13.05s` (`L` thẳng → `L` Serif **nghiêng italic ~14°** có **giọt tròn ở đuôi đáy phải**) → **Hold `0.35s`** (`13.05–13.40s`) | **Rotation Z `+180°` (CW)** `13.40–13.80s` (`0.40s`) | $C_{\text{pivot}}$ = tâm khung chữ nhật nghiêng đích (lệch phải so với `L_orig`). Khi clone xoay `+180°`, cả cụm dịch nhẹ về tâm khung, tạo khung ngắm đối xứng 2 chữ `L` ngược chiều. | Giữ đúng góc nghiêng italic của 2 chữ sau xoay; giọt tròn không méo khi xoay qua `90°`. |
| **4. `C` → `COSHECI`** (Nước hoa) | `16.40–17.20s` (`C` mảnh 2 mỏ nhọn) → **Pha Pre-Rotate `17.20–17.65s`: xoay nghiêng `θ_pre ≈ +25°` (CW)** → **Hold `0.25s`** (`17.65–17.90s`) | **Rotation Z `+180°` (CW)** `17.90–18.25s` (`0.35s`) | **BẮT BUỘC có pha `Pre-Rotate` trước khi clone!** Sau khi nghiêng `+25°`, xoay clone `+180°` quanh tâm đối xứng chéo để 2 cung `C` lồng ngược nhau thành biểu tượng chữ `S` / vô cực khít đều. | Nếu quên `Pre-Rotate` sẽ ghép thành hình `O` ngang thay vì `S` chéo! |
| **5. `J` → `JINGMEIQI`** (Làm đẹp) | `22.10–22.50s` (`J` Sans → `J` Serif mảnh có **gai nhọn nhỏ giữa lưng trụ** và **giọt tròn ở đầu móc trái**) → **Hold `0.85s`** (`22.50–23.35s`) | **Mirror Flip Y `0→180°`** `23.35–23.60s` (`0.25s`) | **Trục lật $x_{\text{axis}} = x_{\text{right\_stem}} + \text{gap}/2$** (tạo khe trắng song song giữa 2 trụ). Khi lật bung sang phải, 2 đường cong đáy chạm giao nhau thành đỉnh nhọn cân xứng, 2 giọt tròn hướng lên trên đối xứng. | **CẤM dùng Rotation Z 180°**; kiểm `q=0.5` tại trục lật không lộ vệt thừa. |
| **6. `L` (v2) → `LUCKY LIFE`** (Túi xách nữ) | `27.05–27.50s` (`L` Sans → **trụ đứng vát nhọn 2 đầu + cánh cung lưỡi liềm cong vút bên phải**) → **Hold `0.85s`** (`27.50–28.35s`) | **Rotation Z `+180°` (CW)** `28.35–28.85s` (`0.50s`) | $C_{\text{pivot}}$ = trung điểm giữa 2 trụ song song đích (lệch cao nhẹ để tạo thế 2 trụ so le). Sau xoay `+180°`, 2 cánh lưỡi liềm ôm 2 bên trái/phải tạo biểu tượng khóa túi xách đối xứng tâm 180°. | Giữ sạch giao điểm cánh lưỡi liềm cắt qua trụ đối diện, không bệt đen. |

---

## 3. Tóm tắt tổng thể 9 Cơ Chế Biến Nét Thường → Nét Cách Điệu (25 Ca / 5 Hệ)

| Cơ chế | Bản chất đoạn biến nét thường → cách điệu & kết hợp | Đại diện mẫu (25 ca) |
|---|---|---|
| **Kiểu 1 — Đặt Sans + Hold rồi mới Morph** (Hệ I) | 2 chữ Sans dày trượt chồng khớp (`0.25–0.40s`) → **Hold (`0.30–0.80s`)** → đồng loạt đổi Serif / cắt khe stencil / phồng giọt nước (`0.30–0.60s`). | `ML` v1 (xẻ khe dọc sau Serif), `DQ` (2 tầng stencil), `SJ` (móc U ôm S), `QX` (đồng tâm vương miện + đuôi sóng), `CJ` (2 giọt nước), `CR` (italic stencil) |
| **Kiểu 2 — Vừa Chập Nét Chung Vừa Morph + Lược Nét** (Hệ II) | 2 chữ vừa tiến gộp nét chung vừa đổi Serif (`~0.35s`); ngay khi chập khít thì **lược bỏ nét thừa / cắt khuyết cổ chữ** (`0.20–0.45s`). | `TR` (cắt khe cổ + wordmark góc dưới-phải), `SX` (xóa chân trái X), `SG` (sóng song song lược khe), `ML` v2 (xóa nửa trên trụ trái M + bắn thanh khung hairline) |
| **Kiểu 3 — Tách Xóa Nét Thừa → Gộp Thân Nghiêng → Mọc Nét Mảnh** (Hệ II) | Chữ 1 tách & xóa nét thẳng thô → nét chung chập kéo nghiêng thân chữ 2 → **mọc cung mảnh hairline** thay thế. | `AR` (`AEON RCO`) |
| **Kiểu 4 — Phân Mảnh Khe Chéo → Duỗi Cong Thành Tam Giác Sắc** (Hệ II) | Cả 2 chữ tách khe chéo tại chỗ → trượt gộp đồng thời **duỗi phẳng bụng cong thành góc tam giác nhọn**. | `WD` (`WAKE&DRUNK`) |
| **Kiểu 5 — Rút Chữ Lõi → Cách Điệu Lõi → Mọc Chi Tiết → Đan Kiêm Nhiệm** (Hệ III) | Chữ phụ nhường sân → rút nét dư về chữ lõi sạch (`R→P`) → đổi chất liệu lõi → mọc chi tiết (`o—`) → **vẽ 1 nét xuyên thân kiêm 2 chữ**. | `AROFDIEM` (`RA`) |
| **Kiểu 6 — Rút Ruột Thành Viền / Khoét Tia Xuyên Tâm** (Hệ IV — 1 chữ) | Rút ruột đặc thành khung viền mảnh (`M` + thắt nút đá quý tâm) hoặc khoét hàng loạt khe xuyên tâm thành tia xoáy (`e` + gradient). | `e` (`Energy loop`), `M` (`EMOULI`) |
| **Kiểu 7 — Bẻ Góc / Xoay Chữ + Dung Hợp Biểu Tượng / Nhân Bản Cục Bộ** (Hệ IV — 1 chữ) | Bẻ/xoay khung chữ đơn sang hình khối ngành (`H1` mái nhà + rãnh mạch node; `Q` xoay 90° + chiếc lá cuống cong; `G` lục giác + nhân bản vạch `>>`). | `H1` (`HOST`), `Q` (`QUIER`), `G` (`GDO`) |
| **Kiểu 8 — Uốn Sóng + Bọc Hoa Văn + Đảo Chính–Phụ Hình** (Hệ IV — 1 chữ) | Uốn trụ thành sóng S → vẽ bọc hoa văn màu bao quanh thành khối tròn → **đảo chữ gốc từ đen sang trắng (negative space)**. | `H2` (`SHANGHUAJIAO`) |
| **Kiểu 9 — Morph Xong Mới Clone Xoay Z 180° / Lật Gương Y** (Hệ V — 1 chữ → 2 module) | Morph 1 chữ thành module hoàn chỉnh + Hold → *(Pre-Rotate nếu có)* → Spawn Clone trùng khít → **Rotation Z `+180°`** hoặc **Mirror Flip Y `0→180°`** theo đúng pivot toán học. | `P` (`POUPOUJES`), `B` (`BOHEMIA`), `L1` (`LISTUDIO`), `C` (`COSHECI`), `J` (`JINGMEIQI`), `L2` (`LUCKY LIFE`) |

---

## 4. Bốn cặp chữ trùng nhau chứng minh quy tắc vàng của Ideation Engine

| Cặp chữ | Phiên bản 1 | Phiên bản 2 | Quyết định cho Codex |
|---|---|---|---|
| **`ML`** (2 chữ) | `MULANJIAJU` (**Hệ I**): Chồng trụ giữa → Serif → **xẻ khe trắng dọc** | `MCARVEY LEYAH` (**Hệ II**): Chập trụ → **xóa nửa trên trụ trái M** → bắn thanh kẻ khung | Đích đặc khít tách khe (Hệ I) vs. Đích tối giản hở nét (Hệ II) |
| **`AR`/`RA`** (2 chữ) | `AEON RCO` (**Hệ II**): Xóa chân trái A → gộp thân nghiêng R → **mọc cung mảnh hairline** | `AROFDIEM` (**Hệ III**): `A` nhường sân → `R→P` → `P` Calligraphy + `o—` → **đan vòm A kiêm chân R** | Gộp thân nghiêng thay chân (Hệ II) vs. 1 nét xuyên thân kiêm 2 vai (Hệ III) |
| **`H`** (1 chữ) | `HOST SYSTEMS` (**Hệ IV**): Bẻ mái nhà `^` → **khắc rãnh mạch điện tử + node** | `SHANGHUAJIAO` (**Hệ IV**): Uốn sóng S → bọc hoa văn vàng đồng → **đảo Chính–Phụ hình** | Bẻ góc công nghệ vs. Uốn sóng + Negative-Space Flip |
| **`L`** (1 chữ → đôi) | `LISTUDIO` (**Hệ V**): `L` Serif italic + giọt tròn → **Xoay Z `+180°` tạo khung ngắm** | `LUCKY LIFE` (**Hệ V**): `L` trụ vát + cánh lưỡi liềm → **Xoay Z `+180°` tạo khóa tròn** | Cùng `L` + Xoay Z 180° nhưng **module đích & vị trí pivot** quyết định toàn bộ dáng lockup! |

---

## 5. Cây Quyết Định 15 Câu Hỏi cho `references/ideation-playbook.md`

Khi bạn chỉ vứt `(chữ thường + logo cách điệu mới)` vào, Codex tự phân nhánh qua 3 luồng:
- **Luồng 1 — Logo 1 chữ biến thành 2 (hoặc $k$) module đối xứng (Hệ V — kiểm tra đầu tiên bằng overlay tĩnh!):**
  1. Overlay lật gương trái–phải (Flip Y) khớp 100% và **giữ nguyên chiều trên–dưới**? → Chọn **Flip Y `0→180°`**; kiểm xem dùng chung 1 trụ giữa (`BOHEMIA`: chỉ lật cánh) hay tách 2 trụ song song có khe `gap` (`JINGMEIQI`: đặt $x_{\text{axis}} = x_{\text{edge}} + \text{gap}/2$).
  2. Overlay xoay phẳng `180°` (Rotation Z) khớp 100% và **đảo ngược cả trên–dưới lẫn trái–phải**? → Chọn **Rotation Z `+180°`** quanh đúng tâm $C_{\text{pivot}} = (A_{\text{orig}} + A_{\text{clone\_target}})/2$ (`POUPOUJES`, `LISTUDIO`, `LUCKY LIFE`).
  3. Module đích nằm **nghiêng chéo góc $\theta_{\text{pre}}$** so với chữ thường ngang? → Bắt buộc thêm pha **`Pre-Rotate` $\theta_{\text{pre}}$ + Hold ngắn** trước khi Spawn Clone (`COSHECI`).
  4. Luôn khóa quy tắc: **Morph module xong 100% + Hold tĩnh rồi mới Spawn Clone** (trừ khi brief yêu cầu ngược lại).
- **Luồng 2 — Logo 1 chữ đơn không lặp module (Hệ IV):**
  5. Đích dạng nét viền mảnh / tia xuyên tâm? → Rút ruột thành viền (`M`) hoặc khoét khe xuyên tâm (`e`).
  6. Đích bẻ góc thành hình khối ngành (`H1` mái nhà + mạch node, `G` lục giác + nhân bản `>>`)? → Bẻ khung + Hold rồi mới khắc chi tiết / nhân bản cục bộ.
  7. Đích xoay góc chữ rồi biến đầu/đuôi thành biểu tượng tự nhiên (`Q` + lá)? → Xoay khớp góc trước rồi mới mở khe & uốn đầu nét tiếp tuyến G1.
  8. Đích dùng chữ gốc làm khoảng trắng âm giữa khối hoa văn (`H2`)? → Uốn dáng chữ → bọc hoa văn → đảo Chính–Phụ hình.
- **Luồng 3 — Logo 2–3 chữ ghép (Hệ I, II, III):**
  9. Ghép Sans xong + Hold rồi mới Morph (**Kiểu 1**) hay vừa chập nét chung vừa Morph + Lược nét (**Kiểu 2**)?
  10. Có trụ chung cần xẻ khe dọc (`ML` v1) hoặc cắt khuyết khe cổ (`TR`) không?
  11. Có giao điểm over/under cần khe cắt stencil bằng path thật (`DQ`, `CR`, `QX`, `SJ`) không?
  12. Có nét thẳng/thừa cần rút xóa (`SX`, `SG`, `ML2`, `AR`) hoặc thay bằng cung hairline / thanh kẻ khung (`AR`, `ML2`) không?
  13. Chữ cong cần duỗi thành tam giác sắc (`WD`) hay giữ cong tạo giọt nước / đuôi sóng (`CJ`, `QX`)?
  14. Monogram đan quá phức tạp → rút về chữ lõi trung gian rồi vẽ đan nét kiêm nhiệm (`AROFDIEM`)?
  15. Wordmark căn giữa thông thường hay đặt lọt hốc âm / dưới thanh khung (`TR`, `ML2`)?

---

## 6. Lệnh giao việc Copy–Paste thẳng cho Codex

Đặt file `CODEX_STUDY_AND_UPGRADE_BRIEF.md` này cùng **cả 5 file `.mp4` gốc** vào 1 thư mục (ví dụ `D:/study/mycky-upgrade/`), mở Codex tại thư mục repo `mycky-logo-motion` và dán nguyên đoạn lệnh sau:

```text
Đọc kỹ file `CODEX_STUDY_AND_UPGRADE_BRIEF.md` và dùng các script sẵn có trong repo `mycky-logo-motion` (`scripts/timeline_evidence.py`, `scripts/logo_lab.py`) để TỰ đo lại chính xác PTS, soi từng frame (15–30fps) và kiểm chứng toàn bộ toán học biến hình của cả 5 video mẫu trong thư mục `D:/study/mycky-upgrade/`:
- Video 1 (Hệ I — Tổ hợp Giao cắt, 6 ca): ML, DQ, SJ, QX, CJ, CR
- Video 2 (Hệ II — Lệch vị & Lược nét, 6 ca): TR, SX, AR, SG, ML2, WD
- Video 3 (Hệ III — Rút chữ lõi & Đan nét kiêm nhiệm, 1 ca): AROFDIEM
- Video 4 (Hệ IV — Biến hình chữ đơn, 6 ca): e (Energy loop), H (HOST), M (EMOULI), Q (QUIER), G (GDO), H (SHANGHUAJIAO)
- Video 5 (Hệ V — Đối xứng Nhân bản, 6 ca — ĐẶC BIỆT QUAN TRỌNG): P (POUPOUJES), B (BOHEMIA), L (LISTUDIO), C (COSHECI), J (JINGMEIQI), L (LUCKY LIFE)

Sau khi tự kiểm chứng bằng frame thực tế, hãy nâng cấp trực tiếp repo `nguyenlinh081504-star/mycky-logo-motion`:
1. Mở rộng `skills/mycky-logo-motion/references/formulas.json` (giữ nguyên F01–F42) bổ sung đầy đủ các công thức mới từ trọn bộ 25 ca / 5 hệ trên với mốc PTS thực tế bạn tự đo được; đặc biệt với Hệ V phải ghi rõ phân biệt toán học Rotation Z +180° (P, L1, C, L2) vs Mirror Flip Y 0→180° (B, J), công thức tính C_pivot = (A_orig + A_clone_target)/2, trục lật dùng chung trụ (chống đậm kép như BOHEMIA) vs trục lật lệch khe gap (như JINGMEIQI), và pha Pre-Rotate bắt buộc trước khi clone (như COSHECI).
2. Tạo `skills/mycky-logo-motion/references/ideation-playbook.md` đóng gói trọn vẹn: 9 Cơ chế biến nét thường → cách điệu, đặc tả toán học Hệ V, Cây Quyết Định 15 câu hỏi (3 luồng: 1 chữ đối xứng / 1 chữ đơn / 2–3 chữ ghép), đối chiếu 4 cặp chữ trùng (`ML`, `AR/RA`, `H`, `L`) và chuẩn trình bày 3–5 phương án để về sau mỗi khi tôi chỉ vứt vào (chữ thường + logo cách điệu mới), bạn tự suy nghĩ và đề xuất cách biến hình chính xác nhất với đúng cấu trúc logo đó.
3. Cập nhật `SKILL.md` (trỏ thẳng vào `ideation-playbook.md` ở đầu file và thêm bảng công thức mới vào Mục 5), bổ sung 25 ca vào `references/production-casebook.md`, cập nhật `README.md`.
4. Thêm unit test kiểm tra catalog mới, `ideation-playbook.md` và phép tính pivot/Rotation Z 180° vs Flip Y trong `scripts/self_test.py`, rồi chạy pass toàn bộ test (`self_test.py`, `test_timeline_evidence.py`, `test_precision_raster.py`, `test-precision-motion.cjs`).
5. Kiểm tra `git status` đảm bảo KHÔNG commit file `.mp4` hay ảnh/logo gốc lên repo công khai, sau đó tạo commit sạch và `git push` thẳng lên GitHub.
```