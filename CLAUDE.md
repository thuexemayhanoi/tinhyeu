# CLAUDE.md

Theo **AGENTS.md** (luật chung) và docs/ARCHITECTURE.md (kiến trúc, cài đặt). Checkpoint ở docs/PROGRESS.md, chi tiết từng lô ở docs/NHAT_KY.md.

- Trả lời chủ dự án bằng tiếng Việt, ngắn, dẫn số đo thật.
- Bắt đầu phiên: `git fetch`, đọc docs/PROGRESS.md, `python -m pipeline.cli check | grep THIẾU`, rồi làm tiếp mục còn thiếu; không dựng lại tài sản đã đạt.
- Lệnh chậm: chia theo nhóm (`qa MOT`, `qa BG`...) để mỗi lệnh dưới một phút; không chạy đồng thời nhiều việc nặng hơn số nhân CPU.
- Không ghi tên hay mã model AI vào code, commit hay tài liệu.
- Mô hình ngôn ngữ không nghe được âm thanh: ghi đúng "chờ nghe", không tự nhận đã nghe.
