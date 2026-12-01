# Production casebook — ca gốc và13ca đo v4

**Nguồn:** Bản tóm tắt từ các lượt phân tích video/brief thực tế của người dùng. Những mốc sau là ghi chép từ quá trình phân tích trước, **không phải keyframe gốc**. Khi có clip trong project mới, đo lại bằng ffprobe/PTS và đối chiếu frame. Chỉ bộ media tham khảo v4 đã được Linh chỉ định công khai mới được kèm trong repo; media khách khác giữ theo phạm vi riêng. Các ca chỉ minh họa **cơ chế**; không tái sử dụng hình dạng hoặc tọa độ.

## 1. CIMUNA — C/M thường → vòng C và hai trụ M cong

- **Pha:** C từ trái + M từ phải → đứng nguyên glyph đến ~1.33s → cùng morph 1.33–1.97s → giữ icon chưa có sao → sao bốn cánh ở đỉnh → sao hạ xuống kéo nét nối dọc → group shrink → CIMUNA wordmark → hold.
- **Khóa asset:** đúng C và M dạng béo người dùng cấp; không font gần giống, không biến trong entry/hold. Tên đích CIMUNA, trong khi clip có thể hiện tên khác.
- **Ancestry C:** cung trên, sống trái dày, cung đáy, đầu mở trên phải và đầu mở dưới phải. Hai đầu phải luôn hở, không đổi sang O.
- **Ancestry M:** hai trụ, hai nhánh xiên tạo V và nút V. Nút V nâng lên thành lõm đỉnh; trụ kéo dài thành hai thân/chan cong nối đáy C. Junction chân M phải lấy tọa độ C tại frame hiện tại, không tween rời.
- **Microphase đề xuất:** 1.333–1.467 nhận diện chữ; 1.467–1.600 lồng và thu V; 1.600–1.733 tạo vòng/thân cong; 1.733–1.867 dày–mỏng và giao; 1.867–1.967 khóa pose. ~1.73–1.87 dễ bị pop, chồng đen.
- **Chọn F16/F17/F19; F34, F35, F36**. QA: tách màu C/M, bốn điểm nối, điểm lõm M, q=0/1 coverage; sao không xuất hiện trước khi CM hoàn thành.

## 2. SON MUSIC — S thường → S thư pháp nhiều nhánh + đường chéo

- **Pha nguồn ~4.17s:** S béo hold → nét đầu S mới từ trên phải vòng sang trái → S cũ chuyển xám/mất trong khi nét mới phát triển (đúng clip có layer fade) → thân S, vòng chân ngoài, móc trong → hold ~0.57s → vòng trang trí trên phải → đường chéo đi từ trên xuống → đầu nhọn hình thoi → hold.
- **Khoảng tham chiếu:** 0.30–1.90 vẽ S cách điệu; ~1.93–2.50 hold; 2.53–3.67 vòng trên/đường chéo/hình thoi. Clip không có SON MUSIC; phần thu và wordmark là đề xuất.
- **Tách 7 owner:** S0 glyph cũ; S1 thân chính; S2 nét song song/vòng chân; S3 móc trong; S4 vòng trang trí trên; S5 đường chéo; S6 đầu nhọn.
- **Điểm QA:** vòng dưới được vẽ trước móc trong, nét chéo chỉ vẽ sau nhịp dừng, hình thoi mọc ở đầu đường chéo, không pop. Đường cong dùng prefix arc-length, width profile. S0 opacity là ngoại lệ **do clip có**, không phải giấy phép fade mọi morph.
- **F27/F28/F29 + F35/F36.** Lock wordmark SON MUSIC nguyên artwork.

## 3. ELAW VIỆT — E + búa tham chiếu → E lõi + 3 nét → xoay

- **Pha:** E đen đi từ trái, búa thẩm phán từ phải → hold → búa mờ/exit, E tiến tâm và chuyển sang E vuông lõi → hold → ba nét ngang phát triển đồng thời về trái → hold → cả nhóm xoay ngược chiều kim đồng hồ → thêm shrink/ELAW VIỆT theo artwork nếu clip chỉ có xoay.
- **Cơ chế ba nét:** thanh ngoài trên, thanh ngoài dưới và đường kéo dài từ giữa E; 3 thanh bắt đầu gần như đồng thời. Mốc phân tích trước: ~1.97–2.57s, tiến độ xấp xỉ 0/37/72/92/100% ở t≈1.97/2.20/2.30/2.40/2.57. Đây là tỷ lệ quan sát xấp xỉ, phải đo lại nếu dùng.
- **Cơ chế xoay:** riêng icon đầy đủ xoay, không cho ba thanh xoay riêng. Clip khảo sát tới ~−32.6° ở 2.97s; artwork khoảng −40.3° là đích bổ sung. Pivot mẫu được ước lượng gần (368.5,523) trên 720×1280, không dùng như tọa độ canvas 1080×1920.
- **QA:** chữ E gốc giữ form trước morph; ba đầu bút sạch và đồng nhịp; một parent rotation; dấu VIỆT lấy từ artwork. Không gán búa thành nét source của E (búa là footage tham chiếu).

## 4. SQUIVA — S thường + ảnh sóc → S đuôi sóc rồi thêm sóc

- **Pha video ~6.77s:** S từ trái + ảnh sóc từ phải → hold → hai nét đỏ tô đường S/đuôi sóc để giải thích → loại ảnh tham chiếu và đường đỏ → S trung tâm → S béo morph thành S đuôi tròn lớn → hold → silhouette đầu/tai/thân/chân sóc hiện phía trái → hold icon. Wordmark SQUIVA là pha **PROPOSED** vì clip không có.
- **Morph S ~4.07–4.73:** S_TOP mở to thành phần đuôi tròn; S_WAIST giữ nối cong; S_BOTTOM nở chân; S_NEGATIVE khóa dải trắng bên trong. Không morph ảnh sóc vào chữ S bằng đè ảnh.
- **Sóc ~5.63–5.90:** head, ears, nose, foreleg, haunch và trắng phân cách có path riêng; silhouette sóc có thể reveal/opacity nếu đúng video mẫu, nhưng geometry phải khớp đích, không ghép bộ phận rời.
- **QA:** giữ S cách điệu hoàn thành **trước** khi sóc hiện; vùng trắng không bị đóng; chữ Q của SQUIVA giữ nguyên đuôi từ artwork.

## 5. GRIT BODY — GB đỏ → GB vuông + thanh nối mọc giữa

- **Pha video ~8s:** tạ lên và hold → G đỏ trái/B đỏ phải vào rồi hold → G/B biến thành nét góc cạnh trong khi tạ mờ → GB đen riêng biệt hold → thanh nối sinh ở tâm khe rồi mở đồng thời sang trái/phải → icon GB hoàn thành. Chữ GRIT BODY bổ sung sau clip.
- **G:** cung ngoài tròn thành cạnh đứng + vát; đầu trên vẫn mở; thanh ngang giữa không tách. **B:** trụ trái vẫn thẳng, hai bowl tròn thành hình thang/góc, hai counters còn nguyên, eo tạo góc rõ.
- **Nét nối ~6.93–7.8:** start ~center x=358 (video 720×960), xL=c−Lleft·q và xR=c+Lright·q. Không vẽ từ trái sang phải. Junction phải gắn vào G/B tại cùng thời điểm; không ăn vào counter B.
- **QA:** giữ counters B, gap G, tạ chỉ opacity phụ; sau morph hold rồi mới nối; các góc vát đúng ảnh đích.

## 6. ASH XANH — AX + lửa/củi → A + X góc mở

- **Video mẫu ~4.67s, 133 decoded frames:** có frame giãn ở đầu, cần PTS thật, không lấy k/30. A phía trên/X phía dưới từ trái vào; lửa và củi từ phải vào → hold → lửa tách lên khỏi củi → A vào lửa, X vào củi → footage mờ đi → A/X thành hình học đen → tách mảnh chân phải A cuối → giữ icon. Wordmark ASH XANH thêm sau clip.
- **A:** left/right legs bảo toàn vai, bar chuyển thành hệ góc bên trong, counter thành khe nghiêng, chân phải sau morph mới được tách bởi khe chéo cục bộ; không dùng rectangle trắng xóa contour.
- **X:** hai thanh thay đổi tương đối từ ±59° gần thẳng đứng sang ±15° gần nằm ngang. Phải xoay và đổi chiều dài **từng nhánh quanh nút chung**, không quay cả X như một khối (góc giữa hai nhánh không đổi khi rigid rotate).
- **QA:** lửa/củi là layer ảnh phụ mờ đi, không chính là glyph ancestry; tách phần chân phải A chỉ sau khi AX góc cạnh hoàn thành; hai thanh X giữ thẳng, giao ở tâm; không mất mảnh A.

## 7. BLING BLING — B béo → B swash có đuôi

- B gốc giữ hai counters, thân, bowl trên/bowl dưới; morph từ chữ thường sang ribbon cần phối chiều dài đường hiện thực với width. Bản từng bị "nháy một phát": việc geometry dồn vào giữa clip không thể sửa bằng blur.
- Cần q→visible geometry metric arc-length time reparameterization; kiểm counter mapping theo anatomy và đầu/đuôi; kiểm 0,0+ coverage. Font chữ thương hiệu phải lấy artwork.
- F02/F31, width/tangent và local QA. Tạo overlay tại tất cả frame morph, không nhìn chỉ frame đầu/cuối.

