"""Điện thoại, giấy bút, quà: SFX-009…016."""
import numpy as np

from assets.sfx.kit import cloth, rubs, shot
from engine.audio import dsp, foley as F

SR, secs = dsp.SR, F.secs


def ding(rng, midi, d=.5, bright=.35, wood=.2):
    """Nốt báo kiểu phím gỗ pha thủy tinh: tròn, không chói."""
    f = 440 * 2 ** ((midi - 69) / 12)
    x = F.modal(rng, secs(d * 1.3), f * np.array([1, 2, 3.93, 6.2]), d * np.array([1, .55, .28, .12]), [1, .30, bright, .10])
    x[:secs(.012)] += F.burst(rng, secs(.012), .002, 900, 5000) * wood
    return x


@shot('SFX-009', 'Chuông tin nhắn', -26, 'Có tin nhắn mới từ người thương', 'phone message notification chime', ('điện thoại', 'nhắn tin', 'âm hiệu'), 'phòng', hit=.004)
def s009(rng):
    x = np.zeros(secs(1.1))
    for t, m, g in ((0, 79, .8), (.105, 86, 1.), (.105, 83, .35)):
        dsp.add(x, ding(rng, m, .55) * g, secs(t))
    return x


@shot('SFX-010', 'Gõ phím điện thoại', -34, 'Nhắn tin; một lần gọi là một cụm tám phím', 'typing on a smartphone keyboard, tapping clicks', ('điện thoại', 'nhắn tin'), 'phòng', demo=(0, 1.35), hit=.004)
def s010(rng):
    x, t = np.zeros(secs(1.25)), 0.
    for i in range(8):
        f = rng.uniform(1500, 2150)
        tap = F.hit(rng, .06, [f, f * 1.62, f * 2.7], [.014, .010, .006], [1, .6, .35], .9, 1500, 9000, .7)
        tap += .55 * F.modal(rng, secs(.06), [260 * rng.uniform(.9, 1.1), 420], [.022, .015], [1, .5])
        dsp.add(x, tap * rng.uniform(.6, 1.), secs(t))
        t += rng.choice([.095, .12, .15, .21])
    return x


@shot('SFX-011', 'Chuông gọi video', -25, 'Chuông đổ khi gọi video; một câu 2,4 giây, gọi lại để đổ tiếp', 'phone ringing, marimba ringtone', ('điện thoại', 'gọi video', 'âm hiệu'), 'phòng', demo=(0, 2.4), hit=.004)
def s011(rng):
    x = np.zeros(secs(2.4))
    # câu chuông tự viết: Đô trưởng năm cung, có đảo phách
    for beat, m, g in ((0, 76, 1), (1, 79, .8), (1.5, 81, .8), (2.5, 84, 1), (3.5, 81, .75), (4, 79, .9), (5, 74, .8), (5.5, 76, .8), (6.5, 72, .9)):
        dsp.add(x, ding(rng, m, .42, .28, .35) * g, secs(beat * .27))
        dsp.add(x, ding(rng, m - 12, .30, .1, .1) * g * .30, secs(beat * .27))
    k = secs(.38)                                                                       # máy rung trên mặt bàn
    t = np.arange(k) / SR
    buzz = dsp.lp(np.tanh(3 * np.sin(2 * np.pi * 172 * t)) * F.lobe(k, .3, .7), 1400)
    for q in (0., 1.08):
        dsp.add(x, buzz * .12, secs(q))
    return x


@shot('SFX-012', 'Cúp máy tút tút', -27, 'Đầu dây bên kia tắt máy', 'phone busy tone beeping, call ended', ('điện thoại', 'buồn', 'âm hiệu'), None, hit=.012)
def s012(rng):
    x = np.zeros(secs(1.9))
    k = secs(.27)
    t = np.arange(k) / SR
    beep = dsp.fade(np.sin(2 * np.pi * 425 * t) + .12 * np.sin(2 * np.pi * 850 * t) + .05 * np.sin(2 * np.pi * 1275 * t), .008, .012)
    for i in range(4):
        dsp.add(x, beep * (1, 1, .85, .6)[i], secs(i * .48))
    return dsp.line(x, 'phone')


