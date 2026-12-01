# Chọn cơ chế từ anatomy của logo đích

<a id="0-4step"></a>
## 0. Quy trình thực thi 4 bước

Đọc mục này trước khi lên time hoặc dựng logo mới; sau đó chỉ mở nhánh hình học
cần dùng ở bên dưới. [Atlas mở rộng](motion-knowledge-atlas.md) xử lý tám họ logo,
nhịp theo ngành và lỗi thường gặp. Quy trình là công cụ suy luận có chứng cứ,
không là bộ phân loại tự động hoặc cam kết mọi logo khớp100%.

**Chọn chế độ ngay:** xin ý tưởng/brief → đo, tách vai, fit tĩnh, viết3–5 phương
án khả thi nếu cần; không tự render toàn phim. Brief đã khóa hoặc user giao tự
làm → giữ quyết định đã có, thử cửa sổ khó, sửa rồi hoàn tất MP4. Không hỏi duyệt
lại, không thêm slogan/hold mà user đã bỏ. Được phép thử ngắn để giải quyết một
nghi ngờ hình học cần thiết; không biến thử nghiệm thành vòng brainstorm mới.

### Bước 1 — Giải mã, đo và tách nét

Gộp các phép đo vào một script theo dự án, tái dùng `logo_lab.ink_mask`,
`mask_metrics`, OpenCV và helper đã có; ghi JSON đầy đủ vào ổ làm việc, báo gọn
khoảng25dòng và một ảnh debug. Một batch đo không có nghĩa cấm đo lại khi thay
artwork, threshold hoặc registration. Script đo không tự phục dựng chữ bị che.

1. **Tách icon/wordmark/slogan và bảo vệ alpha.** Đo ink bbox, không lấy canvas
   PNG. Nếu RGBA có transparency thật, coverage dựa alpha; RGB đen dưới alpha0
   không là mực. Giữ ảnh alpha/anti-alias gốc để render, mask nhị phân chỉ đo.
   Các dải `row_sum==0` trên mask là ứng viên ngắt hàng, không tự đặt tên ba cụm.
   Dấu, ornament, chữ nghiêng, nhiều màu hoặc slogan chạm icon có thể phá phép
   tách này: dùng layer/vector gốc, ROI đã kiểm bằng mắt hoặc mask có chú giải.
   Ghi `unresolved` nếu chưa biết; đọc wordmark chỉ gợi ý chữ nguồn, không suy chắc.
2. **Thử đối xứng trên icon riêng.** Register scale và tìm pivot/axis trong miền
   hợp lý; ±15px là cửa sổ thử ban đầu của ảnh mẫu720px, không giới hạn mọi ảnh.
   Khi đổi kích thước, đổi miền tìm hoặc dùng đa tỉ lệ. Giữ ROI/padding đủ để
   phép xoay không bị crop tạo điểm số giả. Đo self-IoU của silhouette cho
   rot180/mirror ngang/rot90/120/45; ghi transform, center, threshold và scope.

   | IoU sàng lọc | Được kết luận | Việc còn phải làm |
   |---|---|---|
   | >=0.95 | Silhouette khá giống sau transform | Fit module thật và vai trên/dưới, outer/hole, khe, accent |
   | 0.70–<0.95 | Có ứng viên đáng thử | Xem residual; giữ các nhánh cạnh tranh nếu chưa rõ |
   | 0.55–<0.70 | Mơ hồ | Kiểm alpha/crop/scale/pivot và anatomy trước chọn |
   | <0.55 | Phép thử hiện tại yếu | Không ép clone; có thể thử registration/scope khác có căn cứ |

   Đây là ngưỡng **heuristic**, chưa được hiệu chuẩn làm bộ phân loại. Self-IoU
   toàn icon không chứng minh một chữ rời clone được; vòng O và ornament có thể
   đạt nhiều phép cùng lúc. Không tự gán Fxx, đặt `repeat_structure=verified`,
   hoặc bắt buộc Optical Contour Settle vì IoU0.70/0.95. Kiểm3cặp landmark trở
   lên và contour của module theo [symmetry math](symmetry-math.md), kiểm cohort
   và quỹ đạo theo [radial math](radial-math.md). POUPOUJES là phản ví dụ clone
   nguyên glyph dù icon nhìn có đối xứng.
