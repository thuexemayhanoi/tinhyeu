"""Đồ đời thường: ô, điện thoại, cốc, trà sữa, kem, áo khoác, sách, vali, ghế, bàn, xe đạp, xe máy."""
from assets.props.kit import *


def umbrella(g, t, L, held=False, open=1., color='#ffcf5a', **_):
    C = tinted(L)
    ink, c = C(INK), C(color)
    k = smooth(open)
    top = -462
    R = lerp(24, 262, k)
    dome = lerp(230, 122, k)
    g.line([(0, 30), (0, top + 8)], 13, ink)
    g.line([(0, 30), (0, top + 8)], 6, C('#c9b6a4'))
    g.curve([(0, 30), (0, 50), (13, 60), (24, 48)], 15, ink)
    g.curve([(0, 30), (0, 50), (13, 60), (24, 48)], 8, C('#b06a3f'))
    base = top + dome * .92
    with g.at(0, 0):
        # lòng ô tối phía sau
        if k > .3:
            g.blob([(-R, base), (-R * .5, base + 13), (0, base + 5), (R * .5, base + 13), (R, base), (0, top + 26)], tone(c, -.42), OL, ink)
        n = 4
        rib = [lerp(-R, R, i / n) for i in range(n + 1)]
        p = []
        for i in range(9):
            a = math.pi * (1 - i / 8)
            p.append((math.cos(a) * R, base - math.sin(a) * dome))
        hem = []
        for i in range(n, 0, -1):
            a, b = rib[i], rib[i - 1]
            hem += [((a * .75 + b * .25), base - 9 * k), ((a + b) / 2, base - 14 * k), ((a * .25 + b * .75), base - 9 * k), (b, base)]
        path = spline(p + hem[:-1], True, .5)
        g.fill(path, lin((-R, top), (R, base), (0, tone(c, .28)), (.5, c), (1, tone(c, -.20))))
        with g.clip(path):
            for i in range(1, n):
                x = rib[i]
                g.curve([(0, top), (x * .72, top + dome * .32), (x, base)], 3.6, tone(c, -.30))
            for i, (u, v) in enumerate(((-.55, .62), (.12, .45), (.55, .70), (-.18, .80))):
                g.heart(u * R, top + v * dome, 13 * k, '#ffffff', a=.55, rot=u * 40)
        g.stroke(path, OL, ink)
        g.line([(0, top), (0, top - 17)], 9, ink)


def phone(g, t, L, held=False, mode='chat', glow=1., msg=0., **_):
    """Điện thoại dựng đứng. mode: chat, call, love, dark, typing, photo."""
    C = tinted(L)
    ink = C(INK)
    with g.at(0, -26):
        if glow > .02 and mode != 'dark':
            g.glow(0, 0, 118, {'call': '#b9f0c4', 'love': '#ffc2d1'}.get(mode, '#bfe2ff'), a=.42 * glow)
        g.rect(-34, -62, 68, 124, C('#3b3550'), r=13, line=OL * .9, ink=ink)
        scr = {'dark': '#23203a', 'call': '#2e3f63', 'love': '#ffe3ea', 'photo': '#fff'}.get(mode, '#eef6ff')
        g.rect(-28, -54, 56, 108, scr, r=8)
        if mode in ('chat', 'typing'):
            for i, (x, w, c) in enumerate(((-24, 32, '#d5dced'), (-6, 30, '#ff9fb2'), (-24, 26, '#d5dced'), (-12, 36, '#ff9fb2'))):
                g.rect(x, -46 + i * 21, w, 15, c, r=7)
            if mode == 'typing':
                for i in range(3):
                    g.circle(-15 + i * 9, 44 - 3 * max(0, math.sin(t * 7 - i * .9)), 3, '#8f97b8')
            else:
                g.heart(16, 42, 7 * (1 + .12 * math.sin(t * 6)), '#ef5d78')
        elif mode == 'love':
            s = 19 * (1 + .10 * math.sin(t * 6))
            g.heart(0, -6, s, '#ef5d78')
            g.rect(-20, 24, 40, 6, '#e9a7b6', r=3)
            g.rect(-13, 35, 26, 6, '#e9a7b6', r=3)
        elif mode == 'call':
            g.circle(0, -16, 17, '#fff2df')
            g.circle(0, -24, 15, '#7a4658')
            g.circle(0, -13, 13, '#fff2df')
            for d in (-1, 1):
                g.circle(d * 5, -13, 1.9, '#2a2333')
            g.curve([(-4, -8), (0, -5), (4, -8)], 2, '#2a2333')
            g.circle(-13, 36, 8.5, '#ff5d6c')
            g.circle(13, 36, 8.5, '#5fd08a')
            for i in range(2):
                u = (t * .9 + i * .5) % 1
                g.circle(0, -16, 17 + 13 * u, '#ffffff', a=.28 * (1 - u))
        elif mode == 'dark':
            g.line([(-20, -44), (8, 40)], 9, '#ffffff', a=.10)
        g.rect(-9, -52, 18, 4.5, '#3b3550', r=2)


