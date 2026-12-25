<!-- Tự sinh bởi `python -m pipeline.cli bible`; sửa phần mở đầu ở pipeline/bible.py, sửa tài sản ở assets/. -->
# Sổ tay tài sản

198 tài sản gọi bằng ID. Preview ở `previews/ID.jpg` (kèm `.mp4` hoặc `.ogg`), điểm ở `qa/ASSET_QA.csv`, thông số ở `metadata/ID.json`.

## Phong cách

- **Đậu** (CHR-001, nam): cao gầy, tóc rối có mầm cây trên đầu, áo hoodie xanh ngọc, giày vàng. Hiền, vụng, hay gãi đầu. Mầm cây vươn khi vui, rũ khi buồn.
- **Mây** (CHR-002, nữ): nhỏ nhắn, tóc tết bồng màu mận, cài đám mây nhỏ có mặt, váy san hô. Lém lỉnh, hay dỗi, dỗi xong là thương. Đám mây đổi nét theo tâm trạng.
- Mặt to, mắt có mí và lông mày riêng, viền mực đậm nhạt; tay chân mảnh nhưng có khớp thật. Phân biệt hai người bằng dáng, nhịp và cách phản ứng, không chỉ bằng màu.
- Màu nền ấm, ít bão hòa hơn nhân vật để mặt luôn là chỗ sáng nhất.

## Dùng trong kịch bản

- Động tác đôi (nhãn *đôi*): đặt cùng mốc giờ cho cả A và B; engine tự đưa hai người về đúng khoảng cách.
- Động tác tự mang theo biểu cảm, đạo cụ và mốc tiếng động; ghi `moods` hoặc `{"prop": "PRP-009"}` để thay.
- Bối cảnh tự chọn âm nền và tiếng bước chân; ghi `amb` để thay hoặc `null` để tắt.
- Nhạc: chỉ cần ID, độ dài lấy theo cảnh và câu kết rơi đúng cuối. Dưới 8 giây có thể không đủ chỗ cho câu kết.
- Cảm xúc giọng: thường, ngọt, khẽ, thì thầm, vui, buồn, dỗi, giận, gọi, cười, thở dài.

## Nhân vật (2)

| ID | Tên | Dùng khi | Ghi chú |
|---|---|---|---|
| CHR-001 | Đậu | Nam chính. Mầm trên đầu là đồng hồ cảm xúc: kênh acc −1 rũ, +1 chụm thành tim | nam, cao gầy, hiền, vụng về |
| CHR-002 | Mây | Nữ chính. Mây nhỏ trên đầu đổi thời tiết theo kênh acc và storm: mưa khi buồn, chớp khi giận, hồng khi yêu | nữ, nhỏ nhắn, lém lỉnh, hay dỗi |

## Chuyển động (40)

