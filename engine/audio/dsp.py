"""Đồ nghề tín hiệu dùng chung cho giọng, tiếng động, nhạc và bản trộn. numpy + scipy, 48 kHz.

Nguồn: chuyển thể từ thuexemayhanoi/stickman-studio@5885196 (historical/audio/dsp.py), cùng chủ sở hữu, chủ dự án cho phép dùng lại.
"""
from functools import lru_cache

import numpy as np
from scipy import fft as sfft
from scipy import signal
from scipy.ndimage import minimum_filter1d

SR = 48000


def db(x):
    return 20 * np.log10(np.maximum(np.abs(x), 1e-9))


def undb(d):
    return 10 ** (np.asarray(d, float) / 20)


def rms_db(x):
    return float(10 * np.log10(np.mean(np.square(x, dtype=np.float64)) + 1e-12))


def stereo(x):
    return np.repeat(x[:, None], 2, axis=1) if x.ndim == 1 else x


def mono(x):
    return x if x.ndim == 1 else x.mean(axis=1)


# ── lọc ──────────────────────────────────────────────────────
def lp(x, f, order=2, sr=SR):
    return signal.sosfilt(signal.butter(order, min(f, sr * .49), 'low', fs=sr, output='sos'), x, axis=0)


def hp(x, f, order=2, sr=SR):
    return signal.sosfilt(signal.butter(order, f, 'high', fs=sr, output='sos'), x, axis=0)


def bp(x, lo, hi, order=2, sr=SR):
    return signal.sosfilt(signal.butter(order, [lo, min(hi, sr * .49)], 'band', fs=sr, output='sos'), x, axis=0)


def _shelf_or_peak(kind, f, gain, q, sr):
    a = 10 ** (gain / 40)
    w = 2 * np.pi * f / sr
    c, al = np.cos(w), np.sin(w) / (2 * q)
    if kind == 'peak':
        b, d = [1 + al * a, -2 * c, 1 - al * a], [1 + al / a, -2 * c, 1 - al / a]
    else:
        s = 1 if kind == 'low' else -1
        r = 2 * np.sqrt(a) * al
        b = [a * ((a + 1) - s * (a - 1) * c + r), s * 2 * a * ((a - 1) - s * (a + 1) * c),
             a * ((a + 1) - s * (a - 1) * c - r)]
        d = [(a + 1) + s * (a - 1) * c + r, -s * 2 * ((a - 1) + s * (a + 1) * c), (a + 1) + s * (a - 1) * c - r]
    return np.array(b) / d[0], np.array(d) / d[0]


def eq(x, bands, sr=SR):
    """bands: [('hp'|'lp', tần số) | ('peak'|'low'|'high', tần số, dB, q)]"""
    for b in bands or ():
        if b[0] == 'hp':
            x = hp(x, b[1], sr=sr)
        elif b[0] == 'lp':
            x = lp(x, b[1], sr=sr)
        else:
            x = signal.lfilter(*_shelf_or_peak(b[0], b[1], b[2], b[3] if len(b) > 3 else .8, sr), x, axis=0)
    return x


# ── nguồn và đường bao ───────────────────────────────────────
def noise(rng, n, slope=0.0, lo=20.0, sr=SR):
    """Nhiễu phổ dốc `slope` dB/quãng tám (0 trắng, -3 hồng, -6 nâu), RMS = 1."""
    m = sfft.next_fast_len(int(n), real=True)
    spec = np.fft.rfft(rng.standard_normal(m))
    f = np.maximum(np.fft.rfftfreq(m, 1 / sr), lo)
    spec *= (f / 1000) ** (slope / 6.0206)
    x = np.fft.irfft(spec, m)[:n]
    return x / (np.sqrt(np.mean(x ** 2)) + 1e-12)


def wander(rng, n, rate, sr=SR):
    """Đường trôi ngẫu nhiên mượt, trung bình 0, lệch chuẩn ~1; `rate` là số điểm mốc mỗi giây."""
    k = max(4, int(np.ceil(n / sr * rate)) + 4)
    pts = rng.standard_normal(k)
    at = np.linspace(1, k - 2, n)
    i = at.astype(int)
    u = at - i
    p = [pts[np.clip(i + d, 0, k - 1)] for d in (-1, 0, 1, 2)]
    return ((-u ** 3 + 3 * u ** 2 - 3 * u + 1) * p[0] + (3 * u ** 3 - 6 * u ** 2 + 4) * p[1]
            + (-3 * u ** 3 + 3 * u ** 2 + 3 * u + 1) * p[2] + u ** 3 * p[3]) / 6 * 1.6


