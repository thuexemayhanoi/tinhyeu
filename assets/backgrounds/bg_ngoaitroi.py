"""Bối cảnh ngoài trời. Mỗi nơi có bảng màu, giờ trong ngày và nguồn sáng riêng."""
from .kit import *

SANG = Light(dx=-.6, dy=-.8, rim='#fff3cf', rim_k=.55, shadow='#3f4f3a', shadow_a=.26)
CHIEU = Light(dx=.75, dy=-.45, rim='#ffd08a', rim_k=.85, tint=(1., .945, .87), shadow='#5a2f4a', shadow_a=.34, shadow_len=.48)
DEM = Light(dx=.5, dy=-.7, rim='#ffcf8a', rim_k=.70, tint=(.94, .88, .93), lift=.04, shadow='#120f2c', shadow_a=.42, halo='#ffbf80', halo_a=.12)
TRANG = Light(dx=.6, dy=-.7, rim='#c6d6ff', rim_k=.75, tint=(.88, .89, 1.), lift=.08, shadow='#0d1230', shadow_a=.42, halo='#93a8ff', halo_a=.14)


@bg('BG-001', 'Công viên hoa mùa xuân', loop=True, amb='SFX-035', floor='SFX-003', use='Hẹn đầu, đi dạo, tỏ tình ban ngày.', tags=('hẹn hò', 'xuân'), light=SANG, spots=dict(bench=820, tree=240))
def _():
    def sky(g):
        band(g, Y0, 1300, (0, '#9fd3f0'), (.5, '#cfeaf3'), (1, '#fff2dd'))
        g.glow(180, 260, 620, '#fff3c4', .7)
        for x, y, s, k in ((760, 330, 170, 1), (120, 520, 120, 2), (1240, 480, 190, 3), (-240, 330, 150, 4)):
            cloud(g, x, y, s, seed=k, a=.92)

    def far(g):
        hills(g, 1010, 40, '#b9dcc0', 1)
        for i in range(17):
            bush(g, X0 + 70 + i * 145, 1130, 210, 120 + (i * 37) % 70, mix('#9ccaa0', '#c8dfb4', (i % 3) / 2), i)
        hills(g, 1120, 14, '#a9d39a', 2)

    def mid(g):
        for x, s, k in ((-260, 560, 11), (430, 470, 12), (1010, 540, 13), (1560, 600, 14)):
            tree(g, x, 1235, s, ('#e58fb0', '#f6b3c9', '#ffd9e4'), '#8b6656', k, '#ffe6ee')
        g.rect(X0, 1195, WW, 200, lin((0, 1195), (0, 1395), (0, '#93c982'), (1, '#86bf76')))
        bench_far(g, 640, 1255, 230)
        flowers(g, 1215, 1290, 70, ('#ffffff', '#ffd1e0', '#fff0a8'), 5, s=.8)

    def ground(g):
        band(g, 1285, Y1, (0, '#8bc47a'), (.4, '#79b56b'), (1, '#5f9d5c'))
        p = spline([(X0 - 60, 1470), (200, 1395), (620, 1420), (1100, 1372), (X1 + 60, 1400), (X1 + 60, 1660), (1200, 1640), (600, 1700), (100, 1665), (X0 - 60, 1740)], True)
        g.fill(p, lin((0, 1380), (0, 1720), (0, '#f0dcb8'), (1, '#dcc096')))
        g.stroke(p, 9, '#6fa862', a=.5)
        r = g.rng('sỏi')
        for _ in range(120):
            x, y = r.uniform(X0, X1), r.uniform(1430, 1650)
            g.oval(x, y, r.uniform(3, 9), r.uniform(2, 4), r.choice(('#e6cfa4', '#cfae80', '#fbeccb')), a=.7)
        for x, y, w in ((260, 1530, 260), (980, 1500, 300), (560, 1640, 200)):
            g.oval(x, y, w, 26, '#6c8f5b', a=.16, blur=8)
        grass(g, 1310, 1400, 260, '#6fae63', 1)
        grass(g, 1700, 2040, 420, '#5a9a57', 2, (30, 70))
        flowers(g, 1720, 2020, 60, ('#ffffff', '#ff9fbc', '#ffe07a'), 8, s=1.6)

    def front(g):
        for x, k in ((-120, 1), (1180, 2)):
            for i in range(5):
                bush(g, x + i * 60 - 120, 2080, 260, 260 + 40 * (i % 2), '#4f9156', 30 + i + k, '#ffb3cb')
    return [Layer(0., sky), Layer(.22, far), Layer(.55, mid), Layer(1., ground, lambda g, t: drift(g, t, 26, ('#ffc3d6', '#ffe1ea', '#f59ab8'), 'cánh hoa', 1, 60, 34, 9)), Layer(1.3, front, soft=7, front=True)]