## 8. JIA BEAUTY / JB — hai chữ reposition → morph riêng → rút cầu sau

- J và B thường từ hai phía vào rồi hold, **cỡ đầu vừa phải** và căn thẳng. J dịch chếch lên, B chếch xuống để vào nơi của mỗi phần icon → hold → **morph riêng** J và B vào hình stylized; xong mới được rút connecting strokes; sao rồi tên.
- Đáy B và counter B rất dễ lỗi; cleanup chỉ vùng cầu tạm có ownership, không xóa mất phần dưới B. Không được trông như từng mảnh icon bay vào lắp.
- F19/F16/F17/F32. Gate: original ink-bbox center, scale, anatomical correspondence J/B, 2 counters B (nếu target có), final icon trước accent.

## 9. FANTASHION — F béo trước xoay, sau mới vẽ ornament

- Chữ F gốc từ trái vào → dừng nguyên nét → clone theo parent và xoay lần lượt từng +90° quanh một pivot chung → hold cả cụm F béo → **sau đó** mới phát triển ornamental strokes → shrink → wordmark.
- Bài học: font "F gầy" khi quay là sai; không thay image SDF/shape trước khi phép quay hoàn tất. Ghi đặc tả góc, tránh wrap −270/90 gây đảo. Nếu xoay chồng làm mảng đen quá dày, chọn choreography sạch nhưng vẫn bám mẫu, giải thích khác biệt.
- F25/F26 và precision-refinements A; kiểm clone birth trùng pose cha, 90/180/270, min radius, width bất biến qua pha rotate.

## 10. LUMI — L gốc biến rồi clone đúng một nét

- L từ **phải** vào, dừng đúng tâm ink bbox (nếu brief yêu cầu nhích cao, dùng offset world có chủ đích) → L thường morph thành L cách điệu → giữ L đó làm source → nhân bản nét y hệt → **chỉ bản sao xoay** để lắp icon → sao trung tâm **sau khi icon khớp** → chữ Lumi.
- Không tự font hoặc rectangle thay L nguồn; nguyên bản L đứng yên khi clone xoay; stage order là điều kiện bắt buộc.

## 11. OHANA Talents — H giữ bridge + O vòng

- O/H xuất hiện theo thứ tự, H gồm thân trái, thân phải, bridge; thân trái uốn thành vòng móc dưới, thân phải phát triển cung trên; bridge bắt buộc giữ gắn hai thân suốt morph. O có outer/inner contour riêng.
- Sao/tên chỉ sau icon hoàn thiện; không dựng nhánh H rời khiến hình bị cắt giữa. F11/F16/F17; kiểm bridge endpoint từ hai thân hiện tại thay vì tween độc lập.

## 12. HOA ĐỎ / HD — H thân cây + vòng hoa

- H và Đ từ ngoài vào → giữ, dịch xuống/scale lớn nhẹ nếu brief → Đ mờ rút khỏi cảnh → H tiến tâm, rút thanh giữa thành trụ cây → nét vòng xuất phát từ trên phải H, chạy xuống phải, qua đáy sang trái rồi hướng lên theo path đã khóa → hoa xuất hiện theo chỉ dẫn (có thể instantly, không mặc định nở dần) → shrink vào bố cục → tên Hoa Đỏ.
- Phân biệt Đ exit bằng opacity với biến hình H bằng geometry; hoa thời điểm riêng, không xuất hiện trước vòng. F27/F28/F35/F36.

## 13. JK / Butterfly S — bài học phụ thuộc

- **JK:** J/K nguồn vào từ ngoài → hold → J và K đến vị trí icon → hold → mỗi chữ morph thành stylized riêng → rút connectors **sau** morph → crown từ trên → name. Không cho icon mọc thành một cục.
- **Butterfly S:** hai chữ S từ hai phía vào → cùng biến thành hai đường S-cong riêng → phối thành butterfly rồi mới có thân/cánh/wordmark đúng artwork. Không tự cho hai S mất rồi bật butterfly hoàn chỉnh.

## 14. Quy tắc chung rút ra

1. Không thể dùng một animation formula cho mọi logo. Chọn theo shape ancestry, counters, repeated modules, crossing.
2. Không dùng tên chữ để suy đoán motif; artwork và video mẫu quyết định.
3. Luôn nói rõ **sample đã có** và **phần bổ sung để khớp logo khách**.
4. Để làm mượt: sửa geometry correspondence trước, timing/velocity sau.
5. Khi user chỉ yêu cầu sửa một đoạn, không rebuild toàn video; nhưng full-regression QA trước giao.
6. Không hứa khớp 100% nếu thiếu asset, không có clip thực hoặc chưa xem full render.

## Bộ mẫu đo v4 — 13 ca có video và PTS

Các ca bên dưới dùng video do Linh chỉ định công khai. Cửa sổ được đo trên frame thật; sai số onset khoảng1–2frame. Bản đồ nét và gợi ý path là cách triển khai tái dựng, không nhận là source tác giả. [Thư viện14clip](reference-library-v4.md) · [JSON đầy đủ](measured-study-v4.json).

### ML1 — MULANJIAJU · F43 · nhánh1

[Video riêng](../assets/reference-library-v4/clips/01_ML_MULANJIAJU.mp4) · [Video đầy đủ](../assets/reference-library-v4/originals/01_SIX_INTERLOCK_CASES_FULL.mp4) · [Contact đoạn khó](../assets/reference-library-v4/evidence/ML1_morph_observed.jpg)

**Quan sát theo frame nguồn:**

- F39–F51 / 1.300–1.700s: Đặt hai glyph Sans vào trụ chung.
- F51–F60 / 1.700–2.000s: Giữ cấu trúc Sans đã ghép.
- F60–F74 / 2.000–2.467s: Đổi serif và phân hóa nét chéo.
- F78–F85 / 2.600–2.833s: Dải dọc giữa sáng lên thành khe.

**Bản đồ nét:** Trụ phải M và trụ đứng L tạo vùng chung; giữ hai vai nét nhận diện. Hai nhánh V của M đổi dày–mỏng khác nhau; đáy L thành hairline có serif. Vùng giữa mở thành hai vách đứng song song sau khi serif đã đọc rõ.

**Mô hình dựng đề xuất:** Đặt glyph đầy đủ vào registration, khóa trụ/góc chân. → Morph width và serif theo semantic sections; giữ V sắc. → Dùng miền khe cục bộ để mở khoảng âm giữa hai vách; không làm rung trụ.

**Giới hạn quan sát:** Ở frame mẫu, dải dọc sáng lên trên phần lớn chiều cao. Không đủ căn cứ kết luận khe được vẽ từ đỉnh xuống đáy.

**Điểm dễ lỗi:** Khe mọc quá sớm khi còn trượt.; Trụ bị cong hoặc hai vách không song song.

### DQ — DURGE · F44 · nhánh1

[Video riêng](../assets/reference-library-v4/clips/02_DQ_DURGE.mp4) · [Video đầy đủ](../assets/reference-library-v4/originals/01_SIX_INTERLOCK_CASES_FULL.mp4) · [Contact đoạn khó](../assets/reference-library-v4/evidence/DQ_morph_observed.jpg)

**Quan sát theo frame nguồn:**

- F190–F203 / 6.333–6.767s: D xuống-phải, glyph q/P ngược lên-trái.
- F203–F223 / 6.767–7.433s: Giữ khung Sans hai tầng.
- F223–F236 / 7.433–7.867s: Đổi tương phản và mở giao điểm.

**Bản đồ nét:** Bụng glyph trái lên trên; bụng D xuống dưới. Hai trụ gần song song; hai khoang âm có vai riêng. Khe tại giao cung/trụ chia rõ lớp trước–sau.

**Mô hình dựng đề xuất:** Đăng ký hai khoang riêng trước morph. → Đổi outer và inner tương ứng, giữ cổ nối. → Chỉ mở khe trong miền giao đã xác định owner.

**Giới hạn quan sát:** Tên chính xác của glyph thứ hai không được suy từ nhãn DQ; hình gần q/P đảo. Boolean/path gốc không thể biết từ raster.

**Điểm dễ lỗi:** Hai khoang sập thành mảng đen.; Cắt khe xuyên mất nét chính.

### SJ — ZIMA BLUE · F45 · nhánh1

[Video riêng](../assets/reference-library-v4/clips/03_SJ_ZIMA_BLUE.mp4) · [Video đầy đủ](../assets/reference-library-v4/originals/01_SIX_INTERLOCK_CASES_FULL.mp4) · [Contact đoạn khó](../assets/reference-library-v4/evidence/SJ_morph_observed.jpg)

**Quan sát theo frame nguồn:**

- F424–F435 / 14.133–14.500s: Ghép Sans lệch trục dọc.
- F435–F447 / 14.500–14.900s: Giữ bố cục Sans.
- F447–F458 / 14.900–15.267s: Vuốt S và kéo vòng J.

**Bản đồ nét:** Eo S là trục chéo chính, không đổi thành khe đứt. Móc J thành vòng ngoài dưới; có đầu trên riêng. Dải trắng giữa hai cung đáy giữ độ thoáng.

**Mô hình dựng đề xuất:** Khóa eo S và đáy hai vòng. → Morph tim móc J và width theo độ dài cung. → Giao điểm cần owner ổn định khi hai vòng tách.

