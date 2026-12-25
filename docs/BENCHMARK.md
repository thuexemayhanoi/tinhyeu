# Tốc độ trên CPU

Đo ngày 2026-12-25 trên Intel(R) Xeon(R) Processor @ 2.30GHz, 4 vCPU, 15.7 GiB RAM, không GPU. Hình 1080×1920, 30 khung/giây, x264 `veryfast` CRF 19. Chạy lại: `python -m pipeline.cli bench`.

| Việc | Tiến trình | Giây | Khung/giây | Gấp mấy lần thời lượng | RAM cả máy (GiB) |
|---|---:|---:|---:|---:|---:|
| Hai người, bối cảnh ngoài trời, lia máy (BG-009) | 1 | 11.92 | 7.5 | 3.97 | 1.3 |
| Hai người, bối cảnh ngoài trời, lia máy (BG-009) | 4 | 3.62 | 24.8 | 1.21 | 1.5 |
| Cận mặt, nền xóa mờ (CAM-003) | 1 | 17.57 | 5.1 | 5.86 | 1.5 |
| Cận mặt, nền xóa mờ (CAM-003) | 4 | 5.54 | 16.3 | 1.85 | 1.5 |
| Dựng nhạc 30 giây, 6 bè (MUS-029) | 1 | 4.88 |  | 0.16 |  |
| Tổng hợp một vòng mưa (SFX-033) | 1 | 4.52 |  |  |  |
| Đọc một câu thoại | 1 | 2.04 |  | 0.65 | 1.9 |
| Đọc một câu thoại và nghe kiểm bằng whisper | 1 | 18.26 |  | 5.65 | 3.7 |
