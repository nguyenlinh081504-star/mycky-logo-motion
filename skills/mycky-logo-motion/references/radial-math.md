# Module quỹ đạo và các thế hệ nhân bản

Đọc cùng [31 ca có video](reference-library-v7.md), [frame/PTS](measured-study-v7.json)
và [số đo radial](../assets/reference-library-v7/evidence/radial_measurements.json).
Đây là mô hình tái dựng từ raster, không khôi phục layer, anchor hay easing tác giả.
Giữ [quy tắc half-turn/mirror](symmetry-math.md) cho k=2; không áp mirror lên mọi vòng.

## Định nghĩa trước khi đo

Trong hệ màn hình x phải/y xuống, góc dương là CW. Ghi rõ:

- `c`: tâm quay đã fit từ nhiều bản đích và contour, không mặc định tâm canvas.
- `a`: anchor đo quỹ đạo. Bộ này dùng tâm **ink bbox của module ở pose đã đặt**,
  tính theo pixel center, không đồng nhất với ink centroid hoặc layer anchor gốc.
- `r0=a-c`, `R=||r0||`.
- `D_box=max(width,height)` của ink bbox icon đầy đủ trước shrink, không gồm wordmark.
- `D_circle=2*max(||p-c||)` trên các pixel mực của icon đầy đủ.

`R/D_box` và `R/D_circle` khác nhau. W có các đầu ngoài theo đường chéo nên chênh
lệch đáng kể. Không gọi bbox span là đường kính vòng tròn bao ngoài rồi dùng hai
loại D thay nhau. Cũng không dùng tâm bbox module làm tâm quay toàn cụm.

Các mask ở đây dùng grayscale<180, ROI y=200..799 của nguồn720×890. Frame chọn,
bbox, centroid, area và IoU nằm trong JSON. Blur/settling sát birth có thể đổi
bbox vài pixel. Số đo từ raster nén cần dung sai, không là geometry gốc chính xác100%.

| Ca / frame đặt | k | Pivot fit(px) | R bbox anchor | D_box / D_circle | R/D_box / R/D_circle | IoU union |
|---|---|---|---|---|---|---|
| S / F80 | 4 | (359.5,483.5) | 115.8 | 456 / 496.6 | 0.254 / 0.233 | 0.972 |
| X / F249 | 3 | (355.8,475.4) | 68.7 | 462 / 470.6 | 0.149 / 0.146 | 0.961 |
| P2 / F480 | 4 | (359.5,483.0) | 143.2 | 460 / 471.1 | 0.311 / 0.304 | 0.963 |
| A / F654 | 8 | (359.5,483.0) | 154.0 | 429 / 444.8 | 0.359 / 0.346 | 0.952 |
| B2 / F850 | 4 | (359.5,483.5) | 155.0 | 445 / 445.0 | 0.348 / 0.348 | 0.970 |
| W / F1075 | 4 | (359.5,483.5) | 112.0 | 428 / 519.0 | 0.262 / 0.216 | 0.966 |

**X là phản ví dụ của tâm chung:** ép pivot gần(359.5,483) chỉ fit union khoảng
0.633. Tìm rộng cho ứng viên khoảng(355.8,475.4), IoU≈0.961. Ba component riêng
có centroid/diện tích hỗ trợ việc kiểm center; fit contour là chứng cứ độc lập
với các điểm sinh từ chính mô hình. Không lấy tâm bbox icon cho k=3 theo thói quen.

**A:** pose trước clone được chọn cho R/D_box≈0.359; không ép vào giới hạn
0.17–0.35 ghi trong brief. Các tỷ lệ là kết quả theo định nghĩa/pose cụ thể,
không là khoảng đẹp mặc định cho mọi logo mới.

## Đặt module lên quỹ đạo

Trước clone, hoàn thiện module và đăng ký pose vào cấu trúc đích. Tách geometry,
orientation, placement và radius thành vai rõ. Một pre-place có thể gồm dịch và
quay; S F70→F80 fit pre-angle khoảng **−45°** theo CW-positive, không phải90°.
Sau đó các clone của S quay thêm **+90° CW**. Hai góc thuộc hai pha khác nhau.

Không thêm nhịp dừng rồi nhích tiếp chỉ để code dễ hơn. Một số onset clone sát
đuôi pre-place; raster còn blur/settling. Khóa snapshot theo pose đích sạch đã
register, kiểm q=0/0+ bằng coverage. Đừng copy một frame blur làm artwork chuẩn.

## Chained sequential k=3,4

Với module đã đặt p, `Δ=2π/k`, `s=E(q)` đơn điệu, các bản đã dừng là:

```text
g_l = c + R(lΔ)(p-c), l=0..j-1
child_j(q) = c + R((j-1+s)Δ)(p-c), j=1..k-1
```

Tức child mới sinh trùng **parent j−1 vừa dừng**, rồi quay thêm Δ. Các bản cũ
đứng yên trong không gian cụm. Chỉ ghi angle0 cho mọi child sẽ làm birth rơi về
bản gốc và tạo đường bay dài sai mẫu. Nếu dùng transform lồng, chụp pose parent
trước khi copy; không vừa kế thừa góc parent vừa cộng lại nó lần thứ hai.

