# Chọn cơ chế từ anatomy của logo đích

Khi Linh đưa chữ thường và logo đích để xin ý tưởng, đọc [19 ca đo từ video](measured-study-v5.json)
và mở đúng [clip mẫu](reference-library-v5.md) trước khi chọn. Brief đã khóa thì
thực hiện phương án đó; không tự mở lại vòng duyệt. Các ca là quan sát trên artwork
cụ thể, không phải preset mang tọa độ của logo cũ sang logo mới.

## Tám nhánh cơ chế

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

Không buộc mọi logo có placement hold. Nhánh 1 có hold rõ trong mẫu, nhánh 2
có thao tác chồng thời gian. Nhánh 6–8 có hold ở một số bước để đọc cấu trúc,
không cấp phép thêm nhịp dừng rồi nhích vị trí không có mục đích. Timing dựa
trên artwork và yêu cầu hiện tại; mốc nguồn là chứng cứ, không là thời lượng bắt buộc.

## Mười hai câu hỏi để chọn cơ chế

Trước hết xác định một glyph hay tổ hợp hai–ba glyph; không đoán từ tên thương hiệu.

**Nhánh một chữ:**

1. Đích là outline trang sức hay vòng nan? M cần tách ruột khỏi outline; e cần
   các miền khe theo profile nan. Cùng nhánh 6 nhưng không dùng chung một phép carve.
2. Khung chữ cần thành biểu tượng ngành nào? H1 bẻ bridge thành mái; G góc hóa
   cung thành vành đa giác. Nút gắn nào phải còn liền trong quá trình này?
3. Chữ cần đổi góc trước khi thêm lá/biểu tượng? Q cho thấy đuôi đổi hướng rồi
   retire đuôi dày trong khi cuống và lá xuất hiện. Kiểm tâm và fit tĩnh trước
   chọn quay cứng; vòng gần tròn không tự chứng minh cả thân đang quay.
4. Chữ đích là miền âm giữa hoa văn như H2? Khóa corridor trước; nền trắng của
   clip không chứng minh alpha. Bản xuất trong suốt phải có miền trừ thật.
5. Phần nào lặp được bằng transform? Thử overlay toàn glyph hoặc **local module**
   đúng phạm vi. G chỉ lặp chevron, không nhân toàn G. e có nhiều nan không tự
   chứng minh nan đồng dạng. Chọn F21–F26/F40 khi fit thực sự đạt.

**Nhánh hai–ba chữ:**

6. Khung Sans đã đặt hoàn chỉnh được rồi mới đổi nét (nhánh 1), hay merge phải
   đi cùng đổi contour (nhánh 2)? Thử lắp hình tĩnh để trả lời.
7. Trụ chung cần khe dọc ML1 hay băng cổ TR? Tách window của khe; strip sáng
   dần không tự chứng minh wipe từ trái sang phải hoặc từ đỉnh xuống đáy.
8. Giao điểm nào cần owner trước/sau và miền âm stencil? Gán từng crossing
   của DQ, CR, QX, SJ; không cắt bằng một mask quét cả logo.
9. Nét dư co về nút, ra khỏi sân hay đổi vai? AR cho mảnh trái A rời sân rồi
   mọc hairline neo eo; ML2 rút trụ trái và kéo hairline khi artwork cần khung.
10. Cung cần thành cạnh WD hay giữ cong thành giọt CJ/đuôi QX? Terminal có độ
    trễ riêng; giọt CJ dưới chưa hoàn tất khi giọt trên đã rõ.
11. Có thể rút về glyph lõi để giảm giao điểm rồi đan strand kiêm nhiệm như
    AROFDIEM không? Không xóa chân R của AR chỉ vì RA khác có lõi P.
12. Wordmark nằm dưới icon, trong hốc âm hay dưới thanh khung theo artwork?
    Không tự thêm slogan hoặc áp lockup TR/ML2 cho thương hiệu khác.

Mẫu P180 minh họa clone sinh trùng source, quay Z thuận chiều 180° quanh tâm
cố định. Không thay bằng flip Y, quỹ đạo bay rộng hoặc nhịp lệch vị trí trước quay.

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

`measured-study-v5.json` ghi 19 ca, source frame và PTS thật. Khoảng bao gồm
trạng thái trước/sau thay đổi, không phải keyframe tác giả khôi phục; sai số onset
khoảng một–hai frame, lớn hơn khi blur/che nét. System 4 là hệ chữ đơn, dùng
**source_key=5** vì source 4 đã dành cho P180; không dùng số system làm số nguồn.

P180 là VFR: F39=1.433333s, F49=1.766667s. Không lấy k/30 làm thời gian của nó.
`timeline_evidence.py` giữ PTS gốc; `logo_lab reference` trong bộ này chỉ chạy
metric/contact trên clip CFR căn frame. Các kết luận hình học vẫn cần nhìn clip.

Sửa các giả định trong brief theo chứng cứ: không khẳng định hướng wipe ML1/TR,
không gọi AR là mảnh trái co tại chỗ, không ép cleanup SG là pha tách hoàn toàn,
không áp số nan e, không gọi pendant M là mọc xuống hoặc Q là pure point-morph.

## Chuẩn đề xuất và triển khai

Khi xin ý tưởng, đưa 3–5 phương án khác cơ chế nếu geometry cho phép. Không bịa
phương án sai artwork cho đủ số. Mỗi phương án gồm năm ý:

1. Tên, nhánh 1–8 và chuỗi Fxx.
2. Nhịp từng pha với thời lượng dự kiến; tách rõ thời gian mẫu và thời gian đề xuất.
3. Bản đồ nét giữ/chập/rút/mọc/khe/coverage và clip + frame/PTS đã xem.
4. Điểm hợp hình học và tinh thần thương hiệu.
5. Rủi ro cần render thử, đoạn xem 0,25× và điều kiện loại phương án.

Prompt ý tưởng:

> Dùng mycky-logo-motion. So anatomy chữ nguồn và logo đích, mở mẫu tương ứng
> trong reference-library-v5. Đề xuất 3 cơ chế khả thi, ghi vai nét, timing dự kiến,
> bằng chứng đã xem và rủi ro. Chưa render toàn phim.

Prompt thực hiện:

> Giữ phương án đã chọn, fit source/target và khóa owner từng vai/giao điểm.
> Render đoạn khó trước, kiểm native geometry và playback 1×/0,25× rồi xuất MP4.
> Chạy ngầm, lưu bản cuối và source trên D theo quy tắc của Linh.
