"""Bước chân, vải, cơ thể: SFX-001…008, 021…023, 028."""
import numpy as np

from assets.sfx.kit import cloth, rubs, shot
from engine.audio import dsp, foley as F

SR, secs = dsp.SR, F.secs


@shot('SFX-001', 'Bước chân trong nhà', -31, 'Mỗi lần bàn chân chạm sàn gỗ, sàn gạch trong nhà', 'footsteps on a wooden floor', ('bước', 'gỗ'), 'quán', demo=(0, .55, 1.08, 1.65, 2.2), hit=.002)
def s001(rng):
    x, gap = np.zeros(secs(.6)), .131 * rng.uniform(.85, 1.15)
    for t, g, b in ((0, 1, 1.), (gap, .6, 1.25)):                                       # gót rồi mũi giày gõ lên ván, có tiếng cọ đế
        f = 264 * rng.uniform(.9, 1.1) * b
        dsp.add(x, F.modal(rng, secs(.3), f * np.array([1, 1.55, 2.3, 3.4, 5.1, 7.3]), .101 * np.array([1, .8, .6, .45, .3, .2]), [.8, 1, .8, .6, .45, .3]) * g, secs(t))
        dsp.add(x, F.burst(rng, secs(.3), .0097, 220, 3400, .0012, -1) * .63 * g, secs(t))
        k = secs(.13)
        dsp.add(x, F.unit(F.grit(rng, k, 2000, 900, 6500)) * F.lobe(k, .3, 1.5) * .08 * g, secs(t + .01))
    return dsp.space(dsp.lp(x, 3500), 'quán', -5.5)


@shot('SFX-002', 'Bước chân vỉa hè', -31, 'Bước trên vỉa hè, đường phố, sân ga', 'footsteps on a concrete sidewalk', ('bước', 'đường phố'), 'ngoài trời', demo=(0, .5, 1., 1.5, 2.), hit=.002)
def s002(rng):
    return dsp.lp(F.step(rng, 'stone', rng.uniform(.8, 1.1)), 7500)


@shot('SFX-003', 'Bước chân trên cỏ và lá', -31, 'Bước trong công viên, đồi cỏ, bãi cát', 'footsteps walking on grass and dry leaves', ('bước', 'cỏ'), 'ngoài trời', demo=(0, .55, 1.1, 1.65, 2.2), hit=.1)
def s003(rng):
    x = F.step(rng, 'straw', rng.uniform(.8, 1.1))
    k = secs(.3)
    crisp = F.shower(rng, k, 380, F.paper_snaps(rng, 8), .8, 0, F.lobe(k, .35, 1.4))[:, 0]
    return dsp.add(x, crisp * .5, 0)


@shot('SFX-004', 'Bước chạy', -28, 'Chạy tới, chạy theo; phát mỗi lần chân chạm đất', 'person running footsteps', ('bước', 'chạy'), 'ngoài trời', demo=(0, .29, .58, .87, 1.16, 1.45, 1.74), hit=.008)
def s004(rng):
    n = secs(.42)
    x = np.zeros(n)
    f = rng.uniform(900, 1400)
    dsp.add(x, F.burst(rng, secs(.14), .016, 90, 1100, .001, -3), 0)
    dsp.add(x, F.modal(rng, secs(.2), [64, 98, 150], [.10, .07, .05], [1, .6, .3]) * .8, 0)
    dsp.add(x, F.hit(rng, .1, [f, f * 1.8, f * 2.9], [.022, .015, .01], [1, .6, .4], .8, 1200, 8000, 1.2) * .28, secs(.004))
    dsp.add(x, F.grit(rng, secs(.10), 1400, 1600, 7500) * F.lobe(secs(.10), .2) * .05, secs(.03))
    return x


@shot('SFX-005', 'Vải sột soạt', -33, 'Giơ tay, khoanh tay, xoay người, kéo tay áo', 'clothes rustling, fabric movement', ('vải', 'cử chỉ'), demo=(0, 1.2, 2.5), hit=.12)
def s005(rng):
    return cloth(rng, rubs(rng, secs(1.2), 6, .283), 356, 4360, -3, 3.6, 51, .72, .03, .14)


@shot('SFX-006', 'Ôm chầm', -27, 'Khoảnh khắc hai người áp vào nhau', 'clothes rustling, fabric movement', ('ôm', 'vải'), demo=(0, 1.9, 3.9), hit=.12)
def s006(rng):
    x = cloth(rng, rubs(rng, secs(1.5), 6, .314), 372, 5490, -3, 3.6, 36, .79, .02, .40)
    dsp.add(x, F.burst(rng, secs(.25), .025, 90, 800, .008, -3) * .57, secs(.115))       # hai người áp vào nhau
    dsp.add(x, F.modal(rng, secs(.3), [92, 146, 225], [.13, .09, .05], [1, .7, .4]) * .28, secs(.115))
    return dsp.add(x, F.breath(rng, .7, False, 1660) * .05, secs(.5))