def _steam(g, t, x, y, k=1.):
    for i in range(3):
        u = (t * .42 + i / 3) % 1
        q = [(x + (i - 1) * 13 + 8 * math.sin(u * 5 + i * 2 + j * 1.2), y - 62 * u - j * 13) for j in range(4)]
        g.curve(q, 7, '#ffffff', a=.62 * k * math.sin(math.pi * u), blur=2.2)


def mug(g, t, L, held=False, steam=1., color='#ef7f79', **_):
    C = tinted(L)
    ink, c = C(INK), C(color)
    if not held:
        drop_shadow(g, L, 42)
        g.c.translate(0, -34)
    if steam > .02:
        _steam(g, t, 0, -44, steam)
    g.curve([(30, -20), (58, -18), (54, 14), (28, 16)], 17, ink)
    g.curve([(30, -20), (58, -18), (54, 14), (28, 16)], 8, c)
    g.rect(-36, -38, 72, 72, vol(-36, 36, c, .24), r=13, line=OL, ink=ink)
    g.oval(0, -36, 34, 8.5, C('#fff3e6'), line=OL * .8, ink=ink)
    g.oval(0, -35, 26, 5.5, C('#7a4a34'))
    g.heart(-2, 2, 14, '#fff3e6')


def boba(g, t, L, held=False, level=1., **_):
    C = tinted(L)
    ink = C(INK)
    if not held:
        drop_shadow(g, L, 38)
        g.c.translate(0, -58)
    g.line([(6, -40), (22, -122)], 17, ink)
    g.line([(6, -40), (22, -122)], 9, C('#ef5d78'))
    cup = [(-35, -52), (35, -52), (27, 58), (-27, 58)]
    p = poly(cup)
    g.fill(p, '#ffffff', a=.55)
    with g.clip(p):
        y = lerp(56, -34, level)
        g.rect(-40, y, 80, 120, lin((0, -40), (0, 60), (0, C('#f0cfa6')), (1, C('#cf9a6c'))))
        for i in range(13):
            a = i * 2.39996
            g.circle(math.cos(a) * 21 * ((i % 4) / 3 * .7 + .3), 42 + math.sin(a) * 12, 6.4, C('#4a2f35'))
            g.circle(math.cos(a) * 21 * ((i % 4) / 3 * .7 + .3) - 2, 40 + math.sin(a) * 12, 1.8, '#ffffff', a=.7)
    g.stroke(p, OL, ink)
    g.curve([(-23, -36), (-18, 40)], 6, '#ffffff', a=.65)
    g.blob([(-39, -52), (-26, -76), (0, -83), (26, -76), (39, -52)], '#ffffff', OL, ink, a=.62)
    g.circle(0, 2, 14, C('#fff3e6'), line=2.6, ink=ink)
    g.heart(0, 2, 7.5, C('#ef5d78'))