**Giới hạn quan sát:** Không suy cùng tâm toán học tuyệt đối từ hai cung nhìn gần đồng tâm.

**Điểm dễ lỗi:** Gãy eo S.; Cung đáy dính chập khi thu lockup.

### QX — QIAO XIANG · F46 · nhánh1

[Video riêng](../assets/reference-library-v4/clips/04_QX_QIAO_XIANG.mp4) · [Video đầy đủ](../assets/reference-library-v4/originals/01_SIX_INTERLOCK_CASES_FULL.mp4) · [Contact đoạn khó](../assets/reference-library-v4/evidence/QX_morph_observed.jpg)

**Quan sát theo frame nguồn:**

- F576–F585 / 19.200–19.500s: Đặt X trong vòng Q.
- F585–F606 / 19.500–20.200s: Giữ cấu trúc giao Sans.
- F606–F621 / 20.200–20.700s: Mở serif, phân hóa chéo và uốn đuôi.

**Bản đồ nét:** Outer/inner Q có correspondence riêng. Hai nhánh X có width khác nhau, cùng nút giao. Đuôi Q kéo thành sóng phía dưới-phải.

**Mô hình dựng đề xuất:** Khóa vòng và nút giao trước đổi width. → Giữ một nhánh chéo làm lực chính, nhánh kia rút hairline. → Uốn đuôi từ đúng đầu Q; kiểm tất cả miền âm của target.

**Giới hạn quan sát:** Số miền âm có thể thay đổi theo topology đích; không ép mọi frame giữ một số lỗ chung.

**Điểm dễ lỗi:** Bệt đen tại nút X.; Đuôi sóng mọc rời.

### CJ — XJJIE BEAUTY · F47 · nhánh1

[Video riêng](../assets/reference-library-v4/clips/05_CJ_XJJIE_BEAUTY.mp4) · [Video đầy đủ](../assets/reference-library-v4/originals/01_SIX_INTERLOCK_CASES_FULL.mp4) · [Contact đoạn khó](../assets/reference-library-v4/evidence/CJ_morph_observed.jpg)

**Quan sát theo frame nguồn:**

- F744–F755 / 24.800–25.167s: Ghép C/J lệch chéo.
- F755–F767 / 25.167–25.567s: Giữ Sans đã ghép.
- F767–F779 / 25.567–25.967s: Vuốt cung và tạo terminal trên.
- F776–F792 / 25.867–26.400s: Terminal dưới hoàn thiện muộn hơn.

**Bản đồ nét:** Lưng trái C giữ dày; hai đầu C có cổ mảnh và bầu giọt. J ôm đáy và dựng thanh trên dưới terminal C.

**Mô hình dựng đề xuất:** Đặt hai móc trước khi vuốt nét. → Tạo terminal bằng tim/cổ/width liên tục. → Cho hai terminal có offset tiến độ nếu bám mẫu, giữ tangent G1.

**Giới hạn quan sát:** Hai terminal không hoàn tất đồng thời: terminal dưới còn đổi sau khi giọt trên đã rõ.

**Điểm dễ lỗi:** Giọt bị chắp như hình tròn rời.; Cổ nối gãy hoặc tự giao.

### CR — CARINO · F48 · nhánh1

[Video riêng](../assets/reference-library-v4/clips/06_CR_CARINO.mp4) · [Video đầy đủ](../assets/reference-library-v4/originals/01_SIX_INTERLOCK_CASES_FULL.mp4) · [Contact đoạn khó](../assets/reference-library-v4/evidence/CR_morph_observed.jpg)

**Quan sát theo frame nguồn:**

- F904–F914 / 30.133–30.467s: Ghép C vào trụ R.
- F914–F930 / 30.467–31.000s: Giữ khung Sans.
- F930–F942 / 31.000–31.400s: Nghiêng, đổi serif và mở giao.

**Bản đồ nét:** C có hai đầu mở, giữ quan hệ với trụ R. Trụ R, bowl và chân xiên có vai riêng. Khe quanh giao cung/trụ phải còn đọc được ở cỡ nhỏ.

**Mô hình dựng đề xuất:** Một parent skew cho độ nghiêng chung. → Morph bowl/leg và serif từ các nút nguồn. → Boolean giao cục bộ theo target, không xóa trụ.

**Giới hạn quan sát:** Video raster không chứng minh phần mềm gốc đã dùng skew hay sửa path trực tiếp.

**Điểm dễ lỗi:** C và R nghiêng khác góc.; Khe biến mất lúc thu.

### TR — TRUE-N · F49 · nhánh2

[Video riêng](../assets/reference-library-v4/clips/09_TR_TRUE-N.mp4) · [Video đầy đủ](../assets/reference-library-v4/originals/04_OFFSET_REDUCTION_CASES_FULL.mp4) · [Contact đoạn khó](../assets/reference-library-v4/evidence/TR_morph_observed.jpg)

**Quan sát theo frame nguồn:**

- F149–F161 / 4.967–5.367s: Trượt chập và đổi serif cùng lúc.
- F167–F179 / 5.567–5.967s: Băng ngang cổ sáng dần thành khe.

**Bản đồ nét:** Trụ T và trụ R chập thành vai chung. Thanh T gắn bên trái phần trên thân. Băng cổ tách đỉnh R với thanh T; bowl và chân R giữ liên tục.

**Mô hình dựng đề xuất:** Một progress liên kết translation, width và serif. → Khóa pose thân chung trước khi mở cổ. → Thực hiện khoảng âm bằng miền cổ có biên theo artwork; opacity cục bộ có thể tái tạo mẫu nếu được phép.

**Giới hạn quan sát:** Frame 5.567–5.933s cho thấy băng toàn bề rộng sáng dần. Không xác nhận wipe trái→phải như brief. Wordmark lọt hốc dưới-phải là đặc điểm lockup, không mặc định cho logo khác.

**Điểm dễ lỗi:** Mất đầu trụ R.; Khe bị lệch do hai trụ còn di chuyển.

### SX — SEADR XUED · F50 · nhánh2

[Video riêng](../assets/reference-library-v4/clips/10_SX_SEADR_XUED.mp4) · [Video đầy đủ](../assets/reference-library-v4/originals/04_OFFSET_REDUCTION_CASES_FULL.mp4) · [Contact đoạn khó](../assets/reference-library-v4/evidence/SX_morph_observed.jpg)

**Quan sát theo frame nguồn:**

- F330–F340 / 11.000–11.333s: Vừa chập vừa vuốt serif.
- F333–F343 / 11.100–11.433s: Nhánh dưới-trái X ngắn dần, chồng thời gian ghép.

**Bản đồ nét:** Cung dưới S cung cấp vai dưới-trái cho cụm đọc X. Nhánh chéo chính X và đầu trên phải vẫn có nguồn rõ. Khe mảnh cạnh lưng S chia vai hai chữ.

**Mô hình dựng đề xuất:** Gán owner vùng cung dùng chung trước. → Co prefix/chiều dài nhánh thừa về nút giao với q cục bộ. → Cho co nhánh và merge chồng thời gian; không thêm một hold giả.

**Giới hạn quan sát:** Rút nhánh đã bắt đầu khi merge/đổi nét đang diễn ra; không phải hai pha tách rời hoàn toàn.

**Điểm dễ lỗi:** Nhánh biến mất bằng fade cả X.; Lưng S phình để che thiếu mapping.

### AR — AEON RCO · F51 · nhánh3

[Video riêng](../assets/reference-library-v4/clips/11_AR_AEON_RCO.mp4) · [Video đầy đủ](../assets/reference-library-v4/originals/04_OFFSET_REDUCTION_CASES_FULL.mp4) · [Contact đoạn khó](../assets/reference-library-v4/evidence/AR_morph_observed.jpg)

**Quan sát theo frame nguồn:**

- F578–F588 / 19.267–19.600s: Phần trái A tách và đi ra phía trái.
- F580–F588 / 19.333–19.600s: Chân phải A ghép cùng trụ R nghiêng.
- F588–F593 / 19.600–19.767s: Đọc lõi R nghiêng sạch.
- F594–F608 / 19.800–20.267s: Hairline mọc từ eo ra trái-xuống.

**Bản đồ nét:** Chân phải A có quan hệ với trụ nghiêng chung. Phần trái A/thanh ngang cũ được nhường khỏi sân. Cung mảnh mới nối từ eo về chân trái; bowl/leg R không bị thay bằng A.

**Mô hình dựng đề xuất:** Tách layer/section cho phần A rời và thân chung. → Cho phần rời exit theo đường được chọn; không tự giả định phải scale nhỏ. → Hold lõi R đã ổn định rồi reveal cung theo arc-length từ eo xuống chân.

**Giới hạn quan sát:** Trong mẫu phần trái A đi vượt mép trái. Không có bằng chứng nó chỉ thu ngắn/tan biến tại chỗ như mô tả brief.

**Điểm dễ lỗi:** Hairline xuất hiện trước khi lõi đứng vững.; Đầu cung mọc rời khỏi eo.

### SG — SLIR GOEIK · F52 · nhánh2

[Video riêng](../assets/reference-library-v4/clips/12_SG_SLIR_GOEIK.mp4) · [Video đầy đủ](../assets/reference-library-v4/originals/04_OFFSET_REDUCTION_CASES_FULL.mp4) · [Contact đoạn khó](../assets/reference-library-v4/evidence/SG_morph_observed.jpg)

