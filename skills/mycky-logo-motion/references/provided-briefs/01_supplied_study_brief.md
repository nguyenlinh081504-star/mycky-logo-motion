# Bản Phân Tích Kỹ Thuật Chuyên Sâu & Lệnh Giao Codex Nâng Cấp Skill `mycky-logo-motion`

> **Mục tiêu tài liệu:** Cung cấp bản giải phẫu vi mô (đến mức `0.10s/frame`) cho **7 ca biến hình chữ thường → logo cách điệu** (6 ca *Phương pháp Tổ hợp Giao cắt / 交叉组合法* của `@大鱼品牌设计` + 1 ca *Rút lõi & Đan nét kiêm nhiệm* của `AROFDIEM`), để **Codex trên máy bạn** tự đo lại PTS/frame trên 2 video gốc, đóng gói thành bộ công thức mới + **Bộ não tự suy nghĩ ý tưởng (Ideation Engine)**, kiểm thử và `git push` thẳng lên kho GitHub [nguyenlinh081504-star/mycky-logo-motion](https://www.google.com/search?q=https://github.com/nguyenlinh081504-star/mycky-logo-motion).
> **Nguyên tắc kho công khai:** Tuyệt đối **không** commit 2 file `.mp4` gốc, frame ảnh trích xuất hay logo khách hàng lên repo GitHub công khai; chỉ commit tài liệu phân tích, công thức JSON, playbook tư duy và unit test.

---

## 1. Tài sản đầu vào & Thông số kỹ thuật gốc

| STT | File mẫu đặt cùng thư mục cho Codex | Thông số kỹ thuật (đo từ `ffprobe`) | Nhóm phương pháp |
|---|---|---|---|
| 1 | `1796147358302_208552470073377573_443732730724764649.mp4` | `720×864`, `30fps`, `43.633s`, `1306 frames`, H.264 | **Phương pháp Tổ hợp Giao cắt (交叉组合法)** — 6 ca liên tiếp (`ML`, `DQ`, `SJ`, `QX`, `CJ`, `CR`), mỗi ca ~4.8s–5.2s |
| 2 | `AROFDIEM_FINAL_4_8S_1080x1920_60FPS.mp4` | `1080×1920`, `60fps`, `4.80s`, H.264 | **Phương pháp Rút chữ lõi trung gian & Đan nét kiêm nhiệm** — 1 ca (`RA → R → P → Monogram R/A → AROFDIEM`) |

---

## 2. Bảng đối chiếu Nhịp Vi Mô (Micro-Timing Blueprint) của cả 7 ca

Đây là **bí quyết tạo cảm giác "rất mượt, rất sang và dễ hiểu"** mà Codex cần học và áp dụng khi tự nghĩ timeline cho logo mới. Lưu ý: tốc độ dịch chuyển (Placement) luôn **rất dứt khoát (`0.25s–0.40s`)**, ngay sau đó luôn có **Placement Hold (`0.30s–0.80s`)** để mắt người xem kịp hiểu phép sắp xếp hình học trước khi biến chất liệu nét!

| Ca | Entry | Hold đọc chữ | Đặt chữ / Rút lõi | Hold sau đặt | Biến chất liệu (Morph) | Tiểu pha chi tiết / Đan nét | Thu Lockup | Hiện Wordmark + Hold cuối |
|---|---|---|---|---|---|---|---|---|
| **1. ML** | `0.00–0.45s` | `0.45–1.30s` (`0.85s`) | `1.30–1.70s` (`0.40s`) | `1.70–2.00s` (`0.30s`) | `2.00–2.45s` (`0.45s`) | `2.50–2.80s` (`0.30s` xẻ khe dọc trục chung) | `3.05–3.40s` | `3.45–4.80s` |
| **2. DQ** | `5.05–5.45s` | `5.45–6.30s` (`0.85s`) | `6.30–6.60s` (`0.30s`) | `6.60–7.40s` (`0.80s`) | `7.40–7.80s` (`0.40s`) | Đồng thời cắt khe stencil giao điểm | `8.50–8.85s` | `8.90–10.00s` |
| **3. SJ** | `12.80–13.20s` | `13.20–14.10s` (`0.90s`) | `14.10–14.40s` (`0.30s`) | `14.40–14.90s` (`0.50s`) | `14.90–15.20s` (`0.30s`) | Đồng thời mở móc `J` ôm vòng `S` | `16.05–16.40s` | `16.45–17.50s` |
| **4. QX** | `17.85–18.25s` | `18.25–19.20s` (`0.95s`) | `19.20–19.45s` (`0.25s`) | `19.45–20.20s` (`0.75s`) | `20.20–20.60s` (`0.40s`) | Đồng thời xòe serif đỉnh + uốn đuôi sóng | `21.25–21.60s` | `21.65–22.75s` |
| **5. CJ** | `23.60–24.00s` | `24.00–24.80s` (`0.80s`) | `24.80–25.10s` (`0.30s`) | `25.10–25.60s` (`0.50s`) | `25.60–26.20s` (`0.60s`) | Mềm hơn: phồng 2 đầu giọt nước trên `C` | `26.75–27.10s` | `27.15–28.50s` |
| **6. CR** | `28.60–29.00s` | `29.00–30.10s` (`1.10s`) | `30.10–30.35s` (`0.25s`) | `30.35–31.00s` (`0.65s`) | `31.00–31.40s` (`0.40s`) | Đồng thời nghiêng italic + cắt khe stencil | `32.25–32.60s` | `32.65–34.00s` |
| **7. AROFDIEM** | `0.00–0.25s` | `0.25–0.60s` (`0.35s`) | `0.60–1.15s` (`A` rút + `R→P`) | `1.15–1.40s` (`0.25s`) | `1.40–1.80s` (`P` Sans→Serif) | `1.90–2.40s` (`o—`) → `2.50–3.00s` (đan `A/R`) | `3.25–3.50s` | `3.55–4.80s` |

### Quy luật nhịp rút ra cho Codex:
1. **Nhịp "Đặt nhanh — Dừng đọc — Biến gọn":** Phép đặt chữ luôn nhanh (`0.25–0.40s`, easing mượt không nảy/bounce), sau đó **bắt buộc dừng tĩnh** (`0.30–0.80s`) ở trạng thái Sans dày đã ghép để người xem xác nhận *"À, 2 chữ thường ghép lại thành khung này!"*.
2. **Nhịp Morph tùy theo tính cách ngành hàng:**
   - Ngành sắc bén/hiện đại (`SJ` Bar, `CR` Túi xách, `DQ` Dệt may, `QX` Nail): morph dứt khoát `0.30–0.40s`.
   - Ngành mềm mại/thẩm mỹ (`CJ` Beauty): morph chậm và uyển chuyển hơn (`0.60s`) để mắt thưởng thức đường cong giọt nước.
   - Dòng kể chuyện đa tầng (`AROFDIEM` Luxury): **tách nhỏ từng lớp chi tiết theo thứ tự tuần tự** (cách điệu chữ lõi `0.40s` → mọc chi tiết trang sức `0.50s` → vẽ đan nét kiêm nhiệm `0.50s`), không dồn tất cả xảy ra cùng 1 lúc.
3. **Thu Lockup & Wordmark nhất quán:** Toàn bộ icon thu nhỏ theo 1 parent matrix duy nhất trong `0.30–0.35s`, sau đó tên thương hiệu hiện nguyên cụm nhẹ nhàng phía dưới và giữ tĩnh ít nhất `1.0–1.25s` ở cuối.

---

## 3. Giải phẫu chi tiết từng ca biến hình (mức vi mô `0.10s`)

> *Yêu cầu bắt buộc với Codex:* Mọi mốc dưới đây là kết quả quan sát ở bước `0.10s`. Codex phải chạy `scripts/timeline_evidence.py` và `scripts/logo_lab.py reference --window ... --sample-fps 30` (hoặc `60` với `AROFDIEM`) để xác nhận lại từng frame gốc trước khi ghi vào `formulas.json`.

### Ca 1 — `ML` → `MULANJIAJU` (Nội thất) | `0.00s – 4.80s`
- **Tên cơ chế:** **Shared-Stem Split-Inline** *(Chồng chung trục đứng → chuyển Serif tương phản cao → xẻ khe trắng dọc ở tiểu pha riêng)*.
- **Diễn biến chi tiết từng nét:**
  - **Đặt chữ (`1.30s–1.70s`):** `M` và `L` tiến ngang vào nhau sao cho **trục đứng của `L` chồng khít 100% lên trụ phải của `M`**. Hai chữ hợp thành 1 khối 3 trụ nhưng chung trục giữa. Giữ tĩnh `1.70s–2.00s`.
  - **Biến chất liệu (`2.00s–2.45s`):**
    - Trụ trái `M`: rút mỏng nửa trên thành nét hairline đứng, giữ đáy rộng nở thành chân serif vát cong 2 bên.
    - Chữ `V` giữa `M`: nét chéo trái-xuống **giữ bản dày và vát nhọn đỉnh đáy**, còn nét chéo lên-phải rút mỏng cực nhanh thành nét hairline tạo tương phản Didone sắc nét.
    - Thanh ngang đáy `L`: rút mỏng thành đường chân mảnh kèm mũi serif hất lên nhẹ ở đuôi phải.
  - **Tiểu pha đắt giá — Xẻ khe dọc (`2.50s–2.80s`):** **Sau khi** hình dáng Serif đã định hình xong, trục đứng dùng chung ở giữa mới **tách đôi bằng 1 khe trắng dọc chạy suốt từ đỉnh xuống đáy**, biến 1 trụ dày thành **2 nét song song thanh mảnh** (một nét thuộc `M`, một nét thuộc `L`), tạo cảm giác kiến trúc/nội thất cao cấp.
- **Lỗi cấm gặp (QA `0.25x`):** Không xẻ khe trắng cùng lúc khi chữ còn đang trượt ngang; 2 vách trụ sau khi tách phải song song tuyệt đối, không bị dính bệt ở góc giao với nét xiên `M`.

### Ca 2 — `D` + `q` (Q/P ngược) → `DURGE · 德淇` (Dệt may) | `5.00s – 10.00s`
- **Tên cơ chế:** **Vertical-Offset Interlock + Stencil Crossing Gap** *(Lồng lệch 2 tầng song song trục → đổi Serif tương phản cao → cắt khe stencil phân lớp trên–dưới)*.
- **Diễn biến chi tiết từng nét:**
  - **Chữ gốc đặc biệt:** Chữ thứ 2 không dùng `Q` hoa thông thường mà dùng `q` thường (hoặc `P` lật ngang) để đối xứng ngược hoàn hảo với bụng `D`.
  - **Đặt chữ (`6.30s–6.60s`):** Chỉ trong `0.30s`, `D` trượt sang phải + hạ xuống, `q` trượt sang trái + nâng lên. Kết quả tạo thế **2 tầng đối xứng chéo**: bụng `q` nằm trên-trái, bụng `D` nằm dưới-phải, hai thân trụ đặt song song sát nhau tạo khe trắng dọc ở tâm, hai bụng đan cắt chéo nhau. Giữ hold dài `0.80s` (`6.60s–7.40s`) để mắt đọc rõ cấu trúc khóa này.
  - **Biến chất liệu & Cắt khe (`7.40s–7.80s`):**
    - Hai thân trụ thu gọn nhẹ, mở chân serif ngang sắc ở đỉnh `q` và đáy `D`.
    - Hai bụng cong (`q` và `D`) nén mảnh cực đại ở các điểm nối vào thân và phồng dày ở cung lưng ngoài.
    - Mở **khe cắt trắng stencil sắc nét** tại đúng điểm cung dưới của `q` cắt ngang qua thân đứng của `D` (và tại cổ nối đỉnh bụng `D`), tạo chiều sâu lớp trên–dưới (over/under) cực kỳ gọn mắt.
- **Lỗi cấm gặp (QA `0.25x`):** Cả 2 khoang âm của `D` và `q` phải giữ thông thoáng xuyên suốt; khe cắt phải là hình học path cắt thật (không phủ vệt trắng giả).

### Ca 3 — `SJ` → `ZIMA BLUE` (Bar) | `12.75s – 17.50s`
- **Tên cơ chế:** **Cradle-Loop Interweave** *(Chồng trục dọc → mở móc đáy chữ thứ 2 thành vòng cung chữ U thanh mảnh ôm trọn và đan xuyên chữ đầu)*.
- **Diễn biến chi tiết từng nét:**
  - **Đặt chữ (`14.10s–14.40s`):** `S` và `J` trượt ngang chồng gần như đồng trục dọc; móc đáy của `J` hạ thấp hơn đáy `S` một biên độ vừa đủ để tạo đường viền bọc ngoài. Giữ hold `14.40s–14.90s`.
  - **Biến chất liệu & Đan vòng (`14.90s–15.20s`):**
    - Toàn bộ khối dày `SJ` thu mảnh nhanh trong `0.30s` sang phong cách thư pháp mảnh–đậm bay bổng.
    - Nét chéo thân `S` giữ độ dày làm trục nhấn thị giác; 2 đầu cong `S` vuốt mảnh.
    - Móc `J` kéo cao lên bên trái thành vòng chữ `U` mảnh **ôm sát lấy bụng dưới của `S`**, tạo cảm giác hai đường cong lồng vào nhau như ly rượu/dải lụa; đỉnh phải của `J` loe nhẹ thành serif loa kèn sắc nhọn.
    - Giữ khe trắng mảnh tách lớp ở điểm cung trái của `J` giao với bụng dưới `S`.
- **Lỗi cấm gặp (QA `0.25x`):** Hai cung đáy đồng tâm của `S` và `J` phải giữ khoảng cách khe đều đặn, không dính chập vào nhau hoặc gãy eo chữ `S`.

### Ca 4 — `QX` → `QIAO XIANG` (Nail) | `17.75s – 22.75s`
- **Tên cơ chế:** **Concentric-Cross Crown & Wave Tail** *(Chồng đồng tâm chữ vòng + chữ chéo → mở serif đỉnh vương miện + phân hóa nét chéo đậm/mảnh + uốn đuôi sóng)*.
- **Diễn biến chi tiết từng nét:**
  - **Đặt chữ (`19.20s–19.45s`):** `Q` và `X` trượt nhanh chồng **đồng tâm tuyệt đối** (`X` nằm lọt giữa vòng tròn `Q`, hai chân trên `X` nhô lên trên đỉnh `Q`). Giữ hold dài `0.75s` (`19.45s–20.20s`).
  - **Biến chất liệu (`20.20s–20.60s`):**
    - Hai đỉnh trên của `X` mở ngang thành serif dài phẳng tạo hình dáng vương miện/chiếc cốc cao cấp.
    - Hai nét chéo của `X` phân hóa rõ: nét chéo chính `\` giữ dày đan cắt xuyên qua vòng `Q` (có khe trắng stencil tách lớp với vòng `Q`), còn nét chéo phụ `/` rút mảnh thành hairline.
    - Đuôi thẳng dưới-phải của `Q` uốn mềm thành **nét sóng vểnh nhẹ sang phải** tạo chất nữ tính cho ngành làm đẹp/nail.
- **Lỗi cấm gặp (QA `0.25x`):** 4 khoang nhỏ bên trong vòng `Q` bị `X` chia ra phải giữ biên sắc, không bị bệt đen ở tâm giao nhau.

### Ca 5 — `CJ` → `XJJIE BEAUTY` (Thẩm mỹ) | `23.50s – 28.50s`
- **Tên cơ chế:** **Diagonal Cradle + Teardrop Terminal Morph** *(Ghép lệch chéo ôm cung → chuyển Serif mềm mại → biến 2 đầu mút thành giọt nước đối ứng)*.
- **Diễn biến chi tiết từng nét:**
  - **Đặt chữ (`24.80s–25.10s`):** `C` dịch nhẹ lên-trái, `J` dịch xuống-phải theo trục chéo để móc đáy `J` lồng ngay dưới bụng dưới của `C` thành 1 bố cục vòng tròn khép hở mềm mại. Giữ hold `25.10s–25.60s`.
  - **Biến chất liệu & Tạo giọt nước (`25.60s–26.20s` — chậm `0.60s` cho mượt):**
    - Lưng trái chữ `C` giữ độ dày, vuốt mảnh dần về 2 đầu cung trên và dưới.
    - **Chi tiết đắt giá nhất:** Cả 2 đầu mút của chữ `C` (đầu trên-phải và đầu dưới-giữa) đồng thời **kéo cổ mảnh rồi phồng tròn thành 2 đầu giọt nước (teardrop terminal)** cực kỳ nữ tính, hướng đối ứng nhau.
    - Thân đứng của `J` rút gọn sắc mảnh, mọc thanh serif ngang tinh tế nằm ngay dưới giọt nước trên của `C`, còn móc đáy `J` vuốt mảnh ôm cong đều theo đường viền ngoài đáy `C`.
- **Lỗi cấm gặp (QA `0.25x`):** Cổ nối từ cung mảnh sang bầu giọt nước phải đạt tiếp tuyến mượt G1, không bị gãy góc hay méo hình tròn của giọt nước.

### Ca 6 — `CR` → `CARINO FEMALE BAG` (Túi xách nữ) | `28.50s – 34.00s`
- **Tên cơ chế:** **Stem-Hug Italic Stencil** *(Chữ cong trượt ôm trục đứng chữ thứ 2 → nghiêng nhẹ kiểu thời trang Ý + cắt khe stencil tại giao điểm trục)*.
- **Diễn biến chi tiết từng nét:**
  - **Đặt chữ (`30.10s–30.35s`):** `C` trượt sang phải **ôm xuyên qua thân đứng của `R`** (lưng `C` nhô sang trái, hai đầu `C` lấn nhẹ qua bên phải thân `R`). Giữ hold `30.35s–31.00s`.
  - **Biến chất liệu & Nghiêng Italic (`31.00s–31.40s`):**
    - Toàn bộ cụm `CR` **nghiêng nhẹ sang phải** tạo dáng thanh thoát kiểu thương hiệu túi xách/thời trang cao cấp.
    - Chuyển sang Serif tương phản cao (mở chân serif đáy thân `R`, vuốt chân chéo `R` cong mềm vểnh ra ngoài).
    - Tách **khe cắt trắng stencil sắc nét** tại vị trí thân đứng `R` cắt ngang cung trên và cung dưới của `C`, kèm 1 khe cắt nhỏ ngay góc nối chân chéo `R` với bụng `R`.
- **Lỗi cấm gặp (QA `0.25x`):** Góc nghiêng giữa `C` và `R` phải đồng bộ tuyệt đối; độ rộng khe cắt không bị mất khi thu nhỏ lockup ở `32.25s–32.60s`.

### Ca 7 — `AROFDIEM` (`RA` → `R` → `P` → `P` Serif → `o—` → `R/A` → `AROFDIEM`) | `0.00s – 4.80s`
- **Tên cơ chế:** **Intermediate Core Glyph Reduction + Multi-Layer Calligraphic Weaving** *(Rút về chữ lõi trung gian sạch nhất → nâng cấp chất liệu chữ lõi → mọc chi tiết trang sức neo thân → vẽ đan chữ thứ 2 thành nét kiêm nhiệm)*.
- **Diễn biến chi tiết từng tiểu pha (`0.10s`):**
  1. `0.00s–0.25s`: `R` và `A` Sans-serif đậm trượt ngang từ 2 biên vào tâm tạo cụm `RA`; `0.25s–0.60s`: hold đọc chữ.
  2. `0.60s–0.80s` (**Nhường sân**): `A` mờ rút nhanh trong `0.15s` trong khi `R` trượt nhẹ vào đúng tâm khung hình.
  3. `0.80s–1.15s` (**Rút chữ lõi trung gian**): Chân chéo dưới-phải của `R` rút sạch lên vào bụng chữ, biến `R` thành chữ lõi **`P`** Sans-serif đậm; giữ hold ngắn `1.15s–1.40s`.
  4. `1.40s–1.80s` (**Lột xác chất liệu trên chữ lõi**): `P` Sans dày morph sang **`P` Serif thư pháp**: bụng tròn mở rộng và mảnh rút thành hairline sắc, thân đứng giữ dày ở giữa nhưng **chân trụ kéo dài uốn vểnh mũi nhọn sang trái**, đỉnh trụ mở serif ngang nhỏ sang trái.
  5. `1.90s–2.40s` (**Mọc chi tiết trang sức neo thân**): Từ chính mép giữa thân đứng `P`, một thanh ngang hairline mọc dần sang trái (`2.10s–2.30s`) rồi nở thành **vòng tròn hở tinh xảo (`o—`)** tại đầu mút trái (`2.30s–2.40s`).
  6. `2.50s–3.00s` (**Đan nét kiêm nhiệm**): Từ phía trên-trái thân `P`, vòm chữ **`A`** vừa cuộn ngược lên tạo móc nhọn đầu chim/lá, vừa lao một mạch xuyên qua thân đứng `P` kéo dài xuống-phải thành **chân chéo nhọn vểnh của chữ `R`** — một đường nét duy nhất hoàn thiện đồng thời cả 2 chữ `R` và `A`!
  7. `3.25s–3.50s`: Thu nhỏ toàn cụm monogram về lockup; `3.55s–4.80s`: hiện wordmark serif `AROFDIEM` nguyên cụm và hold cuối.

---

## 4. Thiết kế "Bộ Não Tự Suy Nghĩ Ý Tưởng" (Codex Ideation Decision Tree)

Đây là phần cốt lõi Codex phải đóng gói vào `skills/mycky-logo-motion/references/ideation-playbook.md` để về sau **khi bạn chỉ vứt `(chữ thường + logo cách điệu mới)` vào**, Codex tự suy luận đúng phương pháp thay vì làm rập khuôn 1 kiểu:

### Bước 1 — Ma trận tự chẩn đoán hình học (Diff Anatomy)
Codex tự đặt 7 câu hỏi lên ảnh logo đích trước khi đề xuất ý tưởng:
1. **Có trục đứng/chéo dùng chung giữa 2 chữ không?** *(VD: `ML`, `HB`, `NE`, `PR`)* → Kích hoạt nhánh **Tổ hợp Giao cắt dùng chung trục** (`ML`: chồng trục → đổi Serif → xẻ khe dọc ở tiểu pha sau).
2. **Hai chữ có lồng lệch tầng hoặc ôm trục nhau kèm khe trắng phân lớp không?** *(VD: `DQ`, `CR`, `BP`, `CD`)* → Kích hoạt nhánh **Lồng lệch / Ôm trục + Cắt khe Stencil** (`DQ`, `CR`: đặt nhanh → hold rõ → morph + cắt khe path thật).
3. **Có 1 chữ mang cung tròn/móc đáy ôm bọc lấy chữ kia không?** *(VD: `SJ`, `CJ`, `GU`, `OQ`)* → Kích hoạt nhánh **Cradle-Loop Interweave** (`SJ`) hoặc **Diagonal Cradle** (`CJ`).
4. **Logo có 1 chữ vòng tròn bao quanh chữ chéo/thẳng đồng tâm không?** *(VD: `QX`, `OX`, `OA`, `GH`)* → Kích hoạt nhánh **Concentric-Cross** (`QX`: chồng đồng tâm → xòe serif đỉnh + uốn đuôi).
5. **Hai chữ lồng ghép quá phức tạp, có thể rút về 1 chữ lõi chung rồi mới đan chữ thứ 2 vào không?** *(VD: `RA → P`, `BR → P`, `MK → K`, `EA → F`)* → Kích hoạt nhánh **Rút lõi & Đan nét kiêm nhiệm** (`AROFDIEM`: rút về chữ lõi → đổi chất liệu chữ lõi → mọc chi tiết nhỏ → vẽ đan nét thứ 2).
6. **Đầu mút/đuôi nét có giọt nước, lá, mỏ chim, vòng tròn hở, vương miện hay hình ẩn khoang âm không?** → Tách thành **tiểu pha chi tiết riêng** (như giọt nước `CJ`, vòng tròn hở `o—` của `AROFDIEM`, đuôi sóng `QX`, hoặc khoang âm hình ẩn).
7. **Logo có đối xứng gương hoặc module lặp 100% (chứng minh bằng overlay tĩnh) không?** → Chỉ khi chứng minh khớp tĩnh mới kích hoạt nhánh **Lật gương / Xoay / Radial Clone** (`F21–F26`, `F40`).

### Bước 2 — Định dạng đầu ra bắt buộc khi Codex lên ý tưởng cho bạn
Mỗi lần bạn vứt `(chữ thường + logo cách điệu)` vào, Codex phải trả về **3–5 phương án khác hẳn cơ chế nhau**, mỗi phương án trình bày đúng khung sau để bạn duyệt trong 10 giây:
- **Tên phương án + Chuỗi mã công thức (`Fxx + Fyy + ...`)**
- **Nhịp đề xuất (4–6 pha kèm ước lượng giây):** Entry → Hold → Placement/Rút lõi → Hold → Morph → Chi tiết đắt giá → Lockup.
- **Bản đồ nét nguồn → đích:** Nét nào giữ trục, nét nào mảnh đi, nét nào tách khe/kiêm nhiệm.
- **Lý do hợp với logo này (điểm đắt giá)** & **Rủi ro kỹ thuật cần soi `0.25x`**.

---

## 5. Checklist đầu việc Codex phải tự thực thi & đẩy lên GitHub

1. **Tự kiểm chứng 2 video mẫu bằng script sẵn có:**
   - Chạy `python scripts/timeline_evidence.py` và `python scripts/logo_lab.py reference --window ...` trên cả 2 file `.mp4` gốc để khóa chính xác từng mốc PTS và frame chuyển pha của 7 ca.
2. **Cập nhật `skills/mycky-logo-motion/references/formulas.json`:**
   - Giữ nguyên `F01–F42`, mở rộng thêm các công thức mới rút ra từ 7 ca trên (gắn rõ `evidence` là PTS đo thực tế từ 2 video mẫu, không commit video gốc vào repo).
3. **Tạo `skills/mycky-logo-motion/references/ideation-playbook.md`:**
   - Đóng gói đầy đủ **Bảng nhịp vi mô**, **7 câu hỏi chẩn đoán Diff Anatomy**, **Cây quyết định chọn cơ chế**, **Định dạng đề xuất 3–5 ý tưởng**, và **2 prompt mẫu** (1 prompt lên ý tưởng, 1 prompt chốt triển khai MP4).
4. **Cập nhật `SKILL.md`, `references/production-casebook.md`, `README.md`:**
   - Trỏ thẳng từ đầu `SKILL.md` tới `ideation-playbook.md` khi người dùng thả `(chữ thường + logo cách điệu)` để xin ý tưởng.
   - Bổ sung bảng công thức mới vào Mục 5 của `SKILL.md` và ghi đầy đủ 7 ca (`ML`, `DQ`, `SJ`, `QX`, `CJ`, `CR`, `AROFDIEM`) vào `production-casebook.md`.
5. **Thêm test & kiểm tra toàn bộ repo:**
   - Bổ sung unit test trong `scripts/self_test.py` kiểm tra tính hợp lệ của `formulas.json` mở rộng và liên kết `ideation-playbook.md`.
   - Chạy pass 100%: `self_test.py`, `test_timeline_evidence.py`, `test_precision_raster.py`, `test-precision-motion.cjs`.
6. **Commit sạch & Push lên GitHub:**
   - Chạy `git status` xác nhận **0 file `.mp4`, 0 ảnh logo/frame khách hàng** bị stage.
   - `git commit` rõ ràng và `git push` lên `nguyenlinh081504-star/mycky-logo-motion`.

---

## 6. Lệnh giao việc Copy–Paste thẳng cho Codex

Đặt file `CODEX_STUDY_AND_UPGRADE_BRIEF.md` này cùng 2 video mẫu vào 1 thư mục (ví dụ `D:/study/mycky-upgrade/`), mở Codex trong thư mục repo `mycky-logo-motion` và dán nguyên đoạn lệnh sau:

```text
Đọc kỹ file `CODEX_STUDY_AND_UPGRADE_BRIEF.md` và dùng các script sẵn có trong repo `mycky-logo-motion` (`scripts/timeline_evidence.py`, `scripts/logo_lab.py`) để TỰ đo lại chính xác PTS, frame chuyển pha và cơ chế biến hình của cả 2 video mẫu trong thư mục `D:/study/mycky-upgrade/` (6 ca Phương pháp Tổ hợp Giao cắt: ML, DQ, SJ, QX, CJ, CR và ca AROFDIEM).

Sau khi tự kiểm chứng xong bằng frame thực tế, hãy nâng cấp trực tiếp repo `nguyenlinh081504-star/mycky-logo-motion`:
1. Mở rộng `skills/mycky-logo-motion/references/formulas.json` (giữ nguyên F01–F42) thêm đầy đủ các công thức mới rút từ 7 ca trên với mốc PTS thực tế bạn tự đo được (bao gồm: chồng chung trục xẻ khe dọc ML, lồng lệch cắt khe stencil DQ, ôm vòng đan nét SJ, chồng đồng tâm vương miện/đuôi sóng QX, ghép lệch giọt nước terminal CJ, ôm trục nghiêng italic stencil CR, và chuỗi rút chữ lõi trung gian + Sans→Calligraphic Serif + thanh ngang vòng tròn hở + đan nét kiêm nhiệm AROFDIEM).
2. Tạo `skills/mycky-logo-motion/references/ideation-playbook.md` đóng gói trọn vẹn Bảng nhịp vi mô, 7 câu hỏi chẩn đoán Diff Anatomy, Cây quyết định chọn cơ chế và chuẩn trình bày 3–5 phương án để về sau mỗi khi tôi chỉ vứt vào (chữ thường + logo cách điệu mới), bạn có thể tự suy nghĩ và đề xuất cách biến hình phù hợp nhất với đúng cấu trúc logo đó.
3. Cập nhật `SKILL.md` (trỏ thẳng vào `ideation-playbook.md` và thêm bảng công thức mới), bổ sung 7 ca vào `references/production-casebook.md`, cập nhật `README.md`.
4. Thêm unit test kiểm tra catalog mới và `ideation-playbook.md` vào `scripts/self_test.py`, rồi chạy pass toàn bộ test (`self_test.py`, `test_timeline_evidence.py`, `test_precision_raster.py`, `test-precision-motion.cjs`).
5. Kiểm tra `git status` đảm bảo KHÔNG commit file `.mp4` hay ảnh/logo gốc lên repo công khai, sau đó tạo commit sạch và `git push` thẳng lên GitHub.
```