def icecream(g, t, L, held=False, bite=0., **_):
    C = tinted(L)
    ink = C(INK)
    g.poly([(-27, -36), (27, -36), (0, 44)], C('#e8a75c'), OL, ink)
    for i in range(-2, 3):
        g.line([(i * 11 - 7, -33), (i * 5 + 3, 6)], 2.6, C('#b9773a'), a=.8)
        g.line([(i * 11 + 7, -33), (i * 5 - 3, 6)], 2.6, C('#b9773a'), a=.8)
    a, b = C('#ffb3c4'), C('#fff1dc')
    g.blob([(-37, -34), (-39, -66), (0, -84), (39, -66), (37, -34), (22, -24), (10, -35), (-4, -22), (-20, -34)], rad((-10, -60), 66, (0, tone(a, .3)), (1, tone(a, -.12))), OL, ink)
    if bite < .6:
        g.circle(0, -98, 31, rad((-8, -108), 48, (0, '#ffffff'), (1, tone(b, -.10))), line=OL, ink=ink)
        for i in range(6):
            q = i * 1.05 + .3
            with g.at(math.cos(q) * 17, -100 + math.sin(q) * 15, q * 57):
                g.rect(-5, -2, 10, 4, C(('#ef5d78', '#7cc7c0', '#ffcf5a')[i % 3]), r=2)
        g.circle(4, -134, 11, C('#e83f5b'), line=OL * .8, ink=ink)
        g.curve([(5, -144), (10, -158), (20, -162)], 4, ink)


def coat(g, t, L, held=False, spread=0., **_):
    """Áo khoác: gấp treo trên tay (spread 0) hoặc mở rộng để choàng (spread 1)."""
    C = tinted(L)
    ink, c, l_ = C(INK), C('#5b76b8'), C('#ffe3c2')
    k = smooth(spread)
    sw = 4 * math.sin(t * 1.8)
    w = lerp(46, 104, k)
    g.blob([(-w * .42, -30), (-w, 6), (-w * 1.06 + sw, 168), (-w * .3 + sw, 182), (0, 172), (w * .3 + sw, 184), (w * 1.02 + sw, 168), (w, 6), (w * .42, -30)], vol(-w, w, c, .2), OL, ink)
    g.poly([(-w * .22, -26), (w * .22, -26), (w * .12, 168), (-w * .12, 168)], l_, a=lerp(.35, 1, k))
    g.curve([(-w * .22, -24), (-w * .15, 60), (-w * .12, 172)], OL * .8, ink)
    g.curve([(w * .22, -24), (w * .15, 60), (w * .12, 172)], OL * .8, ink)
    g.blob([(-w * .46, -34), (0, -20), (w * .46, -34), (w * .40, -8), (0, 6), (-w * .40, -8)], tone(c, -.14), OL, ink)
    for d in (-1, 1):
        g.line([(d * w * .42, 104), (d * w * .78, 100)], 6, tone(c, -.35))
        for y in (30, 66, 134):
            if d > 0:
                g.circle(w * .24, y, 5.4, l_, line=2.4, ink=ink)
        g.stroke(spline([(d * w * .88, 4), (d * w * lerp(1.16, 1.5, k), 70), (d * w * lerp(1.12, 1.55, k) + sw, 134)]), 38 + OL * 2, ink)
        g.stroke(spline([(d * w * .88, 4), (d * w * lerp(1.16, 1.5, k), 70), (d * w * lerp(1.12, 1.55, k) + sw, 134)]), 38, tone(c, -.08 if d > 0 else .06))


