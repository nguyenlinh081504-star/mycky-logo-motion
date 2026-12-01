# Bản Phân Tích Kỹ Thuật Chuyên Sâu (19 Ca / 4 Video) & Lệnh Giao Codex Nâng Cấp Skill `mycky-logo-motion`

> **Trọng tâm của bản phân tích này:** Mổ xẻ chi tiết ở mức **`0.067s – 0.167s/frame`** đúng **đoạn biến từ nét chữ thường sang nét cách điệu & kết hợp** của trọn bộ **19 ca** thuộc **4 hệ phương pháp hoàn chỉnh** (cả **Logo 2 chữ ghép** lẫn **Logo 1 chữ đơn**), để **Codex trên máy bạn** tự đo lại PTS gốc trên 4 file `.mp4`, đóng gói thành nâng cấp cho kho GitHub [nguyenlinh081504-star/mycky-logo-motion](https://www.google.com/search?q=https://github.com/nguyenlinh081504-star/mycky-logo-motion) và tự suy nghĩ cách biến hình phù hợp nhất mỗi khi bạn thả bất kỳ logo mới nào vào.
> **Nguyên tắc kho công khai:** Tuyệt đối **không** commit 4 file `.mp4` gốc, ảnh frame cắt hay logo khách hàng lên repo GitHub công khai; chỉ commit tài liệu phân tích, `formulas.json`, `ideation-playbook.md`, `production-casebook.md`, `SKILL.md`, `README.md` và unit test.

---

## 1. Tài sản đầu vào (4 video mẫu đặt chung thư mục cho Codex)

| STT | File mẫu gốc | Thông số `ffprobe` | Hệ phương pháp & số ca |
|---|---|---|---|
| 1 | `1796147358302_208552470073377573_443732730724764649.mp4` | `720×864`, `30fps`, `43.633s`, `1306 frames`, H.264 | **Hệ I — Tổ hợp Giao cắt (`交叉组合法`, 2 chữ)**: 6 ca (`ML`, `DQ`, `SJ`, `QX`, `CJ`, `CR`) |
| 2 | `1796148618637_208552470073377573_443732730724764649.mp4` | `720×874`, `30fps`, `49.667s`, `1486 frames`, H.264 | **Hệ II — Lệch vị & Lược nét (`错位删减法`, 2 chữ)**: 6 ca (`TR`, `SX`, `AR`, `SG`, `ML2`, `WD`) |
| 3 | `AROFDIEM_FINAL_4_8S_1080x1920_60FPS.mp4` | `1080×1920`, `60fps`, `4.80s`, H.264 | **Hệ III — Rút chữ lõi & Đan nét kiêm nhiệm (2 chữ)**: 1 ca (`AROFDIEM`: `RA → R → P → o— → R/A`) |
| 4 | `1796148591995_208552470073377573_443732730724764649.mp4` | `720×864`, `30fps`, `43.833s`, `1315 frames`, H.264 | **Hệ IV — Biến hình chữ đơn (`形变法`, 1 chữ)**: 6 ca (`e`, `H1`, `M`, `Q`, `G`, `H2`) |

---

## 2. TRỌNG TÂM: 8 Cơ Chế Biến Nét Thường → Nét Cách Điệu & Kết Hợp

Đây là **xương sống kỹ thuật** giúp Codex hiểu cách chuyển đổi hình học tự nhiên thay vì morph gượng gạo hay crossfade tráo hình:

| Cơ chế | Bản chất đoạn biến nét thường → nét cách điệu | Đại diện mẫu | Khi nào Codex nên chọn |
|---|---|---|---|
| **Kiểu 1 — Đặt Sans xong mới Morph (Tách 2 pha rõ)** | 2 chữ Sans dày trượt chồng khớp nhau (`0.25–0.40s`) → **dừng tĩnh Hold (`0.30–0.80s`)** → mới đồng loạt đổi chất liệu Serif / mở khe stencil / phồng giọt nước (`0.30–0.60s`). | `ML`, `DQ`, `SJ`, `QX`, `CJ`, `CR` (Hệ I) | Khi bố cục giao cắt 2 chữ đọc rõ ngay ở dạng Sans; cần người xem thấy "chồng khớp trước, lột xác sau". |
| **Kiểu 2 — Vừa Trượt Chập Vừa Morph + Lược Nét** | 2 chữ **vừa tiến sát gộp nét chung vừa đổi sang Serif/nét nhọn** (`~0.35s`); ngay khi chập khít thì chạy **nhịp lược nét/cắt khuyết (`0.20–0.45s`)** tạo độ thoáng tối giản. | `TR`, `SX`, `SG`, `ML2` (Hệ II) | Khi 2 chữ có chung 1 trục/cung rõ và logo đích tối giản, khuyết nét hoặc cắt cổ chữ. |
| **Kiểu 3 — Tách Nét Thừa → Gộp Thân Nghiêng → Mọc Nét Mảnh** | Chữ 1 tự tách rời & xóa nét thẳng thô → nét chung trượt chập kéo nghiêng thân chữ 2 → **vẽ mọc 1 đường cung hairline mới** hoàn thiện chữ 1. | `AR` (`AEON RCO`) | Khi logo đích thay hẳn nét thẳng thô bằng cung mảnh thanh lịch (trang sức, mỹ phẩm). |
| **Kiểu 4 — Phân Mảnh Khe Chéo → Duỗi Cong Thành Góc Sắc** | Cả 2 chữ tách khe chéo tại chỗ → vừa trượt gộp vừa **duỗi phẳng bụng cong thành cạnh tam giác nhọn** đồng góc nghiêng. | `WD` (`WAKE&DRUNK`) | Khi chữ thường có nét cong (`D`, `C`, `O`) nhưng logo đích là hình học vát chéo mạnh (bar, tech, sport). |
| **Kiểu 5 — Rút Chữ Lõi → Cách Điệu Lõi → Mọc Chi Tiết → Đan Kiêm Nhiệm** | Chữ phụ nhường sân → chữ chính **rút nét dư thành chữ lõi sạch nhất** (`R→P`) → đổi chất liệu lõi → mọc chi tiết (`o—`) → **vẽ 1 nét liên tục xuyên thân kiêm 2 chữ**. | `AROFDIEM` (`RA`) | Khi monogram đích đan nhiều lớp phức tạp; morph đồng thời sẽ rối giao điểm. |
| **Kiểu 6 — Rút Ruột Thành Viền / Khoét Tia Xuyên Tâm (Chữ đơn)** | Biến khối chữ đơn đặc thành vòng/khung rồi **rút ruột thành nét viền** (`M`) hoặc **xẻ hàng loạt khe xuyên tâm tạo tia xoáy** (`e`), sau đó mới mọc chi tiết tâm (đá quý) hoặc tô gradient. | `e` (`Energy loop`), `M` (`EMOULI`) | Khi logo đích từ 1 chữ đơn dạng nét viền mảnh (monoline/jewelry) hoặc tia công nghệ/năng lượng. |
| **Kiểu 7 — Bẻ Góc / Xoay Chữ + Dung Hợp Biểu Tượng Hoặc Nhân Bản Cục Bộ (Chữ đơn)** | Bẻ/xoay khung chữ đơn sang hình học ngành (`H` bẻ mái nhà, `Q` xoay 90°, `G` gãy lục giác) → **khắc chi tiết công nghệ/lá tự nhiên** hoặc **nhân bản cục bộ 1 mảnh nét** (`>>`). | `H1` (`HOST`), `Q` (`QUIER`), `G` (`GDO`) | Khi logo đích từ 1 chữ đơn mang biểu tượng ngành (mái nhà, mạch điện, chiếc lá, vạch tốc độ). |
| **Kiểu 8 — Uốn Sóng + Bọc Hoa Văn + Đảo Chính–Phụ Hình (Chữ đơn)** | Uốn trụ chữ thẳng thành dải sóng mềm → **vẽ bọc họa tiết màu bao quanh thành khối tròn** → **chuyển chữ gốc từ đen sang trắng (đảo Chính–Phụ hình)** để chữ nổi lên bằng khoảng âm. | `H2` (`SHANGHUAJIAO`) | Khi logo đích từ 1 chữ đơn nằm ẩn trong khoảng trắng (negative space) giữa khối hoa văn/biểu tượng. |

---

## 3. Mổ xẻ chi tiết `0.167s/frame` Hệ IV — Phương pháp Biến Hình Chữ Đơn (`形变法`, 6 ca mới)

### Ca 1 (Hệ IV) — `e` → `Energy loop` (Công nghệ) | Cửa sổ biến hình: `2.80s – 5.80s`
- **Pha A — Biến dáng thành vòng xoắn đặc (`3.63s → 4.30s`):** Từ chữ `e` Sans đậm, thanh ngang giữa xoay nghiêng kéo dài vào tâm thành **mũi tam giác nhọn chĩa vào giữa**, thân `e` mở rộng tròn đều thành hình chữ `C` có mỏ xoắn đặc.
- **Pha B — Khoét khe xuyên tâm (`4.30s → 4.80s`):** Hàng loạt khe cắt trắng xuyên tâm đồng loạt xẻ quanh chu vi (`4.47s` bắt đầu lộ khe mảnh → `4.80s` tách hoàn toàn thành ~30 nan tia mảnh xoay xoắn ốc).
- **Pha C — Đổ màu Gradient (`4.97s → 5.47s`):** Cụm tia đen chuyển mượt sang gradient cam-đỏ → tím → xanh navy. Sau đó thu lockup + hiện `Energy loop`.
- **Điểm QA `0.25x`:** Đầu nhọn các tia hướng vào tâm phải hội tụ sạch, không bị dính bệt răng cưa.

### Ca 2 (Hệ IV) — `H` → `HOST SYSTEMS` (Nhà thông minh) | Cửa sổ biến hình: `7.80s – 11.20s`
- **Pha A — Bẻ thanh ngang thành mái nhà + Serif kiến trúc (`8.97s → 9.63s`):** Hai trụ đứng `H` phồng vững và mở 4 chân serif ngang ở 4 góc; đồng thời **thanh ngang giữa bẻ gập đỉnh lên thành mái nhà nhọn (`^`)** (`9.13s` bắt đầu nhô đỉnh → `9.47s` khóa dáng mái sắc nét).
- **Pha B — Khắc rãnh mạch điện tử & chấm node (`9.97s → 10.97s`):** Lần lượt hiện chấm tròn node ở đỉnh mái (`10.13s`) và trụ trái (`10.30s`), rồi **2 đường rãnh mạch trắng song song chạy cắt xiên từ đỉnh mái xuống và chạy dọc trụ trái** (`10.63s–10.97s`).
- **Pha C — Tô màu 2 tông gradient công nghệ + thu lockup** (`11.00s–12.80s`) + hiện `HOST SYSTEMS`.
- **Điểm QA `0.25x`:** Rãnh mạch cắt bằng path âm sạch, chấm node tròn đều và nối tâm thẳng hàng với rãnh.

### Ca 3 (Hệ IV) — `M` → `EMOULI / 一暮里` (Trang sức) | Cửa sổ biến hình: `15.60s – 19.20s`
- **Pha A — Rút ruột đặc thành nét viền (`16.27s → 16.60s`):** Lòng đen đặc chữ `M` mờ rút trắng dần từ trong ra ngoài chỉ còn lại đúng khung viền nét đều (`16.60s–17.10s` hold đọc khung viền).
- **Pha B — Biến thành khung vương miện đối xứng (`17.27s → 17.77s`):** Hai chân trụ ngoài vát cong hướng xuống, hai nét chữ `V` giữa nâng cao và bung thành 2 cánh khung hình học đối xứng sắc nét.
- **Pha C — Thắt nút giọt nước đá quý ở tâm (`17.93s → 18.43s`):** Từ giao điểm chữ `V` trung tâm, **một vòng giọt nước (mặt dây chuyền đá quý) nở mượt xuống dưới** (`18.10s` nhú mờ → `18.27s` đen sắc nối liền với 2 dây cung).
- **Điểm QA `0.25x`:** Độ dày nét viền phải giữ đều tuyệt đối xuyên suốt từ lúc rút ruột đến khi bung cánh và nở mặt dây chuyền.

### Ca 4 (Hệ IV) — `Q` → `QUIER IZITY MAITS` (Skincare) | Cửa sổ biến hình: `21.80s – 25.00s`
- **Pha A — Xoay vòng đảo vị trí đuôi (`22.47s → 22.80s`):** Toàn bộ chữ `Q` **xoay ngược chiều kim đồng hồ ~90°** đưa cái đuôi từ góc dưới-phải lên góc trên-phải (`22.80s–23.13s` hold).
- **Pha B — Cắt đỉnh vòng + Biến đuôi thành chiếc lá có cuống cong vào trong (`23.30s → 23.80s`):** Đỉnh vòng `O` mở khe tách nhẹ; vòng `O` chuyển sang Serif thanh đậm tương phản cao; **phần đuôi nhô ra trên-phải mảnh hóa và vuốt nhọn thành chiếc lá**, đồng thời **cuống lá kéo dài uốn cong mềm vào trong lòng `O`**.
- **Điểm QA `0.25x`:** Đường cong nối từ cuống lá trong lòng `O` ra sống lá bên ngoài phải là 1 đường tiếp tuyến G1 liên tục, không gãy cổ lá.

### Ca 5 (Hệ IV) — `G` → `GDO FITNESS` (Thể thao) | Cửa sổ biến hình: `27.20s – 30.60s`
- **Pha A — Gãy góc cong thành khối lục giác thể thao (`28.37s → 28.87s`):** Toàn bộ cung tròn của `G` **duỗi phẳng và bẻ góc sắc cạnh thành hình lục giác nghiêng về trước** (`28.53s–29.20s` hold).
- **Pha B — Nhân bản cục bộ vạch tốc độ `>>` (`29.37s → 30.20s`):** Chính mảnh đuôi mũi tên bên phải của `G` **tự nhân bản và trượt nối tiếp sang phải thêm 2 nhịp liên tiếp** (`29.37s–29.53s` đẻ vạch 1 → `29.87s–30.03s` đẻ vạch 2), tạo thành cặp mũi tên tốc độ `>>` khỏe khoắn.
- **Điểm QA `0.25x`:** Góc nghiêng và khe trắng ngăn cách giữa thân `G` và 2 vạch nhân bản phải song song, đều nhau tuyệt đối.

### Ca 6 (Hệ IV) — `H` (v2) → `SHANGHUAJIAO / 上花轿` (Cưới hỏi) | Cửa sổ biến hình: `33.20s – 37.40s`
- **Pha A — Uốn trụ thẳng thành 2 dải sóng chữ S (`33.87s → 34.20s`):** Hai trụ thẳng của `H` đồng loạt **uốn lượn mềm thành 2 dải sóng chữ `S` song song** nối bằng thanh ngang giữa (`34.03s–34.53s` hold).
- **Pha B — Vẽ bọc hoa văn mây tròn màu vàng đồng (`34.70s → 35.53s`):** Các dải hoa văn mây cuộn màu vàng đồng lần lượt mọc lên ôm bọc xung quanh chữ `H` đen thành 1 khối tròn đầy đặn.
- **Pha C — Đảo ngược Chính–Phụ hình (`35.87s → 36.20s`):** Chữ `H` đen ở giữa **mờ chuyển sang màu trắng hoàn toàn**, lập tức đảo ngược thành **khoảng âm chữ `H` nổi bật giữa nền hoa văn vàng đồng**!
- **Điểm QA `0.25x`:** Khoảnh khắc đảo từ đen sang trắng phải sạch viền, không để lại viền xám mờ xung quanh đường biên tiếp giáp với hoa văn vàng đồng.

---

## 4. Mổ xẻ chi tiết `0.067s/frame` Hệ II (`错位删减法`, 6 ca)

> *Video 2 có thêm pha nháy màu xanh dương trên 2 nét chung (`~0.75s`) để giải thích trực quan. Dưới đây là diễn biến ngay đoạn biến nét thường → nét cách điệu kết hợp:*

- **Ca 7 — `TR` (`TRUE-N`, `4.90s–6.05s`):** `4.97–5.30s` `T` và `R` vừa trượt sát vừa đổi Serif, chập khít 2 trụ đứng thành 1 trụ duy nhất (thanh ngang `T` hạ thấp rủ mỏ trái) → **`5.43–5.70s` cắt khuyết 1 khe trắng ngang sắc nét** chạy từ trái sang phải ngay cổ trụ tách đỉnh `R` khỏi thân `T` → đặt `TRUE-N` lọt vào hốc trống góc dưới-phải.
- **Ca 8 — `SX` (`SEADR XUED`, `10.90s–11.75s`):** `10.92–11.18s` `S` và `X` vừa trượt sát vừa vuốt nhọn Serif (`\` của `X` dày như mũi giáo, `/` mảnh đi) → **`11.18–11.38s` nhánh chéo dưới-trái thừa của `X` rút ngắn biến mất hoàn toàn** để lưng cong dưới của `S` thế chỗ, giữ khe trắng cong cực mảnh tách lớp.
- **Ca 9 — `AR` (`AEON RCO`, `19.15s–20.30s`):** `19.18–19.52s` chữ `A` **tự tách đôi**: chân trái `/` + thanh ngang `-` thu ngắn tan biến, trong khi chân phải `\` trượt chập kéo nghiêng trụ `R` thành Serif nghiêng thanh lịch → **`19.85–20.25s` vẽ mọc 1 đường cung hairline mảnh từ giữa thân nghiêng uốn xuống-trái chạm đất** kèm chân serif ngang mảnh tái tạo chữ `A`.
- **Ca 10 — `SG` (`SLIR GOEIK`, `25.45s–26.20s`):** `25.48–25.80s` `G` dịch lên-trái, `S` dịch xuống-phải đồng thời phồng dày 2 dải thân chéo giữa thành 2 dải sóng sắc đầu → **`25.80–26.05s` lược ngắn đầu trên-trái `S` và lưng dưới `G`** mở khe trắng chữ S tạo chiều sâu phân lớp.
- **Ca 11 — `ML` v2 (`MCARVEY LEYAH`, `31.80s–32.95s`):** `31.85–32.12s` `M` và `L` vừa chập trụ giữa vừa đổi Serif → **`32.05–32.25s` rút xóa nhanh nửa trên trụ trái của `M`** chỉ giữ lại đúng mẩu chân serif góc trái dưới → **`32.45–32.92s` từ mẩu chân đó bắn kéo dài đường kẻ ngang hairline sang trái** đóng khung cho `MCARVEY LEYAH` nằm ngay bên dưới.
- **Ca 12 — `WD` (`WAKE&DRUNK`, `37.80s–38.45s`):** `37.83–38.03s` cả `W` và `D` tự tách khe vát chéo tại chỗ → **`38.03–38.30s` nhánh phải `W` gộp trụ `D` đồng góc nghiêng, đồng thời duỗi phẳng bụng cong `D` thành góc tam giác nhọn cực sắc**.

---

## 5. Mổ xẻ chi tiết `0.10s/frame` Hệ I (`交叉组合法`, 6 ca) & Hệ III (`AROFDIEM`)

- **Ca 13 — `ML` v1 (`MULANJIAJU`):** `1.30–1.70s` `L` chồng khít trụ phải `M` → Hold `1.70–2.00s` → `2.00–2.45s` đổi Serif Didone → **`2.50–2.80s` tiểu pha riêng: xẻ khe trắng dọc chạy từ đỉnh xuống đáy giữa trụ chung** tách thành 2 vách song song.
- **Ca 14 — `DQ` (`DURGE`):** `6.30–6.60s` `D` xuống-phải, `q` (`P` lật ngang) lên-trái tạo thế 2 tầng → Hold `6.60–7.40s` → `7.40–7.80s` đổi Serif tương phản cao + **mở khe cắt trắng stencil** tại giao điểm bụng `q` cắt ngang thân `D`.
- **Ca 15 — `SJ` (`ZIMA BLUE`):** `14.10–14.40s` chồng đồng trục dọc, móc `J` ôm dưới đáy `S` → Hold `14.40–14.90s` → `14.90–15.20s` thu mảnh sang thư pháp, móc `J` vươn thành vòng chữ `U` mảnh **ôm trọn và đan xuyên đáy `S`**, đỉnh `J` loe serif loa kèn.
- **Ca 16 — `QX` (`QIAO XIANG`):** `19.20–19.45s` chồng đồng tâm tuyệt đối → Hold `19.45–20.20s` → `20.20–20.60s` 2 đỉnh `X` xòe serif ngang kiểu vương miện, `\` giữ dày đan qua vòng `Q` (có khe tách lớp), `/` rút hairline, đuôi `Q` uốn **nét sóng mềm vểnh phải**.
- **Ca 17 — `CJ` (`XJJIE BEAUTY`):** `24.80–25.10s` `C` lên-trái, `J` xuống-phải ôm đáy `C` → Hold `25.10–25.60s` → `25.60–26.20s` (`0.60s` chậm mềm) **2 đầu mút `C` kéo cổ mảnh rồi phồng tròn thành 2 giọt nước đối ứng**, trụ `J` mảnh mọc serif ngang ngay dưới giọt nước trên.
- **Ca 18 — `CR` (`CARINO`):** `30.10–30.35s` `C` trượt phải ôm xuyên thân `R` → Hold `30.35–31.00s` → `31.00–31.40s` toàn cụm **nghiêng italic thời trang Ý** + đổi Serif tương phản cao + mở **khe cắt stencil sắc** nơi thân `R` cắt cung `C` và góc chân chéo `R`.
- **Ca 19 — `AROFDIEM` (`RA`):** `0.60–0.80s` `A` rút mờ nhường sân → `0.80–1.15s` chân chéo `R` rút sạch vào bụng thành chữ lõi **`P`** → Hold `1.15–1.40s` → `1.40–1.80s` `P` Sans → `P` Calligraphy đuôi vểnh → `1.90–2.40s` mọc thanh ngang + **vòng tròn hở `o—`** sang trái → `2.50–3.00s` vòm `A` móc đỉnh vẽ 1 mạch xuyên thân `P` kéo dài thành **chân chéo nhọn `R`** (1 nét kiêm 2 chữ).

---

## 6. Ba cặp chữ trùng nhau chứng minh quy tắc: "Chọn theo cấu trúc đích, không chọn theo tên chữ"

| Cặp chữ trùng | Phiên bản 1 | Phiên bản 2 | Bài học khóa cứng cho Ideation Engine |
|---|---|---|---|
| **`ML`** (2 chữ) | `MULANJIAJU` (**Hệ I**): Chồng trụ giữa → Hold → Serif → **xẻ khe trắng dọc** tách đôi trụ giữa | `MCARVEY LEYAH` (**Hệ II**): Vừa chập trụ vừa Serif → **rút xóa nửa trên trụ trái `M`** → bắn thanh ngang hairline đóng khung chữ | Nhìn logo đích là **đặc khít tách khe** hay **tối giản lược nét hở**! |
| **`AR` / `RA`** (2 chữ) | `AEON RCO` (**Hệ II**): Xóa chân trái thẳng `A` → gộp chân phải kéo nghiêng thân `R` → **mọc cung mảnh hairline** | `AROFDIEM` (**Hệ III**): `A` nhường sân → `R` rút chân thành `P` → `P` Calligraphy + `o—` → **vẽ 1 nét vòm `A` xuyên thân `P` kiêm chân `R`** | 1 nét xuyên qua kiêm 2 vai → chọn **Rút lõi & Đan ngược**; gộp thân nghiêng rồi thay chân → chọn **Lệch vị & Lược nét**! |
| **`H`** (1 chữ) | `HOST SYSTEMS` (**Hệ IV — Công nghệ**): Bẻ thanh ngang thành mái nhà `^` → **khắc rãnh mạch điện tử + chấm node** | `SHANGHUAJIAO` (**Hệ IV — Cưới hỏi**): Uốn 2 trụ thành sóng S → bọc hoa văn vàng đồng → **đảo Chính–Phụ hình (chữ `H` thành khoảng trắng âm)** | Cùng 1 chữ `H` đơn nhưng khác hẳn hướng biến hình theo **hình học đích + tính cách ngành hàng**! |

---

## 7. Cây Quyết Định 12 Câu Hỏi cho `references/ideation-playbook.md`

Khi bạn thả vào `(chữ thường + logo cách điệu mới)`, Codex tự phân nhánh theo số lượng chữ và chạy 12 câu hỏi chẩn đoán:

- **Nhánh Logo 1 chữ đơn (Hệ IV — 5 câu):**
  1. Logo đích là **nét viền mảnh/trang sức** hay **tia xuyên tâm**? → Rút ruột thành viền (`M`) hoặc khoét khe xuyên tâm (`e`).
  2. Logo đích bẻ góc/biến hình khung chữ thành **hình khối ngành hàng** (mái nhà `H1`, lục giác `G`)? → Bẻ khung trước, giữ hold ngắn, rồi mới khắc chi tiết hoặc nhân bản cục bộ (`>>`).
  3. Logo đích **xoay góc chữ gốc** rồi biến đầu/đuôi nét thành **biểu tượng tự nhiên** (lá `Q`, hoa, cánh chim)? → Xoay khớp góc trước, rồi mở khe & uốn đầu nét thành biểu tượng tiếp tuyến G1.
  4. Logo đích đặt chữ gốc làm **khoảng trắng âm (negative space)** giữa khối hoa văn/biểu tượng? → Uốn dáng chữ trước → vẽ bọc hoa văn quanh chữ → đảo chữ gốc từ đen sang trắng (`H2`).
  5. Logo đích có **đối xứng gương/lặp module 100%**? → Chỉ chọn lật gương/radial (`F21–F26`, `F40`) sau khi kiểm overlay tĩnh khớp 100%.

- **Nhánh Logo 2–3 chữ ghép (Hệ I, II, III — 7 câu):**
  6. Bố cục chồng khớp đọc rõ ngay từ bản Sans → chọn **Đặt Sans + Hold rồi mới Morph** (Hệ I: `ML`, `DQ`, `SJ`, `QX`, `CJ`, `CR`) hay **Vừa chập nét chung vừa Morph + Lược nét** (Hệ II: `TR`, `SX`, `SG`, `ML2`)?
  7. Có trục chung cần **xẻ khe dọc** (`ML` v1) hoặc **cắt khuyết khe cổ** (`TR`) không?
  8. Có giao điểm over/under cần **khe cắt trắng stencil bằng path thật** (`DQ`, `CR`, `QX`, `SJ`) không?
  9. Có nét thẳng/thừa cần **rút xóa biến mất** (`SX`, `SG`, `ML2`, `AR`) hoặc thay bằng **cung mảnh hairline / đường kẻ khung** (`AR`, `ML2`) không?
  10. Chữ cong cần **duỗi thành tam giác góc cạnh** (`WD`) hay giữ cong để **tạo giọt nước / đuôi sóng** (`CJ`, `QX`)?
  11. Monogram quá phức tạp nếu morph cùng lúc → **rút về 1 chữ lõi trung gian** rồi vẽ đan nét kiêm nhiệm (`AROFDIEM`)?
  12. Wordmark đặt căn giữa thông thường hay **nhét vào hốc âm / dưới thanh khung** (`TR`, `ML2`)?

**Chuẩn trình bày khi Codex lên ý tưởng cho bạn:** Luôn đưa **3–5 phương án khác Kiểu/khác cơ chế**, mỗi phương án ghi gọn 5 ý: *(1) Tên + Kiểu (1–8) + Chuỗi mã `Fxx`*, *(2) Nhịp từng pha kèm ước lượng giây*, *(3) Chi tiết đoạn biến nét thường → nét cách điệu & kết hợp*, *(4) Điểm "đắt" hợp ngành hàng*, *(5) Rủi ro kỹ thuật cần soi `0.25x`*.

---

## 8. Lệnh giao việc Copy–Paste thẳng cho Codex

Đặt file `CODEX_STUDY_AND_UPGRADE_BRIEF.md` này cùng **cả 4 file `.mp4` gốc** vào 1 thư mục (ví dụ `D:/study/mycky-upgrade/`), mở Codex tại thư mục repo `mycky-logo-motion` và dán nguyên đoạn lệnh sau:

```text
Đọc kỹ file `CODEX_STUDY_AND_UPGRADE_BRIEF.md` và dùng các script sẵn có trong repo `mycky-logo-motion` (`scripts/timeline_evidence.py`, `scripts/logo_lab.py`) để TỰ đo lại chính xác PTS và soi từng frame (đặc biệt tập trung sâu vào ĐOẠN BIẾN TỪ NÉT THƯỜNG SANG NÉT CÁCH ĐIỆU & KẾT HỢP ở tốc độ 15–30fps) của cả 4 video mẫu trong thư mục `D:/study/mycky-upgrade/`:
- Video 1 (6 ca Hệ I — Tổ hợp Giao cắt, 2 chữ): ML, DQ, SJ, QX, CJ, CR
- Video 2 (6 ca Hệ II — Lệch vị & Lược nét, 2 chữ): TR, SX, AR, SG, ML2, WD
- Video 3 (1 ca Hệ III — Rút chữ lõi & Đan nét kiêm nhiệm, 2 chữ): AROFDIEM
- Video 4 (6 ca Hệ IV — Biến hình chữ đơn, 1 chữ): e (Energy loop), H (HOST), M (EMOULI), Q (QUIER), G (GDO), H (SHANGHUAJIAO)

Sau khi tự kiểm chứng xong bằng frame thực tế, hãy nâng cấp trực tiếp repo `nguyenlinh081504-star/mycky-logo-motion`:
1. Mở rộng `skills/mycky-logo-motion/references/formulas.json` (giữ nguyên F01–F42) bổ sung đầy đủ các công thức mới từ trọn bộ 19 ca thuộc 4 hệ / 8 cơ chế biến nét trên với mốc PTS thực tế bạn tự đo được.
2. Tạo `skills/mycky-logo-motion/references/ideation-playbook.md` đóng gói trọn vẹn: 8 Cơ chế biến nét thường → cách điệu, Cây Quyết Định 12 câu hỏi (chia rõ nhánh 1 chữ đơn và nhánh 2–3 chữ ghép), bài học đối chiếu 3 cặp chữ trùng (`ML`, `AR/RA`, `H`) và chuẩn trình bày 3–5 phương án để về sau mỗi khi tôi chỉ vứt vào (chữ thường + logo cách điệu mới), bạn tự suy nghĩ và đề xuất cách biến hình phù hợp nhất với đúng cấu trúc logo đó.
3. Cập nhật `SKILL.md` (trỏ thẳng vào `ideation-playbook.md` ở đầu file và thêm bảng công thức mới vào Mục 5), bổ sung 19 ca vào `references/production-casebook.md`, cập nhật `README.md`.
4. Thêm unit test kiểm tra catalog mới và `ideation-playbook.md` vào `scripts/self_test.py`, rồi chạy pass toàn bộ test (`self_test.py`, `test_timeline_evidence.py`, `test_precision_raster.py`, `test-precision-motion.cjs`).
5. Kiểm tra `git status` đảm bảo KHÔNG commit file `.mp4` hay ảnh/logo gốc lên repo công khai, sau đó tạo commit sạch và `git push` thẳng lên GitHub.
```