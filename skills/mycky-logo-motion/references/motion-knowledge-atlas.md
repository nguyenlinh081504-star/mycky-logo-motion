# Motion Knowledge Atlas — mở rộng từ anatomy, không từ preset

Dùng cùng [quy trình4bước](ideation-playbook.md#0-4step). Các chiến lược dưới đây
là giả thuyết triển khai để thử trên artwork mới, không tuyên bố đã có thêm video
thực nghiệm ngoài31ca. Nếu không đủ dữ liệu nét nguồn/đích, ghi phần chưa rõ rồi
thử đoạn khó; không tự xác nhận khớp100% bằng suy đoán hoặc điểm số.

## 1. Tám họ logo

| Họ | Nhận diện và cách chuẩn bị | Chiến lược nên thử | Điều kiện loại/đổi cách |
|---|---|---|---|
| A. Ba chữ ghép: NYX/LTT/K18/ARN | Tách3vai, trụ/diagonal chung, counter và owner; chọn neo bằng khung đích, không mặc định chữ giữa | Một glyph neo, hai glyph còn lại đặt nối tiếp hoặc đối xứng khi fit; F41/F42 là họ tham khảo, rút phần trùng có ancestry trước ghép | Giữa pha thành khối đen, mất một chữ hoặc split sai; có thể dùng glyph lõi/so le thay vì ép cả3morph đồng thời |
| B. Dấu tiếng Việt | Tách base, dấu mũ/móc, thanh và chấm; giữ vị trí trong hệ chữ, anti-alias/alpha gốc | Nếu concept phù hợp, thân trước rồi dấu như accent riêng khoảng0.20–0.30s; nếu dấu là cánh/lá, map từ đúng dấu nguồn; nếu phải giữ đọc xuyên suốt thì dấu đi cùng base | Không nối dấu rời bằng dây giả, mất dấu khi shrink, đổi nhầm nghĩa; không buộc mọi dấu phải rơi xuống hoặc hiện muộn |
| C. Đa màu/gradient | Giữ miền màu/layer và alpha, xác định màu có phân vai semantic không | Thử geometry trước/màu sau khoảng0.35–0.50s để đọc nét; cũng có thể giữ màu thương hiệu suốt phim nếu màu giúp nhận vai; H1/e cho ví dụ riêng | Màu che mapping, viền premultiplied sai, màu bleed qua counter; không tự đổi mọi nguồn thành đen hoặc thêm cầu vồng |
| D. Khung/huy hiệu/con dấu | Tách lõi, khung, crown và ornament; xác định khung có là nguồn của nét chữ không | Lõi trước→draw khung bằng arc-length hoặc mở đối xứng khi artwork cần; khung có thể có trước để làm anchor hoặc sinh chữ từ cạnh nếu concept/đích hợp | Khung làm clip/crop nét, lệch tâm, góc đổi width; không coi lõi-trước là luật cấm mọi khung-trước |
| E. Tự nhiên+chữ: lá/chim/hoa/giọt/tách | Ghi terminal nối với chữ hay icon độc lập, cổ/tangent/width và miền âm | Chi tiết nối: map cổ và G1; chi tiết rời: reveal/draw/nở có nhịp với chữ. Q có retire đuôi dày và reveal cuống/lá, không chỉ pure point-morph | Cổ gãy, xuất hiện mẩu vô nguồn, icon dán sai cỡ; không bắt icon độc lập phải bịa một đường nối chữ |
| F. Chữ ký/thư pháp liên mạch | Phục dựng thứ tự bút, crossings và pen lifts có căn cứ; path tim phù hợp fill | Ưu tiên draw theo arc-length cho cảm giác viết; mask hẹp từng strand, tốc độ theo gesture quan sát, không mặc định mọi downstroke phải chậm/upstroke nhanh. Morph vẫn có thể hợp cho chuyển giữa hai chữ ký đã map | Wipe ngang lộ vòng sai chiều, mask bật nét sau ở crossing, pen lift giả; thiếu order thì nêu giả thuyết cần duyệt/kiểm |
| G. Negative space | Khóa silhouette âm và vùng dương có ownership; kiểm alpha trên nhiều nền | Một cách: hiện glyph dương→bọc miền dương đã trừ corridor→retire glyph(F61); cũng có thể reveal trực tiếp miền âm theo concept đích | Sơn trắng thay alpha trong bản trong suốt, corridor sập khi shrink; không ép mọi âm bản phải tái hiện đúng H2 |
| H. Kiến trúc/hình học/công nghệ | Khóa cạnh thẳng, corner semantic, slope, khe, node; đừng suy45°/60° khi artwork khác | Thử nhịp gọn0.25–0.40s cho thao tác đơn; F54 góc hóa/khe, F60 local_arrow, F57 mái/node theo anatomy; cho hold đủ đọc cấu trúc | Cao su hóa trụ/corner, node lệch rãnh, speed che topology; logo kiến trúc vẫn có thể mềm nếu artwork/brief như vậy |

Đây là tám họ có thể giao nhau: logo ba chữ có dấu và gradient cần nhiều vai,
không chọn đúng một hàng rồi bỏ các invariant còn lại. Chỉ mở reference cần thiết;
không dùng tên ngành thay việc fit. Ảnh debug màu ghi topology/owner, không tự
làm thay đổi palette của sản phẩm cuối.

## 2. Sáu ngành hàng — điểm bắt đầu để thử nhịp

Các thời gian/ramp dưới đây là **gợi ý thiết kế**, chưa là thống kê đã hiệu chuẩn
của toàn kênh@mycky1508. Chỉ áp cho một thao tác biến tương đối đơn giản; chuỗi
nhiều thế hệ cần chia window. Yêu cầu Linh, artwork và playback quyết định cuối.

| Nhóm | Khoảng thử cho một morph | Easing thử | Chi tiết chỉ dùng khi artwork có |
|---|---|---|---|
| Mỹ phẩm/spa/trang sức |0.55–0.70s |motion_progress(ramp=.22) |hairline, giọt, vòng hở, nhịp quay êm; không tự thêm hoa/sao |
| Thời trang/túi xách/kiến trúc theo brief |0.40–0.55s |smootherstep hoặc ramp=.18 |trụ/khe sắc, italic, hold đọc; không áp chung profile cho mọi công trình |
| Công nghệ/nhà thông minh/app |0.30–0.45s |ramp=.14 |node/rãnh/nan và màu đích; không biến mọi logo thành mạch điện |
| Thể thao/bar/cà phê cá tính |0.25–0.40s |smootherstep, ramp thử theo quãng |góc/chevron/khe khi fit; ngắn nhưng không đứt nhịp đọc |
| Khách sạn/cưới/huy hiệu |0.45–0.65s |ramp=.20 |mirror/ornament/âm bản khi cấu trúc có; không suy BOHEMIA thuộc ngành khác từ hình |
| F&B/thiên nhiên/organic |0.50–0.65s |ramp=.20 |cổ lá/cánh/ligature có neo; không bắt ngành này phải có lá |

`motion_progress` trong helper cũ nhận u và ramp; ramp là phần của tiến độ, không
là số giây. Giữ hàm đơn điệu nếu concept không có bounce. Thay easing không sửa
được sai module, width hay topology. So playback1× trước rồi0,25× để phân biệt
nhịp và geometry; không giảm duration để che intermediate frame xấu.

## 3. Mười lỗi — chẩn đoán rồi sửa tại nguyên nhân

| # / Triệu chứng | Giả thuyết cần kiểm | Sửa và bằng chứng phải xem |
|---|---|---|
|1. Counter B/P/R/O bẹp/nêm |Landmark khác nghĩa, winding/inner contour chưa map, có tự giao |Tách outer và từng hole; nested dùng tree-depth; map landmark semantic theo thứ tự nhất quán. Chọn evenodd hoặc nonzero+winding đúng renderer; xem q=.1… .9 và counter ROI, không gán mọi contour cùng CW rồi dùng nonzero |
|2. Module bẹp/cụt, không đọc ra vai |Cắt bbox thay semantic split hoặc source bị che chưa phục dựng |Dựng lại glyph/module đầy đủ phần cần, chỉ rõ core/tail/crossing; ảnh3ô và overlay transform ngược. Crop đo được phép, không nhận crop là phục dựng chữ |
|3. Nấc width ở nhánh mọc |Đầu cha chưa ổn, tangent/width/owner lệch hoặc cover overlap |Đo width ở cùng vị trí và cùng đơn vị outputpx, khớp tangent/coverage; có thể lùi birth tới chỗ width hợp lý.2px là dung sai thử ở1080p, không là luật mọi nét; không chờ q>.42 cho mọi artwork. Test cả cổ nhánh mảnh |
|4. Vùng trục/eo đậm hoặc dày |Hai coverage bán trong suốt alpha-over, hoặc geometry thực sự chồng rộng |Gán một owner, boolean union ở vector hoặc union mask ở cùng lưới trước composite; max(alpha) là xấp xỉ coverage, không tự sửa geometry/bù trụ sai. Opaque cùng màu chồng không tự làm trụ đen gấp đôi; đo width và alpha riêng |
|5. Nhảy rìa/1px ở morph→hold |Endpoint khác shape, origin, rasterizer, rounding hoặc pose đích |Dùng một path/raster/float registration xuyên biên; sửa endpoint/handle/tangent trước. Settle chỉ cho residual có mapping rõ, không vì IoU<.95. So local diff và stopped-boundary triplet; IoU cao không bỏ qua mất dấu |
|6. Nửa clone lộn trên/dưới |Half-turn bị dùng thay reflection hoặc snapshot góc bị reset |Fit cả hai transform, kiểm thứ tự bowl/giọt và frame trung gian; self-IoU0.70 không khóa phép đúng. Dùng side-aware axis/gap, snapshot parent |
|7. C ghép ra O thay S chéo |Thiếu pose pre-rotation hoặc pivot/module chưa register |Fit pose chéo trước birth, clone từ snapshot; kiểm order matrix. C mẫu gần35° chứ không lấy25° cứng, hold chỉ nếu timeline cần |
|8. Radial dính hub |Chưa pre-place đúng anchor/radius, nhầm parent/cohort, union/crossing sai |Đo r0 từ module đã register, fit tâm và extent; thử k=3/4/8 tĩnh trước. Chained child từ parent dừng; binary copy cả cohort. Pre-place0.26–0.34s là cửa sổ mẫu, không hằng số |
|9. Hairline răng cưa/đứt khi shrink |Nét dưới pixel, coverage/raster/filter hoặc geometry quá mảnh |Thử2×;4× khi chi tiết nhỏ thực sự cần và tài nguyên cho phép; downsample đúng alpha/premultiplication bằng area hoặc filter được kiểm. Supersampling không cứu nét quá mỏng trong kích thước đích; xem native output, không blur che lỗi |
|10. Mất dấu tiếng Việt/Cyrillic |BBox sát/threshold gắt, font thay, scale/alpha/filter hoặc ownership sai |Giữ artwork/vector/alpha và anti-alias gốc, padding đủ; không threshold ảnh cuối. So toàn chữ trước/sau shrink trên nền tương phản; sửa ở asset/register thay vì vẽ lại dấu tùy ý |

Chẩn đoán trên là cây giả thuyết, không kết luận nguyên nhân chỉ từ một ảnh.
Khi sửa ghi `frame/PTS → property/owner → nguyên nhân đã kiểm → thay đổi → kiểm lại`.
Các mốcf123/q>.42/43px từ một dự án chỉ mở đúng evidence ca đó, không áp cho logo mới.

## 4. Bốn nguyên tắc hình học có điều kiện kiểm

### 4.1 Multi-anchor semantic correspondence

Map outer/hole/strand riêng; chọn thường4–6mốc có nghĩa cho contour đơn giản,
thêm khi corner/terminal phức tạp. Số mốc tối thiểu không chứng minh morph đẹp.
Giữ thứ tự và chiều theo fill rule: evenodd không phụ thuộc orientation; nonzero
cần winding hole khác outer. Open gap, hole kín và nhiều component không được
đổi qua lại vô ý. Topology change có chủ đích phải ghi window/owner; không thể
vừa đổi topology vừa hứa bijection C1 mọi điểm xuyên suốt.

### 4.2 Width và tangent tại branch birth

So width cha và nhánh ở cùng outputscale/cổ nối. Có thể dùng |Δw|≤2px tại1080p
làm cảnh báo khởi đầu, nhưng nhánh hairline cần dung sai tương đối nhỏ hơn hoặc
một taper có chủ đích. Khớp tim/G1/coverage và thời điểm phát triển nhánh; width
bằng nhau một điểm chưa đảm bảo không nấc. Đừng ép delay vô hạn nếu đích chủ ý
có chuyển dày-mỏng; dựng transition profile có nguồn.

### 4.3 Union và supersampling đúng miền

Ưu tiên boolean/silhouette union native khi phù hợp. Với raster cùng shape-space,
render2×–4×, max coverage cho miền cùng owner/cùng màu rồi downsample một lần;
đây là xấp xỉ ở lưới, không đồng nghĩa union vector chính xác. Các màu/lớp
front/back chủ ý vẫn composite theo ownership, không max tất cả RGB/alpha làm
mất over/under. Dùng premultiplied alpha khi lọc/transform, kiểm fringe trên nhiều
nền. `INTER_AREA` là lựa chọn hợp lý để giảm kích thước, không filter duy nhất.
Không dùng Gaussian blur thay sửa contour/junction.

### 4.4 Boundary continuity và giới hạn IoU

Chọn biên dạng stopped hay moving. Stopped morph→hold cần cùng endpoint/coverage,
float origin và raster; kiểm b−1,b,b+1. IoU>=.995 là probe hỗ trợ ở cùng pose,
không đủ để nghiệm thu: vùng lớn che mất dấu hoặc một hairline1px. Đo diff ROI,
độ dịch/width/tangent và kiểm mắt. Moving-boundary kiểm position/velocity và
property owner theo timeline, không đòi ảnh giống hệt nhau. Settle cần mapping
đúng, không được dùng alpha-fade tráo endpoint để đạt score.

## 5. Sáu cách giảm công việc thừa mà vẫn giữ QA

1. **Đọc theo nhánh có điều kiện.** Xem phần0 và input, chọn1–2mẫu gần nhất sau
   fit sơ bộ; mở thêm nhánh nếu evidence mơ hồ. Không đọc cả73entry/31clip mỗi
   lần, cũng không cấm đọc rộng khi đang audit catalog hoặc nghiên cứu mới.
2. **Batch đo có provenance.** Một taskscript gọi helper hiện có để xuất
   mask/row/column probes, symmetry scores, topology, thickness, layout và debug
   có semantic masks. Không bịa OCR hoặc module split tự động chưa làm. Giữ
   input hash/ROI/threshold/scale, cache theo chúng; đổi input thì đo lại phần liên quan.
3. **Contact trước, zoom và playback khi cần.** Bắt đầu ít nhất20frame quanh
   cửa sổ khó và mọi boundarytriplet; thêm ô/trang nếu cần. Gom lỗi trong một
   lượt rồi sửa; chi tiết quá nhỏ cần zoom, contact không thay1×/0,25×. Không
   ép xem đúng một lưới rồi nhận hình học sạch100%.
4. **Sửa cục bộ có nguyên nhân.** Chỉnh đúng shape/matrix/window/owner hỏng,
   giữ phần đạt; không tự viết lại renderer/cài dependency. Nếu bug bắt nguồn
   chung thì sửa abstraction chung và chạy regression bị ảnh hưởng, không né
   bằng nhiều patch từng frame. Render lại window trước full phim.
5. **Tách brief và thực hiện.** Xin brief: đo/tách/fit, giao Master Brief và
   evidence; test ngắn chỉ khi cần giải một nghi ngờ hình học. Đã khóa hoặc giao
   tự làm: triển khai cửa sổ khó→QA→fullMP4; không dừng ở plan hoặc hỏi duyệt lại.
6. **Bàn giao gọn nhưng đủ dùng.** Video chính+source cần chỉnh lại, thông số thật,
   vị trí lưu và hạn chế còn lại nếu có. Không in log/code dài. Xin tài liệu thì
   giao tài liệu, không bịa link MP4. Lưu D theo quy tắc Linh; G chỉ khi D thiếu
   chỗ theo ngoại lệ đã cho. Chạy ngầm, không chiếm máy nếu không được yêu cầu.

Không hứa cắt60–80%token hoặc chính xác/thẩm mỹ100% khi chưa có phép đo phù hợp.
Tiết kiệm là tránh đọc/render lặp không cần thiết; không bỏ dữ liệu quyết định
hoặc nghiệm thu cho vừa một ngân sách tưởng tượng.

## 6. Handoff và phạm vi học

Một Master Brief có: artwork nguồn/đích và hash; assumptions/unresolved; bản đồ
vai/alpha/topology; nhánh+Fxx+clip/frame đã xem; time theo frame/owner; pivot/axis
hoặc quỹ đạo có fit; scale/position và optional text; QA windows/boundaries;
đầu ra và source bàn giao. Điền evidence thật, không copy PASS từ dự án khác.

[Quy trình4bước](ideation-playbook.md#0-4step) · [Helper planning](../scripts/workflow_tools.py)
· [Symmetry](symmetry-math.md) · [Radial](radial-math.md) · [Casebook](production-casebook.md)

Atlas này tổng hợp nguyên tắc triển khai cho họ mới. Clip của31ca vẫn là evidence
cho artwork của từng ca; không dùng chúng như bằng chứng đã xem mọi họ/nhãn hàng
liệt kê trong atlas. Tài liệu đầu vào được lưu riêng để đối chiếu, không làm lời
cam kết tự động của skill.