def book(g, t, L, held=False, open=1., **_):
    C = tinted(L)
    ink, c, pg = C(INK), C('#8c6fd1'), C('#fff8ec')
    if open > .5:
        with g.at(0, -16):
            for d in (-1, 1):
                g.blob([(0, -34), (d * 40, -46), (d * 78, -38), (d * 78, 34), (d * 40, 26), (0, 38)], c, OL, ink)
            for d in (-1, 1):
                g.blob([(0, -40), (d * 38, -52), (d * 70, -44), (d * 70, 24), (d * 38, 16), (0, 28)], lin((0, 0), (d * 70, 0), (0, tone(pg, -.16)), (.3, pg), (1, pg)), OL * .7, ink)
                for i in range(4):
                    g.curve([(d * 13, -26 + i * 12), (d * 36, -36 + i * 12), (d * 60, -30 + i * 12)], 2.8, C('#a79dbf'))
            u = (t * .22) % 1
            if u < .35:
                a = math.pi * u / .35
                x = math.cos(a) * 66
                g.blob([(0, -40), (x * .55, -52 - 26 * math.sin(a)), (x, -44 - 22 * math.sin(a)), (x, 22 - 18 * math.sin(a)), (x * .55, 14 - 18 * math.sin(a)), (0, 28)], pg, OL * .6, ink)
    else:
        g.rect(-44, -64, 88, 116, vol(-44, 44, c, .2), r=7, line=OL, ink=ink)
        g.rect(-44, 42, 88, 10, pg, line=3, ink=ink)
        g.heart(2, -8, 18, C('#ffe3c2'))
        g.line([(-32, -62), (-32, 40)], 4, tone(c, -.35))


def suitcase(g, t, L, held=False, tag=1., **_):
    C = tinted(L)
    ink, c = C(INK), C('#ef9f4e')
    if held:
        g.c.translate(0, 210)
    else:
        drop_shadow(g, L, 92)
    for d in (-1, 1):
        g.line([(d * 25, -190), (d * 25, -262 if held else -236)], 10, ink)
        g.line([(d * 25, -190), (d * 25, -262 if held else -236)], 4.5, C('#d9d4e2'))
    y = -210 if held else -238
    g.line([(-27, y), (27, y)], 17, ink)
    g.line([(-27, y), (27, y)], 8, C('#6b6380'))
    for d in (-1, 1):
        g.circle(d * 52, -9, 10, C('#4a4460'), line=OL * .8, ink=ink)
    g.rect(-76, -196, 152, 182, vol(-76, 76, c, .2), r=22, line=OL, ink=ink)
    for x in (-38, 0, 38):
        g.line([(x, -178), (x, -32)], 6, tone(c, -.20))
        g.line([(x - 5, -178), (x - 5, -32)], 2.6, tone(c, .5), a=.6)
    g.circle(42, -150, 17, C('#7cc7c0'), line=3, ink=ink)
    g.heart(42, -150, 8.5, '#ffffff')
    g.rect(-62, -84, 52, 30, C('#fff3e6'), r=5, line=3, ink=ink)
    g.text('HÀ NỘI', -36, -65, 11.5, C('#c8455e'), align='center')
    if tag:
        with g.at(27, y + 6, 12 * math.sin(t * 2.3)):
            g.rect(-9, 6, 18, 28, C('#ffe9d2'), r=4, line=3, ink=ink)


def bench(g, t, L, held=False, w=560, back=True, **_):
    """Ghế băng gỗ chân gang. Mặt ngồi cao 205 px, khớp kênh seat mặc định của động tác ngồi."""
    C = tinted(L)
    ink, c, m = C(INK), C('#c98a55'), C('#565273')
    if L.shadow_a > .01:
        g.oval(0, 12, w * .56, 26, L.shadow, a=L.shadow_a * 1.1, blur=14)
    if back:
        for d in (-1, 1):
            g.curve([(d * w * .42, -190), (d * w * .43, -300), (d * w * .44, -392)], 20, ink)
            g.curve([(d * w * .42, -190), (d * w * .43, -300), (d * w * .44, -392)], 11, m)
        for i in range(3):
            y = -382 + i * 46
            g.rect(-w / 2, y, w, 34, lin((0, y), (0, y + 34), (0, tone(c, .22)), (1, tone(c, -.12))), r=9, line=OL, ink=ink)
            g.curve([(-w * .4, y + 17), (-w * .1, y + 13), (w * .2, y + 19), (w * .4, y + 15)], 2.6, tone(c, -.3), a=.7)
    for d in (-1, 1):
        g.curve([(d * w * .42, -196), (d * w * .44, -90), (d * w * .47, 0)], 22, ink)
        g.curve([(d * w * .42, -196), (d * w * .44, -90), (d * w * .47, 0)], 13, m)
        g.curve([(d * w * .42, -190), (d * w * .36, -90), (d * w * .37, 14)], 22, ink)
        g.curve([(d * w * .42, -190), (d * w * .36, -90), (d * w * .37, 14)], 13, tone(m, .15))
    for i in range(2):
        y = -216 + i * 20
        k = 1 + i * .03
        g.rect(-w / 2 * k, y, w * k, 22, lin((0, y), (0, y + 22), (0, tone(c, .34 - i * .1)), (1, tone(c, -.10))), r=8, line=OL, ink=ink)