@shot('SFX-013', 'Mở thư giấy', -30, 'Mở phong bì, giở lá thư', 'unfolding paper, paper crinkling', ('giấy', 'thư'), hit=.14)
def s013(rng):
    n = secs(1.25)
    env = np.zeros(n)
    for t0, t1, g, a in ((0, .36, 1, .4), (.34, .62, .5, .3), (.66, 1.15, .8, .35)):
        i = secs(t0)
        env[i:i + secs(t1 - t0)] += g * F.lobe(secs(t1 - t0), a, 1.4)
    snaps = F.shower(rng, n, 700, F.paper_snaps(rng, 12), 1., .25, env + 1e-4)
    sheet = F.unit(dsp.bp(dsp.noise(rng, n, -1), 900, 7500)) * env * (1 + .5 * dsp.wander(rng, n, 40))
    flap = F.unit(dsp.bp(dsp.noise(rng, n, -3), 180, 900)) * env ** 2
    return F.unit(snaps) * .9 + dsp.stereo(sheet * .5 + flap * .35)


@shot('SFX-014', 'Bút viết trên giấy', -35, 'Viết thư tay, ghi nhật ký; một dòng chữ ngắn', 'writing with a pencil on paper', ('giấy', 'thư'), hit=.05)
def s014(rng):
    x, t = np.zeros(secs(1.75)), .01
    while t < 1.55:
        d = rng.uniform(.06, .17)
        k = secs(d)
        v = F.lobe(k, rng.uniform(.3, .6), .9) * rng.uniform(.6, 1)
        s = F.unit(F.grit(rng, k, 2600, 1500, 8000)) * .7 + F.unit(dsp.bp(dsp.noise(rng, k, -2), 700, 3600)) * .5
        dsp.add(x, s * v, secs(t))
        dsp.add(x, F.hit(rng, .03, [rng.uniform(420, 640), 1150], [.010, .006], None, .5, 900, 5000, .8) * .7, secs(t))
        t += d + rng.choice([.012, .025, .09])
    return x


@shot('SFX-015', 'Mở hộp quà', -28, 'Rút nơ rồi nhấc nắp hộp', 'opening a cardboard gift box', ('quà', 'giấy'), demo=(0, 2.), hit=.503)
def s015(rng):
    x, box = np.zeros(secs(1.7)), 265 * np.array([1, 1.66, 2.6, 3.95, 6.2])
    dsp.add(x, cloth(rng, rubs(rng, secs(.55), 3, .2), 595, 3500, -2, 9.8, 61, 1., .2, .5) * .48, 0)   # ruy băng tuột, nắp cọ thành hộp
    for i in range(6):                                                                  # nắp các-tông bật ra rồi đặt lộc cộc xuống bàn
        t, g = (.5, 1.) if i == 0 else (.5 + rng.uniform(.03, .8), rng.uniform(.15, .6))
        dsp.add(x, F.hit(rng, .2, box * rng.uniform(.9, 1.1), .047 * np.array([1, .8, .6, .4, .27]), [1, .9, .8, .55, .35], 1., 400, 6000, 3.) * g, secs(t))
    dsp.add(x, F.creak(rng, .35, 45, 110, 520) * .10, secs(.2))
    k = secs(.8)                                                                        # giấy gói xào xạc bên trong
    dsp.add(x, F.unit(F.shower(rng, k, 900, F.paper_snaps(rng, 12), 1., 0, F.lobe(k, .35, 1.3))[:, 0]) * .137, secs(.65))
    return x


@shot('SFX-016', 'Bung ô', -26, 'Ô bật mở', 'opening an umbrella', ('mưa', 'ô'), 'phòng', demo=(0, 1.8), hit=.303)
def s016(rng):
    n, hold = secs(1.1), secs(.30)
    i = np.arange(n)
    env = np.where(i < hold, (i / hold) ** 2 * .7, .644 * np.exp(-(i - hold) / SR / .114))   # vải dù mở dần rồi căng phựt
    x = cloth(rng, env, 299, 8970, -2, 7.05, 51.8, .88, .18, .62)
    f, d, a = F.metal(rng, 1700, 8, .06)
    dsp.add(x, F.hit(rng, .15, f, d, a, 1., 1200, 9000, .8) * .9, 0)                     # bấm chốt
    dsp.add(x, F.burst(rng, secs(.35), .0107, 100, 4500, .002, -2) * 2.5, hold)
    dsp.add(x, F.modal(rng, secs(.35), [90, 150, 240, 390], [.14, .10, .07, .04], [1, .9, .6, .35]) * .1, hold)
    dsp.add(x, F.hit(rng, .15, f * .7, d * 1.3, a, .8, 1200, 8000, .8) * .54, hold + secs(.03))   # khóa vào ngàm
    return x
