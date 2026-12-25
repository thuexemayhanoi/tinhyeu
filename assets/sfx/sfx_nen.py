"""Âm nền lặp liền mạch: SFX-033…040."""
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy import signal

from assets.sfx.kit import bed
from assets.sfx.sfx_quan_xa import china
from engine.audio import dsp, foley as F

SR, secs = dsp.SR, F.secs


RON = Path(__file__).parent / 'src/ron_ran.flac'
MOC = [0, 94320, 204000, 317520, 421920, 524400, 632640, 750000, 868800]
RON_HOW = 'Tổng hợp thủ tục; lớp người nói dùng câu bâng quơ tự viết đọc bằng VieNeu-TTS v3 Turbo (Apache-2.0), đã trộn tới mức không rõ chữ'


def murmur(rng, n, people, rest=.7, bright=3400):
    """Tiếng người trò chuyện lẫn vào nhau: tám giọng máy đọc, mỗi người một đoạn, một cao độ, một chỗ ngồi."""
    x = signal.resample_poly(sf.read(RON)[0], 2, 1)
    pool = [x[a * 2:b * 2] for a, b in zip(MOC, MOC[1:])]
    out = np.zeros((n, 2))
    for i in range(people):
        y = F.chatter(rng, n, [pool[i % len(pool)], pool[(i * 3 + 1) % len(pool)]], rest)
        out += dsp.pan(dsp.lp(y, rng.uniform(.6, 1.2) * bright, 1) * rng.uniform(.45, 1), rng.uniform(-.9, .9))
    return out


def bird(rng):
    """Một câu chim ngắn, mỗi lần một kiểu."""
    f, kind = rng.uniform(2600, 4600), int(rng.integers(3))
    if kind == 0:
        return np.concatenate([np.pad(F.chirp(rng, f * (1 + .05 * i), .075, .35), (0, secs(.05))) for i in range(int(rng.integers(2, 6)))])
    if kind == 1:
        return np.concatenate([F.chirp(rng, f, .16, -.35), np.zeros(secs(.07)), F.chirp(rng, f * .82, .24, .18, .05)])
    return np.concatenate([np.pad(F.chirp(rng, f * rng.uniform(.9, 1.1), .045, .6), (0, secs(.022))) for _ in range(int(rng.integers(6, 12)))])


def city(rng, n):
    """Đường xa: ù trầm đều, từng chiếc xe máy, ô tô lướt qua có tiếng máy và tiếng lốp."""
    x = .55 * F.air(rng, n, -5, 40, 260)
    t = -1.
    while t < n / SR:
        k = secs(rng.uniform(3.2, 5.5))
        u = np.linspace(-1, 1, k)
        e = 1 / (1 + (u * 3.2) ** 2) * (1 - u ** 8)
        ph = np.cumsum(rng.uniform(42, 75) * np.interp(u, [-1, -.15, .15, 1], [1.05, 1.03, .96, .94])) / SR
        eng = np.tanh(sum((1.6 if h % 2 == 0 else 1) / h * np.sin(2 * np.pi * h * ph + rng.uniform(0, 6)) for h in range(1, 14)) * (1 + .4 * np.sin(np.pi * ph)))
        y = dsp.lp(F.unit(eng) * .8 + F.unit(dsp.bp(dsp.noise(rng, k, -3), 250, 1900)) * .55, 1600)
        p = np.clip(u * rng.choice([-1, 1]), -1, 1) * .8
        a = (p + 1) * np.pi / 4
        y = np.stack([y * np.cos(a), y * np.sin(a)], 1) * (e * rng.uniform(.5, 1.3))[:, None]
        at = secs(t) if t >= 0 else 0
        dsp.add(x, y[secs(-t):] if t < 0 else y, at)
        t += rng.uniform(1.4, 3.)
    return dsp.space(x, 'ngoài trời', -14)[:n]


@bed('SFX-033', 'Mưa rơi', -33, 'Cảnh mưa, che chung ô, chờ dưới mái hiên', 'rain falling', ('mưa',))
def s033(rng, n):
    drip = F.sprinkle(rng, n, .55, lambda r: F.bubble(r, r.uniform(900, 2200), .035, .7), .8, .5)
    return F.layers(n, (F.rain(rng, n, 'mud'), 0), (F.rain(rng, n, 'leaf'), -6), (F.air(rng, n, -5, 60, 420), -13), (drip, -15))


@bed('SFX-034', 'Phố đêm', -37, 'Ban công, phố lồng đèn, bến xe buýt lúc khuya', 'quiet city street at night, distant traffic', ('phố', 'đêm'))
def s034(rng, n):
    def horn(r):
        k = secs(r.uniform(.12, .26))
        t = np.arange(k) / SR
        return dsp.lp(sum(np.sin(2 * np.pi * f * t) + .5 * np.sin(4 * np.pi * f * t) for f in (415, 523)) * F.lobe(k, .2, .5), 1300)
    far = dsp.space(F.sprinkle(rng, n, 5.5, horn, .8, .3), 'ngoài trời', -12)[:n]
    return F.layers(n, (city(rng, n), 0), (far, -7), (F.air(rng, n, -2, 900, 4200), -26))


