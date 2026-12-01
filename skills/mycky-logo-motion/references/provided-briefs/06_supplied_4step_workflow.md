# Đặc Tả Mở Rộng Tri Thức & Thuật Toán Thực Thi 4 Bước Cho Codex (`mycky-logo-motion`)

> **Mục đích:** Nâng cấp `nguyenlinh081504-star/mycky-logo-motion` từ bộ tra cứu 31 ca mẫu thành **hệ thống tư duy đạo diễn logo motion toàn diện**, gồm 2 phần gắn kết nhau:
> 1. **Mục 0 trong `references/ideation-playbook.md`:** Thuật toán thực thi 4 bước có ngưỡng số OpenCV `IoU`, tách nét màu, bảng luật `IF → THEN`, thang điểm 100đ và công thức tọa độ `1080×1920 @ 60fps`.
> 2. **File tri thức mới `references/motion-knowledge-atlas.md`:** Mở rộng kiến thức cho **8 họ logo thực chiến ngoài 31 ca mẫu** (3 chữ, dấu tiếng Việt, đa màu/gradient, khung huy hiệu, biểu tượng tự nhiên, chữ ký, âm bản, kiến trúc), **DNA nhịp theo 6 ngành hàng**, **bảng chẩn đoán & sửa 10 lỗi kỹ thuật kinh điển**, và **4 định luật toán học chống lỗi hình học**.

---

## PHẦN A — Thuật toán 4 bước chèn vào đầu `skills/mycky-logo-motion/references/ideation-playbook.md`

### BƯỚC 1 — GIẢI MÃ LOGO & TÁCH NÉT (5 thao tác đo có ngưỡng số)
1. **Tách 3 cụm bằng chiếu mực trục Y (`row_sum == 0`):** Tách chính xác `ink bbox` của **Icon**, **Wordmark**, **Slogan** (xử lý đúng kênh alpha RGBA, không biến nền trong suốt thành đen). Đọc Wordmark để xác định **chữ cái ứng viên**.
2. **Đo đối xứng tĩnh trên riêng vùng Icon (thử dịch tâm `dx, dy ∈ [-15, +15] px`):**
   - `IoU(Rotation Z 180°) ≥ 0.70` → **Hệ V (1 chữ nhân bản xoay 180°)** (`≥ 0.95`: đối xứng cứng; `0.70–0.95`: đối xứng quang học → bắt buộc dùng **Optical Contour Settle** ở `20%` cuối như `REPKA BEAUTY`).
   - `IoU(Mirror Flip Y) ≥ 0.70` → **Hệ V (1 chữ lật gương trục đứng)** (`BOHEMIA`, `JINGMEIQI`).
   - `IoU(Rotation Z 90° / 120° / 45°) ≥ 0.70` → **Hệ VI (Radial `k = 4 / 3 / 8`)**.
   - Tất cả phép lặp `< 0.55` → **Hệ IV (1 chữ đơn)** hoặc **Hệ I / II / III (2–3 chữ ghép)**.
3. **Đo giải phẫu tự động:**
   - `cv2.findContours(..., RETR_CCOMP)` đếm lỗ kín (`parent != -1`): `2 lỗ dọc` (`B`) → bắt buộc giữ 3 contour độc lập (`outer + upper_hole + lower_hole`); `1 lỗ` (`P, R, D, O, Q, A`) → 2 contour; `0 lỗ` → 1 contour mở khe.
   - Chiếu `col_sum` tìm 1 trụ chung (`ML`, `TR`) hay 2 trụ song song cách khe `gap` (`JB`: khe `43 px`).
   - `cv2.distanceTransform` lấy `stroke_max` chọn chữ Sans nguồn cùng trọng lượng nét.
4. **Tách nét theo dòng chảy tô-pô (Topological Stroke Split) — CẤM cắt ngang/dọc theo bbox:**
   - *Logo lặp đối xứng:* Tách đúng **1 đường nét liền mạch đọc ra nguyên dáng chữ cái gốc** (VD `REPKA BEAUTY`: tách **chữ `R` đứng bên phải** gồm bụng trên-phải + cánh lá + eo ngang + chân chéo dưới-phải; **cấm cắt ngang `y = 292`** thành mảnh chữ `D` bẹp), rồi kiểm chứng ngược bằng cách xoay/lật mảnh đó xem có khớp phần còn lại không.
   - *Logo 2–3 chữ ghép:* Phân rõ **(a) nét riêng chữ 1**, **(b) nét riêng chữ 2**, **(c) vùng giao cắt / cầu dùng chung** (khóa rõ `over/under` hoặc geometric union).