3. **Đo anatomy, gắn nghĩa sau.** `RETR_CCOMP` hỗ trợ hole ở cấu trúc hai tầng;
   khi có đảo/hole lồng nhau dùng `RETR_TREE` và depth parity như `mask_metrics`.
   Hai khoang của B cần map riêng nếu artwork giữ chúng; không gọi mọi hai lỗ
   là chữB hoặc bắt mọi glyph0lỗ chỉ có một contour. Nhiều component, dấu và
   ornament có nhiều outer contour; khe mở và hole kín là hai topology khác.
   Chiếu cột chỉ gợi ý trụ/khe, chưa biết owner. `2*max(distanceTransform(mask))`
   ước lượng bề dày lớn nhất, không tự chọn đúng font/Sans hoặc width tại junction.
   Khe43px của JB là số đo riêng, không là hằng số áp cho logo khác.
4. **Tách theo vai và dòng nét.** Module phải đầy đủ phần mà nó đại diện: R có
   bowl/eo/chân, G cần chevron đầy đủ. Không cắt bbox ngang/dọc rồi nhận một mảnh
   D bẹp là nguyên R. Crop ROI để đo/debug vẫn hợp lệ. Phần bị che cần phục dựng
   có căn cứ; ghi nét cha giữ riêng, phần clone và crossing owner. Tổ hợp2–3chữ
   tách nét riêng từng chữ, vùng dùng chung, miền âm và thứ tự over/under.
5. **Xuất `stroke_split_debug.png` ba ô:** artwork đen | vai/module1 đỏ |
   vai/module2 xanh. Radial ghi child/cohort; chữ đơn có thể dùng ô2 cho nét giữ,
   ô3 cho chi tiết mới/miền âm. Ghi rõ đây là semantic masks đã được kiểm, không
   giả một tách tự động chưa có. Module cần đọc đúng vai; module lõi không bắt
   buộc là nguyên glyph nếu evidence/đích cần core riêng. Chưa khớp thì sửa
   split/register trước khi chọn nhịp. Nền debug không thay alpha bản bàn giao.

### Bước 2 — Mở mẫu, chọn cơ chế và chấm có cổng loại

Mở1–2clip gần nhất của nhánh ứng viên và contact đúng cửa sổ, thay vì đọc toàn
catalog/media mỗi lượt. Có hai giả thuyết còn hợp lý thì giữ hai nhánh để so fit;
không ép đúng một nhánh chỉ để giảm token. Các link dưới dẫn tới clip thật:

| IF sau kiểm module/target | THEN: mẫu và Fxx | Thích ứng theo artwork mới |
|---|---|---|
| Mirror giữ chiều trên/dưới, chung body trụ | [B/BOHEMIA](../assets/reference-library-v6/clips/22_B_BOHEMIA.mp4), F63 | Union/body một owner; serif hai phía theo đích |
| Mirror, hai trụ có khe | [J](../assets/reference-library-v6/clips/25_J_JINGMEIQI.mp4), F66 | Axis=edge±gap/2 theo phía clone; giữ hai trụ |
| Half-turn cần pose nghiêng trước | [C](../assets/reference-library-v6/clips/24_C_COSHECI.mp4), F65 | Fit pre-angle, snapshot; không bắt mọi C nghiêng25° |
| Half-turn module khác nhau | [P](../assets/reference-library-v6/clips/21_P_POUPOUJES.mp4)/[L1](../assets/reference-library-v6/clips/23_L1_LISTUDIO.mp4)/[L2](../assets/reference-library-v6/clips/26_L2_LUCKY%20LIFE.mp4), F62/F64/F67 | Chọn core hay nguyên module; fit pivot và dịch cụm |
| Radial3/4, child lấy parent vừa dừng | [S](../assets/reference-library-v7/clips/27_S_SOER_OAFY.mp4)/[X](../assets/reference-library-v7/clips/28_X_XLERTOET.mp4)/[P2](../assets/reference-library-v7/clips/29_P2_POTNMLAE.mp4)/[B2](../assets/reference-library-v7/clips/31_B2_BOET_YODI.mp4)/[W](../assets/reference-library-v7/clips/32_W_WAHY_UYOD.mp4), F68–F70/F72–F73 | Pre-place và chained; timing theo độ đọc, accent chỉ nếu có |
| Radial8 có copy cohort | [A](../assets/reference-library-v7/clips/30_A_AIETC_LATY.mp4), F71 |1→2→4→8;180°→90°→45°, không7birth nối đuôi |
| Một chữ không lặp toàn glyph | [6ca chữ đơn](reference-library-v5.md), F56–F61 | Chọn viền/nan/mái/lá/chevron/âm bản bằng anatomy |
| Hai glyph Sans lắp khung đọc được | [ML1/DQ/SJ/QX/CJ/CR](reference-library-v4.md), F43–F48; F19/F02/F03/F17 khi đúng cấu trúc | Đặt→giữ nếu cần→đổi nét riêng; giữ counter/giao |
| Chung trục/cung, lược nét lớn | [TR/SX/AR/SG/ML2/WD](reference-library-v4.md), F49–F54 | Ghép/morph có overlap; rút/thay nét đúng vai |
| Đan đồng thời quá rối, có glyph lõi | [AROFDIEM](../assets/reference-library-v4/clips/07_AROFDIEM.mp4), F55 | Nhường chữ phụ→lõi→chi tiết→strand kiêm nhiệm |

