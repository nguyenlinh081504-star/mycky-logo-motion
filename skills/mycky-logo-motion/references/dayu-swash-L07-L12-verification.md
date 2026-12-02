# DAYU swash L07–L12 — bản cập nhật và kiểm tra ngày 03/12/2026

Đã cập nhật đủ sáu tầng tại `D:/Codex/skills/mycky-logo-motion`
(junction tới `D:/DỮ LIỆU DÀNH CHO AI/Codex/skills/mycky-logo-motion`).
Lab V22 đã thay bộ glyph stroke đều bằng contour tô kín dựng lại từ frame
WF/BJ/JW của video mẫu, giữ serif, nét thanh–đậm và khoảng âm.

## Sáu tầng đã lưu

| Tầng | Kết quả |
|---|---|
| 1. Media | Đủ 6 MP4 L07–L12, 14 JPG được cung cấp (7 overview + 7 deep, gồm 6 dải riêng 12 frame); SHA-256 giống đầu vào. Có thêm source đầy đủ và 6 dải trích thật 6fps. |
| 2. Playbook + ledger | Nối addon và đủ 37 dòng bảng giải phẫu, tương ứng 25 hàng ánh xạ nét; thêm 6 record ledger. Nội dung playbook và 8 record cũ được giữ. |
| 3. Study + recipe | O35–O40, V22 A–F và dòng tra nhanh; tổng 9 nguồn, 40 quan sát, 22 biến thể. Giữ các cơ chế F hiện có và V01–V21. |
| 4. Helper | `extendSwashArcLength()` thuần: adaptive arc-length có bound, nghịch đảo tổng khoảng cách, split de Casteljau, taper/normal, kiểm G1, snapshot thân. |
| 5. Lab SVG | Selector A/C/D, scrub q, playback 1×/0,25×, debug G1/taper; body tô kín và matrix giữ cố định. |
| 6. Graph + test | Knowledge graph đã nối; test mới có trường hợp lỗi, q/end, monotone, unequal lengths, stationary parameter và reverse seek. |

## Sửa hình Lab V22

- Giữ silhouette thật từ reference thay cho Wf/BJ/JW nét đơn sơ ban đầu.
- Làm sạch contour trong từng đoạn có mốc góc; giảm các gợn bám theo pixel.
- Sửa khe hở đuôi WF bằng cách đặt gốc đúng mặt cắt terminal.
- Sửa gờ vuông trên vai B bằng cách đặt mặt cắt gốc swash nằm trong nét thân.
- Render A/C/D liên tục 60fps: 270 frame/4,5s; 241 trạng thái q riêng và hold cuối.
  Mỗi trạng thái đều kiểm body path và matrix không đổi. File MP4 giải mã đủ 270 frame.

[Mở Lab tương tác](video-recipe-lab.html#v22Card) ·
[Xem MP4 60fps mới](../assets/lessons/dayu_swash_L07_L12/evidence/LAB_V22_FILLED_PREVIEW_60fps.mp4) ·
[Source contour chỉnh sửa được](../scripts/dayu-swash-native-geometry.json) ·
[Kết quả máy đọc được](dayu-swash-L07-L12-verification.json).

![Lab V22 đã sửa](../assets/lessons/dayu_swash_L07_L12/evidence/LAB_V22_FILLED_PREVIEW.jpg)

## Kiểm tra test-video-recipes.cjs

Lệnh: `node scripts/test-video-recipes.cjs`.

Exit 0: bộ v2.2 gốc PASS, DAYU cũ **18/18 nhóm PASS**, V22 mới **15/15 nhóm PASS**.
Đã kiểm prefix theo tổng độ dài, đối chiếu tích phân Simpson độc lập, endpoint,
G1, taper, freezeBody, reverse seek và đầu vào không hợp lệ. Giải số không được
gọi là arc-length đại số chính xác; helper trả sai số có bound.

## Kiểm tra self_test.py

Lệnh: `python scripts/self_test.py`.

**75/75 test PASS**, 0 failure, 0 error; `Ran 75 tests in 18.931s — OK`.
Bao gồm decode/hash media, đủ bảng giải phẫu, provenance/cut windows, ledger,
graph, ignore media và các test nền có sẵn.

## Kiểm tra bổ sung

- `quick_validate.py`: **Skill is valid!**
- Legacy SVG V20/V21: 24 mẫu pha, DOM scrub/debug/play và reverse seek PASS.
- SVG V22: 24 mẫu gồm lân cận nối cubic; selector/scrub/debug/play 1×/0,25×,
  reverse seek, body path + viewport matrix cố định PASS.
- Kiểm liên kết mực trên 12 trạng thái swash render tại 1080×570 PASS; có tính
  coverage antialias để không nhầm đầu hairline dưới pixel thành khe hở thật.
- Audit cuối: 20 media đầu vào byte-identical, các source/observation/ledger cũ
  không đổi, 21 recipe cũ còn đủ, 37 dòng bảng anatomy giữ nguyên nội dung.
- Kiểm actual `.gitignore` bằng `git check-ignore --stdin -z` qua bộ Python;
  metadata/code vẫn đọc được, media/evidence local được ignore theo yêu cầu gói.

## Phạm vi và nguồn

Nguồn là **大鱼品牌设计 / Kuaishou**, tách khỏi @mycky1508. L09 và L11 có đoạn
chuyển nhanh/cut; không nhận đó là chứng cứ morph liên tục. Tài liệu ghi rõ khi
áp dụng phải dựng vector liên tục 60fps; BQ lật một B, không sinh thêm B như V21.

Các contour được phục dựng từ raster video, không phải vector gốc của tác giả.
Lab q chỉ minh họa pha kéo swash sau khi thân đã khóa. WF giữ sẵn cung trong
monogram và dùng ngọn taper nhọn; đầu nib có trọng lượng ở clip gốc khác demo này.
Kiểm DOM bằng JSDOM và render native SVG bằng librsvg không chứng nhận tương thích
trình duyệt thực. Trạng thái các bài mới vẫn **not_client_validated**; PASS kỹ thuật
không thay nghiệm thu thẩm mỹ trên artwork của khách.
