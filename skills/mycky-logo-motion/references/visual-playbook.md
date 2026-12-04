# Visual playbook v2 — từ artwork đến chuyển động có logic

Đọc bài đúng họ hình học, **mở ảnh và xem video thật**, rồi dùng code tương ứng.
Không đọc tên công thức rồi tự viết lại một phép morph toàn silhouette. Các bài
B/KJ dưới đây là hình giáo dục tự dựng, không phải logo đích hay font thay thế.
Các video thương hiệu là tham chiếu nhịp/cơ chế; artwork khách mới luôn có quyền
quyết định hình học cuối. Không cam kết mọi logo đều có cùng một đáp án.

## Xem gì trước?

| Cấu trúc logo mới | Bài chạy được | Cơ chế catalog | Bất biến cần khóa |
|---|---|---|---|
| B/P/D/O có khoang âm | [video](../assets/lessons/counter.mp4), [ảnh](../assets/lessons/counter-middle.png) | F02/F08/F31 | outer và từng counter riêng; thân/cổ không sập |
| Hai chữ lồng, nối, đan; H có bridge | [video](../assets/lessons/interweave.mp4), [ảnh](../assets/lessons/interweave-middle.png) | F11/F16/F17/F18/F32 | glyph đầy đủ bên dưới; điểm nối chung; nét đè có owner |
| Một module + một clone quay | [video](../assets/lessons/clone.mp4), [ảnh](../assets/lessons/clone-middle.png) | F21/F22/F23/F26 | source=clone; original đứng yên; pivot và trục đúng |
| Nét cong/vòng được vẽ | [video](../assets/lessons/draw.mp4), [ảnh](../assets/lessons/draw-middle.png) | F27/F28/F29 | prefix arc-length, điểm bắt đầu gắn đúng trục |
| Nhiều module lặp thật | [video](../assets/lessons/radial.mp4), [ảnh](../assets/lessons/radial-end.png) | F04/F06/F24/F25/F40 | fit tĩnh mọi module; original không quay tùy tiện |
| N/A/R có nét phải giản lược | [video](../assets/lessons/retract.mp4), [ảnh](../assets/lessons/retract-middle.png) | F09/F10/F12/F18 | chỉ nét được giao rút/mỏng/fade; trụ không co theo |
| Đặt hai chữ vào icon trước morph | [video](../assets/lessons/placement.mp4), [ảnh](../assets/lessons/placement-middle.png) | F19 + họ morph phù hợp | position có owner; scale và geometry khóa trong pha đặt |
| H với bridge và O bao quanh | [video](../assets/lessons/hbridge.mp4), [ảnh](../assets/lessons/hbridge-middle.png) | F11 + F08 | bridge lấy hai điểm thật trên thân; O giữ outer/inner |
| S thường → module → 4 bản ghép | [video](../assets/lessons/sassembly.mp4), [ảnh](../assets/lessons/sassembly-middle.png) | F06 → F25 | hoàn tất lobe/waist/terminal trước clone; không bật module đích ra |

Mở [phòng thí nghiệm SVG](visual-lessons.html): chọn bài, kéo thanh thời gian,
bật/tắt màu phân vai. `window.renderAt(t,{lesson:'interweave',debug:true})`
seek ngược/xuôi cho cùng frame; không dùng timer để tạo trạng thái hình học.
Video là render từ chính SVG/code này, không phải video dựng AI hoặc frame
TikTok nội suy giả. Chúng dạy kỹ thuật; **không coi hình giáo dục là thẩm mỹ đích**.

## 1. Chuyển phân tích thành source cụ thể

Trước animation phải có 4 hình nội bộ:

1. **Artwork nguyên bản:** icon, accent, tên đúng nguồn và tỷ lệ; PNG phải xem
   trên nền phù hợp, không thấy hình đen trên nền trong suốt rồi đoán bừa.
2. **Glyph rời hoàn chỉnh:** mỗi chữ có đủ nét bị che/dùng chung. Tách pixel
   nhìn thấy không đủ; phục dựng tối thiểu theo ảnh chữ rời nếu có. Đánh dấu phần
   suy luận. Không thay bằng font gần giống. Có thể dùng skill logo-unweave khi có.
3. **Bản đồ màu theo anatomy:** stem, arm/bowl, hook/leg/tail, counter, bridge;
   không phải chia ảnh theo ô hoặc thành 50 mảnh cho dễ nội suy.
4. **Fit tĩnh đích:** lắp các glyph/module với pivot/transform cuối, so overlay
   với artwork. Phần nhìn thấy phải khớp; chỗ bị che có reconstruction riêng.

Nếu không dựng được hình tĩnh đúng thì chưa giải quyết được animation. Đừng
chạy full render và hy vọng easing sẽ làm ra đúng hình. Thiếu glyph nguồn thì
nói rõ inference hoặc hỏi asset đúng khi việc đó làm thay đổi thiết kế.

### Thẻ vai nét — ví dụ đã điền cho bài interweave

| Vai | Nguồn → đích | Được thay đổi | Phải giữ | Vùng giao |
|---|---|---|---|---|
| K-stem | thân trái dày → thân mảnh | width top/bottom quanh tim | tim thẳng, đầu/đáy khóa | cùng chữ K được union |
| K-arm | diagonal trên → arm mềm | hai biên cubic và tangent | gắn đúng nút stem | không mọc ra từ J |
| K-leg | diagonal dưới → ribbon | curve, taper có đích | đầu nối stem, chân ribbon | owner nét đè |
| J-hook | trụ + móc → hook kéo dài | biên móc, độ dày trụ | glyph J đầy đủ, thân không gợn | mask bởi K-leg + khe đan |

Tọa độ ví dụ cụ thể nằm trong `scripts/lesson-core.js`, `geometry.kj`.
Không lấy nguyên tọa độ này gắn cho KANJO hay logo khác. Đo source/target mới,
giữ lại **cấu trúc thuật toán**. SVG debug cho thấy trụ khóa; khe trắng được
tính cùng frame với ribbon, không được thêm vào sau khi morph xấu đã chạy qua.

## 2. Map landmark: nghĩa trước, số điểm sau

Mỗi section phải có: tên anatomy, hai endpoint source/target, corner/smooth,
tangent, profile dày–mỏng, đối tác junction và phase owner. Đi theo thứ tự:

1. Khóa tim và các mốc cấu trúc. Trụ thẳng ở cả hai đầu thì nội suy width/taper
   quanh tim, không cho control point chạy tự do ngang thân.
2. Các cung được nhận diện bằng điểm đầu/cuối/eo/cực trị; đặt handle theo tiếp
   tuyến thật. Mốc thẳng chuyển thành serif phải có quá trình phát triển từ đầu
   trụ, không là đỉnh nhọn kéo từ một điểm bất kỳ trên contour.
3. Chia theo mốc tương ứng, rồi mới resample arc-length trong section. Đủ điểm
   không sửa được mapping sai. Nếu phải đổi topology, thiết kế biến đổi cục bộ
   có owner/phase; không xem mọi outline là một vòng cùng số điểm.
4. Dùng cùng lệnh M/C/Z và cùng renderer từ q=0 đến q=1. Không mask raster ở
   đầu rồi thay path giữa chừng; không target swap ở 95%.
5. Render q=0,.1,…,1 để nhìn đường đi. Điểm chạy liên tục nhưng nét phình/gợn
   bất hợp lý vẫn fail. Sửa handle, mốc hoặc cách chia role trước khi sửa easing.

