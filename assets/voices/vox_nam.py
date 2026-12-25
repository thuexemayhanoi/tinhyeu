"""Ba giọng nam."""
from .kit import vox

vox('VOX-001', 'Đậu', 'nam', 'miền Bắc', 'Giọng chính của Đậu (CHR-001): trai trẻ hiền, ấm, hơi vụng', voice='Quốc Tuấn', speed=.98, breath=.03, eq=[('low', 180, 1., .7), ('high', 7000, .8, .7)], tags=('trẻ', 'ấm'),
    lines=[('thường', 'Em ăn sáng chưa, anh mua bánh mì cho em này.'), ('ngọt', 'Anh nhớ em, nhớ nhiều lắm luôn ấy.'), ('khẽ', 'Cho anh nắm tay em một chút nhé.'), ('vui', 'Trời ơi, em nhận lời đi chơi với anh thật à!'),
           ('buồn', 'Anh xin lỗi, anh không nên để em phải chờ.'), ('giận', 'Sao em không nói với anh ngay từ đầu?'), ('gọi', 'Mây ơi, chờ anh với!')])

vox('VOX-003', 'Khoai', 'nam', 'miền Nam', 'Bạn thân lém lỉnh của Đậu, người yêu miền Nam trong chuyện yêu xa', voice='Thái Sơn', speed=1.03, pitch=.4, eq=[('peak', 2800, 1.2, .9)], tags=('tươi', 'vui tính'),
    lines=[('thường', 'Chiều nay em rảnh không, anh qua chở em đi uống cà phê nha.'), ('ngọt', 'Anh thương em nhất trên đời luôn đó.'), ('vui', 'Trời đất ơi, hôm nay em xinh quá trời!'), ('khẽ', 'Em ngủ ngon nha, mơ thấy anh nghe chưa.'),
           ('buồn', 'Mình xa nhau lâu quá rồi, anh nhớ em ghê.'), ('dỗi', 'Thôi, em đi với người ta đi, anh không thèm.'), ('gọi', 'Em ơi, đợi anh chút xíu!')])

vox('VOX-005', 'Người Kể Chuyện', 'nam', 'miền Bắc', 'Lời dẫn trầm, chậm, tâm tình đêm khuya; cũng dùng cho nhân vật chững chạc', voice='Phạm Tuyên', speed=.94, breath=.05, eq=[('low', 140, 1.5, .7), ('high', 6000, .8, .7)], tags=('trầm', 'kể chuyện'),
    lines=[('thường', 'Có những người, chỉ cần ngồi cạnh thôi là đã thấy bình yên.'), ('ngọt', 'Yêu xa, là thương một người qua màn hình bé xíu.'), ('khẽ', 'Đêm ấy, thành phố ngủ rồi, còn hai đứa vẫn thức.'), ('buồn', 'Rồi một ngày, họ không còn nhắn tin cho nhau nữa.'),
           ('vui', 'Và cậu ấy đã chạy, chạy thật nhanh về phía cô.'), ('giận', 'Không ai chịu nhường ai một lời nào cả.'), ('thở dài', 'Giá như ngày đó, họ chịu nói thật với nhau.')])
