"""Đo tốc độ trên máy đang chạy. Số ghi ra là số đo thật của lần chạy đó."""
import os
import platform
import shutil
import tempfile
import time
from pathlib import Path

from engine import render
from engine.registry import ROOT, write_json


def _cpu():
    try:
        name = next(x.split(':')[1].strip() for x in open('/proc/cpuinfo') if x.startswith('model name'))
        ram = int(open('/proc/meminfo').readline().split()[1]) / 1048576
    except (OSError, StopIteration):
        name, ram = platform.processor(), 0
    return name, ram


def _peak(pid=None):
    """RAM đang dùng của cả máy (GiB)."""
    m = dict(x.split(':') for x in open('/proc/meminfo'))
    k = lambda n: int(m[n].split()[0]) / 1048576
    return k('MemTotal') - k('MemAvailable')


def run():
    from pipeline.previews import place, shot
    from engine.audio import dsp, sound, voice, music
    from engine.registry import get
    name, ram = _cpu()
    rows, tmp = [], Path(tempfile.mkdtemp(prefix='bench-', dir=ROOT / 'out'))
    try:
        for label, make in (('Hai người, bối cảnh ngoài trời, lia máy (BG-009)', lambda: place('BG-009', 3.)), ('Cận mặt, nền xóa mờ (CAM-003)', lambda: shot('CAM-003', 3.))):
            for jobs in (1, 4):
                sc = make()
                t = time.time()
                sc.bake()
                b = time.time() - t
                t = time.time()
                render.video(sc, tmp / 'x.mp4', jobs=jobs, seg=.75)
                d = time.time() - t
                rows.append(dict(viec=label, tien_trinh=jobs, khung=sc.n, giay=round(d + b, 2), khung_moi_giay=round(sc.n / (d + b), 1), so_voi_thoi_gian_thuc=round((d + b) / sc.dur, 2), ram_dang_dung_gib=round(_peak(), 1)))
                print(rows[-1], flush=True)
        t = time.time()
        x = music.perform(get('MUS-029').body(), 30.)[0]
        rows.append(dict(viec='Dựng nhạc 30 giây, 6 bè (MUS-029)', tien_trinh=1, giay=round(time.time() - t, 2), so_voi_thoi_gian_thuc=round((time.time() - t) / 30, 2)))
        t = time.time()
        get('SFX-033').body(sound._rng('SFX-033', 5))
        rows.append(dict(viec='Tổng hợp một vòng mưa (SFX-033)', tien_trinh=1, giay=round(time.time() - t, 2)))
        voice.worker()
        voice.say('VOX-002', 'Khởi động máy đọc.', take=int(time.time()), asr=False)
        text = 'Hôm nay trời đẹp quá, mình đi dạo một vòng quanh hồ rồi ăn kem nhé.'
        for asr in (False, True):
            t = time.time()
            _, m = voice.say('VOX-002', text, take=int(time.time()) + asr, asr=asr, retries=0)
            d = time.time() - t
            rows.append(dict(viec='Đọc một câu thoại' + (' và nghe kiểm bằng whisper' if asr else ''), tien_trinh=1, giay=round(d, 2), so_voi_thoi_gian_thuc=round(d / m['dur'], 2), ram_dang_dung_gib=round(_peak(), 1)))
    finally:
        shutil.rmtree(tmp)
    for r in rows[4:]:
        print(r)
    head = dict(ngay=time.strftime('%Y-%m-%d', time.gmtime()), cpu=name, so_nhan=os.cpu_count(), ram_gib=round(ram, 1))
    write_json(ROOT / 'qa/benchmark.json', dict(may=head, ket_qua=rows))
    out = ['# Tốc độ trên CPU', '', f"Đo ngày {head['ngay']} trên {name}, {head['so_nhan']} vCPU, {head['ram_gib']} GiB RAM, không GPU. Hình 1080×1920, 30 khung/giây, x264 `veryfast` CRF 19. Chạy lại: `python -m pipeline.cli bench`.", '',
           '| Việc | Tiến trình | Giây | Khung/giây | Gấp mấy lần thời lượng | RAM cả máy (GiB) |', '|---|---:|---:|---:|---:|---:|']
    out += [f"| {r['viec']} | {r['tien_trinh']} | {r['giay']} | {r.get('khung_moi_giay', '')} | {r.get('so_voi_thoi_gian_thuc', '')} | {r.get('ram_dang_dung_gib', '')} |" for r in rows]
    (ROOT / 'docs/BENCHMARK.md').write_text('\n'.join(out) + '\n', 'utf-8')