| ID | Tên | Dùng khi | Ghi chú |
|---|---|---|---|
| MOT-001 | Đứng chờ, đổi trọng tâm | Nền đứng khi nói chuyện hoặc đợi; chuyển trọng tâm từ chân này sang chân kia | 6 giây, lặp |
| MOT-002 | Đi thong thả | Dạo phố, đi về nhà. Tùy chọn speed, stop | đi |
| MOT-003 | Chạy tới | Chạy ra đón, chạy theo xin lỗi, đuổi kịp chuyến tàu | đi |
| MOT-004 | Rón rén | Lén tới gần để tạo bất ngờ, trốn khi đang bị giận | đi |
| MOT-005 | Dừng lại ngoái nhìn | Lưu luyến lúc chia tay; đang giận mà vẫn ngoái xem người kia có theo không | 3.4 giây |
| MOT-006 | Ngồi xuống ghế | Ngồi xuống ghế băng hoặc ghế quán (mặt ghế 205 px, đổi bằng kênh seat) | 2 giây |
| MOT-007 | Đứng lên khỏi ghế | Đứng dậy khi người kia tới, hoặc bỏ đi vì dỗi | 1.6 giây |
| MOT-008 | Ngồi đung đưa chân | Ngồi ghế cao, thành cầu, lan can; tâm trạng vui hoặc hồi hộp chờ | 1.5 giây, lặp |
| MOT-009 | Vẫy tay chào | Chào từ xa, tạm biệt ở ga | 2.4 giây |
| MOT-010 | Ngại ngùng gãi đầu | Được khen, lỡ nói thích người ta; mũi chân di di dưới đất | 3 giây |
| MOT-011 | Che miệng cười | Cười duyên khi bị trêu | 2.6 giây |
| MOT-012 | Khoanh tay quay mặt đi | Dỗi: hất mặt đi, nhịp mũi chân, thỉnh thoảng liếc xem người kia có dỗ không | 3.6 giây |
| MOT-013 | Giậm chân bực bội | Ấm ức vì bị trêu hoặc bị cho leo cây; hài | 2.4 giây |
| MOT-014 | Thở dài rũ vai | Tin nhắn không hồi âm; hết giận mà chưa biết mở lời | 3.2 giây |
| MOT-015 | Ôm gối ngồi buồn | Ngồi bệt co gối ở góc phòng, sân thượng, bờ hồ | 4.4 giây, lặp |
| MOT-016 | Lau nước mắt | Khóc xong tự lau, nấc hai nhịp rồi lấy lại bình tĩnh | 3.4 giây |
| MOT-017 | Đứng nhắn tin | Gõ tin nhắn, ngẩng lên mơ màng nghĩ câu trả lời rồi gõ tiếp | 4.8 giây, lặp |
| MOT-018 | Vừa đi vừa nghe điện thoại | Gọi điện đêm khuya, đi qua đi lại trong phòng | đi |
| MOT-019 | Giơ máy gọi video | Gọi video, vẫy vào màn hình; cặp với CAM-012 chia đôi khung hình | 4 giây, lặp |
| MOT-020 | Ngước nhìn trời | Nhớ người ở xa, ngắm sao, ngắm pháo hoa | 5 giây |
| MOT-021 | Nhảy cẫng lên mừng | Người ấy đồng ý hẹn, được tha lỗi, vé máy bay đã đặt | 2.4 giây |
| MOT-022 | Giấu quà sau lưng rồi chìa ra | Tặng quà: đổi đạo cụ bằng tùy chọn prop (PRP-001, 002, 006, 010, 013) | 3.6 giây |
| MOT-023 | Ngồi viết thư | Viết thư tay ở bàn (PRP-020 hoặc bàn học); dừng bút nghĩ ngợi | 4 giây, lặp |
| MOT-024 | Nhấp ngụm cà phê | Thổi, nhấp một ngụm rồi khoan khoái; dùng khi đứng, thêm base SIT để ngồi | 4 giây, lặp |
| MOT-025 | Bung ô | Trời đổ mưa, bật ô đón người yêu | 2.4 giây |
| MOT-026 | Nhón chân gọi với theo | Gọi người yêu giữa đám đông, đuổi theo chuyến xe | 2.8 giây |
| MOT-027 | Gục xuống bàn ngủ quên | Chờ tin nhắn đến ngủ quên trên bàn; ghép với PRP-012 để người kia khoác áo cho | 4 giây, lặp |
| MOT-028 | Nắm tay đi dạo | Đi dạo phố, công viên; người đi trước ngoái lại cười | đôi |
| MOT-029 | Chạm tay ngập ngừng rồi nắm | Lần đầu nắm tay: chạm, rụt lại, rồi nắm | đôi |
| MOT-030 | Ôm chầm lấy nhau | Gặp lại sau yêu xa, làm lành | đôi |
| MOT-031 | Ôm từ phía sau | Bất ngờ ôm từ sau trong bếp, ban công, bờ biển | đôi |
| MOT-032 | Ngồi tựa vai | Ghế công viên, bến xe, hiên nhà; ghế băng PRP-019 đặt đúng tâm hai người | đôi |
| MOT-033 | Xoa đầu | An ủi, khen ngoan; người thấp hơn rụt cổ thích thú | đôi |
| MOT-034 | Đút kem cho nhau | Hẹn hò, làm hòa bằng đồ ăn; đổi prop sang PRP-008 hoặc PRP-016 được | đôi |
| MOT-035 | Hôn lên trán | Tạm biệt, chúc ngủ ngon, xin lỗi xong | đôi |
| MOT-036 | Móc ngoéo hứa | Hứa không để người kia đợi nữa; kết màn làm lành | đôi |
| MOT-037 | Chọc má làm lành | Dỗ người đang dỗi: chọc má ba cái là phì cười | đôi |
| MOT-038 | Kéo tay áo năn nỉ | Xin lỗi bằng cách đung đưa tay áo; người dỗi mềm lòng dần | đôi |
| MOT-039 | Che chung một chiếc ô | Trú mưa chung ô; ô nghiêng dần về phía người kia | đôi |
| MOT-040 | Khiêu vũ xoay một vòng | Ngày kỷ niệm, sân thượng, phòng khách; hợp nhạc valse MUS | đôi |

## Biểu cảm (24)