**Sáu cổng loại trước điểm:** (1) semantic split mất vai/chữ hoặc nét không có
nguồn; (2) transform sai trên/dưới hoặc module không fit dù self-IoU cao;
(3) registration/trụ/khe không đúng đích; (4) counter/junction hỏng ngoài topology
change đã định; (5) ancestry mất không có cơ chế đã nêu; (6) whole-glyph
crossfade/blur che mapping, alpha chồng hoặc boundary snap ngoài chuyển động
đã định. Source retirement+module reveal của X/B2/W và chi tiết M/Q/H2 là cơ chế
hợp lệ có owner/evidence; không bị loại chỉ vì một lớp nguồn biến mất.

| Tiêu chí đã có evidence | Điểm |
|---|---|
| Ancestry/vai nét đọc được và đúng cơ chế |30 |
| Topology: counter/khe/junction/owner |30 |
| Endpoint và registration, không tráo hình |25 |
| Nhịp hợp artwork, mục đích, yêu cầu Linh |15 |

Profile100đ này là `workflow_tools.score_candidate`; mỗi điểm con có value0..1
và basis. `logo_lab select` cũ có profile5tiêu chí khác, **không gọi score cũ là
30/30/25/15**. Fail cổng→rejected/0đ; thiếu evidence→pending, không xếp thắng;
chỉ so những ứng viên đã kiểm thật. Báo ngắn “Loại A vì…; chọn B gần clip…,
điều chỉnh…”. Điểm cao không chứng minh tối ưu tuyệt đối.

### Bước 3 — Tọa độ, owner và time theo frame

Preset sau là điểm xuất phát cho portrait1080×1920/60fps, không bắt mọi logo có
cùng cỡ hoặc5.20s. Đổi theo format/user; giữ float và ink bbox. Với source icon
Wi×Hi, full lockup Wl×Hl (cùng đơn vị đã register):

```text
sHero = min(560/Wi,520/Hi)              hero center=(540,960)
sLock = min(900/Wl,Hsafe/Hl)            lockup center=(540,940)
ratio = sLock/sHero                    Hsafe=760 là ví dụ có thể đổi
T = Translate(center) Scale(s) Translate(-source_bbox_center)
```

Chỉ khi giới hạn900px chiều rộng đang chi phối mới có lề90px mỗi bên. Lockup
cao cần height guard; ratio có thể không phải shrink, không tự ép0.5×. Helper
`fit_layout` kiểm envelope trong safe canvas. Dấu/wordmark/slogan thuộc full
bbox nếu có trong artwork; user bỏ slogan thì không đưa nó vào lại.

Áp **một parent matrix** cho các phần đã register, icon/text dùng visibility
window riêng. Nếu đổi từ hero sang full-lockup origin, bù vị trí icon đã register
để không nhảy tại frame đầu shrink. Phân rõ owner x/y/scale/rotation/shape,
không để hai tween cùng property đẩy thêm một nhịp.

Ví dụ đúng312frame (0–311), khoảng `[start,end)`; không cộng các khoảng xấp xỉ
trong brief rồi vẫn nhận bằng5.20s. Đây là một lịch8pha khả thi:

| Pha | Frame | Giây |
|---|---|---|
| Entry |[0,21) |0–0.35 |
| Hold đọc |[21,51) |0.35–0.85 |
| Prepare: place21f+hold24f hoặc đổi module45f |[51,96) |0.85–1.60 |
| Morph/quay/lật theo cơ chế đã chọn |[96,138) |1.60–2.30 |
| Hold icon |[138,165) |2.30–2.75 |
| Group shrink |[165,189) |2.75–3.15 |
| Wordmark và slogan nếu có |[189,225) khi có slogan |3.15–3.75 |
| Hold cuối |[225,312) khi có slogan |3.75–5.20 |

Wordmark[189,213):24frame/0.40s, dy từ−14px về0. Slogan chỉ khi cần:
[204,225):21frame/0.35s, trễ15frame/0.25s tính từ **đầu wordmark**, dy−10px.
Không slogan: text phase[189,213), hold[213,312); không thêm thời lượng giả.
Hold cuối lần lượt1.45s hoặc1.65s, đều≥1.15s. Một radial ba thế hệ có thể cần
lịch dài hơn; không nén sáu thao tác vào42frame để ép mẫu này.

Dùng `smootherstep` hoặc `motion_progress(ramp=.18)` khi phù hợp; ramp=.14/.22
và thời gian từng ngành là gợi ý để thử, không sửa topology bằng easing.
Optical Contour Settle chỉ là hiệu chỉnh có correspondence/owner rõ sau khi
module fit được chứng minh: nếu cần có thể dành15–20% cuối, kiểm tangent,
width/counter và q cuối; không lấy nó bẻ logo sai thành đúng hoặc crossfade đích.

Helper kiểm toán lịch/cỡ, không tạo video:

```text
python scripts/workflow_tools.py --icon 400 400 --lockup 1200 200 --slogan --out D:/job/qa/workflow_plan.json
```

### Bước 4 — QA, sửa tại nguồn và hoàn tất

Tạo `qa_contact.png` với **ít nhất20frame độc nhất**, dày cửa sổ khó và đủ các
triplet `b−1,b,b+1` tại biên pha và biên event con (birth, draw, wordmark, slogan). b là frame đầu pha mới, không tự đồng nhất với
frame cuối pha cũ. `qa_frames` giữ mọi triplet; cần hơn20thì thêm ô/trang, không
bỏ biên để vừa lưới. Dùng annotation frame/PTS, crop lớn chỗ hairline/giao khi
cần. Một contact sheet khởi đầu giúp gom lỗi; không giới hạn được phép soi đúng
một ảnh nếu ô nhỏ che lỗi.

Kiểm counter bẹp/nêm, nấc width, alpha/giao bệt và boundary jump. Với morph→hold
cùng pose: render cùng rasterizer/registration, so coverage và local contours
của `b−1,b,b+1`. IoU>=0.995 là cờ kiểm tham khảo ở cùng pose; không cho PASS nếu
mất dấu/hairline1px dù globalIoU cao. Ghi dịch chuyển local, mask diff và visual
review. Với biên vẫn có chuyển động hợp lệ, so continuity/velocity/property
owner và frame kỳ vọng, **không đòi hai ảnh liên tiếp giống nhau**.

Sửa đúng hàm/phase có nguyên nhân, giữ phần đạt; render lại cửa sổ và frame
liên quan. Sau geometry QA, phát1×/0,25×; contact không phát hiện hết khựng/nhịp
thừa. Đạt rồi render full MP4; mặc định lịch sử H.264 High level4.2, yuv420p,
faststart,1080×1920/60fps nếu format đó được yêu cầu. Chạy `$tool qa` với duration,
fps và dimensions thực tế, giải mã hết file. Codec/frame count không nghiệm thu
thẩm mỹ. Bàn giao MP4 chính và source cần mở/chỉnh lại theo yêu cầu lưu D; chat
gọn3–4dòng, không đổ code/log. Xin brief chỉ giao brief/evidence, không báo đã có MP4.

<!-- END_WORKFLOW_V8 -->