@shot('SFX-007', 'Nụ hôn nhẹ', -29, 'Hôn trán, hôn má; mốc đúng lúc môi rời ra', 'a soft kiss, lips smack', ('hôn', 'môi'), demo=(0, .9, 1.8), hit=.107)
def s007(rng):
    x = np.zeros(secs(.34))
    k = secs(.12)                                                                       # môi mút khẽ
    dsp.add(x, (F.whistle(rng, k, np.linspace(2200, 3900, k), 300) * .5 + F.whistle(rng, k, np.linspace(1100, 1700, k), 200) * .3) * F.lobe(k, .9, 2.2) * .10, 0)
    for t, g in ((.105, 1.), (.112, .7), (.121, .5), (.134, .3)):                         # môi rời ra, vài tiếng tách ướt
        dsp.add(x, F.burst(rng, secs(.03), rng.uniform(.0015, .004), 1300, 7000, .0004) * g * 2, secs(t + rng.uniform(0, .002)))
        dsp.add(x, F.bubble(rng, rng.uniform(700, 1500), .016, 1.2) * g * .4, secs(t))
    return x


@shot('SFX-008', 'Nhịp tim', -25, 'Hồi hộp, chạm tay lần đầu; mỗi lần gọi là một nhịp thình thịch', 'heartbeat', ('tim', 'hồi hộp'), None, demo=(0, .84, 1.68, 2.52), hit=.02)
def s008(rng):
    n = secs(.62)
    x = np.zeros(n)
    for t, g, f in ((.005, 1., 52), (.235, .72, 62)):
        b = F.modal(rng, secs(.3), f * np.array([1, 1.9, 2.9, 4.1]), [.17, .12, .07, .04], [1, .7, .4, .22], bend=1.1)
        b += F.burst(rng, secs(.3), .016, 50, 330, .005, -3) * .5
        dsp.add(x, b * g, secs(t))
    return dsp.lp(np.tanh(x * 1.3), 700)


@shot('SFX-021', 'Giậm chân', -24, 'Giận dỗi giậm chân xuống sàn', 'a loud foot stomp on the floor', ('giận', 'bước'), demo=(0, .6, 1.2), hit=.003)
def s021(rng):
    x = np.zeros(secs(.6))
    f, d, a = F.wood(rng, 118, 7, .15)
    dsp.add(x, F.hit(rng, .4, f, d, a, .5, 250, 3800, 2.6, soft=.8), 0)
    dsp.add(x, F.modal(rng, secs(.5), [47, 71, 112], [.26, .18, .12], [1, .8, .5]) * 1.3, 0)
    dsp.add(x, F.burst(rng, secs(.12), .014, 200, 3200, .0006, -2) * 1.3, 0)
    return x


@shot('SFX-022', 'Hứ, xì khói', -27, 'Hờn dỗi quay mặt, khói phụt ra hai bên đầu', 'an angry huff, short burst of air through the nose', ('giận', 'hài'), hit=.05)
def s022(rng):
    x = np.zeros(secs(.95))
    k = secs(.26)                                                                       # "hứ!" bật từ mũi: có giọng rung lẫn hơi
    f0 = F.curve(k, (0, 250), (.35, 330), (1, 215))
    x_ = F.voice(rng, f0, [(0, 'ư'), (.7, 'ư'), (1, 'm')], np.interp(np.linspace(0, 1, k), [0, .12, .55, 1], [0, 1, .7, 0]), .95, .30, .05, .10)
    dsp.add(x, x_ * .9, secs(.03))
    j = secs(.36)
    e = np.interp(np.linspace(0, 1, j), [0, .06, .3, 1], [0, 1, .6, 0])
    dsp.add(x, (F.unit(dsp.bp(dsp.noise(rng, j, -1), 700, 5200)) + .4 * F.unit(dsp.bp(dsp.noise(rng, j, -3), 200, 900))) * e * .22, secs(.012))
    for t in (.42, .55):                                                                # hai làn khói phụt ra
        q = secs(.24)
        dsp.add(x, F.unit(dsp.bp(dsp.noise(rng, q, 0), 1800, 7500)) * np.exp(-np.arange(q) / SR / .06) * np.clip(np.arange(q) / SR / .012, 0, 1) * .14, secs(t))
    return x


@shot('SFX-023', 'Chọc má', -26, 'Ngón tay chạm má, móc ngoéo, cử chỉ nghịch ngợm', 'cartoon pop, bubble pop', ('hài', 'dễ thương'), demo=(0, .5, 1.), hit=.004)
def s023(rng):
    n = secs(.20)
    t = np.arange(n) / SR
    f = 330 * rng.uniform(.94, 1.08) * (1 + 1.9 * np.clip(t / .055, 0, 1) ** 1.4)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / .032) * np.clip(t / .0015, 0, 1)
    x += .25 * np.sin(4 * np.pi * np.cumsum(f) / SR) * np.exp(-t / .02)
    x[:secs(.02)] += F.burst(rng, secs(.02), .002, 900, 6000) * .35
    return x


@shot('SFX-028', 'Nhún nhảy lên', -27, 'Rời đất khi nhảy cẫng, bật dậy', 'cartoon jump sound effect, spring boing', ('hài', 'vui'), hit=.03)
def s028(rng):
    n = secs(.55)
    t = np.arange(n) / SR
    f = 235 * 2 ** (np.clip(t / .30, 0, 1) ** .75 * 1.25) * (1 + .045 * np.sin(2 * np.pi * 21 * t) * np.exp(-t / .22))
    ph = 2 * np.pi * np.cumsum(f) / SR
    x = (np.sin(ph) + .35 * np.sin(2 * ph) + .16 * np.sin(3 * ph)) * np.exp(-t / .17) * np.clip(t / .006, 0, 1)
    k = secs(.34)
    air = np.linspace(500, 2300, k)
    return dsp.add(x, F.whistle(rng, k, air, 600) * F.lobe(k, .4, 1.6) * .16, 0)