def fade(x, a=.005, b=.005, sr=SR):
    x = np.array(x, dtype=np.float64)
    na, nb = min(len(x), int(a * sr)), min(len(x), int(b * sr))
    shape = (-1,) + (1,) * (x.ndim - 1)
    if na:
        x[:na] *= np.sin(np.linspace(0, np.pi / 2, na)).reshape(shape) ** 2
    if nb:
        x[-nb:] *= np.cos(np.linspace(0, np.pi / 2, nb)).reshape(shape) ** 2
    return x


def adsr(n, a, d, s, r, sr=SR):
    pts = np.cumsum([0, a, d, max(0, n / sr - a - d - r), r])
    return np.interp(np.arange(n) / sr, pts, [0, 1, s, s, 0])


def smooth(x, ms, sr=SR):
    k = max(1, int(ms / 1000 * sr))
    w = signal.windows.hann(2 * k + 1)
    return signal.fftconvolve(np.pad(x, k, mode='edge'), w / w.sum(), 'valid')


def pan(x, p=0.0):
    """Pan công suất đều. x đơn hoặc đôi; p trong [-1, 1]."""
    a = (np.clip(p, -1, 1) + 1) * np.pi / 4
    g = np.stack([np.cos(a), np.sin(a)], axis=-1) * np.sqrt(2)
    return (x[:, None] if x.ndim == 1 else x) * g


def add(dst, src, at):
    """Cộng src vào dst tại mẫu `at`, tự cắt phần lòi ra."""
    a, b = max(0, at), min(len(dst), at + len(src))
    if b > a:
        dst[a:b] += src[a - at:b - at]
    return dst


def loop_seam(x, xf=.5, sr=SR):
    """Chồng đuôi lên đầu (công suất đều) để vòng lặp liền mạch. Độ dài giảm `xf` giây."""
    k = int(xf * sr)
    t = np.linspace(0, np.pi / 2, k)
    if x.ndim > 1:
        t = t[:, None]
    head = x[:k] * np.sin(t) + x[-k:] * np.cos(t)
    return np.concatenate([head, x[k:-k]])


def normal(x, peak=.89):
    x = x - np.mean(x, axis=0)
    return x * (peak / (np.max(np.abs(x)) + 1e-12))


# ── không gian ───────────────────────────────────────────────
# tên: (rt60 trầm, rt60 giữa, rt60 cao, trễ ms, mức ướt dB, số phản xạ sớm, cỡ phòng m)
SPACES = {
    'phòng': (.42, .34, .20, 6, -17, 7, 4),          # phòng ngủ, phòng khách có đồ đạc
    'quán': (.75, .58, .30, 11, -16, 8, 8),          # quán cà phê, lớp học
    'sảnh': (2.1, 1.7, .85, 26, -12, 10, 22),        # nhà ga, sân bay, rạp
    'ngoài trời': (.32, .24, .13, 50, -27, 2, 28),   # công viên, vỉa hè, sân thượng
    'thu âm': (.16, .12, .08, 2, -28, 3, 2),         # sát micro
    'nhạc': (2.3, 1.9, .95, 24, -13, 8, 16),         # vang ấm cho nhạc nền
    'mơ': (3.6, 3.0, 1.5, 38, -8, 9, 26),            # hồi tưởng, giấc mơ
}
BAND_SPACES = ('phone', 'radio')


