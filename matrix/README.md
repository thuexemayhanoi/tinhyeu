# Matrix

| File | Nội dung | Ai dùng |
|---|---|---|
| `MASTER_MATRIX.csv` | 10 clip thử TY-001 đến TY-010, có mã tài sản, QA và trạng thái dựng | Pipeline và `tests/test_studio.py` |
| `MATRIX_200.csv` | 200 ý tưởng truyện TR-001 đến TR-200 kèm tiêu đề, hook, câu chốt, hashtag, mô tả | Tác nhân dựng phim, đọc bằng máy |
| `MATRIX_200.xlsx` | Cùng 200 truyện, thêm bảng tổng quan, lịch dịp trong năm và cột theo dõi đăng | Chủ dự án xem trên Excel |
| `LICH_90.csv`, `LICH_90.xlsx` | 90 truyện chọn từ Matrix 200, mỗi ngày 18, 19, 20 giờ từ 26/12/2026 đến 24/1/2027, kèm trạng thái và link | `pipeline/lich.py` ghi, chủ dự án xem |

Số thứ tự trong Excel khớp mã trong CSV: dòng 17 là TR-017. Sửa tiêu đề hoặc cốt truyện thì sửa ở cả hai file.

## Trạng thái

Ba truyện TR-001, TR-043, TR-082 đã dựng ngày 25/12/2026 và chờ chủ dự án duyệt; 197 truyện còn lại là **ý tưởng**. Cột `trang_thai` là chỗ xem mới nhất. Mỗi truyện có tiêu đề A để đăng và tiêu đề B để thay thử.

## Truyện không lời thoại (lô 90 clip)

Chủ dự án đặt hàng 90 clip ngày 25/12/2026. Các truyện này không đi qua `MASTER_MATRIX.csv` mà theo đường ngắn:

1. Viết `truyen/TR-xxx.json` (khuôn ở đầu `pipeline/truyen.py`): khoảng 7 cảnh, chữ trên hình thay giọng đọc, kèm bài đăng 100–150 từ.
2. `python -m pipeline.truyen xem TR-xxx`: kiểm máy (đầu ngoài khung, chữ đè mặt, chữ tràn mép, số từ của bài) và ra một bảng khung hình để xem.
3. `python -m pipeline.truyen dung TR-xxx`: MP4 dưới 10 MB trong `out/truyen/`, số đo trong `truyen/bao_cao/`.
4. `python -m pipeline.lich`: ghi trạng thái vào `LICH_90` và cả hai bản Matrix 200.

MP4 không đưa vào git. Đăng hoặc hẹn giờ chỉ khi chủ dự án đã duyệt clip và bài. Khi đã hẹn, sửa cột `trang_thai` trong `LICH_90.csv` thành `ĐÃ HẸN`, điền `link`, rồi chạy lại bước 4.

## Đưa một truyện có lời thoại vào sản xuất

1. Chủ dự án chọn mã TR.
2. Thêm dòng vào `MASTER_MATRIX.csv` với mã TY kế tiếp, ghi mã TR ở cột `buoc_tiep`, điền mã tài sản có thật.
3. `test_matrix_chi_dung_ma_co_that` đang khóa đúng 10 dòng, nên sửa con số ấy cùng lúc.
4. Viết `scenes/TY-xxx.json` rồi dựng và QA theo AGENTS.md.

## Hai chỗ lệch với đặc tả, chờ chủ dự án quyết

- **Thời lượng.** Lô không lời thoại dài khoảng 30–36 giây, ngắn hơn cột `giay_du_kien`, vì không có giọng đọc thì clip dài dễ loãng. README mục 6 đặt 15–35 giây. 200 truyện này dài 60–180 giây theo yêu cầu 50–290 giây của chủ dự án. Nhạc nền mới được kiểm ở độ dài 12–70 giây.
- **Nhân vật.** Kho tài sản có hai nhân vật trẻ là Đậu và Mây. Cột `do_tuoi_chinh` cho thấy 23 truyện có cặp chính già và 12 truyện trung niên, tức 35 truyện cần thêm hình nhân vật. Các truyện còn lại có thể vẫn cần vai phụ hoặc bối cảnh chưa có.
