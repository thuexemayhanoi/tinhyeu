# TÌNH YÊU — Stickman Love Studio

Phim hoạt hình người que 2D nguyên bản về tình yêu, hẹn hò và cảm xúc đời thường. Xây dựng một phim trường tự động, ưu tiên khán giả Việt Nam và định dạng Facebook Reels / YouTube Shorts. Có thể mở rộng sang tiếng Anh bằng bản địa hóa kịch bản, giọng nói và phụ đề riêng.

> Trạng thái: **đặc tả dự án, chưa có engine hoặc phim mẫu được nghiệm thu trong repo này.** Các con số dưới đây là mục tiêu sản xuất, không phải tài sản hay kết quả QA đã hoàn thành.

## 1. Định vị nội dung

- Hai nhân vật người que nam và nữ nguyên bản, dễ nhận ra bằng dáng người, nét mặt, cách đi và cách phản ứng. Không lấy nhân vật, bảng màu nhận diện, nhạc, câu thoại, video hay cốt truyện của kênh khác.
- Kể chuyện tình cảm qua hành động, biểu cảm và lời thoại ngắn: yêu thầm, hẹn hò, yêu xa, nhớ nhung, chăm sóc, hiểu lầm, giận dỗi, xin lỗi, làm lành, niềm vui đời thường.
- Tình cảm chân thành, có chiều sâu và đôi lúc hài hước; không coi kiểm soát, đeo bám hay ghen tuông cực đoan là tình yêu.
- Mỗi clip có tình huống và kết thúc riêng. Không chỉ thay câu nói, màu sắc hoặc nhạc trên cùng một đoạn hoạt hình.

## 2. Thư viện tài sản V1

| Nhóm | Số lượng mục tiêu | Mã ID | Yêu cầu |
|---|---:|---|---|
| Nhân vật / rig | 2 | CHR | Nam và nữ, xương 2D, nét mặt, khẩu hình |
| Chuyển động cơ thể | 40 | MOT | Đi, ngồi, quay đầu, nhìn nhau, tương tác và cử chỉ |
| Biểu cảm | 24 | EXP | Vui, ngại, lo, buồn, ngạc nhiên, làm lành và các chuyển tiếp tự nhiên |
| Bối cảnh | 20 | BG | Công viên, quán cà phê, phố, nhà, mưa, hoàng hôn, nhà ga… |
| Đạo cụ | 24 | PRP | Hoa, ô, thư, điện thoại, ghế, quà, cốc… |
| Camera / chuyển cảnh | 12 | CAM | Toàn cảnh, trung cảnh, cận mặt, tracking, pan, zoom nhẹ |
| Giọng nói | 6 | VOX | 3 nam, 3 nữ với phong cách và âm sắc khác nhau |
| Nhạc nền gốc | 30 | MUS | Ấm áp, nhớ nhung, vui, hồi tưởng, cao trào, kết nhẹ |
| Hiệu ứng và ambience | 40 | SFX | Mưa, bước chân, gió, đồ vật, không gian quán… |
| **Tổng** | **198** | | |

Mỗi tài sản có ID duy nhất, tệp nguồn, metadata, mô tả sử dụng, giấy phép/nguồn gốc, preview và trạng thái QA. Asset Registry phải phân biệt asset được khai báo, asset thực sự dùng được và asset đã được duyệt.

## 3. Animation engine

Ưu tiên tái sử dụng module phù hợp từ `thuexemayhanoi/stickman-studio` sau khi đọc README, AGENTS, code và giấy phép; không sao chép cả repo hoặc sửa project khác.