@bg('BG-003', 'Phố cổ nắng ban mai', amb='SFX-034', floor='SFX-002', use='Đi dạo, đón nhau, ăn sáng, chờ xe.', tags=('hẹn hò', 'Hà Nội'), light=SANG, spots=dict(door=300))
def _():
    def sky(g):
        band(g, Y0, 1300, (0, '#a9d6ec'), (.6, '#e2f0ea'), (1, '#fff0d2'))
        cloud(g, 300, 260, 150, seed=2)
        cloud(g, 980, 180, 190, seed=5)
        g.glow(980, 120, 700, '#fff0c0', .6)

    def far(g):
        for i, (w, h, c) in enumerate(((230, 760, '#e9d3b0'), (190, 660, '#dcc3a8'), (240, 820, '#eed9b6'), (210, 700, '#d9cbb8'), (230, 780, '#efd2a6'), (200, 640, '#e2c5a5'), (230, 760, '#ead7bd'), (210, 700, '#dcc7a6'), (240, 780, '#ecd4ac'), (240, 700, '#e0ccb4'))):
            house(g, X0 + i * 236, 1230, w, h, tone(c, .22), floors=3, cols=2, roof='#d2977c' if i % 2 else None, shut='#a8c0b4', seed=i, door=False, balcony=False)

    def mid(g):
        g.rect(X0, 1000, WW, 420, '#b79c7f')
        S = (('#f2c14e', '#4f8f83', '#c9694f', '#e4684f', 'Phở'), ('#f6e0b8', '#7a9a6a', None, '#5aa39a', 'Hoa'), ('#e79a6b', '#4d7f8f', '#b65f4a', '#f0b54a', 'Bánh'), ('#f3cf73', '#5f8f6f', None, '#d96f6a', 'Trà'), ('#eadcc4', '#8a6f9a', '#c9745a', '#6aa58c', 'Sách'), ('#f0b768', '#4f8f83', None, '#e4684f', 'Chè'), ('#f2d9a0', '#5f8f9f', '#c9694f', '#7fae6a', 'Kem'))
        for i, (c, sh, rf, aw, sg) in enumerate(S):
            house(g, X0 - 20 + i * 340, 1330, 330, 1000 + (i % 3) * 80, c, floors=3, cols=2, roof=rf, shut=sh, seed=20 + i, awn=aw, sign=sg)
        wires(g, 520, 3)
        for x in (330, 1370):                              # giàn hoa giấy
            r = g.rng(x)
            for _ in range(130):
                X, Y = r.gauss(x, 90), r.gauss(690, 90)
                g.circle(X, Y, r.uniform(7, 15), r.choice(('#e64f8a', '#ff7fae', '#c93f78', '#5b9a5c')), a=.92)

    def ground(g):
        g.rect(X0, 1318, WW, 62, lin((0, 1318), (0, 1380), (0, '#d9c7ae'), (1, '#c3ae95')))
        g.rect(X0, 1376, WW, 14, '#9c8b7c')
        pavers(g, 1388, '#cdb79d', seed=3)
        g.poly([(X0, 1388), (700, 1388), (300, Y1), (X0, Y1)], '#7a5f6b', a=.10)
        for x in (-160, 960, 1500):
            plant(g, x, 1385, 92, x, '#b9674c')
        with g.at(720, 1384, 0, .8):                       # ghế nhựa quán cóc
            for d, c in ((0, '#5a8fd0'), (120, '#e0654f')):
                g.poly([(d, -90), (d + 80, -90), (d + 92, 0), (d + 78, 0), (d + 68, -70), (d + 12, -70), (d + 2, 0), (d - 12, 0)], c)
                g.rect(d - 5, -100, 90, 16, tone(c, .15), r=4)

    def front(g):
        for i in range(8):
            g.oval(-60 + i * 22, 120 + (i * 53) % 130, 92, 40, tone('#5b9a5c', -.1 + .05 * (i % 4)), rot=30 + i * 11)
            g.oval(1090 + i * 20, 60 + (i * 47) % 150, 92, 40, tone('#5b9a5c', -.1 + .05 * (i % 4)), rot=-30 - i * 11)
    return [Layer(0., sky), Layer(.35, far), Layer(.75, mid), Layer(1., ground, lambda g, t: drift(g, t, 7, ('#ff8fb4', '#e64f8a'), 'cánh hoa', 3, 48, 24, 8)), Layer(1.35, front, soft=8, front=True)]


@bg('BG-004', 'Phố đèn lồng đêm', loop=True, amb='SFX-034', floor='SFX-002', use='Hẹn tối, đi chơi lễ, tỏ tình.', tags=('hẹn hò', 'lãng mạn'), light=DEM, vignette=.24, time='đêm')
def _():
    def sky(g):
        band(g, Y0, 1300, (0, '#17193f'), (.55, '#3a2f63'), (1, '#8a4f6b'))
        stars(g, 150, 700, 4)
        moon(g, 830, 260, 52)

    def far(g):
        for i in range(10):
            house(g, X0 + i * 236, 1240, 226, 620 + (i * 97) % 200, mix('#4a3d68', '#6b4a6c', (i % 4) / 3), floors=3, cols=3, roof='#3b2f55' if i % 2 else None, trim='#5d4d78', shut='#3d4468', lit=.55, seed=40 + i, door=False, balcony=False)

    def mid(g):
        g.rect(X0, 1000, WW, 420, '#3b2c4a')
        S = (('#7a5a63', '#3f5f6a', '#5a3b4a'), ('#8f6a55', '#48636b', None), ('#6b5273', '#5a7468', '#4c3449'), ('#93715a', '#3f5f6a', None), ('#75566a', '#4f6a72', '#58394a'), ('#8a6458', '#48636b', None), ('#6f5674', '#3f5f6a', '#4c3449'))
        for i, (c, sh, rf) in enumerate(S):
            house(g, X0 - 20 + i * 340, 1330, 330, 940 + (i % 3) * 90, c, floors=3, cols=2, roof=rf, trim='#b08b78', shut=sh, lit=.62, seed=60 + i, awn=('#b5483f', '#3f7a74', '#c98a3f')[i % 3])

    def ground(g):
        g.rect(X0, 1320, WW, 66, '#5a4658')
        pavers(g, 1384, '#5b4a62', seed=6, wet='#ffb46a')
        for x in range(-300, 1900, 260):
            pool(g, x, 1440 + (x % 3) * 30, 250, '#ff9c5a', .34)
        people(g, (-290, -160, 1400, 1540, 1760), 1400, 330, '#2d2545', .75, 4)

    def lights(g, t):
        cols = ('#f2574a', '#f7a13f', '#f27fa0', '#6fc1b0', '#f2574a', '#ffce5a', '#b38bf0')
        for row, (y, sg, r) in enumerate(((330, 60, 34), (560, 74, 42))):
            q = [(X0 + i * 156 + row * 70, y + math.sin(i * .9 + row) * 26) for i in range(16)]
            g.curve(q, 3, '#2a2342', a=.8)
            for i, (x, yy) in enumerate(q):
                lantern(g, x, yy + 44, r * (1 + .12 * (i % 3)), cols[(i * 3 + row) % 7], .9 + .1 * math.sin(t * 2 + i), 44, t, i)

    def front(g):
        for x, y, r, c in ((-70, 150, 96, '#e8483f'), (1290, 210, 104, '#f29a3a')):
            g.glow(x, y, r * 2.4, c, .5)
            g.oval(x, y, r, r * .84, c)
    return [Layer(0., sky), Layer(.30, far), Layer(.72, mid), Layer(1., ground), Layer(.86, None, lights), Layer(1.4, front, soft=14, front=True)]


@bg('BG-008', 'Mái hiên phố mưa', amb='SFX-033', floor='SFX-002', use='Trú mưa, che ô, chia tay hoặc làm lành dưới mưa.', tags=('mưa', 'buồn', 'làm lành'), vignette=.22, time='chiều mưa',
    light=Light(dx=.3, dy=-.9, rim='#dfe8f5', rim_k=.45, tint=(.88, .92, .99), lift=.02, shadow='#1f2a44', shadow_a=.30, shadow_len=.18), spots=dict(eave=(100, 980)))
