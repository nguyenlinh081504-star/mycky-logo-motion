# Thư viện video v2.2: chọn đúng cơ chế trước khi nội suy

Chỉ học từ **video đang phát/tua được**. Bỏ bài ảnh, slideshow, cover và chữ chạy.
Một thẻ `<video>` có thể chỉ phát nhạc cho album ảnh: phải thấy chính contour hoặc
vị trí logo thay đổi qua các thời điểm. Đây là phân tích độc lập các trạng thái
nhìn thấy, không phải source hay công thức do tác giả công bố.

Nguồn có URL hoặc MP4 local đã hash, đoạn đã xem, quan sát và giới hạn trong
[video-study-v22.json](video-study-v22.json). Có 9 nguồn video: 2 Douyin, 5 đoạn Bilibili và 2 nguồn Kuaishou local
được đối chiếu qua 12 clip. Tác giả tham khảo **大鱼品牌设计**. Không gộp chúng thành
kênh @mycky1508. Chỉ ghi nhận phạm vi đã xem, không nhận đã xem hết kênh/video.
40 quan sát dưới đây gồm các pha của cùng logo, **không phải 40 logo mới**.
Có 22 biến thể triển khai V01–V22; catalog vẫn 42 cơ chế nền, không tăng số bằng
cách đổi tên chữ. V19 là draw-on hình tượng; không chứng minh morph chữ.

## Tra nhanh theo hình học

| Artwork đích có gì? | Biến thể nên thử | Loại ngay nếu |
|---|---|---|
| Cùng skeleton, khác độ dày/serif | V01, V16 | cần đổi cấu trúc bằng squash cả chữ |
| Thân/nhánh có khe trắng mở dần | V02 | khe cắt mất junction bắt buộc |
| Cánh lặp quanh lỗ giữa | V03, V15 | module không đồng dạng sau fit |
| Khung kép ngoài icon | V04 | brief không có khung |
| A/U/W thành vòm hoặc cánh | V05, V14 | phải bóp cả glyph để khớp |
| Bốn module xoay từ một chữ | V06/V12/V13 | artwork không có bốn bản đồng dạng |
| Hai swash đối nhau | V07/V08 | nhầm phản chiếu với xoay phẳng |
| Hai chữ dùng chung trục | V09/V16/V18 | mất khoang âm hoặc nét giao quá dày |
| Hai chữ uốn riêng rồi lồng | V10 | target không còn đọc được ownership |
| Chữ + hình tượng nghĩa | V11 | brief cấm thay thiết kế hoặc thiếu mapping |
| Hai chữ dùng chung đường chéo | V17 | gộp đường chéo khiến chân R biến mất |
| Một nét thật chạy theo đường cong | V19 | target là ribbon dày mỏng mà chỉ stroke đều |
| Vòng cung giản lược + góc G + sao tại khuỷu | V20 | đổi R_outer, wipe chữ nhật, sao bay từ ngoài |
| Nửa chữ monoline thành hình tượng gương dọc | V21 | target không đối xứng trục hoặc chồng seam đậm |
| Đầu/đuôi serif kéo sóng, vòng ôm hoặc crest curl | V22 A–F | không có terminal thật, thân nhích hoặc G1 gãy |

Chọn 3 ứng viên **khác cơ chế**, overlay target tĩnh trước. Ghi source/target
artwork, vai nét, counter, điều kiện loại và lý do chọn. Không chọn V06 chỉ vì
video tham khảo có xoay. Nếu brief khóa một cơ chế thì chỉ tối ưu cơ chế đó.
Dùng `logo_lab select` như trước; điểm số do người phân tích cung cấp, không phải
máy tự hiểu hoặc chấm thẩm mỹ. `formula_ids` trong ledger là họ gần nhất, không
phải chứng nhận helper đã dựng được toàn bộ ca đó.

## 22 biến thể, đọc xong phải dựng được đúng logic

Các khoảng thời gian là **timecode nguồn**, không ép duration đó lên logo mới.
Mỗi biến thể phải có fit tĩnh artwork và đoạn render thử riêng. Thứ tự trong
brief mới nhất thắng thứ tự ví dụ. `q` là tiến trình 0..1 đã được time-map.

### V01 — đổi độ dày theo skeleton rồi phát triển serif (O01)

Y giữ junction ba nhánh và các đầu, outer hai bên tiến về tim riêng; không scale
cả Y để làm mảnh. Mỗi nhánh lấy centerline C(s), normal n(s), hai biên
`C(s) ± w(s,q)*n(s)/2`; blend width source→target, giữ chiều dài skeleton. Serif
phát triển bằng handle tại đúng endpoint sau khi nhánh chính nhận ra hình đích.
Nhánh cây/trang trí là phase bổ sung có nguồn gốc ở đầu nét nếu artwork có nó.
Kiểm junction không lõm, góc serif không mọc spike, vị trí tâm không trôi.

### V02 — K mở khe trắng nhưng giữ ownership ở khuỷu (O02)