| ID | Tên | Dùng khi | Ghi chú |
|---|---|---|---|
| EXP-001 | Bình yên | Trạng thái nền khi nghe người kia nói, ngồi cạnh nhau | biểu cảm, ấm |
| EXP-002 | Mỉm cười dịu dàng | Nhìn người thương lúc người kia không để ý | biểu cảm, ấm |
| EXP-003 | Cười rạng rỡ | Gặp lại, nhận quà, tin vui | biểu cảm, vui |
| EXP-004 | Cười khúc khích | Bị chọc cười, nén cười | biểu cảm, vui |
| EXP-005 | Ngại ngùng đỏ mặt | Được khen, chạm tay lần đầu | biểu cảm, yêu |
| EXP-006 | Say đắm | Yêu từ cái nhìn đầu, ngắm người kia | biểu cảm, yêu |
| EXP-007 | Ngóng chờ | Chờ tin nhắn, chờ ở điểm hẹn | biểu cảm, mong |
| EXP-008 | Ngạc nhiên | Bất ngờ gặp, nhận quà không báo trước | biểu cảm, bất ngờ |
| EXP-009 | Bối rối | Không hiểu vì sao người kia giận | biểu cảm, rối |
| EXP-010 | Lo lắng | Đợi mãi không thấy trả lời | biểu cảm, lo |
| EXP-011 | Buồn man mác | Nhớ chuyện cũ, một mình trên đường về | biểu cảm, buồn |
| EXP-012 | Rưng rưng | Sắp khóc, chưa rơi lệ | biểu cảm, buồn |
| EXP-013 | Khóc | Cao trào buồn, chia xa | biểu cảm, buồn |
| EXP-014 | Nén khóc | Cố tỏ ra ổn lúc tiễn người yêu | biểu cảm, buồn |
| EXP-015 | Dỗi phụng phịu | Dỗi yêu, chờ được dỗ; liếc trộm rồi quay đi | biểu cảm, dỗi |
| EXP-016 | Giận thật | Giận vì lỡ hẹn, bị nói dối | biểu cảm, giận |
| EXP-017 | Ghen nhẹ | Liếc sang khi người kia khen ai đó; hài, không kiểm soát | biểu cảm, dỗi |
| EXP-018 | Lạnh nhạt | Im lặng khi còn giận | biểu cảm, giận |
| EXP-019 | Thở dài mệt mỏi | Hết ngày dài, lời xin lỗi chưa gửi | biểu cảm, mệt |
| EXP-020 | Buồn ngủ | Gọi video khuya, ngủ gật trên vai | biểu cảm, mệt |
| EXP-021 | Tinh nghịch nháy mắt | Trêu chọc, giấu quà sau lưng | biểu cảm, vui |
| EXP-022 | Hối lỗi mắt cún | Xin lỗi, năn nỉ | biểu cảm, làm lành |
| EXP-023 | Cười trong nước mắt | Làm lành, gặp lại sau yêu xa | biểu cảm, làm lành |
| EXP-024 | Nhớ nhung mơ màng | Nhìn trời, đọc lại tin nhắn cũ | biểu cảm, nhớ |

## Bối cảnh (20)