@bed('SFX-035', 'Công viên sáng', -36, 'Công viên, đồi cỏ, hồ nước ban ngày', 'birds chirping in a park', ('chim', 'công viên'))
def s035(rng, n):
    near = dsp.space(F.sprinkle(rng, n, 1.25, bird, .85, .4), 'ngoài trời', -14)[:n]
    far = dsp.space(dsp.lp(F.sprinkle(rng, n, .9, bird, .95, .4), 4200), 'sảnh', -6)[:n]
    wind = F.unit(dsp.bp(np.stack([dsp.noise(rng, n, -3) for _ in 'LR'], 1), 200, 2600)) * F.gust(rng, n, .3)[:, None]
    return F.layers(n, (near, 0), (far, -8), (wind, -13))


@bed('SFX-036', 'Quán cà phê', -35, 'Trong quán: tiếng nói chuyện lẫn vào nhau, cốc tách', 'cafe ambience, people chatting and cups clinking', ('quán', 'người'), files=[RON], origin=RON_HOW)
def s036(rng, n):
    talk = dsp.space(murmur(rng, n, 10), 'quán', -8)[:n]
    cups = dsp.space(F.sprinkle(rng, n, 1.7, lambda r: china(r, r.uniform(2100, 3400), r.uniform(.08, .16)), .9, .5), 'quán', -8)[:n]
    k = secs(3.2)
    steam = F.unit(dsp.bp(dsp.noise(rng, k, 0), 1800, 7500)) * F.lobe(k, .3, .8)
    st = np.zeros((n, 2))
    dsp.add(st, dsp.pan(steam, .6), secs(8.4))
    return F.layers(n, (talk, 0), (cups, -9), (st, -17), (F.air(rng, n, -4, 80, 900), -15))


@bed('SFX-037', 'Sóng biển', -33, 'Bãi biển hoàng hôn', 'ocean waves on a beach', ('biển',), base=22.)
def s037(rng, n):
    return F.layers(n, (F.surf(rng, n, 7., 1., .10), 0), (F.surf(rng, n, 10.5, .7, .10), -7))


@bed('SFX-038', 'Dế đêm', -38, 'Sân thượng, đồi sao, công viên khuya', 'crickets chirping at night', ('đêm', 'dế'))
def s038(rng, n):
    x = np.zeros((n, 2))
    t = np.arange(n) / SR
    for _ in range(7):
        f, rate, p = rng.uniform(3900, 4900), rng.uniform(2.1, 3.2), rng.uniform(0, 1)
        beat = (t * rate + p) % 1
        syl = np.clip(np.sin(2 * np.pi * rng.uniform(26, 34) * t), 0, 1) ** .7 * (beat < .42) * np.sin(np.pi * np.clip(beat / .42, 0, 1)) ** .5
        rest = np.clip(1.3 + 1.6 * dsp.wander(rng, n, .25), 0, 1)
        x += dsp.pan(np.sin(2 * np.pi * f * t) * syl * rest * rng.uniform(.25, 1), rng.uniform(-.9, .9))
    return F.layers(n, (dsp.space(x, 'ngoài trời', -14)[:n], 0), (F.air(rng, n, -4, 70, 700), -9), (F.air(rng, n, -2, 1500, 6000), -22))


@bed('SFX-039', 'Gió qua lá', -36, 'Đồi lau, hàng cây, nỗi nhớ', 'wind blowing through leaves', ('gió', 'lá'))
def s039(rng, n):
    g = F.gust(rng, n, .45, .18)
    leaf = F.shower(rng, n, 900, [F.burst(rng, secs(.03), rng.uniform(.003, .008), 1400, 7500, .0015) for _ in range(12)], .7, .95, g ** 1.6)
    body = np.stack([F.whistle(rng, n, 420 + 170 * g + 60 * dsp.wander(rng, n, .5), 330) for _ in 'LR'], 1) * g[:, None]
    low = F.air(rng, n, -4, 60, 480) * g[:, None]
    return F.layers(n, (body, 0), (leaf, -1), (low, -7))


@bed('SFX-040', 'Sảnh ga', -35, 'Nhà ga, sân bay: tiếng vọng rộng, bước chân, loa báo xa', 'large train station hall ambience, crowd and echo', ('ga', 'chia xa', 'người'), files=[RON], origin=RON_HOW)
def s040(rng, n):
    talk = dsp.space(murmur(rng, n, 14, .9), 'sảnh', -3)[:n]
    steps = np.zeros((n, 2))
    for _ in range(5):
        t, gap, p, kind = rng.uniform(0, 1), rng.uniform(.48, .62), rng.uniform(-.9, .9), 'stone'
        while t < n / SR - .6:
            dsp.add(steps, dsp.pan(F.step(rng, kind, .9) * rng.uniform(.3, .8), np.clip(p, -1, 1)), secs(t))
            t, p = t + gap + rng.normal(0, .02), p + .03
    chime = np.zeros(n)
    for i, m in enumerate((76, 72, 67)):
        dsp.add(chime, F.bell(rng, 440 * 2 ** ((m - 69) / 12), 1.6, 'cua', .1), secs(4. + i * .55))
    chime = dsp.space(dsp.bp(chime, 300, 3000), 'sảnh', 2)[:n]
    rumble = F.air(rng, n, -5, 40, 260)
    return F.layers(n, (talk, 0), (dsp.space(steps, 'sảnh', -4)[:n], -7), (chime, -7), (rumble, -5))
