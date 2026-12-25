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


def cmd_render(a):
    """ID tài sản hình -> MP4 cảnh mẫu 1080×1920; ID tiếng -> wav (nhạc kèm stem nếu --stems); file .json -> cả phim."""
    import json
    from pathlib import Path
    from engine import film, render
    from engine.registry import ROOT, fingerprint, get, ids
    if a.what.endswith('.json'):
        r = film.make(a.what, a.out, scale=a.scale, jobs=a.jobs, crf=a.crf, stems=a.stems)
        print(json.dumps({k: r[k] for k in ('file', 'khung', 'fps', 'so_khung', 'giay', 'lufs_mp4', 'true_peak_mp4', 'lech_hinh_tieng_ms', 'canh_dung_lai', 'thoi_gian', 'dat')}, ensure_ascii=False, indent=1))
        return not r['dat']
    x = get(a.what)
    out = Path(a.out or ROOT / 'out/render')
    out.mkdir(parents=True, exist_ok=True)
    if x.kind in ('MUS', 'SFX', 'VOX'):
        import soundfile as sf
        from engine.audio import dsp, music, sound
        from pipeline import previews
        if x.kind == 'MUS':
            y, st, _, closed = music.perform(x.body(), a.dur)
            for k, v in st.items() if a.stems else ():
                sf.write(out / f'{x.id}-{k}.wav', v, dsp.SR, subtype='FLOAT')
            if not closed:
                print('quá ngắn nên không có câu kết')
        elif x.kind == 'SFX':
            y = sound.bed(x.id, a.dur or 10.) if x.extra['loop'] else sound.sfx(x.id)
        else:
            y = previews.vox_demo(x.id)[0]
        p = out / f'{x.id}.wav'
        sf.write(p, y, dsp.SR, subtype='PCM_24')
        print(p, f'{len(y) / dsp.SR:.2f}s {dsp.lufs(y):.1f} LUFS')
        return
    from pipeline.previews import SCENE
    sc = SCENE[x.kind](x.id)
    key = '-'.join([fingerprint(x.id), *(fingerprint(i) for i in ids('CHR'))])
    p = out / f'{x.id}.mp4'
    r = render.video(sc, p, scale=a.scale, jobs=a.jobs, crf=a.crf, key=key)
    print(p, r)


def cmd_say(a):
    import shutil
    from engine.audio import voice
    wav, m = voice.say(a.vox, a.text, a.tone, a.take)
    if a.out:
        shutil.copy(wav, a.out)
    print(a.out or wav, f"{m['dur']}s", 'CER', m['cer'], '| máy chép:', m['heard'])


def cmd_bible(a):
    from pipeline import bible
    bible.write()


def cmd_bench(a):
    from pipeline import bench
    bench.run()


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
    q = s.add_parser('render', help='dựng theo ID (MOT-030, MUS-005...) hoặc theo kịch bản scenes/*.json; ngắt giữa chừng chạy lại là tiếp tục')
    q.add_argument('what')
    q.add_argument('-o', '--out', help='thư mục ra (mặc định out/)')
    q.add_argument('-j', '--jobs', type=int, default=os.cpu_count())
    q.add_argument('--scale', type=float, default=1., help='1 = 1080×1920')
    q.add_argument('--crf', type=int, default=19)
    q.add_argument('--dur', type=float, help='giây, cho nhạc và âm nền')
    q.add_argument('--stems', action='store_true', help='ghi thêm từng bè / từng stem')
    q.set_defaults(f=cmd_render)
    q = s.add_parser('say', help='đọc một câu: say VOX-002 "Anh ơi" --tone ngọt -o cau.wav')
    q.add_argument('vox')
    q.add_argument('text')
    q.add_argument('--tone', default='thường')
    q.add_argument('--take', type=int, default=0)
    q.add_argument('-o', '--out')
    q.set_defaults(f=cmd_say)
    q = s.add_parser('bible', help='sinh lại docs/ASSET_BIBLE.md')
    q.set_defaults(f=cmd_bible)
    q = s.add_parser('bench', help='đo tốc độ máy: dựng hình, tổng hợp tiếng, đọc thoại; ghi docs/BENCHMARK.md')
    q.set_defaults(f=cmd_bench)
    a = p.parse_args()
    sys.exit(int(bool(a.f(a))))


if __name__ == '__main__':
    main()
