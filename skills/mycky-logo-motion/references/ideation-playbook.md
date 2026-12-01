# Chọn cơ chế từ anatomy của logo đích

Dùng khi Linh đưa chữ thường + logo đích để xin ý tưởng. Concept đã khóa thì
thực hiện concept đó; không tự mở lại vòng duyệt. Đọc [13 ca đo từ video](measured-study-v4.json)
và mở đúng [clip mẫu](reference-library-v4.md) trước khi chọn. 13 ca là quan sát
trên artwork cụ thể, không phải bộ preset dùng tọa độ cũ cho logo mới.

## Năm nhánh cơ chế

| Nhánh | Điều kiện anatomy | Cách tổ chức đoạn biến | Mẫu cần mở |
|---|---|---|---|
| 1. Đặt rồi đổi nét | Hai glyph Sans đã lắp được khung đích rõ ràng | Đặt → giữ khung nếu hữu ích → đổi width/serif/khe/terminal | F43–F48: ML1,DQ,SJ,QX,CJ,CR |
| 2. Ghép và đổi nét có chồng thời gian | Có trụ/cung dùng chung và một phần dư cần nhường vai | Ghép + đổi width/serif; co phần dư có thể bắt đầu trước khi merge dừng | F49,F50,F52,F53: TR,SX,SG,ML2 |
| 3. Thay nét bằng hairline neo thân | Một nét thô không thuộc đích; phần còn lại tạo lõi đọc được | Tách phần rời → ghép lõi nghiêng → giữ lõi → vẽ cung từ nút gắn | F51: AR |
| 4. Khe vát và góc hóa | Đích có mảnh/góc nghiêng thực sự; chữ cong phải thành cạnh | Mở khe có chủ đích → ghép trong lúc đổi cung thành cạnh | F54: WD |
| 5. Glyph lõi và nét kiêm nhiệm | Morph đồng thời hai chữ tạo quá nhiều giao tranh chấp | Nhường chữ phụ → rút về lõi → đổi nét lõi → ornament → strand kiêm hai vai | F55: AROFDIEM |

Không bắt buộc placement hold cho mọi logo. Nhánh 1 có hold rõ trong mẫu;
nhánh 2 có các thao tác chồng thời gian. Thời lượng được chọn theo khả năng đọc
của artwork và yêu cầu hiện tại, không sao chép tuyệt đối mốc của mẫu.

## Mười câu hỏi trước khi chốt ý tưởng

1. Khung Sans có thể đặt hoàn chỉnh rồi đổi nét, hay chính thao tác merge cần đi
   cùng thay đổi contour? Thử lắp hình tĩnh để trả lời.
2. Trụ/cung nào thật sự dùng chung? Chỉ tô màu vai nét trong bản giải thích nếu
   cần người xem học cấu trúc; không mặc định thêm flash xanh vào intro thương hiệu.
3. Có khe dọc giữa hai vách, băng cổ ngang, hay khoảng hở ở nút cần xử lý riêng?
4. Mỗi giao điểm có owner nào? Đâu là nét trước, nét sau, đâu là miền âm mục tiêu?
5. Nét nào thật sự dư ở đích? Nó co về một nút, đi ra khỏi sân hay đổi vai?
   Không suy rằng mọi nét biến mất đều dùng opacity hoặc cùng một kiểu thu ngắn.
6. Hairline mới nối từ đâu tới đâu? Thân/eo/chân neo nào phải tồn tại trước khi vẽ?
7. Cung nào thành cạnh? Cặp corner landmarks và mặt khe nào giữ chung slope?
8. Có glyph lõi trung gian đơn giản để đọc trước khi đan thêm chữ còn lại không?
9. Terminal, vòng hở hay đuôi sóng có độ trễ riêng không? CJ cho thấy terminal
   dưới còn thay đổi sau khi giọt trên đã rõ; không ép mọi chi tiết hoàn tất cùng lúc.
10. Wordmark được đặt dưới icon, trong hốc âm hay dưới thanh khung theo artwork?
    Giữ bố cục thương hiệu, không tự áp lockup của TR/ML2 cho mọi ngành.

