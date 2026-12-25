"""Sổ QA: ghép điểm máy với điểm xem/nghe, viết CSV, metadata từng tài sản và checkpoint.

Quy tắc (đặt trước khi chấm, không sửa để cho đạt):
  điểm máy = phép đo thấp nhất · điểm xem = min(trung bình tiêu chí, tiêu chí thấp nhất + 0,5) · điểm cuối = min(máy, xem) · đạt khi ≥ 7,5
  Lời chấm gắn với đúng ảnh preview đã xem; ảnh đổi rõ rệt thì lời chấm hết hiệu lực và phải xem lại.
"""
import base64
import csv
import datetime
import io
import json
import multiprocessing as mp
import os

import numpy as np
from PIL import Image

from engine.registry import GROUPS, ROOT, dump, fingerprint, get, ids, sha, write_json
from pipeline import qa

MACHINE, REVIEW = ROOT / 'qa/machine.json', ROOT / 'qa/review.json'
CRIT = {'CHR': ('nhận diện', 'hình ảnh', 'biểu cảm', 'tái sử dụng'), 'EXP': ('đúng cảm xúc', 'khác biệt', 'nét vẽ', 'hợp cả hai nhân vật'),
        'PRP': ('nhận ra ngay', 'nét vẽ', 'hợp phong cách', 'dùng trong cảnh'), 'MOT': ('đọc được hành động', 'dáng và cân bằng', 'nhịp và chuyển tiếp', 'cảm xúc và tương tác'),
        'BG': ('nhận ra nơi chốn', 'chiều sâu', 'ánh sáng', 'chỗ cho nhân vật'), 'CAM': ('đúng ý đồ', 'bố cục', 'độ mượt', 'giúp kể chuyện'),
        'VOX': ('rõ lời', 'hợp giới và tuổi', 'biểu cảm', 'sạch'), 'MUS': ('đúng cảm xúc', 'giai điệu và hòa âm', 'phối và cân bằng', 'khép câu vừa thời lượng'),
        'SFX': ('đúng âm', 'sạch', 'khớp hành động', 'tái sử dụng')}
AUDIO = ('VOX', 'MUS', 'SFX')
HOW = {True: 'xem phổ, sóng âm và số đo; CHƯA nghe bằng tai', False: 'xem khung hình preview đã dựng; không xem phát thời gian thực'}


def load(p):
    return json.loads(p.read_text('utf-8')) if p.exists() else {}


def thumb(path):
    return np.asarray(Image.open(path).convert('L').resize((40, 40), Image.BOX))


def pack(a):
    b = io.BytesIO()
    Image.fromarray(a).save(b, 'PNG')
    return base64.b64encode(b.getvalue()).decode()


def key(id):
    h = [fingerprint(id)]
    for n in qa.need(id):
        h.append(sha(ROOT / n)[:12] if (ROOT / n).exists() else '-')
    return '.'.join(h) + '.' + sha(ROOT / 'pipeline/qa.py')[:8]


def _one(id):
    try:
        return id, qa.machine(id)
    except Exception as e:                               # lỗi khi đo là KHÔNG ĐẠT, không phải bỏ qua
        return id, dict(id=id, diem_may=0., dat=False, phep_do=[], loi=f'{type(e).__name__}: {e}')


def measure(want=None, jobs=None, force=False):
    old = load(MACHINE)
    want = list(want or ids())
    todo = [i for i in want if force or old.get(i, {}).get('khoa') != key(i)]
    if todo:
        with mp.get_context('fork').Pool(jobs or os.cpu_count()) as pool:
            for i, r in pool.imap_unordered(_one, todo, chunksize=2):
                old[i] = {**r, 'khoa': key(i)}
        write_json(MACHINE, {k: old[k] for k in sorted(old)})
    return {i: old[i] for i in want}, len(todo)


def review(id, marks, note=''):
    """Ghi một lời chấm sau khi đã xem ảnh preview thật."""
    c = CRIT[id.split('-')[0]]
    if len(marks) != len(c) or not all(0 <= m <= 10 for m in marks):
        raise ValueError(f'{id}: cần {len(c)} điểm 0–10 cho {c}')
    p = ROOT / f'previews/{id}.jpg'
    all_ = load(REVIEW)
    all_[id] = dict(tieu_chi=dict(zip(c, marks)), diem=round(min(sum(marks) / len(marks), min(marks) + .5), 2), ghi_chu=note, anh_sha=sha(p)[:16],
                    anh_thu_nho=pack(thumb(p)), cach_xem=HOW[id.split('-')[0] in AUDIO], ngay=datetime.date.today().isoformat())
    write_json(REVIEW, {k: all_[k] for k in sorted(all_)})


