"""Lịch 90 truyện cho Page: 18, 19, 20 giờ mỗi ngày từ 26/12/2026. Chạy lại là cập nhật trạng thái theo các file đã dựng.

    python -m pipeline.lich [thư mục chép thêm bản Excel]
"""
import csv
import datetime as dt
import json
import shutil
import sys

from engine.registry import ROOT

DAU = dt.date(2026, 12, 26)
GIO = {                                                                     # mỗi ngày ba nhóm khác nhau; 31/12 và 1/1 xếp riêng truyện hợp dịp
    18: '001 017 128 019 112 007 116 013 137 015 135 024 119 039 011 145 026 134 008 129 016 126 032 132 037 025 141 033 125 029',
    19: '082 036 099 177 104 199 079 101 180 088 086 076 195 103 084 120 078 098 189 095 090 181 100 121 080 093 187 108 081 102',
    20: '043 059 151 048 054 063 174 041 161 057 042 157 049 069 167 044 053 150 070 046 163 058 047 168 060 065 159 050 154 197',
}
THU = ['Thứ 2', 'Thứ 3', 'Thứ 4', 'Thứ 5', 'Thứ 6', 'Thứ 7', 'Chủ nhật']
COT = ['stt', 'ngay', 'thu', 'gio', 'tr', 'nhom', 'tieu_de', 'hook', 'cau_chot', 'giay', 'trang_thai', 'link']


def lich():
    p = ROOT / 'matrix/MATRIX_200.csv'
    M = {r['id']: r for r in csv.DictReader(open(p, encoding='utf-8-sig'))}
    q = ROOT / 'matrix/LICH_90.csv'
    cu = {r['tr']: r for r in csv.DictReader(open(q, encoding='utf-8-sig'))} if q.exists() else {}
    cot = {g: s.split() for g, s in GIO.items()}
    assert all(len(v) == 30 for v in cot.values()) and len(set(sum(cot.values(), []))) == 90
    out = []
    for n in range(30):
        d = DAU + dt.timedelta(n)
        for g in cot:
            r = M['TR-' + cot[g][n]]
            assert r['do_tuoi_chinh'] == 'trẻ' and r['dip_dang'] in ('Quanh năm', 'Giáng sinh'), r['id']
            bc = ROOT / f"truyen/bao_cao/{r['id']}.json"
            c = json.loads(bc.read_text()) if bc.exists() else None
            k = cu.get(r['id'], {})
            tt = k.get('trang_thai', '')
            tt = tt if tt.startswith(('ĐÃ HẸN', 'ĐÃ ĐĂNG')) else 'ĐÃ DỰNG, chờ duyệt' if c and c['dat'] else 'CHƯA DỰNG'
            out.append(dict(zip(COT, [len(out) + 1, f'{d:%d/%m/%Y}', THU[d.weekday()], f'{g}:00', r['id'], r['nhom'], r['tieu_de'], r['hook'], r['cau_chot'], c['giay'] if c else '', tt, k.get('link', '')])))
    return out


def ghi():
    import openpyxl
    from openpyxl.styles import Alignment, Font, PatternFill
    R = lich()
    with open(ROOT / 'matrix/LICH_90.csv', 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, COT, lineterminator='\n')
        w.writeheader()
        w.writerows(R)
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = 'Lịch 90 clip'
    ws.append(['STT', 'Ngày', 'Thứ', 'Giờ', 'Mã', 'Nhóm', 'Tiêu đề', 'Chữ mở đầu gợi ý', 'Câu chốt', 'Giây', 'Trạng thái', 'Link bài đăng'])
    for r in R:
        ws.append(list(r.values()))
    for c in ws[1]:
        c.font, c.fill = Font(bold=True, color='FFFFFF'), PatternFill('solid', fgColor='D9476B')
    for row in ws.iter_rows(min_row=2):
        for c in row:
            c.alignment = Alignment(wrap_text=True, vertical='top')
            if (int(row[0].value) - 1) // 3 % 2:
                c.fill = PatternFill('solid', fgColor='FFF1F4')
        if str(row[10].value).startswith('ĐÃ'):
            row[10].font = Font(bold=True, color='1E7F4F')
    for k, v in zip('ABCDEFGHIJKL', (6, 12, 10, 8, 9, 24, 46, 40, 44, 8, 22, 34)):
        ws.column_dimensions[k].width = v
    ws.freeze_panes, ws.auto_filter.ref = 'A2', ws.dimensions
    wb.save(ROOT / 'matrix/LICH_90.xlsx')
    # trạng thái ở hai bản Matrix 200
    xong = {r['tr']: r for r in R if r['trang_thai'].startswith('ĐÃ')}
    p = ROOT / 'matrix/MATRIX_200.csv'
    raw = p.read_bytes()
    nl = '\r\n' if b'\r\n' in raw else '\n'
    M = list(csv.DictReader(open(p, encoding='utf-8-sig', newline='')))
    for r in M:
        if r['id'] in xong:
            r['trang_thai'] = xong[r['id']]['trang_thai']
    with open(p, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, list(M[0]), lineterminator=nl)
        w.writeheader()
        w.writerows(M)
    p = ROOT / 'matrix/MATRIX_200.xlsx'
    wb = openpyxl.load_workbook(p)
    ws = wb['Matrix 200']
    H = {c.value: c.column for c in ws[1]}
    for tr, r in xong.items():
        n = int(tr[3:]) + 1
        assert ws.cell(n, H['STT']).value == int(tr[3:])
        ws.cell(n, H['Trạng thái']).value = {'ĐÃ DỰNG': 'Đã dựng', 'ĐÃ HẸN': 'Đã hẹn giờ', 'ĐÃ ĐĂNG': 'Đã đăng'}[r['trang_thai'][:7].strip()]
        if r['trang_thai'].startswith(('ĐÃ HẸN', 'ĐÃ ĐĂNG')):
            ws.cell(n, H['Ngày đăng']).value = f"{r['ngay']} {r['gio']}"
        if r['link']:
            ws.cell(n, H['Link video']).value = r['link']
    for v in ws.data_validations.dataValidation:
        if 'Đang dựng' in (v.formula1 or ''):
            v.formula1 = '"Chưa làm,Viết kịch bản,Đang dựng,Đã dựng,Đã hẹn giờ,Đã đăng"'
    wb.save(p)
    print(len(R), 'clip,', len(xong), 'đã dựng')


if __name__ == '__main__':
    ghi()
    for d in sys.argv[1:]:
        shutil.copy(ROOT / 'matrix/LICH_90.xlsx', d)
