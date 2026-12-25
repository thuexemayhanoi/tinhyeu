"""Lệnh phim trường: `python -m pipeline.cli <lệnh>`. Chạy `-h` để xem từng lệnh."""
import argparse
import multiprocessing as mp
import os
import sys
import time


def pick(words):
    from engine.registry import GROUPS, ids
    if not words:
        return ids()
    out = []
    for w in words:
        out += ids(w) if w in GROUPS else [w]
    return out


def _make(i):
    from pipeline import previews
    t = time.time()
    previews.make(i)
    return i, time.time() - t


def cmd_preview(a):
    L = pick(a.id)
    with mp.get_context('fork').Pool(a.jobs) as p:
        for i, s in p.imap_unordered(_make, L):
            print(f'{i}  {s:5.1f}s')


def cmd_check(a):
    from engine.registry import get
    from pipeline import qa
    bad = 0
    for i in pick(a.id):
        x = get(i)
        miss = [n for n in qa.need(i) if not (qa.ROOT / n).exists()]
        bad += bool(miss)
        print(i, x.name, '|', x.source, '|', 'THIẾU ' + ', '.join(miss) if miss else 'đủ file')
    return bad


def cmd_qa(a):
    from pipeline import ledger
    t = time.time()
    m, n = ledger.measure(pick(a.id), a.jobs, a.force)
    R = ledger.write()
    for i, r in m.items():
        low = [c for c in r['phep_do'] if c['diem'] < 7.5]
        if low or r.get('loi') or r.get('thieu_file'):
            print(i, r['diem_may'], r.get('loi') or r.get('thieu_file') or '; '.join(f"{c['do']} = {c['gia_tri']} (ngưỡng {c['nguong']})" for c in low))
    good = sum(r['trang_thai'].startswith('ĐẠT') for r in R)
    print(f'đo mới {n}, dùng lại {len(m) - n}, {time.time() - t:.1f}s · đạt {good}/198 · chưa đạt {[r["id"] for r in R if r["trang_thai"] == "CHƯA ĐẠT"]} · chờ xem {[r["id"] for r in R if r["trang_thai"] == "CHỜ XEM"]}')
    return good < 198 and a.strict


def cmd_review(a):
    from pipeline import ledger
    n = 0
    for line in open(a.file, encoding='utf-8'):
        if line.strip() and line[0] != '#':
            left, _, note = line.partition('|')
            i, *marks = left.split()
            ledger.review(i, [float(x) for x in marks], note.strip())
            n += 1
    ledger.write()
    print(f'đã ghi {n} lời chấm')


def main():
    p = argparse.ArgumentParser(prog='pipeline.cli', description='Phim trường Tình Yêu: tài sản, render, QA')
    s = p.add_subparsers(dest='cmd', required=True)
    for n, f, h in (('check', cmd_check, 'kiểm nguồn và file preview của tài sản'), ('preview', cmd_preview, 'dựng lại preview theo ID hoặc nhóm'), ('qa', cmd_qa, 'đo máy, ghép điểm xem, viết CSV và PROGRESS')):
        q = s.add_parser(n, help=h)
        q.add_argument('id', nargs='*', help='ID (MOT-012) hoặc nhóm (MOT); bỏ trống là tất cả')
        q.add_argument('-j', '--jobs', type=int, default=os.cpu_count())
        q.set_defaults(f=f)
        if n == 'qa':
            q.add_argument('--force', action='store_true', help='đo lại cả khi khóa phiên bản chưa đổi')
            q.add_argument('--strict', action='store_true', help='mã thoát 1 nếu chưa đủ 198')
    q = s.add_parser('review', help='nạp lời chấm sau khi xem preview: mỗi dòng `ID điểm điểm điểm điểm | ghi chú`')
    q.add_argument('file')
    q.set_defaults(f=cmd_review)
    a = p.parse_args()
    sys.exit(int(bool(a.f(a))))


if __name__ == '__main__':
    main()