| ID | Tên | Dùng khi | Ghi chú |
|---|---|---|---|
| BG-001 | Công viên hoa mùa xuân | Hẹn đầu, đi dạo, tỏ tình ban ngày | ngoài trời, ngày; nền SFX-035, bước chân SFX-003 |
| BG-002 | Quán cà phê góc phố | Hẹn đầu, chờ nhau, giận nhau ở quán, gặp lại | trong nhà, chiều; nền SFX-036, bước chân SFX-001 |
| BG-003 | Phố cổ nắng ban mai | Đi dạo, đón nhau, ăn sáng, chờ xe | ngoài trời, ngày; nền SFX-034, bước chân SFX-002 |
| BG-004 | Phố đèn lồng đêm | Hẹn tối, đi chơi lễ, tỏ tình | ngoài trời, đêm; nền SFX-034, bước chân SFX-002 |
| BG-005 | Phòng Mây ban đêm | Nhớ người yêu, nhắn tin khuya, khóc một mình, gọi video | trong nhà, đêm; nền SFX-038, bước chân SFX-001 |
| BG-006 | Phòng trọ của Đậu | Làm khuya, nhớ người yêu, chờ tin nhắn, viết thư, gọi video | trong nhà, đêm; nền SFX-038, bước chân SFX-001 |
| BG-007 | Bếp sáng chủ nhật | Nấu ăn, chăm người ốm, làm lành bằng bữa sáng, về chung nhà | trong nhà, sáng; nền SFX-035, bước chân SFX-001 |
| BG-008 | Mái hiên phố mưa | Trú mưa, che ô, chia tay hoặc làm lành dưới mưa | ngoài trời, chiều mưa; nền SFX-033, bước chân SFX-002 |
| BG-009 | Bờ hồ hoàng hôn | Dạo hồ, ngồi ghế đá, tâm sự, nhớ nhau | ngoài trời, hoàng hôn; nền SFX-039, bước chân SFX-002 |
| BG-010 | Sân ga tiễn người | Chia tay, đón nhau, yêu xa | ngoài trời, sáng sớm; nền SFX-040, bước chân SFX-002 |
| BG-011 | Sân thượng đêm sao | Tâm sự khuya, yêu xa gọi điện, cầu hôn, kỷ niệm | ngoài trời, đêm; nền SFX-038, bước chân SFX-002 |
| BG-012 | Biển bình minh | Đi biển, bắt đầu lại, hồi tưởng, cầu hôn | ngoài trời, bình minh; nền SFX-037, bước chân SFX-003 |
| BG-013 | Cầu sắt chiều gió | Dạo cầu, khóa tình yêu, chia tay, nhớ nhau | ngoài trời, chiều; nền SFX-039, bước chân SFX-002 |
| BG-014 | Hành lang lớp học | Tình đầu, hồi tưởng tuổi học trò, trao thư, giận nhau giờ ra chơi | trong nhà, chiều; nền SFX-035, bước chân SFX-001 |
| BG-015 | Thư viện yên tĩnh | Gặp gỡ đầu, lén nhìn nhau, học chung, để thư trong sách | trong nhà, chiều; nền SFX-035, bước chân SFX-001 |
| BG-016 | Bến xe buýt cuối ngày | Gặp tình cờ, chờ nhau, giận đứng hai đầu ghế, tiễn về | ngoài trời, chạng vạng; nền SFX-034, bước chân SFX-002 |
| BG-017 | Tiệm hoa nhỏ | Mua hoa xin lỗi, tặng hoa, gặp cô chủ tiệm, ngày kỷ niệm | trong nhà, sáng; nền SFX-034, bước chân SFX-002 |
| BG-018 | Đường lá vàng mùa thu | Hồi tưởng, chia tay, gặp lại người cũ, dạo thu | ngoài trời, chiều thu; nền SFX-039, bước chân SFX-003 |
| BG-019 | Sảnh sân bay | Đi xa, đón về, lỡ chuyến, ôm chầm gặp lại | trong nhà, chiều; nền SFX-040, bước chân SFX-001 |
| BG-020 | Đồi cỏ lau lúc nắng tắt | Tỏ tình, thề hẹn, hồi tưởng, kết phim | ngoài trời, hoàng hôn; nền SFX-039, bước chân SFX-003 |

## Đạo cụ (24)

| ID | Tên | Dùng khi | Ghi chú |
|---|---|---|---|
| PRP-001 | Bó hoa hồng gói giấy | Tặng, giấu sau lưng rồi chìa ra. bloom 0..1 nở dần | cầm tay |
| PRP-002 | Một nhành hồng | Tỏ tình giản dị; wilt 1 là héo vì chờ quá lâu | cầm tay |
| PRP-003 | Ô vàng | Che mưa đôi; open 0..1 bung ô; color đổi màu | cầm tay |
| PRP-004 | Điện thoại | Nhắn tin, gọi video, chờ hồi âm. mode chat|typing|call|love|dark | cầm tay |
| PRP-005 | Thư tay | Thư tình, thư xin lỗi; open 0..1 rút thư khỏi phong bì | cầm tay |
| PRP-006 | Hộp quà thắt nơ | Quà bất ngờ; open 0..1 bật nắp, tim bay ra | cầm tay |
| PRP-007 | Cốc cà phê nóng | Hẹn hò quán, bữa sáng; steam 0..1 | cầm tay |
| PRP-008 | Cốc trà sữa | Hẹn hò học trò; level 0..1 lượng còn lại | cầm tay |
| PRP-009 | Kem ốc quế | Đút kem; bite 1 là đã cắn viên trên | cầm tay |
| PRP-010 | Gấu bông | Ôm thay người yêu lúc nhớ, quà làm lành | cầm tay |
| PRP-011 | Khăn len đỏ | Quàng cho nhau; wrap 0 cầm, 1 quấn cổ | cầm tay |
| PRP-012 | Áo khoác | Khoác cho người lạnh; spread 0 gấp, 1 mở rộng | cầm tay |
| PRP-013 | Hộp nhẫn | Cầu hôn; open 0..1 | cầm tay |
| PRP-014 | Quyển sách | Thư viện, đọc chung; open 0 đóng, 1 mở có lật trang | cầm tay |
| PRP-015 | Bóng bay trái tim | Hẹn hò, sinh nhật; dây và bóng tự đong đưa | cầm tay |
| PRP-016 | Bánh sinh nhật có nến | Sinh nhật, kỷ niệm; lit 1 cháy, 0 đã thổi tắt | đặt trong cảnh |
| PRP-017 | Khung ảnh hai đứa | Hồi tưởng, bàn làm việc của người ở xa | đặt trong cảnh |
| PRP-018 | Vali | Chia tay ở ga, sân bay, ngày trở về | đặt trong cảnh |
| PRP-019 | Ghế băng gỗ | Ngồi cạnh nhau; mặt ngồi 205 px | đặt trong cảnh |
| PRP-020 | Bàn cà phê tròn | Ngồi đối diện; mặt bàn 330 px | đặt trong cảnh |
| PRP-021 | Ghế gỗ lưng tim | Quán, phòng học; mặt ngồi 205 px; face đổi hướng | đặt trong cảnh |
| PRP-022 | Xe đạp giỏ hoa | Đèo nhau, dắt bộ; roll là quãng lăn | đặt trong cảnh |
| PRP-023 | Xe máy tay ga | Đón đưa; roll quãng lăn, lamp đèn | đặt trong cảnh |
| PRP-024 | Hũ sao giấy phát sáng | Quà tự làm, mỗi ngôi sao một ngày nhớ; glow 0..1 | đặt trong cảnh |