def _():
    def sky(g):
        band(g, Y0, 1300, (0, '#66748f'), (.6, '#93a3b8'), (1, '#c4cdd4'))
        for i in range(9):
            cloud(g, X0 + i * 270, 190 + (i * 67) % 150, 240, '#8594ab', '#6f7d97', .75, i)

    def far(g):
        for i in range(10):
            house(g, X0 + i * 236, 1240, 226, 640 + (i * 83) % 220, mix('#8494a8', '#a3a5b0', (i % 4) / 3), floors=3, cols=2, roof='#6f7790' if i % 2 else None, trim='#b9c3cf', shut='#5f7288', lit=.30, seed=80 + i, door=False, balcony=False)
        g.rect(X0, Y0, WW, 1500, '#aebccb', a=.22)

    def wall(g):
        g.rect(X0, 330, WW, 1100, lin((0, 330), (0, 1400), (0, '#7d8f8c'), (1, '#95a49b')))
        for k in range(18):
            g.rect(X0, 1130 + k * 14, WW, 2, '#6c7d7b', a=.35)
        g.rect(X0, 1120, WW, 14, '#5f706f')
        g.rect(300, 560, 480, 830, '#4c5a63', r=8)          # cửa cuốn đóng
        for k in range(24):
            g.rect(312, 574 + k * 34, 456, 28, lin((0, 574 + k * 34), (0, 602 + k * 34), (0, '#8b9aa5'), (1, '#6f7e8b')), r=2)
        for x in (-250, 1180):
            window(g, x, 600, 250, 380, lambda q, x=x: (q.rect(x, 600, 250, 380, lin((0, 600), (0, 980), (0, '#ffdf9c'), (1, '#f2b06b'))), plant(q, x + 80, 990, 100, x)), '#c5cbbf')
            g.glow(x + 125, 800, 420, '#ffc87a', .34)
        g.rect(836, 640, 120, 170, '#e9ddc4', r=4)
        g.text('MỞ CỬA', 896, 690, 24, '#8a5a4a', align='center')
        g.text('khi nắng lên', 896, 730, 20, '#8a5a4a', 'tay', 'center')
        g.heart(896, 772, 15, '#d9776a')
        lamp(g, 1040, 700, 10, '#4b5563', .8)

    def ground(g):
        g.rect(X0, 1384, WW, 160, lin((0, 1384), (0, 1544), (0, '#a9b0ae'), (1, '#8f9899')))
        for x in range(X0, X1, 190):
            g.line([(x, 1386), (x - 26, 1542)], 3, '#7a8486', a=.7)
        g.rect(X0, 1540, WW, 26, '#68727a')
        pavers(g, 1564, '#6b7688', seed=9, wet='#cfe0f2')
        for x, y, w in ((160, 1720, 230), (820, 1790, 300), (1500, 1690, 220), (-200, 1840, 190)):
            g.oval(x, y, w, w * .15, lin((0, y - 40), (0, y + 40), (0, '#b9c9dc'), (1, '#8a9bb2')), a=.75)
            g.oval(x - w * .2, y - 4, w * .4, w * .03, '#f4f8ff', a=.6)

    def eave(g):
        n = 26
        for i in range(n):
            x = X0 + i * WW / n
            g.poly([(x, 120), (x + WW / n, 120), (x + WW / n + (i - n / 2) * 3, 380), (x + (i - n / 2) * 3, 380)], '#c56a5a' if i % 2 else '#f0e2cf')
            g.circle(x + WW / n / 2 + (i - n / 2) * 3, 380, WW / n / 2, '#c56a5a' if i % 2 else '#f0e2cf')
        g.rect(X0, 100, WW, 30, '#7e4a48')
        g.rect(X0, 380, WW, 120, lin((0, 380), (0, 500), (0, '#1f2a44', .30), (1, '#1f2a44', 0)))

    def drops(g, t):
        r = g.rng('giọt')
        for i in range(44):
            x, o = X0 + i * 53 + r.uniform(-10, 10), r.random()
            u = (t * 1.5 + o) % 1
            g.oval(x, 420 + u * u * 1160, 3, 9 + 16 * u, '#e9f2ff', a=.75 * (1 - u * .4))

    def front(g, t):
        rain(g, t, 110, '#e6efff', .34, ground=1590, seed=2)
    return [Layer(0., sky), Layer(.3, far), Layer(.8, wall), Layer(1., ground), Layer(1., eave, drops), Layer(1.15, None, front, front=True)]


@bg('BG-009', 'Bờ hồ hoàng hôn', loop=True, amb='SFX-039', floor='SFX-002', use='Dạo hồ, ngồi ghế đá, tâm sự, nhớ nhau.', tags=('hẹn hò', 'nhớ nhung', 'Hà Nội'), light=CHIEU, vignette=.18, time='hoàng hôn', spots=dict(bench=540))
def _():
    def sky(g):
        band(g, Y0, 1060, (0, '#6a6fb0'), (.35, '#c583ae'), (.68, '#ffa37f'), (1, '#ffdc98'))
        g.glow(860, 900, 560, '#fff0b0', .85, core=.04)
        g.circle(860, 905, 74, '#fff6d0')
        for x, y, s, k in ((200, 480, 190, 1), (930, 390, 220, 2), (-260, 600, 200, 3), (1420, 560, 200, 4), (520, 660, 130, 5)):
            cloud(g, x, y, s, '#ffc9b0', '#d987a3', .78, k)

    def far(g):
        r = g.rng('thành phố')
        x = X0
        while x < X1:
            w, h = r.uniform(50, 130), r.uniform(40, 170)
            g.rect(x, 1010 - h, w, h + 30, '#a5688f', a=.55)
            x += w + r.uniform(-10, 20)
        for i in range(20):
            bush(g, X0 + i * 124, 1032, 190, 74 + (i * 41) % 40, '#8d5f86', i)
        g.rect(X0, 1026, WW, 420, lin((0, 1026), (0, 1420), (0, '#ffb98a'), (.4, '#d6869a'), (1, '#6f639d')))
        g.oval(545, 1112, 150, 24, '#6c4f78')                 # gò nhỏ và tháp cổ
        for k, (w, h) in enumerate(((120, 76), (92, 60), (62, 46))):
            y = 1104 - sum((76, 60, 46)[:k])
            g.rect(545 - w / 2, y - h, w, h, lin((545 - w / 2, 0), (545 + w / 2, 0), (0, '#8d6377'), (1, '#c98a80')))
            for i in range(3 - k):
                a = 545 + (i - (2 - k) / 2) * 36
                g.rect(a - 9, y - h * .68, 18, h * .68, '#5a3f63', r=8)
            g.poly([(545 - w / 2 - 12, y - h), (545 + w / 2 + 12, y - h), (545 + w / 2 - 8, y - h - 13), (545 - w / 2 + 8, y - h - 13)], '#6c4a64')
        g.poly([(521, 922), (569, 922), (545, 876)], '#6c4a64')
        bush(g, 465, 1118, 110, 60, '#6d5a7c', 91)
        bush(g, 635, 1118, 100, 50, '#6d5a7c', 92)

    def shine(g, t):
        water(g, 1040, 1400, t, '#fff0c0', 70, 3, cx=860, spread=90, a=.8)
        water(g, 1050, 1400, t, '#ffd9c0', 60, 4, a=.4)

    def shore(g):
        band(g, 1330, Y1, (0, '#a9808f'), (1, '#6d5577'))
        pavers(g, 1372, '#c69a92', seed=12)
        g.rect(X0, 1326, WW, 50, lin((0, 1326), (0, 1376), (0, '#e3b3a0'), (1, '#a87b86')))
        for x in range(X0 + 40, X1, 230):                   # lan can thấp
            g.rect(x, 1236, 26, 94, lin((x, 0), (x + 26, 0), (0, '#7b5a78'), (1, '#c98f8c')), r=4)
        for y in (1250, 1290):
            g.rect(X0, y, WW, 10, '#8a6680')
        g.poly([(600, 1376), (900, 1376), (1240, Y1), (420, Y1)], '#ffd9a0', a=.13)

    def willow(g, t):
        r = g.rng('liễu')
        for i in range(34):
            x = -150 + i * 15 if i < 17 else 920 + (i - 17) * 17
            L, s = r.uniform(360, 820), math.sin(t * .9 + i * .4) * 13
            q = [(x, 60 + r.uniform(0, 80)), (x + s * .3, 60 + L * .4), (x + s, 60 + L)]
            g.curve(q, 3, '#5d5a4a', a=.85)
            for k in range(int(L / 34)):
                u = (k + 1) / (L / 34)
                g.oval(x + s * u * u + (8 if k % 2 else -8), 60 + L * u, 5, 15, ('#6d7a4d', '#8f9a58', '#c9a45c')[k % 3], a=.92, rot=24 if k % 2 else -24)
    return [Layer(0., sky), Layer(.18, far, shine), Layer(1., shore), Layer(.92, None, willow)]