def table(g, t, L, held=False, cloth=True, **_):
    """Bàn cà phê tròn, mặt bàn cao 330 px."""
    C = tinted(L)
    ink, c = C(INK), C('#d79a5b')
    drop_shadow(g, L, 130, 20, y=6)
    g.line([(0, -320), (0, -24)], 26, ink)
    g.line([(0, -320), (0, -24)], 16, C('#565273'))
    g.blob([(-84, 2), (-40, -20), (0, -30), (40, -20), (84, 2), (0, 12)], C('#565273'), OL, ink)
    g.oval(0, -318, 172, 32, tone(c, -.28), line=OL, ink=ink)
    g.oval(0, -330, 172, 32, lin((-170, 0), (170, 0), (0, tone(c, .3)), (1, tone(c, -.08))), line=OL, ink=ink)
    if cloth:
        g.oval(0, -331, 104, 18, C('#fff3e6'), line=3, ink=tone(c, -.3))
        for i in range(14):
            a = math.tau * i / 14
            g.circle(math.cos(a) * 100, -331 + math.sin(a) * 17, 5.5, C('#fff3e6'))


def chair(g, t, L, held=False, face=1, **_):
    """Ghế gỗ lưng cong, mặt ngồi cao 205 px; face 1 lưng ghế bên trái."""
    C = tinted(L)
    ink, c = C(INK), C('#b97845')
    drop_shadow(g, L, 92, 13, y=4)
    with g.at(0, 0, sx=face, sy=1):
        for x, y, x2 in ((-62, -10, -74), (58, -10, 70)):
            g.line([(x, -200), (x2, y)], 19, ink)
            g.line([(x, -200), (x2, y)], 10, tone(c, -.22))
        g.curve([(-72, -200), (-96, -330), (-88, -424)], 20, ink)
        g.curve([(-72, -200), (-96, -330), (-88, -424)], 11, c)
        g.curve([(-34, -206), (-52, -330), (-48, -416)], 17, ink)
        g.curve([(-34, -206), (-52, -330), (-48, -416)], 8, tone(c, .1))
        g.blob([(-104, -440), (-68, -452), (-30, -438), (-34, -402), (-68, -396), (-100, -402)], c, OL, ink)
        g.heart(-67, -422, 11, tone(c, -.42))
        for x, y in ((-70, 4), (68, 6)):
            g.line([(x * .86, -196), (x, y)], 21, ink)
            g.line([(x * .86, -196), (x, y)], 12, c)
        g.oval(0, -203, 92, 21, tone(c, -.2), line=OL, ink=ink)
        g.oval(0, -210, 92, 21, lin((-90, 0), (90, 0), (0, tone(c, .3)), (1, c)), line=OL, ink=ink)
        g.oval(0, -213, 70, 13, C('#ef7f79'), a=.9)


def _wheel(g, x, r, t, spin, ink, C, spokes=9, tire=11):
    g.circle(x, -r, r + 3, ink)
    g.circle(x, -r, r - tire, C('#efe9f2'), a=1)
    for i in range(spokes):
        a = math.tau * i / spokes + spin
        g.line([(x, -r), (x + math.cos(a) * (r - tire), -r + math.sin(a) * (r - tire))], 2.6, C('#9a94ad'))
    g.circle(x, -r, r * .13, C('#d9d4e2'), line=3, ink=ink)