## Camera và chuyển cảnh (12)

| ID | Tên | Dùng khi | Ghi chú |
|---|---|---|---|
| CAM-001 | Toàn cảnh thở | Mở cảnh, giới thiệu nơi chốn; máy lơ lửng rất nhẹ nên khung không chết | góc máy |
| CAM-002 | Trung cảnh đôi | Hai người nói chuyện; tự chọn độ phóng để đủ cả hai khuôn mặt | góc máy |
| CAM-003 | Cận mặt đẩy vào | Khoảnh khắc rung động, nước mắt, câu nói quan trọng | góc máy |
| CAM-004 | Tracking theo bước | Đi dạo, chạy theo, nắm tay bước cùng nhau; chừa khoảng trống phía trước mặt | góc máy |
| CAM-005 | Lia nối ánh nhìn | Từ mặt người này sang mặt người kia: phản ứng, lén nhìn, chờ câu trả lời | góc máy |
| CAM-006 | Lùi xa cô đơn | Còn lại một mình, chia tay, nhớ nhau; người nhỏ dần trong khoảng trống | góc máy |
| CAM-007 | Chuyển nét xa gần | Người mờ đi, kỷ niệm phía sau hiện rõ; hoặc ngược lại, từ phong cảnh về người | góc máy |
| CAM-008 | Cầm tay run nhẹ | Cãi nhau, chạy tới, hồi hộp; khung sống và gấp hơn | góc máy |
| CAM-009 | Giật cận hài | Phản ứng sốc, giận dỗi buồn cười; ba nấc zoom gắt vào mặt | góc máy |
| CAM-010 | Khép mở hình tim | Kết cảnh ngọt hoặc nối hai cảnh; giữa chuyển cảnh màn hình kín màu nên giấu được chỗ cắt | chuyển cảnh |
| CAM-011 | Lóe sáng hồi tưởng | Vào hoặc ra khỏi ký ức; đỉnh sáng che chỗ cắt, sau đó khung còn ám vàng rồi trả màu | chuyển cảnh |
| CAM-012 | Chia đôi màn hình yêu xa | Hai người hai nơi, gọi điện hoặc nhớ nhau cùng lúc. opt: other=Scene thứ hai, who/who2=chủ thể mỗi ô | chia màn hình |

## Giọng nói (6)

| ID | Tên | Dùng khi | Ghi chú |
|---|---|---|---|
| VOX-001 | Đậu | Giọng chính của Đậu (CHR-001): trai trẻ hiền, ấm, hơi vụng | nam, miền Bắc |
| VOX-002 | Mây | Giọng chính của Mây (CHR-002): lém lỉnh, trong, hay dỗi | nữ, miền Bắc |
| VOX-003 | Khoai | Bạn thân lém lỉnh của Đậu, người yêu miền Nam trong chuyện yêu xa | nam, miền Nam |
| VOX-004 | Na | Cô gái miền Nam ngọt ngào, dịu; người yêu ở xa | nữ, miền Nam |
| VOX-005 | Người Kể Chuyện | Lời dẫn trầm, chậm, tâm tình đêm khuya; cũng dùng cho nhân vật chững chạc | nam, miền Bắc |
| VOX-006 | Chị Thơ | Lời dẫn nữ dịu dàng, đọc thư, tâm sự; cũng dùng cho người chị, người mẹ trẻ | nữ, miền Bắc |

## Nhạc nền (30)

