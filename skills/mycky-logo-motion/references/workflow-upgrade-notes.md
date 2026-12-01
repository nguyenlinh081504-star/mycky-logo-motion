# Phân tích tích hợp brief quy trình4bước

Nguồn: [brief nguyên bản](provided-briefs/06_supplied_4step_workflow.md).
Yêu cầu trực tiếp của Linh: đọc, phân tích và cài vào skill trên GitHub.
Các câu trong brief là spec đầu vào để đánh giá; không tự trở thành bằng chứng
OpenCV, công thức đã hiệu chuẩn, hoặc ngoại lệ thay yêu cầu người dùng.

## Đã tích hợp

- Mục0 ngay đầu ideation-playbook: đủ5thao tác giải mã; IF→THEN có clip/Fxx;
 6cổng loại, thang100đ; layout, parent matrix,8pha; QA và bàn giao.
- Atlas8họ logo,6nhóm ngành,10diagnostics,4nguyên tắc geometry,6cách giảm việc thừa.
- Helper tính layout/time/QA/scoring và test; không tự nhận semantic extraction.
- Không thay73công thức,31case và bất kỳ media nào; giữ nguyên phần playbook cũ.

## Các điểm đã hiệu chỉnh trước áp dụng

| Nội dung đầu vào | Bản áp dụng và lý do |
|---|---|
|IoU>=.70 tự chọn clone; .70–.95 phải settle20% |Chỉ probe. Self-symmetry của icon chưa chứng minh module fit. Giữ nhánh cạnh tranh; fit semantic module/contour trước. Settle chỉ khi residual có mapping đúng.|
|row_sum==0 tách chính xác3cụm |Các khoảng trống chỉ gợi ý hàng; dấu/slogan dính/màu/nhiều component cần layer/ROI và kiểm mắt.|
|Đếm holes suy chữ và sốcontour bắt buộc |Đếm topology phụ thuộc threshold, không nhận chữ. Nested dùng tree-depth;0hole không suy1outer.|
|Cấm mọi bbox cut; mọi module phải là nguyên glyph |Crop đo hợp lệ. Semantic split phải giữ vai đầy đủ; POUPOUJES có core/đuôi riêng đã đo, không ép nguyên glyph.|
|Xóa chữ rõ để vẽ mới luôn bị loại |X/B2/W có retirement+module reveal là cơ chế đã xem. Loại ancestry vô căn cứ hoặc fade che mapping, không cấm cơ chế đúng.|
|Endpoint100%; mọi nguyên tắc ngưỡng đúng mọi logo |Tách goal từ guarantee. IoU và2px chỉ probe; kiểm localcounter/dấu, width/tangent và outputscale.|
|sLock=900/W đảm bảo lề90px |Thêm Hsafe/Hfull; lề90px chỉ khi widthbinds. Envelope/center kiểm trong safe canvas.|
|Khoảng thời gian xấp xỉ luôn tổng5.20s |Cấp lịch half-open chính xác312frame và overlap text; không slogan thì event không tồn tại, hold điều chỉnh trong ngân sách.|
|max(alpha) đồng nghĩa union hình học |Là xấp xỉ coverage trên lưới. Geometry/crossing/màu cần owner; không max mọi layer làm mất cấu trúc.|
|Mọi contour cùngCW và compound fill |Winding theo fillrule: evenodd khác nonzero; hole phải map riêng và phù hợp orientation.|
|Một lưới đúng20frame, một lần xem đủ |Ít nhất20 và mọi boundarytriplet; tăng ô/zoom nếu cần, xem1×/.25×. Moving boundary không đòi pixel giống nhau.|
|Đọc đúng1nhánh, cấm test trước brief, hứa tiết kiệm60–80%token/đúng100% |Đọc theo nhánh có evidence, mở thêm khi mơ hồ; test ngắn giải nghi ngờ khi cần. Không hứa số tiết kiệm hoặc độ đúng không đo.|
|Màu luôn sau, khung luôn sau, dấu luôn sau |Các chiến lược ưu tiên để thử theo artwork/brief, không luật cấm phương án khác.|
|Thang100đ dùng helperselect hiện tại |Helper mới dùng30/30/25/15 rõ tên. Selector cũ giữ profile5tiêu chí để không thay behavior/ngầm báo sai điểm.|

[Quy trình](ideation-playbook.md#0-4step) · [Atlas](motion-knowledge-atlas.md)
· [Helper](../scripts/workflow_tools.py)