`interpolate()` trong lesson core chỉ nội suy geometry **đã được map đúng**.
Nó không nhận bitmap bất kỳ rồi tự hiểu glyph. `contractStem()` chỉ hợp cho trụ
thẳng/taper; không ép nó lên đoạn thư pháp cong thật của logo mới.
Không có họ nào phù hợp thì thiết kế role mapping mới từ artwork và kiểm đoạn
khó; không ép logo đó vào 42 công thức hoặc về một glyph mẫu.

## 3. Phương pháp cho từng họ, không học thuộc một chữ

### Khoang âm / bowl

Xem `counter.mp4`, màu viền phân biệt outer, counter trên/dưới. Ghép góc trong
thân với góc trong thân; eo với eo. Giữ cavity bằng compound path. Trong SVG
dùng evenodd, hoặc winding đúng nếu engine dùng nonzero. Không vẽ hình trắng
đè lên để giả hole vì sẽ sai nền/overlap/alpha. Không normalize counter độc lập
theo bbox riêng làm hai lỗ trượt khỏi thân.

### Đan chữ / junction

Xem `interweave.mp4`. Một chữ có thể bị che nhưng geometry đầy đủ vẫn phải liền.
Xác định nét nào ở trên và ở dưới cho **từng crossing**, không áp một mask toàn
icon. Mask giao cần đi theo nét owner hiện tại và độ rộng khe thật. Không cộng
alpha hai thân gây đậm kép; không dùng cleanup muộn để làm giữa phim thành cục
đen. H/bridge lấy endpoint từ hai thân đang morph, không tween rời ba thành phần.
Bài `hbridge.mp4` chạy chính cách này: `hState(q)` lấy điểm trên cubic trái/phải
bằng `cubicAt()`, rồi dựng bridge nối hai điểm hiện tại. Điểm debug theo thân
suốt tiến trình; không dùng đường lý tưởng độc lập để chứng minh render không
đứt. Kiểm trụ cũng phải sample từ chính cubic đang render.

### Module / clone / radial

Xem `clone.mp4` và `radial.mp4`; đối chiếu Sắc Son. Module hoàn thiện → hold →
căn góc nếu brief có → clone trùng → clone tới góc đích. Curve module không đổi
trong pha xoay. Góc unwrapped đơn điệu và một property owner. Kiểm 90° nếu flip
Y, 180° nếu half-turn Z. Bài clone là rotation Z, **không phải flip Y**. Số module,
trục, chiều và thứ tự phải lấy từ artwork/quan sát mới; không áp k=4 cho mọi logo.

`sassembly.mp4` có toàn chuỗi source S → module → hold → lắp, không chỉ đầu
vào là module đã xong. Các cubic upper lobe/waist/lower terminal ở
`sModulePath(q)` khớp đúng `modulePath` tại q=1; clone dùng lại path đó. Đây là
ví dụ stroke đều để thấy mapping; khách có dày–mỏng cần hai biên/filled outline.
`radialState(t,k)` hỗ trợ k khác 4 nhưng phải đặt duration ≥ `radialDuration(k)`;
laboratory sáu giây chỉ minh họa k=4, không coi sáu giây là đủ cho mọi k.

### Giản lược / draw-on

Xem `retract.mp4`: chỉ thanh phụ được rút hoặc mỏng quanh tim. Không bóp trụ để
giấu thanh. Fade chỉ hợp khi user/concept cho phép rõ, không phải giải pháp cho
morph không map được. Xem `draw.mp4`: tách prefix bằng arc-length và de Casteljau.
Nét thư pháp cần reveal trong miền bút, không lộ toàn silhouette ở các crossing.

### Placement / lockup

Xem `placement.mp4`: pha position không tự đổi scale/shape. Sau khi morph/lắp
đạt, icon + accent cùng một parent để shrink; giữ relative transform. Wordmark
dùng artwork gốc. Tránh crop cắt chân dài rồi “mọc lại” khi tới bố cục cuối.

## 4. Nhịp giống mẫu: đo các sự kiện, không sao chép độ méo

Trong `assets/lessons/references/` có video local mà user đã dùng tham chiếu:

- **Sắc Son:** morph S riêng → giữ module → lần lượt xoay/lắp → accent → thu → tên.
  Dùng làm chuẩn về quan hệ module/clone và nhịp. Không mượn silhouette S cho B/K.
- **Yến Chi:** hai chữ đi vào/đặt → nắn nét → lockup. So giai đoạn dày–mỏng và
  cảm giác chuyển sang serif. Đây là tài liệu quan sát, không chứng minh original
  control points hoặc source vector.

Đọc ledger `references/reference-video-ledger.json` để biết file, timecode và
giới hạn. Ảnh contact chỉ để tìm đoạn; phải phát đoạn tương ứng 1×/0,25×. Với
mẫu chuyển rất nhanh, đừng kéo giãn toàn contour ba giây thành cao su. Đo thời
gian entry/read hold/morph/module hold/assembly. Khi user muốn mềm nhưng gọn,
cắt thời gian chờ trước, chọn velocity ramp có plateau vận tốc hợp lý, không
đẩy toàn biến dạng vào 10% giữa clip. Geometry sạch mới rút duration.

## 5. Nghiệm thu khiến bản KANJO lỗi phải bị chặn

`KANJO_V1_TRIAL.mp4` là ca fail nội bộ, không phải video mẫu đạt. Qua frame:

- Khoảng 1,75–2,25s, chân K và móc J dính thành chân đen rộng.
- 2,50–3,75s, các trụ trở thành gợn, mấu và khối dày không có logic theo anatomy.
- 3,00–4,00s, crossing và negative space biến thiên hỗn độn.
- Hình đích sạch dần ở cuối không hợp thức hóa phần giữa. Không thể kết luận
  thuật toán nào đã gây lỗi nếu chưa đọc source của bản trial.

Áp dụng cho **mọi logo mới**, bằng ROI/anatomy riêng chứ không bằng tọa độ KANJO:

| Cổng | Bằng chứng phải xem | Fail thì sửa |
|---|---|---|
| Hình tĩnh | source / glyph rời / target overlay | tách vai, phục dựng, registration |
| Trụ và tangent | ROI đoạn bảo vệ ở q=.25,.5,.75 | constraint tim/handle/width |
| Khoang âm | từng cavity qua toàn tiến trình | anchors theo nghĩa, fill rule |
| Crossing | debug màu và hình thật cùng frame | ownership + gap + bridge endpoint |
| Chuyển pha | frame sát trước/sau và seek ngược | một renderer, một timeline owner |
| Cảm giác | clip khó 1× và 0,25× | time warp sau khi geometry đạt |
| File cuối | giải mã video, xem toàn timeline | codec/frame count rồi thẩm mỹ |

Không thay thế các cổng bằng `FPS=60`, hash đúng, IoU cao hoặc JSON tự ghi PASS.
Chỉ trích frame đẹp đầu/cuối là chưa kiểm morph. Các ảnh/video hướng dẫn cũng
không bảo đảm agent sau tự làm đúng; bắt buộc thực hiện kiểm trên artwork mới.

## 6. Từ ví dụ sang dự án thật

1. Mở bài thuộc họ phù hợp, xem đúng cửa sổ và code.
2. Tạo role table và `motion-contract` đã điền bằng asset mới; không giao blank.
3. Dựng skeleton + envelope, map source/target từng role, fit static trước.
4. Adapter engine: dùng `examples/counter-motion-canvas.tsx` làm mẫu nối progress
   tới native Path. Nhập geometry mới; không lấy code demo thay logo.
