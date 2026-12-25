"""Khối dựng tiếng động: vật rung theo mode, mưa hạt, ma sát, bước chân, hơi thở, chuông, máy nổ, nước và gió. Không dùng mẫu thu âm nào.

Nguồn: chuyển thể từ thuexemayhanoi/stickman-studio@5885196 (historical/audio/foley.py, foley2.py), cùng chủ sở hữu, chủ dự án cho phép dùng lại.
"""
import numpy as np
from scipy import signal

from . import dsp

SR = dsp.SR


def tidy(x, peak=.8, tail=-62.):
    """Khử DC, cắt đuôi đã tắt, vuốt hai đầu, đưa đỉnh về `peak`."""
    x = dsp.hp(np.asarray(x, float), 22)
    m = np.max(np.abs(x), axis=1) if x.ndim > 1 else np.abs(x)
    on = np.flatnonzero(m > m.max() * dsp.undb(tail))
    x = x[:min(len(x), on[-1] + SR // 50)]
    x = np.pad(x, [(SR // 1000, 0)] + [(0, 0)] * (x.ndim - 1))      # 1 ms im trước va chạm
    x = dsp.fade(x, .002, min(.12, len(x) / SR / 4))
    return x / np.max(np.abs(x)) * peak


def secs(t):
    return int(round(t * SR))


def modal(rng, n, freqs, t60, amps=None, bend=0.):
    """Tổng các mode tắt dần. t60 là số hoặc dãy theo mode; bend: cao độ tụt lúc đầu (tỉ lệ)."""
    t = np.arange(n) / SR
    freqs = np.asarray(freqs, float)
    t60 = np.broadcast_to(np.asarray(t60, float), freqs.shape)
    amps = np.ones(len(freqs)) if amps is None else np.asarray(amps, float)
    out = np.zeros(n)
    warp = t + (bend * .03 * (1 - np.exp(-t / .03)) if bend else 0)
    for f, d, a in zip(freqs, t60, amps):
        if f < SR * .45:
            k = min(n, int(d * 1.3 * SR) + 64)
            out[:k] += a * np.exp(-6.9 * t[:k] / d) * np.sin(2 * np.pi * f * warp[:k] + rng.uniform(-.4, .4))
    return out


def burst(rng, n, decay, lo, hi, attack=.0004, slope=0.):
    """Cụm nhiễu tắt dần trong dải lo–hi."""
    t = np.arange(n) / SR
    x = dsp.noise(rng, n + 256, slope)[:n] * np.exp(-t / decay) * np.clip(t / attack, 0, 1)
    return dsp.bp(x, lo, hi)


def hit(rng, dur, freqs, t60, amps=None, click=.3, lo=800, hi=9000, click_ms=1.2, soft=0., bend=0.):
    """Va chạm: mode của vật + tiếng chạm. soft (ms) làm mềm đầu va chạm."""
    n = secs(dur)
    body = modal(rng, n, freqs, t60, amps, bend)
    body /= np.max(np.abs(body)) + 1e-9
    c = burst(rng, n, click_ms / 1000, lo, hi)
    x = body + click * c / (np.max(np.abs(c)) + 1e-9)
    if soft:
        k = signal.windows.hann(max(3, int(soft / 1000 * SR)))
        x = signal.fftconvolve(x, k / k.sum(), 'full')[:n]
    return x


def bubble(rng, f, dur=.05, rise=.35):
    """Bọt nước: sin tắt dần, cao độ vút lên."""
    n = secs(dur)
    t = np.arange(n) / SR
    ph = 2 * np.pi * np.cumsum(f * (1 + rise * t / dur)) / SR
    return np.sin(ph) * np.exp(-5 * t / dur) * np.clip(t / .0008, 0, 1)


def shower(rng, n, rate, irs, spread=.9, width=.9, env=None):
    """Mưa hạt: rải ngẫu nhiên các biến thể `irs` với `rate` hạt mỗi giây, độ to phân bố lệch, pan rộng."""
    out = np.zeros((n, 2))
    for ir in irs:
        k = rng.poisson(rate / len(irs) * n / SR)
        if env is None:
            at = rng.integers(0, n, k)
        else:
            c = np.cumsum(np.maximum(env, 0))
            at = np.searchsorted(c, rng.random(rng.poisson(rate / len(irs) * c[-1] / SR)) * c[-1])
        train = np.zeros(n)
        np.add.at(train, np.minimum(at, n - 1), rng.lognormal(0, spread, len(at)) * rng.choice([-1, 1], len(at)))
        y = signal.fftconvolve(train, ir)[:n]
        out += dsp.pan(y, rng.uniform(-width, width))
    return out


def place(n, events, width=None):
    """events: [(giây, mảng, gain, pan)] -> đôi."""
    out = np.zeros((n, 2))
    for t, x, g, p in events:
        dsp.add(out, dsp.pan(x * g, p), secs(t))
    return out


def gust(rng, n, rate=.35, floor=.25):
    """Đường bao gió: dương, có lúc lặng có lúc dồn."""
    e = np.clip(.5 + .42 * dsp.wander(rng, n, rate) + .14 * dsp.wander(rng, n, rate * 5), 0, None)
    return floor + (1 - floor) * e ** 1.4


def whistle(rng, n, freq, width):
    """Nhiễu dải hẹp chạy theo đường tần số `freq` (Hz, mảng), bề rộng `width` Hz."""
    z = dsp.lp(rng.standard_normal((n, 2)), width, 2)
    ph = 2 * np.pi * np.cumsum(freq) / SR
    y = z[:, 0] * np.cos(ph) + z[:, 1] * np.sin(ph)
    return y / (np.std(y) + 1e-9)


def grit(rng, n, rate, lo, hi):
    """Ma sát có hạt: nhiễu dải lo–hi nhân với xung thưa dày thất thường, nghe sần chứ không xì."""
    train = np.zeros(n)
    k = rng.poisson(rate * n / SR)
    np.add.at(train, rng.integers(0, n, k), rng.lognormal(0, .7, k))
    env = signal.fftconvolve(train, np.exp(-np.arange(secs(.012)) / SR / .0022))[:n]
    x = dsp.bp(dsp.noise(rng, n), lo, hi) * env
    return x / (np.std(x) + 1e-9)


def lobe(n, a=.3, sharp=1.5):
    """Bao hình đồi, đỉnh ở tỉ lệ a."""
    u = np.linspace(0, 1, n)
    y = np.where(u < a, u / a, (1 - u) / (1 - a))
    return np.sin(np.clip(y, 0, 1) * np.pi / 2) ** sharp


def shaped(x, spans):
    """Nhân x với các đồi [(t0, t1, gain, đỉnh)]."""
    e = np.zeros(len(x))
    for t0, t1, g, a in spans:
        i, k = secs(t0), secs(t1 - t0)
        k = min(k, len(x) - i)
        e[i:i + k] = np.maximum(e[i:i + k], g * lobe(k, a))
    return x * (e[:, None] if x.ndim > 1 else e)


def paper_snaps(rng, k=10):
    """Tiếng tách cực nhỏ của sợi giấy."""
    return [hit(rng, .012, rng.uniform(900, 8500, 4), rng.uniform(.002, .007, 4), rng.uniform(.3, 1, 4), click=.8,
                lo=1500, hi=12000, click_ms=.4) for _ in range(k)]


def wood(rng, base, n_modes=7, t=.08):
    """Bộ mode gỗ tắt nhanh quanh tần số `base`."""
    r = np.array([1, 1.62, 2.41, 3.3, 4.6, 6.1, 8.0, 10.3])[:n_modes] * rng.uniform(.94, 1.06, n_modes)
    return base * r, t / r ** .55, 1 / r ** .75


def metal(rng, base, n_modes=9, t=.5):
    """Bộ mode kim loại mỏng: lệch hài, ngân lâu."""
    r = np.sort(np.concatenate([[1], 1 + rng.uniform(.3, 7.5, n_modes - 1)]))
    return base * r, t / r ** .4, rng.uniform(.35, 1, n_modes) / r ** .4


def step(rng, kind, weight=1.):
    """Một bước chân gần: gót rồi mũi."""
    n = secs(.55)
    gap = rng.uniform(.055, .10)
    out = np.zeros(n)

    def put(x, t, g):
        dsp.add(out, x * g, secs(t))
    if kind == 'earth':
        for t, g in ((0, 1), (gap, .55)):
            put(burst(rng, secs(.16), .018, 60, 420, .003, -3), t, 1.3 * g)
            put(modal(rng, secs(.2), [58, 92, 140], [.09, .07, .05], [1, .6, .3]), t, .9 * g * weight)
            put(dsp.bp(grit(rng, secs(.14), 900, 700, 5200) * lobe(secs(.14), .2), 700, 5200), t + .006, .05 * g)
    elif kind == 'wood':
        for t, g in ((0, 1), (gap, .6)):
            f, d, a = wood(rng, rng.uniform(190, 260), 6, .10)
            put(hit(rng, .3, f, d, a, .35, 500, 5000, 1.5, soft=1.2), t, .8 * g)
            put(modal(rng, secs(.3), [72, 118], [.16, .11], [1, .6]), t, .8 * g * weight)
        if rng.random() < .5:                                  # ván kêu
            put(creak(rng, .28, 55, 80, 520) * .10, gap + .05, 1)
    elif kind == 'stone':
        for t, g in ((0, 1), (gap, .65)):
            f = rng.uniform(850, 1500)
            put(hit(rng, .12, [f, f * 1.9, f * 3.1, f * 4.4], [.03, .02, .014, .01], [1, .7, .5, .4], .9, 1200, 9000, 1.0), t, .5 * g)
            put(burst(rng, secs(.1), .010, 80, 700, .001, -2), t, .8 * g * weight)
            put(grit(rng, secs(.09), 1500, 2000, 9000) * lobe(secs(.09), .15), t + .01, .025 * g)
    elif kind == 'clog':
        for t, g in ((0, 1), (rng.uniform(.025, .05), .7)):
            f, d, a = wood(rng, rng.uniform(420, 720), 7, .07)
            put(hit(rng, .2, f, d, a, .8, 1200, 8000, 1.0), t, .9 * g)
            put(modal(rng, secs(.3), [84, 131, 205], [.18, .13, .09], [1, .7, .5]), t, .7 * g)
    elif kind == 'snow':
        k = secs(.40)
        crush = [hit(rng, .02, rng.uniform(700, 5200, 5), rng.uniform(.004, .014, 5), None, .5, 800, 7000, .8) for _ in range(6)]
        env = np.zeros(n)
        for t, w, g in ((0, .26, 1), (rng.uniform(.10, .14), .28, .75)):
            env[secs(t):secs(t) + secs(w)] += g * lobe(secs(w), .22, 1.8)
        put(dsp.mono(shower(rng, n, 2600, crush, .8, 0, env)), 0, .16)
        put(dsp.bp(dsp.noise(rng, n, -2), 500, 3800) * env, 0, .12)
        put(whistle(rng, k, np.linspace(1250, 850, k) * rng.uniform(.9, 1.1), 90) * lobe(k, .5, 3), 0, .035)
        put(burst(rng, secs(.12), .02, 50, 260, .004, -3), 0, .7 * weight)
    elif kind == 'mud':
        for t, g in ((0, 1), (gap, .5)):
            put(burst(rng, secs(.2), .035, 110, 950, .006, -4), t, 1.4 * g)
            put(modal(rng, secs(.2), [52, 81], [.09, .06], [1, .6]), t, .8 * g * weight)
        for _ in range(rng.integers(5, 10)):
            put(bubble(rng, rng.uniform(320, 1300), rng.uniform(.02, .05), rng.uniform(.3, 1)), rng.uniform(.02, .2), rng.uniform(.05, .2))
        k = secs(.13)                                           # bùn nhả chân ra
        put(whistle(rng, k, np.linspace(260, 780, k), 160) * lobe(k, .7, 2), rng.uniform(.26, .34), .16)
    elif kind == 'straw':
        k = secs(rng.uniform(.18, .30))
        put(dsp.bp(dsp.noise(rng, k, -3), 350, 4200) * lobe(k, .45, 1.3), 0, .28)
        put(grit(rng, k, 700, 1500, 7500) * lobe(k, .4, 1.5), 0, .10)
        put(burst(rng, secs(.1), .016, 60, 330, .005, -3), .02, .45 * weight)
    else:
        raise ValueError(kind)
    return out


def walk(rng, kind, times, pans=None, gains=None, dur=None):
    n = secs(dur or times[-1] + .7)
    ev = []
    for i, t in enumerate(times):
        ev.append((t + rng.normal(0, .008), step(rng, kind, rng.uniform(.8, 1.1)),
                   (gains[i] if gains is not None else 1) * rng.uniform(.8, 1.1),
                   (pans[i] if pans is not None else 0) + (.12 if i % 2 else -.12)))
    return place(n, ev)


def creak(rng, dur, r0, r1, base, wet=1.):
    """Kẽo kẹt: xung dính–trượt tăng giảm nhịp kích các mode gỗ."""
    n = secs(dur)
    rate = np.interp(np.linspace(0, 1, n), [0, .35, .7, 1], [r0, r1, r1 * .8, r0 * .7]) * (1 + .10 * dsp.wander(rng, n, 14))
    ph = np.cumsum(rate) / SR
    train = np.zeros(n)
    at = np.flatnonzero(np.diff(np.floor(ph)) > 0)
    train[at] = rng.uniform(.5, 1, len(at))
    f = base * np.array([1, 1.47, 2.2, 3.1, 4.7]) * rng.uniform(.95, 1.05, 5)
    ir = modal(rng, secs(.08), f, [.035, .03, .022, .016, .01], [1, .8, .7, .4, .25])
    x = signal.fftconvolve(train, ir)[:n] * lobe(n, .4, .8)
    return x / (np.max(np.abs(x)) + 1e-9)


def far(x, cutoff, space='outdoor', wet=None):
    """Đẩy ra xa: mất cao tần, thêm vọng."""
    return dsp.space(dsp.lp(x, cutoff, 2), space, wet)


def air(rng, n, slope=-4, lo=60, hi=600):
    """Nền không khí hai kênh, RMS = 1."""
    x = np.stack([dsp.bp(dsp.noise(rng, n, slope), lo, hi) for _ in 'LR'], 1)
    return x / (x.std() + 1e-12)


def unit(x):
    return x / (np.std(x) + 1e-12)


def curve(n, *pts):
    """Đường gấp khúc qua các mốc (tỉ lệ 0..1, giá trị), làm mượt nhẹ."""
    u, v = zip(*pts)
    y = np.interp(np.linspace(0, 1, n), u, v)
    return dsp.smooth(y, min(12., n / SR * 60))


VOWEL = {'a': (800, 1250, 2650, 3500), 'o': (480, 850, 2500, 3400), 'u': (320, 740, 2400, 3300), 'i': (300, 2250, 2950, 3600),
         'e': (520, 1850, 2600, 3500), 'ơ': (540, 1250, 2500, 3400), 'ư': (350, 1380, 2450, 3400), 'm': (250, 1050, 2150, 3200)}


def tract(x, peaks, q=(5, 7, 9, 9), g=(1., .62, .32, .18), size=1.):
    """Bốn cộng hưởng song song. size < 1: khoang ngắn, nghe nhỏ con."""
    out = np.zeros(len(x))
    for f, k, a in zip(peaks, q, g):
        b, c = signal.iirpeak(min(f / size, SR * .45), k, fs=SR)
        out += a * signal.lfilter(b, c, x)
    return out


def voice(rng, f0, vowels, env, size=1., breath=.05, rough=0., sharp=.10, q=(5, 7, 9, 9)):
    """Giọng ngân: f0 (Hz, mảng), vowels [(tỉ lệ 0..1, nguyên âm hoặc bộ 4 cộng hưởng)], env cùng độ dài."""
    n = len(f0)
    f = f0 * (1 + .006 * dsp.wander(rng, n, 35) + .5 * rough * .1 * dsp.wander(rng, n, 90))
    ph = 2 * np.pi * np.cumsum(f) / SR
    src = signal.sawtooth(ph, sharp)
    if rough:
        src = src * (1 + rough * np.sign(np.sin(ph / 2)) + .6 * rough * dsp.wander(rng, n, 70))
    src = src + breath * dsp.noise(rng, n, -1) * (1 + .6 * np.sin(ph))
    src = np.diff(src, prepend=src[0]) * 6 + .10 * src       # môi phát ra: nhấc cao tần
    at, out = [v[0] for v in vowels], np.zeros(n)
    u = np.linspace(0, 1, n)
    for i, (_, v) in enumerate(vowels):
        w = np.ones(n) if len(vowels) == 1 else np.interp(u, at, np.eye(len(vowels))[i])
        if w.any():
            out += w * tract(src * w ** .01, VOWEL[v] if isinstance(v, str) else v, q=q, size=size)
    return out / (np.max(np.abs(out)) + 1e-12) * env


def breath(rng, d, inward=True, body=1500., nose=0.):
    """Một luồng thở. nose: tiếng nghẹt mũi rít nhẹ."""
    k = secs(d)
    x = dsp.bp(dsp.noise(rng, k, -2), body * .45, body * 3.2) + .5 * dsp.bp(dsp.noise(rng, k, -3), 180, body * .6)
    x = unit(x) * lobe(k, .6 if inward else .28, 1.5)
    if nose:
        x += nose * whistle(rng, k, np.full(k, body * 1.35), 120) * lobe(k, .5, 2.5)
    return x


def chirp(rng, f, d=.09, sweep=.2, warble=0.):
    """Nốt chim: sin trượt."""
    k = secs(d)
    u = np.linspace(0, 1, k)
    g = f * (1 + sweep * (u - .5) + warble * np.sin(2 * np.pi * 38 * d * u))
    ph = 2 * np.pi * np.cumsum(g) / SR
    return (np.sin(ph) + .08 * np.sin(2 * ph)) * lobe(k, .35, 1.4)


def drops(rng, n, rate, lo, hi, width=.8, spread=.8, env=None, rise=.45):
    """Bọt nước rải: suối, máng, nước vỗ."""
    return shower(rng, n, rate, [bubble(rng, np.exp(rng.uniform(np.log(lo), np.log(hi))), rng.uniform(.012, .05), rise) for _ in range(26)], spread, width, env)


def rain(rng, n, kind='leaf', env=None):
    """Mưa theo mặt hứng: leaf lá, thatch rạ, canvas bạt, tile ngói, glass kính, mud đất ướt."""
    env = .8 + .2 * gust(rng, n, .3) if env is None else env
    bank = []
    for _ in range(22):
        if kind == 'leaf':
            x = hit(rng, .05, rng.uniform(260, 900, 4), rng.uniform(.006, .016, 4), None, .9, 900, 6500, 1.2)
        elif kind == 'thatch':
            x = burst(rng, secs(.05), rng.uniform(.004, .010), 180, 2300, .0012, -3)
        elif kind == 'canvas':
            x = modal(rng, secs(.09), rng.uniform(.8, 1.3) * np.array([120, 210, 340, 520]), [.045, .035, .022, .014], [1, .8, .5, .3]) + .7 * burst(rng, secs(.09), .003, 500, 4200)
        elif kind == 'tile':
            x = hit(rng, .06, rng.uniform(1100, 2600) * np.array([1, 1.7, 2.6, 3.7]), [.016, .011, .008, .005], [1, .7, .5, .3], .8, 1800, 9000, .6)
        elif kind == 'glass':
            x = hit(rng, .07, rng.uniform(1700, 3900) * np.array([1, 1.42, 2.2]), [.02, .013, .008], [1, .6, .4], .7, 2500, 11000, .5)
        else:
            x = burst(rng, secs(.03), rng.uniform(.0015, .004), 350, 5200, .0004, -2) + .4 * np.pad(bubble(rng, rng.uniform(700, 2300), .02), (0, secs(.03) - secs(.02)))
        bank.append(x / np.sqrt(np.sum(x ** 2)))
    near_rate, mist_rate, lo, hi, wash = {'leaf': (170, 1900, 500, 6500, .45), 'thatch': (260, 2600, 200, 2600, .75), 'canvas': (150, 1100, 110, 1400, .5),
                                          'tile': (210, 2300, 700, 7500, .5), 'glass': (75, 700, 900, 8500, .35), 'mud': (320, 3200, 300, 8500, .9)}[kind]
    a, b = shower(rng, n, near_rate, bank, .8, .95, env), shower(rng, n, mist_rate, bank[:7], .5, 1, env)
    c = air(rng, n, -3, lo, hi) * env[:, None]
    return unit(a) + .5 * unit(b) + wash * unit(c)


def surf(rng, n, period=7.5, bright=1., floor=.10):
    """Sóng: dâng, vỡ, rút qua sỏi cát. RMS chừng 1."""
    out = air(rng, n, -4, 60, 500) * floor
    at = -rng.uniform(0, period * .5)
    while at < n / SR:
        d, g, p = period * rng.uniform(.9, 1.3), rng.uniform(.6, 1.1), rng.uniform(-.5, .5)
        k = secs(d)
        rise, wash = np.interp(np.linspace(0, 1, k), [0, .30, .38, .55, 1], [0, .55, 1, .45, 0]), np.interp(np.linspace(0, 1, k), [0, .36, .5, .8, 1], [0, .1, 1, .35, 0])
        roar = unit(dsp.bp(dsp.noise(rng, k, -4), 90, 1100)) * rise ** 1.5
        foam = unit(dsp.bp(dsp.noise(rng, k, -1), 1500, 7500 * bright)) * wash ** 1.4 * .32
        fizz = unit(dsp.mono(drops(rng, k, 420, 900, 4200, 0, .7, wash ** 2))) * wash * .22 if rng.random() < .9 else 0
        x = dsp.pan(roar, p) + dsp.pan(foam + fizz, -p * .6)
        a = secs(at) if at >= 0 else 0
        dsp.add(out, x[secs(-at):] * g if at < 0 else x * g, a)
        at += d * rng.uniform(.62, .85)
    return out


def bell(rng, f, t60, kind='chuong', strike=1.):
    """Chuông: chuong đồng dày, tay chuông tay, cua chuông cửa tiệm."""
    r, d, a = {'chuong': ((.5, 1, 1.19, 1.5, 2, 2.6, 3.01, 4.2), (1.3, 1, .8, .6, .5, .3, .25, .15), (.6, 1, .6, .4, .8, .35, .3, .15)),
               'tay': ((1, 2.0, 2.97, 4.1, 5.45, 6.8), (1, .7, .5, .35, .22, .14), (1, .55, .5, .3, .2, .1)),
               'cua': ((1, 2.74, 5.38, 8.6), (1, .55, .3, .15), (1, .7, .4, .2))}[kind]
    x = modal(rng, secs(t60 * 1.35), f * np.array(r), t60 * np.array(d), a) + .6 * modal(rng, secs(t60 * 1.35), f * 1.0018 * np.array(r), t60 * np.array(d), a)
    x[:secs(.03)] += burst(rng, secs(.03), .003, 1500, 9000) * strike
    return x / np.max(np.abs(x))


def motor(rng, n, rate=11., cyl=((92, .05), (180, .035), (310, .025), (520, .015)), uneven=.15, rough=.5):
    """Máy nổ: mỗi kỳ nổ là một xung qua ống xả."""
    r = np.broadcast_to(np.asarray(rate, float), (n,)) * (1 + .02 * dsp.wander(rng, n, 1.3))
    at = np.flatnonzero(np.diff(np.floor(np.cumsum(r) / SR)) > 0)
    tr = np.zeros(n)
    tr[at] = rng.lognormal(0, uneven, len(at))
    f, d = zip(*cyl)
    ir = modal(rng, secs(.12), f, d, 1 / np.arange(1, len(f) + 1) ** .6) + rough * burst(rng, secs(.12), .012, 90, 1500, .002, -3)
    return unit(signal.fftconvolve(tr, ir)[:n])


def layers(n, *parts):
    """Trộn các lớp nền [(mảng, dB)]: cân theo mức lúc lớp ấy đang kêu (phân vị 98%, nên tiếng thưa không bị thổi to)."""
    out = np.zeros((n, 2))
    for x, g in parts:
        x = dsp.stereo(np.asarray(x, float))
        dsp.add(out, x * dsp.undb(g - loud(x, .98)), 0)
    return out


def sprinkle(rng, n, every, fn, width=.6, spread=.35, first=None):
    """Rải sự kiện fn(rng) cách nhau chừng `every` giây, to nhỏ và chỗ đứng khác nhau."""
    out, t = np.zeros((n, 2)), rng.uniform(.2, .6) * every if first is None else first
    while t < n / SR:
        dsp.add(out, dsp.pan(np.asarray(fn(rng), float) * rng.lognormal(0, spread), rng.uniform(-width, width)), secs(t))
        t += every * rng.uniform(.65, 1.35)
    return out


def loud(x, top=1.):
    """LUFS 400 ms: phân vị `top` (1 = lúc to nhất)."""
    x = dsp.stereo(np.asarray(x, float))
    if len(x) < secs(.45):
        x = np.pad(x, [(0, secs(.45) - len(x)), (0, 0)])
    return float(np.quantile(dsp.block_loudness(x), top))


def pluck(rng, f, d=1.6, pos=.13, bright=1., buzz=0., slide=0.):
    """Dây gảy: hài theo chỗ gảy, hài cao tắt trước. buzz: dây chạm phím rè (tì bà, sitar)."""
    n = secs(d * 1.2)
    t = np.arange(n) / SR
    ph = 2 * np.pi * f * (t + slide * .05 * (1 - np.exp(-t / .05)))
    out = np.zeros(n)
    for k in range(1, int(min(40, 15000 / f))):
        a = abs(np.sin(np.pi * k * pos)) / k ** (1.15 / bright)
        t60 = d / (1 + .10 * k ** 1.25)
        env = np.exp(-6.9 * t / t60)
        if buzz and k > 4:
            env = env + buzz * .5 * np.exp(-6.9 * t / (d * .6)) * np.clip(t / .06, 0, 1)
        out += a * env * np.sin(ph * k * np.sqrt(1 + 6e-5 * k * k) + rng.uniform(0, .5))
    out *= np.clip(t / .0008, 0, 1)
    out[:secs(.02)] += burst(rng, secs(.02), .003, 900, 6500) * .35 * bright
    return out / np.max(np.abs(out))


def chatter(rng, n, pool, rest=.8):
    """Một người nói vu vơ: mẩu câu ngắn lấy ngẫu nhiên từ `pool`, lệch cao độ, nghỉ chừng `rest` giây."""
    out, at, k = np.zeros(n), -rng.integers(0, SR), rng.uniform(.92, 1.08)
    while at < n:
        x = pool[int(rng.integers(len(pool)))]
        a = int(rng.uniform(0, .6) * len(x))
        x = x[a:a + secs(rng.uniform(.7, 2.6))]
        x = np.interp(np.arange(0, len(x) - 1, k), np.arange(len(x)), x)
        x = dsp.fade(x, .05, .08) * rng.uniform(.6, 1.1)
        if at < 0:
            x, at = x[-at:], 0
        dsp.add(out, x, at)
        at += len(x) + secs(rng.exponential(rest) + .1)
    return out
