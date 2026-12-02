# GIÁO TRÌNH GIẢI PHẪU BIẾN NÉT TỪ CHỮ THƯỜNG SANG ICON (STROKE-BY-STROKE MORPH PLAYBOOK — L07..L12)

> **TẠI SAO PHẢI CÓ TÀI LIỆU NÀY:** Video mẫu Kuaishou (`29,6 fps`) có nhiều đoạn chuyển từ chữ Sans sang serif khá nhanh (chỉ 3–6 frame). Khi Codex dựng video `60 fps` cho `@mycky1508`, **TUYỆT ĐỐI CẤM cắt/tráo hình (cut/swap)** theo video mẫu. Bắt buộc nội suy vector **từng nét một theo đúng giải phẫu (Source Stroke → Target Stroke)** dưới đây để chuyển động hợp lý, không loạn nét, không gãy khớp.

---

## BÀI HỌC `L07` — `W + F` → `WICT FATCT` (Đổi độ tương phản dày–mỏng + Nghiêng trục song song + Kéo sóng đỉnh)
- **Dải ảnh soi 12 frame:** `evidence/morph_deep/L07_WF_MORPH_12f.jpg` (`3.40s → 5.40s`)
- **Video xem lại:** `clips/L07_WF_WICT_FATCT_HorizontalSwash.mp4`

| Nét nguồn (Chữ Sans) | Nét đích (Icon) | Đường đi & Luật biến đổi bắt buộc |
|---|---|---|
| Chân 1 & Chân 3 của `W` (2 nét đi xuống) | 2 nét xiên đậm chính của `W` serif | **Giữ đậm** (chỉ thu nhẹ 10–15%), khóa 2 đỉnh trên mở serif ngang, vuốt sắc 2 đáy chữ V |
| Chân 2 & Chân 4 của `W` (2 nét đi lên) | 2 nét xiên mảnh (hairline) của `W` | **Thu mảnh mạnh** quanh tim nét (`w: 100% → 20%`), giữ thẳng tuyệt đối (không cong cao su) |
| Trụ dọc chữ `F` | Thân chữ `f` nghiêng chữ ký | **Xoay/nghiêng trục dọc `F` song song đúng góc chân 4 của `W` (`~22°`)**, uốn cong mềm 2 đầu thành chữ `f` nghiêng, chân dưới vuốt nhọn (`taper`) |
| Thanh ngang giữa `F` | Nét gạch ngang mảnh giữa thân `f` | Thu mảnh và rút gọn chiều dài cân xứng 2 bên thân `f` |
| Thanh ngang trên `F` | **Nguồn của nét sóng kéo dài (`V22-A`)** | Giữ ngắn ở Pha 1; sau khi `Wf` đứng yên mới **kéo dài đầu phải theo arc-length cubic** thành sóng chữ S vươn sang phải |

- **Thứ tự pha chuẩn 60fps:** (1) `W, F` tiến về vị trí đăng ký (`F` nằm sát chân 4 của `W`) → (2) Đồng thời đổi dày–mỏng `W` + nghiêng trụ `F` thành `f` song song chân 4 `W` → (3) Hold `4–6f` → (4) Kéo dài thanh ngang trên của `f` sang phải → (5) Thu nhóm + hiện chữ.

---

## BÀI HỌC `L08` — `E + U` → `UNIQUE` (Lệch tầng + Thanh ngang thành sao 4 cánh + Chân chữ kéo sóng xuyên bụng)
- **Dải ảnh soi 12 frame:** `evidence/morph_deep/L08_EU_MORPH_12f.jpg` (`8.50s → 10.70s`)
- **Video xem lại:** `clips/L08_EU_UNIQUE_CrossWaveSwash.mp4`

| Nét nguồn (Chữ Sans) | Nét đích (Icon) | Đường đi & Luật biến đổi bắt buộc |
|---|---|---|
| Trụ dọc + thanh trên `E` | Khung trái cao của monogram | Dịch `E` lên trên-trái; giữ **trụ dọc đậm**, thanh trên thu mảnh và mở serif sắc ở đầu phải |
| **Thanh ngang giữa của `E`** | **Ngôi sao 4 cánh ở khe giao** | **ĐIỂM ĐẮT GIÁ:** Co ngắn thanh ngang giữa từ 2 đầu về điểm giao giữa `E` và `U`, rồi nở/biến điểm tụ đó thành ngôi sao 4 cánh (sao có nguồn gốc từ chính nét giữa `E`, không mọc từ hư không!) |
| Trụ trái + đáy + trụ phải `U` | Thân `U` serif lệch tầng dưới-phải | Hạ `U` xuống dưới-phải; trụ trái giữ đậm, đáy cong và trụ phải thu mảnh kiểu Didone, mở serif trên 2 đỉnh `U` |
| **Thanh ngang dưới của `E`** | **Dải sóng chữ S xuyên bụng `U` (`V22-B`)** | Khi `E` và `U` đã khóa dáng serif, **đầu phải thanh ngang dưới `E`** uốn cong mượt theo đường sóng S chạy xuyên ngang qua bụng `U` và vuốt nhọn vươn ra ngoài bên phải |

