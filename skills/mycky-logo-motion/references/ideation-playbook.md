# Chọn cơ chế từ anatomy của logo đích

Khi Linh đưa chữ thường và logo đích để xin ý tưởng, đọc [25 ca đo từ video](measured-study-v6.json)
và mở đúng [clip mẫu](reference-library-v6.md) trước khi chọn. Brief đã khóa thì
thực hiện phương án đó; không tự mở lại vòng duyệt. Các ca là quan sát trên artwork
cụ thể, không phải preset mang tọa độ của logo cũ sang logo mới.

## Chín nhánh cơ chế

| Nhánh | Điều kiện hình học ở đích | Tổ chức đoạn biến | Mẫu cần mở |
|---|---|---|---|
| 1. Đặt rồi đổi nét | Hai glyph Sans đã lắp được khung đọc rõ | Đặt → giữ khung nếu hữu ích → đổi width/serif/khe/terminal | F43–F48: ML1, DQ, SJ, QX, CJ, CR |
| 2. Ghép và đổi nét chồng thời gian | Có trụ/cung chung và phần dư cần nhường vai | Ghép + đổi nét; rút phần dư có thể bắt đầu trước khi merge dừng | F49, F50, F52, F53: TR, SX, SG, ML2 |
| 3. Thay nét bằng hairline neo thân | Nét thô không thuộc đích; phần còn lại làm lõi | Tách phần rời → ghép lõi nghiêng → vẽ cung từ nút gắn | F51: AR |
| 4. Khe vát và góc hóa | Có khe/góc nghiêng thực; cung cần thành cạnh | Mở khe → ghép đồng thời duỗi cung thành cạnh | F54: WD |
| 5. Glyph lõi và nét kiêm nhiệm | Morph hai chữ cùng lúc gây nhiều giao tranh chấp | Nhường chữ phụ → rút lõi → đổi nét → chi tiết → strand kiêm hai vai | F55: AROFDIEM |
| 6. Khối thành viền hoặc nan | Một chữ đích là khung mảnh hay vòng chia nan | Đổi khung → rút coverage ruột hoặc mở khe xuyên tâm → chi tiết/màu | F56: e; F58: M |
| 7. Khung chữ và biểu tượng ngành | Đích có mái, lá, đa giác hoặc vạch tốc độ | Đổi khung/góc → chi tiết có neo hoặc lặp một module cục bộ | F57: H1; F59: Q; F60: G |
| 8. Chữ thành miền âm giữa hoa văn | Chữ đọc qua corridor trống trong miền dương | Uốn chữ → bọc hoa văn → nhường coverage chữ để lộ miền âm | F61: H2 |
| 9. Module và đối xứng | Đích có module thực sự fit bằng half-turn hoặc reflection | Chuẩn bị module → giữ pose → pre-rotate nếu cần → clone đúng scope → quay/lật + căn tâm | F62–F67: P, B, L1, C, J, L2 |

Không buộc mọi logo có placement hold. Nhánh 1 có hold rõ trong mẫu, nhánh 2
có thao tác chồng thời gian. Nhánh 6–8 có hold ở một số bước để đọc cấu trúc,
không cấp phép thêm nhịp dừng rồi nhích vị trí không có mục đích. Timing dựa
trên artwork và yêu cầu hiện tại; mốc nguồn là chứng cứ, không là thời lượng bắt buộc.

## Mười lăm câu hỏi để chọn cơ chế

Thử cấu trúc lặp bằng overlay trước, rồi phân một glyph hay tổ hợp chữ. Không
ép logo vào nhánh đối xứng nếu chỉ một phần nhỏ lặp như mũi tên G.

**Luồng module đối xứng:**

1. Phản chiếu trái–phải có giữ đúng vai trên/dưới và fit contour không? B dùng
   chung body trụ; J có hai trụ và khe. Dấu trừ/cộng gap phụ thuộc phía clone.
2. Half-turn180° có fit đúng module không? Một cặp midpoint chỉ gợi ý pivot;
   cần nhiều cặp và outer/inner overlay. P phải tách core và đuôi cha; không phải
   mọi glyph đều clone nguyên vẹn. Endpoint không phân biệt chiều CW/CCW.
3. Module cần pose nghiêng trước clone như C không? Fit pre-angle theo đích;
   mẫu C gần35° trong raster, không gán25° cho mọi C. Clone từ snapshot đã nghiêng.
4. Geometry nào đóng băng, nét nào cha giữ riêng, cụm có dịch tâm không?
   Tái hiện thứ tự mẫu khi đã chọn; brief khác có thể chọn thứ tự khác. Không
   biến morph→hold→clone thành luật toàn cục hoặc thêm hold người dùng đã bỏ.