Sau mười câu hỏi, thử module lặp bằng overlay. Chỉ dùng F22/F24/F25/F40 khi có
bằng chứng transform khớp tĩnh. Xem mẫu P180 trong thư viện: birth pose trùng
source, quay Z thuận chiều180°, không phải lật Y hay quỹ đạo bay ra ngoài.

## Cùng chữ, khác quyết định

**ML1 / ML2:** ML1 giữ trụ trái và tách khe ở trục giữa sau khi serif đã rõ.
ML2 rút phần trên trụ trái trong cửa sổ merge rồi kéo hairline từ chân còn lại.
Đích giữ trụ trái đầy đủ thì không chọn công thức xóa trụ chỉ vì cùng tên ML.

**AR / RA:** AR giữ lõi R nghiêng, thay một vai A bằng cung mảnh neo eo.
AROFDIEM nhường A, rút R→P trước, thêm vòng rồi vẽ một strand kiêm A và chân R.
Không xóa chân R của AR chỉ vì mẫu RA khác có trạng thái P.

## Từ quan sát thành mô hình triển khai

Với mỗi nét, ghi `source_role → target_role`, anchor đầu/cuối, width profile,
counter và owner vùng giao. Tách observation khỏi implementation: video raster
không chứng minh tác giả dùng boolean, mask, skew hay opacity.

- Merge và width có thể dùng một progress liên kết; phần rút dư có window con
  chồng lên progress đó. Không tạo hold trung gian chỉ để code dễ hơn.
- Phần rút phải co theo section/arc có nguồn, giữ terminal hoặc chân neo mà đích cần.
- Nét mọc dùng prefix arc-length xuất phát tại nút gắn đã ổn định; chưa tới còn trắng.
- Khe có miền kiểm soát riêng, bảo vệ nét lân cận. Một strip sáng dần trong mẫu
  không tự chứng minh wipe trái→phải hoặc draw từ trên xuống dưới.
- Counter/inner contour được map riêng. Chủ ý đổi topology phải được ghi vào spec.
- Mỗi property có một owner theo thời gian. Không thêm rotation/scale để che lỗi morph.

Kiểm q=0,0+,0.1…1 và ranh giới phase; sau đó xem clip 1×/0,25×. Render và
kiểm geometry trước khi rút ngắn timing. Không dùng blur/fade cả glyph để giấu
mapping sai; motion blur của phép quay cứng sạch là một hiệu ứng khác.

## Cách đọc evidence

`measured-study-v4.json` ghi cửa sổ frame nguồn và PTS thật; các khoảng bao gồm
trạng thái trước/sau thay đổi, không phải keyframe tác giả khôi phục. Sai số đọc
onset khoảng một đến hai frame, đôi khi lớn hơn vì motion blur/nét bị che.

Mẫu quay màn hình P180 có VFR: F39=1.433333s, F49=1.766667s; không dùng k/30
để gán thời gian. `timeline_evidence.py` là nguồn PTS. Helper cũ `logo_lab reference`
ở bộ này được chạy trên clip CFR đã căn frame, chỉ hỗ trợ metric/contact, không tự
nghiệm thu thẩm mỹ. Các cảnh có chữ hướng dẫn và highlight được giữ trong bản đầy đủ.

## Chuẩn đề xuất và chốt triển khai

Khi xin ý tưởng, đưa 3–5 phương án khác cơ chế nếu geometry cho phép. Mỗi phương
án gồm: tên/ID; nguồn clip + frame/PTS đã xem; nhịp; bản đồ nét; điểm hợp artwork;
rủi ro và đoạn cần thử. Không bịa thêm phương án không khả thi để đủ số lượng.

Prompt lên ý tưởng:

> Dùng mycky-logo-motion. So anatomy của chữ nguồn và logo đích, mở mẫu tương ứng
> trong reference-library-v4, đề xuất 3 cơ chế khác nhau. Ghi nét giữ/chập/rút/mọc/khe,
> thời gian dự kiến, bằng chứng đã xem và rủi ro. Chưa render toàn phim.

Prompt triển khai:

> Giữ phương án đã chọn. Fit source/target, khóa từng vai nét và giao điểm. Render
> đoạn khó trước; sửa ở native geometry, xem 1×/0,25× rồi xuất MP4 hoàn chỉnh.
> Mọi thao tác chạy ngầm, lưu bản cuối và source trên D theo quy tắc của Linh.