**Quan sát theo frame nguồn:**

- F764–F775 / 25.467–25.833s: Dịch lệch và đổi width/cung đồng thời.
- F774–F783 / 25.800–26.100s: Hoàn thiện đầu trong và dải trắng.

**Bản đồ nét:** G là tầng trên, S xuống dưới với hai thân chéo song hành. Vòm trên G và vòm dưới S rút mảnh. Đầu trong tạo dải trắng dạng S giữa hai dải đậm.

**Mô hình dựng đề xuất:** Morph hai tim sóng và width liên kết. → Giữ riêng hai đầu taper và corridor trắng. → Cleanup cục bộ đi cùng đoạn cuối morph; không buộc một pha xóa độc lập nếu mẫu không đọc ra.

**Giới hạn quan sát:** Tách riêng cleanup khỏi morph chỉ là mô hình triển khai; raster chưa chứng minh đây là hai thao tác độc lập.

**Điểm dễ lỗi:** Hai dải đậm dính thành một cục.; Khoảng trắng chạm 0 ở eo.

### ML2 — MCARVEY LEYAH · F53 · nhánh2

[Video riêng](../assets/reference-library-v4/clips/13_ML2_MCARVEY_LEYAH.mp4) · [Video đầy đủ](../assets/reference-library-v4/originals/04_OFFSET_REDUCTION_CASES_FULL.mp4) · [Contact đoạn khó](../assets/reference-library-v4/evidence/ML2_morph_observed.jpg)

**Quan sát theo frame nguồn:**

- F955–F964 / 31.833–32.133s: Ghép trụ và đổi serif.
- F958–F965 / 31.933–32.167s: Trụ trái M rút trong cùng cửa sổ ghép.
- F974–F987 / 32.467–32.900s: Hairline từ chân trái mở sang trái.

**Bản đồ nét:** Trụ phải M chia vai cùng trụ L. Trụ trái M còn một chân serif ngắn làm neo. Nét chéo M giữ nhận diện; đường khung sinh từ chân trái còn lại.

**Mô hình dựng đề xuất:** Giữ cùng timeline cho chập trụ và phần M rút. → Co chiều dài trụ trái về chân, bảo toàn mẩu serif mục tiêu. → Sau khi lõi ổn định mới vẽ hairline; chỉ đặt wordmark dưới khung khi artwork đích có bố cục đó.

**Giới hạn quan sát:** Rút trụ trái chồng thời gian với merge; không được ép thành chỉ xảy ra sau khi mọi trụ đã dừng.

**Điểm dễ lỗi:** Xóa cả chân neo M.; Đường khung nhảy sẵn toàn chiều dài.

### WD — WAKE&DRUNK · F54 · nhánh4

[Video riêng](../assets/reference-library-v4/clips/14_WD_WAKE&DRUNK.mp4) · [Video đầy đủ](../assets/reference-library-v4/originals/04_OFFSET_REDUCTION_CASES_FULL.mp4) · [Contact đoạn khó](../assets/reference-library-v4/evidence/WD_morph_observed.jpg)

**Quan sát theo frame nguồn:**

- F1127–F1136 / 37.567–37.867s: Khe chéo bắt đầu ở W và cổ D.
- F1136–F1148 / 37.867–38.267s: Trượt ghép đồng thời duỗi cung thành tam giác.

**Bản đồ nét:** Các nhánh W tách theo mặt vát mục tiêu. Trụ và bowl D chia tại khe có định hướng. Bowl D và counter trở thành cạnh/tam giác cùng góc với W.

**Mô hình dựng đề xuất:** Định nghĩa topology phân mảnh có chủ đích và vai từng mảnh. → Đồng bộ translation với đổi cung ra cạnh; giữ corner landmarks. → Khóa hai mặt khe theo cùng slope và kiểm counter tam giác.

**Giới hạn quan sát:** Khe đã thấy khoảng37.600s, sớm hơn mốc37.83s của brief. Không thêm mảnh chỉ để che giao.

**Điểm dễ lỗi:** Mảnh rời không có ancestry.; Bụng D thành blob trước khi ra tam giác.

### AROFDIEM — AROFDIEM · F55 · nhánh5

[Video riêng](../assets/reference-library-v4/clips/07_AROFDIEM.mp4) · [Video đầy đủ](../assets/reference-library-v4/originals/02_AROFDIEM_FULL.mp4) · [Contact đoạn khó](../assets/reference-library-v4/evidence/AROFDIEM_morph_observed.jpg)

**Quan sát theo frame nguồn:**

- F36–F49 / 0.600–0.817s: A nhường sân.
- F48–F70 / 0.800–1.167s: R rút chân thành P.
- F70–F84 / 1.167–1.400s: Giữ P lõi.
- F84–F109 / 1.400–1.817s: P đổi serif thư pháp.
- F114–F145 / 1.900–2.417s: Thanh mảnh và vòng hở bên trái.
- F150–F181 / 2.500–3.017s: Vòm A đi xuyên lõi, kiêm chân R.

**Bản đồ nét:** Trụ/bowl R trở thành P lõi; chân R có pha rút riêng. Chi tiết o— neo giữa thân P. Vòm A tiếp tục thành chân R; một strand có hai vai đọc.

**Mô hình dựng đề xuất:** Làm sạch glyph lõi trước khi thêm trang trí. → Vẽ ornament từ nút gắn theo arc-length. → Reveal strand liên tục qua nút giao với ownership rõ.

**Giới hạn quan sát:** Đây là mẫu dự án đã có trên máy, không chứng minh tác giả các video khác dùng cùng engine/path.

**Điểm dễ lỗi:** Lõi P còn stump chân R.; Nét vòm/leg đan bệt tại nút chung.

### Mẫu bổ sung P180 — F22

[Clip crop logo](../assets/reference-library-v4/clips/08_P_CLONE_180_LOGO_ONLY.mp4) · [Bản đầy đủ](../assets/reference-library-v4/originals/03_P_CLONE_SCREENRECORD_FULL.mp4). Clone sinh trùng khít rồi quay Z thuận chiều180° quanh một tâm cố định; không suy sang flipY hoặc đường bay vòng. F39=1.433333s,F49=1.766667s ở source VFR.

## Bộ mẫu đo v5 — 6 ca chữ đơn, nâng tổng study lên 19 ca

[Thư viện 20 clip và 5 bản đầy đủ](reference-library-v5.md) · [JSON hợp nhất](measured-study-v5.json). F01–F55 giữ nguyên; F56–F61 là phần bổ sung. Frame nguồn đánh số từ 0, window inclusive, sai số onset thường 1–2 frame. Quan sát và mô hình dựng được ghi riêng.

### e — Energy loop · F56 · nhánh 6

[Clip riêng](../assets/reference-library-v5/clips/15_e_ENERGY_LOOP.mp4) · [Bản đầy đủ](../assets/reference-library-v5/originals/05_SINGLE_GLYPH_CASES_FULL.mp4) · [Contact đoạn biến](../assets/reference-library-v5/evidence/e_morph_observed.jpg)

**Quan sát trên frame nguồn:**

- F108–F126 / 3.600–4.200s: Thanh ngang tách, nghiêng thành mỏ tâm; thân mở tròn.
- F129–F145 / 4.300–4.833s: Các khe xuyên tâm hiện dần, tách vòng thành nan.
- F149–F166 / 4.967–5.533s: Màu gradient thay lớp đen sau khi cấu trúc nan rõ.

**Bản đồ vai nét:** Thanh ngang e → mỏ nhọn chĩa vào tâm vòng C. Thân cong e → dải vòng có các khe âm xuyên tâm; nan giữ profile theo artwork.

**Cách dựng đề xuất:**

1. Fit e và vòng đích bằng outer/inner landmarks riêng; map thanh ngang vào mỏ, giữ khoảng mở ở họng.
2. Tạo các miền khe âm theo đúng artwork rồi tăng độ mở/coverage trong cửa sổ riêng; bảo vệ đầu nan hướng tâm.
3. Chỉ áp màu đích sau cấu trúc; không giả định mọi nan là một module quay giống hệt nhau.

**Giới hạn chứng cứ:** Video cho thấy khe xuất hiện quanh vòng; không khôi phục được boolean/mask gốc, số nan chính xác hoặc các nan có đồng dạng hoàn toàn. Không biến con số gần 30 trong brief thành hằng số.

**Soi ở 0,25×:** Khe quá nông làm nan dính thành vòng; Mỏ tâm đổi owner hoặc nhảy vị trí; Dùng clone radial trước khi kiểm profile từng nan.

### H1 — HOST SYSTEMS · F57 · nhánh 7

[Clip riêng](../assets/reference-library-v5/clips/16_H1_HOST_SYSTEMS.mp4) · [Bản đầy đủ](../assets/reference-library-v5/originals/05_SINGLE_GLYPH_CASES_FULL.mp4) · [Contact đoạn biến](../assets/reference-library-v5/evidence/H1_morph_observed.jpg)

**Quan sát trên frame nguồn:**