- Rig 2D, IK/FK, nội suy keyframe, easing, quán tính, giữ chân và tư thế cân bằng.
- Đầu, mắt, lông mày, miệng, vai, hông chuyển động độc lập; nhìn vào đối tượng đúng lúc, chớp mắt, ngập ngừng và phản ứng khi nghe.
- Đồng bộ khẩu hình với âm vị/đoạn thoại thực; chuyển động báo trước, key pose, thời gian giữ và chuyển tiếp hợp lý.
- Đạo cụ, bối cảnh phân lớp; camera giữ nhân vật trong vùng an toàn dọc, không để phụ đề hoặc logo che mặt.
- Không xuyên người, xuyên đạo cụ, trượt chân, bẻ khớp hoặc chuyển động máy móc.

## 4. Giọng nói, nhạc riêng và âm thanh

- Tiếng Việt tự nhiên, ngọt ngào, gần gũi; phân biệt rõ nam/nữ, lời thoại có cảm xúc thật và khoảng lặng. Không đọc đều hoặc dùng lời kể dài thay cho hành động.
- Dùng TTS offline/CPU có điều khoản sử dụng thương mại được kiểm chứng; không nhân bản giọng người thật nếu chưa được đồng ý. Chọn giọng phù hợp sau khi nghe mẫu, không dùng điểm nhận dạng chữ thay cho đánh giá tai người.
- Nhạc nền là sáng tác nguyên bản của dự án hoặc tài nguyên có quyền sử dụng thương mại xác minh được. Không tải, chép, dựng lại giai điệu/hook/bản ghi của ca khúc đã phát hành; không lệ thuộc kho nhạc Facebook. Ghi tác giả, nguồn, giấy phép, thời lượng, stem và phiên bản.
- Nhạc làm nền cảm xúc, không át lời thoại; tự động giảm nhạc lúc nói; SFX khớp thời điểm hành động. Mục tiêu −14 đến −16 LUFS tích hợp, true peak ≤ −1 dBTP; đo lại MP4 cuối sau mã hóa AAC.
- Mọi công cụ, model và tài nguyên phải đáp ứng ngân sách **0 đồng**. Không gọi API trả phí, mua sample/stock, thuê GPU hoặc giải pháp phát sinh phí.

## 5. Công thức phim ngắn

1. **0–2 giây:** mở ngay bằng một tình huống gây tò mò hoặc biểu cảm dễ hiểu.
2. **Thiết lập:** cho thấy ai đang muốn gì, không giải thích dài.
3. **Nút thắt:** hành động nhỏ, hiểu lầm hoặc lựa chọn khiến cảm xúc thay đổi.
4. **Cú kết:** bất ngờ nhẹ, ấm áp, hài hước hoặc đáng suy ngẫm; khuyến khích người xem gửi cho người thương một cách tự nhiên.

Ví dụ định hướng kịch bản gốc: hai người cùng che mưa nhưng chiếc ô quay sai hướng; món quà tự làm bị hiểu nhầm; một tin nhắn nháp bị gửi sớm; hai người ở xa cùng nhìn bầu trời. Không viết lại clip cụ thể của trang tham khảo.

## 6. Tiêu chuẩn đầu ra

- MP4 H.264/AAC, 1080×1920, 9:16, 30 FPS, 15–35 giây; độ dài linh hoạt theo câu chuyện.
- JPG bìa dọc, SRT UTF-8 đúng lời và timestamp, JSON metadata (tiêu đề tự nhiên, mô tả riêng, 3–5 hashtag có ý nghĩa, ngôn ngữ và tình trạng quyền sử dụng).
- Storyboard, timeline từng câu và động tác, mã tài sản, bản phân cảnh, cache/checkpoint, lệnh render có thể tái lập.
- Tối ưu xem trên iPhone cả khi tắt tiếng. Phụ đề dễ đọc; không có chữ quảng cáo hoặc watermark che nhân vật.

## 7. Master Matrix và kế hoạch sản xuất

Giai đoạn đầu tạo **10 clip thử** với 10 tình huống riêng, phân bố tình cảm ấm áp, hài hước, yêu xa, hiểu lầm và kết có ý nghĩa. Chọn mẫu đa dạng để duyệt chất lượng trước khi tăng số lượng.

