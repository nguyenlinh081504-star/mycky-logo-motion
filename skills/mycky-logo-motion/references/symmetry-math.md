# Quay phẳng, phản chiếu và module đã register

Đọc cùng [6 ca hệ đối xứng](reference-library-v6.md), [frame/PTS](measured-study-v6.json)
và [fit raster](../assets/reference-library-v6/evidence/symmetry_fit_evidence.json).
Các công thức sau là mô hình dựng kiểm được; không tuyên bố khôi phục source tác giả.

## Chọn module trước khi chọn pivot

Không bắt đầu từ tâm canvas hay tâm bbox toàn icon. Tách `parent_geometry`,
`clone_module`, nét cha giữ riêng, miền âm và crossing owner. Fit tĩnh đích
trước; chữ cùng tên chưa chắc là cùng module. Giữ source/target cùng scale.

P là phản ví dụ quan trọng cho câu “cả 6 ca đều nhân nguyên chữ 100%” trong brief:

- P F48→F69: xoay nguyên glyph quanh tâm bbox toàn icon cho union IoU khoảng
  **0.645**, lệch rõ ở bowl và đuôi. Đây là mô hình bị loại.
- Tái dựng bằng core P ngắn và phần đuôi trụ cha giữ riêng cho IoU khoảng
  **0.982**; pivot fit gần `(359.5,440)` trong ảnh nguồn 720×940. Core cắt tại
  y≈566 trong thử nghiệm; tọa độ này chỉ thuộc video mẫu, không là preset.
- Không biết tác giả dùng glyph ngắn riêng, clip hay cấu trúc layer khác.
  Không nhận nguyên glyph đã khớp chỉ vì q=0 hai lớp nằm đè nhau.

[Overlay P tái dựng](../assets/reference-library-v6/evidence/P_prepared_module_overlay.png)
· [So mô hình endpoint, gồm P nguyên glyph bị loại](../assets/reference-library-v6/evidence/symmetry_endpoint_overlays.jpg)

## Quay Z trong hệ màn hình

Quy ước x sang phải, y xuống dưới, vector cột. Góc dương quay **thuận chiều
kim đồng hồ**. Với `s=E(q)`, q∈[0,1], E đơn điệu không overshoot:

```text
R(θ) = [[cosθ,-sinθ],[sinθ,cosθ]]
clone(q) = c + R(πs) (p-c)
parent(q) = p
```

q=0 sinh trùng pose đã chuẩn bị, q=1 đưa p đến `2c-p`. Dùng nhiều cặp landmark
độc lập `(a_i,b_i)` đã register:

```text
c_i = (a_i+b_i)/2
c = mean(c_i)
r_i = ||b_i - (2c-a_i)||
```

Một cặp cho ứng viên pivot của phép quay180°, **không chứng minh cả contour khớp**.
Kiểm residual max/RMS của ít nhất ba cặp khác vị trí, rồi overlay cả outer và
inner contour, counter, terminal. Các điểm sinh từ chính mô hình fit không là
chứng cứ độc lập. Helper trả `landmarks_fit`, không gọi đó là nghiệm thu toàn logo.

`R(+π)=R(-π)` ở endpoint. Hướng CW/CCW phải đọc frame trung gian hoặc góc unwrapped;
hai endpoint không xác định chiều quay. P có các trạng thái quay CW rõ; phép fit
frame F54/F57/F60/F63 cũng ưu tiên góc dương, nhưng blur không cho suy easing gốc.

## Phản chiếu trái–phải và mô hình flip Y

Mô hình chiếu trực giao một hình phẳng quay quanh trục đứng:

```text
x(q) = axis + cos(πs) (x0-axis)
y(q) = y0
```

q=1 là reflection ngang, giữ nguyên thứ tự nhỏ/lớn trên–dưới. q=0.5 có bề ngang
chiếu bằng 0 ở trục. Đây là trạng thái chiếu cạnh hợp lệ, không phải đổi sang
glyph khác. Không ép bề ngang dương tối thiểu để né nó. Raster có blur hoặc ít
frame không chứng minh tác giả dùng layer3D, phối cảnh hay đúng cosine theo thời gian.

Fit axis bằng trung bình `(a_i.x+b_i.x)/2`, đồng thời kiểm `b_i.y≈a_i.y`.
Các landmark đổi y do quay180° không thể được nhận là mirror chỉ vì x đối xứng.

**B — chung trụ:** axis fit≈359.5. Trụ giữa tại row450 giữ `[344,376)`, rộng32px
trước và sau. Giữ body một owner hoặc union silhouette/coverage trước render;
không cộng alpha. Hai serif bên đích vẫn cần hoàn thiện; giữ một trụ không có
nghĩa cấm mọi serif mới. Hai bowl nhỏ trên/lớn dưới không bị đổi chỗ.

