<!-- Tự sinh bởi `python -m pipeline.cli qa`; đừng sửa tay phần bảng. -->
# Tiến độ và checkpoint

**198/198 tài sản đạt cổng QA ≥ 7,5** · 198 tài sản đã có trong engine · cập nhật 2026-12-25

| Nhóm | Cần | Đã dựng | Đạt | Chưa đạt | Chờ xem | Điểm cuối thấp nhất | Trung vị |
|---|---|---|---|---|---|---|---|
| CHR characters | 2 | 2 | 2 | 0 | 0 | 8.62 | 8.62 |
| MOT motions | 40 | 40 | 40 | 0 | 0 | 7.66 | 8.12 |
| EXP expressions | 24 | 24 | 24 | 0 | 0 | 7.95 | 8.38 |
| BG backgrounds | 20 | 20 | 20 | 0 | 0 | 7.5 | 8.15 |
| PRP props | 24 | 24 | 24 | 0 | 0 | 7.97 | 8.5 |
| CAM camera | 12 | 12 | 12 | 0 | 0 | 7.59 | 8.38 |
| VOX voices | 6 | 6 | 6 | 0 | 0 | 7.63 | 8.09 |
| MUS music | 30 | 30 | 30 | 0 | 0 | 7.5 | 8.25 |
| SFX sfx | 40 | 40 | 40 | 0 | 0 | 7.5 | 8.38 |

Bằng chứng: số đo ở `qa/machine.json`, lời chấm từng tiêu chí ở `qa/review.json`, bảng tổng ở `qa/ASSET_QA.csv`, preview thật ở `previews/`.

## Nhật ký lô

- **Lô 1–5 (90 tài sản: CHR 2, EXP 24, PRP 24, MOT 40)**: QA máy lần đầu chỉ có 63/90 đạt. Lỗi thật tìm được và đã sửa: khớp tay nhảy một khung khi đổi đích IK (18 động tác), chân trụ trượt khi hông không hạ đủ, tay với chưa tới người kia (8 động tác đôi), mặt Đậu bị tóc Mây che khi đứng cùng chiều (028, 031, 037, 038).
- **Lô 6 (20 bối cảnh BG)**: đo lần đầu 16/20 đạt. Bốn nền (005, 011, 012, 016) hở vệt đen giữa hai lớp khi máy quay vào cận; sửa tận gốc ở `engine/stage.py` (`_bleed` kéo chân lớp xa xuống đáy). Sáu phòng có cửa sổ được khoét thủng tường thật để cảnh ngoài trời trôi riêng khi lia. Sau sửa 20/20 đạt, vẽ nền mỗi khung 1080×1920 dưới ngưỡng 140 ms.
- **Lô 7 (12 camera và chuyển cảnh CAM)**: đo lần đầu 10/12 đạt. CAM-005 lia giật (12,9 px/khung²) nên kéo dài nhịp lia; CAM-008 vẽ chậm (602 ms/khung) nên thêm mức mờ vẽ sẵn. Tám bối cảnh không chữ được nối gương ở mép để máy bám theo người đi dạo dài. Sau sửa 12/12 đạt.
- **Lô 8 và 9 (40 hiệu ứng và âm nền SFX)**: tổng hợp bằng code, không dùng mẫu thu. Máy nghe độc lập (CLAP) đối chiếu từng file ogg với mô tả của nó: lần đầu 19/40 lọt ba hạng đầu, 14 tiếng phải làm lại (bước chân gỗ, vải, ôm, hôn, hộp quà, ô, nhấp cà phê, khuấy thìa, chuông cửa, hứ, thổi nến, xe máy, phố đêm, gió). Quán và sảnh ga đổi sang lớp người nói đọc bằng TTS. Sau sửa 40/40 qua cổng máy. **Chưa có người nghe.**
- **Lô 10 (30 bản nhạc nền MUS)**: viết bằng nốt, dựng bằng code; mỗi bản có stem theo bè cộng lại khớp bản phối. QA máy lần đầu 14/30 qua cổng. Đã sửa:
  - *Khép câu*: bộ xếp câu được dùng nửa câu mở đầu, nửa câu giữa và nốt cuối ngân dài ngắn khác nhau, nên cả 30 bản kết trọn câu ở mười độ dài từ 12 đến 70 giây, nhịp lệch nhiều nhất 0,24 quãng tám (ngưỡng 0,3).
  - *Mất nốt*: xem bảng bè thấy MUS-015 im tiếng hát từ giây 4 đến giây 8. Mẫu `calliope` gần như câm khi gõ nhẹ, nên thay bằng `square`. Đo lại từng nốt còn thấy đàn bầu tắt giữa chừng khi luyến (MUS-025) và vibraphone nhỏ hẳn ở quãng Sol–Si (MUS-008, 010). Sửa trong engine và **thêm phép đo "nốt giai điệu yếu nhất"** vào QA vì các phép đo cũ chỉ tính trung bình cả bài.
  - *Trùng màu*: bảy bản được đổi dàn nhạc cụ (005, 008, 020, 021, 025, 026, 029). MUS-005 từ bossa nova thành đàn hạc với clarinet, MUS-026 từ piano và dây thành piano với hợp xướng.
  - *Cách đo đã đổi, ghi lại cho minh bạch*: (1) máy nghe CLAP ban đầu dùng một câu mô tả cho mỗi bản; diễn đạt lại cùng ý thì hạng nhảy tới hơn mười bậc, nên chuyển sang trung bình sáu khuôn câu cố định, áp dụng như nhau cho cả 30 bản. Đổi sau khi đã thấy kết quả đầu; ngưỡng hạng 5 giữ nguyên. (2) Kiểm độ dài: tính xếp câu cho năm độ dài và dựng thật một bản 30 giây, thay vì dựng thật hai bản. (3) Audiobox nghe hai đoạn 10 giây mỗi bản.
  - *Hạn chế*: các bản phối lại được chọn bằng cách thử nhiều phương án rồi lấy phương án máy nghe nhận đúng, nên hạng của máy nghe ở những bản này lạc quan hơn tai người có thể thấy. Giai điệu chỉ được so trùng trong nội bộ thư viện, chưa so với kho nhạc bên ngoài. **Chưa có người nghe.**