`matrix/MASTER_MATRIX.csv` (dự kiến) gồm ID, chủ đề, tiêu đề, hook, kịch bản, nhân vật, bối cảnh, timeline, nhạc/giọng/SFX, QA kỹ thuật, QA trực quan, trạng thái render, đường dẫn MP4, nguồn quyền sử dụng và bước tiếp theo.

Sau khi mẫu được duyệt, thử lịch đăng 2–3 clip/ngày **chỉ khi chủ dự án yêu cầu**; đánh giá theo dữ liệu thực tế cùng tuổi bài: lượt xem, thời gian xem, chia sẻ, lượt theo dõi mới và tỷ lệ xem hết. Không tự động đăng, hẹn giờ, bật kiếm tiền hoặc thay đổi Fanpage. Không mua lượt xem, tương tác giả hay bảo đảm viral.

## 8. QA và nghiệm thu

Chấm độc lập theo thang 10 cho: thiết kế nhân vật, biểu cảm, chuyển động, khẩu hình và giọng, câu chuyện, camera/ánh sáng, nhạc/SFX, nhịp dựng, độ dễ xem điện thoại, tính nguyên bản.

- Mục tiêu trung bình ≥ 8/10, từng mục ≥ 7/10; không có lỗi cắt hình, mất âm, clipping, sai quyền sử dụng hoặc sai lời thoại.
- QA kỹ thuật: FFprobe, giải mã video, kiểm thời lượng/FPS/kích thước, loudness/true peak, SRT không lỗi timestamp.
- QA trực quan và nghe: xem hết MP4 thật, kiểm ở cỡ điện thoại, kể cả tắt tiếng; nghe giọng thực và sự cân bằng nhạc. Điểm máy và điểm người duyệt phải tách riêng.
- Mỗi report gắn phiên bản và SHA-256 MP4. Không tự ghi PASS nếu chưa kiểm, không xem file cũ để chấm bản mới.

## 9. Kiến trúc repo dự kiến

```
tinhyeu/
├── README.md
├── AGENTS.md
├── CLAUDE.md
├── engine/
├── assets/{characters,motions,expressions,backgrounds,props,camera,voices,music,sfx}/
├── storyboards/
├── matrix/MASTER_MATRIX.csv
├── pipeline/
├── scripts/
├── tests/
├── qa/
├── docs/{ARCHITECTURE,ASSET_BIBLE,PROGRESS}.md
└── .github/workflows/
```

Ưu tiên Python, vector 2D, renderer CPU và FFmpeg; benchmark trên 4 vCPU / 15 GB RAM trước khi quyết định cấu hình. CLI hỗ trợ một ID, nhiều ID, QA/checkpoint/resume và bỏ qua bản đã kiểm hợp lệ. Git chỉ lưu code, nguồn tài sản hợp lý, manifest và QA; lưu MP4/caches bên ngoài repo, retention có kiểm soát và có bản sao trước khi hết hạn. Tránh artifact trùng và render lại toàn bộ khi chỉ sửa âm thanh.

## 10. Trình tự triển khai

1. Kiểm kê code hiện có và phần có thể tái sử dụng; tạo nhánh phát triển riêng.
2. Làm rig nam nữ và nhóm tài sản lõi, thử chuyển động/biểu cảm/giọng/nhạc nguyên bản.
3. Tạo Matrix 10 clip, dựng mẫu đầu tiên bằng pipeline CPU, QA thật và sửa lỗi.
4. Hoàn thành 10 mẫu, xuất đủ MP4/JPG/SRT/JSON, ghi bằng chứng.
5. Dừng ở cổng duyệt trước khi sản xuất hàng loạt hoặc xuất bản.

Mỗi bước cập nhật tiến độ và commit nhỏ có thể truy vết. Không force-push, không ghi đè công việc của tác nhân khác, không merge nhánh chưa duyệt. **Tuyệt đối không báo đã hoàn thành số tài sản hay video khi chỉ mới viết đặc tả.**