**J — hai trụ:** clone ở **bên trái** trong pose nguồn này. Row400 có hai trụ
`[323,355)` và `[366,397)`, khe11px. Với cạnh gốc hướng vào khe `edge`:

```text
clone ở trái: axis = edge - gap/2
clone ở phải: axis = edge + gap/2
```

Ví dụ toán học: edge366 và gap12, clone bên trái cho axis360. Trong raster J,
cạnh source trước clone tại row400 là365; sau clone đo ra366. Trung điểm hai
cạnh khe cuối `(355+366)/2=360.5` lệch1px với axis359.5 fit toàn contour. Đây là
sai số đo/raster cần ghi lại, không nhận tất cả con số là geometry chính xác tuyệt đối.
Đừng dùng `edge+gap/2` vô điều kiện như brief. Định nghĩa cạnh theo khoảng liên
tục và pixel center nhất quán; đo trên một band thân ổn định, tránh serif/hook.
Không union luôn hai trụ làm mất khe. Row và tọa độ mẫu không áp cho artwork mới.

## Pre-rotation và dịch cụm

Với vector cột, pose chuẩn bị là `p_pre=T_pre p`. Clone từ chính pose đó:

```text
parent(q) = T_center(s) T_pre p
clone(q)  = T_center(s) T(c) R(πs) T(-c) T_pre p
```

Không thay `rotation=π` tuyệt đối nếu nó xóa góc trước đó. Lưu snapshot hoặc cộng
góc vào pose đã register. Clone q=0 trùng snapshot; parent và clone dùng chung
dịch cụm. Geometry “frozen” là geometry cục bộ, không bắt parent đứng yên trong
tọa độ màn hình nếu mẫu đang căn tâm cả cặp.

- **C:** F481→F499 fit khoảng **34.75° CW** kèm dịch, IoU≈0.970; không khóa25°.
  C entry đã có serif, không đủ chứng cứ cho một morph Sans→serif như brief nói.
  Có pre-rotation rồi hold trước clone; đây là yêu cầu của pose mẫu COSHECI.
- **L1:** endpoint fit có dịch parent khoảng `(-78,-25)`px và quay clone; IoU≈0.961.
  Cần căn tâm cả cặp, không dịch bù riêng clone tại frame cuối.
- **L2:** fit half-turn union≈0.995; module trụ vát/cung khác L1. Cùng chữ L
  không cấp phép lấy cùng pivot tương đối hoặc cùng translation.

Các IoU trên đo mask ngưỡng180 của raster nén, có sai số register/anti-alias.
Chúng giúp loại mô hình sai và so giả thuyết; không xác nhận trung gian đẹp,
không là đảm bảo “khớp100%” hay nghiệm tối ưu tuyệt đối.

## Pha và timing

Trong các đoạn đã quan sát: module/pose ổn định trước chuyển động đối xứng;
C có pre-rotation riêng. Giữ thứ tự của mẫu khi tái hiện nó. Không biến thứ tự
này thành cấm toàn bộ dự án khác vừa morph vừa quay; brief đã khóa có thể yêu cầu
thứ tự khác và cần geometry QA riêng. Không thêm hold nếu người dùng đã bỏ nhịp đó.

Nguồn6 có927frame/32.266667s, nominal30fps nhưng average13905/484fps, **41 khoảng
PTS dài xấp xỉ1/15s** thay vì1/30s. Không suy nguyên nhân mất frame hoặc dùng k/30.
6 clip giữ nguyên thứ tự frame và toàn bộ PTS tương đối; player mới bước bằng
bảng PTS thật. Xem ranh giới trước/sau và giữa phép quay/flip ở1×/0,25×.

## Helper và kiểm thử

`scripts/symmetry_geometry.py`: `rotate`, `mirror_y`, `fit_half_turn`,
`fit_mirror_axis`, `axis_from_gap`, `parent_and_clone`, `smootherstep`.
Hàm biến đổi nhận q tuyến tính; truyền `smootherstep(q)` nếu cần easing.
Đầu vào không hữu hạn, q ngoài[0,1], gap âm và thiếu cặp landmark bị từ chối.

```python
from symmetry_geometry import fit_half_turn, rotate, smootherstep
fit = fit_half_turn(source_landmarks, target_landmarks, tolerance=0.5)
if not fit['landmarks_fit']:
    raise ValueError('Sửa module/register trước khi animate')
point = rotate(prepared_point, fit['pivot'], smootherstep(q))
# Sau đó vẫn kiểm overlay outer/inner contour và playback, không chỉ landmarks.
```

Chạy `python scripts/test_symmetry_geometry.py`, hoặc `python scripts/self_test.py`
để kiểm cùng catalog, geometry và timing. Test toán học dùng dữ liệu tổng hợp có
đích biết trước; fit raster nguồn nằm riêng ở evidence để tránh tự chứng minh bằng
điểm được sinh từ chính công thức.