**Luồng một chữ chính, không lặp toàn module:**

5. Đích là outline M hay vòng nan e? Tách ruột khỏi outline hoặc mở khe theo
   profile nan. Không mặc định cùng một carve hoặc số nan cố định.
6. Khung thành mái H1 hay đa giác G? Nút nào phải nối? G chỉ được fit và nhân
   chevron cục bộ đầy đủ, không lấy chứng cứ local_arrow cho clone cả G.
7. Cần đổi góc trước lá/biểu tượng như Q không? Kiểm tâm và fit tĩnh; giữ riêng
   retirement đuôi dày và reveal cuống/lá, không khẳng định pure point-morph.
8. Chữ đích là corridor âm H2? Khóa miền âm trước hoa văn; raster trắng không
   chứng minh alpha, bản trong suốt phải kiểm trên nhiều nền.

**Luồng hai–ba chữ ghép:**

9. Đặt Sans xong rồi đổi nét (nhánh1), hay merge chồng đổi contour (nhánh2)?
   Thử khung tĩnh; không buộc mọi phương án có placement hold.
10. Trụ chung cần khe dọc ML1 hay băng cổ TR? Strip sáng dần không tự chứng minh
    wipe trái→phải hoặc đỉnh→đáy; gán window và miền khe riêng.
11. Crossing nào cần owner trước/sau và stencil? Map DQ, CR, QX, SJ từng nút,
    không quét một mask qua cả logo.
12. Nét dư co về nút, rời sân hay đổi vai? AR có mảnh trái rời sân rồi hairline
    neo eo; ML2 rút trụ và kéo khung khi artwork thật cần.
13. Cung cần thành cạnh WD hay giữ cong thành giọt CJ/đuôi QX? Terminal có độ
    trễ riêng; không ép tất cả chi tiết xong cùng frame.
14. Có glyph lõi giảm tranh chấp giao điểm như AROFDIEM không? Không xóa chân R
    của AR chỉ vì RA khác có lõi P.
15. Wordmark nằm dưới icon, trong hốc hay dưới thanh khung theo artwork? Không
    tự thêm slogan hoặc áp bố cục TR/ML2 sang thương hiệu khác.

Đọc [toán học đối xứng](symmetry-math.md) trước khi code pivot/flip. Mẫu P180 cũ
là bài quay nguồn riêng; không đồng nhất nó với POUPOUJES có core/đuôi cha khác.

## Cùng chữ, khác quyết định

**ML1 / ML2:** ML1 giữ trụ trái và mở khe giữa sau serif; ML2 rút phần trên
trụ trái trong lúc merge rồi kéo hairline từ chân còn lại. Đích giữ trụ đầy đủ
thì không chọn công thức xóa trụ chỉ vì cùng tên ML.

**AR / RA:** AR giữ lõi R nghiêng, thay một vai A bằng cung mảnh neo eo.
AROFDIEM nhường A, rút R→P, thêm vòng rồi vẽ strand kiêm A và chân R. Chọn theo
vai nét đích và mật độ giao điểm, không theo thứ tự chữ trong tên.

**H1 / H2:** H1 giữ hình dương kiến trúc: trụ + mái + rãnh mạch/node.
H2 uốn hai trụ thành sóng rồi dùng corridor chữ làm miền âm giữa hoa văn vàng.
Không dùng mái nhà cho H2 hoặc thêm hoa văn cho H1 chỉ vì cùng chữ H. Ngành hàng
hỗ trợ diễn giải; bằng chứng quyết định vẫn là hình học artwork.

**L1 / L2:** L1 là italic có giọt và có dịch cả cặp vào khung; L2 là trụ vát/cung lưỡi liềm. Cùng L và half-turn nhưng module, pivot tương đối và dịch cụm khác. Chọn theo contour và vai nét, không lấy tọa độ mẫu cũ.

## Từ quan sát thành mô hình triển khai

Ghi từng vai `source_role → target_role`, anchor, tangent, width profile,
counter và owner giao điểm. Đánh dấu rõ điều nhìn thấy và cách dựng đề xuất.
Raster không khôi phục được boolean, mask, skew, alpha hay source tác giả.

- Merge và width có thể chia progress; rút dư dùng window con có overlap.
- Nét mọc dùng prefix theo arc-length khi có bằng chứng hoặc concept cần draw-on.
  Không gọi mọi chi tiết xuất hiện là nét mọc: pendant M hiện cả vòng từ nhạt
  sang đậm; Q retire đuôi dày và reveal cuống/lá cục bộ.