- F269–F288 / 8.967–9.600s: Bridge nâng thành mái; hai trụ có chân serif kiến trúc.
- F293–F304 / 9.767–10.133s: Node mái và node trụ trái lần lượt hiện.
- F300–F328 / 10.000–10.933s: Rãnh xiên và dọc xuất hiện, có overlap với node.
- F338–F351 / 11.267–11.700s: Tô màu và thu icon vào lockup.

**Bản đồ vai nét:** Hai trụ H → hai cột kiến trúc có serif. Bridge giữa → mái ^ còn nối hai trụ. Node tròn và rãnh trắng → chi tiết mạch có tâm và đường trục khớp nhau.

**Cách dựng đề xuất:**

1. Map bridge bằng hai nhánh mái nối vào điểm trên trụ đang biến hình; dùng chung landmark tại nút.
2. Gán tâm node vào đường mạch; reveal theo nhánh xiên/dọc với cửa sổ overlap như mẫu.
3. Rãnh cần miền âm/alpha thật nếu đầu ra yêu cầu trong suốt; màu hai tông chỉ theo artwork mới.

**Giới hạn chứng cứ:** Node đã xuất hiện khoảng 9.8s, sớm hơn brief; node và rãnh chồng thời gian. Raster trắng không chứng minh tác giả dùng path âm hay lớp trắng. Màu/thu icon bắt đầu khoảng 11.3s, không ép đúng 11.0s.

**Soi ở 0,25×:** Mái rời trụ khi nâng bridge; Node lệch tâm rãnh; Dùng cơ chế hoa văn H2 chỉ vì cùng chữ H.

### M — EMOULI · F58 · nhánh 6

[Clip riêng](../assets/reference-library-v5/clips/17_M_EMOULI.mp4) · [Bản đầy đủ](../assets/reference-library-v5/originals/05_SINGLE_GLYPH_CASES_FULL.mp4) · [Contact đoạn biến](../assets/reference-library-v5/evidence/M_morph_observed.jpg)

**Quan sát trên frame nguồn:**

- F488–F500 / 16.267–16.667s: Lòng đặc sáng đều, khung viền đen còn lại.
- F500–F516 / 16.667–17.200s: Giữ dáng M viền để đọc cấu trúc.
- F518–F534 / 17.267–17.800s: Các chân và nét V chuyển thành khung cánh đối xứng.
- F542–F555 / 18.067–18.500s: Toàn vòng giọt nước hiện nhạt rồi đậm dần.

**Bản đồ vai nét:** Vùng trong nét M đặc → vùng được rút coverage để lộ outline. Hai chân ngoài và V giữa → khung đối xứng dạng vương miện/cánh. Nút V giữa → điểm treo vòng giọt nước hoàn chỉnh.

**Cách dựng đề xuất:**

1. Tách outline đích và coverage vùng ruột; hạ coverage ruột đồng đều để khớp quan sát, không mặc định wipe trong→ngoài.
2. Map cặp trái/phải bằng các landmarks đối xứng; kiểm width theo pháp tuyến tại góc và đoạn cong.
3. Dựng vòng pendant hoàn chỉnh bám nút V rồi tăng coverage cục bộ như clip; chỉ dùng draw-prefix nếu concept mới yêu cầu khác.

**Giới hạn chứng cứ:** F542–555 cho thấy toàn vòng giọt nước nhạt rồi đậm, không chứng minh vòng nở từ một chấm xuống dưới. Không đo được độ dày nét bằng nhau tuyệt đối ở mọi frame từ raster nén.

**Soi ở 0,25×:** Ép pendant thành draw-on không giống mẫu; Góc M phình khi chuyển outline; Giao điểm V bệt hoặc pendant hở cổ.

### Q — QUIER · F59 · nhánh 7

[Clip riêng](../assets/reference-library-v5/clips/18_Q_QUIER.mp4) · [Bản đầy đủ](../assets/reference-library-v5/originals/05_SINGLE_GLYPH_CASES_FULL.mp4) · [Contact đoạn biến](../assets/reference-library-v5/evidence/Q_morph_observed.jpg)

**Quan sát trên frame nguồn:**

- F673–F686 / 22.433–22.867s: Đuôi từ dưới-phải qua phải lên trên-phải, khoảng 90° CCW.
- F686–F696 / 22.867–23.200s: Giữ dáng đã đổi góc trước thay nét.
- F697–F707 / 23.233–23.567s: Đuôi dày sáng đi; khe đỉnh và cung trong xuất hiện.
- F707–F719 / 23.567–23.967s: Lá hình thành phía trên-phải, vòng đổi thanh đậm.

**Bản đồ vai nét:** Vòng Q → vòng mở đỉnh, profile thanh đậm. Đuôi dày → phần được nhường coverage; không đồng nhất nó với toàn contour lá. Cuống cong trong vòng → cổ lá → phiến lá nhọn.

**Cách dựng đề xuất:**

1. Kiểm fit tĩnh trước khi chọn quay cứng toàn glyph; đuôi quan sát đổi góc khoảng 90° CCW nhưng vòng gần tròn làm phép quay thân khó phân biệt.
2. Khóa tâm vòng và khe đỉnh; retire coverage của đuôi dày trong lúc reveal cung trong, giữ hai owner rõ.
3. Dựng cuống/phiến lá với tiếp tuyến G1 tại cổ; reveal cục bộ rồi khóa đích, không fade cả chữ để che mapping.

**Giới hạn chứng cứ:** Đuôi dày thấy xám F699–705, cuống xuất hiện bên trong rồi lá hiện F707–714. Không đủ bằng chứng gọi toàn quá trình là point-morph một contour. Quay toàn Q là mô hình tái dựng sau static-fit, không source tác giả khôi phục.

**Soi ở 0,25×:** Đuôi dày và lá chồng thành hai đầu đen; Cổ lá gãy tangent; Tâm vòng trôi hoặc nảy thêm nhịp trước morph.

### G — GDO FITNESS · F60 · nhánh 7

[Clip riêng](../assets/reference-library-v5/clips/19_G_GDO_FITNESS.mp4) · [Bản đầy đủ](../assets/reference-library-v5/originals/05_SINGLE_GLYPH_CASES_FULL.mp4) · [Contact đoạn biến](../assets/reference-library-v5/evidence/G_morph_observed.jpg)

**Quan sát trên frame nguồn:**

- F850–F864 / 28.333–28.800s: Cung G thành các cạnh lục giác nghiêng.
- F864–F878 / 28.800–29.267s: Giữ khung góc trước lặp vạch.
- F880–F889 / 29.333–29.633s: Một bản mũi tên cục bộ dịch sang phải.
- F893–F905 / 29.767–30.167s: Bản mũi tên thứ hai tiếp tục dịch sang phải.

**Bản đồ vai nét:** Cung ngoài/trong G → vành đa giác có slope mục tiêu. Vai mũi tên phải của G → nguồn hình học cho một chevron đầy đủ. Hai vạch bên phải → hai bản của local_arrow, không phải bản toàn G.

**Cách dựng đề xuất:**

1. Đặt landmarks ở góc đa giác và map từng cung vào cạnh tương ứng; không kéo toàn contour theo bounding box.
2. Phục dựng module chevron cục bộ đầy đủ; overlay hai vạch đích bằng translation để kiểm slope, width và spacing.
3. Sinh bản trùng module nguồn rồi dịch phải hai window; coverage/motion blur cục bộ chỉ khi cần khớp mẫu; thân G giữ nguyên.

**Giới hạn chứng cứ:** Vạch mới có trạng thái xám/chuyển động, không khôi phục được layer alpha gốc. Static-fit bắt buộc áp cho local_arrow; video không cho phép kết luận cả glyph G là module lặp.

**Soi ở 0,25×:** Nhân cả G thay vì mũi tên; Crop một mảnh thiếu rồi gọi là chevron đầy đủ; Các khe không cùng slope hoặc khoảng cách lệch.

### H2 — SHANGHUAJIAO · F61 · nhánh 8

[Clip riêng](../assets/reference-library-v5/clips/20_H2_SHANGHUAJIAO.mp4) · [Bản đầy đủ](../assets/reference-library-v5/originals/05_SINGLE_GLYPH_CASES_FULL.mp4) · [Contact đoạn biến](../assets/reference-library-v5/evidence/H2_morph_observed.jpg)

**Quan sát trên frame nguồn:**

- F1015–F1025 / 33.833–34.167s: Hai trụ H thành hai dải sóng; bridge vẫn nối.
- F1025–F1038 / 34.167–34.600s: Giữ chữ H sóng đọc được.
- F1039–F1064 / 34.633–35.467s: Các nhóm hoa văn vàng lan ra quanh chữ.
- F1064–F1075 / 35.467–35.833s: Giữ cụm vàng bao H đen.
- F1075–F1087 / 35.833–36.233s: H đen chuyển xám rồi trắng trong vùng hoa văn.

**Bản đồ vai nét:** Hai trụ H → hai dải sóng song song nối qua bridge. Silhouette H sóng → corridor âm bên trong khối hoa văn. Hoa văn vàng → vùng dương quanh corridor, không phủ kín corridor sau khi H rút.

**Cách dựng đề xuất:**

1. Nối bridge vào trụ đang uốn bằng cùng landmark; khóa corridor đích trước dựng hoa văn.
2. Dựng hoa văn với miền trừ corridor ngay từ đầu; reveal theo nhóm có neo, không tự bịa thứ tự từng nét cuộn từ raster.
3. Giảm coverage H đen để lộ khoảng âm thật; nếu xuất alpha thì compositing phải trong suốt trong corridor. Kiểm trên nền trắng, đen và màu khác.

