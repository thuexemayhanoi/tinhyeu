# Luật làm việc trong repo Tình Yêu

Dành cho mọi tác nhân (người hoặc AI). Đọc cùng README.md và docs/ARCHITECTURE.md trước khi sửa.

## Không được làm

- Không force-push, không merge vào `main` khi chủ dự án chưa duyệt, không đăng Facebook/YouTube, không phát sinh chi phí (API trả phí, thuê GPU, mua mẫu).
- Không sửa repo `thuexemayhanoi/stickman-studio`; chỉ được đọc và chuyển phần cần dùng sang đây.
- Không nhân bản giọng người thật. Chỉ dùng giọng dựng sẵn của VieNeu-TTS **v3 Turbo** (Apache-2.0). Sáu giọng v2 (`Binh, Tuyen, Vinh, Doan, Ly, Ngoc`) là CC BY-NC nên bị chặn trong code.
- Không chép giai điệu, hook, bản ghi, nhân vật hay cốt truyện của người khác.
- Không ghi ĐẠT khi chưa đo file thật, không nới ngưỡng để cho qua, không bịa điểm. Muốn đổi cách đo thì ghi lý do và số liệu vào docs/NHAT_KY.md.
- Chưa sản xuất clip hàng loạt khi chưa có lệnh.

## Cách làm

1. Nhánh làm việc: `studio/love-assets-v1`. `git fetch` trước khi bắt đầu; người khác đã đẩy thì merge, không ghi đè.
2. Thêm hoặc sửa tài sản: sửa file trong `assets/<nhóm>/`, rồi
   `python -m pipeline.cli preview ID` → (âm thanh) `python pipeline/listen.py MUS ID` bằng venv QA → `python -m pipeline.cli qa ID` → xem preview → `python -m pipeline.cli review file.txt` → commit cả nguồn, metadata, preview, qa/.
3. Điểm cuối = min(điểm máy, điểm xem). Điểm máy = phép đo **thấp nhất**, không lấy trung bình. Đạt khi ≥ 7,5. Lời chấm gắn với đúng file preview; preview đổi thì phải xem lại.
4. Sửa file trong `engine/` làm khóa phiên bản của tài sản cùng loại (hình hoặc tiếng) hết hiệu lực: chạy lại `pipeline.cli qa` toàn bộ.
5. Lô 10–20 tài sản: QA, sửa, commit, push, ghi một đoạn vào docs/NHAT_KY.md.
6. Trước khi push: `python -m pytest -q`.

## Âm thanh và luật

- Phim phát hành có giọng AI phải gắn nhãn (Luật Trí tuệ nhân tạo 134/2025/QH15). `engine/film.py` tự ghi nhãn vào metadata MP4 và 3 giây đầu khung hình; mô tả bài đăng cũng phải ghi.
- Mục tiêu MP4 cuối: −14 đến −16 LUFS, đỉnh thật ≤ −1 dBTP, đo sau khi mã hóa AAC.
- Máy nghe (whisper, CLAP, Audiobox) không thay cho tai người. Cột `nghe_thuc_te` chỉ đổi khi có người nghe thật.