Khi Linh đưa chữ thường và logo đích để xin ý tưởng, đọc [31 ca đo từ video](measured-study-v7.json)
và mở đúng [clip mẫu](reference-library-v7.md) trước khi chọn. Brief đã khóa thì
thực hiện phương án đó; không tự mở lại vòng duyệt. Các ca là quan sát trên artwork
cụ thể, không phải preset mang tọa độ của logo cũ sang logo mới.

## Mười nhánh cơ chế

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
| 10. Radial và thế hệ bản sao | Đích có k=3/4/8 module đã fit | Chuẩn bị/vẽ module → pre-place → chained hoặc doubling → accent nếu có → lockup | F68–F73: S, X, P2, A, B2, W |

Không buộc mọi logo có placement hold. Nhánh 1 có hold rõ trong mẫu, nhánh 2
có thao tác chồng thời gian. Nhánh 6–8 có hold ở một số bước để đọc cấu trúc,
không cấp phép thêm nhịp dừng rồi nhích vị trí không có mục đích. Timing dựa
trên artwork và yêu cầu hiện tại; mốc nguồn là chứng cứ, không là thời lượng bắt buộc.

## Bốn luồng quyết định

Đếm bậc lặp và kiểm scope trước, rồi mới chọn cách đổi chữ. Một phần lặp nhỏ
như local_arrow G không biến cả glyph thành radial. Mỗi nhánh vẫn phải fit artwork.

**Luồng1 — module đối xứng k=2:**

1. Reflection trái–phải có giữ vai trên/dưới và fit contour không? B chung trụ;
   J có hai trụ/khe. Chọn dấu gap theo phía clone.
2. Half-turn có fit toàn module không? Một midpoint chỉ gợi ý pivot; kiểm nhiều
   cặp và outer/inner contour. POUPOUJES cần core và đuôi cha riêng.
3. Pose nguồn cần nghiêng trước như C không? Fit pre-angle riêng, clone từ snapshot
   đã nghiêng. Không gán25° hoặc tâm bbox cho mọi artwork.
4. Parent giữ geometry cục bộ nào, cụm có dịch tâm không? Endpoint180° không
   xác định chiều CW/CCW; xem trung gian. Brief đã khóa vẫn giữ thứ tự của nó.

**Luồng2 — radial k>=3:**

5. Đếm k=3/4/8 theo module đích và overlay; đừng đoán chỉ từ số đầu nhọn/cánh.
6. Clip cho một child từ parent vừa dừng hay copy cả cohort? Chọn chained Δ=360°/k
   cho S/X/P2/B2/W; A có1→2→4→8 với1,2,4child đồng thời.
7. Source chuyển contour hay retire để vẽ module mới? X/B2/W không được ép thành
   pure point-morph; ghi riêng retirement và reveal nhánh.
8. Pre-place cần dịch/đổi orientation nào? R đo từ anchor nào, D là bbox span hay
   vòng tròn bao ngoài? Fit c từng logo; X không dùng tâm chung của các ca4cánh.
9. Birth và các parent có ownership/góc snapshot rõ chưa? Child nối đuôi phải
   bắt đầu ở parent đã dừng; doubling copy toàn nhóm, không chỉ child cuối.
10. Artwork có accent tâm và group shrink không? B2 sao sau đủ4cánh; mẫu khác
    không tự thêm sao. Đo scale bằng icon-only pose trước khi wordmark hiện.

**Luồng3 — một chữ không lặp toàn module:**

11. Đích là outline M hay vòng nan e? Tách ruột/outline hoặc các miền khe theo
    profile nan; không áp một carve và số nan cố định cho mọi chữ.
12. Khung thành mái H1 hay đa giác G? Giữ nút gắn, fit chevron cục bộ G đúng scope.
13. Cần đổi góc trước lá Q? Kiểm tâm; ghi riêng đuôi dày retire và cuống/lá reveal.
14. Chữ là corridor âm H2? Khóa miền âm trước hoa văn; trắng trong raster chưa là alpha.

**Luồng4 — hai–ba chữ ghép:**