@lru_cache(maxsize=32)
def impulse(name, sr=SR):
    low, mid, high, pre, _, early, size = SPACES[name]
    rng = np.random.default_rng(sum(map(ord, name)) * 7919)
    n = int(max(low, mid) * 1.15 * sr)
    t = np.arange(n) / sr
    out = np.zeros((n + int(pre * sr / 1000), 2))
    for ch in range(2):
        w = rng.standard_normal(n)
        tail = (lp(w, 350) * 1.7 * 10 ** (-3 * t / low) + bp(w, 350, 3200) * 10 ** (-3 * t / mid)
                + hp(w, 3200) * .55 * 10 ** (-3 * t / high))
        tail *= 1 - np.exp(-t / (.004 + size / 1600))          # phần tán dày dần, không bật sẵn
        tail *= .5 / np.sqrt(np.sum(tail ** 2))
        out[int(pre * sr / 1000):, ch] += tail
        for k in range(early):
            at = int(sr * (.0015 * size) * (1 + rng.uniform(.3, 1.5) * (k + .6)) / 1.5)
            if at < len(out):
                tap = np.zeros(96)
                tap[48] = 1
                tap = lp(tap, rng.uniform(2500, 7000), 1)
                add(out[:, ch], tap * rng.choice([-1, 1]) * .5 * .74 ** k, at)
    return (out / np.sqrt(np.sum(out ** 2) / 2)).astype(np.float32)


def space(x, name, wet=None, sr=SR):
    """Đặt âm vào không gian; trả về tín hiệu đôi, dài thêm phần đuôi. `wet` (dB) ghi đè mức ướt."""
    if name in (None, '', 'dry'):
        return stereo(x)
    if name in BAND_SPACES:
        return stereo(line(mono(x), name, sr))
    ir = impulse(name, sr)
    dry = np.zeros((len(x) + len(ir) - 1, 2))
    dry[:len(x)] = stereo(x)
    out = signal.fftconvolve(stereo(x), ir, axes=0)
    return dry + out * undb(SPACES[name][4] if wet is None else wet)


def line(x, kind='phone', sr=SR):
    """Đường dây cũ: bóp dải, méo hạt than, nén, chút xì chỉ khi có lời. Không trễ, không đuôi."""
    rng = np.random.default_rng(len(x))
    lo, hi, drive, hiss, squeeze, order = {'phone': (200, 4600, 1.2, -60, .2, 2), 'radio': (180, 4300, 2.0, -40, .45, 4)}[kind]
    ref = np.sqrt(np.mean(x ** 2)) + 1e-9
    y = bp(x / ref, lo, hi, order)
    env = np.sqrt(np.maximum(smooth(y ** 2, 25), 1e-9))
    y = y / (env ** squeeze + .12)                      # nén kiểu đường dây
    y = np.tanh(y * drive * .5) + .06 * np.tanh(y * drive * .5) ** 2
    y = bp(y, lo, hi, 2)
    y = eq(y, [('peak', 1500 if kind == 'phone' else 1100, 3. if kind == 'phone' else 4.5, 1.1)])
    crackle = noise(rng, len(x), -3) * undb(hiss) * (1 + (env > .15) * 1.5)
    y = y + bp(crackle, lo, hi, 2) * 3
    return y * ref / (np.sqrt(np.mean(y ** 2)) + 1e-9)


# ── đo mức (ITU-R BS.1770) ───────────────────────────────────
@lru_cache(maxsize=4)
def _k_sos(sr):
    # hai tầng lọc K tính theo tần số lấy mẫu (công thức De Man, khớp bảng 48 kHz của chuẩn)
    def stage(f0, g, q, shelf):
        k = np.tan(np.pi * f0 / sr)
        if shelf:
            vh, vb = 10 ** (g / 20), (10 ** (g / 20)) ** .4996667741545416
            a0 = 1 + k / q + k * k
            return [(vh + vb * k / q + k * k) / a0, 2 * (k * k - vh) / a0, (vh - vb * k / q + k * k) / a0,
                    1, 2 * (k * k - 1) / a0, (1 - k / q + k * k) / a0]
        a0 = 1 + k / q + k * k
        return [1, -2, 1, 1, 2 * (k * k - 1) / a0, (1 - k / q + k * k) / a0]
    return np.array([stage(1681.974450955533, 3.999843853973347, .7071752369554196, True),
                     stage(38.13547087602444, 0, .5003270373238773, False)])


def block_loudness(x, win=.4, hop=.1, sr=SR):
    """Mức LUFS từng khối (momentary khi win=0.4, short-term khi win=3)."""
    x = x[:, None] if x.ndim == 1 else x
    p = np.sum(signal.sosfilt(_k_sos(sr), x, axis=0) ** 2, axis=1)
    c = np.concatenate([[0], np.cumsum(p)])
    w, h = int(win * sr), int(hop * sr)
    if len(x) < w:
        return np.array([-.691 + 10 * np.log10(np.mean(p) + 1e-15)])
    a = np.arange(0, len(x) - w + 1, h)
    return -.691 + 10 * np.log10((c[a + w] - c[a]) / w + 1e-15)


