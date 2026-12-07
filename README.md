# Mycky Logo Motion

Skill Codex để phân tích logo và video mẫu, chọn cách biến chữ thường thành icon
có quan hệ hình học rõ, triển khai và tự kiểm tra chuyển động.

## Quick Start cho AI Agent (V8 Smart Archetype Router — Windows & Linux/Cloud)

1. **Tách 4 vùng & đo `emblem_core`:** `python3 -m agent.anatomy_vision <logo.png> --letters <AB> --out-dir ./work` → sinh `work/01_anatomy_report.json` (`regions` + `dna_flags` độc lập khỏi khung bao và wordmark).
2. **Định tuyến 8 Archetype & lắp pha tự động:** `python3 -m agent.formula_router ./work/01_anatomy_report.json --letters <AB> --out-dir ./work` → sinh `work/03_motion_contract.json` (`selected_archetype` `ARCH_A..ARCH_H`, `phase_blueprint`, `hard_vetoes` `AP01–AP12`).
3. **Đọc ngữ cảnh tối giản (chống tràn context):** Chỉ đọc đúng [ROUTER_MATRIX.md](skills/mycky-logo-motion/references/ROUTER_MATRIX.md) kèm đúng 1 mục trong [precision-refinements.md](skills/mycky-logo-motion/references/precision-refinements.md) và ca mẫu trong [case-lessons.md](skills/mycky-logo-motion/references/case-lessons.md) khớp `selected_archetype`.

## V6.0 Supreme Cognitive Motion Engine

[Verification: 9/9 suites, 119 agent tests including 68 V6 tests PASS](docs/v6-verification.json).

- **Opening Font Lock / VETO_11:** mọi chữ plain/base mở đầu dùng đúng TTF Spotify Mix UI Bold được đóng gói. Kiểm bytes, cmap và pixel glyph; không dùng font fallback. Regular là font companion, target/wordmark giữ artwork gốc.
- **4 motion personality**, topology đo từ mask thật và unweave theo owner/shared masks + cubic anchors; bảo vệ counter và móc hở.
- **L01–L34**, giữ các ID và provenance cũ; 10 lesson mới có 11 kernel thực thi vì L28 gồm carve và arc-to-wedge.
- **11 Hard Veto** lọc trước render, ghi `SelectionRationale.json` xác định. Manifest phải khớp operator đã chọn.
- **6 QA Gate**, sheet 16 frame, 60fps CFR, tối đa 2 repair. Sau export, decode và đối chiếu từng frame MP4 với bản đã audit, rồi kiểm lại final target IoU ≥0.992.

Từ root repo, dùng Python có dependencies trong `requirements.txt`:

```sh
python agent/orchestrator.py supreme capabilities
python agent/orchestrator.py supreme plan --logo TARGET.png --letters "TB" --out ABS_JOB
python -m unittest discover -s agent/tests -p 'test_*.py' -v
```

[Runtime và render contract V6](skills/mycky-logo-motion/references/supreme-v6-engine.md) · [Lesson registry](skills/mycky-logo-motion/references/lesson_registry.json) · [Bundled fonts](skills/mycky-logo-motion/assets/fonts/manifest.json).

Tests nhận thư mục tạm từ `MYCKY_TEST_SCRATCH`, cấu hình runtime hoặc working directory. `runtime.local.json` là cấu hình máy riêng và không được commit. Full regression tiếp tục gồm Python measurement/self-test trong thư mục skill và các suite Node `scripts/test-*.cjs`.

Geometry/owner chưa rõ cần layers hoặc anchors có evidence. K500 footage không có trong gói nguồn; lesson mới ghi provenance là tài liệu được cung cấp. Ngưỡng kỹ thuật không thay visual review.

## DAYU L13–L24 và Stroke Split v4 · 04/12/2026

