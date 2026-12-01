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
