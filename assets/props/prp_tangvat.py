"""Quà tặng và đồ tình cảm: hoa, thư, hộp quà, gấu, khăn, nhẫn, bóng bay, bánh, khung ảnh, hũ sao."""
from assets.props.kit import *


def _rose(g, x, y, r, c, ink, ol=OL * .8, seed=0):
    g.circle(x, y, r, tone(c, -.06), line=ol, ink=ink)
    g.blob([(x - r * .82, y + r * .1), (x - r * .4, y - r * .62), (x + r * .5, y - r * .58), (x + r * .80, y + r * .15), (x + r * .1, y + r * .78)], c)
    a = seed * 1.7
    q = [(x + r * k * math.cos(a + i * 1.05), y + r * k * math.sin(a + i * 1.05)) for i, k in enumerate((.08, .20, .32, .44, .56, .66, .74))]
    g.curve(q, ol * .7, tone(c, -.38))
    g.oval(x - r * .34, y - r * .42, r * .26, r * .14, '#ffffff', a=.45, rot=-28)


def _leaf(g, x, y, s, rot, c, ink):
    with g.at(x, y, rot):
        g.blob([(0, 0), (-s * .34, -s * .5), (0, -s * 1.1), (s * .34, -s * .5)], c, OL * .7, ink)
        g.line([(0, -s * .1), (0, -s * .85)], OL * .5, tone(c, -.3))


def bouquet(g, t, L, held=False, bloom=1., **_):
    C = tinted(L)
    ink = C(INK)
    sw = math.sin(t * 2.2) * 1.6
    with g.at(0, 0, sw):
        for x, y, s, r in ((-62, -98, 46, -42), (60, -100, 46, 40), (-30, -150, 44, -14), (36, -152, 44, 16), (0, -84, 40, 0)):
            _leaf(g, x, y, s * bloom, r, C('#6fae6a'), ink)
        for x, y in ((-84, -150), (82, -156), (30, -196), (-28, -192)):
            g.curve([(x * .4, y * .5), (x * .75, y * .8), (x, y)], 4, C('#5f9b57'))
            g.circle(x, y, 8.5 * bloom, C('#ffffff'), line=3, ink=ink)
            g.circle(x, y, 3 * bloom, C('#ffcf5a'))
        paper = C('#ffe3cf')
        g.blob([(-13, 14), (-66, -92), (-40, -112), (0, -100), (40, -112), (66, -92), (13, 14)], paper, OL, ink)
        for x, y, r, c in ((-46, -116, 24, '#ff8fa3'), (44, -118, 24, '#ffb14e'), (0, -146, 27, '#f2536b'), (-24, -92, 22, '#ffd1dc'), (26, -90, 22, '#ff7c93'), (-2, -112, 21, '#fff1e6')):
            _rose(g, x * lerp(.6, 1, bloom), y * lerp(.8, 1, bloom), r * lerp(.55, 1, bloom), C(c), ink, seed=x)
        g.blob([(-13, 14), (-60, -78), (-14, -66), (22, -76), (56, -84), (13, 14)], lin((-60, 0), (60, 0), (0, tone(paper, .3)), (1, tone(paper, -.14))), OL, ink)
        g.curve([(-30, -62), (-14, -30), (-6, 4)], 3, tone(paper, -.28))
        g.curve([(26, -62), (12, -30), (5, 4)], 3, tone(paper, -.28))
        bow(g, 0, -8, 25, C('#ef5d78'), ink)


def rose(g, t, L, held=False, wilt=0., **_):
    C = tinted(L)
    ink = C(INK)
    b = wilt * 46
    pts = [(0, 26), (2, -40), (4 + b * .4, -100 + b * .3), (6 + b * 1.4, -142 + b * 1.3)]
    g.curve(pts, 11, ink)
    g.curve(pts, 5.5, C('#5f9b57'))
    _leaf(g, 2, -46, 36, 58, C('#6fae6a'), ink)
    _leaf(g, 3, -72, 32, -52, C('#7fbf73'), ink)
    x, y = pts[-1]
    with g.at(x, y, wilt * 95):
        for d in (-1, 1):
            _leaf(g, 0, 6, 26, d * 62, C('#5f9b57'), ink)
        _rose(g, 0, -20, 29, C(mix('#ef3f5e', '#a8576b', wilt)), ink, OL * .9, 2)
    if wilt > .5:
        g.oval(16, 70, 11, 6, C('#a8576b'), line=2.5, ink=ink, rot=20)