- Thêm **12 clip + 7 ảnh bằng chứng**, playbook sub-stroke chi tiết và JSON operator; giữ L01–L12/O01–O40.
- Catalog có **79 công thức**. Sáu ID F43–F48 trong gói Dayu đã có nghĩa khác ở catalog cũ: dùng **F74–F79** tương ứng, giữ `source_formula_id` để truy vết.
- [Playbook](skills/mycky-logo-motion/references/dayu-morph-shared-l13-l24.md) · [Operator spec](skills/mycky-logo-motion/references/disappearance-operators-l13-l24.json) · [Manifest + mapping + hash](skills/mycky-logo-motion/assets/lessons/dayu_l13_l24/manifest.json) · [Graph Dayu tổng hợp](skills/mycky-logo-motion/references/dayu-knowledge-graph.json).
- Các góc, mốc giây và cơ chế là phân tích đi kèm gói; clip và video nguồn dùng đồng hồ riêng, không nhận khôi phục đúng control point của tác giả. JSON operator là đặc tả, chưa phải renderer đã triển khai. Bài mới vẫn `not_client_validated`.
- [logo-stroke-split-4k](skills/logo-stroke-split-4k/SKILL.md) chuẩn bị lớp raster/ownership và kiểm tái ghép trước khi đưa vào timeline. Đọc giới hạn alpha, phục dựng và symmetry trong skill.

## DAYU L01–L12 · cập nhật ngày 03/12/2026

Đã nạp hai gói bài học của **大鱼品牌设计 / Kuaishou**, tách khỏi @mycky1508:

- **12 clip riêng + 2 video nguồn đầy đủ**, ảnh overview và dải trích lại 6fps; L07–L12 có đủ 6 dải cận cảnh 12 frame.
- [Playbook và đủ bảng giải phẫu từng nét](skills/mycky-logo-motion/references/visual-playbook.md#dayu-recipes-links), ledger O29–O40, knowledge graph và **V20–V22** (V22 A–F).
- Helper `subtractiveArcSplit()`, `mirrorFoldHalfGlyph()` và `extendSwashArcLength()` có test hành vi, trường hợp lỗi và kiểm tiến trình.
- [Lab SVG chỉnh sửa được](skills/mycky-logo-motion/references/video-recipe-lab.html): V20/V21 và V22 A/C/D; V22 đã thay bản nét đơn sơ bằng contour serif tô kín từ reference, sửa chỗ nối WF/BJ và giữ thân tĩnh.
- [MP4 xem thử V22 mới 60fps](skills/mycky-logo-motion/assets/lessons/dayu_swash_L07_L12/evidence/LAB_V22_FILLED_PREVIEW_60fps.mp4) · [báo cáo kiểm tra](skills/mycky-logo-motion/references/dayu-swash-L07-L12-verification.md) · [danh sách media + SHA-256 công khai](skills/mycky-logo-motion/references/dayu-github-publication.json).

Kiểm thử: `node scripts/test-video-recipes.cjs` (DAYU 18/18, V22 15/15) và
`python scripts/self_test.py` (75/75) trong thư mục skill. Các bài mới vẫn
`not_client_validated`; test kỹ thuật không thay QA thẩm mỹ. Tải repo rồi mở
HTML để dùng lab ngoại tuyến. Hai bộ media DAYU được đưa lên theo chỉ định của
Linh; ignore mặc định vẫn bảo vệ media mới ngoài phạm vi này.

## Có gì trong skill?

### Quy trình4bước và atlas mở rộng (v8)

- [Mục0: giải mã/tách vai → chọn mẫu → tọa độ/time → QA](skills/mycky-logo-motion/references/ideation-playbook.md#0-4step), giữ nguyên10nhánh và4luồng đã có.
- [Motion Knowledge Atlas](skills/mycky-logo-motion/references/motion-knowledge-atlas.md):8họ logo,6nhóm nhịp để thử,10lỗi chẩn đoán,4nguyên tắc geometry và6cách giảm công việc thừa.
- Helper [workflow_tools.py](skills/mycky-logo-motion/scripts/workflow_tools.py) có test cho layout giới hạn chiều cao, lịch312frame có/không slogan, QA tối thiểu20frame+các boundarytriplet và profile100đ có cổng loại. Giữ selector cũ với profile riêng.
- IoU0.70/.95 là probe chưa hiệu chuẩn, không tự chọn clone/ép settle. Thông số ngành,2px,0.995 và5.20s là điểm thử có điều kiện; xem localcounter/alpha và playback thật.
- Giữ nguyên **73công thức,31ca,32clip và7nguồn**. Đây là nâng cấp cách áp dụng, không thêm ca đã xem hay cam kết chính xác/thẩm mỹ100%.



### Bộ nghiên cứu v7 — 31 ca, 10 cơ chế và radial theo thế hệ

- **73 công thức**: giữ nguyên F01–F67, bổ sung F68–F73 cho S, X, P2, A, B2, W.
- **32 clip riêng + 7 nguồn đầy đủ**: 31 ca nghiên cứu và mẫu bổ sung P180.
- [Cây chọn4luồng/10cơ chế](skills/mycky-logo-motion/references/ideation-playbook.md), [casebook31ca](skills/mycky-logo-motion/references/production-casebook.md), [frame/PTS](skills/mycky-logo-motion/references/measured-study-v7.json).
- [Radial math](skills/mycky-logo-motion/references/radial-math.md): chained k3/k4 và binary1→2→4→8; định nghĩa anchor, R/D_box và R/D_circle. [Symmetry math](skills/mycky-logo-motion/references/symmetry-math.md): half-turn/mirror, pivot/axis, core/đuôi P và pre-angle C.
- [Thư viện MP4](skills/mycky-logo-motion/references/reference-library-v7.md) · [Player HTML ngoại tuyến](skills/mycky-logo-motion/assets/reference-library-v7/index.html). Tải repo rồi mở player; xem1×/0,25×, bookmark và bước frame theo PTS thật.
- Kiểm lại nguồn: X radial không fit tâm chung của các ca4cánh; A là copy cả cohort, area gần2× không tự chứng minh thuật toán; X/B2/W retire source và reveal module mới. Timing và tỷ lệ trong brief là giả thuyết cần đo, không là preset.
- Bộ tham khảo gồm cả video/tài liệu đã được Linh chỉ định công khai. Media ngoài phạm vi này vẫn giữ riêng.

### Timeline & Production Director (bổ sung v3)

- Quy trình **12 bước** từ video mẫu đến timeline chi tiết, đăng ký nét, source, render và QA.
- Phân tích **presentation timestamps (PTS) thật**, phát hiện frame kéo dài; contact sheet + JSON evidence bằng script mới.
- **Casebook 13 ca**: CIMUNA, SON MUSIC, ELAW VIỆT, SQUIVA, GRIT BODY, ASH XANH, JB, FANTASHION, LUMI, OHANA, HD, JK và các ca morph có counter.
- JSON contract/schema, prompt bàn giao Codex, kiểm từng phase và chiến lược tiết kiệm token.
- **Media ngoài bộ tham khảo đã được Linh cho phép công khai** vẫn giữ trong ZIP dự án riêng.

[Quy trình Producer](skills/mycky-logo-motion/references/production-director.md) · [Timeline](skills/mycky-logo-motion/references/timeline-observation-standard.md) · [Casebook](skills/mycky-logo-motion/references/production-casebook.md) · [Codex Handoff](skills/mycky-logo-motion/references/codex-handoff-pack.md)

Chạy ở thư mục skill: python scripts/timeline_evidence.py D:/input/reference.mp4 --out D:/job/qa/timeline --step 0.2



### Cập nhật v2.1: công thức triển khai và kiểm thử

- Clone +90° theo bản cha đã dừng, giữ chữ gốc dày trước morph khi brief yêu cầu.
- Chia cubic chính xác, so coverage đầu morph, kiểm ownership/tangent cục bộ.
- Draw-on nhiều cubic theo tổng arc-length; đầu nét sắc, không feather xám rộng.
- Dịch artwork theo tọa độ float với premultiplied alpha; giữ nguyên dấu/chân chữ.
- Time-map riêng một phase, rồi tăng tốc toàn phim; không tự cộng hold cuối.
- Thêm một video giáo dục 6s, ảnh và lab tua tương tác dùng chung source; giữ
  nguyên 9 bài v2. Không đưa thêm artwork/video khách hàng lên kho.

[Đọc công thức v2.1](skills/mycky-logo-motion/references/precision-refinements.md)
· [Mở source lab](skills/mycky-logo-motion/references/precision-lab.html)
· [Xem video minh họa](skills/mycky-logo-motion/assets/lessons/precision-refinements.mp4)

Kiểm helper mới: `node scripts/test-precision-motion.cjs` và
`python scripts/test_precision_raster.py` tại thư mục skill. Python dùng runtime
đã cấu hình; không cài lại thư viện. Test toán học không thay nghiệm thu hình ảnh.

### Nội dung nền tảng

- 73 công thức có thể kết hợp (42 nền tảng + 31 ca đo): thu nét, uốn bowl/đuôi, ghép trụ, đan chữ, vẽ cung,
  nhân bản, xoay/lật, lắp module, thu icon và hiện wordmark.
- Phân tích từ 15 video tổng hợp của [@mycky1508](https://www.tiktok.com/@mycky1508),
  khoảng 75 đoạn logo; có ảnh chứng cứ và timecode. Danh mục 189 link là metadata,
  không phải tuyên bố đã xem toàn bộ kênh.
- Chọn công thức theo anatomy, khoang âm, điểm nối và cấu trúc lặp của logo đích.
  Phương án sai artwork bị loại trước khi đánh giá nhịp/phong cách.
- Hướng dẫn semantic correspondence, arc-length, cubic Bézier, pivot, ownership,
  chống nét rời/răng cưa; giữ rõ thứ tự morph, clone và rotation.
- Công cụ local đo bbox/counter, tách frame, fit cubic tương ứng, kiểm quyết định,
  kiểm MP4 và tăng tốc kèm giữ logo cuối.

## Cài từ repository này

### Bản v2: học bằng hình, video và source chạy được

- **9 video kỹ thuật**: counter, đan chữ, clone, draw-on, radial, rút nét,
  placement, H/O giữ bridge và một chuỗi đầy đủ S → module → icon.
- **27 ảnh theo pha** và một atlas ca lỗi: nhận diện trụ gợn, phình nét, giao
  bệt; không nghiệm thu bằng frame cuối.
- **2 video tham chiếu thật** do user cung cấp: Sắc Son và Yến Chi. Học cơ chế/
  nhịp, không mượn hình dáng của chúng cho logo khác.
- Native SVG có thanh tua, debug màu, geometry core dùng chung và scene
  Motion Canvas 3.17.2 minh họa compound path với winding đúng.
- Kiểm browser trên chính cubic/path: B giữ hai khoang ở 101 trạng thái;
  H giữ bridge liền ở 101 trạng thái; seek ngược/xuôi tái lập cùng frame.

![H/O: bridge lấy điểm trên hai thân đang biến hình](skills/mycky-logo-motion/assets/lessons/hbridge-middle.png)

[Đọc visual playbook](skills/mycky-logo-motion/references/visual-playbook.md)
· [Video S → module → icon](skills/mycky-logo-motion/assets/lessons/sassembly.mp4)
· [Video giữ hai khoang B](skills/mycky-logo-motion/assets/lessons/counter.mp4)
· [Video Sắc Son tham chiếu](skills/mycky-logo-motion/assets/lessons/references/sac-son-reference.mp4)

Để tua tương tác: tải repository rồi mở
`skills/mycky-logo-motion/references/visual-lessons.html` trong Chrome. GitHub
hiển thị source HTML; không chạy phòng thí nghiệm ngay trong trang repository.
Các ví dụ hình học là bài học có code, không phải logo đích cho mọi khách.

### Cài skill

Sao chép URL thật của repository hoặc đường dẫn
`skills/mycky-logo-motion`, rồi yêu cầu Codex:

> Dùng $skill-installer cài skill mycky-logo-motion từ repository này,
> đường dẫn skills/mycky-logo-motion. Lưu trên ổ D nếu máy có ổ D.

Hoặc tải Code → Download ZIP, giải nén và đưa thư mục
`skills/mycky-logo-motion` vào thư mục skill của Codex. Giữ cả `SKILL.md`,
`scripts/`, `references/`, `assets/` và `agents/`. Nếu skill đã tồn tại, không
ghi đè bản tùy chỉnh mà chưa xem khác biệt.

Hướng dẫn chính thức: [OpenAI Skills](https://developers.openai.com/plugins/build/skills).

## Dùng sau khi cài

Gửi logo nguồn, artwork icon/wordmark chuẩn và video mẫu nếu có, rồi viết:

> Dùng $mycky-logo-motion. Phân tích logo, tự chọn công thức phù hợp nhất,
> triển khai và render thử đoạn morph trước khi xuất video hoàn chỉnh.

Brief đã khóa concept thì skill giữ nguyên concept; chỉ tối ưu mapping, geometry
và nhịp. Có thể yêu cầu 3–5 phương án nếu artwork thực sự cho phép, hoặc giao
Codex tự chọn. Không buộc logo nào cũng quay hoặc nhân thành bốn cánh.

## Công cụ đo và kiểm tra (tùy chọn)

Phần hướng dẫn dùng được độc lập. Các helper cần Python với NumPy, Pillow,
OpenCV; các lệnh video cần FFmpeg/FFprobe có sẵn. Skill không tự cài dependency
hoặc cài lại Motion Canvas. `requirements.txt` ghi các dependency nếu cần chuẩn bị
một môi trường mới theo yêu cầu riêng.

PowerShell, tại thư mục skill:

```powershell
& ./scripts/run.ps1 doctor
& ./scripts/run.ps1 logo 'D:/input/logo.png' --out 'D:/job/logo-analysis'
& ./scripts/run.ps1 reference 'D:/input/sample.mp4' --out 'D:/job/review' --sample-fps 2
& ./scripts/run.ps1 select 'D:/job/candidates.json' --out 'D:/job/decision.json'
python ./scripts/self_test.py
```

Trên hệ điều hành khác dùng `python scripts/logo_lab.py ...`. Nếu runtime có
dependency riêng, sao chép `runtime.example.json` thành `runtime.local.json`,
đổi thành đường dẫn có thật. Hoặc dùng `MYCKY_PYTHON`, `MYCKY_PYTHON_DEPS`,
`MYCKY_FFMPEG`, `MYCKY_FFPROBE`. Thư mục `scratch_root` phải tồn tại. Không đưa
runtime local, token, file video khách hàng hay project riêng lên GitHub.

## Giới hạn

Đây là hướng dẫn và công cụ hỗ trợ Codex, không phải mô hình AI nhận dạng logo
mới. Codex vẫn phải xem artwork, gán mốc đúng nghĩa, kiểm frame và playback.
Điểm số là đánh giá có chứng cứ, không chứng minh tối ưu tuyệt đối. Kiểm codec
đạt không có nghĩa morph đã đẹp. Ví dụ B đi kèm là bài học mapping, không phải
template hình dạng cho logo khác. Artwork/logo nghiên cứu giữ quyền của chủ sở
hữu; không lấy logo trong chứng cứ thay artwork của dự án mới.