def bicycle(g, t, L, held=False, roll=0., basket=True, **_):
    """Xe đạp mini có giỏ hoa; roll là quãng lăn px để bánh quay đúng tốc độ."""
    C = tinted(L)
    ink, c = C(INK), C('#7cc7c0')
    drop_shadow(g, L, 250, 15, y=4)
    r = 104
    for x in (-168, 168):
        _wheel(g, x, r, t, roll / r, ink, C)

    def tube(pts, w=14, col=c):
        g.curve(pts, w + OL * 1.7, ink)
    fr = [[(-168, -104), (-38, -96)], [(-168, -104), (-76, -236)], [(-76, -262), (-38, -96)], [(-38, -96), (52, -168), (120, -262)], [(168, -104), (128, -230), (112, -302)]]
    for p in fr:
        tube(p)
    for p in fr:
        g.curve(p, 14, c)
        g.curve([(a - 2, b - 3) for a, b in p], 3.5, tone(c, .55), a=.8)
    g.circle(-38, -96, 21, C('#d9d4e2'), line=OL, ink=ink)
    a = roll / r * 1.2
    for d in (0, math.pi):
        x, y = -38 + math.cos(a + d) * 42, -96 + math.sin(a + d) * 42
        g.line([(-38, -96), (x, y)], 8, ink)
        g.rect(x - 17, y - 5, 34, 10, C('#4a4460'), r=4)
    g.blob([(-122, -276), (-80, -288), (-34, -276), (-60, -260), (-108, -256)], C('#7a4a34'), OL, ink)
    g.rect(-222, -232, 116, 12, C('#565273'), r=5, line=OL * .8, ink=ink)
    g.curve([(112, -302), (88, -322), (62, -318)], 17, ink)
    g.curve([(112, -302), (88, -322), (62, -318)], 8, C('#7a4a34'))
    g.curve([(-262, -128), (-222, -206), (-140, -214)], 9, ink)
    if basket:
        g.blob([(116, -300), (222, -300), (208, -208), (130, -208)], C('#e2b27a'), OL, ink)
        for i in range(3):
            g.line([(122 + i * 3, -278 + i * 24), (216 - i * 4, -278 + i * 24)], 3, C('#a8713c'))
        for i, (x, col) in enumerate(((132, '#ff8fa3'), (156, '#ffcf5a'), (182, '#ffffff'), (206, '#ff8fa3'))):
            g.circle(x, -312 - (i % 2) * 11, 13, C(col), line=3, ink=ink)
            g.circle(x, -312 - (i % 2) * 11, 4.5, C('#e8a030'))