5. **Xuất ảnh kiểm chứng 3 ô (`stroke_split_debug.png`):** `Logo gốc (Đen)` | `Chữ/Module 1 (Đỏ)` | `Chữ/Module 2 (Xanh)`. Tự kiểm tra bằng mắt: mảnh Đỏ và mảnh Xanh phải đọc rõ chữ, không mẩu rác → đạt mới sang Bước 2.

### BƯỚC 2 — CHỌN CA MẪU & PHƯƠNG ÁN (Bảng luật `IF → THEN` + Thang 100 điểm)
| Điều kiện hình học đo được ở Bước 1 | Mã `Fxx` & Clip mẫu BẮT BUỘC mở xem lại | Quy tắc thích ứng sang logo mới |
|---|---|---|
| `IoU(Flip Y) ≥ 0.70` + chung 1 trụ giữa | `F63` — `22_B_BOHEMIA.mp4` | Trục lật = tâm trụ; chỉ lật cánh/bụng, cấm nhân đôi trụ. |
| `IoU(Flip Y) ≥ 0.70` + 2 trụ song song khe `gap` | `F66` — `25_J_JINGMEIQI.mp4` | Trục lật = `x_edge ± gap/2` theo phía lật. |
| `IoU(Rot Z 180°) ≥ 0.70` + module nghiêng `θ_pre` | `F65` — `24_C_COSHECI.mp4` | Bắt buộc có pha `Pre-Rotate` `θ_pre` + Hold trước clone. |
| `IoU(Rot Z 180°) ≥ 0.70` + module đứng/eo chung | `F62/F64/F67` — `21_P`, `23_L1`, `26_L2` | `C_pivot = (A_orig + A_clone_target)/2`; thêm Optical Settle nếu `IoU < 0.95`. |
| `Radial k = 3 / 4` (`+120° / +90°`) | `F68–F70, F72–F73` — `27_S..32_W` | Pre-Place bán kính `R` → xoay nối đuôi (`~0.33s` cho `+90°`); sao tâm nở sau cùng. |
| `Radial k = 8` (`+45°`) | `F71` — `30_A_AIETC_LATY.mp4` | Pre-Place bán kính `R` → **Binary Doubling `1→2→4→8`** (`+180° → +90° → +45°`). |
| 1 chữ đơn không lặp | `F56–F61` — `15_e..20_H2` | Rút ruột (`M`), xẻ tia (`e`), bẻ mái + node (`H1`), lục giác + `>>` (`G`), xoay + lá (`Q`), sóng + âm bản (`H2`). |
| 2 chữ ghép: lồng khớp rõ ngay từ Sans | `F43–F48` + `F19/F02/F03/F17` — `01_ML..06_CR`, `JB` | Placement Sans + Hold → **Morph riêng từng chữ giữ khoang âm** → mở vòng/khe/giọt nước. |
| 2 chữ ghép: chung trục/cung + lược nét lớn | `F49–F54` — `09_TR..14_WD` | Vừa chập nét chung vừa đổi Serif → chạy nhịp lược nét/cắt cổ/mọc cung hairline. |
| 2 chữ ghép: morph chung quá rối nhưng có chữ lõi | `F55` — `07_AROFDIEM.mp4` | Nhường chữ phụ → rút chữ lõi → cách điệu lõi → mọc chi tiết → vẽ 1 nét xuyên thân kiêm 2 chữ. |

- **6 lỗi LOẠI THẲNG (0đ):** (1) Cắt ngang/dọc bbox mất dáng chữ; (2) Nhầm Z180° với Flip Y / ép clone khi `IoU < 0.70`; (3) Ép chập 1 trụ khi 2 chữ lệch chiều cao/khe trụ; (4) Sập khoang âm hoặc kéo nêm counter; (5) Xóa sạch 1 chữ đang rõ để vẽ lại từ đầu; (6) Crossfade/blur giấu morph, cộng alpha đậm kép, hoặc nhảy hình biên pha.
- **Thang chấm điểm (100đ):** Ancestry rõ dáng chữ giữa pha (**30đ**) + Topology sạch khoang/giao điểm (**30đ**) + Endpoint khớp 100% không nhảy hình (**25đ**) + Nhịp hợp ngành hàng `@mycky1508` (**15đ**). Luôn nêu rõ: *"Loại phương án A vì [lỗi]; chọn phương án B (gần clip X, điều chỉnh Y)."*

