# Bản Đặc Tả Kỹ Thuật Chính Xác (31 Ca / 6 Video) & Lệnh Giao Codex Nâng Cấp Skill `mycky-logo-motion`

> **Mục tiêu:** Bản đặc tả đầy đủ, **không rút gọn**, đo thực nghiệm đến từng `0.067s` (15fps) và tọa độ pixel/tỷ lệ quỹ đạo $R/D$ cho trọn bộ **31 ca biến hình chữ thường → logo cách điệu** thuộc **6 hệ phương pháp hoàn chỉnh**. Bạn đặt file này cùng **6 file `.mp4` gốc** vào cùng một thư mục cho **Codex** trên máy bạn tự kiểm chứng frame thực tế, đóng gói thành bản nâng cấp cho kho GitHub [nguyenlinh081504-star/mycky-logo-motion](https://www.google.com/search?q=https://github.com/nguyenlinh081504-star/mycky-logo-motion) và tự suy nghĩ phương án biến hình chuẩn xác khi bạn thả bất kỳ logo mới nào vào.
> **Nguyên tắc kho công khai:** Tuyệt đối **không** commit 6 file `.mp4` gốc, ảnh frame cắt hay logo khách hàng lên repo GitHub công khai; chỉ commit tài liệu phân tích, `formulas.json`, `ideation-playbook.md`, `production-casebook.md`, `SKILL.md`, `README.md` và unit test.

---

## 1. Danh mục 6 video mẫu đầu vào & Thông số `ffprobe`

| STT | File mẫu gốc | Thông số kỹ thuật (`ffprobe`) | Hệ phương pháp & danh sách ca |
|---|---|---|---|
| 1 | `1796147358302_208552470073377573_443732730724764649.mp4` | `720×864`, `30fps`, `43.633s`, `1306 frames` | **Hệ I — Tổ hợp Giao cắt (`交叉组合法`, 2 chữ)**: 6 ca (`ML`, `DQ`, `SJ`, `QX`, `CJ`, `CR`) |
| 2 | `1796148618637_208552470073377573_443732730724764649.mp4` | `720×874`, `30fps`, `49.667s`, `1486 frames` | **Hệ II — Lệch vị & Lược nét (`错位删减法`, 2 chữ)**: 6 ca (`TR`, `SX`, `AR`, `SG`, `ML2`, `WD`) |
| 3 | `AROFDIEM_FINAL_4_8S_1080x1920_60FPS.mp4` | `1080×1920`, `60fps`, `4.800s`, `288 frames` | **Hệ III — Rút chữ lõi & Đan nét kiêm nhiệm (2 chữ)**: 1 ca (`AROFDIEM`) |
| 4 | `1796148591995_208552470073377573_443732730724764649.mp4` | `720×864`, `30fps`, `43.833s`, `1315 frames` | **Hệ IV — Biến hình chữ đơn (`形变法`, 1 chữ)**: 6 ca (`e`, `H1`, `M`, `Q`, `G`, `H2`) |
| 5 | `1796151340956_208552470073377573_443732730724764649.mp4` | `720×940`, `30fps`, `32.267s`, `927 frames` | **Hệ V — Đối xứng Nhân bản đôi (`对称复制法`, 1 chữ → 2 module)**: 6 ca (`P`, `B`, `L1`, `C`, `J`, `L2`) |
| 6 | `1796152250821_208552470073377573_443732730724764649.mp4` | `720×890`, `30fps`, `44.500s`, `1335 frames` | **Hệ VI — Nhân bản & Xoay Đa Bậc (`复制与旋转`, 1 chữ → $k$ cánh: $k=3,4,8$)**: 6 ca (`S`, `X`, `P2`, `A`, `B2`, `W`) |

---

## 2. HỆ I — Phương pháp Tổ hợp Giao cắt (`交叉组合法`, Video 1 — 6 ca, đo mức `0.10s`)

**Bản chất nhịp:** Hai chữ thường Sans-serif đậm **trượt chồng khớp xong 100% (`0.25–0.40s`) → dừng Hold tĩnh (`0.30–0.80s`)** để mắt người xem xác nhận bố cục giao cắt → **mới đồng loạt morph chất liệu Serif / cắt khe stencil / phồng giọt nước (`0.30–0.60s`)** → thu lockup `~0.35s` → hiện wordmark nguyên cụm + hold cuối `~1.2s`.

1. **Ca 1 — `ML` → `MULANJIAJU` (Nội thất) | `0.00s – 4.80s`**
   - `0.00–0.45s` Entry → `0.45–1.30s` Hold đọc `ML`.
   - `1.30–1.70s` (`0.40s`): `L` trượt sang trái **chồng khít 100%** trụ đứng của `L` lên trụ phải của `M` → `1.70–2.00s` Hold (`0.30s`).
   - `2.00–2.45s` (`0.45s`): Morph sang Serif Didone (trụ trái `M` rút mảnh nửa trên và nở chân serif cong 2 bên; vế trái V giữ dày vát nhọn mũi đáy; vế phải V và thanh ngang đáy `L` rút thành hairline).
   - **`2.50–2.80s` (`0.30s` — Tiểu pha xẻ khe riêng):** Sau khi dáng Serif ổn định, **xẻ 1 khe trắng dọc từ đỉnh xuống đáy ngay giữa trục chung `M/L`** tách thành 2 vách trụ song song thanh mảnh.
   - `3.05–3.40s` Thu lockup → `3.45–4.80s` Hiện `MULANJIAJU / 慕澜家居`.
   - *QA `0.25x`:* Không xẻ khe khi chữ còn đang trượt; 2 vách trụ sau xẻ song song đều, không dính bệt ở góc giao nét xiên `M`.

2. **Ca 2 — `D` + `q` (Q/P lật ngang) → `DURGE · 德淇` (Dệt may) | `5.00s – 10.00s`**
   - `5.05–5.45s` Entry (`D` và `q`) → `5.45–6.30s` Hold.
   - `6.30–6.60s` (`0.30s`): `D` dịch sang phải-xuống dưới, `q` dịch sang trái-lên trên tạo thế **lồng 2 tầng đối xứng chéo** (bụng `q` trên-trái, bụng `D` dưới-phải, 2 thân đứng song song sát nhau) → `6.60–7.40s` Hold dài (`0.80s`).
   - `7.40–7.80s` (`0.40s`): Hai bụng nén mảnh cực đại ở cổ nối thân và phồng ở lưng ngoài; mở **khe cắt trắng stencil sắc nét bằng path thật** tại điểm bụng dưới `q` cắt ngang thân `D` và tại cổ đỉnh bụng `D`, khóa lớp over/under.
   - `8.50–8.85s` Thu lockup → `8.90–10.00s` Hiện `DURGE · 德淇`.
   - *QA `0.25x`:* Cả 2 khoang âm của `D` và `q` không sập; khe trắng là path cắt thật, không phủ nét trắng giả.

3. **Ca 3 — `SJ` → `ZIMA BLUE` (Bar) | `12.75s – 17.50s`**
   - `12.80–13.20s` Entry → `13.20–14.10s` Hold.
   - `14.10–14.40s` (`0.30s`): `S` và `J` trượt chồng đồng trục dọc, móc đáy `J` hạ thấp hơn đáy `S` → `14.40–14.90s` Hold (`0.50s`).
   - `14.90–15.20s` (`0.30s`): Thu mảnh sang thư pháp hiện đại; nét chéo thân `S` giữ dày làm xương sống; móc `J` vươn cao thành vòng cung chữ `U` mảnh **ôm trọn và đan xuyên** qua bụng dưới `S`, đỉnh `J` loe serif loa kèn sắc, mở khe trắng mảnh ở giao điểm.
   - `16.05–16.40s` Thu lockup → `16.45–17.50s` Hiện `ZIMA BLUE`.
   - *QA `0.25x`:* Hai vòng đáy đồng tâm giữ khoảng cách khe đều đặn, không gãy eo `S`.

4. **Ca 4 — `QX` → `QIAO XIANG` (Nail) | `17.75s – 22.75s`**
   - `17.85–18.25s` Entry → `18.25–19.20s` Hold.
   - `19.20–19.45s` (`0.25s`): `Q` và `X` chồng **đồng tâm tuyệt đối** → `19.45–20.20s` Hold (`0.75s`).
   - `20.20–20.60s` (`0.40s`): 2 đỉnh `X` xòe ngang thành serif dài kiểu vương miện; nét chéo `\` giữ dày đan qua vòng `Q` (kèm khe trắng tách lớp), nét `/` rút hairline; đuôi dưới `Q` uốn thành **nét sóng mềm vểnh sang phải**.
   - `21.25–21.60s` Thu lockup → `21.65–22.75s` Hiện `QIAO XIANG`.
   - *QA `0.25x`:* 4 khoang nhỏ bên trong vòng `Q` sắc biên, không bệt đen ở tâm giao `X`.

5. **Ca 5 — `CJ` → `XJJIE BEAUTY` (Thẩm mỹ) | `23.50s – 28.50s`**
   - `23.60–24.00s` Entry → `24.00–24.80s` Hold.
   - `24.80–25.10s` (`0.30s`): `C` dịch lên-trái, `J` dịch xuống-phải để móc đáy `J` ôm dưới bụng `C` → `25.10–25.60s` Hold (`0.50s`).
   - `25.60–26.20s` (`0.60s` — chậm và mềm hơn hợp ngành thẩm mỹ): Lưng trái `C` giữ dày; **2 đầu mút trên-phải và dưới-giữa của `C` kéo cổ mảnh rồi phồng tròn thành 2 đầu giọt nước (teardrop terminal)** đối ứng nhau; trụ `J` mảnh có thanh serif ngang nhỏ ngay dưới giọt nước trên.
   - `26.75–27.10s` Thu lockup → `27.15–28.50s` Hiện `XJJIE BEAUTY · 希婕 ·`.
   - *QA `0.25x`:* Cổ nối vào bầu giọt nước đạt tiếp tuyến mượt G1, không gãy góc.

6. **Ca 6 — `CR` → `CARINO FEMALE BAG` (Túi xách nữ) | `28.50s – 34.00s`**
   - `28.60–29.00s` Entry → `29.00–30.10s` Hold.
   - `30.10–30.35s` (`0.25s`): `C` trượt phải **ôm xuyên qua thân đứng `R`** → `30.35–31.00s` Hold (`0.65s`).
   - `31.00–31.40s` (`0.40s`): Toàn cụm **nghiêng nhẹ (italic thời trang Ý)** + đổi Serif tương phản cao + tách **khe cắt trắng stencil sắc nét** nơi thân `R` cắt cung trên/dưới `C` và 1 khe nhỏ ở góc nối chân chéo `R`.
   - `32.25–32.60s` Thu lockup → `32.65–34.00s` Hiện `CARINO / FEMALE BAG`.
   - *QA `0.25x`:* Độ nghiêng đồng bộ cả 2 chữ; khe cắt không mất khi thu nhỏ lockup.

---

## 3. HỆ II — Phương pháp Lệch vị & Lược nét (`错位删减法`, Video 2 — 6 ca, đo mức `0.067s`)

**Bản chất nhịp:** Video 2 có thêm pha **nháy màu xanh dương trên 2 nét chung (`共同笔画`, ~0.75s)** để giải thích trực quan trước khi morph. Ngay sau khi màu xanh tắt, 2 chữ **vừa trượt chập nét chung vừa đổi chất liệu Serif/góc cạnh**, và ngay khoảnh khắc chập khít thì chạy **tiểu pha Lược nét / Cắt khuyết (`删减`)** cực sắc!

7. **Ca 7 — `TR` → `TRUE-N` | Cửa sổ biến nét: `4.90s – 6.05s`**
   - `3.50–4.25s` Nháy xanh 2 trụ đứng `T` và `R`.
   - `4.97–5.30s` (`0.33s`): `T` và `R` **vừa tiến sát vừa đổi Serif** (`T` hạ thấp thanh ngang và rủ mỏ trái xuống, `R` mở bụng và vểnh chân chéo); ở `5.23s` hai trụ cách nhau 1px rồi **chập khít làm 1 trụ đứng duy nhất** ở `5.30s`.
   - **`5.43–5.70s` (`0.27s` — Cắt khuyết cổ trụ):** Một **vết cắt trắng ngang chạy từ trái sang phải ngay phía trên thanh ngang `T`** (`5.50s` khứa nửa thân → `5.63s` cắt đứt hoàn toàn tạo khe chữ nhật sắc tách đỉnh `R` khỏi thân `T`).
   - `6.25–7.50s`: Thu lockup và đặt `TRUE-N` **lọt gọn vào hốc trống góc dưới-phải** dưới chân chéo `R`.

8. **Ca 8 — `SX` → `SEADR XUED Skin Care` | Cửa sổ biến nét: `10.90s – 11.75s`**
   - `9.55–10.30s` Nháy xanh cung dưới-phải `S` và nhánh chéo dưới-trái `X`.
   - `10.92–11.18s` (`0.26s`): `S` và `X` vừa tiến sát giao nhau vừa vuốt nhọn Serif (`\` của `X` dày và vát nhọn đỉnh như mũi giáo, `/` mảnh đi).
   - **`11.18–11.38s` (`0.20s` — Lược bỏ chân chéo thừa):** Khi lưng cong dưới `S` áp sát tâm `X`, **toàn bộ nhánh chéo dưới-trái thừa của `X` rút ngắn biến mất hoàn toàn** để đường cong `S` thế chỗ, giữ **khe trắng cong cực mảnh** tách lớp với thân `\` của `X`.
   - `12.15–13.50s`: Thu lockup + hiện `SEADR XUED / Skin Care`.

9. **Ca 9 — `AR` → `AEON RCO` (Trang sức) | Cửa sổ biến nét: `19.15s – 20.30s`**
   - `17.75–18.50s` Nháy xanh chân phải `A` và trụ đứng `R`.
   - **`19.18–19.52s` (`0.34s` — Tách đôi & xóa nét thẳng thô của `A`):** Chữ `A` tự tách làm 2 phần: **chân trái `/` + thanh ngang `-` đứng tách bên trái rồi thu ngắn tan biến sạch** (`19.38s` còn 2 mẩu → `19.52s` sạch hẳn), trong khi chân phải `\` trượt sang phải **chập khít kéo nghiêng trụ `R`** sang Serif thanh đậm (`19.32–19.65s`). Hold ngắn `19.65–19.85s`.
   - **`19.85–20.25s` (`0.40s` — Mọc cung mảnh hairline thay thế):** Từ giữa thân nghiêng `A/R`, **1 đường cung hairline nhú ra (`19.92s`) uốn cong mềm xuống-trái chạm đất (`20.05s`) và mở chân serif ngang mảnh (`20.18s`)**.
   - `20.65–22.25s`: Thu lockup + hiện `AEON RCO`.

10. **Ca 10 — `SG` → `SLIR GOEIK` | Cửa sổ biến nét: `25.45s – 26.20s`**
    - `23.65–24.40s` Nháy xanh 2 vòm đỉnh `S` và `G`.
    - `25.48–25.80s` (`0.32s`): `G` dịch lên-trái, `S` dịch xuống-phải xếp tầng chéo dọc đồng thời phồng dày 2 dải thân chéo giữa thành 2 dải sóng sắc đầu, rút mảnh hairline vòm đỉnh `G` và đáy `S`.
    - **`25.80–26.05s` (`0.25s` — Lược nét giao điểm):** Lược ngắn đầu trên-trái `S` và lưng dưới `G` mở **khe trắng chữ S mềm mại** chạy xuyên giữa 2 dải sóng đậm song song tạo chiều sâu phân lớp (`层次感`).
    - `27.15–28.20s`: Thu lockup + hiện `SLIR GOEIK`.

11. **Ca 11 — `ML` (v2) → `MCARVEY LEYAH` | Cửa sổ biến nét: `31.80s – 32.95s`**
    - `30.15–30.90s` Nháy xanh trụ phải `M` và trụ đứng `L`.
    - `31.85–32.12s` (`0.27s`): `M` và `L` vừa chập trụ giữa vừa đổi Serif (`32.05s` cách 1px → `32.12s` chập làm 1 trụ cao thanh mảnh).
    - **`32.05–32.25s` (`0.20s` — Xóa nửa trên trụ trái `M`):** Trụ đứng bên trái của `M` rút xóa nhanh từ trên xuống dưới, **chỉ để lại đúng 1 mẩu chân serif nhọn nhỏ ở góc trái dưới**.
    - **`32.45–32.92s` (`0.47s` — Bắn thanh kẻ khung hairline):** Từ mẩu chân serif đó, **1 đường kẻ ngang mảnh kéo dài sang trái** làm mái khung cho cụm chữ `MCARVEY LEYAH / 麦加维·莱雅` hiện ngay phía dưới (`33.00–34.20s`).

12. **Ca 12 — `WD` → `WAKE&DRUNK COFFEE BAR` | Cửa sổ biến nét: `37.80s – 38.45s`**
    - `36.15–36.90s` Nháy xanh nhánh phải `W` và trụ đứng `D`.
    - **`37.83–38.03s` (`0.20s` — Phân mảnh khe chéo tại chỗ):** Cả `W` và `D` tự tách khe chéo sắc ngay tại chỗ (tách trụ đứng `D` khỏi bụng cong `D`).
    - **`38.03–38.30s` (`0.27s` — Gộp nghiêng + Duỗi cung cong thành tam giác):** Nhánh phải `W` gộp trụ `D` đồng góc nghiêng `\`, đồng thời **bụng cong bán nguyệt của `D` duỗi phẳng hoàn toàn thành góc tam giác nhọn cực sắc** (cạnh trên ngang phẳng, cạnh phải chéo song song `W`).
    - `38.90–40.40s`: Thu lockup + hiện `WAKE&DRUNK / COFFEE BAR`.

---

## 4. HỆ III — Rút chữ lõi trung gian & Đan nét kiêm nhiệm (Video 3 — Ca 13: `AROFDIEM`, đo mức `0.10s`)

13. **Ca 13 — `AROFDIEM` (`RA` → Monogram `R/A` → `AROFDIEM`) | `0.00s – 4.80s` (60fps)**
    - `0.00–0.25s` Entry `RA` → `0.25–0.60s` Hold.
    - `0.60–0.80s`: `A` rút mờ nhanh (`0.15s`) nhường sân cho `R` dịch vào đúng tâm.
    - `0.80–1.15s` (**Rút chữ lõi**): Chân chéo `R` rút sạch lên vào bụng biến thành chữ lõi **`P`** Sans đậm → `1.15–1.40s` Hold ngắn (`0.25s`).
    - `1.40–1.80s` (`0.40s`): `P` Sans → **`P` Serif Calligraphy** (bụng rút hairline sắc, chân trụ kéo dài uốn vểnh nhọn sang trái, mở serif đỉnh).
    - `1.90–2.40s` (`0.50s`): Từ giữa thân `P`, vẽ thanh ngang mảnh sang trái (`2.10–2.30s`) rồi nở **vòng tròn hở (`o—`)** tại đầu mút trái (`2.30–2.40s`).
    - `2.50–3.00s` (`0.50s`): Vòm chữ `A` có móc đỉnh vẽ lướt 1 mạch xuyên qua thân `P` kéo dài xuống-phải thành **chân chéo nhọn của `R`** (1 nét duy nhất kiêm cả 2 chữ).
    - `3.25–3.50s` Thu lockup → `3.55–4.80s` Hiện `AROFDIEM`.

---

## 5. HỆ IV — Phương pháp Biến Hình Chữ Đơn (`形变法`, Video 4 — 6 ca, đo mức `0.167s`)

14. **Ca 14 — `e` → `Energy loop` (Công nghệ) | `2.80s – 7.50s`**
    - `3.63–4.30s`: Thanh ngang `e` xoay nghiêng kéo dài vào tâm thành **mũi tam giác nhọn**, thân `e` mở thành vòng `C` xoắn đặc.
    - `4.30–4.80s`: **Khoét khe xuyên tâm (Radial Slit Hollowing)** tách khối đặc thành ~30 nan tia mảnh xoay xoắn ốc.
    - `4.97–5.47s`: Đổ gradient cam-đỏ → tím → xanh navy → thu lockup + hiện `Energy loop`.

15. **Ca 15 — `H` → `HOST SYSTEMS` (Nhà thông minh) | `7.80s – 12.80s`**
    - `8.97–9.63s`: Hai trụ `H` phồng vững mở 4 chân serif ngang; **thanh ngang phẳng bẻ gập đỉnh lên thành mái nhà nhọn (`^`)**.
    - `9.97–10.97s`: Lần lượt hiện chấm tròn node ở đỉnh mái (`10.13s`) và trụ trái (`10.30s`), rồi **2 đường rãnh mạch trắng song song cắt xiên từ đỉnh mái xuống và dọc trụ trái** (`10.63–10.97s`).
    - `11.00–12.80s`: Tô gradient 2 tông công nghệ + thu lockup + hiện `HOST SYSTEMS`.

16. **Ca 16 — `M` → `EMOULI / 一暮里` (Trang sức) | `15.60s – 21.20s`**
    - `16.27–16.60s`: **Rút ruột đặc thành nét viền (Solid-to-Outline)** — lòng đen `M` mờ rút trắng dần còn khung viền mảnh đều → Hold `16.60–17.10s`.
    - `17.27–17.77s`: Vát cong 2 chân ngoài, nâng chữ V giữa bung thành **khung vương miện đối xứng 2 cánh**.
    - `17.93–18.43s`: Từ giao điểm V trung tâm, **vòng giọt nước mặt dây chuyền đá quý nở mượt xuống dưới** → thu lockup + hiện `EMOULI / 一暮里`.

17. **Ca 17 — `Q` → `QUIER IZITY MAITS` (Skincare) | `21.80s – 26.50s`**
    - `22.47–22.80s`: **Xoay ngược chiều kim đồng hồ ~90°** đưa đuôi `Q` từ dưới-phải lên trên-phải → Hold `22.80–23.13s`.
    - `23.30–23.80s`: Mở khe nhẹ đỉnh vòng `O`, đổi vòng `O` sang Serif thanh đậm; **đuôi nhô trên-phải vuốt thành chiếc lá mảnh**, đồng thời **cuống lá kéo dài uốn cong mềm vào trong lòng `O`** (tiếp tuyến G1 liên tục) → thu lockup + hiện `QUIER IZITY / MAITS`.

18. **Ca 18 — `G` → `GDO FITNESS` (Thể thao) | `27.20s – 32.50s`**
    - `28.37–28.87s`: Duỗi phẳng và bẻ góc sắc cạnh toàn bộ cung tròn `G` thành **khối lục giác nghiêng về trước** → Hold `28.53–29.20s`.
    - `29.37–30.20s`: **Nhân bản cục bộ (Partial Stroke Clone)** mảnh đuôi mũi tên bên phải của `G` trượt nối tiếp sang phải 2 nhịp (`29.37–29.53s` vạch 1 → `29.87–30.03s` vạch 2) thành cặp vạch tốc độ `>>` → thu lockup + hiện `GDO FITNESS / BHAIRO`.

19. **Ca 19 — `H` (v2) → `SHANGHUAJIAO / 上花轿` (Cưới hỏi) | `33.20s – 38.80s`**
    - `33.87–34.20s`: Uốn 2 trụ thẳng `H` thành **2 dải sóng chữ `S` song song** nối bằng thanh ngang → Hold `34.03–34.53s`.
    - `34.70–35.53s`: Vẽ bọc các dải **hoa văn mây cuộn màu vàng đồng** ôm quanh chữ `H` đen thành khối tròn đầy đặn.
    - **`35.87–36.20s` (Đảo ngược Chính–Phụ hình):** Chữ `H` đen ở giữa mờ chuyển sang **màu trắng hoàn toàn**, lập tức nổi bật thành **khoảng âm chữ `H`** giữa nền hoa văn vàng đồng → thu lockup + hiện `SHANGHUAJIAO / 上花轿`.

---

## 6. HỆ V — Đối xứng Nhân bản đôi (`对称复制法`, Video 5 — 6 ca, Đặc tả Toán học)

**Định luật bất biến:** `Morph 1 chữ thành module 100%` → `Hold tĩnh (0.35–0.85s)` → *(Pre-Rotate $\theta_{\text{pre}}$ nếu nghiêng)* → `Spawn Clone trùng khít` → `Rotation Z +180°` HOẶC `Mirror Flip Y 0→180°`. **Cấm vừa morph vừa xoay/lật; cấm yoyo.**

- **Công thức Rotation Z `+180°` (đảo ngược cả trên–dưới lẫn trái–phải):**
  $$P_{\text{clone}}(q) = C_{\text{pivot}} + R(+\pi \cdot q)(P_{\text{orig}} - C_{\text{pivot}}), \qquad C_{\text{pivot}} = \frac{A_{\text{orig}} + A_{\text{clone\_target}}}{2}$$
- **Công thức Mirror Flip Y `0° → 180°` (đối xứng trái–phải, GIỮ NGUYÊN chiều trên–dưới):**
  $$x_{\text{clone}}(q) = x_{\text{axis}} + \cos(\pi \cdot q)(x_{\text{orig}} - x_{\text{axis}}), \qquad y_{\text{clone}}(q) = y_{\text{orig}}$$

20. **Ca 20 — `P` → `POUPOUJES` (Trang sức):** Morph `P` bụng hở chân vát 45° (`0.90–1.25s`) → Hold `0.50s` → **Rotation Z `+180°` CW (`1.75–2.15s`, `0.40s`)** quanh $C_{\text{pivot}}$ lệch trái thân trụ `gap/2` → 2 thân song song cách nhau đúng `gap`, 2 chân vát ngược đầu.
21. **Ca 21 — `B` → `BOHEMIA` (Nội y):** Morph `B` **tách khe trắng dọc giữa trụ và 2 bụng** (`5.40–5.80s`) → Hold `0.75s` → **Mirror Flip Y `0→180°` (`6.55–6.80s`, `0.25s`)** quanh $x_{\text{axis}} = x_{\text{center\_stem}}$. **Bắt buộc chỉ lật phần 2 bụng cong** (ẩn/union trụ clone để chống đậm kép trụ giữa; **cấm dùng Rotation Z**).
22. **Ca 22 — `L1` → `LISTUDIO` (Nhiếp ảnh):** Morph `L` Serif **nghiêng italic ~14° có giọt tròn ở đuôi đáy** (`12.65–13.05s`) → Hold `0.35s` → **Rotation Z `+180°` CW (`13.40–13.80s`, `0.40s`)** quanh tâm khung chữ nhật nghiêng tạo khung ngắm đối xứng tâm.
23. **Ca 23 — `C` → `COSHECI` (Nước hoa):** `C` mảnh 2 mỏ nhọn → **Pha `Pre-Rotate` bắt buộc (`17.20–17.65s`, xoay nghiêng `θ_pre ≈ +25°` CW)** + Hold `0.25s` → **Rotation Z `+180°` CW (`17.90–18.25s`, `0.35s`)** lồng 2 cung thành hình `S`/vô cực (thiếu `Pre-Rotate` sẽ sai thành chữ `O` ngang!).
24. **Ca 24 — `J` → `JINGMEIQI` (Làm đẹp):** Morph `J` có **gai nhọn nhỏ giữa lưng thân + giọt tròn đầu móc trái** (`22.10–22.50s`) → Hold `0.85s` → **Mirror Flip Y `0→180°` (`23.35–23.60s`, `0.25s`)** quanh $x_{\text{axis}} = x_{\text{right\_stem}} + \text{gap}/2$ (2 trụ song song có khe `gap`, 2 giọt tròn hướng lên trên; **cấm dùng Rotation Z**).
25. **Ca 25 — `L2` → `LUCKY LIFE` (Túi xách nữ):** Morph `L` thành **trụ đứng vát nhọn 2 đầu + cánh cung lưỡi liềm cong vút bên phải** (`27.05–27.50s`) → Hold `0.85s` → **Rotation Z `+180°` CW (`28.35–28.85s`, `0.50s`)** quanh trung điểm 2 trụ song song tạo khóa tròn 2 trụ so le + 2 cánh lưỡi liềm.

---

## 7. HỆ VI — Nhân bản & Xoay Đa Bậc (`复制与旋转`, Video 6 — 6 ca, Đo chính xác pixel & `0.067s`)

**Định luật đo được từ OpenCV trên Video 6 (`720×890`, `30fps`, tâm quay chuẩn $C_{\text{pivot}} = (359.5, 483.0)$):**
- **Mọi ca đều có pha `Pre-Place to Orbit` (`0.26–0.34s`):** Đẩy module đơn từ tâm màn hình ra vị trí quỹ đạo cách tâm đúng bán kính $R$ (tỷ lệ $R/D \in [0.17, 0.35]$ so với đường kính logo cuối $D$).
- **Hằng số nhịp đo thực nghiệm:**
  - Mỗi nhịp xoay nối đuôi **`+90°` ($k=4$)** mất đúng **`0.33s`** (`10 frames @ 30fps` = `20 frames @ 60fps`).
  - Mỗi nhịp xoay nối đuôi **`+120°` ($k=3$)** mất **`0.40–0.47s`**.
  - Mỗi nhịp **Binary Doubling (`1→2→4→8`, $k=8$)** mất đúng **`0.40s`** (`12 frames @ 30fps` = `24 frames @ 60fps`).
  - Thu Lockup cuối luôn scale về **`~50%`** (`0.50–0.51×`) trong **`0.40s`**.

26. **Ca 26 — `S` → `SOER OAFY` (Yoga, $k=4$, $D = 455\text{px}$)**
    - `1.53–1.87s` (`0.34s`): Morph `S` tại tâm thành cánh `S` có mũi tam giác nhọn (`167×254 → 223×231`).
    - `2.40–2.67s` (`0.27s`): **Pre-Place** xoay ngang + đẩy lên trên-trái `(341.5, 369.0)` ($\vec{r}_0 = (-18, -114)\text{px}$, $R \approx 0.254 D$).
    - **Chained Sequential `+90°` CW (3 nhịp × `0.33s`):** `2.73–3.00s` (`+90°`) → `3.07–3.33s` (`+180°`) → `3.40–3.67s` (`+270°`) → 4 mũi tam giác chụm tâm tạo ngôi sao 4 cánh âm–dương.
    - `3.87–4.27s` Thu Lockup (`454px → 230px`, `50.6%`).

27. **Ca 27 — `X` → `XLERTOET` (Sinh học, $k=3$, $D \approx 445\text{px}$)**
    - `6.73–7.27s` (`0.54s`): Mờ `X` gốc + **Draw-On vẽ mới** module 3 nhánh móc cong (`347×278`) tại tâm.
    - `7.93–8.27s` (`0.34s`): **Pre-Place** đẩy lên `(349.5, 408.5)` ($\vec{r}_0 = (-10, -74.5)\text{px}$, $R \approx 0.168 D$).
    - **Chained Sequential `+120°` CW (2 nhịp × `0.40–0.47s`):** `8.40–8.80s` (`+120°`) → `8.93–9.33s` (`+240°`) tạo triquetra 3 cánh đan khóa khít.
    - `9.40–9.67s` Thu Lockup.

28. **Ca 28 — `P2` → `POTNMLAE` (Làm đẹp, $k=4$, $D = 458\text{px}$)**
    - `15.07–15.33s` (`0.26s`): Morph `P` Sans → `P` Serif mềm tại tâm.
    - `15.73–16.00s` (`0.27s`): **Pre-Place** dịch xuống góc **dưới-phải** `(445.0, 597.5)` ($\vec{r}_0 = (+85.5, +114.5)\text{px}$, $R \approx 0.312 D$).
    - **Chained Sequential `+90°` CW (3 nhịp × `0.33s`):** `16.07–16.33s` (dưới-trái) → `16.40–16.67s` (trên-trái) → `16.73–17.00s` (trên-phải).
    - `17.20–17.60s` Thu Lockup (`458px → 234px`, `51.1%`).

29. **Ca 29 — `A` → `AIETC LATY` (Đồng hồ, $k=8$, $D = 427\text{px}$ — Thuật toán Binary Doubling!)**
    - `20.17–20.50s`: Morph `A` thành cánh nhỏ (`118×119`).
    - `21.47–21.73s` (`0.26s`): **Pre-Place** hạ thẳng xuống **đáy vòng tròn** `(357.0, 630.5)` ($\vec{r}_0 = (-2.5, +147.5)\text{px}$, $R \approx 0.345 D$).
    - **Binary Doubling Fan-Out `1 → 2 → 4 → 8` (3 nhịp × `0.40s`, kiểm chứng diện tích mực tăng đúng `2× → 4× → 8×`!):**
      - Nhịp 1 (`1→2`, `+180°`): `21.93–22.33s` (diện tích `4,463 → 8,862`).
      - Nhịp 2 (`2→4`, `+90°` đồng thời): `22.40–22.80s` (diện tích `8,862 → 17,585`).
      - Nhịp 3 (`4→8`, `+45°` đồng thời): `22.93–23.33s` (diện tích `17,585 → 34,944`).

30. **Ca 30 — `B2` → `BOET YODI` (Trang sức, $k=4$, $D = 445\text{px}$ + Center Star Accent)**
    - `26.93–27.47s` (`0.54s`): Mờ `B` gốc + **Draw-On** cánh hoa `B` (`136×222`) tại tâm.
    - `28.07–28.33s` (`0.26s`): **Pre-Place** dịch ngang sang **cạnh trái** `(205.0, 483.0)` ($\vec{r}_0 = (-154.5, 0)\text{px}$, $R \approx 0.347 D$).
    - **Chained Sequential `+90°` CW (3 nhịp × `0.33s`):** `28.40–28.67s` (trên) → `28.73–29.00s` (phải) → `29.07–29.33s` (dưới).
    - **`29.60–29.85s` (Center Accent sau cùng):** Giữ Hold tĩnh `0.27s` sau khi đủ 4 cánh, rồi mới **nở ngôi sao 4 cánh lấp lánh tại chính tâm `(359.5, 483.0)`** (diện tích `48,095 → 52,670`).

31. **Ca 31 — `W` → `WAHY UYOD` (Túi xách, $k=4$, $D = 427\text{px}$)**
    - `34.07–34.60s` (`0.53s`): Mờ `W` gốc + **Draw-On** cánh `W` thắt nơ (`427×135`) tại tâm.
    - `35.53–35.80s` (`0.27s`): **Pre-Place** đẩy thẳng lên **cạnh trên** `(359.5, 373.0)` ($\vec{r}_0 = (0, -110.0)\text{px}$, $R \approx 0.258 D$).
    - **Chained Sequential `+90°` CW (3 nhịp × `0.33s`):** `35.87–36.13s` (phải) → `36.20–36.47s` (dưới) → `36.53–36.80s` (trái).
    - `37.07–37.47s` Thu Lockup (`427px → 214px`, `50.1%`).

---

## 8. Quy tắc nâng cấp repo & Lệnh giao việc Copy–Paste thẳng cho Codex

### Cấu trúc file Codex phải cập nhật trong `nguyenlinh081504-star/mycky-logo-motion`:
1. `skills/mycky-logo-motion/references/formulas.json`: Giữ nguyên `F01–F42`; mở rộng thêm các công thức mới bao phủ đủ 6 hệ / 31 ca trên (mỗi entry giữ đúng schema hiện có của repo: `id`, `name`, `features`, `evidence` với PTS thực tế Codex tự đo, `requirements`, `implementation`, `avoid`, `acceptance`, `requires_repeated_module`, `lesson_family`, `lesson_guide`, `learning_resources`).
2. `skills/mycky-logo-motion/references/ideation-playbook.md`: Đóng gói **10 cơ chế biến nét thường → cách điệu**, **đặc tả toán học Hệ V–VI**, **5 cặp chữ trùng đối chiếu** (`ML`, `AR/RA`, `H`, `L`, `P/B`), **Cây Quyết Định 4 luồng** (đếm bậc lặp $k$ trước → chữ đơn không lặp → 2–3 chữ ghép → chuẩn trình bày 3–5 phương án khác cơ chế để user chốt).
3. `skills/mycky-logo-motion/SKILL.md`, `references/production-casebook.md`, `README.md`: Trỏ thẳng tới `ideation-playbook.md` ngay đầu `SKILL.md`, cập nhật bảng công thức Mục 5 và ghi trọn bộ 31 ca vào `production-casebook.md`.
4. `skills/mycky-logo-motion/scripts/self_test.py`: Bổ sung unit test kiểm tra tính hợp lệ của toàn bộ `formulas.json`, liên kết `ideation-playbook.md`, và **unit test toán học kiểm chứng `C_pivot` cho Rotation Z `+180°`, Flip Y `0→180°` tại $q=0.5$, và Radial $k=3,4,8$**.

### Lệnh giao việc Copy–Paste cho Codex:
Đặt file `CODEX_STUDY_AND_UPGRADE_BRIEF.md` này cùng **cả 6 file `.mp4` gốc** vào 1 thư mục (ví dụ `D:/study/mycky-upgrade/`), mở Codex tại thư mục repo `mycky-logo-motion` và dán nguyên đoạn lệnh sau:

```text
Đọc kỹ toàn bộ file `CODEX_STUDY_AND_UPGRADE_BRIEF.md` (31 ca / 6 video) và dùng các script sẵn có trong repo `mycky-logo-motion` (`scripts/timeline_evidence.py`, `scripts/logo_lab.py`) để TỰ đo lại chính xác PTS, soi frame 15–30fps và kiểm chứng toàn bộ toán học biến hình của cả 6 video mẫu trong thư mục `D:/study/mycky-upgrade/`:
- Video 1 (Hệ I — Tổ hợp Giao cắt, 6 ca): ML, DQ, SJ, QX, CJ, CR
- Video 2 (Hệ II — Lệch vị & Lược nét, 6 ca): TR, SX, AR, SG, ML2, WD
- Video 3 (Hệ III — Rút chữ lõi & Đan nét kiêm nhiệm, 1 ca): AROFDIEM
- Video 4 (Hệ IV — Biến hình chữ đơn, 6 ca): e, H (HOST), M (EMOULI), Q (QUIER), G (GDO), H (SHANGHUAJIAO)
- Video 5 (Hệ V — Đối xứng Nhân bản đôi, 6 ca): P (POUPOUJES), B (BOHEMIA), L (LISTUDIO), C (COSHECI), J (JINGMEIQI), L (LUCKY LIFE)
- Video 6 (Hệ VI — Nhân bản & Xoay Đa Bậc k=3,4,8, 6 ca): S (SOER OAFY), X (XLERTOET), P (POTNMLAE), A (AIETC LATY), B (BOET YODI), W (WAHY UYOD)

Sau khi tự kiểm chứng bằng frame thực tế, hãy nâng cấp trực tiếp repo `nguyenlinh081504-star/mycky-logo-motion`:
1. Mở rộng `skills/mycky-logo-motion/references/formulas.json` (giữ nguyên F01–F42) bổ sung đầy đủ công thức mới cho trọn bộ 31 ca / 6 hệ với mốc PTS thực tế bạn tự đo; khóa rõ toán học cho Hệ V (Rotation Z +180° vs Mirror Flip Y 0→180°, C_pivot, chống đậm kép trục giữa, Pre-Rotate) và Hệ VI (Pre-Place quỹ đạo bán kính R, Chained Sequential +Δθ cho k=3,4 với nhịp 0.33s/0.40s vs Binary Doubling 1→2→4→8 cho k=8, Draw-On module mới, Center Accent sau cùng).
2. Tạo `skills/mycky-logo-motion/references/ideation-playbook.md` đóng gói trọn vẹn 10 cơ chế biến nét, đặc tả toán học Hệ V–VI, Cây Quyết Định 4 luồng, đối chiếu 5 cặp chữ trùng (`ML`, `AR/RA`, `H`, `L`, `P/B`) và chuẩn trình bày 3–5 phương án để về sau mỗi khi tôi chỉ vứt vào (chữ thường + logo cách điệu mới), bạn tự suy nghĩ và đề xuất chính xác nhất với đúng cấu trúc logo đó.
3. Cập nhật `SKILL.md`, `references/production-casebook.md` (đủ 31 ca) và `README.md`.
4. Thêm unit test kiểm tra catalog mở rộng, `ideation-playbook.md` và phép tính toán học (C_pivot, Rotation Z +180°, Flip Y 0→180°, Radial k=3,4,8) trong `scripts/self_test.py`, rồi chạy pass 100% toàn bộ test (`self_test.py`, `test_timeline_evidence.py`, `test_precision_raster.py`, `test-precision-motion.cjs`).
5. Kiểm tra `git status` đảm bảo KHÔNG commit file `.mp4` hay ảnh/logo gốc lên repo công khai, sau đó tạo commit sạch và `git push` thẳng lên GitHub.
```