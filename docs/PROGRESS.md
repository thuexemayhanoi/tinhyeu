<!-- Tự sinh bởi `python -m pipeline.cli qa`; đừng sửa tay phần bảng. -->
# Tiến độ và checkpoint

**110/198 tài sản đạt cổng QA ≥ 7,5** · 110 tài sản đã có trong engine · cập nhật 2026-12-25

| Nhóm | Cần | Đã dựng | Đạt | Chưa đạt | Chờ xem | Điểm cuối thấp nhất | Trung vị |
|---|---|---|---|---|---|---|---|
| CHR characters | 2 | 2 | 2 | 0 | 0 | 8.62 | 8.62 |
| MOT motions | 40 | 40 | 40 | 0 | 0 | 7.66 | 8.12 |
| EXP expressions | 24 | 24 | 24 | 0 | 0 | 7.95 | 8.38 |
| BG backgrounds | 20 | 20 | 20 | 0 | 0 | 7.5 | 8.15 |
| PRP props | 24 | 24 | 24 | 0 | 0 | 7.97 | 8.5 |
| CAM camera | 12 | 0 | 0 | 0 | 0 | – | – |
| VOX voices | 6 | 0 | 0 | 0 | 0 | – | – |
| MUS music | 30 | 0 | 0 | 0 | 0 | – | – |
| SFX sfx | 40 | 0 | 0 | 0 | 0 | – | – |

Bằng chứng: số đo ở `qa/machine.json`, lời chấm từng tiêu chí ở `qa/review.json`, bảng tổng ở `qa/ASSET_QA.csv`, preview thật ở `previews/`.

## Nhật ký lô

- **Lô 1–5 (90 tài sản: CHR 2, EXP 24, PRP 24, MOT 40)**: QA máy lần đầu chỉ có 63/90 đạt. Lỗi thật tìm được và đã sửa: khớp tay nhảy một khung khi đổi đích IK (18 động tác), chân trụ trượt khi hông không hạ đủ, tay với chưa tới người kia (8 động tác đôi), mặt Đậu bị tóc Mây che khi đứng cùng chiều (028, 031, 037, 038).
