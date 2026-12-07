# V6.0 Supreme Cognitive Motion Engine

V6 là đường chạy mặc định cho logo mới. Job/schema V4.5 cũ giữ API để resume;
legacy technical pass không phải V6 audited export.

## CLI
Chạy Python có NumPy/OpenCV/Pillow theo runtime.local.json, bytecode/temp trên D.
- python agent/orchestrator.py supreme capabilities
- python agent/orchestrator.py supreme plan --logo TARGET.png --letters "TB" --out ABS_JOB
- python agent/orchestrator.py supreme font --text "TB" --size 160 --out ABS_JOB/opening
- python agent/orchestrator.py supreme decompose --contract OWNERS.json --out ABS_JOB/glyphs
- python agent/orchestrator.py supreme audit --frames-npz FRAMES.npz --target-mask TARGET.png --rationale RATIONALE.json --evidence EVIDENCE.json --out ABS_JOB/qa

PNG là icon ROI, không lấy cả wordmark làm topology. SVG cần rasterize bằng
renderer dự án tại resolution được ghi; không suy topology từ path metadata.
Không tự gọi ảnh nhỏ là 4K.

## Lớp 1–3
PersonalitySelector khóa1trong4 personality từ config, một hero ở peak velocity,
exit≈0.5entry, microhold0.15s, settle≥0.7s. Editorial camera chỉ khi brief có mockup.
LogoTopologyFingerprint đo component≥0.4% ink, ridge contrast p90/p15, contour
angularity, symmetry và holes. Skeleton/white-run là ứng viên, không có owner.
crossing_count=null khi chưa có anchor xác nhận; explicit crossings=[] là biết0.
UnweaveDecomposer cần owner masks và cubic anchors có evidence. Shared stem
thuộc cả2glyph. Bảo vệ counter gốc tự động; không đóng móc hở trừ khi Linh
cho đổi topology rõ. Phần phục dựng là inference, không nhận contour gốc chính xác.
SmartRouter lọc11veto rồi tính điểm34lesson, ghi SelectionRationale hash trước
render. Điều kiện mâu thuẫn dừng yêu cầu explicit decomposition, không ép recipe.
pre_render kiểm lại eligibility/registry/score, không tin rationale chỉnh và băm lại.

## VETO_11 — yêu cầu Linh mới nhất
Mọi chữ plain/base mở đầu video logo mới dùng đúng assets/fonts/SPOTIFYMIXUI BOLD.TTF.
Không fallback Arial/Inter/DejaVu/OS. Regular là companion, không dùng làm base.
Cài font trong repo, không cài OS. Kiểm SHA+cmap+FreeType glyph pixels, không chỉ
family string (TTF family thật: Spotify Mix UI). Thiếu glyph dừng.
Target logo và wordmark vẫn đúng artwork khách. Quy tắc này thay lời khuyên cũ
dùng source thường rời cho opening mới. Chữ cách điệu đích vẫn là chuẩn.
Chỉ yêu cầu Linh mới hơn mới được thay; ghi override rõ, không tự fallback.

## Registry và operators
references/lesson_registry.json giữ nguyên L01–L24/canonical formula/recipe IDs.
L06=Flip-Y, L18=L thư pháp/fade→draw-on→Z180; không gọi chung mirror.
L25–L34 có10lesson/11kernel chạy thật tại agent/supreme_operators.py (L28 có2).
Mask float[0,1], RGBA uint8, premultiplied alpha. Đọc function docstring trước dùng.
K500 footage không nằm trong ZIP: nguồn là spec được gửi, chưa tự nhận xem lại.
force[] là các họ phương án an toàn; không ghép tất cả thành pipeline bất kể logo.
Hard veto ưu tiên khi lesson gợi ý khác: L34 dùng stagger mặc định 80ms
(cho phép 60–120ms), không dùng gợi ý 35ms trái VETO_08. Manifest ghi đủ
entry của cả 4–7 shard; không khai hai entry để che các shard còn lại.

## Render contract bắt buộc
Import SupremeMotionEngine trong renderer. Gọi plan, dùng glyph alpha đã khóa.
render_and_export(rationale,render,export,output_path=NEW_MP4,repair=callback):
- render(attempt,prescription) trả frames RGB thật, target mask đã đăng ký,
timestamps thật, authored background_masks, icon_masks riêng, scene_types,
source_hash, visual_review. Không suy background từ current frame để giấu halo.
- opening_evidence=[{proof,frame_index,xy:[x,y]}] phủ mỗi base letter1lần theo thứ tự;
proof từ FontLock.render. Engine so pixel lossless với glyph TTF thật.
- motion_manifest: opening_frame_range=[start,end) khai báo cảnh mở đầu thật; evidence không được lấy frame cuối làm opening. Thêm operators khớp đúng SelectionRationale; đổi operator phải plan lại. Thêm traits, ease/eases, entry_frames, overshoot,
alpha/shadow/seed, tracks(role,peak_start,peak_end,ease,overshoot). Kiểm manifest
renderer thật, không lấy tên recipe thay bằng chứng.
- source_hash phải của source/asset/config hiện tạo frame, review phải khớp digest.
- export(bundle,report) chỉ chạy sau ALL PASS, không overwrite. Wrapper decode
full MP4 sau export, kiểm size/count/fps/PTS CFR, hash, geometry/màu của từng frame
so với bản đã duyệt và final target G3. Callback không được sửa frame đã audit.
CLI audit dùng cùng font/manifest guard; EVIDENCE.json cần opening_evidence và
motion_manifest như render contract. Không tự sinh logo hoặc rerender geometry.

## Auditor G1–G6
G1 IoU≥.86, centroid≤18px/f ở noncut comparable motion; exemption cần phạm vi/
evidence, không cho phép exemption toàn phim để né geometry.
G2 spatial components phát hiện transient1–2f cả khi count bằng nhau.
G3 final target đã căn IoU≥.992, center≤1.5px; không gọi là pixel-for-pixel.
G4 expected-background≥99.9% #FFFFFF trong white scene, editorial khai riêng.
G5 1080×1920/60CFR, icon safe650×650 tâm540855, wordmark riêng, no clipping,
hold≥.7s thực sự cùng hình.
G6 rationale+sheet16frame thật+reviewer/digest frame/target/source. Missing review
là UNVERIFIED, không tự PASS. Sheet không thay xem playback1× và chậm.
Tối đa2 unique repair prescriptions; sửa code→rerender→reaudit. Không snap
hình cuối/xóa frame lỗi để giả PASS; không bảo đảm mọi morph đẹp từ ngưỡng số.

## Tests
Toàn bộ scripts/test_*.py, scripts/self_test.py, agent/tests/test_*.py và
scripts/test-*.cjs. Runtime deps sẵn có, all scratch/memory trên D.
Test mới có font fallback/tamper/missing glyph, topology/counter/open hook,
11veto,11kernel,6gate, rationale/manifest tamper, blocked export và realMP4 decode.
Không sửa test cũ để che regression. Lưu số test/log thực.