def letter(g, t, L, held=False, open=0., heart=1., **_):
    """Phong bì khép (open 0) → rút tờ thư (open 1)."""
    C = tinted(L)
    ink = C(INK)
    env, pap = C('#ffe9d2'), C('#fffaf0')
    with g.at(0, -30):
        if open > .02:
            up = -96 * smooth(open)
            g.rect(-52, up - 34, 104, 96, pap, r=5, line=OL * .8, ink=ink)
            for i in range(4):
                w = (74, 80, 66, 40)[i]
                g.curve([(-40, up - 14 + i * 15), (-40 + w * .3, up - 17 + i * 15), (-40 + w * .65, up - 12 + i * 15), (-40 + w, up - 15 + i * 15)], 3.2, C('#8b7fa6'), a=.85)
            g.heart(36, up + 40, 8.5, C('#ef5d78'))
        g.rect(-62, -40, 124, 82, lin((0, -40), (0, 42), (0, tone(env, .2)), (1, tone(env, -.10))), r=8, line=OL, ink=ink)
        g.line([(-60, 38), (-8, -2), (8, -2), (60, 38)], 3.4, tone(env, -.30))
        if open < .4:
            g.poly([(-60, -38), (60, -38), (0, 14)], tone(env, .10), OL * .8, ink)
            if heart:
                g.heart(0, 6, 17, C('#ef5d78'), blur=0)
                g.oval(-6, 0, 4, 5, '#ffffff', a=.6)
        else:
            g.line([(-60, -38), (0, 6), (60, -38)], 3.4, tone(env, -.34))