- **Lô 11 (6 giọng VOX)**: 42 câu mẫu, bảy cảm xúc mỗi giọng, whisper chép lại từng câu; câu tệ nhất lệch 13,6% ký tự (VOX-002, chép thừa một chữ "bận"). Đo cao độ, nhịp nói, độ khác nhau giữa các giọng, khớp khẩu hình. Nhà phát hành VieNeu không công bố nguồn thu của giọng mẫu nên không xác minh được. **Chưa có người nghe.**
- **Lô 12 (chứng minh engine)**: cảnh thử `scenes/THU-001.json` ba cảnh, 17,3 giây, 26 tài sản gọi bằng ID, dựng ở 1080×1920. Đo trên MP4 cuối: 519/519 khung, −15,04 LUFS, đỉnh thật −1,77 dBTP (FFmpeg đo riêng: −15,0 và −1,8), hình và tiếng lệch 0 ms, lời hơn nhạc 13 dB, bốn câu thoại máy chép đúng cả. Bằng chứng ở `qa/evidence/`. Kiểm thử 18/18 đạt, gồm cả giết tiến trình giữa chừng rồi chạy tiếp và chỉ dựng lại cảnh đã đổi. Dựng thử theo ID một tài sản ở mỗi nhóm: 9/9 ra file. Đo lại cả 198 tài sản bằng mã hiện tại: 198/198. Tốc độ ở docs/BENCHMARK.md. Đây là cảnh thử kỹ thuật, không phải clip phát hành.
- **Clip thử TY-003 và sân khấu three.js** (theo lệnh chủ dự án): thêm sân khấu 3D chạy WebGL trên CPU, khung tin nhắn trên màn hình, và clip 15 giây "Tin nhắn gửi nhầm" ở `clips/`. Đo trên MP4 cuối: 450/450 khung, −15,0 LUFS, −1,77 dBTP, lệch 0 ms; năm câu thoại máy chép sai cao nhất 0,125 (câu "Ơ" nghe thành "Ờ"). Đã xem khung hình, chưa nghe. Dựng thử cả 20 bối cảnh trên sân khấu 3D: 20/20 lên hình, không hở mép.