| ID | Tên | Dùng khi | Ghi chú |
|---|---|---|---|
| MUS-001 | Nắng Trên Vai | Hai người ngồi cạnh nhau ngoài trời, cảnh mở đầu yên bình | ngọt ngào; Sol trưởng, 82 nhịp/phút, 4/4; bè: hát: flute, đệm: guitar, trầm: bass, nền: strings |
| MUS-002 | Kẹo Bông | Chạm mắt lần đầu, quà nhỏ, những khoảnh khắc đáng yêu | ngọt ngào; Đô trưởng, 112 nhịp/phút, 3/4; bè: hát: musicbox, đệm: pizz, nền: strings, đối: celesta |
| MUS-003 | Góc Quán Quen | Hẹn hò quán cà phê, trò chuyện nhẹ | ngọt ngào; Fa trưởng, 74 nhịp/phút, 4/4; bè: hát: jazzgtr, đệm: epiano, trầm: fbass, trống: kit_phong, bụi: bui |
| MUS-004 | Thư Tay Màu Hồng | Viết thư, đọc thư, lời tỏ tình chậm rãi | ngọt ngào; Rê trưởng, 70 nhịp/phút, 4/4; bè: hát: piano, đệm: piano, đối: cello |
| MUS-005 | Dưới Giàn Hoa Giấy | Dạo phố, hẹn hò buổi chiều, không khí dịu và duyên | ngọt ngào; La trưởng, 122 nhịp/phút, 4/4; bè: hát: clarinet, đệm: guitar, trầm: bass, trống: kit_choi, nền: vibes |
| MUS-006 | Ly Kem Hai Thìa | Đút kem, chọc má, trêu nhau vui vẻ | ngọt ngào; Fa trưởng, 96 nhịp/phút, 4/4; bè: hát: whistle, đệm: guitar, trầm: bass, đối: glock, trống: kit_phong |
| MUS-007 | Cửa Sổ Mưa | Một mình bên cửa sổ, trời mưa, nhớ người ở xa | nhớ nhung; Mi thứ, 66 nhịp/phút, 4/4; bè: hát: piano, đệm: piano, đối: cello, nền: nen |
| MUS-008 | Tin Nhắn Lúc Nửa Đêm | Nằm nhắn tin, chờ hồi âm, đèn phòng tối | nhớ nhung; La thứ, 70 nhịp/phút, 4/4; bè: hát: vibes, đệm: epiano, trầm: fbass, trống: kit_phong, bụi: bui |
| MUS-009 | Sân Ga Chiều | Tiễn nhau ở ga, sân bay, nhìn theo tàu | nhớ nhung; Rê thứ, 88 nhịp/phút, 3/4; bè: hát: cello, đệm: harp, nền: strings |
| MUS-010 | Hai Múi Giờ | Gọi video đường dài, chia đôi màn hình, hai nơi cách xa | nhớ nhung; Si thứ, 78 nhịp/phút, 4/4; bè: hát: vibes, đệm: celesta, trầm: fbass, nền: warm, trống: kit_phong |
| MUS-011 | Bến Gió | Nhớ quê, nhớ người cũ, cảnh sông nước, đồi gió | nhớ nhung; Rê ngũ cung, 62 nhịp/phút, 4/4; bè: hát: tieu, đệm: koto, nền: hoi, đối: cam |
| MUS-012 | Xe Đạp Đôi | Đi chơi, đạp xe, chạy nhảy ngoài trời | vui; Rê trưởng, 128 nhịp/phút, 4/4; bè: hát: glock, hai: whistle, đệm: steel, trầm: bass, trống: kit_phong |
| MUS-013 | Chợ Đêm Rộn Ràng | Đi chợ đêm, ăn vặt, phố lồng đèn | vui; La trưởng, 104 nhịp/phút, 4/4; bè: hát: marimba, đệm: epiano, gảy: jazzgtr, trầm: fbass, trống: kit |
| MUS-014 | Công Viên Thứ Bảy | Cuối tuần thong thả, dắt nhau đi dạo, chụp ảnh | vui; Fa trưởng, 136 nhịp/phút, 4/4; bè: hát: accordion, đệm: piano, trầm: bass, trống: kit_choi |
| MUS-015 | Nhảy Dưới Mưa | Cảnh phấn khích, nhảy cẫng, chạy tới ôm nhau | vui; Mi trưởng, 112 nhịp/phút, 4/4; bè: hát: calliope, đệm: piano, lấp: celesta, trầm: fbass, nền: warm, trống: kit |
| MUS-016 | Gấu Bông Đi Lạc | Tình huống dở khóc dở cười, dỗi yêu, rón rén | vui; Đô trưởng, 106 nhịp/phút, 4/4; bè: hát: bassoon, đệm: pizz, trầm: pizz, đối: marimba, trống: kit_choi |
| MUS-017 | Ghế Trống | Ngồi một mình, chỗ bên cạnh không còn ai | buồn; Đô thứ, 58 nhịp/phút, 4/4; bè: hát: piano, đệm: piano |
| MUS-018 | Tin Chưa Đọc | Chờ mãi không trả lời, nước mắt rơi | buồn; Fa thăng thứ, 64 nhịp/phút, 4/4; bè: hát: violin, đệm: harp, nền: strings, trầm: cello |
| MUS-019 | Khoảng Lặng | Hai người im lặng sau cãi vã, không ai mở lời | buồn; Sol thứ, 56 nhịp/phút, 4/4; bè: hát: piano, nền: nen, đối: cello, hơi: hoi |
| MUS-020 | Mình Dừng Ở Đây | Chia tay, quay lưng đi hai ngả | buồn; Fa thứ, 72 nhịp/phút, 4/4; bè: hát: oboe, đệm: piano, trầm: fbass, nền: strings, trống: kit_phong |
| MUS-021 | Mưa Không Ô | Đi bộ dưới mưa một mình, hối hận | buồn; Đô thăng thứ, 62 nhịp/phút, 4/4; bè: hát: steel, đệm: steel, trầm: fbass, nền: cello, trống: kit_phong, bụi: bui |
| MUS-022 | Ảnh Cũ Ngả Màu | Lật ảnh cũ, chuyển vào hồi tưởng | hồi tưởng; La giáng trưởng, 82 nhịp/phút, 3/4; bè: hát: musicbox, đệm: piano, nền: choir, bụi: bui |
| MUS-023 | Mùa Hè Năm Ấy | Nhớ lại những ngày vui đã qua | hồi tưởng; Đô trưởng, 90 nhịp/phút, 4/4; bè: hát: harmonica, đệm: steel, trầm: bass, nền: strings |
| MUS-024 | Cuộn Băng Cát-xét | Hồi ức mờ nhòe, phim tua lại, giấc mơ | hồi tưởng; Si giáng trưởng, 76 nhịp/phút, 4/4; bè: hát: epiano, đệm: vibes, trầm: fbass, nền: warm, dây: choir, bụi: bui |
| MUS-025 | Lời Ru Trong Phố | Ký ức tuổi thơ, chuyện kể của người lớn, làng cũ | hồi tưởng; Fa ngũ cung, 60 nhịp/phút, 4/4; bè: hát: bau, đệm: koto, đối: tieu |
| MUS-026 | Xin Lỗi Nhé | Lời xin lỗi, bắt đầu ngập ngừng rồi mở lòng | làm lành; Mi giáng trưởng, 74 nhịp/phút, 4/4; bè: hát: piano, đệm: piano, nền: strings, đối: horn |
| MUS-027 | Nắm Tay Về Nhà | Làm lành rồi cùng đi về, bước chậm bên nhau | làm lành; La trưởng, 88 nhịp/phút, 4/4; bè: hát: violin, đệm: steel, trầm: bass, nền: cello, trống: kit_choi |
| MUS-028 | Cốc Cacao Nóng | Pha đồ uống làm hòa, ngồi cạnh nhau trong bếp | làm lành; Rê giáng trưởng, 80 nhịp/phút, 4/4; bè: hát: guitar, đệm: epiano, trầm: fbass, trống: kit_phong, nền: warm, bụi: bui |
| MUS-029 | Cầu Vồng Sau Mưa | Cao trào hạnh phúc, ôm nhau, kết phim | làm lành; Fa trưởng, 94 nhịp/phút, 4/4; bè: hát: strings, đệm: strings, trầm: contra, nền: horn, lấp: glock, trống: kit_nhac |
| MUS-030 | Điệu Valse Cho Hai Người | Khiêu vũ cùng nhau, cảnh cưới, kết đẹp | làm lành; Sol trưởng, 138 nhịp/phút, 3/4; bè: hát: strings, đệm: piano, trầm: pizz, đối: clarinet, trống: kit_choi |