5. Render đoạn khó; tạo contact có timecode, debug màu, ROI và playback.
6. Ghi lỗi tìm được + file/điểm đã sửa. Chỉ sau nghiệm thu mới full render.

Kiểm code giáo dục: `node scripts/test-visual-lessons.cjs`.
Tái tạo media: `node scripts/render-lessons.cjs --playwright-module <module đã có>
--browser-executable <Chrome/Chromium đã có> --ffmpeg <ffmpeg đã có> --out <D:/job>`.
Không tải trình duyệt/framework mới khi runtime hiện có vẫn hoạt động.

## Bổ sung precision v2.1

Khi gặp clone +90° từ bản cha, coverage nhảy đầu morph, nét vẽ có đầu xám hoặc
dịch chuyển bị nấc pixel, xem [công thức và code](precision-refinements.md) và
[lab tương tác](precision-lab.html). Đây là bài bổ sung, các bài v2 vẫn
giữ nguyên.

<a id="dayu-recipes-links"></a>
## DAYU — Phụ lục visual playbook — 6 Bài Học Video Mẫu Tham Khảo (大鱼品牌设计 — L01..L06)

**Nguồn và giới hạn:** 大鱼品牌设计 (Kuaishou), không phải kênh @mycky1508.
Video nguồn đã probe: 720×1556, 42840/1441fps (~29,72935), 1428 frame,
48,033333s. Sáu clip crop là 720×960, 30fps. Timecode nguồn không được cộng/trừ
một offset tùy đoán để tua clip. Bảng mốc và `watch_window_sec` trong ledger là
theo clip; xem cả clip khi cần. Ảnh gói có 10 trạng thái/bài dù tên ghi 6fps;
các dải `Lxx_verified_6fps.jpg` mới là mẫu đều 6fps được trích lại từ MP4.
Các mốc chuyển động là quan sát; Bezier, cutter, trục và easing là suy luận triển khai.
Giữ `engineering_status: not_client_validated` trên cả sáu bài.

