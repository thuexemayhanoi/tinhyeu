"""Ba giọng nữ."""
from .kit import vox

vox('VOX-002', 'Mây', 'nữ', 'miền Bắc', 'Giọng chính của Mây (CHR-002): lém lỉnh, trong, hay dỗi', voice='Trúc Ly', speed=1., pitch=.2, breath=.02, eq=[('high', 7500, 1., .7)], tags=('trẻ', 'trong'),
    lines=[('thường', 'Hôm nay anh đến muộn mười lăm phút rồi đấy nhé.'), ('ngọt', 'Em cũng nhớ anh, ngày nào cũng nhớ.'), ('dỗi', 'Thôi, em không nói chuyện với anh nữa đâu.'), ('vui', 'A, anh mua kem cho em thật à, thích quá đi!'),
           ('khẽ', 'Anh ơi, ngồi lại với em thêm một lúc nữa nhé.'), ('buồn', 'Em chờ tin nhắn của anh cả buổi tối hôm qua.'), ('giận', 'Anh lúc nào cũng bận, bận, bận!')])

vox('VOX-004', 'Na', 'nữ', 'miền Nam', 'Cô gái miền Nam ngọt ngào, dịu; người yêu ở xa', voice='Thục Đoan', speed=.98, breath=.04, eq=[('high', 7000, .8, .7)], tags=('ngọt', 'dịu'),
    lines=[('thường', 'Anh ăn cơm chưa, đừng có bỏ bữa nữa nghe.'), ('ngọt', 'Em thương anh, thương nhiều thiệt là nhiều.'), ('vui', 'Tuần sau anh về rồi hả, em mừng quá trời luôn!'), ('dỗi', 'Anh đi chơi với bạn hoài, có nhớ gì tới em đâu.'),
           ('khẽ', 'Anh ngủ đi, em thức với anh thêm chút nữa thôi.'), ('buồn', 'Ngày nào em cũng ngó điện thoại chờ anh gọi.'), ('gọi', 'Anh ơi, em ở bên này nè!')])

vox('VOX-006', 'Chị Thơ', 'nữ', 'miền Bắc', 'Lời dẫn nữ dịu dàng, đọc thư, tâm sự; cũng dùng cho người chị, người mẹ trẻ', voice='Ngọc Huyền', speed=.93, pitch=-.2, breath=.05, eq=[('low', 200, 1., .7), ('high', 6500, .6, .7)], tags=('dịu', 'kể chuyện'),
    lines=[('thường', 'Gửi anh, người em thương, khi anh đọc lá thư này trời đã sang thu.'), ('ngọt', 'Có một người, chỉ cười thôi cũng làm em quên hết mệt.'), ('khẽ', 'Hai đứa ngồi đó, chẳng nói gì, mà thấy đủ đầy.'),
           ('buồn', 'Cô gập lá thư lại, và không gửi nó đi nữa.'), ('vui', 'Thế rồi, cánh cửa mở ra, và anh đứng ngay đó!'), ('giận', 'Đừng bắt người mình yêu phải đoán mãi như thế.'), ('thở dài', 'Hóa ra, nhớ một người lại mệt đến vậy.')])
