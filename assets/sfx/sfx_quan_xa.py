"""Quán, đường phố, hiệu ứng kể chuyện: SFX-017…020, 024…027, 029…032."""
import numpy as np

from assets.sfx.kit import shot
from assets.sfx.sfx_dien_thoai_giay import ding
from engine.audio import dsp, foley as F

SR, secs = dsp.SR, F.secs


def china(rng, f, d=.22, g=1.):
    """Gốm sứ chạm: mode cao, tắt nhanh."""
    r = np.array([1, 1.83, 2.71, 3.9, 5.2]) * rng.uniform(.98, 1.02, 5)
    return F.hit(rng, d * 1.3, f * r, d / r ** .6, [1, .8, .6, .4, .25], .35, 2500, 11000, .5) * g


@shot('SFX-017', 'Đặt cốc xuống', -29, 'Đặt tách lên đĩa, lên bàn', 'putting a ceramic cup down on a saucer', ('quán', 'cà phê'), 'quán', demo=(0, .9), hit=.004)
def s017(rng):
    x = np.zeros(secs(.6))
    f = rng.uniform(2050, 2500)
    for t, g in ((0, 1), (.052, .42), (.083, .2)):
        dsp.add(x, china(rng, f * (1 + t), .16, g), secs(t))
    w = F.wood(rng, 240, 6, .09)
    dsp.add(x, F.hit(rng, .3, *w, .2, 400, 3000, 2) * .75, secs(.002))
    return x


@shot('SFX-018', 'Nhấp cà phê', -31, 'Nhấp một ngụm rồi khẽ thở ra', 'sipping a hot drink, slurp', ('quán', 'cà phê'), 'quán', hit=.45)
def s018(rng):
    x = np.zeros(secs(1.6))
    k = secs(.66 * rng.uniform(.92, 1.05))
    e = np.interp(np.linspace(0, 1, k), [0, .2, .7, .95, 1], [0, .6, 1, .9, 0])
    lip = .08 + .92 * np.clip(np.sin(2 * np.pi * np.cumsum(72 * (1 + .3 * dsp.wander(rng, k, 12))) / SR), 0, 1) ** 2.8   # môi rung khi hút nước nóng
    s = F.whistle(rng, k, np.linspace(367, 466, k), 110) + .8 * F.whistle(rng, k, np.linspace(1810, 2300, k), 540) + .4 * F.unit(dsp.bp(dsp.noise(rng, k, 0), 500, 7000))
    dsp.add(x, (s * lip * .4 + F.unit(F.drops(rng, k, 660, 765, 2260, 0, .9, e, .9)[:, 0]) * .125) * e, 0)
    for t, f in ((.76, 400), (.81, 250)):                                                # nuốt
        dsp.add(x, F.bubble(rng, f, .06, .6) * .8, secs(t))
    h = secs(.42)                                                                       # "à" khoan khoái, rất khẽ
    dsp.add(x, F.voice(rng, F.curve(h, (0, 205), (.3, 215), (1, 165)), [(0, 'a'), (1, 'ơ')], F.lobe(h, .25, 1.2), .95, .5, 0, .16) * .10, secs(1.05))
    return x


@shot('SFX-019', 'Khuấy thìa', -32, 'Khuấy cà phê; một lần gọi chừng chín vòng', 'stirring a cup with a spoon, clinking', ('quán', 'cà phê'), 'quán', hit=.03)
def s019(rng):
    x, t = np.zeros(secs(2.)), .028
    while t < 1.6:
        for dt, g, b in ((0, 1, 1), (.085, .31, .86)):
            f = 1710 * rng.uniform(.905, 1.095) * b
            m = 1.88 ** np.array([0, 1, 1.8, 2.5, 3.1])
            h = g * rng.uniform(.4, 1)
            dsp.add(x, F.hit(rng, .12, f * m, .083 / m ** .6, [1, .8, .6, .4, .25], .73, 2500, 12000, .5) * h, secs(t + dt))
            dsp.add(x, F.modal(rng, secs(.5), np.array([2.76, 5.4]) * f * .9, [.35, .2], [.24, .16]) * h, secs(t + dt))
        k = secs(.14)                                                                   # thìa lướt trong nước
        dsp.add(x, F.unit(dsp.bp(dsp.noise(rng, k, -1), 900, 5000)) * F.lobe(k, .5, 1.4) * .03, secs(t))
        t += .177 * rng.uniform(.85, 1.15)
    return x


