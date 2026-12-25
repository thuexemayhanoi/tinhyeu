"""Trộn tiếng một phim: thoại, nhạc tự lùi khi có thoại, âm nền, tiếng động. Rút gọn từ stickman-studio (cùng chủ).

Mọi `gain` tính bằng dB, 0 là mức đã cân sẵn của tài sản. Ba stem cộng lại đúng bằng bản trộn trước limiter.
"""
import numpy as np

from . import dsp

SR = dsp.SR
TARGET, CEILING = -15., -1.8            # LUFS, dBTP; chừa .8 dB vì AAC làm đỉnh nhích lên
MUSIC = -20.                            # LUFS của nhạc khi không ai nói
GAP, BED_GAP = 13., 12.                 # lời phải hơn nhạc, hơn âm nền chừng này
CTRL = 100                              # Hz, nhịp của các đường gain


def ramp(n, spans, before, after):
    """Đường 0..1 ở nhịp CTRL: 1 trong các khoảng, lên xuống hình sin."""
    y, t = np.zeros(n), np.arange(n) / CTRL
    for a, b in spans:
        up = np.clip((t - (a - before)) / max(before, 1e-3), 0, 1)
        down = np.clip((b + after - t) / max(after, 1e-3), 0, 1)
        y = np.maximum(y, .5 - .5 * np.cos(np.pi * np.minimum(up, down)))
    return y


def ride(bus, curve):
    """Nhân bus với đường gain dB (nhịp CTRL)."""
    at = np.arange(len(curve)) * SR / CTRL
    for a in range(0, len(bus), SR * 20):
        b = min(len(bus), a + SR * 20)
        bus[a:b] *= dsp.undb(np.interp(np.arange(a, b), at, curve))[:, None]


def phrases(spans, join=1.2):
    """Gộp các câu sát nhau thành cụm để nhạc không nhấp nhô giữa hai câu."""
    out = []
    for a, b in sorted(spans):
        if out and a - out[-1][1] < join:
            out[-1][1] = max(out[-1][1], b)
        else:
            out.append([a, b])
    return out


def part(x, a, b):
    return dsp.lufs(x[max(0, int(a * SR)):max(1, int(b * SR))])


def duck(voice, bus, talk, n, gap, least, most, before, after):
    curve = np.zeros(n)
    for a, b in talk:
        need = np.clip(gap - (part(voice, a, b) - part(bus, a, b)), least, most)
        curve = np.minimum(curve, -need * ramp(n, [(a, b)], before, after))
    return curve


def seat(x):
    """Hạ đỉnh từng câu, giữ nguyên độ to, để limiter tổng gần như không phải làm việc."""
    was = dsp.lufs(x)
    y = dsp.compress(x, was + 2, 2.)
    y = dsp.limiter(y * dsp.undb(was - dsp.lufs(y)), was + 11.5)[0]
    return y * dsp.undb(was - dsp.lufs(y))


def build(dur, says=(), music=(), beds=(), sfx=(), quiet=()):
    """says: [(t, wav, pan, phòng, gain)]; music: [(t0, t1, ID, gain)]; beds: [(t0, t1, ID, gain)]; sfx: [(t, ID, gain, pan, seed)], t là lúc va chạm; quiet: [(t0, t1)] tắt nhạc.
    -> (bản trộn, {stem}, báo cáo)"""
    from engine.registry import get
    from . import sound, voice
    total, n = int(round(dur * SR)), int(np.ceil(dur * CTRL)) + 1
    D, M, B, E = (np.zeros((total, 2)) for _ in range(4))
    spans, warn = [], []
    for t, wav, pan, room, gain in says:
        x = voice.read(wav)
        spans.append((t, min(dur, t + len(x) / SR)))
        if t + len(x) / SR > dur:
            warn.append(f'câu ở {t:.2f}s tràn quá cuối phim')
        dsp.add(D, dsp.pan(dsp.space(seat(x) * dsp.undb(gain), room), pan), int(round(t * SR)))
    for t0, t1, id, gain in music:
        x = np.array(sound.music(id, round(t1 - t0, 3)), float)
        dsp.add(M, dsp.fade(x * dsp.undb(MUSIC - dsp.lufs(x) + gain), .02, .1), int(round(t0 * SR)))
    for t0, t1, id, gain in beds:
        x = sound.bed(id, t1 - t0, start=t0 % 7)
        k = min(.5, (t1 - t0) / 4)
        dsp.add(B, dsp.fade(x * dsp.undb(gain), k, k), int(round(t0 * SR)))
    for t, id, gain, pan, seed in sfx:
        x = sound.sfx(id, seed)
        dsp.add(E, dsp.pan(x * dsp.undb(gain), pan), int(round((t - get(id).extra['hit']) * SR)))
    talk = phrases(spans)
    if talk:
        ride(M, duck(D, M, talk, n, GAP, 4., 24., .4, .9))
        ride(B, duck(D, B, talk, n, BED_GAP, 0., 14., .35, .8))
    if quiet:
        hush = ramp(n, quiet, .5, .7)
        ride(M, np.where(hush > .985, -120., 20 * np.log10(np.maximum(1 - hush, 1e-6))))
    stems = {'thoại': D, 'nhạc': M, 'tiếng động': E + B}
    pre = D + M + E + B
    if dsp.lufs(pre) < -90:
        raise ValueError('phim không có tiếng nào')
    want = TARGET - dsp.lufs(pre)
    for _ in range(6):
        gain = want
        out, red = dsp.limiter(pre * dsp.undb(gain), CEILING)
        want = gain + TARGET - dsp.lufs(out)
        if abs(want - gain) < .05:
            break
    stems = {k: x * dsp.undb(gain) for k, x in stems.items()}
    over = lambda k: [part(stems['thoại'], a, b) - part(stems[k], a, b) for a, b in talk if part(stems[k], a, b) > -90]
    rep = dict(lufs=round(dsp.lufs(out), 2), true_peak=round(dsp.true_peak(out), 2), gain_db=round(float(gain), 2), limiter_max_db=round(float(-dsp.db(red.min())), 2),
               limiter_over_3db_pct=round(float(np.mean(red < .708) * 100), 2), thoai_hon_nhac_db=[round(v, 1) for v in over('nhạc')], thoai_hon_tieng_dong_db=[round(v, 1) for v in over('tiếng động')],
               so_cau=len(spans), so_tieng_dong=len(sfx), canh_bao=warn)
    return out, stems, rep