- Coverage cục bộ có vai rõ, khớp mẫu là hợp lệ. Không fade/crossfade cả glyph
  để giấu mapping sai. Giữ hình học và coverage là hai thuộc tính có owner riêng.
- Outline M: giảm coverage vùng ruột đồng đều như quan sát; không mặc định có
  mép carve chạy từ trong ra ngoài. Kiểm width tại corner và đoạn cong.
- H1: node/rãnh overlap. Node có tâm trên đường mạch; bridge nối vào trụ đang biến.
- G: phục dựng **chevron cục bộ đầy đủ** rồi fit hai vạch; crop thiếu một mảnh
  pixel không tạo thành module hoàn chỉnh. Thân G không tham gia clone.
  Khi dùng helper `select`, `repeat_structure=verified` phải có
  `repeat_fit_evidence` ghi đúng phạm vi local_arrow và ảnh overlay đã xem.
  Chứng cứ này không chứng minh toàn G lặp được hay cho phép đổi sang F25.
- H2: hoa văn có miền trừ corridor từ đầu, sau đó retire H đen. Nếu cần alpha,
  kiểm corridor trên nền trắng, đen và màu khác; tô trắng không bằng trong suốt.
- Counter/inner contour map riêng; mọi đổi topology có chủ đích được ghi vào spec.
  Mỗi property chỉ có một owner theo thời gian; không thêm scale/rotation che morph.

Kiểm q=0, 0+, 0.1…1 và frame sát ranh giới phase, rồi xem 1×/0,25×.
Geometry đạt trước khi rút ngắn timing. Kiểm codec/hash không thay nghiệm thu thị giác.

## Đọc chứng cứ đúng phạm vi

`measured-study-v6.json` ghi 25 ca, source frame và PTS thật. Khoảng bao gồm
trạng thái trước/sau thay đổi, không phải keyframe tác giả khôi phục; sai số onset
khoảng một–hai frame, lớn hơn khi blur/che nét. System 4 là hệ chữ đơn, dùng
**source_key=5** vì source 4 đã dành cho P180; không dùng số system làm số nguồn.

Hệ đối xứng là `system=5`, dùng **source_key=6**. Nguồn6 có927frame trong32.266667s và41 khoảng PTS dài1/15s; không dùng k/30 hoặc suy nguyên nhân từ con số này.

P180 là VFR: F39=1.433333s, F49=1.766667s. Không lấy k/30 làm thời gian của nó.
`timeline_evidence.py` giữ PTS gốc; `logo_lab reference` trong bộ này chỉ chạy
metric/contact trên clip CFR căn frame. Các kết luận hình học vẫn cần nhìn clip.

Sửa các giả định trong brief theo chứng cứ: không khẳng định hướng wipe ML1/TR,
không gọi AR là mảnh trái co tại chỗ, không ép cleanup SG là pha tách hoàn toàn,
không áp số nan e, không gọi pendant M là mọc xuống hoặc Q là pure point-morph. Với hệ đối xứng, không gọi P là nguyên glyph fit100%, không dùng tâm bbox icon cho mọi pivot, không giữ dấu+gap/2 khi clone nằm trái, không lấy25° làm góc C đã đo.

## Chuẩn đề xuất và triển khai

Khi xin ý tưởng, đưa 3–5 phương án khác cơ chế nếu geometry cho phép. Không bịa
phương án sai artwork cho đủ số. Mỗi phương án gồm năm ý:

1. Tên, nhánh 1–9 và chuỗi Fxx.
2. Nhịp từng pha với thời lượng dự kiến; tách rõ thời gian mẫu và thời gian đề xuất.
3. Bản đồ nét giữ/chập/rút/mọc/khe/coverage và clip + frame/PTS đã xem.
4. Điểm hợp hình học và tinh thần thương hiệu.
5. Rủi ro cần render thử, đoạn xem 0,25× và điều kiện loại phương án.

Prompt ý tưởng:

> Dùng mycky-logo-motion. So anatomy chữ nguồn và logo đích, mở mẫu tương ứng
> trong reference-library-v6. Đề xuất 3 cơ chế khả thi, ghi vai nét, timing dự kiến,
> bằng chứng đã xem và rủi ro. Chưa render toàn phim.

Prompt thực hiện:

> Giữ phương án đã chọn, fit source/target và khóa owner từng vai/giao điểm.
> Render đoạn khó trước, kiểm native geometry và playback 1×/0,25× rồi xuất MP4.
> Chạy ngầm, lưu bản cuối và source trên D theo quy tắc của Linh.