@shot('SFX-020', 'Chuông cửa quán', -28, 'Có người đẩy cửa bước vào quán', 'small shop door bell ringing, jingle', ('quán', 'cửa'), 'quán', hit=.004)
def s020(rng):
    x = np.zeros(secs(2.6))
    t, g = 0., 1.
    while g > .05:                                                                      # chùm chuông nhỏ treo cửa lắc loạn rồi thưa dần
        f = (3100, 3900, 4700)[int(rng.integers(3))] * rng.uniform(.995, 1.005)
        r = np.array([1, 1.47, 2.09, 2.56, 3.2])
        dsp.add(x, F.modal(rng, secs(1.4), f * r, 1.1 / r ** .7, [1, .6, .55, .3, .2]) * g * rng.uniform(.6, 1), secs(t))
        dsp.add(x, F.burst(rng, secs(.01), .0015, 3000, 11000) * .6 * g, secs(t))
        t += rng.uniform(.07, .16)
        g *= .80
    dsp.add(x, F.hit(rng, .4, *F.wood(rng, 170, 7, .11), .5, 300, 3500, 2.5) * .7, secs(1.75))   # cửa khép lại
    return x


@shot('SFX-024', 'Lấp lánh', -29, 'Khoảnh khắc rung động, mắt long lanh', 'magical sparkle chime, twinkling bells', ('phép màu', 'dễ thương'), 'nhạc', hit=.01)
def s024(rng):
    n = secs(1.7)
    ev, t = [], .008
    for i, m in enumerate((84, 88, 91, 93, 96, 100, 103, 105, 108)):
        f = 440 * 2 ** ((m + rng.choice([0, 0, 2, -2]) - 69) / 12)
        x = F.modal(rng, secs(.75), f * np.array([1, 2.76, 5.4]), [.55, .22, .08], [1, .28, .10])
        ev.append((t, x, .95 * .93 ** i, rng.uniform(-.6, .6)))
        t += .062 + rng.uniform(-.012, .016)
    return F.place(n, ev)


@shot('SFX-025', 'Tim nổi', -28, 'Một trái tim bật lên cạnh đầu nhân vật', 'cute cartoon pop with a bell ding', ('tim', 'dễ thương'), 'phòng', demo=(0, .55, 1.1), hit=.005)
def s025(rng):
    x = np.zeros(secs(.7))
    k = secs(.12)
    t = np.arange(k) / SR
    f = 420 * (1 + 1.3 * np.clip(t / .045, 0, 1))
    dsp.add(x, np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / .024) * np.clip(t / .0012, 0, 1), 0)
    m = 88 + int(rng.choice([0, 2, 4]))
    dsp.add(x, ding(rng, m, .32, .2, .05) * .45, secs(.045))
    dsp.add(x, ding(rng, m + 5, .28, .2, .05) * .30, secs(.105))
    return x


@shot('SFX-026', 'Vút chuyển cảnh', -26, 'Lia nhanh, chuyển cảnh; mốc đúng lúc vút qua', 'fast whoosh transition', ('chuyển cảnh',), 'phòng', hit=.27)
def s026(rng):
    n = secs(.75)
    u = np.linspace(0, 1, n)
    e = np.where(u < .36, (u / .36) ** 2.2, np.exp(-(u - .36) * 7.5))
    f = np.interp(u, [0, .36, 1], [420, 2100, 520])
    x = F.whistle(rng, n, f, 1100) * .8 + F.unit(dsp.bp(dsp.noise(rng, n, -3), 120, 1200)) * .55
    p = np.linspace(-.8, .8, n)
    a = (p + 1) * np.pi / 4
    return np.stack([x * np.cos(a), x * np.sin(a)], 1) * (e * np.clip((1 - u) / .15, 0, 1))[:, None] * 1.4


@shot('SFX-027', 'Đảo chiều hồi tưởng', -25, 'Dẫn vào hồi tưởng; dâng lên rồi vỡ ở mốc, khớp đỉnh sáng của CAM-011', 'reversed cymbal swell riser, dreamy', ('hồi tưởng', 'chuyển cảnh'), None, hit=1.2)
def s027(rng):
    n = secs(1.2)
    x = np.zeros((n, 2))
    for m, p in ((62, -.4), (69, .3), (74, -.2), (78, .4), (81, -.5), (86, .5)):         # hợp âm Rê trưởng đảo chiều
        b = F.bell(rng, 440 * 2 ** ((m - 69) / 12), 1.3, 'tay', .2)[:n]
        x += dsp.pan(np.pad(b, (0, n - len(b))), p) * .5
    x += np.stack([F.unit(dsp.bp(dsp.noise(rng, n, -1), 1800, 9000)) for _ in 'LR'], 1) * (np.exp(-np.arange(n) / SR / .22) * .28)[:, None]
    wet = dsp.space(x, 'mơ', -4)[:n]
    rev = dsp.fade(wet[::-1], .25, .004)
    out = np.zeros((secs(2.7), 2))
    dsp.add(out, rev, 0)
    tail = dsp.space(F.bell(rng, 440 * 2 ** ((81 - 69) / 12), .9, 'tay', .1) * .30, 'mơ', -2)
    return dsp.add(out, tail, n - 40)