**Giới hạn chứng cứ:** Nền trắng chỉ cho thấy H trở thành trắng, không chứng minh file gốc có alpha. Miền trừ thật là đề xuất để xuất logo tái sử dụng. Thứ tự draw-prefix của mỗi nét hoa văn chưa được chứng minh.

**Soi ở 0,25×:** Tô trắng giả khoảng âm làm lộ mảng trên nền khác; Bridge đứt lúc uốn; Dư viền xám sau khi đã hoàn tất; xám trong pha chuyển là chủ ý.

## Bộ mẫu đo v6 — 6 ca đối xứng, tổng25ca

[Thư viện26clip/6nguồn](reference-library-v6.md) · [Toán học và giới hạn fit](symmetry-math.md) · [PTS thật](measured-study-v6.json). Giữ nguyên F01–F61. Nguồn6 VFR nên frame không tương đương k/30.

### P — POUPOUJES · F62 · nhánh9

[Clip](../assets/reference-library-v6/clips/21_P_POUPOUJES.mp4) · [Nguồn](../assets/reference-library-v6/originals/06_SYMMETRY_CASES_FULL.mp4) · [Contact](../assets/reference-library-v6/evidence/P_morph_observed.jpg) · [Fit raster](../assets/reference-library-v6/evidence/symmetry_fit_evidence.json)

**Quan sát theo frame/PTS nguồn:**

- F27–F39 / 0.900–1.300s: P đặc đổi thanh đậm, mở đáy bowl và vát chân.
- F39–F49 / 1.300–1.633s: Giữ dáng P trước khi bản thứ hai chuyển động.
- F49–F68 / 1.633–2.267s: Module thứ hai quay CW; phần đuôi cha còn giữ.

**Bản đồ vai nét:** Bowl và đoạn trụ P → core dùng để tạo bản quay. Phần trụ kéo dài ở bản cha → strand giữ riêng; toàn P không phải module đối xứng nguyên vẹn đã được chứng minh.

**Cách dựng đề xuất:**

1. Register parent và target; thử half-turn toàn glyph trước, kiểm residual contour thay vì lấy tâm bbox làm pivot ngay.
2. Mô hình tái dựng phù hợp hơn: tách core P ngắn và phần đuôi trụ cha; spawn core trùng source, quay CW quanh pivot đã fit, giữ đuôi cha.
3. Kiểm birth coverage không nhảy, bowl đảo đúng xuống-trái, hai trụ có khe; không thêm trượt bù ở cuối.

**Giới hạn chứng cứ:** Fit toàn P quanh tâm bbox icon chỉ IoU~0.645. Core ngắn + đuôi cha riêng đạt~0.982. Không khôi phục được tác giả dùng glyph ngắn, clip hay layer khác. Pivot fit core gần(359.5,440), không phải tâm bbox toàn icon; nằm bên phải trụ cha. Không học câu cả6ca đều clone nguyên glyph từ brief.

**Soi0,25×:** Quay nguyên P làm thừa đuôi ở phía trên và lệch bowl; Dùng tâm bbox thay pivot module; Dùng endpoint180° để đoán CW/CCW.

### B — BOHEMIA · F63 · nhánh9

[Clip](../assets/reference-library-v6/clips/22_B_BOHEMIA.mp4) · [Nguồn](../assets/reference-library-v6/originals/06_SYMMETRY_CASES_FULL.mp4) · [Contact](../assets/reference-library-v6/evidence/B_morph_observed.jpg) · [Fit raster](../assets/reference-library-v6/evidence/symmetry_fit_evidence.json)

**Quan sát theo frame/PTS nguồn:**

- F162–F183 / 5.400–6.100s: B mở khe giữa bowl và trụ, đổi thanh đậm/serif.
- F183–F193 / 6.100–6.433s: Giữ B cách điệu trước phản chiếu.
- F193–F207 / 6.433–6.900s: Bowl bản sao hẹp qua cạnh rồi mở sang trái.

**Bản đồ vai nét:** Hai bowl B nhỏ trên/lớn dưới → hai cánh giữ chiều cao sau phản chiếu. Thân giữa → một miền dùng chung; serif hai phía hoàn thiện theo artwork.

**Cách dựng đề xuất:**

1. Fit phản chiếu trái–phải trên ít nhất3 cặp landmark, kiểm cả outer/inner contour và độ cao hai bowl.
2. Giữ body trụ một owner; union coverage trước render, hoặc tách wing/serif đúng đích. Không cộng alpha và không ép mọi serif bất đối xứng của trụ đứng yên.
3. Mô hình trực giao dùng cos(pi*s) trên x, y giữ nguyên; kiểm hẹp qua trục mà không tráo sang glyph khác.

**Giới hạn chứng cứ:** Đích và các trạng thái hẹp tương thích phản chiếu trái–phải, không chứng minh tác giả dựng layer3D. Fit union mask endpoint~0.994. Row450 của source và đích đều có trụ[344,376), rộng32px; serif trên/dưới có mở rộng đối xứng theo đích.

**Soi0,25×:** Quay Z180 làm đổi bowl nhỏ/lớn trên–dưới; Alpha chồng làm bẩn viền trụ chung; Xóa cả serif bên mới để giữ trụ cứng quá mức.

### L1 — LISTUDIO · F64 · nhánh9

[Clip](../assets/reference-library-v6/clips/23_L1_LISTUDIO.mp4) · [Nguồn](../assets/reference-library-v6/originals/06_SYMMETRY_CASES_FULL.mp4) · [Contact](../assets/reference-library-v6/evidence/L1_morph_observed.jpg) · [Fit raster](../assets/reference-library-v6/evidence/symmetry_fit_evidence.json)

**Quan sát theo frame/PTS nguồn:**

- F361–F374 / 12.600–13.067s: L đổi italic, serif và terminal giọt ở chân.
- F374–F382 / 13.067–13.400s: Giữ L đã hoàn thiện.
- F382–F399 / 13.400–14.000s: Clone quay CW; cả cặp đổi vị trí vào khung đích.

**Bản đồ vai nét:** Trụ L và chân → module italic có terminal giọt. Module quay180 → đầu đối diện của khung ngắm; giọt giữ hình tròn trong phép quay cứng.

**Cách dựng đề xuất:**

1. Fit source/target ở cùng scale; đóng băng module italic trước spawn.
2. Tính pivot trong không gian module đã register, áp cùng translation căn tâm cho parent và clone. Không yêu cầu parent đứng yên ở tọa độ màn hình nếu mẫu có dịch cụm.
3. Giữ góc italic trong snapshot; quay thêm180° trên góc đã có, không gán rotation tuyệt đối làm mất pose nguồn.

**Giới hạn chứng cứ:** Fit endpoint bằng quay+dịch parent xấp xỉ(-78,-25)px đạtIoU~0.961; đây là phép đo raster có residual, không là tọa độ gốc. Timing VFR không lấy frame/30. Không khóa góc italic14° từ ước lượng brief.

**Soi0,25×:** Mất góc italic do overwrite rotation; Parent đứng im còn clone tự sửa tâm; Giọt méo vì scaleX/Y lẫn trong rotation.

### C — COSHECI · F65 · nhánh9

[Clip](../assets/reference-library-v6/clips/24_C_COSHECI.mp4) · [Nguồn](../assets/reference-library-v6/originals/06_SYMMETRY_CASES_FULL.mp4) · [Contact](../assets/reference-library-v6/evidence/C_morph_observed.jpg) · [Fit raster](../assets/reference-library-v6/evidence/symmetry_fit_evidence.json)

**Quan sát theo frame/PTS nguồn:**

- F465–F481 / 16.533–17.133s: C có serif sẵn; dáng rộng và vị trí đang ổn định.
- F483–F492 / 17.200–17.567s: C nghiêng CW vào pose chéo trước clone.
- F492–F500 / 17.567–17.833s: Giữ C đã nghiêng.
- F500–F520 / 17.833–18.500s: Sinh clone từ pose nghiêng và quay CW thành cặp.

**Bản đồ vai nét:** C đã có terminal serif ở entry → module ổn định trước pre-rotation. Pose C nghiêng → snapshot chung cho parent và bản thứ hai; hai cung giữ khoảng âm chéo.

**Cách dựng đề xuất:**

1. Không bịa source Sans: dùng đúng C có serif đã quan sát; chỉ chuyển contour/pose nếu artwork mới yêu cầu.
2. Fit pre-rotation riêng; raster F481→F499 gần34.75°CW kèm dịch, không dùng cố định25°. Chụp pose đã nghiêng làm source clone.
3. Quay snapshot thêm180° quanh pivot đã fit. Nếu dùng group3×3, áp pre-transform trước half-turn; kiểm order ma trận.

**Giới hạn chứng cứ:** C entry đã có serif. Fit pre-angle~34.75° cóIoU~0.970, là ước lượng giữa hai ảnh raster, không góc/pivot source gốc. Cặp cuối fit~0.981. Nghiêng trước là yêu cầu của cấu trúc mẫu này, không là lệnh cho mọi chữ C.

**Soi0,25×:** Clone từ C chưa nghiêng; Dùng25° cứng từ brief dù overlay sai; Gán180° tuyệt đối làm reset góc đã có.

