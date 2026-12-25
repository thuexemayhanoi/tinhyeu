# Matrix

| File | Nội dung | Ai dùng |
|---|---|---|
| `MASTER_MATRIX.csv` | 10 clip thử TY-001 đến TY-010, có mã tài sản, QA và trạng thái dựng | Pipeline và `tests/test_studio.py` |
| `MATRIX_200.csv` | 200 ý tưởng truyện TR-001 đến TR-200 kèm tiêu đề, hook, câu chốt, hashtag, mô tả | Tác nhân dựng phim, đọc bằng máy |
| `MATRIX_200.xlsx` | Cùng 200 truyện, thêm bảng tổng quan, lịch dịp trong năm và cột theo dõi đăng | Chủ dự án xem trên Excel |

Số thứ tự trong Excel khớp mã trong CSV: dòng 17 là TR-017. Sửa tiêu đề hoặc cốt truyện thì sửa ở cả hai file.

## Trạng thái

Cả 200 truyện mới là **ý tưởng**. Chưa có kịch bản JSON, chưa dựng, chưa QA. Mỗi truyện có tiêu đề A để đăng và tiêu đề B để thay thử.

## Đưa một truyện vào sản xuất

1. Chủ dự án chọn mã TR.
2. Thêm dòng vào `MASTER_MATRIX.csv` với mã TY kế tiếp, ghi mã TR ở cột `buoc_tiep`, điền mã tài sản có thật.
3. `test_matrix_chi_dung_ma_co_that` đang khóa đúng 10 dòng, nên sửa con số ấy cùng lúc.
4. Viết `scenes/TY-xxx.json` rồi dựng và QA theo AGENTS.md.

## Hai chỗ lệch với đặc tả, chờ chủ dự án quyết

- **Thời lượng.** README mục 6 đặt 15–35 giây. 200 truyện này dài 60–180 giây theo yêu cầu 50–290 giây của chủ dự án. Nhạc nền mới được kiểm ở độ dài 12–70 giây.
- **Nhân vật.** Kho tài sản có hai nhân vật trẻ là Đậu và Mây. Cột `do_tuoi_chinh` cho thấy 23 truyện có cặp chính già và 12 truyện trung niên, tức 35 truyện cần thêm hình nhân vật. Các truyện còn lại có thể vẫn cần vai phụ hoặc bối cảnh chưa có.