**L05 và L06:** cùng chữ G nhưng khác topology. L05 giản lược vòng cung giữ
envelope và thêm motif sao tại khuỷu; L06 nén thành nửa hình tượng rồi tạo một
bản sao gương giữ y. Không suy chỉ từ tên chữ G. Trong clip L05, motif giữa là
mảng đen trên nền sáng; tên “đục sao âm bản” trong gói là một cách diễn giải.
Lab có lựa chọn carve/reveal để phân biệt phép boolean suy luận với hình quan sát.
Xem [V20/V21 và hợp đồng helper](video-recipes-v22.md#dayu-recipes) và
[lab SVG offline](video-recipe-lab.html), [ledger](reference-video-ledger.json),
[graph](dayu-6-secrets-graph.json).

> **Cách dùng cho Codex khi nhận logo mới:** Khi user gọi tên bài học (`L01`–`L06`) hoặc khi artwork đích trùng cấu trúc bên dưới, **MỞ XEM TRỰC TIẾP** clip MP4 ngắn trong `assets/lessons/dayu_6_secrets/clips/` + dải frame trong `evidence/` để nắm đúng nhịp, hướng biến và điều cấm trước khi viết 1 dòng code nào. Mọi bài học đều gắn `engineering_status: not_client_validated` cho tới khi dựng vector native trên logo khách mới.

---

### Bài học DAYU `L01` — Chính–Phụ Hình / Khoang Âm Tạo Chân Dung (`Q` → `HAN QUEEN`)
- **Video mẫu xem lại:** [MP4 L01](../assets/lessons/dayu_6_secrets/clips/L01_NegativeSpace_Q_HAN_QUEEN.mp4) (`6,4s`) | **Chứng cứ:** [Ảnh gói](../assets/lessons/dayu_6_secrets/evidence/S01_Q_HAN_QUEEN_NegativeSpace.jpg) · [Dải 6fps đã trích lại](../assets/lessons/dayu_6_secrets/evidence/L01_verified_6fps.jpg)
- **Khi nào chọn bài học này:** Logo ngành Beauty/Spa/Cosmetics có vòng chữ tròn (`Q`, `O`, `C`, `G`) chứa silhouette mặt người, giọt nước hoặc hoa nằm gọn bên trong khoang âm trắng.
- **Bốn bước tham khảo theo clip (không phải time bắt buộc cho logo mới):**
  1. `0,0–0,8s`: Hiện chữ `Q` Sans đậm đứng rõ ở tâm.
  2. `0,8–1,8s`: Giữ đường bao ngoài `Q` theo artwork, biến contour khoang âm thành mặt nghiêng (trán–mũi–môi–cằm) và kéo đuôi `Q` thành lọn tóc cong dưới.
  3. `1,8–4,7s`: Sau khi silhouette đã khóa hẳn mới cho chi tiết nhỏ (mi mắt, nốt ruồi) và vương miện phía trên nở dần (`F34`).
  4. `4,7–6,4s`: Gom toàn bộ icon thu về lockup + hiện tên thương hiệu nguyên cụm (`F35 + F36`).
- **Tuyệt đối tránh:** Không làm sập lỗ khoang âm thành mảng đen ở giữa morph; không cho vương miện/mắt hiện trước khi khuôn mặt khớp nét.

### Bài học DAYU `L02` — Rút Nét Trùng & Ghép Chung Trục (`SK` → `SK JEWELRY`)
- **Video mẫu xem lại:** [MP4 L02](../assets/lessons/dayu_6_secrets/clips/L02_SharedStroke_SK_JEWELRY.mp4) (`5,6s`) | **Chứng cứ:** [Ảnh gói](../assets/lessons/dayu_6_secrets/evidence/S02_SK_JEWELRY_SharedStroke.jpg) · [Dải 6fps đã trích lại](../assets/lessons/dayu_6_secrets/evidence/L02_verified_6fps.jpg)
- **Khi nào chọn bài học này:** Monogram 2 chữ cái có 1 trục/đường cong dùng chung (`SK`, `MK`, `EB`, `DR`, `CJ`) — 1 nét của chữ sau có thể mượn thẳng lưng/trụ của chữ trước.
- **Bốn bước tham khảo theo clip (không phải time bắt buộc cho logo mới):**
  1. `0,0–1,0s`: Hiện hai chữ `S` và `K` Sans cạnh nhau để đọc hình gốc; không tự thêm một nhịp tiến gần vào mẫu.
  2. `1,0–2,6s`: Xác định trục chung (lưu ý: **bỏ qua lớp tô đỏ minh họa** trong video mẫu khi dựng cho khách thật).
  3. `2,6–3,8s`: Rút sạch trụ dọc thừa của `K` (`F18`), chuyển cả 2 sang serif dày–mỏng rồi cho 2 nhánh `<` của `K` áp sát dính mượt vào lưng phải `S`.
  4. `3,8–5,6s`: Thu cụm icon + hiện wordmark.
- **Tuyệt đối tránh:** Không để trụ dọc `K` chồng lên thân `S` tạo vạch đen dày gấp đôi; không làm rời khớp giao 2 nhánh `K`.

### Bài học DAYU `L03` — Đan Chéo 2 Chữ & Mở Khe Trên–Dưới (`nS` → `NEW SOAKC`)
- **Video mẫu xem lại:** [MP4 L03](../assets/lessons/dayu_6_secrets/clips/L03_InterlockWeave_nS_NEW_SOAKC.mp4) (`5,3s`) | **Chứng cứ:** [Ảnh gói](../assets/lessons/dayu_6_secrets/evidence/S03_nS_NEW_SOAKC_Interlock.jpg) · [Dải 6fps đã trích lại](../assets/lessons/dayu_6_secrets/evidence/L03_verified_6fps.jpg)
- **Khi nào chọn bài học này:** Monogram 2 chữ lồng đan vào nhau theo kiểu thời trang/quà tặng/luxury serif có khoảng hở trắng (halo gap) phân định nét đi trên – nét đi dưới.
- **Bốn bước tham khảo theo clip (không phải time bắt buộc cho logo mới):**
  1. `0,0–1,4s`: `n` và `S` Sans trượt vào lồng chồng vị trí đăng ký đích.
  2. `1,4–2,4s`: Biến cả 2 sang serif tương phản cao (`F01`), đồng thời bật halo cutter cục bộ (`F32`) mở khe trắng sạch chỉ trên lớp đi dưới tại mỗi điểm giao.
  3. `2,4–3,0s`: Nở dấu nhấn nhỏ (giọt nước/phẩy) phía trên đỉnh.
  4. `3,0–5,3s`: Thu nhóm + hiện tên thương hiệu.
- **Tuyệt đối tránh:** Không union 2 chữ thành 1 cục đen bệt tại chỗ giao; khe trắng phải cắt đúng 1 owner (nét đi dưới), không cắt nhầm nét đi trên.

### Bài học DAYU `L04` — Biến Dải Ribbon + Nhân Bản Xoay 4×90° (`W` → `WHITE MOON`)
- **Video mẫu xem lại:** [MP4 L04](../assets/lessons/dayu_6_secrets/clips/L04_Rotate4x90_W_WHITE_MOON.mp4) (`6,0s`) | **Chứng cứ:** [Ảnh gói](../assets/lessons/dayu_6_secrets/evidence/S04_W_WHITE_MOON_Rotate4x90.jpg) · [Dải 6fps đã trích lại](../assets/lessons/dayu_6_secrets/evidence/L04_verified_6fps.jpg)
- **Khi nào chọn bài học này:** Logo thời trang/mỹ phẩm có 4 cánh đối xứng `90°` giống hệt nhau tạo thành khung vuông/hoa văn xoay quanh 1 khoảng âm trung tâm (ngôi sao/thoi).
- **Bốn bước tham khảo theo clip (không phải time bắt buộc cho logo mới):**
  1. `0,0–1,4s`: Chữ `W` Sans morph hoàn chỉnh thành 1 dải ruy-băng dày–mỏng (`V14`).
  2. `1,4–2,1s`: Dịch và xoay cứng module `W` đã hoàn thiện ra đúng vị trí quỹ đạo cánh số 1.
  3. `2,1–4,0s`: Nhân bản xoay cứng lần lượt từng bước `90°` (`1 → 2 → 3 → 4`, `F25`) quanh tâm chung `pivot`, khóa vòng tạo sao 4 cánh âm bản ở giữa.
  4. `4,0–6,0s`: Thu nhóm + hiện wordmark.
- **Tuyệt đối tránh:** Với riêng mẫu L04 này, hoàn tất morph trước khi xoay; không cho 4 cánh tụ chồng nhau làm sập khoảng âm giữa.

### Bài học DAYU `L05` (`V20`) — Nghiêng G + giản lược cung + motif sao tại khuỷu
- **Video mẫu xem lại:** [MP4 L05](../assets/lessons/dayu_6_secrets/clips/L05_SubtractiveArcStar_G_GLOBAL_COSMIC.mp4) (`5,7s`) | **Chứng cứ:** [Ảnh gói](../assets/lessons/dayu_6_secrets/evidence/S05_G_GLOBAL_COSMIC_Subtractive.jpg) · [Dải 6fps đã trích lại](../assets/lessons/dayu_6_secrets/evidence/L05_verified_6fps.jpg)
- **Observed:** Clip có sao **đen trên nền sáng**, mọc tại khuỷu sau khi cung đã ổn định. Pose góc G hướng lên-phải; trong SVG y-xuống dùng tilt≈−45°. Tên “+45°/thuận chiều kim đồng hồ/đục sao âm bản” trong gói không được dùng để đảo hướng hoặc đảo màu của chứng cứ.
- **Khi chọn:** Artwork có các cung mảnh cùng đường bao tròn, một góc G và motif sao đúng khuỷu; không chọn chỉ vì tên chữ G.
- **Bốn bước gần đúng theo clock clip:**
  1. `0,0–0,85s`: Đọc G đậm rồi nghiêng rigid đúng hướng của artwork.
  2. `0,85–2,5s`: Giản lược vòng thành hai cung vuốt nhọn và phần góc; giữ pose cung. R_outer và taper là mô hình engineering cần fit lại, không phải source tác giả đã khôi phục.
  3. `2,5–3,9s`: Nở sao đen cố định tại khuỷu và giữ đọc hình. Với artwork đòi sao âm bản mới dùng boolean carve; lab có hai polarity để kiểm.
  4. `3,9–5,7s`: Thu nhóm, hiện wordmark và giữ cuối.
- **Lỗi loại:** Méo R_outer trong bản triển khai đã khóa; wipe chữ nhật; motif bay từ ngoài; đảo polarity/hướng nghiêng; sao hiện trước cung dừng.
- **Engineering:** Gọi `subtractiveArcSplit`, truyền starCx/starCy đo từ artwork. q của helper là clock mô hình, không phải t/5,7 tự động. Giữ `engineering_status: not_client_validated`.

### Bài học DAYU `L06` (`V21` MỚI) — Nén Nửa Chữ Nét Đơn + Phản Chiếu Gương Dọc Thành Hình Ý (`G` → `GRACE LOVELY`)
- **Video mẫu xem lại:** [MP4 L06](../assets/lessons/dayu_6_secrets/clips/L06_ProportionMirrorBud_G_GRACE_LOVELY.mp4) (`6,4s`) | **Chứng cứ:** [Ảnh gói](../assets/lessons/dayu_6_secrets/evidence/S06_G_GRACE_LOVELY_MirrorBud.jpg) · [Dải 6fps đã trích lại](../assets/lessons/dayu_6_secrets/evidence/L06_verified_6fps.jpg)
- **Khi nào chọn bài học này:** Logo hoa tươi/spa/thiên nhiên mà 1 chữ cái bất đối xứng (`G`, `C`, `E`, `J`) khi nén gọn chiều ngang sẽ thành đúng nửa trái/phải của 1 nụ hoa, chiếc lá hoặc cánh bướm đối xứng trục dọc.
- **Bốn bước tham khảo theo clip (không phải time bắt buộc cho logo mới):**
  1. `0,0–1,35s`: Nén ngang và làm mảnh đều chữ `G` đậm thành nửa cánh hoa nét đơn (`monoline`) nằm gọn bên trái trục `axisX`, biến móc trong của `G` thành gân hoa.
  2. `1,35–2,5s`: Giữ tĩnh nửa trái 100% để người xem kịp nhận ra dáng nửa chữ.
  3. `2,5–3,2s`: Giữ nửa trái bất động, sinh 1 bản sao phản chiếu trực giao `Flip-Y` một chiều qua `axisX` (kẹp chống nháy kinh tuyến `|cos_eff| >= 0.032`) hoàn thiện nụ hoa đối xứng sạch khe giữa.
  4. `3,2–6,4s`: Giữ nụ hoàn chỉnh rồi thu nhóm + hiện wordmark (đoạn thu bắt đầu gần 4,8s).
- **Tuyệt đối tránh:** Cấm xoay Z `180°` (lộn ngược đỉnh hoa); cấm để 2 nửa chạm mép tạo vạch đen dày gấp đôi tại trục giữa; cấm để nháy trắng 1 frame ở góc chiếu cạnh `90°`.



Đọc [study đối chiếu clip và giới hạn](dayu-6-secrets-study.md). Clamp cosine và dịch bù khe là engineering; kiểm edge-on ở scale/FPS thật. `centerGapPx` là cận dưới từ point/control hull + inkPadding, không phải số đo raster chính xác cho mọi cubic.



<a id="dayu-swash-L07-L12"></a>
## DAYU swash L07–L12 · V22

Tác giả 大鱼品牌设计 / Kuaishou, tách khỏi @mycky1508. Mọi mục mới giữ
`engineering_status: not_client_validated`. Clip là720×960/30fps; nguồn đầy đủ
720×1556,1120frame,800/27fps,37,8s. Clock clip khác clock nguồn.
Ảnh overview gói chỉ có10trạng thái/bài dù tên ghi6fps; deep là12snapshot
không đều. Có dải verified_6fps trích lại từ từng clip để xem tiếp diễn.

**Observed và engineering:** các pose/đầu nét xuất hiện là quan sát; các bảng
dưới mô tả phương án dựng lại từng nét. Góc22°,12–15°, tỷ lệ20% và ownership
cụ thể phải fit lại trên artwork, không gọi là số đo/source vector tác giả.
L09/BJ16,19–16,44s và L11/BQ27,70–27,90s là cửa sổ quick-transition theo gói;
khi áp dụng phải dựng state vector liên tục60fps, không tráo hai pose.
BQ cần lật **một actor B**, giữ bầu nhỏ trên: không dùng clone-half của V21
để vô tình tạo thêm chữ B. Clamp cosine tránh0 hình học nhưng có bước đổi dấu;
phải kiểm raster/frame mỏng, không tự nhận nó là motion3D liên tục.

Gọi [extendSwashArcLength / hợp đồng V22](video-recipes-v22.md#swash-v22)
sau khi thân chữ đã fit và đứng yên. Giữ terminal thật, đúng tangent/width,
phân vai chỗ giao và kiểm khe. [Lab V22](video-recipe-lab.html#v22Card).

## Phụ Lục Visual Playbook — 6 Bài Học Kéo Dài Nét Duy Mỹ (大鱼品牌设计 — L07..L12 / V22)

> **Nguyên tắc vàng của cả 6 bài học (`笔画拉伸` — Kéo dài nét):** Luôn hoàn tất bộ khung monogram serif/thư pháp **TRƯỚC**, sau đó giữ thân chữ **đứng yên 100%** và chỉ kéo dài đúng **1–2 đầu nét thật (terminal/serif/tail)** theo đường cong **arc-length cubic Bézier vuốt nhọn (`taper`)**, nối tiếp tuyến `G1` mượt mà tại gốc.

---

### Bài học `L07` (`V22-A`) — Kéo Ngang Đuôi Sóng Đỉnh (`W + F` → `WICT FATCT` · Beauty)
- **Video mẫu xem lại:** [MP4 L07](../assets/lessons/dayu_swash_L07_L12/clips/L07_WF_WICT_FATCT_HorizontalSwash.mp4) (`4,7s`) | **Ảnh 6fps:** [ảnh gói](../assets/lessons/dayu_swash_L07_L12/evidence/L07_WF_WICT_FATCT_HorizontalSwash.jpg) · [6fps trích lại](../assets/lessons/dayu_swash_L07_L12/evidence/L07_verified_6fps.jpg)
- **Khi nào dùng:** Monogram 2 chữ ngành mỹ phẩm/spa có thanh ngang đỉnh (`F`, `T`, `E`, `Z`) cần tạo cảm giác bay bổng, mềm mại.
- **Trình tự 4 bước:** (1) `W, F` Sans trượt vào tâm (`0,0–1,0s`) → (2) Morph `W` thành Didone serif và `F` thành chữ `f` nghiêng ôm chân phải `W` (`1,0–1,8s`) → (3) Khóa thân `Wf` đứng yên, kéo dài thanh ngang trên của `f` sang phải thành nét sóng mảnh vuốt nhọn (`1,8–3,0s`) → (4) Thu nhóm + hiện wordmark (`3,0–4,7s`).
- **Lỗi cấm:** Không làm rung/nhích thân chữ `f` khi thanh ngang đang vươn; không để nét kéo ra bị đứt khúc gãy góc tại điểm xuất phát.

### Bài học `L08` (`V22-B`) — Kéo Sóng Xuyên Bụng Chữ Bên Cạnh (`E + U` → `UNIQUE EXPENIENOE` · Jewelry)
- **Video mẫu xem lại:** [MP4 L08](../assets/lessons/dayu_swash_L07_L12/clips/L08_EU_UNIQUE_CrossWaveSwash.mp4) (`4,6s`) | **Ảnh 6fps:** [ảnh gói](../assets/lessons/dayu_swash_L07_L12/evidence/L08_EU_UNIQUE_CrossWaveSwash.jpg) · [6fps trích lại](../assets/lessons/dayu_swash_L07_L12/evidence/L08_verified_6fps.jpg)
- **Khi nào dùng:** Monogram 2 chữ lệch tầng (`E/U`, `L/U`, `C/S`) ngành trang sức/phụ kiện cần 1 dải sóng chữ S liên kết 2 chữ thành 1 khối thống nhất.
- **Trình tự 4 bước:** (1) `E, U` Sans đứng cạnh nhau (`0,0–0,9s`) → (2) Morph sang serif lệch tầng + nở sao 4 cánh nhỏ tại điểm giao giữa (`0,9–1,9s`) → (3) Kéo dài chân dưới bên phải của `E` thành dải sóng chữ S uốn xuyên qua bụng `U` vươn ra ngoài phải (`1,9–3,1s`) → (4) Thu nhóm + hiện wordmark (`3,1–4,6s`).
- **Lỗi cấm:** Không để dải sóng mọc rời ở giữa bụng `U`; dải sóng phải chạy liên tục bắt đầu từ đúng đầu nét chân `E`.

### Bài học `L09` (`V22-C`) — Kéo Vòng Cung Mảnh Ôm Trọn Thân Monogram (`B + J` → `BOAOR FOYZ` · Hair Salon)
- **Video mẫu xem lại:** [MP4 L09](../assets/lessons/dayu_swash_L07_L12/clips/L09_BJ_BOAOR_OrbitalLoopSwash.mp4) (`4,8s`) | **Ảnh 6fps:** [ảnh gói](../assets/lessons/dayu_swash_L07_L12/evidence/L09_BJ_BOAOR_OrbitalLoopSwash.jpg) · [6fps trích lại](../assets/lessons/dayu_swash_L07_L12/evidence/L09_verified_6fps.jpg)
- **Khi nào dùng:** Monogram dáng cao/dọc (`BJ`, `PJ`, `RJ`, `LJ`) ngành làm tóc/thời trang cần thêm vòng cung mảnh tạo khung ôm sang trọng và chừa góc đặt tên thương hiệu.
- **Trình tự 4 bước:** (1) `B, J` Sans trượt gần (`0,0–0,9s`) → (2) Ghép trục và morph sang chữ thư pháp cao mảnh (`0,9–2,0s`) → (3) Từ vai trái trên của `B`, kéo một cung elip siêu mảnh vòng xuống ôm trọn nửa trái thân monogram (`2,0–3,5s`) → (4) Hiện cụm tên `BOAOR FOYZ` gọn vào góc trống dưới-phải (`3,5–4,8s`).
- **Lỗi cấm:** Cấm bật nguyên vòng cung bằng fade/opacity; cung phải chạy mượt theo chiều bút `de Casteljau` từ điểm gắn trên vai `B`.

### Bài học `L10` (`V22-D`) — Kéo Cuộn Đỉnh Chữ Ký (`J + W` → `JET'AIME` · Fashion)
- **Video mẫu xem lại:** [MP4 L10](../assets/lessons/dayu_swash_L07_L12/clips/L10_JW_JETAIME_CrestCurlSwash.mp4) (`4,6s`) | **Ảnh 6fps:** [ảnh gói](../assets/lessons/dayu_swash_L07_L12/evidence/L10_JW_JETAIME_CrestCurlSwash.jpg) · [6fps trích lại](../assets/lessons/dayu_swash_L07_L12/evidence/L10_verified_6fps.jpg)
- **Khi nào dùng:** Monogram thời trang/nước hoa cần điểm nhấn quý phái kiểu chữ ký cổ điển ở góc trên-trái (`J`, `W`, `M`, `N`, `V`).
- **Trình tự 4 bước:** (1) `J, W` Sans (`0,0–0,9s`) → (2) Morph sang serif nghiêng và nối liền móc dưới `J` vào chân trái `W` thành 1 nét liền (`0,9–2,0s`) → (3) Kéo dài đỉnh trên của `J` cong uốn vòng sang trái và cuộn xuống thành móc chữ ký duy mỹ (`2,0–3,4s`) → (4) Thu nhóm + hiện wordmark (`3,4–4,6s`).
- **Lỗi cấm:** Không để cuộn móc gãy khúc (phải giữ bán kính cong giảm mượt kiểu xoắn ốc Euler/cubic G1).

### Bài học `L11` (`V22-E`) — Lật Gương Lưng Đối Lưng + Kéo Đuôi Chéo (`B + Q` → `BOAS QLAT` · Luxury Handbag)
- **Video mẫu xem lại:** [MP4 L11](../assets/lessons/dayu_swash_L07_L12/clips/L11_BQ_BOASQLAT_MirrorSpineSwash.mp4) (`4,4s`) | **Ảnh 6fps:** [ảnh gói](../assets/lessons/dayu_swash_L07_L12/evidence/L11_BQ_BOASQLAT_MirrorSpineSwash.jpg) · [6fps trích lại](../assets/lessons/dayu_swash_L07_L12/evidence/L11_verified_6fps.jpg)
- **Khi nào dùng:** Monogram túi xách/thời trang xa xỉ (`BQ`, `BD`, `BO`, `PQ`) muốn tạo thế đối xứng lưng-tựa-lưng (`back-to-back`) kết hợp đuôi kéo chéo sắc sảo.
- **Trình tự 4 bước:** (1) `B, Q` Sans (`0,0–0,9s`) → (2) Lật `B` quay lưng sang trái (`Flip-Y`) áp sát chung trục dọc với `Q` và chuyển sang serif (`0,9–1,9s`) → (3) Kéo dài đồng thời đuôi `Q` sang phải và dải mảnh chéo từ bầu dưới `B` xuyên qua bụng `Q` (`1,9–2,9s`) → (4) Thu nhóm + hiện wordmark (`2,9–4,4s`).
- **Lỗi cấm:** Không làm sập 2 khoang của `B` hay khoang tròn của `Q` khi ép trục chung; giữ sạch độ tương phản dày–mỏng.

### Bài học `L12` (`V22-F`) — Đan Chéo Trục Giữa + Kéo Đuôi Ôm Đáy (`M + S` → `MEISHUNN` · Yoga/Wellness)
- **Video mẫu xem lại:** [MP4 L12](../assets/lessons/dayu_swash_L07_L12/clips/L12_MS_MEISHUNN_UnderSweepSwash.mp4) (`5,0s`) | **Ảnh 6fps:** [ảnh gói](../assets/lessons/dayu_swash_L07_L12/evidence/L12_MS_MEISHUNN_UnderSweepSwash.jpg) · [6fps trích lại](../assets/lessons/dayu_swash_L07_L12/evidence/L12_verified_6fps.jpg)
- **Khi nào dùng:** Monogram `MS`, `NS`, `AS`, `VS` ngành yoga/spa/thời trang cần đuôi chữ `S` vuốt ôm dưới chân chữ chính tạo cảm giác uyển chuyển.
- **Trình tự 4 bước:** (1) `M, S` Sans trượt gần (`0,0–1,1s`) → (2) `M` chuyển thành Didone serif vững chãi, `S` uốn đan chéo bám dọc trục V giữa của `M` (`1,1–2,2s`) → (3) Giữ `M` và thân `S` bất động, kéo dài đuôi dưới của `S` uốn cong mảnh sang trái ôm sát đáy chân `M` (`2,2–3,4s`) → (4) Thu nhóm + hiện wordmark (`3,4–5,0s`).
- **Lỗi cấm:** Đuôi kéo dưới chân `M` phải giữ khoảng thở đều với chân serif `M`, không dính bệt thành cục đen.


<a id="dayu-swash-stroke-anatomy"></a>
## GIÁO TRÌNH GIẢI PHẪU BIẾN NÉT TỪ CHỮ THƯỜNG SANG ICON (STROKE-BY-STROKE MORPH PLAYBOOK — L07..L12)

> **TẠI SAO PHẢI CÓ TÀI LIỆU NÀY:** Video mẫu Kuaishou (`29,6 fps`) có nhiều đoạn chuyển từ chữ Sans sang serif khá nhanh (chỉ 3–6 frame). Khi Codex dựng video `60 fps` cho `@mycky1508`, **TUYỆT ĐỐI CẤM cắt/tráo hình (cut/swap)** theo video mẫu. Bắt buộc nội suy vector **từng nét một theo đúng giải phẫu (Source Stroke → Target Stroke)** dưới đây để chuyển động hợp lý, không loạn nét, không gãy khớp.

---

### BÀI HỌC `L07` — `W + F` → `WICT FATCT` (Đổi độ tương phản dày–mỏng + Nghiêng trục song song + Kéo sóng đỉnh)
- **Dải ảnh soi 12 frame:** [12 frame L07](../assets/lessons/dayu_swash_L07_L12/evidence/morph_deep/L07_WF_MORPH_12f.jpg) (`3.40s → 5.40s`)
- **Video xem lại:** [MP4 L07](../assets/lessons/dayu_swash_L07_L12/clips/L07_WF_WICT_FATCT_HorizontalSwash.mp4)

| Nét nguồn (Chữ Sans) | Nét đích (Icon) | Đường đi & Luật biến đổi bắt buộc |
|---|---|---|
| Chân 1 & Chân 3 của `W` (2 nét đi xuống) | 2 nét xiên đậm chính của `W` serif | **Giữ đậm** (chỉ thu nhẹ 10–15%), khóa 2 đỉnh trên mở serif ngang, vuốt sắc 2 đáy chữ V |
| Chân 2 & Chân 4 của `W` (2 nét đi lên) | 2 nét xiên mảnh (hairline) của `W` | **Thu mảnh mạnh** quanh tim nét (`w: 100% → 20%`), giữ thẳng tuyệt đối (không cong cao su) |
| Trụ dọc chữ `F` | Thân chữ `f` nghiêng chữ ký | **Xoay/nghiêng trục dọc `F` song song đúng góc chân 4 của `W` (`~22°`)**, uốn cong mềm 2 đầu thành chữ `f` nghiêng, chân dưới vuốt nhọn (`taper`) |
| Thanh ngang giữa `F` | Nét gạch ngang mảnh giữa thân `f` | Thu mảnh và rút gọn chiều dài cân xứng 2 bên thân `f` |
| Thanh ngang trên `F` | **Nguồn của nét sóng kéo dài (`V22-A`)** | Giữ ngắn ở Pha 1; sau khi `Wf` đứng yên mới **kéo dài đầu phải theo arc-length cubic** thành sóng chữ S vươn sang phải |

- **Thứ tự pha chuẩn 60fps:** (1) `W, F` tiến về vị trí đăng ký (`F` nằm sát chân 4 của `W`) → (2) Đồng thời đổi dày–mỏng `W` + nghiêng trụ `F` thành `f` song song chân 4 `W` → (3) Hold `4–6f` → (4) Kéo dài thanh ngang trên của `f` sang phải → (5) Thu nhóm + hiện chữ.

---

### BÀI HỌC `L08` — `E + U` → `UNIQUE` (Lệch tầng + Thanh ngang thành sao 4 cánh + Chân chữ kéo sóng xuyên bụng)
- **Dải ảnh soi 12 frame:** [12 frame L08](../assets/lessons/dayu_swash_L07_L12/evidence/morph_deep/L08_EU_MORPH_12f.jpg) (`8.50s → 10.70s`)
- **Video xem lại:** [MP4 L08](../assets/lessons/dayu_swash_L07_L12/clips/L08_EU_UNIQUE_CrossWaveSwash.mp4)

| Nét nguồn (Chữ Sans) | Nét đích (Icon) | Đường đi & Luật biến đổi bắt buộc |
|---|---|---|
| Trụ dọc + thanh trên `E` | Khung trái cao của monogram | Dịch `E` lên trên-trái; giữ **trụ dọc đậm**, thanh trên thu mảnh và mở serif sắc ở đầu phải |
| **Thanh ngang giữa của `E`** | **Ngôi sao 4 cánh ở khe giao** | **ĐIỂM ĐẮT GIÁ:** Co ngắn thanh ngang giữa từ 2 đầu về điểm giao giữa `E` và `U`, rồi nở/biến điểm tụ đó thành ngôi sao 4 cánh (sao có nguồn gốc từ chính nét giữa `E`, không mọc từ hư không!) |
| Trụ trái + đáy + trụ phải `U` | Thân `U` serif lệch tầng dưới-phải | Hạ `U` xuống dưới-phải; trụ trái giữ đậm, đáy cong và trụ phải thu mảnh kiểu Didone, mở serif trên 2 đỉnh `U` |
| **Thanh ngang dưới của `E`** | **Dải sóng chữ S xuyên bụng `U` (`V22-B`)** | Khi `E` và `U` đã khóa dáng serif, **đầu phải thanh ngang dưới `E`** uốn cong mượt theo đường sóng S chạy xuyên ngang qua bụng `U` và vuốt nhọn vươn ra ngoài bên phải |

- **Thứ tự pha chuẩn 60fps:** (1) `E` nhích lên-trái, `U` nhích xuống-phải → (2) Morph `E, U` sang Didone serif + co thanh giữa `E` tụ thành sao 4 cánh → (3) Hold `4–6f` → (4) Kéo dài thanh đáy `E` thành sóng S xuyên bụng `U` → (5) Thu nhóm + hiện chữ.

---

### BÀI HỌC `L09` — `B + J` → `BOAOR FOYZ` (Chung trục dọc + Mở bụng đối lập + Vòng cung elip ôm thân)
- **Dải ảnh soi 12 frame:** [12 frame L09](../assets/lessons/dayu_swash_L07_L12/evidence/morph_deep/L09_BJ_MORPH_12f.jpg) (`15.70s → 18.40s`)
- **Video xem lại:** [MP4 L09](../assets/lessons/dayu_swash_L07_L12/clips/L09_BJ_BOAOR_OrbitalLoopSwash.mp4)

| Nét nguồn (Chữ Sans) | Nét đích (Icon) | Đường đi & Luật biến đổi bắt buộc |
|---|---|---|
| Trụ dọc `B` + Trụ dọc `J` | **Trục đứng chung ở trung tâm** | Đưa `B` lên trên, `J` xuống dưới sao cho trục dọc của 2 chữ thẳng hàng (hoặc song song sát nhau tạo khe dọc hẹp); thu mảnh cả 2 trụ về dáng thư pháp cao |
| Bầu trên & bầu dưới `B` | 2 bầu thư pháp chênh tỷ lệ | Giữ bầu trên nhỏ gọn, **phình rộng bầu dưới về bên phải** (nét dọc ngoài bụng đậm, nét ngang nối mảnh), bảo toàn tuyệt đối 2 khoang âm |
| Móc cong dưới `J` | Đuôi móc mảnh cân đối sang trái | Mảnh hóa móc `J` và kéo mở rộng sang trái để đối trọng thị giác với bầu dưới phình phải của `B` |
| **Đỉnh vai trái trên của `B`** | **Vòng cung elip ôm nửa trái (`V22-C`)** | Sau khi `BJ` đứng yên, từ đúng đỉnh vai trái trên `B`, vẽ mượt (`de Casteljau`) 1 cung elip siêu mảnh ôm xuống bên trái đến gần móc dưới `J` |

- **Cảnh báo:** Video mẫu chuyển `16.19s → 16.44s` bằng cut nhanh — Codex **BẮT BUỘC** dựng pha trượt trục + morph bầu `B` và móc `J` mượt liên tục, không cut.

---

### BÀI HỌC `L10` — `J + W` → `JET'AIME` (Nối liền móc `J` vào chân 1 `W` + Cuộn đỉnh chữ ký)
- **Dải ảnh soi 12 frame:** [12 frame L10](../assets/lessons/dayu_swash_L07_L12/evidence/morph_deep/L10_JW_MORPH_12f.jpg) (`21.30s → 23.90s`)
- **Video xem lại:** [MP4 L10](../assets/lessons/dayu_swash_L07_L12/clips/L10_JW_JETAIME_CrestCurlSwash.mp4)

| Nét nguồn (Chữ Sans) | Nét đích (Icon) | Đường đi & Luật biến đổi bắt buộc |
|---|---|---|
| `J` và `W` Sans | `J` và `W` serif nghiêng (trước nối) | Đổi đồng thời cả 2 chữ sang nghiêng `~12–15°`, nét xuống đậm, nét lên mảnh; giữ riêng 2 chữ rõ ràng ở giữa pha |
| Trụ phải `J` + Chân 1 của `W` | **1 nét nối liền duy nhất** | Trượt `J` áp sát bên trái `W` sao cho đầu móc lên của `J` nối tiếp tuyến `G1` vào đỉnh chân đi xuống thứ nhất của `W` (không tạo cục đen chồng nét) |
| 3 chân còn lại của `W` | Thân chữ `W` tương phản cao | Chân đi xuống thứ 2 giữ đậm, 2 nét đi lên mảnh sắc, đáy V vuốt nhọn |
| **Đầu đỉnh trên của `J`** | **Móc cuộn chữ ký trên-trái (`V22-D`)** | Khi thân `JW` đứng yên 100%, kéo dài đỉnh trên `J` uốn cong lên trên-trái rồi cuộn xuống theo xoắn ốc mượt (`taper` nhọn đầu) |

---

### BÀI HỌC `L11` — `B + Q` → `BOAS QLAT` (Lật gương `B` lưng-tựa-lưng `Q` + Kéo đôi đuôi chéo)
- **Dải ảnh soi 12 frame:** [12 frame L11](../assets/lessons/dayu_swash_L07_L12/evidence/morph_deep/L11_BQ_MORPH_12f.jpg) (`27.10s → 29.30s`)
- **Video xem lại:** [MP4 L11](../assets/lessons/dayu_swash_L07_L12/clips/L11_BQ_BOASQLAT_MirrorSpineSwash.mp4)

| Nét nguồn (Chữ Sans) | Nét đích (Icon) | Đường đi & Luật biến đổi bắt buộc |
|---|---|---|
| Toàn bộ chữ `B` | Chữ `B` **lật gương sang trái (`Flip-Y`)** | **BẮT BUỘC lật gương trực giao `Flip-Y` 1 chiều** (kẹp `\|cos_eff\| >= 0.032` chống nháy), KHÔNG xoay Z `180°` (vì xoay Z sẽ lộn bầu nhỏ xuống dưới!). Bầu nhỏ phải luôn ở trên, bầu lớn ở dưới |
| Trụ dọc `B` + Cạnh trái vòng `Q` | **Trục dọc chung giữa 2 chữ** | Áp sát trụ dọc `B` (sau khi lật) vào đúng cạnh trái vòng `Q`, xử lý union 1 owner để không bị dày gấp đôi; giữ mở sạch 2 khoang `B` + 1 khoang `Q` |
| Đuôi chéo chữ `Q` | Đuôi nhọn vươn sang phải (`V22-E1`) | Kéo dài đuôi `Q` uốn nhẹ sang phải và vuốt nhọn sắc như lưỡi kiếm |
| Bụng dưới chữ `B` | Dải mảnh chéo xuyên bụng `Q` (`V22-E2`) | Nối tiếp tuyến từ bờ dưới bầu `B`, kéo 1 nét mảnh vươn chéo lên trên-phải xuyên qua lòng `Q` |

- **Cảnh báo:** Video mẫu chuyển `27.70s → 27.90s` bằng cut nhanh — Codex **BẮT BUỘC** chạy đủ pha lật gương `Flip-Y` cho `B` trước (hoặc đồng thời lúc áp sát `Q`) để người xem nhìn thấy rõ logic `B` quay lưng sang trái!

---

### BÀI HỌC `L12` — `M + S` → `MEISHUNN` (Chồng trục V giữa + Đan chéo `S` + Kéo đuôi ôm đáy `M`)
- **Dải ảnh soi 12 frame:** [12 frame L12](../assets/lessons/dayu_swash_L07_L12/evidence/morph_deep/L12_MS_MORPH_12f.jpg) (`32.50s → 34.90s`)
- **Video xem lại:** [MP4 L12](../assets/lessons/dayu_swash_L07_L12/clips/L12_MS_MEISHUNN_UnderSweepSwash.mp4)

| Nét nguồn (Chữ Sans) | Nét đích (Icon) | Đường đi & Luật biến đổi bắt buộc |
|---|---|---|
| 2 trụ ngoài + chữ V giữa của `M` | `M` Didone serif làm khung trụ vững | Giữ 2 trụ dọc và nét xiên xuống của `M` đậm, nét xiên lên mảnh, mở chân serif phẳng sắc nét ở đáy |
| Thân chéo giữa của `S` | **Trục đan trùng khe chữ V của `M`** | Trượt `S` vào chính giữa tâm `M` sao cho đoạn xiên chéo của `S` nằm khớp đúng hướng nét xiên xuống ở khe V của `M`, vòng trên `S` đội lên đỉnh giữa `M` |
| Vòng trên & vòng dưới `S` | Đường cong mảnh mềm đối lập khối `M` | Thu mảnh 2 đầu cung trên–dưới của `S` để không che mất dáng chữ `M` (nếu cần, mở halo trắng mảnh tại điểm giao) |
| **Đầu đuôi dưới bên trái `S`** | **Đuôi vòng ôm đáy chân trái `M` (`V22-F`)** | Sau khi `MS` dừng hẳn, kéo dài đuôi dưới của `S` uốn cong mảnh sang trái ôm dưới chân serif trái `M`, giữ khoảng thở trắng đều (không dính bệt vào chân `M`) |


<a id="dayu-shared-l13-l24"></a>
## Dayu L13–L24: shared stroke / disappearance

**ID của gói nguồn khác catalog:** F43 → F74; F44 → F75; F45 → F76; F46 → F77; F47 → F78; F48 → F79. F43–F48 cũ giữ nguyên. Các tên F43–F48 trong playbook/spec nguồn thuộc namespace `dayu_l13_l24`; dùng ID canonical trên khi gọi catalog.

## Bổ sung từ Dayu L13–L24 — Họ Tạo Nét Dùng Chung & Quy Luật Chọn Nét Biến Mất

- **Họ 8 — Shared-Stem Collinear Merge (`L15 KD`, `L19 DD`, `L21 HA`, `L23 DL`)**:
  Với L15/L19/L21, hai trụ (có thể sau shear/flip) trượt chồng khít thành một trụ chung; chỉ khoét rỗng sau khi nhập xong. **L23 DL là nhánh khác:** `DETACH_MIGRATE` + lật bowl, giữ hai trụ song song riêng và khe âm; không bắt trùng trục/100% overlap, không xóa trụ. Đây là hiệu chỉnh câu gộp trong addon nguồn theo playbook/spec chi tiết.
- **Họ 9 — Boundary-Stem Retraction & Shared Diagonal (`L20 VM`, `L22 XY`, `L24 KM`)**:
  Khi chữ 1 khớp trọn vào góc/lõi chữ 2, **chỉ xóa đúng 1 nét dư thừa cụ thể** (trụ trái `M`, thân dưới `Y`) bằng cách **thu hồi mượt hoặc hấp thụ khi chồng nét**, giữ lại mấu chân serif cân bằng (như `L20 VM`).
- **Họ 10 — Geometric Crest / 3D Frame & Single-Stroke 180° Flip (`L16 CL`, `L17 MT`, `L18 L`)**:
  Không xóa nét khi dựng khối cứng (`C+L` bẻ lục giác + vẽ vỏ 3D; `M+T` đưa `T` vào trục giữa); riêng chữ đơn chuyển nhân vật (`L → dancer`) dùng fade chữ khối + draw-on 1 nét thư pháp + xoay Z 180° + accent.

Xem bảng giải phẫu chi tiết & 5 quy luật chọn nét biến mất tại [playbook chi tiết](dayu-morph-shared-l13-l24.md).


[12 clips + evidence và hash](../assets/lessons/dayu_l13_l24/manifest.json) · [Operator spec](disappearance-operators-l13-l24.json) · [Graph tổng hợp](dayu-knowledge-graph.json). Nguồn Dayu, không phải @mycky1508. Các mốc giây/góc thuộc phân tích được cung cấp; đo lại trên artwork mới.

**Hiệu chỉnh xung đột nguồn:** L14 dùng F01+F34 trong catalog; F06 nguồn không phù hợp vì F06 hiện là radial S. L24 áp dụng `SLIDE_ABSORB`/LAW_1, không rút trụ về serif như nhãn graph nguồn. Bản playbook và JSON spec giữ nguyên; xem `source_conflicts` trong manifest.