def lufs(x, sr=SR):
    """Integrated loudness có cổng -70 LUFS và -10 LU. Đoạn dưới 0,4 s tính trên cả đoạn."""
    b = block_loudness(x, sr=sr)
    b = b[b > -70]
    if not len(b):
        return -99.0
    rel = 10 * np.log10(np.mean(10 ** (b / 10))) - 10
    return float(10 * np.log10(np.mean(10 ** (b[b > rel] / 10))))


def true_peak(x, sr=SR):
    """dBTP, nội suy 4 lần, tính theo khúc để đỡ RAM."""
    x = x[:, None] if x.ndim == 1 else x
    top = 0.0
    for a in range(0, len(x), sr * 10):
        lo, end = max(0, a - 64), min(len(x), a + sr * 10)
        up = signal.resample_poly(x[lo:end + 64], 4, 1, axis=0)[(a - lo) * 4:(end - lo) * 4]      # bỏ phần lề: vết cắt giữa tiếng to tự gây gợn, không phải đỉnh của bản trộn
        top = max(top, float(np.max(np.abs(up))))
    return float(db(top))


def limiter(x, ceiling=-1.5, release=.12, look=.004, sr=SR):
    """Limiter đỉnh thật, nhìn trước, liên kết hai kênh. Trả về (tín hiệu, đường gain theo mẫu)."""
    x = stereo(x)
    top = undb(ceiling)
    peak = np.zeros(len(x))
    for a in range(0, len(x), sr * 10):
        lo, hi = max(0, a - 64), min(len(x), a + sr * 10 + 64)
        up = np.max(np.abs(signal.resample_poly(x[lo:hi], 4, 1, axis=0)), axis=1)
        up = up[:(hi - lo) * 4].reshape(-1, 4).max(axis=1)
        end = min(len(x), a + sr * 10)
        peak[a:end] = up[a - lo:end - lo]
    if peak.max() <= top:
        return x, np.ones(len(x))
    need = np.minimum(1, top / np.maximum(peak, 1e-9))
    step = 48                                       # xử lý theo mili giây
    k = -(-len(need) // step)
    ms = np.pad(need, (0, k * step - len(need)), constant_values=1).reshape(k, step).min(axis=1)
    hold = max(1, int(look * sr / step))
    ms = minimum_filter1d(ms, 2 * hold + 1)
    back = 1 - np.exp(-step / (release * sr))
    g, cur = np.empty(k), 1.0
    for i, v in enumerate(ms):
        cur = v if v < cur else cur + (v - cur) * back
        g[i] = cur
    w = signal.windows.hann(2 * hold + 1)
    g = np.convolve(np.pad(g, hold, mode='edge'), w / w.sum(), 'valid')
    gain = np.interp(np.arange(len(x)), np.arange(k) * step + step / 2, g)
    return x * gain[:, None], gain


def compress(x, thresh=-20., ratio=2.5, attack=.008, release=.14, sr=SR):
    """Nén mềm theo mức RMS ngắn (gain theo ms, nội suy mượt)."""
    step = 48
    m = np.max(np.abs(x), axis=1) if x.ndim > 1 else np.abs(x)
    k = -(-len(m) // step)
    lev = db(np.sqrt(np.pad(m, (0, k * step - len(m))).reshape(k, step).__pow__(2).mean(axis=1)))
    over = np.maximum(0, lev - thresh)
    over = np.where(over < 6, over ** 2 / 12, over - 3)          # gối mềm 6 dB
    a, r = (1 - np.exp(-step / (c * sr)) for c in (attack, release))
    env, cur = np.empty(k), 0.0
    for i, v in enumerate(over):
        cur += (v - cur) * (a if v > cur else r)
        env[i] = cur
    g = undb(-env * (1 - 1 / ratio))
    gain = np.interp(np.arange(len(m)), np.arange(k) * step + step / 2, g)
    return x * (gain[:, None] if x.ndim > 1 else gain)