@shot('SFX-029', 'Thổi nến', -29, 'Thổi nến sinh nhật', 'blowing out birthday candles, a short breath blow', ('sinh nhật', 'hơi thở'), hit=.1)
def s029(rng):
    x, t = np.zeros(secs(2.2)), .03
    for g in (1., .8):                                                                  # hai hơi "phù" liền nhau
        k = secs(.725 * rng.uniform(.93, 1.05))
        e = np.interp(np.linspace(0, 1, k), [0, .08, .7, 1], [0, 1, .6, 0]) ** 1.3 * (1 + .13 * dsp.wander(rng, k, 38))
        y = F.unit(dsp.bp(dsp.noise(rng, k, 0), 194, 8260)) + .485 * F.whistle(rng, k, 1470 * (1 + .1 * dsp.wander(rng, k, 5)), 441)
        dsp.add(x, (y + .68 * F.unit(dsp.bp(dsp.noise(rng, k, -4), 50, 260))) * e * g, secs(t))
        t += k / SR + .35
    return x


@shot('SFX-030', 'Pháo hoa xa', -25, 'Pháo hoa nổ ở xa; mốc đúng lúc bung', 'distant fireworks explosion and crackle', ('pháo hoa', 'đêm'), 'ngoài trời', hit=.92)
def s030(rng):
    n = secs(3.6)
    x = np.zeros((n, 2))
    k = secs(.9)
    x[:k] += dsp.pan(F.whistle(rng, k, np.linspace(900, 2100, k), 60) * F.lobe(k, .6, 1.4) * .035, -.2)
    boom = F.burst(rng, secs(1.3), .10, 45, 700, .003, -4) * 1.6 + F.modal(rng, secs(1.3), [44, 63, 92], [.7, .5, .3], [1, .8, .5]) * .8
    crack = F.burst(rng, secs(1.3), .012, 300, 4000, .001, -2) * .6
    dsp.add(x, dsp.pan(boom + crack, .05), secs(.915))
    j = secs(1.7)
    env = np.interp(np.linspace(0, 1, j), [0, .12, .5, 1], [0, 1, .5, 0])
    irs = [F.burst(rng, secs(.03), rng.uniform(.0012, .003), 1200, 8500, .0003) for _ in range(12)]
    dsp.add(x, F.shower(rng, j, 95, irs, .9, .8, env) * .16, secs(1.15))
    for t in (1.55, 1.95):
        dsp.add(x, dsp.pan(dsp.lp(boom, 500) * .30, rng.uniform(-.7, .7)), secs(t))
    return dsp.space(dsp.lp(x, 5200, 1), 'sảnh', -17)[:n]


@shot('SFX-031', 'Xe máy đi qua', -28, 'Xe máy chạy ngang đường phố', 'a small motorcycle passing by', ('xe máy', 'đường phố'), 'ngoài trời', hit=1.9)
def s031(rng):
    n = secs(4.4)
    t = np.arange(n) / SR
    d = np.sqrt((12 * (t - 1.9)) ** 2 + 4.5 ** 2)                                        # xe chạy 12 m/s cách máy thu 4,5 m
    dop = 1 / (1 + np.gradient(d, 1 / SR) / 340)
    ph = np.cumsum(np.interp(t, [0, 1.4, 2.4, 4.4], [.85, .95, 1.1, 1.3]) * 80 * dop) / SR   # lên ga nhẹ khi đã qua
    pipe = sum((1.7 if h % 2 == 0 else 1.) / h * np.sin(2 * np.pi * h * ph + rng.uniform(0, 6)) for h in range(1, 26))
    beat = 1 + .45 * np.sin(np.pi * ph) + .25 * dsp.wander(rng, n, 22)                   # máy bốn kỳ: hai vòng một lần nổ
    x = np.tanh(pipe * beat * .6) + .35 * F.unit(dsp.bp(dsp.noise(rng, n, -2), 200, 2500)) * (.5 + .5 * np.sin(2 * np.pi * ph))
    x = dsp.eq(x, [('peak', 180, 5, .8), ('peak', 900, 4, .8), ('lp', 5000)])
    near = (4.5 / d) ** 1.2
    y = dsp.lp(x, 900) * near ** .85 + dsp.hp(x, 900) * near ** 1.4
    p = np.clip(12 * (t - 1.9) / 11, -1, 1) * .85
    a = (p + 1) * np.pi / 4
    return np.stack([y * np.cos(a), y * np.sin(a)], 1) * (np.clip(t / .5, 0, 1) * np.clip((4.4 - t) / .7, 0, 1))[:, None]


@shot('SFX-032', 'Chuông xe đạp', -27, 'Kính coong, hẹn hò đạp xe', 'bicycle bell ringing', ('xe đạp', 'đường phố'), 'ngoài trời', hit=.004)
def s032(rng):
    x = np.zeros(secs(1.9))
    f = 2350 * rng.uniform(.98, 1.02)
    for t0, k in ((0, 7), (.42, 9)):
        for i in range(k):
            b = F.bell(rng, f, .95, 'tay', .7) * (.55 + .45 * (i % 2)) * np.exp(-i * .06)
            dsp.add(x, b * .5, secs(t0 + i * .034 + rng.uniform(0, .003)))
    return x