- S: bốn module, ba nhịp90°.
- X: ba module, hai nhịp120°.
- P2: bắt đầu dưới-phải, đi dưới-trái → trên-trái → trên-phải.
- B2: bắt đầu trái, đi trên → phải → dưới.
- W: bắt đầu trên, đi phải → dưới → trái.

Mốc frame đo của từng nhịp ở casebook/JSON. Những khoảng thường gần0.33s hoặc
0.4–0.5s trong mẫu không là hằng số runtime, cũng không khôi phục duration tác giả
chỉ từ blur. “10frame” có thể nghĩa10ảnh hoặc10khoảng; ghi inclusive/exclusive rõ.

## Binary doubling1→2→4→8

A không phải8bản bật đồng thời và không phải7birth nối đuôi. Ở mỗi thế hệ, copy
**toàn bộ cohort hiện có**:

```text
n=1: giữ1, copy1 rồi quay cohort mới180°
n=2: giữ2, copy2 rồi quay cohort mới90° đồng thời
n=4: giữ4, copy4 rồi quay cohort mới45° đồng thời

existing_j = c + R(2πj/n)(p-c), j=0..n-1
new_j(q) = c + R((π/n)*s)(existing_j-c)
```

q=0 mỗi child trùng parent riêng; số **pose khác nhau** vẫn n. q=1 có2n pose
đều vòng. Khi render, union/coverage đúng owner; không cộng alpha khiến birth đậm
lên. Giữ cohort cũ, chỉ cohort mới chuyển động. Kiểm từng thế hệ ở q=0,.5,1.

Quan sát A cho1/2/4/8component tại các pose F654/F669/F684/F705. Mask ngưỡng180
cho diện tích khoảng4321/8729/17372/34632pixel, gần1/2/4/8 lần nhưng không đúng
tuyệt đối. Frame trung gian cho thấy1, rồi2, rồi4bản mới cùng chuyển động, nên
có cơ sở phân biệt cohort. **Diện tích gần2× một mình không chứng minh binary**:
scale, width, opacity, blur và overlap cũng đổi diện tích.

Các window đã bracket có thể khoảng0.5s vì blur bắt đầu trước mốc brief. Không
ép các window quan sát thành đúng0.40s rồi gán đó là timing gốc.

## Source retirement và module draw/reveal

X, B2, W cho thấy chữ gốc chuyển xám/sáng đi trong lúc các cung module mới xuất
hiện lần lượt. Đây là thay vai có chủ đích, không đủ chứng cứ cho một contour
point-morph liên tục từ mọi nét Sans. Tách hai owner:

1. Source glyph có coverage retirement theo cửa sổ đã quan sát.
2. Module mới có geometry riêng và reveal theo nhánh/arc có neo.

Một bản dựng vector có thể dùng prefix arc-length với clip miền hẹp cho từng
nhánh, nhưng không nhận đó là source tác giả. Kiểm cả frame cuối nhánh trước,
frame đầu nhánh sau và crossing: mask quét quá rộng sẽ bật nét chưa tới.
Không dùng toàn-glyph crossfade để giấu correspondence sai; với cơ chế replacement
đã chọn, phải nói rõ glyph nào retire và module mới nào đang được dựng.

Mặc định geometry module ổn định trước nhân khi tái hiện các mẫu này. Brief
khác có thể chọn overlap khác; kiểm theo owner, không biến thứ tự thành luật cấm
mọi dự án cùng morph và quay. F40 là một họ radial tuần tự cũ, không buộc mọi k=8
phải đi qua8birth riêng; F71 cung cấp cohort doubling.

## Accent và thu lockup

B2 có sao tâm sau khi đủ4cánh và một hold ngắn. Window F884–897 bao chấm nhỏ
đến sao đầy đủ; sao đã manh nha khoảng29.5s. Chỉ thêm accent nếu artwork thật có,
không rải sao vào các radial khác. Sao dùng cùng tâm và group shrink của icon.

Icon trong6mẫu thu về khoảng0.5×, đồng thời thường dịch lên để đặt wordmark.
Đo scale trên **icon-only pose trước chữ**, không lấy bbox của lockup gồm tên:
thử lấy frame có wordmark đã làm tỷ lệ A/B2 sai rõ. Thời gian thu và hold chọn
theo yêu cầu mới; không đóng đinh0.40s hoặc tự thêm slogan.

## Helper và nghiệm thu

`symmetry_geometry.py` có thêm `radial_point`, `sequential_phase`, `binary_phase`,
`orbit_metrics`. q vào các hàm là progress tuyến tính; truyền `smootherstep(q)`
nếu cần easing. Điểm đã pre-place/pre-rotate là input, không tự suy glyph/module.

7test radial kiểm k=3/4/8, bán kính, birth từ parent vừa dừng, các bản cũ đứng
yên, số child/cohort và công thức thế hệ. Chạy `python scripts/self_test.py` để
kiểm cùng8test đối xứng và catalog. Test số không thay overlay/counter QA.

Trước nghiệm thu: fit module/pose tĩnh → gán ancestry từng child → kiểm birth
coverage và radius qua mọi q → soi khe/counter/terminal → playback1×/0,25× → kiểm
file. Native PTS giữ nguyên trong clip riêng; nguồn7 CFR30 nhưng không lấy con số
này làm lý do bỏ đo PTS cho video sau.