### J — JINGMEIQI · F66 · nhánh9

[Clip](../assets/reference-library-v6/clips/25_J_JINGMEIQI.mp4) · [Nguồn](../assets/reference-library-v6/originals/06_SYMMETRY_CASES_FULL.mp4) · [Contact](../assets/reference-library-v6/evidence/J_morph_observed.jpg) · [Fit raster](../assets/reference-library-v6/evidence/symmetry_fit_evidence.json)

**Quan sát theo frame/PTS nguồn:**

- F622–F637 / 22.100–22.600s: J mảnh hóa, thêm gai lưng và terminal giọt.
- F637–F658 / 22.600–23.300s: Giữ J hoàn thiện trước phản chiếu.
- F658–F670 / 23.300–23.700s: Bản thứ hai hẹp qua cạnh rồi mở sang trái.

**Bản đồ vai nét:** Trụ J gốc ở phải → trụ thứ nhất. Module phản chiếu sang trái → trụ thứ hai, giữ độ cao terminal giọt. Hai hook đáy → giao đáy có owner và khoảng âm theo đích.

**Cách dựng đề xuất:**

1. Đo cạnh trụ hướng vào khe; clone ở trái thì axis=edge-gap/2, ở phải thì edge+gap/2. Không dùng dấu cộng vô điều kiện.
2. Phản chiếu y giữ nguyên; union giao đáy đúng artwork, không hợp hai trụ thành một.
3. Kiểm midpoint nhiều landmark và full silhouette. Ví dụ toán học edge366/gap12 cho axis360 khi clone trái. Axis fit contour359.5 và midpoint khe cuối360.5 lệch1px do raster/register; không coi là cùng một số đo tuyệt đối.

**Giới hạn chứng cứ:** Fit phản chiếu endpoint~0.985. Row400 cho hai trụ[323,355) và[366,397), khe11px. Brief mô tả clone sang phải/dấu+ không khớp pose nguồn này; định nghĩa cạnh và hướng phải ghi rõ. Raster hẹp không khôi phục được layer3D.

**Soi0,25×:** Quay Z180 làm lật giọt xuống dưới; Dùng edge+gap/2 dù clone sang trái; Union luôn hai trụ làm mất khe.

### L2 — LUCKY LIFE · F67 · nhánh9

[Clip](../assets/reference-library-v6/clips/26_L2_LUCKY%20LIFE.mp4) · [Nguồn](../assets/reference-library-v6/originals/06_SYMMETRY_CASES_FULL.mp4) · [Contact](../assets/reference-library-v6/evidence/L2_morph_observed.jpg) · [Fit raster](../assets/reference-library-v6/evidence/symmetry_fit_evidence.json)

**Quan sát theo frame/PTS nguồn:**

- F772–F790 / 27.100–27.700s: L thành trụ vát và cung cong nhọn.
- F790–F809 / 27.700–28.333s: Giữ module cong đã rõ.
- F809–F829 / 28.333–29.000s: Clone quay CW, hai cung và trụ vào đích.

**Bản đồ vai nét:** Trụ L → thanh vát hai đầu. Chân L → cung lưỡi liềm; cùng trụ tạo một module hoàn chỉnh. Bản quay180 → thanh/cung phía đối diện, giao cắt giữ owner.

**Cách dựng đề xuất:**

1. Đóng băng width/tangent của trụ và cung trước clone; không vừa đổi độ cong vừa quay để che fit sai.
2. Fit tâm half-turn bằng nhiều cặp landmark và contour; target raster phù hợp tâm~(359.5,485.5).
3. Sinh bản trùng snapshot và quay CW; giữ giao cung–trụ, khe và đầu nhọn ở toàn bộ các q.

**Giới hạn chứng cứ:** Fit endpoint union~0.995, không chứng minh tất cả frame trung gian sạch hoặc easing tác giả. Cùng chữL và half-turn với L1 nhưng module, pivot tương đối và translation khác.

**Soi0,25×:** Dùng geometry/pivot L1 cho L2; Đầu cung cắt trụ thành mảng đen không có owner; Thêm overshoot/yoyo hoặc trượt bù ở cuối.

## Bộ mẫu đo v7 — 6 ca radial, tổng31ca

[Thư viện32clip/7nguồn](reference-library-v7.md) · [Quỹ đạo/cohort](radial-math.md) · [PTS thật](measured-study-v7.json). Giữ nguyên F01–F67. Định nghĩa anchor, D và ngưỡng đo nằm ở radial-math; không lấy tọa độ mẫu làm preset.

### S — SOER OAFY · F68 · nhánh10 / k=4

[Clip](../assets/reference-library-v7/clips/27_S_SOER_OAFY.mp4) · [Nguồn](../assets/reference-library-v7/originals/07_RADIAL_CASES_FULL.mp4) · [Contact](../assets/reference-library-v7/evidence/S_morph_observed.jpg) · [Số đo](../assets/reference-library-v7/evidence/radial_measurements.json)

**Quan sát theo frame/PTS nguồn:**

- F46–F57 / 1.533–1.900s: S đổi thành module thanh đậm có mũi tam giác.
- F57–F72 / 1.900–2.400s: Giữ module trước đặt quỹ đạo.
- F72–F80 / 2.400–2.667s: Module nghiêng và chuyển lên quỹ đạo phía trên.
- F80–F91 / 2.667–3.033s: Bản2 quay CW từ bản1.
- F91–F101 / 3.033–3.367s: Bản3 quay CW từ bản2 đã dừng.
- F101–F111 / 3.367–3.700s: Bản4 quay CW từ bản3 đã dừng.
- F116–F129 / 3.867–4.300s: Thu cả icon vào lockup.

**Bản đồ vai nét:** S → module thư pháp có terminal nhọn; mũi tam giác hướng vào hub sau pre-place. Module đã nghiêng/đặt → bốn bản cách90°, các khe âm ở tâm phải giữ.

**Cách dựng đề xuất:**

1. Fit module và pose quỹ đạo; S pre-orientation raster phù hợp khoảng-45° trong hệ CW-positive, kèm dịch. Không gọi nó là quay90° chỉ vì nhìn ngang.
2. Khóa snapshot đã đặt; mỗi bản mới sinh trùng bản vừa dừng rồi quay thêm90°, các bản cũ giữ pose.
3. Union/crossing owner theo đích; thu cả cụm và dịch lên chỗ wordmark sau khi đủ4bản.

**Giới hạn chứng cứ:** Pivot/R/D là fit raster có ngưỡng và pose chọn rõ, không layer anchor gốc. R/D_box≈0.254 nhưng R/D_circle≈0.233. Pre-place sát birth đầu có blur/settling; window quan sát không là keyframe source.

**Soi0,25×:** Ba clone cùng sinh từ source ban đầu thay vì nối parent; Mũi tam giác bệt ở hub; Lấy tâm bbox module làm tâm quay.

### X — XLERTOET · F69 · nhánh10 / k=3

[Clip](../assets/reference-library-v7/clips/28_X_XLERTOET.mp4) · [Nguồn](../assets/reference-library-v7/originals/07_RADIAL_CASES_FULL.mp4) · [Contact](../assets/reference-library-v7/evidence/X_morph_observed.jpg) · [Số đo](../assets/reference-library-v7/evidence/radial_measurements.json)

**Quan sát theo frame/PTS nguồn:**

- F202–F224 / 6.733–7.467s: X sáng đi trong lúc ba nhánh cong mới lần lượt hiện.
- F224–F238 / 7.467–7.933s: Giữ module ba nhánh hoàn chỉnh.
- F238–F249 / 7.933–8.300s: Đẩy module lên vị trí quỹ đạo.
- F251–F265 / 8.367–8.833s: Bản2 quay CW120° từ bản1.
- F266–F280 / 8.867–9.333s: Bản3 quay CW120° từ bản2.
- F281–F294 / 9.367–9.800s: Thu icon sau khi đủ3module.

**Bản đồ vai nét:** X đặc → nguồn chữ được retire coverage. Ba nhánh móc mới → một module có nhịp reveal riêng, không ép point-morph từ hai nét chéo X. Ba bản module → triquetra có khe/counter đích.

**Cách dựng đề xuất:**

1. Tách source retirement và reveal module mới thành hai owner có overlap; tái dựng prefix nhánh từ các trạng thái đã xem, không nhận source vector gốc.
2. Fit center theo cả3module. Cố định(359.5,483) cho mọi ca làm X sai; fit rộng từ contour/centroid cho ứng viên~(355.8,475.4).
3. Snapshot module đã đặt rồi nối hai nhịp120°. Kiểm nhánh giao và khe âm trên từng frame trước thu nhỏ.

**Giới hạn chứng cứ:** Thử tâm chung gần(359.5,483) chỉ IoU~0.633; fit rộng cho~0.961. Không coi centroid/bbox hoặc fit số là pivot tác giả. D_box ở pose chọn≈462px, khác445px brief; R/D_box≈0.149 theo định nghĩa đã ghi. Module tiếp tục xuất hiện tới khoảng7.43s, không khóa mốc7.27s.

**Soi0,25×:** Ép X thành một contour morph không có correspondence; Dùng tâm canvas vì hai ca trước đối xứng đẹp; Vẽ một mask rộng bật cả ba nhánh một lúc.

### P2 — POTNMLAE · F70 · nhánh10 / k=4

