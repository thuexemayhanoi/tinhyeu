## Nhật ký lô

- **Lô 1–5 (90 tài sản: CHR 2, EXP 24, PRP 24, MOT 40)**: QA máy lần đầu chỉ có 63/90 đạt. Lỗi thật tìm được và đã sửa: khớp tay nhảy một khung khi đổi đích IK (18 động tác), chân trụ trượt khi hông không hạ đủ, tay với chưa tới người kia (8 động tác đôi), mặt Đậu bị tóc Mây che khi đứng cùng chiều (028, 031, 037, 038).
- **Lô 6 (20 bối cảnh BG)**: đo lần đầu 16/20 đạt. Bốn nền (005, 011, 012, 016) hở vệt đen giữa hai lớp khi máy quay vào cận; sửa tận gốc ở `engine/stage.py` (`_bleed` kéo chân lớp xa xuống đáy). Sáu phòng có cửa sổ được khoét thủng tường thật để cảnh ngoài trời trôi riêng khi lia. Sau sửa 20/20 đạt, vẽ nền mỗi khung 1080×1920 dưới ngưỡng 140 ms.
- **Lô 7 (12 camera và chuyển cảnh CAM)**: đo lần đầu 10/12 đạt. CAM-005 lia giật (12,9 px/khung²) nên kéo dài nhịp lia; CAM-008 vẽ chậm (602 ms/khung) nên thêm mức mờ vẽ sẵn. Tám bối cảnh không chữ được nối gương ở mép để máy bám theo người đi dạo dài. Sau sửa 12/12 đạt.