## Hiệu ứng và âm nền (40)

| ID | Tên | Dùng khi | Ghi chú |
|---|---|---|---|
| SFX-001 | Bước chân trong nhà | Mỗi lần bàn chân chạm sàn gỗ, sàn gạch trong nhà | va chạm ở 0.002s |
| SFX-002 | Bước chân vỉa hè | Bước trên vỉa hè, đường phố, sân ga | va chạm ở 0.002s |
| SFX-003 | Bước chân trên cỏ và lá | Bước trong công viên, đồi cỏ, bãi cát | va chạm ở 0.1s |
| SFX-004 | Bước chạy | Chạy tới, chạy theo; phát mỗi lần chân chạm đất | va chạm ở 0.008s |
| SFX-005 | Vải sột soạt | Giơ tay, khoanh tay, xoay người, kéo tay áo | va chạm ở 0.12s |
| SFX-006 | Ôm chầm | Khoảnh khắc hai người áp vào nhau | va chạm ở 0.12s |
| SFX-007 | Nụ hôn nhẹ | Hôn trán, hôn má; mốc đúng lúc môi rời ra | va chạm ở 0.107s |
| SFX-008 | Nhịp tim | Hồi hộp, chạm tay lần đầu; mỗi lần gọi là một nhịp thình thịch | va chạm ở 0.02s |
| SFX-009 | Chuông tin nhắn | Có tin nhắn mới từ người thương | va chạm ở 0.004s |
| SFX-010 | Gõ phím điện thoại | Nhắn tin; một lần gọi là một cụm tám phím | va chạm ở 0.004s |
| SFX-011 | Chuông gọi video | Chuông đổ khi gọi video; một câu 2,4 giây, gọi lại để đổ tiếp | va chạm ở 0.004s |
| SFX-012 | Cúp máy tút tút | Đầu dây bên kia tắt máy | va chạm ở 0.012s |
| SFX-013 | Mở thư giấy | Mở phong bì, giở lá thư | va chạm ở 0.14s |
| SFX-014 | Bút viết trên giấy | Viết thư tay, ghi nhật ký; một dòng chữ ngắn | va chạm ở 0.05s |
| SFX-015 | Mở hộp quà | Rút nơ rồi nhấc nắp hộp | va chạm ở 0.503s |
| SFX-016 | Bung ô | Ô bật mở | va chạm ở 0.303s |
| SFX-017 | Đặt cốc xuống | Đặt tách lên đĩa, lên bàn | va chạm ở 0.004s |
| SFX-018 | Nhấp cà phê | Nhấp một ngụm rồi khẽ thở ra | va chạm ở 0.45s |
| SFX-019 | Khuấy thìa | Khuấy cà phê; một lần gọi chừng chín vòng | va chạm ở 0.03s |
| SFX-020 | Chuông cửa quán | Có người đẩy cửa bước vào quán | va chạm ở 0.004s |
| SFX-021 | Giậm chân | Giận dỗi giậm chân xuống sàn | va chạm ở 0.003s |
| SFX-022 | Hứ, xì khói | Hờn dỗi quay mặt, khói phụt ra hai bên đầu | va chạm ở 0.05s |
| SFX-023 | Chọc má | Ngón tay chạm má, móc ngoéo, cử chỉ nghịch ngợm | va chạm ở 0.004s |
| SFX-024 | Lấp lánh | Khoảnh khắc rung động, mắt long lanh | va chạm ở 0.01s |
| SFX-025 | Tim nổi | Một trái tim bật lên cạnh đầu nhân vật | va chạm ở 0.005s |
| SFX-026 | Vút chuyển cảnh | Lia nhanh, chuyển cảnh; mốc đúng lúc vút qua | va chạm ở 0.27s |
| SFX-027 | Đảo chiều hồi tưởng | Dẫn vào hồi tưởng; dâng lên rồi vỡ ở mốc, khớp đỉnh sáng của CAM-011 | va chạm ở 1.2s |
| SFX-028 | Nhún nhảy lên | Rời đất khi nhảy cẫng, bật dậy | va chạm ở 0.03s |
| SFX-029 | Thổi nến | Thổi nến sinh nhật | va chạm ở 0.1s |
| SFX-030 | Pháo hoa xa | Pháo hoa nổ ở xa; mốc đúng lúc bung | va chạm ở 0.92s |
| SFX-031 | Xe máy đi qua | Xe máy chạy ngang đường phố | va chạm ở 1.9s |
| SFX-032 | Chuông xe đạp | Kính coong, hẹn hò đạp xe | va chạm ở 0.004s |
| SFX-033 | Mưa rơi | Cảnh mưa, che chung ô, chờ dưới mái hiên | âm nền lặp |
| SFX-034 | Phố đêm | Ban công, phố lồng đèn, bến xe buýt lúc khuya | âm nền lặp |
| SFX-035 | Công viên sáng | Công viên, đồi cỏ, hồ nước ban ngày | âm nền lặp |
| SFX-036 | Quán cà phê | Trong quán: tiếng nói chuyện lẫn vào nhau, cốc tách | âm nền lặp |
| SFX-037 | Sóng biển | Bãi biển hoàng hôn | âm nền lặp |
| SFX-038 | Dế đêm | Sân thượng, đồi sao, công viên khuya | âm nền lặp |
| SFX-039 | Gió qua lá | Đồi lau, hàng cây, nỗi nhớ | âm nền lặp |
| SFX-040 | Sảnh ga | Nhà ga, sân bay: tiếng vọng rộng, bước chân, loa báo xa | âm nền lặp |