def fresh(id, r):
    p = ROOT / f'previews/{id}.jpg'
    if not p.exists():
        return False
    if sha(p)[:16] == r['anh_sha']:
        return True
    old = np.asarray(Image.open(io.BytesIO(base64.b64decode(r['anh_thu_nho']))))
    return float(abs(old.astype(float) - thumb(p)).mean()) < 1.2


def rows():
    m, rv = load(MACHINE), load(REVIEW)
    out = []
    for i in ids():
        a, k = get(i), i.split('-')[0]
        q, r = m.get(i), rv.get(i)
        low = min(q['phep_do'], key=lambda c: c['diem']) if q and q['phep_do'] else None
        ok = bool(r) and fresh(i, r)
        final = round(min(q['diem_may'], r['diem']), 2) if q and ok else ''
        st = 'CHƯA ĐO' if not q else 'CHƯA ĐẠT' if q['diem_may'] < 7.5 or (ok and r['diem'] < 7.5) else 'CHỜ XEM' if not ok else 'ĐẠT MÁY · CHỜ NGHE' if k in AUDIO else 'ĐẠT'
        out.append(dict(id=i, nhom=a.group, ten=a.name, nguon=a.source, giay_phep=a.license, preview=' '.join(qa.need(i)), diem_may=q['diem_may'] if q else '',
                        phep_do_thap_nhat=f"{low['do']} = {low['gia_tri']} {low['don_vi']}".strip() if low else '', diem_xem=r['diem'] if ok else '',
                        tieu_chi_thap_nhat=min(r['tieu_chi'], key=r['tieu_chi'].get) if ok else '', cach_xem=r['cach_xem'] if ok else '',
                        nghe_thuc_te='CHƯA' if k in AUDIO else 'không áp dụng', diem_cuoi=final, trang_thai=st, ghi_chu=(r or {}).get('ghi_chu', '') if ok else ''))
    return out


def write():
    R = rows()
    p = ROOT / 'qa/ASSET_QA.csv'
    p.parent.mkdir(exist_ok=True)
    with p.open('w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, list(R[0]))
        w.writeheader()
        w.writerows(R)
    for r in R:
        write_json(ROOT / f"metadata/{r['id']}.json", {**dump(r['id']), 'preview': r['preview'].split(), 'qa': {k: r[k] for k in ('diem_may', 'diem_xem', 'diem_cuoi', 'trang_thai', 'cach_xem', 'nghe_thuc_te', 'phep_do_thap_nhat', 'ghi_chu')}})
    good = [r for r in R if r['trang_thai'].startswith('ĐẠT')]
    L = ['<!-- Tự sinh bởi `python -m pipeline.cli qa`; đừng sửa tay phần bảng. -->', '# Tiến độ và checkpoint', '',
         f"**{len(good)}/198 tài sản đạt cổng QA ≥ 7,5** · {len(R)} tài sản đã có trong engine · cập nhật {datetime.date.today().isoformat()}", '',
         '| Nhóm | Cần | Đã dựng | Đạt | Chưa đạt | Chờ xem | Điểm cuối thấp nhất | Trung vị |', '|---|---|---|---|---|---|---|---|']
    for k, (d, n) in GROUPS.items():
        g = [r for r in R if r['id'].startswith(k + '-')]
        s = sorted(r['diem_cuoi'] for r in g if r['diem_cuoi'] != '')
        L.append(f"| {k} {d} | {n} | {len(g)} | {sum(r['trang_thai'].startswith('ĐẠT') for r in g)} | {sum(r['trang_thai'] == 'CHƯA ĐẠT' for r in g)} | "
                 f"{sum(r['trang_thai'] in ('CHỜ XEM', 'CHƯA ĐO') for r in g)} | {s[0] if s else '–'} | {s[len(s) // 2] if s else '–'} |")
    bad = [r for r in R if not r['trang_thai'].startswith('ĐẠT')]
    if bad:
        L += ['', '## Còn phải xử lý', '', *[f"- {r['id']} {r['ten']}: {r['trang_thai']} (máy {r['diem_may']}, xem {r['diem_xem'] or '–'}; {r['phep_do_thap_nhat']})" for r in bad]]
    extra = ROOT / 'docs/NHAT_KY.md'
    L += ['', 'Bằng chứng: số đo ở `qa/machine.json`, lời chấm từng tiêu chí ở `qa/review.json`, bảng tổng ở `qa/ASSET_QA.csv`, preview thật ở `previews/`.', '']
    (ROOT / 'docs').mkdir(exist_ok=True)
    (ROOT / 'docs/PROGRESS.md').write_text('\n'.join(L) + ('\n' + extra.read_text('utf-8') if extra.exists() else ''), 'utf-8')
    return R