15. Đặt Sans xong rồi đổi nét hay merge cùng đổi contour? Không buộc placement hold.
16. Trụ chung cần khe dọc ML1 hay băng cổ TR? Strip sáng không chứng minh hướng wipe.
17. Crossing cần owner nào và miền stencil nào? Map từng giao, không quét mask cả logo.
18. Nét dư co, rời sân hay đổi vai? AR và ML2 thay vai khác nhau; hairline phải có neo.
19. Cung cần thành cạnh WD hay giữ cong thành giọt CJ/đuôi QX? Terminal có độ trễ riêng.
20. Có glyph lõi giảm giao tranh như AROFDIEM không? Không lấy lõi P cho AR chỉ vì cùng chữ.
21. Wordmark ở dưới, trong hốc hay dưới khung theo artwork? Không tự thêm slogan.

Đọc [symmetry math](symmetry-math.md) cho k=2 và [radial math](radial-math.md)
cho cohort/quỹ đạo. Timing, radius và accent của mẫu là chứng cứ theo ca, không là preset.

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

**P / B qua hai hệ:** POUPOUJES dùng core P và đuôi cha; P2 dùng module serif đặt dưới-phải rồi nối4hướng. BOHEMIA phản chiếu2bowl dùng chung trụ; B2 retire B, vẽ module hoa, nối4hướng rồi thêm sao. Chọn scope, bậc lặp và ancestry theo đích, không theo tên chữ.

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

`measured-study-v7.json` ghi 31 ca, source frame và PTS thật. Khoảng bao gồm
trạng thái trước/sau thay đổi, không phải keyframe tác giả khôi phục; sai số onset
khoảng một–hai frame, lớn hơn khi blur/che nét. System 4 là hệ chữ đơn, dùng
**source_key=5** vì source 4 đã dành cho P180; không dùng số system làm số nguồn.

Hệ đối xứng là `system=5`, dùng **source_key=6**. Nguồn6 có927frame trong32.266667s và41 khoảng PTS dài1/15s; không dùng k/30 hoặc suy nguyên nhân từ con số này.

Hệ radial là `system=6`, dùng **source_key=7**. Nguồn7 CFR30 đã đo1335PTS; source6/P180 vẫn làVFR, không lẫn chỉ số hệ và nguồn.

P180 là VFR: F39=1.433333s, F49=1.766667s. Không lấy k/30 làm thời gian của nó.
`timeline_evidence.py` giữ PTS gốc; `logo_lab reference` trong bộ này chỉ chạy
metric/contact trên clip CFR căn frame. Các kết luận hình học vẫn cần nhìn clip.

Sửa các giả định trong brief theo chứng cứ: không khẳng định hướng wipe ML1/TR,
không gọi AR là mảnh trái co tại chỗ, không ép cleanup SG là pha tách hoàn toàn,
không áp số nan e, không gọi pendant M là mọc xuống hoặc Q là pure point-morph. Với hệ đối xứng, không gọi P là nguyên glyph fit100%, không dùng tâm bbox icon cho mọi pivot, không giữ dấu+gap/2 khi clone nằm trái, không lấy25° làm góc C đã đo. Với radial, không ép tâm chung, khoảngR/D hoặc duration cố định; không dùng area2× làm bằng chứng duy nhất của doubling.

## Chuẩn đề xuất và triển khai

Khi xin ý tưởng, đưa 3–5 phương án khác cơ chế nếu geometry cho phép. Không bịa
phương án sai artwork cho đủ số. Mỗi phương án gồm năm ý:

1. Tên, nhánh 1–10 và chuỗi Fxx.
2. Nhịp từng pha với thời lượng dự kiến; tách rõ thời gian mẫu và thời gian đề xuất.
3. Bản đồ nét giữ/chập/rút/mọc/khe/coverage và clip + frame/PTS đã xem.
4. Điểm hợp hình học và tinh thần thương hiệu.
5. Rủi ro cần render thử, đoạn xem 0,25× và điều kiện loại phương án.

Prompt ý tưởng:

> Dùng mycky-logo-motion. So anatomy chữ nguồn và logo đích, mở mẫu tương ứng
> trong reference-library-v7. Đề xuất 3 cơ chế khả thi, ghi vai nét, timing dự kiến,
> bằng chứng đã xem và rủi ro. Chưa render toàn phim.

Prompt thực hiện:

> Giữ phương án đã chọn, fit source/target và khóa owner từng vai/giao điểm.
> Render đoạn khó trước, kiểm native geometry và playback 1×/0,25× rồi xuất MP4.
> Chạy ngầm, lưu bản cuối và source trên D theo quy tắc của Linh.