@bg('BG-010', 'Sân ga tiễn người', amb='SFX-040', floor='SFX-002', use='Chia tay, đón nhau, yêu xa.', tags=('yêu xa', 'chia tay'), time='sáng sớm', vignette=.18,
    light=Light(dx=.7, dy=-.6, rim='#ffe3b8', rim_k=.65, tint=(.98, .96, .97), shadow='#38324f', shadow_a=.30), spots=dict(door=700))
def _():
    def sky(g):
        band(g, Y0, 1300, (0, '#b7c8dc'), (.6, '#f0dfd2'), (1, '#ffe6bd'))
        g.glow(980, 700, 700, '#fff0c4', .8)

    def far(g):
        hills(g, 1040, 26, '#b9c4cc', 6)
        for i in range(12):
            g.rect(X0 + i * 200, 860 + (i * 61) % 90, 150, 300, '#c4c9d2', a=.75)
        for x in range(X0, X1, 330):
            g.rect(x, 560, 12, 600, '#8d95a8')
            g.rect(x - 60, 600, 132, 9, '#8d95a8')
        wires(g, 610, 5, '#8d95a8', 3)

    def train(g):
        g.rect(X0, 1300, WW, 60, '#5a5a6e')
        for k in range(3):
            x = X0 - 40 + k * 830
            g.rect(x, 700, 800, 620, lin((0, 700), (0, 1320), (0, '#4f86a6'), (.5, '#3f7596'), (1, '#305d7c')), r=26)
            g.rect(x, 700, 800, 60, '#e9eef2', r=26)
            g.rect(x, 1110, 800, 46, '#f0c25a')
            g.rect(x, 1160, 800, 8, '#dfe7ec')
            for i in range(3):
                X = x + 60 + i * 165 + (190 if i > 1 else 0)
                g.rect(X - 8, 812, 146, 196, '#dfe7ec', r=16)
                g.rect(X, 820, 130, 180, lin((X, 820), (X + 130, 1000), (0, '#ffe9b8'), (.5, '#f7c98a'), (1, '#c98f7a')), r=12)
                g.poly([(X + 20, 820), (X + 60, 820), (X + 10, 1000), (X, 1000), (X, 900)], '#ffffff', a=.25)
                people(g, (X + 65,), 1040, 150, '#6b5a78', .55, k * 9 + i)
            X = x + 408
            g.rect(X - 10, 790, 142, 530, '#2c5570', r=10)
            g.rect(X, 800, 122, 520, '#f7d9a0' if k == 1 else '#477b98', r=8)
            if k != 1:
                g.rect(X + 24, 830, 74, 170, '#cfe0ea', r=8)
            for w in (130, 670):
                g.circle(x + w, 1330, 46, '#3a3a4c')
                g.circle(x + w, 1330, 22, '#8a8aa0')

    def ground(g):
        pavers(g, 1372, '#c9bcb2', seed=15)
        g.rect(X0, 1360, WW, 18, '#a79a94')
        g.rect(X0, 1396, WW, 26, '#f2c94c')
        for x in range(X0, X1, 26):
            g.circle(x, 1409, 5, '#d9a93a')
        g.poly([(X0, 1420), (500, 1420), (100, Y1), (X0, Y1)], '#4a3f5c', a=.10)

    def roof(g):
        g.poly([(X0, Y0), (X1, Y0), (X1, 250), (X0, 250)], lin((0, Y0), (0, 250), (0, '#5a5f78'), (1, '#7a7f96')))
        for x in range(X0, X1, 120):
            g.line([(x, 250), (x + 60, 120), (x + 120, 250)], 7, '#4a4e66', a=.8)
        g.rect(X0, 240, WW, 20, '#454963')
        for x in (-130, 1210):
            g.rect(x - 22, 250, 44, 1130, lin((x - 22, 0), (x + 22, 0), (0, '#8a8fa6'), (1, '#575c76')))
            g.poly([(x - 130, 256), (x + 130, 256), (x + 22, 400), (x - 22, 400)], '#575c76')
        g.line([(470, 250), (470, 330)], 5, '#3c405a')
        g.line([(610, 250), (610, 330)], 5, '#3c405a')
        g.rect(410, 330, 260, 92, '#2c3f63', r=10)
        g.text('GA CHIA XA', 540, 368, 27, '#ffffff', align='center')
        g.text('Tàu 7:20 · Nơi có em', 540, 402, 21, '#ffd98a', 'thuong', 'center')

    def clock(g, t):
        g.line([(860, 250), (860, 320)], 6, '#3c405a')
        g.circle(860, 372, 54, '#fffaf0', line=8, ink='#3c405a')
        for k in range(12):
            a = k * math.pi / 6
            g.line([(860 + math.sin(a) * 42, 372 - math.cos(a) * 42), (860 + math.sin(a) * 47, 372 - math.cos(a) * 47)], 3, '#3c405a')
        g.line([(860, 372), (860 - 20, 372 + 18)], 6, '#3c405a')
        a = math.radians(120 + int(t) * 6)
        g.line([(860, 372), (860 + math.sin(math.radians(118)) * 38, 372 - math.cos(math.radians(118)) * 38)], 4, '#3c405a')
        g.line([(860, 372), (860 + math.sin(a) * 40, 372 - math.cos(a) * 40)], 2, '#e0533f')
        for i in range(7):                                   # hơi nước sớm mai
            u = (t * .16 + i / 7) % 1
            g.circle(X0 + 100 + i * 340 + u * 120, 1350 - u * 240, 60 + 130 * u, '#ffffff', a=.20 * math.sin(math.pi * u), blur=20)
    return [Layer(0., sky), Layer(.25, far), Layer(.80, train), Layer(1., ground), Layer(1., roof, clock)]