**Bổ sung chứng cứ O30:** DAYU L02: rút trụ K dư trước khi hai nhánh áp lưng S; giữ owner/junction. [Clip và ảnh](visual-playbook.md#dayu-recipes-links).

Khóa thân dọc, điểm chia hai nhánh và chân dưới. Target nhánh trên dài hơn được
phát triển dọc chính nhánh trên; khe trong có contour riêng, mép ngoài có mapping
riêng. Khe bắt đầu từ đầu hở thực, độ rộng tăng quanh tim khe; không cho một lỗ
trắng nổi giữa thân rồi cắt xuyên chữ. Target có nhánh dưới rời thì chỉ tách ở
phase giản lược được brief cho phép, sau khi ownership đã rõ. So q=.0/.1/.25/.5/
.75/1, đo khoảng trắng ở góc K, không chỉ so endpoint. Mẫu có lớp highlight;
không sao chép highlight đó như một nét logo mới.

### V03 — rosette giữ counter giữa (O03)

Fit module cánh quanh pivot; đo bán kính lỗ trống và khoảng cách khe cánh. Mỗi
module có outer riêng, không union thành cục trước khi lắp. Nếu mọc cánh từ zero
không được brief cho phép, dùng clone hợp lệ từ module có sẵn. Đường đi của
module và việc đổi hình phải tách theo storyboard. Giữ counter mở tại mọi q;
đo negative-space ở kích thước xem thật. Video cho thấy cánh tụ thành hoa,
nhưng không đủ chứng cứ về glyph nguồn hoặc số clone chính xác: không tự gọi
đây là chữ thường morph thành hoa đã được chứng minh.

### V04 — khung vuông kép bọc hoa sau khi hoa đã thành (O04)

Tạo square path thật quanh cùng pivot icon; hai bản có góc đích khác nhau, scale
đều. Thứ tự hoa→khung là khóa; không quay hoa cùng khung nếu brief chỉ quay khung.
Có thể dùng draw-on nếu brief yêu cầu, nhưng video chỉ xác nhận các trạng thái
khung xoay/phát triển, không xác nhận ngòi bút. Đo khoảng hở khung–cánh và góc
xoay sau dừng; stroke width tính ở kích thước xuất, tránh scale làm khung quá mảnh.

### V05 — A hạ đỉnh thành module vòm (O05)

Hai chân giữ ownership trái/phải; đỉnh apex chuyển thành cung có tangent ngang
bằng hai cubic, không kéo một đỉnh nhọn chạy quanh vòng. Thanh ngang thu đúng
phase, hai biên chân có width profile thật. Tại q=0 contour phải đúng A gốc;
q=1 phải đúng module vòm. Giữ khoang âm mở cho tới khi topology target yêu cầu
mở đáy. Morph xong mới dùng module này lắp radial. Không kế thừa việc đổi màu/
biến mất nét kiểu mẫu raster nếu logo mới một màu.

### V06 — xòe đồng thời các clone quanh tâm cố định (O06)

**Bổ sung chứng cứ O32:** DAYU L04: chuỗi1→2→3→4 bằng90°, không thay bằng fan đồng thời. [Clip và ảnh](visual-playbook.md#dayu-recipes-links).

Bốn bản bắt đầu trùng khít module, gốc giữ góc 0; clone k có
`theta[k] = theta0 + k*90*q`. Toàn bộ vector từ pivot tới vị trí module cũng
xoay cùng theta, không chỉ xoay glyph tại bbox riêng. Bản xa quay 270°, vì thế
cùng duration có vận tốc lớn gấp ba bản đầu: kiểm trước khi rút ngắn. Đây là
**phương án dựng kỹ thuật**, video chỉ cho thấy sự mở các bản xoay; không nhận
đã biết chính xác timeline gốc. Nếu brief yêu cầu clone lần lượt từ bản cha,
dùng `quarterClone` v2.1; hai kiểu không thay thế nhau.

### V07 — swash thành cặp xoay đối nhau (O08, O17)

Giữ một swash hoàn chỉnh, chọn pivot từ fit target hai bản. So phép quay với
phản chiếu bằng overlay landmark đầu/đuôi; nếu xoay 180° không fit thì không dùng
clone cứng. Clone sinh trùng khít từ bản đã hoàn tất; gốc không quay nếu brief
khóa gốc. Taper đầu/đuôi thuộc artwork, không thêm đuôi để lấp khoảng trống.
Thử q=.1/.3/.5/.7/.9 để phát hiện hai bụng cong chồng thành cục; chỉnh đường
đi/phase hợp lý trước, không dùng opacity để làm mờ vùng giao.

### V08 — nhân đôi → tách quỹ đạo → quay → tụ về icon (O09)

Khác V07 ở chỗ hai bản tạm đi ra hai vị trí rồi mới ghép lại. Định nghĩa center
trajectory bằng một cubic world-space, rotation riêng, final registration riêng.
Hai center không bật xa ngay frame clone sinh; tangent đầu quỹ đạo bắt đầu từ
vị trí trùng. Không suy số vòng/góc chỉ từ frame cuối. Nếu brief cấm chuyển động
phụ hoặc đã yêu cầu chỉ một clone quay, bỏ biến thể này. Test vùng tách–tụ không
đổi scale chữ bất thường, original có đứng yên đúng yêu cầu hay không.

### V09 — Q/S thành monogram dọc, counter là ràng buộc cứng (O10)

Placement đưa Q/S gần trục đích, giữ riêng owner. Vòng Q thành phần trên có lỗ,
S chiếm đường cong dưới; spline vòng, eo và terminal phải có mapping riêng.
Không scaleX cả cụm để ra dáng dọc. Counter Q là một contour được theo dõi suốt
pha, kích thước giảm có căn cứ target nhưng không sập tạm. Nét nối chỉ rút khi
morph hoàn tất nếu brief quy định. Kiểm đáy S không sinh mẩu đen tại chỗ ghép.

### V10 — uốn hai đầu trên riêng, giữ đáy đọc được (O11)

Q uốn đầu trên trước, S uốn đầu trên sau theo quan sát. Dùng semantic interval
ở từng đầu, blend displacement về zero trước junction/đáy. Các khoảng còn lại
không tự kéo theo như cao su. Đầu nhọn phải là taper có hai tangent hợp lý,
không phải control point chọc ra xa. Không mặc định Q/S phải morph đồng thời;
phase do brief quyết định. So đáy chữ trước/sau từng đầu biến: đáy không được
nhích hoặc đổi width ngoài vùng đã chỉ định.

### V11 — chữ thành hình tượng, không được gọi tráo hình là morph (O12, O07)

Q/S→đầu voi chỉ dùng khi target và concept cho phép. Lập bản đồ vòng Q→khối đầu/
khoang âm, S→vòi hoặc cạnh đúng artwork; ánh xạ không có căn cứ thì loại phương
án. Topology của mắt/tai mới phải có phase phát triển rõ, không bỗng bật mảnh.
O07 Y/J→swash có bước nhảy rõ ở 32.3–32.4s: **không dùng làm chứng cứ morph
liên tục**. Được học bố cục/ý nghĩa, còn đường chuyển thật phải dựng và kiểm mới.
Một clip tham khảo là nguồn cảm giác, không tự động là tiêu chuẩn kỹ thuật.

### V12 — e thành ô âm bản rồi lắp 2×2 (O13)

Giữ khoang e và khe mở; phát triển envelope vuông quanh glyph theo đúng target.
Hai đường biên khác vai không được gom nội suy theo index ngẫu nhiên. Fit bốn ô
với góc 0/90/180/270, xác định spacing bằng target trước. Quan sát thấy lắp từng
ô; lựa chọn parent-chain hay fixed-pivot fan phải được kiểm riêng, không đoán.
Ở frame ô xoay gần ô cũ, kiểm negative-space và bounding boxes không nhảy.

### V13 — C/E thành module góc rồi lắp ô/hình thoi (O14, O18, O21)

Chọn C nếu target giữ cung hở, E nếu target có nhánh góc/meander thật. Đầu hở/
góc vuông là landmark khóa; fit cubic không làm bo góc quan trọng. Chỉ thay đổi
module sau khi đăng ký kích thước; clone dùng transform rigid. Meander phải
phát triển từ nhánh E tương ứng, không có ô vuông tự hiện. Nếu target là diamond,
góc đặt toàn module khác góc clone tương đối: ghi hai matrix, đừng cộng hai lần.

### V14 — W thành hai cung nối nhau rồi clone (O15)

**Bổ sung chứng cứ O32:** DAYU L04: W morph ribbon xong mới đặt module ra quỹ đạo. [Clip và ảnh](visual-playbook.md#dayu-recipes-links).

Hai đáy W là hai extremum semantic, junction giữa vẫn thuộc cùng glyph. Đổi
hai nhánh chữ thành hai cubic bowl, giữ đoạn nối và khoảng âm giữa chúng.
Tangent tại junction cập nhật theo cùng q; không cho mỗi bowl chạy một easing
riêng làm đứt bridge. Fit module hoàn chỉnh trước khi sao chép. Kiểm đầu cung,
độ dày junction và lỗ giữa bốn bản sau ghép; không sao chép blur trong video.

### V15 — J/U/e thành cánh/móc rồi lắp hoa (O16, O19, O20)

J: cổ nối móc phải liền; U: hai đầu có đích khác nhau; e: bảo vệ counter/khe.
Chọn số bản theo đối xứng **đo được từ target**, không cố định bốn/năm vì cover.
Fit `R(360*k/n)` overlay từng module, giữ một pivot chung. Nếu module target
khác nhau thật, không cưỡng ép clone tuyệt đối: cần source module từng bản và
phase geometry registration rõ. Không thêm cánh bằng opacity. Thử trước phase
morph riêng và phase lắp riêng rồi mới nối cả hai.

### V16 — B/R chồng vị trí rồi đổi độ dày/serif (O22)

Hai counter B và bowl R là ba vùng âm có owner riêng; giữ chúng bằng compound
path/winding đúng. Đi vào vị trí trước, dừng nếu brief có, sau đó thay đổi width/
serif. Nhánh R có tangent nối từ bowl thật, không rơi thành mảnh. Chỉ cho trụ
trùng dùng chung một nét sau khi static fit xác nhận; không rút cả hai trụ để
tránh đậm. Kiểm vùng giữa B/R qua mọi frame, không chỉ chữ cách điệu cuối.

### V17 — R/M ghép qua đường chéo chung (O23)

Đánh dấu chân xiên R và nhánh M tương ứng trước khi dịch. Một nét sở hữu phần
chung; nét còn lại chỉ thu chiều rộng đúng phase, không biến thành cọc hay bị
wipe từ dưới lên. Chân R vẫn nối bowl, đỉnh M vẫn giữ hai cạnh. Nếu artwork
không có đường chéo chung thì biến thể không hợp lệ dù tên chữ giống ví dụ.
Kiểm mặt cắt vuông góc đường chéo để bắt nét dày gấp đôi hoặc khe trắng nhỏ.

### V18 — T/C, A/T, J/S, S/G đăng ký trục trước khi tinh serif (O24–O27)

**Bổ sung chứng cứ O30/O31:** DAYU L02/L03: phân biệt shared-stroke retirement với cắt owner đi dưới ở điểm đan. [Clip và ảnh](visual-playbook.md#dayu-recipes-links).

Bước 1: rigid placement mỗi glyph, không squash; bước 2: hold theo brief;
bước 3: biến từng glyph theo semantic role; bước 4: rút nét nối nếu có chỉ định.
T/C phải giữ khe C, A/T phải biết thanh ngang nào thuộc ai, J/S giữ móc J,
S/G giữ khe và thanh ngang G. Không union hình đen rồi mới tìm cách moi lỗ.
Từ một frame debug màu phải truy được nguồn mọi nét ở icon cuối. Khi brief
muốn vừa tiến vừa morph, ghép hai clock chủ động và kiểm cùng tiến trình; không
mặc định thêm một lần nhích/dừng sau entry như lỗi KANJO trước đây.

### V19 — nét liên tục thành hình tượng (O28)

Chỉ dùng với target line-art phù hợp. Chọn start và chiều bút đúng brief, nối
cubic C0/G1 theo artwork. Dùng tổng arc-length cho prefix, không chia đều thời
gian mỗi cubic. Với ribbon thay đổi dày mỏng, reveal trên contour target theo
front hẹp; stroke đều chỉ là debug tim nét. Nhánh có junction phải bắt đầu sau
khi bút chạm đúng junction, không hiện đồng loạt. Không suy từ hình người trong
video rằng một chữ bất kỳ biến thành hình người sẽ hợp logo mới.

## Hai helper mới và cách dùng thật

`node scripts/test-video-recipes.cjs` kiểm toán học và dữ liệu nguồn. Demo native
SVG tự dựng: [video-recipe-lab.html](video-recipe-lab.html). Không chép artwork
của tác giả video; screenshots xem nội bộ, GitHub chỉ thêm link và phân tích.

```js
const m = require('./scripts/video-recipes.cjs');
const fan = m.fanClones({x:0,y:-100,angle:0}, [0,0], q,
                       {count:4,step:90});
// SVG: translate(x,y) rotate(angle); shape local pivot đặt ở (0,0).
// Không nhân theta lần nữa trong một parent đã rotate.
```

Fan đồng thời khác chain v2.1. Với duration D và easing E(u),
`omega[k]=k*step*E'(u)/D`; duration 0.5s, step90, smoothstep max derivative1.5:
bản k=3 có peak810°/s. Đây là lý do tăng tốc 2× bằng bỏ frame thường nhìn giật.
Render lại tại FPS đích; phân bổ thêm thời gian cho phase xoay nếu user cho phép.
Không tự đổi video 4s thành 8s hoặc thêm hold khi user không yêu cầu.

Vận tốc morph có thể không đều dù q tuyến tính. Trên **cùng canvas và registration**,
render coverage alpha tại 161–321 q, tính tổng absolute difference giữa các q
kề nhau; bỏ background/caption/accent, không làm blur frame xuất. Dùng interval
weight làm metric visible-change, làm trơn metric nhẹ (không geometry), floor
nhỏ để vùng gần zero không nhảy. `changeClock(qs,weights)` trả inverse lookup
đơn điệu; đưa easing lên tiến trình metric rồi lookup q. Bảng tuyến tính chỉ C0,
không hứa C1: phải lấy đủ dày, kiểm đạo hàm và render, hoặc dùng interpolator
monotone C1 đã có trong runtime. Không dùng cubic spline thường gây overshoot.

```js
const clock=m.changeClock([0,.25,.5,.75,1],[1,1,6,2]);
const q=clock.at(easedTime); // interval có 60% biến đổi được 60% metric time
```

Metric này đo thay đổi hình nhìn thấy, không thay semantic mapping/topology QA.
Mảng đen tăng/giảm rất đều vẫn là lỗi. Ưu tiên sửa geometry trước khi time-warp.
Giữ chính xác q=0/q=1 và frame phase boundary, không nội suy từ PNG endpoint.

## Cổng nguồn và nghiệm thu

1. `validateStudy(ledger)` chặn bài ảnh, source trùng, đoạn vượt phần đã xem,
   nhận cut/uncertain là continuous morph. Nó chỉ kiểm **khai báo**, không xem
   video thay người; khai báo sai vẫn có thể lọt. Không tự điền observed.
2. `engineering_status=not_client_validated`: recipe có lý do hình học nhưng
   chưa chứng minh đạt trên artwork logo mới. Chỉ PASS sau native render + xem.
3. Clip có chữ che nét: đánh dấu phần chưa thấy, không bịa tangent/pivot. Có thể
   tắt danmaku bằng nút player thật nếu công cụ điều khiển được. Không xóa watermark.
4. Lưu timecode, frame trước/trong/sau, hard invariants, lỗi thấy được và đoạn
   render lại. Xem 1×/chậm thực nếu công cụ hỗ trợ; sheet không phải playback.
5. Không thêm ID cơ chế cho mỗi tên chữ; thêm variant vào họ đúng. Nếu thật sự
   có topology/ownership/logic mới thì mới tăng catalog sau kiểm riêng.


<a id="dayu-recipes"></a>
## DAYU — hai biến thể mới V20/V21

### V20 — Rigid tilt, giản lược cung và motif sao tại khuỷu (O33)

`engineering_status: not_client_validated`. Chứng cứ: DAYU L05 / GLOBAL COSMIC,
[MP4](../assets/lessons/dayu_6_secrets/clips/L05_SubtractiveArcStar_G_GLOBAL_COSMIC.mp4),
[ảnh 6fps](../assets/lessons/dayu_6_secrets/evidence/L05_verified_6fps.jpg).
**Observed:** G nghiêng thành pose góc lên-phải, thân giảm thành hai cung + phần
góc; sau đó motif sao đen nở tại khuỷu. Clock nguồn34–39s; clip có clock riêng.
**Engineering inference:** F07+F34+F35/F36; circle envelope, radial taper,
exact Bezier, easing và boolean không được nhận là source thuật toán tác giả.

| Anatomy nguồn → đích | Landmark / điều phải khóa |
|---|---|
| Vòng ngoài G → hai cung mảnh | Tâm(cx,cy), R_outer của artwork đã fit |
| Biên trong → taper hai đầu | Hai angular endpoints, width giữa cung, tiếp tuyến |
| Thanh ngang / chân góc → góc G | Đỉnh khuỷu và hai cạnh sắc, không mọc thêm nét |
| Accent cuối → sao tại khuỷu | starCx/starCy đo trong hệ world sau tilt; đúng polarity |

1. **q0–.35:** rigid tilt `rotationDeg=rotateDeg*smootherstep(q/.35)`;
   không cắt/thu mảnh. Trong SVG y-xuống, pose reference dùng rotateDeg≈−45°.
   +45° vẫn là input hợp lệ nếu artwork cần chiều ngược; tên dấu không thay fit.
2. **q.35–.80:** `p=motionProgress((q-.35)/.45,ramp=.20)`;
   `halfGap=min(splitGapRad/2,(a1-a0)/2)*p`,
   `a0'=a0+halfGap`, `a1'=a1-halfGap`;
   `rOuter(theta)=const`, `rInnerMid=lerp(rInner,rInnerFinal,p)`.
   Taper strengths tiến từ0 đến taperStart/End; renderer đưa biên trong về
   biên ngoài tại hai đầu bằng width profile mượt. Cutter theo cung/radial,
   không phải hình chữ nhật. Gaps bão hòa trước khi winding đảo.
3. **q.80–1:** tất cả cung/góc đứng yên; sao nở bằng smootherstep từ0→1,
   tâm cố định. Clip gốc là sao đen (reveal). Artwork sao âm dùng evenodd hoặc
   boolean subtract (carve). Không tráo hai polarity vì tên gọi trong gói.

Loại nếu đổi R_outer/tâm không có lý do artwork, đoạn cung âm, mất tangent,
wipe chữ nhật, sai chiều tilt, sao bay rời hoặc nở trước q>.80. Năm mốc q và
các mốc sát chuyển pha trong bảng QA dưới là cổng kiểm, không thay playback.

### V21 — G thành nửa hình tượng monoline rồi một clone gương dọc (O34)

`engineering_status: not_client_validated`. Chứng cứ: DAYU L06 / GRACE LOVELY,
[MP4](../assets/lessons/dayu_6_secrets/clips/L06_ProportionMirrorBud_G_GRACE_LOVELY.mp4),
[ảnh 6fps](../assets/lessons/dayu_6_secrets/evidence/L06_verified_6fps.jpg).
**Observed:** G thu/nắn thành nửa nụ nét đơn, có khoảng đọc hình, rồi nửa phải
đối xứng xuất hiện; giữ nụ rồi thu tên. Exact axis/flip easing vẫn là inference.
**Engineering inference:** F01+F07+F23+F35/F36. Chỉ chọn khi target đối xứng
trục thật; không thay Z180° để giả gương.

| Anatomy nguồn → nửa trái → nửa phải | Landmark / điều phải khóa |
|---|---|
| Lưng G → viền cánh → bản gương | Tim nét/biên thật và width monoline |
| Đỉnh cong G → đỉnh nụ → đỉnh đối xứng | Đầu trên, tiếp tuyến, y giữ nguyên |
| Móc trong G → gân cánh → gân đối xứng | Junction/endpoint đúng, không dính trục |

1. **q0–.55:** dùng sourcePts và half-target cùng semantic landmarks để
   nội suy nén ngang/thu width. Đích nằm x≤axisX-gapPx/2-inkPadding.
   Target points đơn lẻ không đủ tái tạo source G hoặc tự chứng minh monoline.
2. **q.55–.65:** giữ nguyên half-target100%, không clone; đây là settle.
3. **q.65–1:** bản trái là copy chính xác của target. Sinh đúng1 clone
   trùng pose tại q=.65. Với `m=motionProgress((q-.65)/.35,ramp=.20)`,
   chiếu thô `projectionPts.x=axisX+c_eff*(x-axisX)`, `projectionPts.y=y`,
   `c_eff=sign(cos(pi*m))*max(abs(cos(pi*m)),minEdgeCos)`.
   Sau đó dịch riêng clone bằng gapOffsetX tối thiểu để bảo vệ dải khe:
   `rightMirrorPts=projectionPts+[gapOffsetX,0]`.
   Đây là chiếu cos **cộng dịch bù**, có bước đổi dấu nhỏ ở cạnh mỏng; không
   gọi là một phép quay3D liên tục hoặc hứa không nháy ở mọi độ phân giải.
   Tại q=1, offset0 và `x'=2*axisX-x`, `y'=y` chính xác.

`centerGapPx` là **cận dưới hình học từ point/control hull + inkPadding**.
Với boundary-point polygon, nó là khe theo mô hình đó; với cubic control
points, khe đường cong thực có thể lớn hơn. Cộng pad đủ cho stroke/cap/join;
round/butt dùng nửa width, miter có thể cần lớn hơn. Kiểm thêm raster alpha
ở scale/FPS đích. Không dùng max(actual,gap) để gán số khe đạt giả.

Loại nếu trái nhích/đổi width sau fold, nhiều hơn1clone, final không giữ y,
Z180° lật đỉnh xuống đáy, seam đậm hoặc mất mực một frame ở cạnh mỏng. Các
mốc .55/.65/.825 và hai phía từng frame cần được soi cùng năm mốc dưới.

#### Hợp đồng chạy được, tránh hiểu nhầm đặc tả

`subtractiveArcSplit(opts,q)` trả `rotationDeg`, `arcs` và `star`; angles là radian
unwrapped trong hệ SVG x-phải/y-xuống, rotation là degree. Các segment có span
dương ≤2π. `rInnerFinal` tùy chọn đặt độ mảnh giữa cung (mặc định giữ 22% bề dày
ban đầu). `taperStart/End` là cường độ 0..1: một nghĩa là về 0 bề dày tại đầu.
Renderer dùng `rInner(t)=R-wMid*(1-taper0*(1-S(t/h)))*(1-taper1*(1-S((1-t)/h)))`,
với S là smoothstep đã clamp và h là đoạn taper được đo theo artwork. Biên ngoài
mọi điểm luôn là R; mở đầu/cuối cung bằng angular gap, không wipe chữ nhật.
Gap lớn được chặn tới span/2 mỗi đầu, không đảo winding. Lấy `starCx/starCy`
trong hệ world sau tilt từ landmark khuỷu; helper không thể đo khuỷu từ hai bán
kính. Thiếu anchor thì chỉ có fallback tâm generic, không được gọi là khớp artwork.
`star.scale` và `star.alpha` bằng 0 đến hết q=.80. Tại q>.80 các cung đã đứng yên.
Trong clip gốc thấy motif sao đen ở giữa; boolean carve trong lab là phương án
engineering, không nhận là thuật toán tác giả. Chọn reveal hay carve theo artwork.

`mirrorFoldHalfGlyph(ptsLocal,axisX,q,opts)` nhận các điểm [x,y] đã fit ở nửa trái.
Đó có thể là landmark/control point; không phải một bộ tự vẽ G từ tên font.
Muốn pha đầu thật sự từ G, truyền `opts.sourcePts` cùng số/ý nghĩa điểm, cùng
`sourceStrokeWidth` và `monolineWidth` nếu renderer dùng centerline. Nếu thiếu
sourcePts, helper chỉ mở rộng ngang half-target bằng sourceScaleX (mặc định1.5),
không tự nhận trạng thái đó là chữ G. `inkPadding` mặc định monolineWidth/2;
với boundary contour đặt 0, với stroke đặt đúng nửa bề dày để chặn khe theo hull cộng padding, rồi kiểm raster thật.
Đích phải nằm tại x≤axisX-gapPx/2-inkPadding. Trước foldEnd dùng smootherstep
để đưa semantic points/width về đích. Từ foldEnd trở đi trả copy chính xác của
target, không nội suy lại bản gốc. Từ holdEnd sinh đúng một clone.

Phép chiếu audit giữ nguyên công thức `projectionPts.x=axisX+c_eff*(x-axisX)`,
`y'=y`, `c_eff=sign(cos(pi*m))*max(abs(cos(pi*m)),minEdgeCos)`.
Với gap>0 và |c_eff|<1, phép chiếu này tự kéo mép clone vào khe: nó không thể
đồng thời giữ toàn bộ gap. Vì vậy helper trả thêm `gapOffsetX` là phép dịch nhỏ
nhất chỉ trên clone để chừa dải trục, và `rightMirrorPts=projectionPts+[gapOffsetX,0]`.
Đây là quyết định triển khai thêm, không phải cosine thuần hoặc motion gốc đã đo.
Khi clone còn bên trái, centerGapPx là cận dưới bề rộng dải trống quanh trục tính từ point/control hull có padding
gần nhất; khi sang phải, là cận dưới khoảng mực giữa hai nửa theo hull/padding. Không dùng max(actual,gap)
để làm đẹp con số. Ở q=1 offset bằng0 và x'=2*axisX-x chính xác, giữ nguyên y.
Clamp cosine đổi dấu có một bước nhảy nhỏ ở cạnh mỏng; với gap compensation
clone còn đi qua dải khe. Nó không phải đường 3D liên tục về mặt toán học.
Phải xem frame sát cạnh mỏng tại FPS/canvas thật; minEdgeCos không tự bảo đảm
đủ một pixel mực và không thay QA chống nháy.

Hai API thuần, không DOM, không mutate input, q hữu hạn được clamp0..1. NaN,
radii/phase/point correspondence sai bị từ chối. Giữ engineering_status ở mức
not_client_validated dù unit test pass; đó là kiểm toán implementation demo.

#### QA theo tiến trình V20 và V21

| q | V20 | V21 |
|---|---|---|
| 0 | Đúng G/registration nguồn; rotation0, chưa mở gap, star0 | Đúng sourcePts và bề dày nguồn, chưa có clone |
| .25 | Chỉ rigid tilt, bán kính/bề dày chưa đổi | Đang nén/mảnh theo landmark; không sập móc G |
| .5 | Tilt đã khóa; mở gap/taper theo cung, không đổi R_outer | Gần tới half-target; kiểm đều width và tangent |
| .75 | Cung gần dừng, star còn0; không có cung âm | Bản trái đúng target đứng yên; clone đang ép ngang, chưa là half phải hoàn chỉnh |
| 1 | Cung đúng đích, sao đúng anchor và polarity artwork | Một clone gương phải, y không đảo, offset0, gap thực≥gapPx |

Kiểm thêm q=.35/.80 và ±1frame với V20; .55/.65/.825 và hai phía ±1frame
với V21. Dùng q dày0,.1,…,1, forward/backward seeks và playback1×/.25×.
Không lấy năm mốc tĩnh hoặc PASS toán học thay nghiệm thu chuyển động trên logo khách.

```js
const m = require('./scripts/video-recipes.cjs');
const arcs=m.subtractiveArcSplit({cx:0,cy:0,rOuter:100,rInner:60,
  segments:[{a0:.2,a1:3.1,taperStart:1,taperEnd:1},
            {a0:3.1,a1:5.7,taperStart:1,taperEnd:1}],
  splitGapRad:.25,rotateDeg:45,starCx:45,starCy:20},q);
const mirrored=m.mirrorFoldHalfGlyph(halfTarget,axisX,q,
  {sourcePts:registeredG,foldEnd:.55,holdEnd:.65,minEdgeCos:.032,gapPx:8});
// Native SVG renders the returned arcs / rightMirrorPts. Preserve source/artwork separately.
```


<a id="swash-v22"></a>
## DAYU swash — V22 A–F

[Playbook đủ bảng giải phẫu](visual-playbook.md#dayu-swash-stroke-anatomy) · [MP4 và deep12f](visual-playbook.md#dayu-swash-L07-L12).

### V22 — Progressive Hairline Swash & Flourish Extension (O35–O40)

- **Chứng cứ:** 6 bài học `L07`–`L12` (`O35`–`O40`), chia 6 nhánh hướng kéo:
  - `V22-A` (**Horizontal Flag Swash**, `L07 WF`): kéo ngang thanh đỉnh thành sóng mảnh.
  - `V22-B` (**Cross-Glyph Wave Swash**, `L08 EU`): kéo chân chữ trước thành dải sóng S xuyên bụng chữ sau.
  - `V22-C` (**Orbital Hairline Envelope**, `L09 BJ`): kéo cung elip siêu mảnh từ vai chữ ôm trọn 1 bên khối monogram.
  - `V22-D` (**Calligraphic Crest Curl**, `L10 JW`): kéo cuộn đầu nét trên thành móc chữ ký.
  - `V22-E` (**Back-to-Back Mirror Spine + Dual Tail**, `L11 BQ`): lật gương đối lưng rồi kéo đồng thời 2 đuôi chéo.
  - `V22-F` (**Under-Sweep Base Tail**, `L12 MS`): kéo đuôi dưới vuốt ôm sát đáy chân chữ chính.
- **Trạng thái:** `engineering_status: "not_client_validated"`.

#### Phân pha & Toán học triển khai (`q ∈ [0, 1]`)
1. **Pha 1 — Monogram Registration & Serif Morph (`q ∈ [0.00, 0.52]`):**
   - Hoàn tất dịch chuyển đăng ký và biến hình hai chữ nguồn thành monogram serif tương phản cao (không cho nét swash xuất hiện sớm ở pha này).
2. **Pha 2 — Micro-Settle (`q ∈ [0.52, 0.58]`):**
   - Khóa khung monogram; chọn số frame hold cụ thể (`3–6 frame` ở `60fps` là gợi ý cho nhịp ngắn, không được suy tự động từ .06q) để mắt nhận diện rõ cặp chữ gốc trước khi nét duy mỹ vươn ra.
3. **Pha 3 — Arc-Length Swash Extension (`q ∈ [0.58, 1.00]`):**
   - **Khóa bất động thân chữ:** Toàn bộ thân monogram gốc đứng yên 100%.
   - **Cắt prefix theo tổng độ dài cung (de Casteljau):** Dựng bảng LUT arc-length `L(t)` qua chuỗi cubic Bézier của nét swash. Tại `p = motionProgress(u, ramp=0.20)`, tìm đúng đoạn cubic chứa `s_cur = p * L_total` và tách prefix bằng thuật toán de Casteljau — vận tốc đầu ngòi bút đều và mềm, cấm chia đều thời gian theo từng đoạn cubic.
   - **Hồ sơ độ dày vuốt nhọn (`Tapered Ribbon`):** Với đường tim `C(s)` và pháp tuyến `N(s)`, dựng 2 biên `C(s) ± 0.5 * w(s) * N(s)` với:
     - `w(0) = w_anchor` (khớp đúng bề rộng đầu nét gốc tại điểm nối `G1` — cấm tạo bậc thang dày/mỏng đột ngột).
     - `w(s) = w_anchor * (1 - s / s_cur)^gamma` (với `gamma ∈ [0.65, 1.15]`), tạo đầu ngọn sắc như ngòi bút sắt thư pháp.
   - **Khóa tiếp tuyến `G1` tại gốc (`s = 0`):** Vector tiếp tuyến đầu của swash `T_swash(0)` phải song song cùng chiều với tiếp tuyến terminal của chữ gốc `T_glyph_end`.

#### Cổng kiểm định QA (Fail ngay nếu dính)
- **FAIL** nếu nét swash hiện đồng loạt bằng `opacity` hoặc wipe hình chữ nhật thay vì chạy dọc đường cong `arc-length`.
- **FAIL** nếu tại điểm nối `s = 0` bị gãy góc (`C0` kink) hoặc tạo cục/khe hở giữa thân chữ và nét kéo.
- **FAIL** nếu thân chữ gốc bị rung hoặc đổi độ dày trong lúc nét swash đang kéo dài.


#### Hợp đồng helper chạy được và giới hạn

`extendSwashArcLength(cubics,q,opts)` nhận mảng cubic `[[P0,P1,P2,P3],...]`,
mỗi P=[x,y]. q là **pha extension riêng**0..1; helper dùng motionProgress(q)
với ramp=.20. Registration/morph/hold diễn ra bên ngoài helper. Các mốc
.52/.58 ở ví dụ trên chỉ là phân vai chuẩn hóa; khóa hold bằng frame thật.

Options: tolerance (sai số tuyệt đối theo đơn vị hình, mặc định.001),
maxDepth20, samples128 (biên ribbon), wBase6, gamma.9 (cho phép.65..1.15),
anchorPoint/anchorTangent đo từ glyph terminal, rootBlendFraction0.. .25,
freezeBody và body (geometry cần snapshot). Chuỗi cubic phải nối C0/G1 cùng
chiều; path rỗng/zero-length/disconnected/kink hoặc sai số vượt depth bị chặn.
Điểm có derivative bằng0 nhưng hai phía vẫn đi cùng chiều được lấy tiếp tuyến
giới hạn; cusp đổi chiều thật bị từ chối. Không tự sửa handle để đổi artwork cho vừa API.

LUT dùng subdivision de Casteljau thích nghi: độ dài thật nằm giữa chord
và control-polygon length. Lấy trung bình làm estimate, nửa hiệu làm bound,
chia budget cho các nhánh để tổng `lengthErrorBound<=tolerance`. Arc length
cubic tổng quát là số gần đúng có bound, không phải nghiệm đại số “chính xác”.
Tìm segment theo tổng s, rồi nghịch đảo độ dài cục bộ bằng Newton/bisection
và đo prefix; không nội suy t tuyến tính chỉ vì LUT của đoạn thẳng có hai mốc.
Prefix cubic được split chính xác bằng de Casteljau tại t đã giải số.

Trả totalLength,length,lengthErrorBound,lut,prefixCubics,cut,
centerline[{s,point,tangent,width}],upper,lower,outline,root,tip,body và cờ freeze.
q0: length0 và không có ribbon/prefix. q1: trả đủ cubic gốc, endpoint đúng.
Taper mặc định dùng `w=wBase*(1-s/currentLength)^gamma`, không dùng L_total
cho prefix chưa hoàn tất vì như vậy đầu hiện tại sẽ còn dày. Tip.width=0.
Upper/lower là hai offset theo normal cục bộ, không phải “trên/dưới” màn hình
cho mọi hướng. Biên ribbon là mẫu polyline; tăng samples/soi raster theo scale.

Anchor G1 kiểm **centerline**, không tự chứng minh hai biên G1: width slope
tại gốc còn phải khớp terminal glyph. Với thân width hằng, rootBlendFraction
dương dùng h(z)=2z²/b−z³/b² cho z<b (h'=0 tại0, h'=1 tại b), rồi thay z bằng
h trong taper; nhờ đó root width slope0. Đây là tùy chọn engineering, thay đổi
profile ở đoạn gốc; default0 giữ đúng công thức power taper. Bảo vệ offset
không tự cắt khi width lớn so với curvature; helper không tự chứng nhận
ribbon không self-intersect cho mọi spiral.

freezeBody:true với body được cung cấp trả snapshot body giống hệt ở mọi q.
Body nhận plain JSON: số hữu hạn/string/bool/null, array và object; không nhận
cycle/hàm/class instance. Clone nội bộ không đòi host có structuredClone.
bodyFreezeVerified chỉ true khi có body để kiểm, không chứng minh một parent
bên ngoài không bị animate. Khi render, body layer và transform phải khóa;
lab kiểm d/matrix thực cùng screenshot. Thêm opacity/wipe để che geometry lỗi
không thay kiểm mapping. BQ mirror là choreography riêng trước extension.

| q extension | Kiểm bắt buộc |
|---|---|
|0|Không prefix/ribbon; body nguyên trạng; root/anchor hợp lệ|
|.25|Đầu đi đúng s toàn chuỗi; nguồn nét rõ; không nhảy ở cubic ngắn|
|.5|So G1 và hai biên; body không nhích; width gốc khớp, tip0|
|.75|Curve/normal không gãy ở nối cubic; khe với glyph khác còn thoáng|
|1|Đủ target cubic; endpoint đúng; ngọn nhọn; kiểm silhouette và counter|

Soi thêm điểm qua join ±1frame, q dày và playback1×/.25×. PASS toán học/lab
không nâng trạng thái not_client_validated cho artwork khách mới.

Lab A/C/D dùng contour tô kín được dựng lại và làm sạch từ frame WF/BJ/JW
trong clip local, giữ serif/nét thanh–đậm/counter. Source chỉnh sửa ở
[dayu-swash-native-geometry.json](../scripts/dayu-swash-native-geometry.json);
không nhận đó là vector gốc tác giả. WF giữ sẵn cung trong monogram rồi kéo
terminal tự do bên phải: đây là dàn pha engineering để minh họa extension-only.
Không thay glyph tham chiếu bằng bộ xương stroke đều. So thân với ảnh gốc và
soi đúng chỗ nối trên render: anchor G1 đúng trong JSON vẫn có thể hở vì đặt
lệch mép thân. Kiểm cả hình thật và clip, không chốt chỉ bằng test toán.

```js
const v=require('./scripts/video-recipes.cjs');
const swash=v.extendSwashArcLength(fittedSwash,extensionQ,{
  wBase:4,gamma:.9,anchorPoint:glyphTerminal,anchorTangent:glyphTangent,
  freezeBody:true,body:registeredGlyphPaths,rootBlendFraction:.1});
// Body giữ transform cũ. SVG body + swash.outline; debug bằng prefixCubics.
```


<a id="dayu-shared-l13-l24"></a>
## Dayu L13–L24: shared stroke / disappearance

**ID của gói nguồn khác catalog:** F43 → F74; F44 → F75; F45 → F76; F46 → F77; F47 → F78; F48 → F79. F43–F48 cũ giữ nguyên. Các tên F43–F48 trong playbook/spec nguồn thuộc namespace `dayu_l13_l24`; dùng ID canonical trên khi gọi catalog.

# Formula & Recipe Extension (F43–F48) — Dayu L13–L24

| ID | Tên công thức | Ví dụ chuẩn | Nét nào biến mất / Cách xử lý | Invariant bắt buộc |
|---|---|---|---|---|
| **F74** (nguồn F43) | Trượt đồng trục + Khoét lõi rỗng / Shear nhập chân | `L15 KD`, `L21 HA` | Trụ thứ 2 hấp thụ 100% vào trụ thứ 1 (có thể shear trước khi trượt để trùng góc). | Không khoét lõi hoặc xóa nét trước khi 2 trụ trùng khít hoàn toàn. |
| **F75** (nguồn F44) | Gập góc lục giác + Vẽ vỏ 3D bao ngoài | `L16 CL` | Không xóa nét; bẻ cong → góc 120°, sau đó draw-on khung lục giác 3D từ đỉnh. | Khe âm trắng giữa lõi chữ và vỏ 3D phải đều mọi cạnh. |
| **F76** (nguồn F45) | Lồng trục đối xứng tâm thành khiên/giáo | `L17 MT` | Không xóa nét; trục chữ `T` trượt đúng tâm `M` rồi kéo dài làm mũi giáo đáy. | Trục đối xứng `x = cx` khóa chặt suốt pha morph. |
| **F77** (nguồn F46) | Fade chữ khối → Draw-on thư pháp đơn → Xoay Z 180° + Accent | `L18 L (NVSE)` | Toàn bộ chữ vuông fade trắng, thay bằng 1 đường bút thư pháp liên tục rồi xoay 180°. | Hoàn thành draw-on trước khi xoay; chấm đầu + vòng bao xuất hiện cuối cùng. |
| **F78** (nguồn F47) | Lật 3D Y-axis / Đối xứng điểm + Ghép trụ chung hoặc trụ đôi | `L19 DD`, `L23 DL` | Trụ đứng `D` trùng khít trụ kia (`L19`) hoặc tách khỏi bụng để ghép song song tạo trục đôi (`L23`). | Quá trình lật Y phải thấy độ mỏng chiếu cạnh (`cos θ`), không tráo trực tiếp. |
| **F79** (nguồn F48) | Thu hồi trụ biên / thân ngắn để tạo chữ chung lõi (`V`/`/`/`\`) | `L20 VM`, `L22 XY`, `L24 KM` | Trụ trái `M` rút thành mấu serif đáy (`L20`), thân dưới `Y` rút vào chéo `/` (`L22`), trụ trái `M` nhập vào trụ `K` (`L24`). | Góc chéo phải khớp nhau trước khi nét dư bắt đầu rút; giữ nguyên khoảng âm tách nét. |


Đây là phụ lục shared-stroke độc lập, không đổi định nghĩa V22 swash. Đọc [sub-stroke playbook](dayu-morph-shared-l13-l24.md), [operator spec](disappearance-operators-l13-l24.json), [manifest](../assets/lessons/dayu_l13_l24/manifest.json). `DRAW_ON_ACCENT` có adapter mô tả trong manifest vì spec nguồn chưa định nghĩa tên này. Các operator là đặc tả, chưa phải helper renderer đã chạy.
