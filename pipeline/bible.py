"""Sinh docs/ASSET_BIBLE.md từ sổ tài sản, để sách luôn khớp với thứ engine dùng thật."""
from engine.registry import GROUPS, ROOT, get, ids

HEAD = '''<!-- Tự sinh bởi `python -m pipeline.cli bible`; sửa phần mở đầu ở pipeline/bible.py, sửa tài sản ở assets/. -->
# Sổ tay tài sản

198 tài sản gọi bằng ID. Preview ở `previews/ID.jpg` (kèm `.mp4` hoặc `.ogg`), điểm ở `qa/ASSET_QA.csv`, thông số ở `metadata/ID.json`.

## Phong cách

- **Đậu** (CHR-001, nam): cao gầy, tóc rối có mầm cây trên đầu, áo hoodie xanh ngọc, giày vàng. Hiền, vụng, hay gãi đầu. Mầm cây vươn khi vui, rũ khi buồn.
- **Mây** (CHR-002, nữ): nhỏ nhắn, tóc bồng màu mận, cài đám mây nhỏ có mặt, váy san hô. Lém lỉnh, hay dỗi, dỗi xong là thương. Đám mây đổi nét theo tâm trạng.
- Mặt to, mắt có mí và lông mày riêng, viền mực đậm nhạt; tay chân mảnh nhưng có khớp thật. Phân biệt hai người bằng dáng, nhịp và cách phản ứng, không chỉ bằng màu.
- Màu nền ấm, ít bão hòa hơn nhân vật để mặt luôn là chỗ sáng nhất.

## Dùng trong kịch bản

- Động tác đôi (nhãn *đôi*): đặt cùng mốc giờ cho cả A và B; engine tự đưa hai người về đúng khoảng cách.
- Động tác tự mang theo biểu cảm, đạo cụ và mốc tiếng động; ghi `moods` hoặc `{"prop": "PRP-009"}` để thay.
- Bối cảnh tự chọn âm nền và tiếng bước chân; ghi `amb` để thay hoặc `null` để tắt.
- Nhạc: chỉ cần ID, độ dài lấy theo cảnh và câu kết rơi đúng cuối. Dưới 8 giây có thể không đủ chỗ cho câu kết.
- Cảm xúc giọng: thường, ngọt, khẽ, thì thầm, vui, buồn, dỗi, giận, gọi, cười, thở dài.
'''
NAMES = dict(CHR='Nhân vật', MOT='Chuyển động', EXP='Biểu cảm', BG='Bối cảnh', PRP='Đạo cụ', CAM='Camera và chuyển cảnh', VOX='Giọng nói', MUS='Nhạc nền', SFX='Hiệu ứng và âm nền')


def note(a):
    x, b = a.extra, a.body
    if a.kind == 'MOT':
        return ('đôi' if b.get('pair') else 'đi' if 'gait' in b else f"{b['dur']:g} giây" + (', lặp' if b.get('loop') else ''))
    if a.kind == 'BG':
        return f"{x['place']}, {x['time']}; nền {x['ambience']}, bước chân {x['floor']}"
    if a.kind == 'PRP':
        return 'cầm tay' if b['grip'] == 'tay' else 'đặt trong cảnh'
    if a.kind == 'CAM':
        return {'trans': 'chuyển cảnh', 'split': 'chia màn hình'}.get(b.get('kind'), 'góc máy')
    if a.kind == 'VOX':
        return f"{a.group}, {x['region']}"
    if a.kind == 'MUS':
        return f"{x['mood']}; {x['key']}, {x['bpm']} nhịp/phút, {x['meter']}/4; bè: {', '.join(x['stems'])}"
    if a.kind == 'SFX':
        return 'âm nền lặp' if x['loop'] else f"va chạm ở {x['hit']:g}s"
    return ', '.join(a.tags)


def write():
    out = [HEAD]
    for k in GROUPS:
        out += [f'## {NAMES[k]} ({len(ids(k))})', '', '| ID | Tên | Dùng khi | Ghi chú |', '|---|---|---|---|']
        out += [f"| {a.id} | {a.name} | {a.use.rstrip('.')} | {note(a)} |" for a in map(get, ids(k))]
        out.append('')
    (ROOT / 'docs/ASSET_BIBLE.md').write_text('\n'.join(out), 'utf-8')