- **Thứ tự pha chuẩn 60fps:** (1) `E` nhích lên-trái, `U` nhích xuống-phải → (2) Morph `E, U` sang Didone serif + co thanh giữa `E` tụ thành sao 4 cánh → (3) Hold `4–6f` → (4) Kéo dài thanh đáy `E` thành sóng S xuyên bụng `U` → (5) Thu nhóm + hiện chữ.

---

## BÀI HỌC `L09` — `B + J` → `BOAOR FOYZ` (Chung trục dọc + Mở bụng đối lập + Vòng cung elip ôm thân)
- **Dải ảnh soi 12 frame:** `evidence/morph_deep/L09_BJ_MORPH_12f.jpg` (`15.70s → 18.40s`)
- **Video xem lại:** `clips/L09_BJ_BOAOR_OrbitalLoopSwash.mp4`

| Nét nguồn (Chữ Sans) | Nét đích (Icon) | Đường đi & Luật biến đổi bắt buộc |
|---|---|---|
| Trụ dọc `B` + Trụ dọc `J` | **Trục đứng chung ở trung tâm** | Đưa `B` lên trên, `J` xuống dưới sao cho trục dọc của 2 chữ thẳng hàng (hoặc song song sát nhau tạo khe dọc hẹp); thu mảnh cả 2 trụ về dáng thư pháp cao |
| Bầu trên & bầu dưới `B` | 2 bầu thư pháp chênh tỷ lệ | Giữ bầu trên nhỏ gọn, **phình rộng bầu dưới về bên phải** (nét dọc ngoài bụng đậm, nét ngang nối mảnh), bảo toàn tuyệt đối 2 khoang âm |
| Móc cong dưới `J` | Đuôi móc mảnh cân đối sang trái | Mảnh hóa móc `J` và kéo mở rộng sang trái để đối trọng thị giác với bầu dưới phình phải của `B` |
| **Đỉnh vai trái trên của `B`** | **Vòng cung elip ôm nửa trái (`V22-C`)** | Sau khi `BJ` đứng yên, từ đúng đỉnh vai trái trên `B`, vẽ mượt (`de Casteljau`) 1 cung elip siêu mảnh ôm xuống bên trái đến gần móc dưới `J` |

- **Cảnh báo:** Video mẫu chuyển `16.19s → 16.44s` bằng cut nhanh — Codex **BẮT BUỘC** dựng pha trượt trục + morph bầu `B` và móc `J` mượt liên tục, không cut.

---

## BÀI HỌC `L10` — `J + W` → `JET'AIME` (Nối liền móc `J` vào chân 1 `W` + Cuộn đỉnh chữ ký)
- **Dải ảnh soi 12 frame:** `evidence/morph_deep/L10_JW_MORPH_12f.jpg` (`21.30s → 23.90s`)
- **Video xem lại:** `clips/L10_JW_JETAIME_CrestCurlSwash.mp4`

| Nét nguồn (Chữ Sans) | Nét đích (Icon) | Đường đi & Luật biến đổi bắt buộc |
|---|---|---|
| `J` và `W` Sans | `J` và `W` serif nghiêng (trước nối) | Đổi đồng thời cả 2 chữ sang nghiêng `~12–15°`, nét xuống đậm, nét lên mảnh; giữ riêng 2 chữ rõ ràng ở giữa pha |
| Trụ phải `J` + Chân 1 của `W` | **1 nét nối liền duy nhất** | Trượt `J` áp sát bên trái `W` sao cho đầu móc lên của `J` nối tiếp tuyến `G1` vào đỉnh chân đi xuống thứ nhất của `W` (không tạo cục đen chồng nét) |
| 3 chân còn lại của `W` | Thân chữ `W` tương phản cao | Chân đi xuống thứ 2 giữ đậm, 2 nét đi lên mảnh sắc, đáy V vuốt nhọn |
| **Đầu đỉnh trên của `J`** | **Móc cuộn chữ ký trên-trái (`V22-D`)** | Khi thân `JW` đứng yên 100%, kéo dài đỉnh trên `J` uốn cong lên trên-trái rồi cuộn xuống theo xoắn ốc mượt (`taper` nhọn đầu) |