[Clip](../assets/reference-library-v7/clips/29_P2_POTNMLAE.mp4) · [Nguồn](../assets/reference-library-v7/originals/07_RADIAL_CASES_FULL.mp4) · [Contact](../assets/reference-library-v7/evidence/P2_morph_observed.jpg) · [Số đo](../assets/reference-library-v7/evidence/radial_measurements.json)

**Quan sát theo frame/PTS nguồn:**

- F451–F463 / 15.033–15.433s: P đặc thành module serif thanh đậm.
- F463–F472 / 15.433–15.733s: Giữ module trước đặt.
- F472–F480 / 15.733–16.000s: Dịch xuống-phải vào quỹ đạo.
- F480–F490 / 16.000–16.333s: Bản2 quay90° về dưới-trái.
- F490–F500 / 16.333–16.667s: Bản3 từ bản2 quay lên-trái.
- F500–F510 / 16.667–17.000s: Bản4 từ bản3 quay lên-phải.
- F516–F530 / 17.200–17.667s: Thu cả cụm vào lockup.

**Bản đồ vai nét:** P serif → toàn module P2 cho chuỗi bốn hướng. Bốn trụ/cung → khung4cánh với khe theo artwork; khác POUPOUJES dùng core và đuôi cha riêng.

**Cách dựng đề xuất:**

1. Fit P2 riêng, không lấy geometry/pivot POUPOUJES. Đặt module dưới-phải trước clone.
2. Các child sinh từ parent vừa dừng, Δθ90°CW; giữ counter và terminal serif trong phép quay cứng.
3. Kiểm khe giữa các trụ và độ đọc sau thu icon; group shrink gồm mọi bản.

**Giới hạn chứng cứ:** R/D_box≈0.311 theo bbox anchor và pose chọn; tỷ lệ không là preset cho mọi P. Fit mask~0.963 còn sai số raster/biên, không nhận khớp100%.

**Soi0,25×:** Dùng công thức P core/tail cho P2; Sinh mọi bản tại sourcegốc cùng một lúc; Counter đóng khi union bốn trụ.

### A — AIETC LATY · F71 · nhánh10 / k=8

[Clip](../assets/reference-library-v7/clips/30_A_AIETC_LATY.mp4) · [Nguồn](../assets/reference-library-v7/originals/07_RADIAL_CASES_FULL.mp4) · [Contact](../assets/reference-library-v7/evidence/A_morph_observed.jpg) · [Số đo](../assets/reference-library-v7/evidence/radial_measurements.json)

**Quan sát theo frame/PTS nguồn:**

- F604–F618 / 20.133–20.600s: A đổi thành cánh nhỏ; phần chân nhường cho cung mới.
- F618–F644 / 20.600–21.467s: Giữ cánh trước đặt.
- F644–F655 / 21.467–21.833s: Đặt cánh xuống đáy quỹ đạo.
- F655–F670 / 21.833–22.333s: 1→2: một bản quay180°CW.
- F670–F685 / 22.333–22.833s: 2→4: hai bản mới cùng quay90°CW.
- F685–F700 / 22.833–23.333s: 4→8: bốn bản mới cùng quay45°CW.
- F707–F722 / 23.567–24.067s: Thu vòng8cánh vào lockup.

**Bản đồ vai nét:** A cách điệu nhỏ → module trong một sector45° ở đích. Cohort1,2,4 → mỗi thế hệ được copy cả nhóm, không chia thành7nhịp riêng.

**Cách dựng đề xuất:**

1. Khóa module và tâm/radius sau pre-place. Giữ tập hiện hữu, tạo một bản của từng parent trong cohort tại birth trùng pose.
2. Với n=1,2,4: xoay cohort mới thêm180°/n; cohort cũ đứng yên. Kết quả2n vị trí đều vòng, không overwrite góc parent.
3. Kiểm count/cohort và chuyển động đồng thời; ink area hỗ trợ nhưng không tự chứng minh thuật toán.

**Giới hạn chứng cứ:** Các pose đo có1/2/4/8component và xấp xỉ4321/8729/17372/34632pixel tại ngưỡng180; khác số brief và không bằng2× tuyệt đối. Các cửa sổ nhìn thấy có blur sớm, khoảng0.5s mỗi thế hệ, không khôi phục duration tác giả0.40s. Anchor bbox chọn ởF654 choR/D_box≈0.359, không ép vào khoảng0.17–0.35.

**Soi0,25×:** Dựng8bản đồng thời hoặc7birth tuần tự; Nhân chỉ một parent ở thế hệ sau; Lấy tăng diện tích làm bằng chứng duy nhất.

### B2 — BOET YODI · F72 · nhánh10 / k=4

[Clip](../assets/reference-library-v7/clips/31_B2_BOET_YODI.mp4) · [Nguồn](../assets/reference-library-v7/originals/07_RADIAL_CASES_FULL.mp4) · [Contact](../assets/reference-library-v7/evidence/B2_morph_observed.jpg) · [Số đo](../assets/reference-library-v7/evidence/radial_measurements.json)

**Quan sát theo frame/PTS nguồn:**

- F808–F826 / 26.933–27.533s: B đặc sáng đi trong lúc module cánh hoa được reveal.
- F826–F841 / 27.533–28.033s: Giữ module hoa hoàn chỉnh.
- F841–F850 / 28.033–28.333s: Đặt cánh sang trái quỹ đạo.
- F850–F860 / 28.333–28.667s: Bản2 quay lên trên.
- F860–F870 / 28.667–29.000s: Bản3 quay sang phải.
- F870–F880 / 29.000–29.333s: Bản4 quay xuống dưới.
- F880–F884 / 29.333–29.467s: Giữ vòng đủ4cánh trước accent.
- F884–F897 / 29.467–29.900s: Sao tâm xuất hiện từ rất nhỏ tới đầy đủ.
- F933–F948 / 31.100–31.600s: Thu vòng và sao cùng cụm.

**Bản đồ vai nét:** B thường → source được retire, khác cặp B mirror giữ bowl nhỏ/lớn. Module hoa có hai vòng →4bản quanh tâm. Sao tâm → accent mới chỉ sau vòng đã đủ cánh.

**Cách dựng đề xuất:**

1. Tách source retirement và reveal module hoa; đăng ký các cổ nối trước sinh bản quay.
2. Pre-place bên trái, nối90°CW qua trên/phải/dưới; mỗi bản lấy snapshot parent vừa dừng.
3. Sau khi đủ4cánh và hold, reveal/scale sao tại tâm đã fit. Accent chỉ có nếu artwork đích cần; shrink sao cùng icon.

**Giới hạn chứng cứ:** F884–897 bao onset sao; chấm nhỏ thấy khoảng29.5s, sớm hơn mốc29.6s brief. Area trước/sau sao≈47635/53246pixel ở các pose đo, không số tuyệt đối độc lập ngưỡng. R/D_box≈0.348; snapshot gần pre-place có blur nên chọnF850.

**Soi0,25×:** Nhầm B2 thành mirror2cánh BOHEMIA; Cho sao hiện sớm khi vòng chưa đủ; Tự thêm sao cho mọi logo radial.

### W — WAHY UYOD · F73 · nhánh10 / k=4

[Clip](../assets/reference-library-v7/clips/32_W_WAHY_UYOD.mp4) · [Nguồn](../assets/reference-library-v7/originals/07_RADIAL_CASES_FULL.mp4) · [Contact](../assets/reference-library-v7/evidence/W_morph_observed.jpg) · [Số đo](../assets/reference-library-v7/evidence/radial_measurements.json)

**Quan sát theo frame/PTS nguồn:**

- F1023–F1043 / 34.100–34.767s: W sáng đi, các cung module nơ mới xuất hiện.
- F1043–F1066 / 34.767–35.533s: Giữ module nơ hoàn chỉnh.
- F1066–F1075 / 35.533–35.833s: Đẩy module lên đỉnh quỹ đạo.
- F1075–F1085 / 35.833–36.167s: Bản2 quay sang phải.
- F1085–F1095 / 36.167–36.500s: Bản3 quay xuống dưới.
- F1095–F1105 / 36.500–36.833s: Bản4 quay sang trái.
- F1112–F1127 / 37.067–37.567s: Thu icon vào lockup.

**Bản đồ vai nét:** W gốc → source retirement, không giả định bốn nét chéo map trực tiếp mọi cung. Module nơ gồm cung/miền âm giữa →4bản giữ leaf-shaped counters.

**Cách dựng đề xuất:**

1. Reveal các nhánh theo trạng thái đã quan sát; prefix của mỗi nhánh có miền riêng để không bật nét chưa tới.
2. Pre-place phía trên rồi nối90°CW; module cũ đóng băng, clone mới lấy pose đã dừng của parent.
3. Bảo vệ các khoang lá và giao giữa cung; thu cả cụm, không reset tâm từng child.

**Giới hạn chứng cứ:** R/D_box≈0.262 nhưng R/D_circle≈0.216: bbox span không là đường kính vòng tròn bao ngoài. Pre-place/birth sát nhau có vài pixel settling; không suy quỹ đạo/anchor tác giả chính xác từ một bbox.

**Soi0,25×:** Ép morph point W vào module mới dù clip cho source fade; Clone làm mất khoang lá; Trộn D_box và D_circle rồi áp sai radius.