@bg('BG-011', 'Sân thượng đêm sao', loop=True, amb='SFX-038', floor='SFX-002', use='Tâm sự khuya, yêu xa gọi điện, cầu hôn, kỷ niệm.', tags=('lãng mạn', 'yêu xa'), light=TRANG, vignette=.24, time='đêm', spots=dict(rail=540))
def _():
    def sky(g):
        band(g, Y0, 1300, (0, '#0e1440'), (.5, '#2a2f74'), (.82, '#5f4d93'), (1, '#a86f9c'))
        with g.at(540, 420, -24):                            # dải ngân hà
            g.oval(0, 0, 1300, 150, rad((0, 0), 1300, (0, '#b9a8ff', .42), (1, '#b9a8ff', 0)), blur=30)
        stars(g, 420, 1000, 7)
        r = g.rng('sao lớn')
        for _ in range(16):
            x, y, s = r.uniform(X0, X1), r.uniform(0, 640), r.uniform(5, 11)
            g.line([(x - s, y), (x + s, y)], 1.8, '#ffffff', a=.9)
            g.line([(x, y - s), (x, y + s)], 1.8, '#ffffff', a=.9)
        moon(g, 230, 300, 64)

    def shoot(g, t):
        u = (t / 5.5 + .55) % 1
        if u < .10:
            k = u / .10
            x, y = 940 - 520 * k, 180 + 230 * k
            g.stroke(poly([(x, y), (x + 150 * (1 - k * .4), y - 66 * (1 - k * .4))], False), 5, lin((x, y), (x + 150, y - 66), (0, '#ffffff', 1), (1, '#ffffff', 0)), a=math.sin(math.pi * k))
        r = g.rng('nháy')
        for i in range(26):
            g.circle(r.uniform(X0, X1), r.uniform(Y0, 760), 2.8, '#ffffff', a=max(0, math.sin(t * r.uniform(1.4, 3.2) + i)) * .9)

    def city(g):
        for lay, (c, y, hh) in enumerate((('#4b4283', 1130, 300), ('#2f2c61', 1200, 420))):
            r = g.rng(f'nhà {lay}')
            x = X0
            while x < X1:
                w, h = r.uniform(80, 190), r.uniform(.4, 1) * hh
                g.rect(x, y - h, w, h + 160, c)
                if r.random() < .3:
                    g.line([(x + w / 2, y - h), (x + w / 2, y - h - 60)], 4, c)
                for a in range(int(w // 24)):
                    for b in range(int(h // 30)):
                        if r.random() < .34:
                            g.rect(x + 8 + a * 24, y - h + 12 + b * 30, 11, 15, r.choice(('#ffd68a', '#ffbf6e', '#fff0c0', '#9fc4ff')), a=.55 + .4 * lay)
                x += w + r.uniform(0, 14)
        g.rect(X0, 1080, WW, 180, lin((0, 1080), (0, 1260), (0, '#ff9f8a', 0), (1, '#ff9f8a', .22)))

    def ground(g):
        planks(g, 1330, '#5b4f78', n=22, seed=3, shine='#ffcf8a')
        g.rect(X0, 1250, WW, 90, '#3a3464')
        g.rect(X0, 1236, WW, 20, '#6a5f96')
        for x in range(X0 + 30, X1, 96):
            g.rect(x, 1060, 8, 180, '#6a5f96')
        g.rect(X0, 1048, WW, 14, '#8579b5', r=5)
        for x, s in ((-230, 130), (-90, 90), (1190, 110), (1330, 150), (1480, 100)):
            plant(g, x, 1392, s, x, '#a9685c', '#4c8a7a')
        with g.at(930, 1392):                                # chăn và gối ngồi ngắm sao
            g.blob([(0, 0), (30, -46), (130, -52), (170, -8), (150, 6), (20, 8)], '#d97a86')
            g.curve([(26, -30), (90, -40), (150, -26)], 5, '#f6b6a8')
        for x in (150, 930):
            pool(g, x, 1500, 420, '#ffb56a', .24)

    def lights(g, t):
        for x in (-260, 330, 900, 1500):
            g.rect(x - 7, 520, 14, 820, '#4a4378')
        bulbs(g, [(-560, 470), (-260, 530), (330, 530), (900, 530), (1500, 530), (2000, 480)], t, n=14, sag=88, r=11)
    return [Layer(0., sky, shoot), Layer(.28, city), Layer(1., ground), Layer(.95, None, lights)]


@bg('BG-012', 'Biển bình minh', loop=True, amb='SFX-037', floor='SFX-003', use='Đi biển, bắt đầu lại, hồi tưởng, cầu hôn.', tags=('hẹn hò', 'làm lành'), time='bình minh', vignette=.12,
    light=Light(dx=-.7, dy=-.5, rim='#ffe0a8', rim_k=.80, tint=(1., .965, .93), shadow='#8a5a62', shadow_a=.26, shadow_len=.46))
def _():
    def sky(g):
        band(g, Y0, 1100, (0, '#8fb7e0'), (.42, '#f3c5cf'), (.75, '#ffd7a8'), (1, '#fff1c0'))
        g.glow(300, 930, 640, '#fff6c8', .95, core=.05)
        g.circle(300, 950, 84, '#fffbe6')
        for x, y, s, k in ((860, 420, 240, 1), (120, 340, 180, 2), (1420, 600, 220, 3), (560, 640, 150, 4), (-280, 560, 190, 5)):
            cloud(g, x, y, s, '#fff0ea', '#f2b6b8', .85, k)
        for x, y in ((640, 520), (700, 495), (742, 540)):
            g.curve([(x - 22, y - 8), (x - 8, y - 13), (x, y), (x + 8, y - 13), (x + 22, y - 8)], 4, '#7a6a86', a=.8)

    def sea(g):
        g.poly([(X0, 1000), (X0, 930), (-300, 900), (-150, 935), (-20, 985), (30, 1000)], '#a99cc4', a=.8)
        g.poly([(1260, 1000), (1400, 930), (1560, 890), (1700, 930), (X1, 900), (X1, 1000)], '#a99cc4', a=.8)
        band(g, 996, 1420, (0, '#ffd7a8'), (.22, '#8fc4d0'), (.65, '#4fa3b8'), (1, '#7fc7c9'))

    def shine(g, t):
        water(g, 1002, 1300, t, '#fffbe0', 80, 5, cx=300, spread=80, a=.9)
        water(g, 1020, 1320, t, '#ffffff', 70, 6, a=.35)
        with g.at(880 + t * 5, 1036):
            g.poly([(-56, 0), (56, 0), (38, 20), (-38, 20)], '#a5605c')
            g.poly([(-4, -8), (-4, -118), (54, -8)], '#ffffff')
            g.poly([(-12, -8), (-12, -96), (-48, -8)], '#ffe0c8')

    def beach(g):
        band(g, 1400, Y1, (0, '#f0d2a4'), (.4, '#f6dcb0'), (1, '#dfb985'))
        r = g.rng('cát')
        for _ in range(320):
            x, y = r.uniform(X0, X1), r.uniform(1440, Y1)
            g.oval(x, y, r.uniform(2, 9), r.uniform(1.4, 3), r.choice(('#e2bd88', '#fff0cd', '#d3a873')), a=.6)
        for k in range(9):
            y = 1560 + k * 56
            g.curve([(X0, y), (0, y + 14), (400, y - 8), (900, y + 12), (1400, y - 6), (X1, y + 8)], 4, '#e3bf8b', a=.55)
        for x, y, c in ((130, 1680, '#ffb3a0'), (900, 1740, '#fff3e0'), (1330, 1650, '#ffd1b8'), (-160, 1800, '#fff3e0')):
            for i in range(5):
                a = math.radians(-150 + i * 30)
                g.line([(x, y), (x + math.cos(a) * 26, y + math.sin(a) * 26)], 13, c)
            g.circle(x, y + 2, 7, tone(c, -.15))

    def foam(g, t):
        for k in range(3):
            u = (t * .17 + k / 3) % 1
            y = 1300 + 170 * math.sin(math.pi * u) ** .8 if u < .5 else 1300 + 170 * math.sin(math.pi * u) ** 1.4
            q = [(X0 - 40 + i * 130, y + math.sin(i * .9 + k * 2 + t * .5) * 14) for i in range(20)]
            p = spline(q)
            p.lineTo(X1 + 100, 1290)
            p.lineTo(X0 - 100, 1290)
            p.close()
            g.fill(p, '#8fd0cf', a=.55 * math.sin(math.pi * u))
            g.curve(q, 13, '#ffffff', a=.88 * math.sin(math.pi * u))

    def front(g, t):
        palm(g, 1240, 2120, 1900, '#3f8a72', '#7d5c4c', -.18, t)
    return [Layer(0., sky), Layer(.14, sea, shine), Layer(1., beach, foam), Layer(1.25, None, front, front=False)]


@bg('BG-013', 'Cầu sắt chiều gió', loop=True, amb='SFX-039', floor='SFX-002', use='Dạo cầu, khóa tình yêu, chia tay, nhớ nhau.', tags=('nhớ nhung', 'chia tay', 'Hà Nội'), light=CHIEU, vignette=.18, time='chiều')
def _():
    def sky(g):
        band(g, Y0, 1250, (0, '#5f7fb8'), (.4, '#a9a3c9'), (.72, '#f7b795'), (1, '#ffe0a0'))
        g.glow(230, 960, 520, '#fff0b4', .85, core=.05)
        g.circle(230, 965, 62, '#fff7d6')
        for x, y, s, k in ((800, 330, 230, 1), (60, 500, 170, 2), (1400, 460, 210, 3), (520, 690, 130, 4)):
            cloud(g, x, y, s, '#ffe0d0', '#c79bb5', .80, k)

    def river(g):
        for i in range(18):
            bush(g, X0 + i * 138, 1082, 210, 50 + (i * 31) % 34, '#7f8a86', i)
        band(g, 1072, 1420, (0, '#ffc896'), (.4, '#c99aa8'), (1, '#7a80ab'))
        g.poly([(620, 1130), (1100, 1108), (1500, 1124), (1300, 1160), (800, 1164)], '#9a9a76')
        grass(g, 1118, 1150, 120, '#a59c68', 4, (14, 30), 700, 1420)

    def shine(g, t):
        water(g, 1086, 1400, t, '#fff3c8', 70, 8, cx=230, spread=80, a=.8)
        water(g, 1090, 1400, t, '#ffe4d2', 50, 9, a=.34)

    def truss(g):
        c, d = '#ab7d79', '#91697a'
        top = lambda x: 560 - 150 * math.sin(math.pi * (((x - X0) % 780) / 780))      # vai giàn uốn cong theo từng nhịp
        n = 18
        X = [X0 + i * WW / n for i in range(n + 1)]
        for i in range(n):
            q = [((X[i], 1330), (X[i + 1], top(X[i + 1]))), ((X[i], top(X[i])), (X[i + 1], 1330))]
            for j, (u, v) in enumerate(q):
                g.line([u, v], 13 if j else 17, d if j else c)
                g.line([(u[0] - 4, u[1]), (v[0] - 4, v[1])], 3, '#e0a184', a=.6)
        for x in X:
            g.rect(x - 13, top(x), 26, 1330 - top(x), lin((x - 13, 0), (x + 13, 0), (0, '#c9978a'), (.5, c), (1, d)))
            g.rect(x - 28, top(x) - 20, 56, 44, d, r=5)
            for k in range(4):
                g.circle(x - 16 + (k % 2) * 32, top(x) - 8 + (k // 2) * 20, 4, '#e0a184')
        q = [(X0 + i * 26, top(X0 + i * 26)) for i in range(int(WW / 26) + 1)]
        g.line(q, 32, d)
        g.line([(x, y - 6) for x, y in q], 16, c)
        g.line([(x, y - 13) for x, y in q], 4, '#e0a184', a=.8)
        g.rect(X0, 1210, WW, 16, d)
        g.rect(X0, 1130, WW, 14, c)
        for x in range(X0, X1, 74):
            g.rect(x, 1130, 8, 210, d)
        r = g.rng('khóa')
        for i in range(22):                                 # ổ khóa tình yêu
            x, y, q = r.uniform(300, 980), r.uniform(1150, 1204), r.choice(('#f2b84b', '#e0655f', '#7fb0a8', '#d98fb0'))
            g.circle(x, y, 9, '#5a4a58')
            g.circle(x, y, 5, '#c79b90')
            g.rect(x - 12, y + 2, 24, 21, q, r=4)
            g.heart(x, y + 13, 5, tone(q, -.4))

    def ground(g):
        planks(g, 1336, '#a5806f', n=28, seed=8, shine='#ffdc9c')
        for k in range(6):
            x = -200 + k * 380
            g.poly([(x, 1336), (x + 70, 1336), (x + 260 + (x - 540) * .5, Y1), (x + 60 + (x - 540) * .5, Y1)], '#4a2f4a', a=.10)
    return [Layer(0., sky), Layer(.15, river, shine), Layer(.90, truss), Layer(1., ground, lambda g, t: drift(g, t, 6, ('#e0a05a', '#c9744a'), 'lá', 13, 26, 130, 9))]


@bg('BG-016', 'Bến xe buýt cuối ngày', amb='SFX-034', floor='SFX-002', use='Gặp tình cờ, chờ nhau, giận đứng hai đầu ghế, tiễn về.', tags=('gặp gỡ', 'giận dỗi'), vignette=.2, time='chạng vạng', spots=dict(bench=540, sign=970),
    light=Light(dx=-.2, dy=-.95, rim='#ffe6c0', rim_k=.6, tint=(.93, .91, .99), lift=.02, shadow='#211c44', shadow_a=.36, halo='#ffd9a0', halo_a=.08))
def _():
    def sky(g):
        band(g, Y0, 1300, (0, '#39407f'), (.5, '#8a6aa8'), (.85, '#f09a94'), (1, '#ffc79a'))
        stars(g, 60, 420, 9)
        for x, y, s, k in ((880, 420, 200, 1), (80, 560, 170, 2), (1380, 640, 190, 3)):
            cloud(g, x, y, s, '#d696b4', '#8a6aa8', .65, k)

    def far(g):
        for i in range(11):
            h = 460 + (i * 113) % 300
            x = X0 + i * 216
            g.rect(x, 1240 - h, 200, h, mix('#5b5390', '#7a5f98', (i % 3) / 2))
            r = g.rng(f'cao ốc{i}')
            for a in range(6):
                for b in range(int(h // 44)):
                    if r.random() < .4:
                        g.rect(x + 16 + a * 30, 1258 - h + b * 44, 17, 24, r.choice(('#ffd68a', '#ffc27a', '#cfe0ff')), a=.75)

    def road(g):
        g.rect(X0, 1225, WW, 160, lin((0, 1225), (0, 1385), (0, '#6a5f8c'), (1, '#544b78')))
        for x in range(X0, X1, 170):
            g.rect(x, 1300, 90, 7, '#e8d9c0', a=.55)
        for x, s, k in ((-190, 520, 3), (1290, 560, 4)):
            tree(g, x, 1330, s * 1.3, ('#4d5a7a', '#5f7088', '#7f8fa0'), '#4a3f5c', k)
        lamp(g, 1180, 1370, 700, '#3d3a5c', 1., -70)

    def shelter(g):
        pavers(g, 1372, '#8b829f', seed=18)
        g.rect(X0, 1352, WW, 24, '#a59cb8')
        pool(g, 540, 1500, 640, '#ffd9a0', .38)
        g.rect(130, 640, 820, 640, '#bcd3ea', r=6, a=.20)     # vách kính
        for x in (140, 410, 680, 940):
            g.rect(x - 7, 600, 14, 770, '#4d4a72')
        g.poly([(210, 660), (330, 660), (170, 1260), (150, 1260), (150, 900)], '#ffffff', a=.12)
        g.rect(430, 700, 230, 330, '#fff6e4', r=6)            # áp phích
        g.rect(442, 712, 206, 306, lin((0, 712), (0, 1018), (0, '#ff9eae'), (1, '#ffd59a')))
        g.heart(545, 830, 58, '#ffffff', a=.92)
        g.text('Về nhà nhé', 545, 950, 32, '#8a3f5a', 'tay', 'center')
        g.rect(180, 1212, 720, 24, '#d99a6a', r=6)
        g.rect(180, 1236, 720, 9, '#a76f52', r=3)
        for x in (230, 540, 850):
            g.rect(x - 8, 1240, 16, 134, '#4d4a72')
        g.poly([(80, 600), (1000, 600), (1030, 540), (50, 540)], lin((0, 540), (0, 600), (0, '#6b86c0'), (1, '#4d5f9a')))
        g.rect(50, 524, 980, 20, '#8fa6d8', r=5)
        g.rect(170, 600, 740, 12, '#fff2cf')
        g.rect(985, 420, 14, 960, '#4d4a72')
        g.circle(992, 400, 64, '#4f86d0', line=9, ink='#ffffff')
        g.rect(957, 372, 70, 44, '#ffffff', r=8)
        g.rect(964, 379, 56, 20, '#4f86d0', r=4)
        g.circle(973, 418, 8, '#ffffff')
        g.circle(1011, 418, 8, '#ffffff')

    def cars(g, t):
        for k, (v, c) in enumerate(((210, '#d9675f'), (-170, '#5f8fc0'))):
            x = X0 - 300 + ((t * abs(v) + k * 1300) % (WW + 700))
            x = x if v > 0 else X0 + X1 - x
            with g.at(x, 1338, 0, sx=.9 if v > 0 else -.9, sy=.9):
                g.blob([(-170, 0), (-172, -58), (-120, -72), (-70, -122), (60, -122), (110, -70), (166, -56), (170, 0)], c)
                g.poly([(-62, -72), (-40, -108), (-6, -108), (-6, -72)], '#ffe6b0')
                g.poly([(6, -72), (6, -108), (50, -108), (86, -72)], '#ffe6b0')
                g.circle(-100, 0, 30, '#2c2844')
                g.circle(104, 0, 30, '#2c2844')
                g.glow(230, -36, 150, '#fff0b8', .6)
    return [Layer(0., sky), Layer(.25, far), Layer(.8, road, cars), Layer(1., shelter)]


@bg('BG-018', 'Đường lá vàng mùa thu', loop=True, amb='SFX-039', floor='SFX-003', use='Hồi tưởng, chia tay, gặp lại người cũ, dạo thu.', tags=('hồi tưởng', 'thu', 'Hà Nội'), vignette=.16, time='chiều thu',
    light=Light(dx=.6, dy=-.7, rim='#ffe2a0', rim_k=.75, tint=(1., .965, .90), shadow='#6a3f3a', shadow_a=.28, shadow_len=.4))
def _():
    A = (('#c9743a', '#e79a42', '#f7c86a'), ('#c95f3f', '#e07f4a', '#f5b070'), ('#cf9330', '#edb84a', '#ffe08a'))

    def sky(g):
        band(g, Y0, 1300, (0, '#bcd6dc'), (.6, '#f4e6c6'), (1, '#ffe7b0'))
        g.glow(820, 420, 760, '#fff3c4', .8)

    def far(g):
        for i in range(16):
            bush(g, X0 + i * 160, 1160, 260, 260 + (i * 71) % 150, mix('#e3b878', '#d99a78', (i % 3) / 2), i)
        g.rect(X0, 700, WW, 560, '#fff0cc', a=.30)

    def mid(g):
        g.rect(X0, 1262, WW, 90, '#c99f74')
        g.rect(X0, 1040, WW, 230, lin((0, 1040), (0, 1270), (0, '#eccb86'), (1, '#d9ad68')))   # tường vàng cũ
        g.rect(X0, 1026, WW, 22, '#c9835a')
        for x in range(X0 + 40, X1, 250):
            g.rect(x, 1010, 40, 262, '#e0ba78')
            g.rect(x - 7, 1000, 54, 18, '#c9835a')
        r = g.rng('rêu')
        for _ in range(60):
            g.oval(r.uniform(X0, X1), r.uniform(1090, 1260), r.uniform(20, 70), r.uniform(5, 16), r.choice(('#d09a58', '#f6dda2', '#b99a62')), a=.35)
        for x, s, k in ((-300, 860, 1), (170, 820, 2), (930, 900, 3), (1500, 860, 4)):
            tree(g, x, 1335, s, A[k % 3], '#6f5148', 50 + k, A[(k + 1) % 3][2])

    def ground(g):
        pavers(g, 1326, '#d8b48c', seed=22)
        g.rect(X0, 1316, WW, 16, '#a98a74')
        r = g.rng('lá rụng')
        for _ in range(520):
            y = lerp(1345, 2050, r.random() ** 1.3)
            x, q = r.uniform(X0, X1), lerp(6, 21, (y - 1345) / 700)
            c = r.choice(('#e79a42', '#f2c057', '#c9643f', '#dd7f3f', '#a9583a'))
            with g.at(x, y, r.uniform(0, 180), sx=1, sy=.55):
                L = skia.Path()
                L.moveTo(-q, 0)
                L.quadTo(0, -q * .8, q, 0)
                L.quadTo(0, q * .8, -q, 0)
                g.fill(L, c, a=.9)
                g.line([(-q * 1.2, 0), (q * .7, 0)], 1.4, tone(c, -.3), a=.6)
        bench_far(g, 660, 1392, 270, '#8a6250')

    def front(g):
        for i in range(12):
            g.oval(-90 + (i * 71) % 330, 30 + (i * 57) % 190, 90, 38, A[i % 3][i % 3], rot=i * 33)
            g.oval(890 + (i * 67) % 330, 10 + (i * 61) % 170, 90, 38, A[(i + 1) % 3][i % 3], rot=i * 27)
    return [Layer(0., sky), Layer(.28, far), Layer(.78, mid), Layer(1., ground, lambda g, t: drift(g, t, 24, ('#e79a42', '#f2c057', '#c9643f', '#dd7f3f'), 'lá', 21, 96, 52, 13)), Layer(1.35, front, soft=9, front=True)]


@bg('BG-020', 'Đồi cỏ lau lúc nắng tắt', loop=True, amb='SFX-039', floor='SFX-003', use='Tỏ tình, thề hẹn, hồi tưởng, kết phim.', tags=('lãng mạn', 'hồi tưởng'), light=CHIEU, vignette=.18, time='hoàng hôn')
def _():
    def sky(g):
        band(g, Y0, 1300, (0, '#7d6fb8'), (.38, '#e08fae'), (.70, '#ffb488'), (1, '#ffe6a8'))
        g.glow(540, 1010, 700, '#fff3bc', .95, core=.05)
        g.circle(540, 1030, 104, '#fffbe2')
        for x, y, s, k in ((160, 420, 230, 1), (960, 340, 260, 2), (-260, 660, 200, 3), (1420, 640, 230, 4), (720, 640, 140, 5)):
            cloud(g, x, y, s, '#ffd3c4', '#cf83a8', .82, k)

    def far(g):
        hills(g, 1090, 46, '#c98aa0', 11, 260, '#b9788f')
        hills(g, 1160, 40, '#b27a80', 12, 230, '#a26a72')

    def mid(g):
        hills(g, 1250, 26, '#a5795f', 13, 300, '#8a5f58')
        tree(g, 1130, 1290, 620, ('#7a5a62', '#94695f', '#d99a6a'), '#5a3f4c', 7)
        grass(g, 1240, 1330, 420, '#c99a62', 14, (40, 96), lean=.25, tip='#ffdca0')

    def ground(g):
        band(g, 1320, Y1, (0, '#b58658'), (.4, '#9a6c4e'), (1, '#6d4a48'))
        p = spline([(300, 1330), (420, 1420), (260, 1560), (520, 1760), (380, 2080), (1000, 2080), (900, 1760), (800, 1560), (700, 1420), (640, 1330)], True)
        g.fill(p, lin((0, 1330), (0, 2060), (0, '#eec58c'), (1, '#b98660')), a=.85)
        grass(g, 1330, 1470, 500, '#b9854e', 15, (30, 76), lean=.22, tip='#ffd998')

    def reeds(g, t, seed, y, n, x0, x1, H_, a=1.):
        r = g.rng(f'lau{seed}')
        for i in range(n):
            x, h, f = r.uniform(x0, x1), H_ * r.uniform(.7, 1.15), r.uniform(0, 6.28)
            s = (math.sin(t * 1.1 + x * .004 + f * .3) * .5 + .75) * h * .22
            top = x + s, y - h
            g.curve([(x, y), (x + s * .3, y - h * .55), top], 4.5, '#9a6f4e', a=a)
            c = '#fff0d0' if i % 3 else '#f6cfa4'
            L = h * .30                                        # bông tơ: thân thuôn, sợi buông về phía gió
            tip = top[0] + L * .62, top[1] - L * .30
            root = top[0] - s * .16, top[1] + h * .10
            mid = top[0] + L * .16, top[1] - L * .34
            p = skia.Path()
            p.moveTo(*root)
            p.quadTo(mid[0] - L * .10, mid[1] - L * .06, *tip)
            p.quadTo(mid[0] + L * .16, mid[1] + L * .30, *root)
            g.fill(p, lin(root, tip, (0, tone(c, -.12)), (1, c)), a=a * .95)
            for k in range(9):
                u = (k + 1) / 10
                bx = (1 - u) ** 2 * root[0] + 2 * u * (1 - u) * mid[0] + u * u * tip[0]
                by = (1 - u) ** 2 * root[1] + 2 * u * (1 - u) * mid[1] + u * u * tip[1]
                q = L * lerp(.42, .22, u)
                g.curve([(bx, by), (bx + q * .6, by + q * .12), (bx + q, by + q * .52)], max(1.2, h * .006), c, a=a * .9)

    return [Layer(0., sky), Layer(.12, far), Layer(.45, mid), Layer(.9, None, lambda g, t: reeds(g, t, 1, 1410, 54, X0, X1, 260, .95)), Layer(1., ground, lambda g, t: drift(g, t, 14, ('#fff3d8', '#ffe1b8'), 'cánh hoa', 31, 14, 90, 5)),
            Layer(1.3, None, lambda g, t: (reeds(g, t, 2, 2120, 13, X0, 190, 640), reeds(g, t, 3, 2120, 13, 890, 1500, 600)), front=True)]