def gift(g, t, L, held=False, open=0., glow=1., **_):
    C = tinted(L)
    ink = C(INK)
    k = smooth(open)
    c, r = C('#7cc7c0'), C('#ef5d78')
    if not held:
        drop_shadow(g, L, 78)
        g.c.translate(0, -52)
    with g.at(0, 0):
        g.rect(-62, -38, 124, 92, vol(-62, 62, c, .16), r=9, line=OL, ink=ink)
        for i in range(6):
            g.circle(-44 + (i % 3) * 44 + (10 if i > 2 else 0), -8 + (i // 3) * 36, 4.2, '#ffffff', a=.55)
        g.rect(-12, -38, 24, 92, r)
        if k > .02 and glow:
            g.glow(0, -44, 150 * k, '#ffe08a', a=.85 * k)
            for i in range(5):
                u = (t * .6 + i * .2) % 1
                g.heart(math.sin(i * 2.4 + t) * 40 * (.4 + u), -46 - 110 * u, 11 * clamp(u * 5), ('#ff6b8b', '#ffb14e', '#ff9fb2')[i % 3], a=k * clamp((1 - u) * 2.5), rot=math.sin(t * 2 + i) * 18)
    with g.at(-66 * (k > 0), -40, -58 * k):
        x = 66 * (k > 0)
        g.rect(x - 70, -20, 140, 32, vol(x - 70, x + 70, tone(c, .12), .14), r=8, line=OL, ink=ink)
        g.rect(x - 12, -20, 24, 32, r)
        bow(g, x, -34, 34, r, ink)


def ringbox(g, t, L, held=False, open=1., **_):
    C = tinted(L)
    ink = C(INK)
    v, k = C('#8c2f54'), smooth(open)
    with g.at(0, -18):
        with g.at(0, -14):
            g.rect(-42, -46 * k - 6, 84, 46 * k + 8, lin((0, -50), (0, 0), (0, tone(v, -.2)), (1, tone(v, .1))), r=12, line=OL, ink=ink)
            if k > .4:
                g.rect(-32, -40 * k, 64, 36 * k, C('#ffe7ec'), r=8)
        g.rect(-44, -14, 88, 36, vol(-44, 44, v, .2), r=10, line=OL, ink=ink)
        if k > .3:
            g.rect(-34, -17, 68, 12, C('#ffd5de'), r=6)
            g.stroke(_ring(0, -25, 14), 8.5, ink)
            g.stroke(_ring(0, -25, 14), 4.5, '#ffcf5a')
            g.poly([(-9, -48), (9, -48), (13, -42), (0, -30), (-13, -42)], '#dff6ff', 3, ink)
            g.line([(-13, -42), (13, -42)], 2, '#7fc6ea')
            from engine.fx import star4
            s = abs(math.sin(t * 2.4))
            star4(g, 14, -54, 19 * s, '#ffffff', a=.95)
            star4(g, -13, -44, 11 * abs(math.cos(t * 2.1)), '#fff3b8')
        else:
            g.circle(0, -12, 5, '#ffcf5a', line=2.5, ink=ink)


def _ring(x, y, r):
    import skia
    p = skia.Path()
    p.addCircle(x, y, r)
    return p


def bear(g, t, L, held=False, **_):
    C = tinted(L)
    ink = C(INK)
    f, m = C('#c98f5c'), C('#ffe6c4')
    if not held:
        drop_shadow(g, L, 62)
        g.c.translate(0, -58)
    with g.at(0, 0, math.sin(t * 1.8) * 1.5):
        for d in (-1, 1):
            g.oval(d * 40, 44, 25, 20, tone(f, -.06), line=OL, ink=ink, rot=d * 18)
            g.oval(d * 44, 45, 11, 9, m)
        g.oval(0, 14, 45, 46, rad((-12, 0), 62, (0, tone(f, .24)), (1, tone(f, -.12))), line=OL, ink=ink)
        g.oval(0, 20, 26, 28, m, a=.9)
        for d in (-1, 1):
            g.oval(d * 48, 2, 15, 26, f, line=OL, ink=ink, rot=-d * 32)
            g.circle(d * 38, -94, 19, f, line=OL, ink=ink)
            g.circle(d * 38, -94, 9, C('#f0a99a'))
        g.oval(0, -58, 53, 47, rad((-16, -76), 80, (0, tone(f, .28)), (1, tone(f, -.10))), line=OL, ink=ink)
        g.oval(0, -43, 24, 19, m)
        g.oval(0, -52, 8, 6, ink)
        g.curve([(-9, -40), (-4, -35), (0, -40), (4, -35), (9, -40)], 3.4, ink)
        for d in (-1, 1):
            g.circle(d * 21, -66, 6, ink)
            g.circle(d * 21 - 2, -68.5, 2.2, '#ffffff')
            g.circle(d * 33, -50, 8, C('#ff9a94'), a=.55)
        bow(g, 0, -14, 21, C('#ef5d78'), ink, OL * .8)


def scarf(g, t, L, held=False, wrap=0., **_):
    """Khăn len: cầm rủ (wrap 0) hoặc cuộn quàng cổ (wrap 1)."""
    C = tinted(L)
    ink, c, c2 = C(INK), C('#e9574f'), C('#ffe9dc')
    sw = math.sin(t * 2.0) * 5

    def band(pts, w):
        p = spline(pts)
        g.stroke(p, w + OL * 2, ink, cap='butt')
        g.stroke(p, w, c, cap='butt')
        n = len(pts)
        for i in range(n - 1):
            for u in (.25, .75):
                a, b = pts[i], pts[i + 1]
                x, y = lerp(a[0], b[0], u), lerp(a[1], b[1], u)
                d = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
                with g.at(x, y, d):
                    g.rect(-4, -w / 2, 8, w, c2)
        a, b = pts[-2], pts[-1]
        d = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
        with g.at(b[0], b[1], d):
            for k in range(5):
                y = (k - 2) * w * .21
                g.line([(0, y), (17 + 3 * math.sin(t * 3 + k), y)], 7, ink)
                g.line([(0, y), (16 + 3 * math.sin(t * 3 + k), y)], 3.4, c2)
    if wrap > .5:
        band([(18, 6), (24 + sw, 60), (18 + sw * 1.5, 118)], 34)
        g.rect(-64, -20, 128, 38, vol(-64, 64, c, .2), r=19, line=OL, ink=ink)
        for x in (-42, -21, 0, 21, 42):
            g.line([(x - 5, -17), (x + 5, 15)], 6, c2, a=.9)
    else:
        band([(-20, -6), (-30 + sw * .4, 60), (-24 + sw, 132)], 36)
        band([(16, -8), (22 + sw * .5, 70), (14 + sw * 1.2, 158)], 36)
        g.blob([(-42, -14), (0, -26), (40, -14), (34, 14), (0, 8), (-38, 14)], c, OL, ink)


def balloon(g, t, L, held=False, **_):
    C = tinted(L)
    ink, c = C(INK), C('#ff5d7a')
    x, y = 26 * math.sin(t * 1.1), -330 + 9 * math.sin(t * 1.7)
    g.curve([(0, 18), (4, -60), (x * .35 - 9 * math.sin(t * 1.4), -160), (x * .8, y + 92)], 3.4, C('#6b6380'))
    with g.at(x, y, 6 * math.sin(t * 1.1 + .5)):
        g.poly([(-9, 98), (9, 98), (0, 82)], tone(c, -.15), OL * .8, ink)
        from engine.draw import HEART
        with g.at(0, 0, 0, 92):
            g.fill(HEART, rad((-.35, -.45), 1.9, (0, tone(c, .42)), (.4, c), (1, tone(c, -.28))))
            g.stroke(HEART, OL / 92, ink)
        g.oval(-42, -44, 13, 22, '#ffffff', a=.7, rot=32)
        g.oval(-58, -14, 6, 9, '#ffffff', a=.55, rot=10)


def cake(g, t, L, held=False, lit=1., **_):
    C = tinted(L)
    ink = C(INK)
    if not held:
        drop_shadow(g, L, 104)
        g.c.translate(0, -16)
    g.oval(0, 4, 104, 14, C('#ffffff'), line=OL, ink=ink)
    g.rect(-80, -66, 160, 68, vol(-80, 80, C('#ffd9c2'), .16), r=14, line=OL, ink=ink)
    g.rect(-80, -40, 160, 13, C('#ef7f8f'))
    pts = [(-84, -72)] + [(-84 + 21 * i, -44 + (12 if i % 2 else -4)) for i in range(9)] + [(84, -72), (60, -88), (0, -92), (-60, -88)]
    g.blob(pts, lin((0, -92), (0, -30), (0, '#fff8f0'), (1, C('#ffe3e3'))), OL, ink)
    for i in range(5):
        x = -56 + i * 28
        g.circle(x, -80 - 4 * math.sin(math.pi * i / 4), 9.5, C('#e83f5b'), line=3, ink=ink)
        g.oval(x - 3, -84, 2.4, 3.4, '#ffffff', a=.8)
    for i, x in enumerate((-32, 0, 32)):
        g.rect(x - 5, -134, 10, 48, C(('#7cc7c0', '#ffcf5a', '#b79cf0')[i]), r=3, line=3, ink=ink)
        if lit > .05:
            f = 1 + .14 * math.sin(t * 17 + i * 2) + .08 * math.sin(t * 29 + i)
            g.glow(x, -150, 74 * lit, '#ffb54a', a=.55 * lit)
            with g.at(x, -138, 5 * math.sin(t * 7 + i), sx=lit, sy=lit * f):
                g.blob([(0, 2), (-8, -9), (0, -31), (8, -9)], '#ff9b3d')
                g.blob([(0, 0), (-4, -7), (0, -19), (4, -7)], '#fff0a8')


def photo(g, t, L, held=False, **_):
    C = tinted(L)
    ink = C(INK)
    if not held:
        drop_shadow(g, L, 66)
        g.c.translate(0, -64)
    g.rect(-60, -66, 120, 132, vol(-60, 60, C('#d79a5b'), .2), r=8, line=OL, ink=ink)
    g.rect(-46, -52, 92, 104, lin((0, -52), (0, 52), (0, C('#bfe6f0')), (1, C('#ffe2c9'))), r=3, line=3, ink=ink)
    g.rect(-46, 26, 92, 26, C('#9ccf8a'))
    for x, c, hair, r in ((-17, '#2f9a94', '#43364f', 17), (19, '#f27d72', '#7a4658', 16)):
        g.line([(x, 22), (x, 46)], 17, C(c))
        g.circle(x, 4, r + 3, C(hair))
        g.circle(x, 7, r - 1, C('#fff2df'))
        for d in (-1, 1):
            g.curve([(x + d * 6 - 3, 7), (x + d * 6, 4), (x + d * 6 + 3, 7)], 2.4, ink)
        g.curve([(x - 4, 13), (x, 16), (x + 4, 13)], 2.4, ink)
    g.heart(1, -32, 10, C('#ef5d78'))
    g.poly([(-46, -52), (-18, -52), (-46, 8)], '#ffffff', a=.22)


def jar(g, t, L, held=False, glow=1., **_):
    C = tinted(L)
    ink = C(INK)
    if not held:
        drop_shadow(g, L, 52)
        g.c.translate(0, -58)
    if glow > .02:
        g.glow(0, 4, 130, '#ffd97a', a=.55 * glow * (1 + .1 * math.sin(t * 2.7)))
    g.rect(-46, -44, 92, 102, '#dff2f5', r=24, a=.42)
    from engine.fx import star4
    for i in range(16):
        a = i * 2.39996
        r = 7 + 24 * math.sqrt((i + .5) / 16)
        x, y = math.cos(a) * r * 1.12, 26 + math.sin(a) * r * .86
        c = ('#ff8fa3', '#ffcf5a', '#8fd3cc', '#b79cf0', '#ffffff')[i % 5]
        s = 11.5
        pts = [(x + (s if k % 2 == 0 else s * .55) * math.sin(k * math.pi / 5 + i), y - (s if k % 2 == 0 else s * .55) * math.cos(k * math.pi / 5 + i)) for k in range(10)]
        g.poly(pts, c if glow > .5 else C(c), 2.4, ink)
        tw = max(0., math.sin(t * 3 + i * 1.7))
        if glow > .1 and i % 4 == 0:
            star4(g, x, y, 13 * tw, '#ffffff', a=glow * .9)
    g.rect(-46, -44, 92, 102, '#ffffff', r=24, a=.10, line=OL, ink=ink)
    g.curve([(-33, -26), (-36, 10), (-31, 38)], 6.5, '#ffffff', a=.75)
    g.rect(-40, -66, 80, 26, vol(-40, 40, C('#d79a5b'), .22), r=7, line=OL, ink=ink)
    g.curve([(-42, -36), (0, -31), (42, -36)], 5, C('#ef5d78'))
    bow(g, 0, -33, 15, C('#ef5d78'), ink, 3)


prp('PRP-001', 'Bó hoa hồng gói giấy', bouquet, use='Tặng, giấu sau lưng rồi chìa ra. bloom 0..1 nở dần.', tags=('hoa', 'quà'), states='bloom')
prp('PRP-002', 'Một nhành hồng', rose, use='Tỏ tình giản dị; wilt 1 là héo vì chờ quá lâu.', tags=('hoa',), states='wilt')
prp('PRP-005', 'Thư tay', letter, use='Thư tình, thư xin lỗi; open 0..1 rút thư khỏi phong bì.', tags=('thư', 'yêu xa'), states='open, heart')
prp('PRP-006', 'Hộp quà thắt nơ', gift, use='Quà bất ngờ; open 0..1 bật nắp, tim bay ra.', tags=('quà',), states='open, glow')
prp('PRP-010', 'Gấu bông', bear, use='Ôm thay người yêu lúc nhớ, quà làm lành.', tags=('quà', 'nhớ'))
prp('PRP-011', 'Khăn len đỏ', scarf, use='Quàng cho nhau; wrap 0 cầm, 1 quấn cổ.', tags=('mùa đông', 'chăm sóc'), states='wrap')
prp('PRP-013', 'Hộp nhẫn', ringbox, use='Cầu hôn; open 0..1.', tags=('cầu hôn',), states='open')
prp('PRP-015', 'Bóng bay trái tim', balloon, use='Hẹn hò, sinh nhật; dây và bóng tự đong đưa.', tags=('vui',))
prp('PRP-016', 'Bánh sinh nhật có nến', cake, use='Sinh nhật, kỷ niệm; lit 1 cháy, 0 đã thổi tắt.', tags=('kỷ niệm',), states='lit', grip='sàn')
prp('PRP-017', 'Khung ảnh hai đứa', photo, use='Hồi tưởng, bàn làm việc của người ở xa.', tags=('hồi tưởng',), grip='sàn')
prp('PRP-024', 'Hũ sao giấy phát sáng', jar, use='Quà tự làm, mỗi ngôi sao một ngày nhớ; glow 0..1.', tags=('quà', 'yêu xa'), states='glow', grip='sàn')