### BƯỚC 3 — CÔNG THỨC TÍNH TỌA ĐỘ & KHUNG 8 PHA (`1080×1920`, `60fps`)
- `s_hero = min(560.0 / icon_w_src, 520.0 / icon_h_src)` (tâm Hero `(540.0, 960.0)`).
- `s_lockup = 900.0 / full_lockup_w_src` (lề an toàn 2 bên đúng `90 px`, tâm Lockup `(540.0, 940.0)`, `shrink_ratio = s_lockup / s_hero`).
- **Khung chuẩn `5.20s` (`312 frames`):** Entry (`0.35s`, `smootherstep`) → Hold đọc (`0.50–0.55s`) → Placement + Hold (`0.35s + 0.40s`) hoặc Morph module đơn (`0.60s`) → Morph riêng / Xoay-Lật + Optical Settle (`0.60–0.70s`, `motion_progress(0.18)`) → Hold biểu tượng (`0.40–0.45s`) → Thu Lockup 1 parent matrix (`0.40s`) → Wordmark (`0.40s`, `dy=-14px`) + Slogan (trễ `0.25s`, `0.35s`, `dy=-10px`) + Hold cuối (`≥ 1.15s`).

### BƯỚC 4 — NGHIỆM THU BẢNG QA 20 KHUNG HÌNH & SỬA TRỰC TIẾP
- Trước khi xuất MP4 full, render bảng QA 20 khung phủ dày cửa sổ morph/xoay và 3 frame sát biên pha (`f_end - 1`, `f_end`, `f_end + 1`).
- Tự mở soi 4 lỗi: khoang âm bẹp, nấc độ dày chỗ nét mọc thêm, đậm kép alpha tại trục/eo chung, nhảy hình 1px tại biên pha. Sai đâu sửa ngay rồi render lại bảng QA tới khi sạch 100%, sau đó mới xuất MP4 H.264 High 4.2 `yuv420p` `faststart` và chạy `$tool qa`.

---

## PHẦN B — File tri thức mở rộng mới: `skills/mycky-logo-motion/references/motion-knowledge-atlas.md`

### 1. Chiến lược xử lý 8 Họ Logo Thực Chiến (ngoài 31 ca mẫu)

