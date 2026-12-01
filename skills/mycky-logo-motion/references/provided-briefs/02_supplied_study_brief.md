# Bản Phân Tích Kỹ Thuật Chuyên Sâu (13 Ca / 3 Video) & Lệnh Giao Codex Nâng Cấp Skill `mycky-logo-motion`

> **Trọng tâm của bản phân tích này:** Mổ xẻ chi tiết ở mức **`0.067s – 0.10s/frame`** đúng **đoạn biến hình từ nét chữ thường sang nét cách điệu kết hợp với nhau** của trọn bộ **13 ca** (3 video mẫu), để **Codex trên máy bạn** nắm đúng bản chất hình học – thứ tự tách/gộp/lược/mọc nét, tự đo lại PTS gốc trên 3 file `.mp4`, đóng gói thành nâng cấp cho kho GitHub [nguyenlinh081504-star/mycky-logo-motion](https://www.google.com/search?q=https://github.com/nguyenlinh081504-star/mycky-logo-motion) và tự suy nghĩ cách biến hình phù hợp khi bạn thả bất kỳ logo mới nào vào.
> **Nguyên tắc kho công khai:** Tuyệt đối **không** commit 3 file `.mp4` gốc, frame ảnh cắt hay logo khách hàng lên repo GitHub công khai; chỉ commit tài liệu phân tích, `formulas.json`, `ideation-playbook.md`, `production-casebook.md`, `SKILL.md`, `README.md` và unit test.

---

## 1. Tài sản đầu vào (3 video mẫu đặt chung thư mục cho Codex)

| STT | File mẫu gốc | Thông số `ffprobe` | Hệ phương pháp & số ca |
|---|---|---|---|
| 1 | `1796147358302_208552470073377573_443732730724764649.mp4` | `720×864`, `30fps`, `43.633s`, `1306 frames`, H.264 | **Hệ I — Tổ hợp Giao cắt (`交叉组合法`)**: 6 ca (`ML`, `DQ`, `SJ`, `QX`, `CJ`, `CR`) |
| 2 | `1796148618637_208552470073377573_443732730724764649.mp4` | `720×874`, `30fps`, `49.667s`, `1486 frames`, H.264 | **Hệ II — Lệch vị & Lược nét (`错位删减法`)**: 6 ca (`TR`, `SX`, `AR`, `SG`, `ML2`, `WD`) |
| 3 | `AROFDIEM_FINAL_4_8S_1080x1920_60FPS.mp4` | `1080×1920`, `60fps`, `4.80s`, H.264 | **Hệ III — Rút chữ lõi & Đan nét kiêm nhiệm**: 1 ca (`AROFDIEM`: `RA → R → P → o— → R/A`) |

---

## 2. TRỌNG TÂM: 5 Cơ Chế Biến Nét Thường → Nét Cách Điệu Kết Hợp Với Nhau

Đây là **xương sống kỹ thuật** quyết định chuyển động có "ra chất cao cấp" hay bị "biến hình gượng gạo". Khi soi ở `15fps` (`0.067s/frame`), 13 ca mẫu chia thành đúng **5 kiểu chuyển đổi hình học** rất rõ rệt:

| Cơ chế | Bản chất đoạn biến nét thường → cách điệu kết hợp | Đại diện mẫu | Khi nào Codex nên chọn |
|---|---|---|---|
| **Kiểu 1 — Đặt Sans xong mới Morph (Tách 2 pha rõ)** | Giữ nguyên 2 chữ Sans dày trượt chồng khớp nhau (`0.25–0.40s`) → **dừng tĩnh Hold (`0.30–0.80s`)** → mới đồng loạt đổi chất liệu Sans → Serif / mở khe stencil / phồng giọt nước (`0.30–0.60s`). | `ML`, `DQ`, `SJ`, `QX`, `CJ`, `CR` (Hệ I) | Khi phép lồng ghép 2 chữ có bố cục rõ ngay từ bản Sans; cần người xem thấy "chồng khớp trước, lột xác sau". |
| **Kiểu 2 — Vừa Trượt Chập Vừa Morph + Lược Nét Ngay Sau Khi Chập** | 2 chữ **vừa tiến sát gộp nét chung vừa đồng thời đổi sang Serif/nét nhọn** (`~0.35–0.45s`). Ngay khoảnh khắc 2 nét chung chập khít làm 1, lập tức chạy **nhịp lược nét/cắt khuyết (`0.25–0.45s`)** để tạo khoảng thở tối giản. | `TR`, `SX`, `SG`, `ML2` (Hệ II) | Khi 2 chữ có chung 1 trục/cung rất rõ và logo đích mang phong cách tối giản, khuyết nét hoặc xẻ khe sắc. |
| **Kiểu 3 — Tách Nét Thừa Biến Mất → Gộp Thân Nghiêng → Mọc Nét Mảnh Thay Thế** | Trước khi gộp, chữ 1 **tự tách rời nét thừa** (thu ngắn tan biến), chỉ giữ nét chung trượt chập kéo nghiêng thân chữ 2; sau khi thân chung ổn định mới **vẽ mọc 1 nét mảnh hairline mới** hoàn thiện chữ 1. | `AR` (`AEON RCO`) | Khi logo đích thay hẳn 1 nét thẳng thô của chữ thường bằng đường cong mảnh thanh lịch (trang sức, mỹ phẩm). |
| **Kiểu 4 — Phân Mảnh Khe Chéo Tại Chỗ → Duỗi Cong Thành Góc Sắc** | Cả 2 chữ **tự tách khe vát chéo ngay tại chỗ** → trong lúc trượt sát gộp nét chung thì **duỗi phẳng bụng cong thành cạnh tam giác/góc nhọn** đồng góc nghiêng với chữ còn lại. | `WD` (`WAKE&DRUNK`) | Khi chữ thường có chữ cong (`D`, `C`, `O`, `S`) nhưng logo đích là hình học góc cạnh, vát chéo mạnh (bar, tech, sport). |
| **Kiểu 5 — Rút Chữ Lõi Trung Gian → Cách Điệu Chữ Lõi → Mọc Chi Tiết → Vẽ Đan Kiêm Nhiệm** | Không ép 2 chữ morph cùng lúc: chữ phụ nhường sân → chữ chính **rút nét dư về chữ lõi sạch nhất** (`R→P`) → đổi chất liệu chữ lõi → mọc chi tiết trang sức (`o—`) → **vẽ 1 nét liên tục xuyên thân kiêm cả 2 chữ** (`A/R`). | `AROFDIEM` (`RA`) | Khi monogram đích đan nhiều lớp phức tạp; nếu morph cả 2 chữ cùng lúc sẽ rối giao điểm và bệt đen. |

---

## 3. Mổ xẻ chi tiết `0.067s/frame` đoạn Biến Nét + Kết Hợp của Hệ II (`错位删减法`, 6 ca)

> *Lưu ý:* Video 2 dùng thêm pha **nháy màu xanh dương trên 2 nét chung (`共同笔画`, ~0.75s)** trước khi biến hình để giải thích trực quan. Dưới đây là diễn biến **chính xác từng nhịp chuyển từ nét thường → nét cách điệu kết hợp** ngay sau khi màu xanh tắt về đen.

### Ca 1 (Hệ II) — `TR` → `TRUE-N` | Cửa sổ biến nét: `4.90s – 6.05s`
- **Giai đoạn A — Vừa trượt chập trụ vừa đổi Serif (`4.97s → 5.30s`, `0.33s`):**
  - `4.97s–5.10s`: `T` dịch phải, `R` dịch trái tiến sát nhau; đồng thời thanh ngang `T` bắt đầu hạ thấp hơn đỉnh `R`, đầu trái thanh ngang rủ nhọn xuống, còn bụng `R` mở rộng và chân chéo `R` bắt đầu uốn cong có mũi vểnh.
  - `5.23s`: Hai trụ đứng `T` và `R` chỉ còn cách nhau 1 khe mỏng như sợi tóc.
  - `5.30s`: **Hai trụ đứng chập khít hoàn toàn thành 1 trụ đứng Serif duy nhất** (đáy trụ nở chân serif cân 2 bên, thanh ngang `T` gắn ở khoảng 1/4 trên bên trái thân trụ).
- **Giai đoạn B — Cắt khuyết khe cổ (`5.43s → 5.70s`, `0.27s`):**
  - Sau khi trụ chung đã đứng yên hoàn chỉnh, **một vết cắt trắng ngang chạy dứt khoát từ trái sang phải ngay phía trên chỗ thanh ngang `T` nối vào thân** (`5.50s` khứa nửa thân → `5.63s` cắt đứt hoàn toàn tạo khe trắng hình chữ nhật sắc nét, tách đầu trên `R` khỏi thân `T`).
- **Hoàn thiện lockup (`6.25s–7.50s`):** Thu nhỏ cụm `TR` và đặt wordmark `TRUE-N` **lọt gọn vào hốc trống góc dưới-phải** ngay dưới chân chéo `R`.

### Ca 2 (Hệ II) — `SX` → `SEADR XUED Skin Care` | Cửa sổ biến nét: `10.90s – 11.75s`
- **Giai đoạn A — Vừa trượt gộp vừa vuốt nhọn Serif (`10.92s → 11.18s`, `0.26s`):**
  - `S` và `X` tiến sát giao nhau tại đúng cặp nét chung (cung dưới-phải của `S` và nhánh chéo dưới-trái của `X`).
  - Đồng thời, 2 đầu mút `S` rút mảnh thành góc serif nhọn hairline, nhánh chéo chính `\` của `X` dày lên và vát nhọn đỉnh như mũi giáo, còn nhánh trên-phải `/` của `X` mảnh đi và xòe serif ngang.
- **Giai đoạn B — Lược bỏ nhánh chéo thừa (`11.18s → 11.38s`, `0.20s`):**
  - **Cú chuyển đắt giá:** Khi lưng cong dưới của `S` áp sát vào giao điểm tâm `X`, **toàn bộ nhánh chéo dưới-trái thừa của `X` rút ngắn dần và biến mất hoàn toàn**, để chính đường cong `S` đóng vai trò vế dưới-trái cho `X` — giữ lại một **khe trắng cong cực mảnh** tách biệt rõ giữa lưng `S` và thân chéo `\` của `X`.
- **Hoàn thiện lockup (`12.15s–13.50s`):** Thu nhỏ icon và hiện `SEADR XUED / Skin Care` căn giữa.

### Ca 3 (Hệ II) — `AR` → `AEON RCO` (Trang sức) | Cửa sổ biến nét: `19.15s – 20.30s`
- **Giai đoạn A — Tách rời & loại bỏ nét thẳng thô của `A` (`19.18s → 19.52s`, `0.34s`):**
  - `19.18s–19.32s`: Chữ `A` **tự tách làm 2 phần rõ rệt**: chân chéo phải `\` tách ra để tiến sang phải gộp với `R`, còn **chân trái `/` và thanh ngang `-` của `A` đứng tách bên trái rồi thu ngắn dần từ hai đầu và tan biến hoàn toàn** (`19.38s` còn 2 mẩu nhỏ → `19.52s` sạch hẳn).
- **Giai đoạn B — Chập thân nghiêng & chuyển Serif (`19.32s → 19.65s`, `0.33s`):**
  - Song song với lúc chân trái `A` biến mất, chân phải `\` của `A` trượt sang phải **chập khít vào trụ đứng `R`**, kéo nghiêng trụ `R` theo đúng độ dốc `\` của `A`, đồng thời chuyển bụng và chân chéo `R` sang Serif thanh đậm sang trọng.
  - Giữ hold ngắn (`19.65s → 19.85s`) khi chỉ còn chữ `R` nghiêng thanh lịch.
- **Giai đoạn C — Vẽ mọc cung mảnh hairline tái tạo chữ `A` (`19.85s → 20.25s`, `0.40s`):**
  - Từ chính giữa thân nghiêng `A/R`, **một đường cung mảnh hairline nhú ra (`19.92s`) uốn cong mềm xuống phía dưới-trái chạm đất (`20.05s`) rồi mở chân serif ngang mảnh đáy trái (`20.18s`)**, hoàn thiện chữ `A` theo phong cách trang sức cao cấp!
- **Hoàn thiện lockup (`20.65s–22.25s`):** Thu nhỏ icon và hiện `AEON RCO`.

### Ca 4 (Hệ II) — `SG` → `SLIR GOEIK` | Cửa sổ biến nét: `25.45s – 26.20s`
- **Giai đoạn A — Dịch lệch tầng đồng thời đổi chất liệu sóng (`25.48s → 25.80s`, `0.32s`):**
  - `G` trượt dịch lên trên-trái, `S` trượt dịch xuống dưới-phải tạo thế **xếp tầng chéo dọc**.
  - Cùng lúc dịch chuyển, cả 2 chữ biến đổi độ dày cực mạnh: 2 dải thân chéo giữa của `S` và `G` phồng dày thành 2 dải sóng sắc đầu, trong khi vòm đỉnh `G` và vòm đáy `S` rút mỏng thành nét hairline cong bay bổng.
- **Giai đoạn B — Lược cắt đầu nét trong giao điểm (`25.80s → 26.05s`, `0.25s`):**
  - Đầu trên-trái của `S` và phần lưng cong dưới của `G` tự lược ngắn dứt khoát tại vùng giao nhau, mở ra **khe trắng hình chữ S mềm mại chạy xuyên giữa 2 dải sóng đậm song song**, tạo hiệu ứng chiều sâu phân lớp (`层次感`).
- **Hoàn thiện lockup (`27.15s–28.20s`):** Thu nhỏ icon và hiện `SLIR GOEIK`.

### Ca 5 (Hệ II) — `ML` (v2) → `MCARVEY LEYAH` | Cửa sổ biến nét: `31.80s – 32.95s`
- **Giai đoạn A — Vừa chập trụ giữa vừa chuyển Serif (`31.85s → 32.12s`, `0.27s`):**
  - `M` và `L` trượt sát vào nhau đồng thời chuyển từ Sans sang Serif thanh đậm; ở `32.05s` hai trụ đứng giữa chỉ còn khe hở mảnh 1px rồi **chập khít làm 1 trụ đứng cao thanh mảnh** ở `32.12s`.
- **Giai đoạn B — Rút xóa nửa trên trụ trái `M` (`32.05s → 32.25s`, `0.20s`):**
  - Ngay khi trụ giữa vừa chập xong, **trụ đứng bên trái của `M` bị rút xóa nhanh từ trên xuống dưới**, chỉ giữ lại đúng 1 mẩu góc chân serif nhọn cực gọn ở đáy trái (giữ lại 1 điểm neo thị giác đủ để não vẫn đọc ra chữ `M`!).
- **Giai đoạn C — Kéo đường kẻ ngang hairline đóng khung (`32.45s → 32.92s`, `0.47s`):**
  - Từ mẩu chân serif trái dưới của `M`, **một đường kẻ ngang mảnh hairline bắn kéo dài sang bên trái**, tạo thành đường mái đóng khung để cụm chữ `MCARVEY LEYAH / 麦加维·莱雅` hiện ra ngay phía dưới (`33.00s–34.20s`).

### Ca 6 (Hệ II) — `WD` → `WAKE&DRUNK COFFEE BAR` | Cửa sổ biến nét: `37.80s – 38.45s`
- **Giai đoạn A — Phân mảnh khe vát chéo ngay tại chỗ (`37.83s → 38.03s`, `0.20s`):**
  - Chữ `W` tự tách khe chéo sắc giữa các chân; chữ `D` tự tách rời trụ đứng khỏi bụng cong bằng khe chéo.
- **Giai đoạn B — Trượt gộp + Duỗi cong thành góc tam giác sắc (`38.03s → 38.30s`, `0.27s`):**
  - Hai chữ trượt áp sát nhau: nhánh phải `W` và trụ đứng `D` hợp nhất và nghiêng đồng bộ theo góc chéo `\`.
  - **Cú biến hình hình học:** Bụng cong hình bán nguyệt của `D` **duỗi phẳng hoàn toàn thành góc tam giác vát nhọn** (cạnh trên nằm ngang phẳng, cạnh phải chéo song song với góc nghiêng của `W`), khóa lại thành 3 khối hình học sắc cạnh đậm chất coffee bar/industrial.
- **Hoàn thiện lockup (`38.90s–40.40s`):** Thu nhỏ icon và hiện `WAKE&DRUNK / COFFEE BAR`.

---

## 4. Mổ xẻ chi tiết `0.10s/frame` đoạn Biến Nét + Kết Hợp của Hệ I (`交叉组合法`, 6 ca) & Hệ III (`AROFDIEM`)

> **Điểm khác biệt cốt lõi với Hệ II:** Ở Hệ I, 2 chữ **chồng khớp xong hoàn toàn ở dạng Sans dày + dừng Hold (`0.30–0.80s`)** rồi mới bắt đầu bước biến chất liệu sang nét cách điệu.

| Ca | Đặt chữ Sans + Hold | Chi tiết đoạn biến từ nét thường → nét cách điệu kết hợp | Điểm QA bắt buộc soi `0.25x` |
|---|---|---|---|
| **7. `ML` (`MULANJIAJU`)** | `1.30–1.70s` `L` chồng khít trụ phải `M` → Hold `1.70–2.00s` | `2.00–2.45s` đổi Serif Didone (trụ trái mảnh trên nở chân cong, vế trái V dày vát nhọn, vế phải V và đáy `L` rút hairline) → **`2.50–2.80s` tiểu pha riêng: xẻ khe trắng dọc chạy từ đỉnh xuống đáy ngay giữa trục chung `M/L`** tách thành 2 vách song song. | Không xẻ khe khi chữ còn đang trượt; 2 vách trụ song song tuyệt đối. |
| **8. `DQ` (`DURGE`)** | `6.30–6.60s` `D` xuống-phải, `q` (`P` lật ngang) lên-trái tạo thế 2 tầng → Hold `6.60–7.40s` | `7.40–7.80s` đổi Serif tương phản cao (2 bụng nén mảnh ở cổ nối thân, phồng ở lưng ngoài) + **mở khe cắt trắng stencil sắc nét** tại điểm bụng dưới `q` cắt ngang thân `D` và cổ bụng `D` để khóa lớp over/under. | Cả 2 khoang âm không sập; khe cắt là path thật, không vệt trắng giả. |
| **9. `SJ` (`ZIMA BLUE`)** | `14.10–14.40s` chồng đồng trục dọc, móc `J` ôm thấp dưới đáy `S` → Hold `14.40–14.90s` | `14.90–15.20s` (`0.30s` rất gọn) thu mảnh sang thư pháp bay bổng: thân chéo `S` giữ dày làm xương sống, móc `J` vươn thành vòng chữ `U` mảnh **ôm trọn và đan xuyên qua đáy `S`**, đỉnh `J` loe serif loa kèn sắc, mở khe trắng tách lớp ở giao điểm. | 2 vòng đáy đồng tâm giữ khoảng cách khe đều, không gãy eo `S`. |
| **10. `QX` (`QIAO XIANG`)** | `19.20–19.45s` chồng đồng tâm tuyệt đối → Hold `19.45–20.20s` | `20.20–20.60s` 2 đỉnh `X` xòe serif ngang phẳng kiểu vương miện; nét chéo `\` giữ dày đan qua vòng `Q` (có khe trắng tách lớp), nét `/` rút hairline; đuôi `Q` uốn thành **nét sóng mềm vểnh phải**. | 4 khoang nhỏ trong lòng `Q` sắc biên, không bệt đen ở tâm giao `X`. |
| **11. `CJ` (`XJJIE BEAUTY`)** | `24.80–25.10s` `C` lên-trái, `J` xuống-phải ôm đáy `C` → Hold `25.10–25.60s` | `25.60–26.20s` (`0.60s` chậm mượt hợp ngành thẩm mỹ) lưng trái `C` giữ dày; **2 đầu mút của `C` (trên-phải và dưới-giữa) kéo cổ mảnh rồi phồng tròn thành 2 đầu giọt nước đối ứng**; trụ `J` mảnh mọc serif ngang ngay dưới giọt nước trên. | Cổ nối vào bầu giọt nước đạt tiếp tuyến mượt G1, không gãy góc. |
| **12. `CR` (`CARINO`)** | `30.10–30.35s` `C` trượt phải ôm xuyên thân đứng `R` → Hold `30.35–31.00s` | `31.00–31.40s` toàn cụm **nghiêng nhẹ kiểu italic thời trang Ý** + đổi Serif tương phản cao + mở **khe cắt stencil sắc** nơi thân `R` cắt cung trên/dưới `C` và 1 khe nhỏ ở góc nối chân chéo `R`. | Độ nghiêng đồng bộ cả 2 chữ; khe cắt không biến mất khi thu nhỏ lockup. |
| **13. `AROFDIEM` (`RA`)** | `0.60–0.80s` `A` rút mờ nhường sân → `0.80–1.15s` chân chéo `R` rút sạch vào bụng thành chữ lõi `P` → Hold `1.15–1.40s` | `1.40–1.80s` `P` Sans → `P` Calligraphy (bụng hairline, chân trụ kéo vểnh nhọn sang trái) → `1.90–2.40s` từ giữa thân `P` mọc thanh ngang mảnh + **vòng tròn hở `o—`** sang trái → `2.50–3.00s` vòm `A` móc đỉnh vẽ lướt 1 mạch xuyên thân `P` kéo dài thành **chân chéo nhọn `R`** (1 nét kiêm 2 chữ). | Trạng thái `P` trung gian sạch 100%; giao điểm vòm `A` xuyên thân `P` không phình đen. |

---

## 5. Bài học đối chiếu cặp chữ trùng nhau (Chống Codex làm máy móc)

| Cặp chữ | Khi logo đích đặc khít / giao cắt | Khi logo đích tối giản lược nét / đan đa tầng |
|---|---|---|
| **`ML`** | `MULANJIAJU` (**Kiểu 1**): Chồng trụ giữa → Hold → đổi Serif → **xẻ khe trắng dọc** tách đôi trụ giữa. | `MCARVEY LEYAH` (**Kiểu 2**): Vừa chập trụ vừa đổi Serif → **rút xóa nửa trên trụ trái `M`** → kéo thanh ngang hairline sang trái đóng khung chữ. |
| **`AR` / `RA`** | `AEON RCO` (**Kiểu 3**): Tách & xóa chân trái thẳng của `A` → gộp chân phải `A` kéo nghiêng thân `R` → **mọc cung mảnh hairline** nối vào eo `R`. | `AROFDIEM` (**Kiểu 5**): `A` nhường sân → `R` rút chân thành chữ lõi `P` → `P` Calligraphy + `o—` → **vẽ 1 nét vòm `A` xuyên thân `P` kiêm chân `R`**. |

---

## 6. Bộ Quy Tắc Tư Duy Cho Codex (`references/ideation-playbook.md`)

Sau khi nâng cấp xong, mỗi lần bạn chỉ vứt vào `(chữ thường + logo cách điệu mới)`, Codex phải tự hỏi đúng **10 câu chẩn đoán đoạn biến nét + kết hợp**:
1. Chữ thường và logo đích có thể ghép xong ở dạng Sans rồi mới đổi chất liệu (**Kiểu 1**), hay nên vừa chập nét chung vừa đổi chất liệu rồi lược nét (**Kiểu 2**)?
2. Hai chữ có trục/cung chung nào nên dùng để gộp làm 1? Có nên thêm nhịp nháy màu nét chung (nếu làm video giải thích/showcase) không?
3. Có trụ chung nào cần **tách tiểu pha xẻ khe dọc** (`ML` v1) hay **cắt khuyết khe cổ** (`TR`) không?
4. Có giao điểm over/under nào cần **khe cắt trắng stencil bằng path thật** (`DQ`, `CR`, `QX`, `SJ`) không?
5. Có nét thẳng/thừa nào nên **rút xóa biến mất** (`SX`, `SG`, `ML2`, `AR`) để nhường chỗ cho đường cong mềm hoặc khoảng thở tối giản không?
6. Có nét nào bị thay hẳn bằng **đường cung mảnh hairline mọc ra từ thân** (`AR`) hoặc **thanh ngang hairline kéo khung** (`ML2`) không?
7. Chữ cong có cần **duỗi thành góc vát tam giác sắc cạnh** (`WD`) không?
8. Nếu morph cả 2 chữ cùng lúc sẽ rối, có thể **rút về 1 chữ lõi trung gian** rồi vẽ đan chữ thứ 2 thành nét kiêm nhiệm (`AROFDIEM`) không?
9. Có đầu mút trang trí đặc thù (giọt nước `CJ`, vòng tròn hở `AROFDIEM`, đuôi sóng `QX`, vương miện, lá) cần tách thành tiểu pha mềm riêng không?
10. Wordmark nên hiện căn giữa thông thường hay **đặt lọt vào hốc âm / dưới thanh khung** (`TR`, `ML2`)?

**Định dạng Codex phải trả lời khi bạn xin ý tưởng:** Đưa **3–5 phương án khác Kiểu/khác cơ chế** (không lặp lại cùng 1 kiểu chỉ đổi hướng bay vào), mỗi phương án ghi gọn 5 ý: *(1) Tên + Kiểu (1–5) + Chuỗi mã `Fxx`*, *(2) Nhịp từng pha kèm ước lượng giây*, *(3) Bản đồ chi tiết đoạn biến nét thường → cách điệu kết hợp (nét nào chập, nét nào rút xóa, nét nào mọc mới, nét nào cắt khe)*, *(4) Điểm "đắt" hợp ngành hàng*, *(5) Rủi ro kỹ thuật cần soi `0.25x`*.

---

## 7. Lệnh giao việc Copy–Paste thẳng cho Codex

Đặt file `CODEX_STUDY_AND_UPGRADE_BRIEF.md` này cùng **cả 3 file `.mp4` gốc** vào 1 thư mục (ví dụ `D:/study/mycky-upgrade/`), mở Codex tại thư mục repo `mycky-logo-motion` và dán nguyên đoạn lệnh sau:

```text
Đọc kỹ file `CODEX_STUDY_AND_UPGRADE_BRIEF.md` và dùng các script sẵn có trong repo `mycky-logo-motion` (`scripts/timeline_evidence.py`, `scripts/logo_lab.py`) để TỰ đo lại chính xác PTS và soi từng frame (đặc biệt tập trung sâu vào ĐOẠN BIẾN TỪ NÉT THƯỜNG SANG NÉT CÁCH ĐIỆU KẾT HỢP VỚI NHAU ở tốc độ 15–30fps) của cả 3 video mẫu trong thư mục `D:/study/mycky-upgrade/`:
- Video 1 (6 ca Hệ I — Tổ hợp Giao cắt): ML, DQ, SJ, QX, CJ, CR
- Video 2 (6 ca Hệ II — Lệch vị & Lược nét): TR, SX, AR, SG, ML2, WD
- Video 3 (1 ca Hệ III — Rút chữ lõi & Đan nét kiêm nhiệm): AROFDIEM

Sau khi tự kiểm chứng xong bằng frame thực tế, hãy nâng cấp trực tiếp repo `nguyenlinh081504-star/mycky-logo-motion`:
1. Mở rộng `skills/mycky-logo-motion/references/formulas.json` (giữ nguyên F01–F42) bổ sung đầy đủ các công thức mới từ trọn bộ 13 ca thuộc 5 kiểu biến nét + kết hợp trên với mốc PTS thực tế bạn tự đo được (ghi rõ từng tiểu pha: chập nét, đổi tương phản đậm–mảnh, rút xóa nét thừa, cắt khe stencil/cổ chữ, mọc cung hairline/thanh khung, duỗi góc tam giác, rút chữ lõi và đan nét kiêm nhiệm).
2. Tạo `skills/mycky-logo-motion/references/ideation-playbook.md` đóng gói trọn vẹn: 5 Cơ chế biến nét thường → cách điệu kết hợp, Cây Quyết Định 10 câu hỏi Diff Anatomy, bài học đối chiếu cặp chữ trùng (`ML` x 2 kiểu, `AR/RA` x 2 kiểu) và chuẩn trình bày 3–5 phương án để về sau mỗi khi tôi chỉ vứt vào (chữ thường + logo cách điệu mới), bạn tự suy nghĩ và đề xuất cách biến hình phù hợp nhất với đúng cấu trúc logo đó.
3. Cập nhật `SKILL.md` (trỏ thẳng vào `ideation-playbook.md` ở đầu file và thêm bảng công thức mới vào Mục 5), bổ sung 13 ca vào `references/production-casebook.md`, cập nhật `README.md`.
4. Thêm unit test kiểm tra catalog mới và `ideation-playbook.md` vào `scripts/self_test.py`, rồi chạy pass toàn bộ test (`self_test.py`, `test_timeline_evidence.py`, `test_precision_raster.py`, `test-precision-motion.cjs`).
5. Kiểm tra `git status` đảm bảo KHÔNG commit file `.mp4` hay ảnh/logo gốc lên repo công khai, sau đó tạo commit sạch và `git push` thẳng lên GitHub.
```