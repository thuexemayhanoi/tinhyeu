<!-- Tự sinh bởi `python -m pipeline.cli qa`; đừng sửa tay phần bảng. -->
# Tiến độ và checkpoint

**162/198 tài sản đạt cổng QA ≥ 7,5** · 162 tài sản đã có trong engine · cập nhật 2026-12-25

| Nhóm | Cần | Đã dựng | Đạt | Chưa đạt | Chờ xem | Điểm cuối thấp nhất | Trung vị |
|---|---|---|---|---|---|---|---|
| CHR characters | 2 | 2 | 2 | 0 | 0 | 8.62 | 8.62 |
| MOT motions | 40 | 40 | 40 | 0 | 0 | 7.66 | 8.12 |
| EXP expressions | 24 | 24 | 24 | 0 | 0 | 7.95 | 8.38 |
| BG backgrounds | 20 | 20 | 20 | 0 | 0 | 7.5 | 8.15 |
| PRP props | 24 | 24 | 24 | 0 | 0 | 7.97 | 8.5 |
| CAM camera | 12 | 12 | 12 | 0 | 0 | 7.59 | 8.38 |
| VOX voices | 6 | 0 | 0 | 0 | 0 | – | – |
| MUS music | 30 | 0 | 0 | 0 | 0 | – | – |
| SFX sfx | 40 | 40 | 40 | 0 | 0 | 7.5 | 8.38 |

Bằng chứng: số đo ở `qa/machine.json`, lời chấm từng tiêu chí ở `qa/review.json`, bảng tổng ở `qa/ASSET_QA.csv`, preview thật ở `previews/`.

## Nhật ký lô

- **Lô 1–5 (90 tài sản: CHR 2, EXP 24, PRP 24, MOT 40)**: QA máy lần đầu chỉ có 63/90 đạt. Lỗi thật tìm được và đã sửa: khớp tay nhảy một khung khi đổi đích IK (18 động tác), chân trụ trượt khi hông không hạ đủ, tay với chưa tới người kia (8 động tác đôi), mặt Đậu bị tóc Mây che khi đứng cùng chiều (028, 031, 037, 038).
- **Lô 6 (20 bối cảnh BG)**: đo lần đầu 16/20 đạt. Bốn nền (005, 011, 012, 016) hở vệt đen giữa hai lớp khi máy quay vào cận; sửa tận gốc ở `engine/stage.py` (`_bleed` kéo chân lớp xa xuống đáy). Sáu phòng có cửa sổ được khoét thủng tường thật để cảnh ngoài trời trôi riêng khi lia. Sau sửa 20/20 đạt, vẽ nền mỗi khung 1080×1920 dưới ngưỡng 140 ms.
- **Lô 7 (12 camera và chuyển cảnh CAM)**: đo lần đầu 10/12 đạt. CAM-005 lia giật (12,9 px/khung²) nên kéo dài nhịp lia; CAM-008 vẽ chậm (602 ms/khung) nên thêm mức mờ vẽ sẵn. Tám bối cảnh không chữ được nối gương ở mép để máy bám theo người đi dạo dài. Sau sửa 12/12 đạt.