| Họ Logo | Đặc trưng nhận diện | Chiến lược biến hình chuẩn (Đúng) | Sai lầm cấm gặp |
|---|---|---|---|
| **A. 3 chữ cái ghép** (`NYX`, `LTT`, `K18`, `ARN`) | 3 ký tự lồng nhau hoặc chung nét chéo/trục | Chọn **1 chữ làm trụ neo** (thường chữ giữa hoặc chữ lớn nhất), 2 chữ biên tiến vào đối xứng hoặc nối tiếp từng nhịp; nếu có trục chéo chung thì rút nét trùng trước khi ghép (`F41`, `F42`). | Không morph đồng thời cả 3 chữ chồng lên nhau tạo cục đen hỗn loạn ở giữa pha. |
| **B. Logo có Dấu Tiếng Việt** (`Én`, `Trâm`, `Sắc`, `Bích`) | Có dấu thanh (`'`, `` ` ``, `?`, `~`, `.`) hoặc dấu mũ/móc (`â, ô, ê, ơ, ư, ă`) | Biến hình hoàn chỉnh thân chữ không dấu trước → **mọc hoặc thả dấu vào vị trí như 1 tiểu pha điểm nhấn riêng** (`0.20–0.30s`); nếu dấu được cách điệu thành cánh chim/lá/vương miện thì uốn đúng từ dấu gốc. | Cấm gộp dấu vào thân chữ làm kéo sợi dây nối giả; cấm làm mất hoặc mờ dấu khi thu lockup. |
| **C. Đa màu & Chuyển sắc Gradient** (`Meduskin`, `HOST`, `Energy loop`) | Logo nhiều màu hoặc chuyển sắc | **Hình Trước — Màu Sau (Geometry First, Color Second):** Thực hiện toàn bộ Entry → Placement → Morph trên 1 màu đơn sắc (đen hoặc màu đậm chủ đạo) để mắt tập trung vào logic nét; chỉ quét chuyển sang màu thương hiệu/gradient trong `0.35–0.50s` ngay sau khi hình khối hoàn chỉnh. | Không vừa đổi màu cầu vồng vừa morph hình gây phân tán mắt và lộ viền mờ giữa các mảng màu. |
| **D. Khung bao / Huy hiệu / Con dấu** (Circle, Shield, Crest) | Chữ/monogram nằm trong khung tròn, khiên, hình vuông, vương miện | **Lõi Chữ Trước — Khung Bao Sau:** Hoàn thiện monogram lõi ở tâm trước → sau đó mới vẽ nét khung bao chạy 1 chiều theo LUT arc-length (`F27`, `F39`) hoặc mở đôi đối xứng từ trục dọc/ngang. | Không cho khung xuất hiện trước rồi nhét chữ vào sau (trừ khi chữ mọc trực tiếp từ chính cạnh khung). |
| **E. Biểu tượng tự nhiên + Chữ** (Hoa sen, Cánh chim, Giọt nước, Tách cà phê, Lá) | Có yếu tố hữu cơ gắn vào hoặc đi kèm chữ | • Nếu biểu tượng mọc từ đầu/đuôi chữ (`QUIER`, `REPKA`): uốn tiếp tuyến G1 mượt từ nét chữ.<br>• Nếu biểu tượng tách rời phía trên chữ: hoàn thiện chữ trước rồi vẽ 1 nét (draw-on) hoặc nở đối xứng biểu tượng sau. | Không dán ảnh biểu tượng fade-in đột ngột không có liên kết với nhịp chuyển động của chữ. |
| **F. Chữ ký / Thư pháp liên mạch** (Signature, Script, Monoline) | Dòng nét viết tay uốn lượn liên tục | **Không dùng point-morph từng chữ rời**; dùng **Draw-On theo LUT arc-length đúng thứ tự và tốc độ bút viết tay** (nét xuống chậm đậm, nét lên nhanh mảnh), dùng mặt nạ tim nét hẹp tại giao điểm để không lộ sớm nét sau (`F28`). | Không quét mask ngang từ trái sang phải (wipe) làm nét vòng ngược hiện sai chiều bút. |
| **G. Chính–Phụ hình (Negative Space)** | Chữ hoặc biểu tượng đọc được nhờ khoảng trắng bị bao quanh | Dựng rõ hình chữ dương trước → bọc mảng hoa văn/hình khối bao quanh (đã trừ sẵn miền chữ) → rút dần coverage chữ gốc để khoảng trắng âm tự bật ra sắc nét (`SHANGHUAJIAO` `F61`). | Không tô đè màu trắng lên chữ thay vì trừ miền hình học (sẽ hỏng ngay khi đổi màu nền). |
| **H. Kiến trúc / Hình học / Công nghệ khối đặc** | Cạnh thẳng, góc vát 45°/60°, khe cắt sắc, khối khỏe | Nhịp dứt khoát (`0.25–0.40s`), tách khe chéo trước rồi duỗi đường cong thành cạnh thẳng (`WD` `F54`), nhân bản cục bộ vạch tốc độ (`GDO` `F60`), khắc rãnh mạch node (`HOST` `F57`). | Không dùng đường cong uốn éo mềm rũ hay easing chậm rề rà của ngành mỹ phẩm/spa. |

---

### 2. DNA Nhịp & Easing theo 6 Ngành Hàng (chuẩn thẩm mỹ `@mycky1508`)

| Ngành hàng | Thời lượng Morph chuẩn | Easing ưu tiên | Ngôn ngữ chi tiết đặc trưng |
|---|---|---|---|
| **Mỹ phẩm / Spa / Trang sức** (`REPKA`, `AROFDIEM`, `CJ`, `AR`) | `0.55s – 0.70s` | `motion_progress(ramp=0.22)` (êm 2 đầu) | Tương phản đậm–mảnh hairline, giọt nước, vòng tròn hở `o—`, xoay 180° mượt, hoa 4 cánh + sao tâm. |
| **Thời trang / Túi xách / Kiến trúc** (`JB`, `CR`, `ML`, `L2`) | `0.40s – 0.55s` | `smootherstep` / `motion_progress(0.18)` | Trụ song song sắc nét, khe cắt stencil, xẻ khe dọc trục chung, nghiêng italic gọn gàng, hold rõ. |
| **Công nghệ / Nhà thông minh / App** (`Energy loop`, `HOST`) | `0.30s – 0.45s` | `motion_progress(ramp=0.14)` (sắc, nhanh) | Rãnh mạch điện tử + chấm node, nan tia xuyên tâm, đổ gradient công nghệ sau khi khóa hình. |
| **Thể thao / Bar / Cà phê cá tính** (`WD`, `GDO`, `SJ`) | `0.25s – 0.40s` | `smootherstep` nhanh, dứt khoát | Gãy góc đa giác/tam giác, nhân bản cục bộ vạch tốc độ `>>`, khe chéo mạnh. |
| **Khách sạn / Cưới hỏi / Huy hiệu** (`BOHEMIA`, `SHANGHUAJIAO`) | `0.45s – 0.65s` | `motion_progress(ramp=0.20)` | Lật gương Y đối xứng cánh bướm, hoa văn bọc tròn đảo âm bản, thu lockup cân đối trang trọng. |
| **F&B / Thiên nhiên / Organic** (`QUIER`, `Én`, `LYT Coffee`) | `0.50s – 0.65s` | `motion_progress(ramp=0.20)` | Xoay mềm mở khe lá, tiếp tuyến G1 mượt, vẽ nối ligature 1 nét liền mạch. |

---

### 3. Bảng Chẩn Đoán & Sửa 10 Lỗi Kỹ Thuật Kinh Điển (Troubleshooting Playbook)

| # | Triệu chứng thấy trên bảng QA | Nguyên nhân gốc | Cách sửa trực tiếp trong code |
|---|---|---|---|
| 1 | Khoang bụng `B/P/R/O` bị bẹp hoặc kéo nêm nhọn ở giữa pha | Ghép landmark bằng global `min(x,y)` hoặc không tách riêng outer/hole | Tách riêng `outer` + từng `hole` bằng `RETR_CCOMP`, neo 4 góc semantic đồng nghĩa (CW) trên từng contour, render `even-odd` compound fill. |
| 2 | Mảnh trung gian trông bẹp, cụt, không đọc ra chữ gốc | Cắt ngang/dọc theo khung bbox (`y_mid` / `x_mid`) | Tách lại theo dòng chảy tô-pô của 1 chữ hoàn chỉnh (như `REPKA` tách chữ `R` đứng bên phải), kiểm chứng bằng `stroke_split_debug.png`. |
| 3 | Nét mọc thêm bị **nấc độ dày** tại điểm nối (như lỗi `f123` của `JB`) | Cho nhánh phụ mọc quá sớm khi đầu nét cha còn đang dày | Trì hoãn mốc bắt đầu draw-on nhánh phụ đến khi `|w_parent - w_branch| ≤ 2px` (VD `q > 0.42`), khớp đúng tâm tiếp tuyến tại điểm nối. |
| 4 | Vùng giao điểm / thanh eo chung bị **đậm đen gấp đôi** | Vẽ 2 layer bán trong suốt chồng lên nhau (cộng alpha) | Render tất cả nét trên cùng 1 canvas 2× supersampled bằng **geometric union (`np.maximum`)** rồi mới downsample `INTER_AREA`. |
| 5 | Bị **nháy rìa / nhảy hình 1px** tại biên Morph → Hold (`f_end → f_end+1`) | Khác hệ raster (polygon vs ảnh gốc) hoặc lệch contour cuối | Dùng chung 1 hệ rasterizer/tọa độ, hoặc thêm **Optical Contour Settle** ở `15–20%` cuối pha để `IoU(f_end, target) ≥ 0.995`. |
| 6 | Nửa đối xứng bị **lộn ngược trên–dưới** | Nhầm `Rotation Z +180°` với `Mirror Flip Y 0→180°` | Chạy test tĩnh `IoU(rot180)` vs `IoU(flip_y)` ở Bước 1.2 trước khi code; khóa cứng phép nào đạt `IoU ≥ 0.70`. |
| 7 | Hai chữ `C` nghiêng xoay 180° ra hình `O` thay vì `S` (`COSHECI`) | Thiếu pha `Pre-Rotate` góc `θ_pre` trước khi clone | Thêm pha xoay góc `θ_pre` + Hold ngắn `0.25s`, spawn clone từ snapshot đã xoay nghiêng. |
| 8 | Xoay đa bậc `k=3,4,8` bị dính cục ở tâm màn hình | Quên pha `Pre-Place` đẩy module đơn ra bán kính quỹ đạo `R` | Đo vector $\vec{r}_0 = C_{\text{mod0}} - C_{\text{pivot}}$ từ ảnh đích, thêm pha `Pre-Place` (`0.26–0.34s`) trước khi spawn cánh đầu tiên. |
| 9 | Nét hairline mỏng bị **đứt đoạn / răng cưa** khi thu lockup | Render trực tiếp 1× hoặc không dùng `INTER_AREA` | Render nội bộ `2×` (hoặc `4×` nếu nét `< 3px` ở đích) rồi hạ độ phân giải bằng `cv2.INTER_AREA`, tuyệt đối không dùng Gaussian blur giấu lỗi. |
| 10 | Dấu chữ tiếng Việt hoặc chữ Cyrillic (`СФЕРА...`) bị mất nét nhỏ | Cắt nhầm bbox sát chữ hoặc ngưỡng nhị phân hóa quá gắt | Tách Wordmark/Slogan trực tiếp từ kênh alpha gốc giữ nguyên anti-aliasing mượt, không threshold cứng thành nhị phân 0/1. |

---

### 4. Bốn Định Luật Toán Học Chống Lỗi Hình Học
1. **Multi-Anchor Semantic Mapping:** Mọi phép morph đóng phải có ít nhất 4–6 mốc đồng nghĩa theo chiều CW trên từng contour độc lập (`outer` riêng, từng `hole` riêng).
2. **Width-Matched Branch Birth:** Mọi nét mọc thêm (`draw-on`) chỉ khởi phát khi độ dày tại điểm nối trên thân cha đã khớp độ dày nét nhánh (`|Δw| ≤ 2px`).
3. **2×–4× Supersampled Geometric Union:** Hợp nhất bằng `max(alpha)` trên lưới `2×–4×`, hạ mẫu `INTER_AREA` về `1080×1920`, không cộng alpha, không Gaussian blur.
4. **Zero-Jump Boundary (`IoU ≥ 0.995`):** Mọi chuyển pha Morph/Settle → Hold đều phải kiểm tra so khớp pixel trực tiếp giữa `f_end` và `f_end + 1`.

---

### 5. Sáu Quy Tắc Tiết Kiệm Token Mà Vẫn Thông Minh & Chính Xác Tuyệt Đối

Mục tiêu: **cắt 60–80% token thừa** (không đọc lan man, không mở ảnh lẻ tẻ, không render lại cả phim để mò lỗi) nhưng **giữ nguyên 100% độ chính xác hình học và thẩm mỹ**:

1. **Đọc theo nhánh, cấm đọc tràn lan (Branch-Scoped Loading):**
   - Không bao giờ đọc trọn `formulas.json` (73 công thức), `production-casebook.md` (54 KB) hay mở hết 31 clip mẫu trong 1 lượt.
   - Chạy Bước 1 đo xong `IoU` và số chữ → xác định **đúng 1 nhánh duy nhất** rồi chỉ mở đúng tài liệu & **1–2 clip mẫu gần nhất** của nhánh đó (VD: `IoU(rot180) ≥ 0.70` → chỉ mở `symmetry-math.md` + 1–2 clip v6; bỏ qua hoàn toàn v4/v5/v7 và `radial-math.md`).
2. **Gộp toàn bộ phép đo vào 1 script chạy 1 lần (Single-Shot Measurement):**
   - Gộp tách 3 cụm `row_sum`, đo `IoU` đối xứng, đếm lỗ `RETR_CCOMP`, đo `stroke_max`, tính `s_hero`/`s_lockup` và xuất ảnh `stroke_split_debug.png` vào **1 lệnh Python duy nhất** (in tối đa ~25 dòng số liệu gọn + 1 ảnh kiểm chứng).
3. **Soi lỗi bằng đúng 1 ảnh lưới QA 20 khung (Single Contact-Sheet QA):**
   - **Cấm** mở xem rời rạc 15–20 ảnh PNG đơn lẻ (tốn gấp 10× vision token) và **cấm** render full 312 frames nhiều lần để mò lỗi.
   - Luôn ghép 20 khung trọng điểm (pha khó + 3 khung sát biên pha `f_end-1, f_end, f_end+1`) vào **1 ảnh lưới duy nhất (`qa_contact.png`)**, soi 1 lần, gom toàn bộ lỗi thấy được rồi **sửa gộp trong 1 lượt**!
4. **Sửa đúng dòng lỗi, giữ nguyên phần đã đạt (Surgical Patching):**
   - Khi người dùng yêu cầu chỉnh 1 chi tiết (VD: sửa nấc nét ở `f123`, đổi tốc độ 1 pha), **chỉ sửa đúng đoạn code/hàm liên quan**; tuyệt đối không viết lại cả file `render_*.py`, không nghiên cứu lại concept, không cài lại thư viện đã có.
5. **Tách rạch ròi 2 chế độ: "Lên Brief" vs "Triển Khai MP4":**
   - Chưa chốt Brief → chỉ chạy đo tọa độ + `stroke_split_debug.png` + viết Master Brief, **không** render video thử sớm.
   - Đã chốt Brief → bỏ qua hoàn toàn bước brainstorm, chạy thẳng vào cửa sổ khó → QA 1 lưới → render full MP4.
6. **Bàn giao ngắn gọn, không in rác vào chat:**
   - Khi xong chỉ gửi đúng 1 file MP4 cuối + báo gọn 3–4 dòng xác nhận kỹ thuật (`1080×1920`, `60fps`, `nb_frames`, lỗi đã xử lý nếu có); không in lại source code dài vào khung chat.


---

## PHẦN C — Lệnh giao việc Copy–Paste thẳng cho Codex cập nhật lên GitHub

```text
Đọc kỹ file `CODEX_FINAL_UPGRADE_4STEP_WORKFLOW.md` và nâng cấp trực tiếp repo `nguyenlinh081504-star/mycky-logo-motion`:
1. Chèn toàn bộ PHẦN A (Mục 0 — Quy trình thực thi 4 bước có ngưỡng số OpenCV `IoU`, 5 thao tác giải mã & ảnh `stroke_split_debug.png`, bảng luật `IF → THEN` trỏ từng clip mẫu `reference-library-v4..v7`, bộ 6 lỗi loại thẳng + thang 100đ, công thức tính `s_hero`/`s_lockup`/khung 8 pha `60fps` và cổng QA 20 khung hình) vào ngay đầu file `skills/mycky-logo-motion/references/ideation-playbook.md` (giữ nguyên toàn bộ phần 10 nhánh, 4 luồng và đo đạc phía dưới).
2. Tạo file mới `skills/mycky-logo-motion/references/motion-knowledge-atlas.md` đóng gói trọn vẹn PHẦN B (8 Họ Logo Thực Chiến: 3 chữ, dấu tiếng Việt, đa màu/gradient, khung huy hiệu, biểu tượng tự nhiên, chữ ký, âm bản, kiến trúc; DNA Nhịp 6 Ngành Hàng; Bảng chẩn đoán & sửa 10 lỗi kỹ thuật kinh điển; 4 Định luật toán học chống lỗi hình học, và 6 Quy tắc tiết kiệm token mà vẫn chính xác: đọc theo nhánh, đo gộp 1 script, soi 1 lưới QA 20 khung, sửa đúng dòng lỗi, tách chế độ Brief/MP4) và liên kết file này từ cả `ideation-playbook.md` lẫn `SKILL.md`.
3. Cập nhật đoạn mở đầu `skills/mycky-logo-motion/SKILL.md` và `README.md` trỏ rõ vào Mục 0 `ideation-playbook.md` và `motion-knowledge-atlas.md`.
4. Bổ sung unit test trong `skills/mycky-logo-motion/scripts/test_study_catalog.py` kiểm tra sự tồn tại và liên kết của Mục 0 + `motion-knowledge-atlas.md`.
5. Chạy pass 100% toàn bộ test (`python scripts/self_test.py`, `python scripts/test_timeline_evidence.py`, `python scripts/test_precision_raster.py`, `node scripts/test-precision-motion.cjs`), tạo commit sạch và `git push` lên nhánh `main` của `nguyenlinh081504-star/mycky-logo-motion`.
```