---

## BÀI HỌC `L11` — `B + Q` → `BOAS QLAT` (Lật gương `B` lưng-tựa-lưng `Q` + Kéo đôi đuôi chéo)
- **Dải ảnh soi 12 frame:** `evidence/morph_deep/L11_BQ_MORPH_12f.jpg` (`27.10s → 29.30s`)
- **Video xem lại:** `clips/L11_BQ_BOASQLAT_MirrorSpineSwash.mp4`

| Nét nguồn (Chữ Sans) | Nét đích (Icon) | Đường đi & Luật biến đổi bắt buộc |
|---|---|---|
| Toàn bộ chữ `B` | Chữ `B` **lật gương sang trái (`Flip-Y`)** | **BẮT BUỘC lật gương trực giao `Flip-Y` 1 chiều** (kẹp `|cos_eff| >= 0.032` chống nháy), KHÔNG xoay Z `180°` (vì xoay Z sẽ lộn bầu nhỏ xuống dưới!). Bầu nhỏ phải luôn ở trên, bầu lớn ở dưới |
| Trụ dọc `B` + Cạnh trái vòng `Q` | **Trục dọc chung giữa 2 chữ** | Áp sát trụ dọc `B` (sau khi lật) vào đúng cạnh trái vòng `Q`, xử lý union 1 owner để không bị dày gấp đôi; giữ mở sạch 2 khoang `B` + 1 khoang `Q` |
| Đuôi chéo chữ `Q` | Đuôi nhọn vươn sang phải (`V22-E1`) | Kéo dài đuôi `Q` uốn nhẹ sang phải và vuốt nhọn sắc như lưỡi kiếm |
| Bụng dưới chữ `B` | Dải mảnh chéo xuyên bụng `Q` (`V22-E2`) | Nối tiếp tuyến từ bờ dưới bầu `B`, kéo 1 nét mảnh vươn chéo lên trên-phải xuyên qua lòng `Q` |

- **Cảnh báo:** Video mẫu chuyển `27.70s → 27.90s` bằng cut nhanh — Codex **BẮT BUỘC** chạy đủ pha lật gương `Flip-Y` cho `B` trước (hoặc đồng thời lúc áp sát `Q`) để người xem nhìn thấy rõ logic `B` quay lưng sang trái!

---

## BÀI HỌC `L12` — `M + S` → `MEISHUNN` (Chồng trục V giữa + Đan chéo `S` + Kéo đuôi ôm đáy `M`)
- **Dải ảnh soi 12 frame:** `evidence/morph_deep/L12_MS_MORPH_12f.jpg` (`32.50s → 34.90s`)
- **Video xem lại:** `clips/L12_MS_MEISHUNN_UnderSweepSwash.mp4`

| Nét nguồn (Chữ Sans) | Nét đích (Icon) | Đường đi & Luật biến đổi bắt buộc |
|---|---|---|
| 2 trụ ngoài + chữ V giữa của `M` | `M` Didone serif làm khung trụ vững | Giữ 2 trụ dọc và nét xiên xuống của `M` đậm, nét xiên lên mảnh, mở chân serif phẳng sắc nét ở đáy |
| Thân chéo giữa của `S` | **Trục đan trùng khe chữ V của `M`** | Trượt `S` vào chính giữa tâm `M` sao cho đoạn xiên chéo của `S` nằm khớp đúng hướng nét xiên xuống ở khe V của `M`, vòng trên `S` đội lên đỉnh giữa `M` |
| Vòng trên & vòng dưới `S` | Đường cong mảnh mềm đối lập khối `M` | Thu mảnh 2 đầu cung trên–dưới của `S` để không che mất dáng chữ `M` (nếu cần, mở halo trắng mảnh tại điểm giao) |
| **Đầu đuôi dưới bên trái `S`** | **Đuôi vòng ôm đáy chân trái `M` (`V22-F`)** | Sau khi `MS` dừng hẳn, kéo dài đuôi dưới của `S` uốn cong mảnh sang trái ôm dưới chân serif trái `M`, giữ khoảng thở trắng đều (không dính bệt vào chân `M`) |