def scooter(g, t, L, held=False, roll=0., lamp=0., **_):
    """Xe máy tay ga dáng cổ điển, không theo mẫu xe hay thương hiệu nào. Yên cao 292 px."""
    C = tinted(L)
    ink, c, w = C(INK), C('#ff9f8a'), C('#fff3e6')
    drop_shadow(g, L, 268, 18, y=4)
    r = 74
    for x in (-160, 178):
        _wheel(g, x, r, t, roll / r, ink, C, 6, 24)
    if lamp > .02:
        g.fill(poly([(196, -330), (620, -420), (620, -120)]), lin((196, 0), (600, 0), (0, '#fff0b8', .55), (1, '#fff0b8', 0)), a=lamp, blend='screen')
    g.curve([(178, -74), (164, -220), (150, -372)], 30, ink)
    g.curve([(178, -74), (164, -220), (150, -372)], 20, C('#d9d4e2'))
    # sàn để chân và yếm trước
    g.blob([(176, -340), (206, -250), (196, -128), (120, -92), (-40, -92), (-40, -122), (96, -128), (134, -190), (128, -330)], c, OL, ink)
    g.blob([(178, -326), (196, -250), (188, -150), (164, -150), (158, -320)], tone(c, .35), a=.6)
    # đuôi
    g.blob([(-52, -92), (-34, -190), (-74, -262), (-196, -262), (-246, -190), (-228, -128), (-150, -160), (-96, -118)], lin((0, -270), (0, -90), (0, tone(c, .28)), (1, tone(c, -.14))), OL, ink)
    g.blob([(-70, -214), (-176, -222), (-206, -186), (-150, -178), (-92, -178)], w, 3.4, ink)
    g.blob([(-20, -268), (-60, -292), (-190, -300), (-216, -278), (-196, -260), (-50, -254)], C('#7a4a34'), OL, ink)
    g.curve([(-188, -288), (-120, -290), (-56, -280)], 4, C('#c08a63'))
    g.oval(-240, -196, 9, 15, C('#ff4f5e'), line=3.4, ink=ink)
    g.blob([(126, -352), (150, -392), (188, -388), (200, -346), (176, -328), (140, -330)], c, OL, ink)
    g.circle(192, -356, 19, '#fff6cf' if lamp > .1 else C('#eef6ff'), line=OL, ink=ink)
    if lamp > .02:
        g.glow(196, -356, 110, '#fff0b8', a=lamp * .8)
    g.curve([(150, -386), (118, -402), (84, -396)], 19, ink)
    g.curve([(150, -386), (118, -402), (84, -396)], 10, C('#4a4460'))
    g.line([(150, -388), (142, -448)], 5, ink)
    g.oval(138, -458, 19, 14, C('#d9ecf5'), line=OL * .8, ink=ink, rot=-14)


prp('PRP-003', 'Ô vàng', umbrella, use='Che mưa đôi; open 0..1 bung ô; color đổi màu.', tags=('mưa', 'chăm sóc'), states='open, color')
prp('PRP-004', 'Điện thoại', phone, use='Nhắn tin, gọi video, chờ hồi âm. mode chat|typing|call|love|dark.', tags=('yêu xa', 'nhắn tin'), states='mode, glow', emit=True)
prp('PRP-007', 'Cốc cà phê nóng', mug, use='Hẹn hò quán, bữa sáng; steam 0..1.', tags=('quán',), states='steam, color')
prp('PRP-008', 'Cốc trà sữa', boba, use='Hẹn hò học trò; level 0..1 lượng còn lại.', tags=('hẹn hò',), states='level')
prp('PRP-009', 'Kem ốc quế', icecream, use='Đút kem; bite 1 là đã cắn viên trên.', tags=('hẹn hò', 'hài'), states='bite')
prp('PRP-012', 'Áo khoác', coat, use='Khoác cho người lạnh; spread 0 gấp, 1 mở rộng.', tags=('chăm sóc',), states='spread')
prp('PRP-014', 'Quyển sách', book, use='Thư viện, đọc chung; open 0 đóng, 1 mở có lật trang.', tags=('thư viện',), states='open')
prp('PRP-018', 'Vali', suitcase, use='Chia tay ở ga, sân bay, ngày trở về.', tags=('yêu xa',), grip='tay và sàn', states='tag')
prp('PRP-019', 'Ghế băng gỗ', bench, use='Ngồi cạnh nhau; mặt ngồi 205 px.', tags=('nội thất',), grip='sàn', seat=205, states='w, back')
prp('PRP-020', 'Bàn cà phê tròn', table, use='Ngồi đối diện; mặt bàn 330 px.', tags=('nội thất', 'quán'), grip='sàn', states='cloth')
prp('PRP-021', 'Ghế gỗ lưng tim', chair, use='Quán, phòng học; mặt ngồi 205 px; face đổi hướng.', tags=('nội thất',), grip='sàn', seat=205, states='face')
prp('PRP-022', 'Xe đạp giỏ hoa', bicycle, use='Đèo nhau, dắt bộ; roll là quãng lăn.', tags=('hẹn hò',), grip='sàn', states='roll, basket')
prp('PRP-023', 'Xe máy tay ga', scooter, use='Đón đưa; roll quãng lăn, lamp đèn.', tags=('đón đưa',), grip='sàn', states='roll, lamp')
