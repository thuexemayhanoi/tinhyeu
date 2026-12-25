"""Bối cảnh trong nhà và nơi công cộng có mái."""
from .kit import *

AM = Light(dx=.45, dy=-.8, rim='#ffe0ae', rim_k=.55, tint=(1., .97, .935), shadow='#4a2f3f', shadow_a=.28, shadow_len=.22)


def wall(g, top, bot, base=1318, wains=None, trim='#fff4e2', y=1010):
    g.rect(X0, Y0, WW, base - Y0 + 90, lin((0, Y0), (0, base), (0, top), (1, bot)))
    if wains:
        g.rect(X0, y, WW, base - y + 90, wains)
        for x in range(X0, X1, 130):
            g.rect(x + 12, y + 34, 106, base - y - 70, tone(wains, .10), r=4)
            g.rect(x + 12, y + 34, 106, base - y - 70, tone(wains, -.05), r=4, a=.35)
        g.rect(X0, y - 8, WW, 18, trim)
    g.rect(X0, base - 34, WW, 124, trim)
    g.rect(X0, base - 34, WW, 5, tone(trim, -.2), a=.6)


def beam(g, pts, color='#fff2c4', a=.20):
    g.poly(pts, color, a=a, blur=16)


@bg('BG-002', 'Quán cà phê góc phố', amb='SFX-036', floor='SFX-001', use='Hẹn đầu, chờ nhau, giận nhau ở quán, gặp lại.', tags=('hẹn hò', 'ấm'), light=AM, vignette=.18, time='chiều', place='trong nhà', spots=dict(table=540, window=300))
def _():
    def street(g):
        band(g, 200, 1100, (0, '#bfe0ea'), (1, '#fff0d0'))
        for i in range(12):
            house(g, X0 + i * 195, 1010, 185, 430 + (i * 67) % 120, ('#f2d08a', '#e8b48c', '#efe0c0')[i % 3], floors=2, cols=2, seed=i, door=False, balcony=False, roof='#c9745a' if i % 2 else None)
        for x in (-160, 400, 1150):
            tree(g, x, 1040, 440, seed=9 + x)

    def back(g):
        wall(g, '#e9c49a', '#d9a77d', wains='#7f5a4c', trim='#5f4238', y=1030)

        window(g, -40, 380, 640, 560, None, '#6b4a3c', (3, 2))
        g.rect(110, 236, 340, 92, '#4f352c', r=14)
        g.rect(120, 246, 320, 72, '#6b4a3c', r=9)
        g.text('Góc Thương', 280, 300, 50, '#ffe9c4', 'tay', 'center')
        g.rect(700, 420, 330, 230, '#3b4a45', r=8)
        g.rect(700, 420, 330, 230, '#3b4a45', r=8, line=12, ink='#a97a55')
        g.text('Hôm nay', 865, 478, 32, '#f8efdc', 'tay', 'center')
        for i, (a, b) in enumerate((('Bạc xỉu', '29'), ('Trà đào', '35'), ('Bánh yêu', '25'))):
            g.text(a, 736, 526 + i * 40, 26, '#ffe2a8', 'tay')
            g.text(b, 996, 526 + i * 40, 26, '#ffe2a8', 'tay', 'right')
        for k, y in enumerate((760, 890)):
            g.rect(690, y, 400, 16, '#8f6248', r=3)
            g.rect(690, y + 16, 400, 9, '#2f2030', a=.22)
            for i in range(6):
                x = 722 + i * 62
                if (i + k) % 3 == 0:
                    plant(g, x, y, 58, i + k * 7)
                else:
                    c = ('#e8836b', '#f4e3c4', '#6fa39a', '#e9b65a')[(i + k) % 4]
                    g.rect(x - 19, y - 46, 38, 46, c, r=6)
                    g.stroke(spline([(x + 18, y - 38), (x + 33, y - 26), (x + 18, y - 12)]), 6, c)
        for x in (1250, 1560):
            shelf(g, x, 460, 250, 800, seed=x, rows=5)
        shelf(g, -390, 460, 250, 800, seed=3, rows=5)

    def ground(g):
        planks(g, 1318, '#b07a58', seed=4, shine='#ffe0a6')
        beam(g, [(60, 1330), (520, 1330), (860, 1960), (180, 1960)], a=.22)
        for x, k in ((-200, 1), (1330, 2)):
            with g.at(x, 1410, 0, .92):
                g.rect(-7, -190, 14, 190, '#4a3a40')
                g.oval(0, 0, 80, 14, '#4a3a40')
                g.oval(0, -196, 150, 26, '#9a6a4c')
                g.oval(0, -202, 150, 26, '#c48e64')
                g.rect(-24, -248, 34, 44, '#fff4e2', r=6)
                plant(g, 54, -206, 44, k)

    def lamps(g, t):
        for x, y, c in ((110, 330, '#d9694f'), (540, 270, '#e0a04a'), (965, 330, '#4f8f86'), (-330, 300, '#4f8f86'), (1420, 280, '#d9694f')):
            pendant(g, x + math.sin(t * .7 + x) * 2, Y0, y, 66, c)
        r = g.rng('bụi nắng')
        for i in range(22):
            x, y = r.uniform(40, 720), r.uniform(420, 1250)
            g.circle(x + math.sin(t * .3 + i) * 30, y + math.sin(t * .24 + i * 2) * 26, r.uniform(1.6, 3.4), '#fff4cf', a=.45 + .3 * math.sin(t + i))

    def front(g):
        plant(g, -40, 2110, 420, 3, '#c96f55', '#3f7a5c')
        plant(g, 1130, 2130, 380, 5, '#c96f55', '#4a8a66')
    return [Layer(.35, street), Layer(.80, back), Layer(1., ground), Layer(.94, None, lamps), Layer(1.35, front, soft=9, front=True)]


@bg('BG-005', 'Phòng Mây ban đêm', amb='SFX-038', floor='SFX-001', use='Nhớ người yêu, nhắn tin khuya, khóc một mình, gọi video.', tags=('yêu xa', 'nhớ nhung', 'phòng nữ'), vignette=.26, time='đêm', place='trong nhà', spots=dict(bed=820, window=300),
    light=Light(dx=-.6, dy=-.7, rim='#ffc9a8', rim_k=.6, tint=(.93, .87, .95), lift=.03, shadow='#1c1638', shadow_a=.36, shadow_len=.22, halo='#ffb9a0', halo_a=.08))
def _():
    def night(g):
        band(g, 150, 1000, (0, '#141c52'), (1, '#4a4a94'))
        stars(g, 420, 900, 5, y0=200)
        moon(g, 330, 450, 60)
        for i in range(48):
            h = 90 + (i * 53) % 130
            g.rect(X0 + i * 49, 930 - h, 47, h + 40, '#20245a')
            g.rect(X0 + 14 + i * 49, 948 - h, 9, 12, '#ffd68a', a=.8)

    def back(g):
        wall(g, '#5a4a80', '#7a5f8f', wains='#8a6c9c', trim='#c7a9cf', y=1090)
        r = g.rng('hoa văn')
        for i in range(17):
            for k in range(9):
                g.heart(X0 + 60 + i * 140 + (k % 2) * 70, 60 + k * 120, 10, '#ffffff', a=.07)

        window(g, 90, 340, 440, 540, None, '#e6d3ee', (2, 2))
        frame(g, 660, 420, 150, 190, lambda q, x, y, w, h: (q.rect(x, y, w, h, '#ffc2cf'), q.heart(x + w / 2, y + h / 2, 34, '#ffffff')))
        frame(g, 840, 380, 120, 120, lambda q, x, y, w, h: (q.rect(x, y, w, h, '#a8d8d0'), q.circle(x + w * .35, y + h * .5, 17, '#ffeccb'), q.circle(x + w * .66, y + h * .5, 17, '#ffd9c0')))
        frame(g, 850, 530, 110, 140, lambda q, x, y, w, h: (q.rect(x, y, w, h, '#ffe1a6'), plant(q, x + w / 2, y + h, 50, 2)))
        shelf(g, 1220, 520, 300, 780, '#b98aa8', 5, 8)
        g.rect(-380, 470, 330, 840, '#b795c4', r=10)
        g.rect(-368, 484, 150, 812, '#c8a9d3', r=8)
        g.rect(-212, 484, 150, 812, '#c8a9d3', r=8)
        for x in (-232, -198):
            g.circle(x, 900, 8, '#fff0d8')

    def live(g, t):
        curtain(g, 20, 300, 170, 700, '#e58fae', 1, t)
        curtain(g, 430, 300, 170, 700, '#e58fae', -1, t + 1)
        g.rect(0, 286, 620, 18, '#f3dcef', r=8)
        bulbs(g, [(-420, 250), (60, 215), (560, 225), (1020, 215), (1600, 250), (1950, 220)], t, '#ffc98f', 12, 62, 9)

    def ground(g):
        planks(g, 1318, '#7d5f83', seed=7)
        g.oval(500, 1560, 560, 120, '#e9a9bd')
        g.oval(500, 1556, 520, 106, '#f6c6d2')
        g.oval(500, 1553, 420, 80, '#fbdde2')
        with g.at(720, 0):                                    # giường
            g.rect(0, 1010, 60, 380, '#d9b2c6', r=18)
            g.rect(20, 1190, 760, 190, '#e6c4d4', r=22)
            g.rect(26, 1120, 740, 130, '#fff0f2', r=36)
            g.blob([(200, 1130), (420, 1096), (760, 1108), (800, 1250), (770, 1352), (460, 1340), (210, 1352), (176, 1240)], '#f29bb0')
            for i in range(6):
                for k in range(3):
                    g.heart(262 + i * 88 + (k % 2) * 40, 1170 + k * 62, 12, '#ffd1da')
            g.blob([(66, 1130), (90, 1066), (190, 1060), (216, 1126), (150, 1150)], '#fffafa')
            for x in (40, 740):
                g.rect(x, 1370, 20, 40, '#b98aa8')
        with g.at(660, 1385):                                 # táp và đèn ngủ
            g.rect(-60, -170, 110, 170, '#caa0bb', r=8)
            g.rect(-46, -110, 82, 8, '#a87b98')
            g.rect(-9, -230, 9, 62, '#fff0d8')
            g.poly([(-42, -226), (32, -226), (16, -300), (-26, -300)], '#ffdca0')
        g.glow(655, 1130, 460, '#ffc48a', .46)
        pool(g, 660, 1420, 480, '#ffb98a', .32)
    def front(g):                                             # gấu bông mờ ở góc gần máy quay
        for x, y, q in ((-40, 1990, 150), (-130, 1850, 52), (60, 1850, 52)):
            g.circle(x, y, q, '#d99a86')
        g.oval(-36, 2030, 62, 44, '#f3c7b4')
        g.circle(-86, 1965, 13, '#4a2c38')
        g.circle(14, 1965, 13, '#4a2c38')
        g.oval(-36, 2006, 18, 12, '#4a2c38')
    return [Layer(.22, night), Layer(.82, back), Layer(.86, None, live), Layer(1., ground), Layer(1.3, front, soft=9, front=True)]


@bg('BG-006', 'Phòng trọ của Đậu', amb='SFX-038', floor='SFX-001', use='Làm khuya, nhớ người yêu, chờ tin nhắn, viết thư, gọi video.', tags=('yêu xa', 'phòng nam'), vignette=.26, time='đêm', place='trong nhà', spots=dict(desk=880, bed=60),
    light=Light(dx=.7, dy=-.6, rim='#ffd79a', rim_k=.7, tint=(.90, .92, .97), lift=.03, shadow='#101c38', shadow_a=.38, shadow_len=.24, halo='#ffcf8a', halo_a=.07))
def _():
    def night(g):
        band(g, 150, 1000, (0, '#101a44'), (1, '#3d4f86'))
        stars(g, 420, 800, 15, y0=200)
        for i in range(46):
            h = 140 + (i * 79) % 190
            g.rect(X0 + i * 52, 900 - h, 50, h + 60, '#1b2550')
            for k in range(int(h // 34)):
                if (i * 3 + k) % 3 == 0:
                    g.rect(X0 + 14 + i * 52, 912 - h + k * 34, 12, 16, '#ffd68a', a=.8)

    def back(g):
        wall(g, '#2f4a66', '#456680', trim='#8fb0b8')
        r = g.rng('gạch')
        for _ in range(70):
            x, y = r.uniform(X0, X1), r.uniform(120, 1250)
            g.rect(x, y, 56, 22, '#ffffff', r=3, a=.045)

        window(g, 150, 370, 400, 460, None, '#a9c4c9', (2, 1))
        for i in range(12):                                   # mành tre cuốn nửa
            g.rect(140, 356 + i * 11, 420, 9, '#c9a878' if i % 2 else '#b8956a', r=3)
        g.poly([(660, 400), (840, 392), (846, 640), (664, 646)], '#f0b04f')
        g.circle(750, 500, 52, '#d9573f')
        g.text('CỐ LÊN', 752, 610, 34, '#4a2f3a', align='center')
        for i, (x, y, c) in enumerate(((880, 420, '#fff1b0'), (960, 408, '#ffc2cf'), (884, 505, '#bfe6d8'), (966, 498, '#fff1b0'), (1040, 450, '#cfdcff'))):
            with g.at(x, y, (-4, 3, 5, -3, 4)[i]):
                g.rect(0, 0, 70, 70, c)
                g.line([(12, 22), (56, 22)], 3, '#5a5f78', a=.6)
                g.line([(12, 38), (46, 38)], 3, '#5a5f78', a=.6)
        g.heart(1002, 535, 14, '#e0556a')
        shelf(g, 1240, 380, 320, 920, '#7a6a66', 6, 12)
        g.rect(-390, 560, 300, 740, '#5f7f8f', r=8)
        for k in range(4):
            g.rect(-376, 580 + k * 178, 272, 160, '#6f91a0', r=6)
            g.rect(-262, 650 + k * 178, 44, 10, '#d9e6ea', r=4)

    def ground(g):
        planks(g, 1318, '#5f5a6e', seed=9)
        with g.at(-60, 0):                                    # nệm thấp, chăn kẻ
            g.rect(-300, 1250, 560, 130, '#e8e4dc', r=22)
            g.blob([(-310, 1262), (-60, 1226), (150, 1240), (170, 1330), (120, 1372), (-300, 1368)], '#4f83a6')
            for i in range(6):
                g.line([(-280 + i * 74, 1250), (-292 + i * 76, 1366)], 6, '#7fb0cc', a=.7)
            g.blob([(150, 1250), (180, 1196), (260, 1204), (268, 1256), (200, 1276)], '#fdf8ee')
        with g.at(960, 1392):                                 # bàn làm việc, máy tính, đèn
            g.rect(-190, -330, 520, 22, '#c99a6b', r=4)
            for x in (-170, 296):
                g.rect(x, -308, 16, 308, '#8f6a4c')
            g.rect(150, -300, 150, 170, '#b5855a', r=5)
            g.rect(168, -230, 114, 7, '#7d5a3e')
            g.rect(-60, -500, 230, 150, '#23283c', r=9)
            g.rect(-50, -490, 210, 130, lin((0, -490), (0, -360), (0, '#8fd0e8'), (1, '#c5b6f2')))
            g.heart(56, -428, 26, '#ffffff', a=.85)
            g.rect(42, -350, 26, 20, '#23283c')
            g.rect(-120, -338, 34, 10, '#23283c')
            g.line([(250, -330), (270, -420), (210, -470)], 9, '#e0a04a')
            g.poly([(230, -494), (176, -474), (160, -436), (236, -452)], '#e0a04a')
            g.rect(-168, -374, 32, 44, '#d9694f', r=5)
        g.glow(1150, 950, 420, '#ffd08a', .50)
        g.glow(1015, 960, 300, '#9fd6f0', .30)
        pool(g, 1080, 1440, 420, '#ffcf8a', .30)
        with g.at(420, 1372, 9):                              # đàn ghi ta dựa tường
            g.rect(-9, -430, 18, 250, '#5a3b34')
            g.rect(-15, -470, 30, 48, '#3f2a2c', r=5)
            g.oval(0, -168, 62, 58, '#c9824a')
            g.oval(0, -70, 84, 76, '#d9924f')
            g.circle(0, -128, 24, '#4a2c28')
            g.rect(-30, -42, 60, 10, '#4a2c28')
            for k in range(-2, 3):
                g.line([(k * 3, -430), (k * 4, -40)], 1.4, '#fff0d8', a=.8)
        g.oval(560, 1600, 420, 80, '#6f8fa6', a=.55)

    def live(g, t):
        k = .5 + .5 * math.sin(t * 1.3)
        g.circle(1136, 1086, 5, '#7fffb0', a=.4 + .6 * k)
        g.glow(1015, 960, 300, '#9fd6f0', .10 + .06 * math.sin(t * 5.3) * math.sin(t * 2.1))     # ánh màn hình đổi nhẹ
        for n in range(4):                                    # khói ly mì
            u = (t * .35 + n / 4) % 1
            g.circle(808 + math.sin(u * 5 + n) * 10, 1010 - u * 130, 9 + 20 * u, '#ffffff', a=.30 * math.sin(math.pi * u), blur=7)

    def front(g):
        g.rect(1010, 1760, 300, 380, '#c9824a', r=20)
        g.oval(1160, 1760, 150, 32, '#e0a067')
        g.oval(1160, 1760, 122, 24, '#6b3f2f')
        g.stroke(spline([(1010, 1830), (930, 1860), (930, 1960), (1010, 1990)]), 34, '#c9824a')
    return [Layer(.22, night), Layer(.82, back), Layer(1., ground, live), Layer(1.3, front, soft=9, front=True)]


@bg('BG-007', 'Bếp sáng chủ nhật', amb='SFX-035', floor='SFX-001', use='Nấu ăn, chăm người ốm, làm lành bằng bữa sáng, về chung nhà.', tags=('ấm', 'gia đình', 'làm lành'), time='sáng', place='trong nhà', spots=dict(stove=880, window=430),
    light=Light(dx=-.5, dy=-.8, rim='#fff3cf', rim_k=.6, tint=(1., .985, .955), shadow='#6a5a4a', shadow_a=.22, shadow_len=.24))
def _():
    def garden(g):
        band(g, 150, 900, (0, '#a8dcf0'), (1, '#f4f7d8'))
        for x, y, q in ((420, 440, 80), (900, 400, 100), (-150, 420, 90)):
            cloud(g, x, y, q)
        for i in range(17):
            bush(g, X0 + i * 140, 800, 240, 200 + (i % 3) * 40, '#7dbb72', i, '#ffd1e0' if i % 2 else None)

    def back(g):
        wall(g, '#fff0d4', '#ffe3bd', trim='#fffaf0')
        for i in range(26):                                   # gạch ốp
            for k in range(6):
                g.rect(X0 + i * 92 + (k % 2) * 46, 730 + k * 50, 86, 44, ('#bfe0d4', '#cdeadd', '#b1d6cb')[(i * 3 + k) % 3], r=4)

        window(g, 270, 340, 420, 370, None, '#fffaf0', (2, 2))
        for x, w in ((-400, 560), (790, 640), (1460, 460)):   # tủ trên
            g.rect(x, 330, w, 270, '#7fb3a6', r=6)
            n = w // 150
            for i in range(n):
                g.rect(x + 10 + i * (w - 10) / n, 342, (w - 10) / n - 10, 246, '#92c4b6', r=5)
                g.circle(x + (w - 10) / n * (i + 1) - 16, 560, 7, '#f0c25a')
        g.poly([(860, 610), (1110, 610), (1060, 700), (910, 700)], '#d9e2e0')
        for i, c in enumerate(('#e0654f', '#f0c25a', '#6fa39a')):
            g.line([(-300 + i * 90, 640), (-300 + i * 90, 700)], 5, '#8a6a58')
            g.oval(-300 + i * 90, 740, 34, 42, c)

    def live(g, t):
        curtain(g, 236, 316, 120, 260, '#ffd37a', 1, t, tie=False)
        curtain(g, 604, 316, 120, 260, '#ffd37a', -1, t, tie=False)
        for k in range(6):                                    # hơi nồi canh
            u = (t * .4 + k / 6) % 1
            g.circle(985 + math.sin(u * 5 + k) * 18, 980 - u * 210, 20 + 38 * u, '#ffffff', a=.42 * math.sin(math.pi * u), blur=9)

    def counter(g):
        planks(g, 1318, '#d9b48a', seed=14, shine='#fff4d0')
        g.rect(X0, 1040, WW, 330, '#8fc0b2')
        n = 14
        for i in range(n):
            x = X0 + i * WW / n
            g.rect(x + 8, 1072, WW / n - 16, 280, '#a4d0c3', r=6)
            g.rect(x + WW / n / 2 - 26, 1090, 52, 9, '#f0c25a', r=4)
        g.rect(X0, 1360, WW, 22, '#5f8a80')
        g.rect(X0, 1016, WW, 34, lin((0, 1016), (0, 1050), (0, '#fffaf0'), (1, '#e3cfae')), r=4)
        g.rect(840, 1000, 300, 20, '#4a4a58', r=5)            # bếp và nồi
        g.rect(916, 928, 140, 74, lin((916, 0), (1056, 0), (0, '#f08a6a'), (1, '#c95f4a')), r=10)
        g.rect(906, 920, 160, 14, '#a94a3c', r=6)
        g.circle(986, 912, 10, '#4a4a58')
        for i, c in enumerate(('#e0654f', '#f0a04a', '#e0654f')):
            g.circle(470 + i * 44, 992, 24, c)
        g.oval(514, 1006, 90, 14, '#fff6e4')
        plant(g, 700, 1016, 76, 4, '#fff0dc')
        g.rect(40, 940, 90, 76, '#f4e0bd', r=8)
        g.text('Cơm', 85, 988, 26, '#8a5a4a', 'tay', 'center')
        g.rect(180, 900, 26, 116, '#8fb06a', r=8)
        g.rect(214, 930, 24, 86, '#d9a04a', r=8)
        beam(g, [(300, 1100), (640, 1100), (980, 1960), (380, 1960)], a=.26)
    def front(g):                                             # bình hoa trên bàn ăn, mờ gần máy
        g.rect(-160, 1830, 330, 300, '#fff6ea', r=20)
        g.rect(-40, 1640, 110, 200, '#8fb8d9', r=26)
        for i, c in enumerate(('#ff9fb4', '#ffd36a', '#ffffff', '#ff9fb4', '#ffb58a')):
            x, y = -40 + i * 34, 1560 - (i % 3) * 46
            g.line([(15, 1660), (x, y)], 8, '#6fa862')
            g.circle(x, y, 38, c)
            g.circle(x, y, 13, '#ffe9a0')
    return [Layer(.30, garden), Layer(.82, back, live), Layer(1., counter), Layer(1.3, front, soft=9, front=True)]


@bg('BG-014', 'Hành lang lớp học', amb='SFX-035', floor='SFX-001', use='Tình đầu, hồi tưởng tuổi học trò, trao thư, giận nhau giờ ra chơi.', tags=('hồi tưởng', 'học trò'), time='chiều', place='trong nhà', spots=dict(door=760),
    light=Light(dx=-.7, dy=-.6, rim='#ffe6a8', rim_k=.75, tint=(1., .975, .92), shadow='#7a4a3a', shadow_a=.28, shadow_len=.42))
def _():
    def back(g):
        wall(g, '#fbe6b4', '#f3cf90', wains='#8fb8a8', trim='#fff6dc', y=1030)
        for x in (-330, 210, 1130):
            def view(g, x=x):
                g.rect(x, 440, 380, 470, '#5f7f78')
                g.rect(x + 40, 500, 300, 170, '#3f5f58')
                g.text('Toán · Lý · Hóa', x + 190, 580, 30, '#f4f1dc', 'tay', 'center', a=.8)
                for i in range(3):
                    g.rect(x + 40 + i * 112, 800, 86, 14, '#c99a6b')
                    g.rect(x + 76 + i * 112, 814, 12, 90, '#8f6a4c')
                    g.circle(x + 82 + i * 112, 770, 24, '#46605c')
            window(g, x, 440, 380, 470, view, '#6aa08f', (4, 1))
        g.rect(700, 440, 250, 880, '#5f9484', r=5)            # cửa lớp 12A
        g.rect(714, 454, 222, 866, '#74aa99', r=4)
        for k in (0, 1):
            g.rect(736, 490 + k * 390, 178, 330, '#669b8b', r=5)
        g.circle(918, 890, 11, '#f0c25a')
        g.rect(768, 370, 114, 50, '#fffaf0', r=6)
        g.text('12A3', 825, 406, 32, '#c95f4a', align='center')
        g.rect(600, 560, 74, 250, '#fff6e4', r=4)
        for k, c in enumerate(('#e8836b', '#6fa39a', '#f0b54a')):
            g.rect(608, 572 + k * 78, 58, 64, c, r=3)
        g.rect(X0, 250, WW, 26, '#d9b070')
        for x in range(X0, X1, 420):
            g.poly([(x - 60, 276), (x + 60, 276), (x + 40, 300), (x - 40, 300)], '#fff8dc')

    def ground(g):
        planks(g, 1318, '#d9a878', n=16, seed=20, shine='#fff0b8')
        for k in range(5):                                    # vệt nắng qua lan can
            x = -260 + k * 330
            g.poly([(x, 1330), (x + 150, 1330), (x + 470, 1960), (x + 210, 1960)], '#fff3bd', a=.36)
        for x in range(X0 + 20, X1, 470):
            g.rect(x, 1246, 210, 16, '#b5855a', r=4)
            for d in (14, 180):
                g.rect(x + d, 1262, 14, 110, '#8f6a4c')

    def live(g, t):
        r = g.rng('bụi phấn')
        for i in range(34):
            x, y = r.uniform(-200, 1300), r.uniform(420, 1500)
            g.circle(x + math.sin(t * .35 + i) * 36, y + math.cos(t * .28 + i * 2) * 28, r.uniform(1.6, 4), '#fffbe0', a=.35 + .35 * math.sin(t * .9 + i))

    def front(g):
        r = g.rng('phượng')
        for i in range(46):
            x, y = r.gauss(-10, 110), r.uniform(-90, 330)
            g.oval(x, y, 40, 17, ('#e0503a', '#f2734a', '#5f9a56', '#4f8a4c')[i % 4], rot=r.uniform(0, 180))
        for i in range(40):
            x, y = r.gauss(1120, 100), r.uniform(-90, 260)
            g.oval(x, y, 40, 17, ('#e0503a', '#f2734a', '#5f9a56', '#4f8a4c')[i % 4], rot=r.uniform(0, 180))
    return [Layer(.82, back), Layer(1., ground, live), Layer(1.3, front, soft=6, front=True)]


@bg('BG-015', 'Thư viện yên tĩnh', amb='SFX-035', floor='SFX-001', use='Gặp gỡ đầu, lén nhìn nhau, học chung, để thư trong sách.', tags=('gặp gỡ', 'dịu'), light=AM, vignette=.20, time='chiều', place='trong nhà', spots=dict(window=540))
def _():
    def yard(g):
        band(g, 0, 1200, (0, '#ffe9b4'), (1, '#ffd08a'))
        for i, x in enumerate((-200, 250, 690, 1150, 1600)):
            tree(g, x, 1060, 700, ('#c9a04a', '#e0bf5f', '#f7e29a'), seed=3 + i)

    def back(g):
        g.rect(X0, Y0, WW, 1560, lin((0, Y0), (0, 1400), (0, '#6a4f4a'), (1, '#8a6656')))

        p = skia.Path()
        p.addRoundRect(skia.Rect.MakeXYWH(390, 180, 300, 800), 150, 150)
        g.stroke(p, 44, '#8f6a50')
        with g.clip(p):
            hole(g, p)
            for x in (490, 590):
                g.rect(x - 5, 100, 10, 900, '#a97f5c')
            for y in (420, 640, 860):
                g.rect(390, y, 300, 10, '#a97f5c')
        g.stroke(p, 14, '#c9a078')
        for x in (-400, -100, 760, 1060, 1360, 1660):
            shelf(g, x, 230, 280, 1080, '#a97650', 6, x, full=.95)

    def live(g, t):
        beam(g, [(410, 300), (680, 300), (900, 1500), (300, 1500)], a=.13 + .02 * math.sin(t * .6))
        r = g.rng('bụi sách')
        for i in range(30):
            x, y = r.uniform(300, 860), r.uniform(320, 1420)
            g.circle(x + math.sin(t * .3 + i) * 26, y + math.sin(t * .22 + i * 2) * 30, r.uniform(1.5, 3.6), '#fff3c8', a=.4 + .3 * math.sin(t * .8 + i))

    def ground(g):
        planks(g, 1310, '#8f6248', seed=17, shine='#ffdf9a')
        g.poly([(330, 1312), (750, 1312), (1080, Y1), (0, Y1)], '#a94f4a')
        g.poly([(352, 1312), (728, 1312), (1020, Y1), (60, Y1)], '#c0605a')
        g.poly([(372, 1312), (708, 1312), (970, Y1), (110, Y1)], '#b95650')
        with g.at(-120, 1420):                                # bàn đọc và đèn xanh
            g.rect(-260, -210, 420, 24, '#b5855a', r=5)
            for x in (-240, 130):
                g.rect(x, -186, 18, 186, '#7d5a3e')
            g.rect(-200, -232, 120, 22, '#d9776a', r=3)
            g.rect(-190, -252, 104, 20, '#6f9e95', r=3)
            g.rect(60, -290, 8, 80, '#c9a04a')
            g.rect(10, -316, 108, 34, '#3f8a6a', r=14)
            g.glow(64, -276, 190, '#fff0b0', .45)
        with g.at(1240, 1420):                                # thang gỗ
            for x in (0, 120):
                g.line([(x, 0), (x + 60, -900)], 14, '#b5855a')
            for k in range(9):
                g.line([(6 + k * 6, -60 - k * 98), (126 + k * 6, -60 - k * 98)], 11, '#c99a6b')

    def front(g):
        x = -110
        for i, (w, h, c) in enumerate(((60, 330, '#c0605a'), (46, 290, '#6f9e95'), (70, 350, '#e0a35b'), (50, 300, '#7c86b8'))):
            g.rect(x, 1960 - h, w, h + 90, c, r=5)
            g.rect(x + 8, 1960 - h + 40, w - 16, 9, '#fff0d0', a=.8)
            x += w + 3
    return [Layer(.30, yard), Layer(.78, back, live), Layer(1., ground), Layer(1.35, front, soft=8, front=True)]


@bg('BG-017', 'Tiệm hoa nhỏ', amb='SFX-034', floor='SFX-002', use='Mua hoa xin lỗi, tặng hoa, gặp cô chủ tiệm, ngày kỷ niệm.', tags=('làm lành', 'hẹn hò'), time='sáng', place='trong nhà', spots=dict(counter=860),
    light=Light(dx=-.4, dy=-.85, rim='#fff4dc', rim_k=.6, tint=(1., .985, .975), shadow='#5a4a5a', shadow_a=.24, shadow_len=.24))
def _():
    F = ('#ff8fa8', '#fff3f0', '#ffcf5a', '#e0556a', '#c9a0f0', '#ffb08a', '#8fb8f0')

    def bucket(g, x, y, s, c, seed, pot='#9fc4c0'):
        r = g.rng(f'xô{seed}')
        for i in range(9):
            a = math.radians(-155 + i * 130 / 8 + r.uniform(-5, 5))
            L = s * r.uniform(1.25, 1.85)
            X, Y = x + math.cos(a) * L * .62, y - s * .7 + math.sin(a) * L
            g.line([(x + (X - x) * .2, y - s * .7), (X, Y)], s * .05, '#5f9a62')
            g.oval(lerp(x, X, .7), lerp(y - s * .7, Y, .6), s * .17, s * .07, '#6fae6a', rot=math.degrees(a))
        for i in range(9):
            a = math.radians(-155 + i * 130 / 8 + r.uniform(-5, 5))
            L = s * r.uniform(1.25, 1.85)
            X, Y, q = x + math.cos(a) * L * .62, y - s * .7 + math.sin(a) * L, s * r.uniform(.17, .23)
            for k in range(6):
                g.circle(X + math.cos(k * 1.047) * q * .7, Y + math.sin(k * 1.047) * q * .7, q * .58, tone(c, -.07 + .05 * (k % 3)))
            g.circle(X, Y, q * .45, tone(c, .35))
        g.poly([(x - s * .42, y - s * .85), (x + s * .42, y - s * .85), (x + s * .32, y), (x - s * .32, y)], lin((x - s * .4, 0), (x + s * .4, 0), (0, tone(pot, .25)), (1, tone(pot, -.18))))
        g.rect(x - s * .46, y - s * .92, s * .92, s * .12, tone(pot, .12), r=3)

    def street(g):
        band(g, 150, 1100, (0, '#bfe3f2'), (1, '#fff2d8'))
        for i in range(13):
            house(g, X0 + i * 182, 970, 172, 420 + (i * 53) % 110, ('#f2d08a', '#eab8a0', '#f3e6cc')[i % 3], floors=2, seed=i + 5, door=False, balcony=False)

    def back(g):
        wall(g, '#d3e6dc', '#bcd8cc', wains='#f2ece0', trim='#ffffff', y=1060)

        window(g, 20, 360, 500, 520, None, '#ffffff', (3, 1))
        g.rect(60, 236, 420, 84, '#5f9a86', r=14)
        g.text('Tiệm hoa Thương', 270, 296, 46, '#ffffff', 'tay', 'center')
        for k, y in enumerate((560, 760, 960)):
            g.rect(600, y, 480, 16, '#c9a078', r=3)
            g.rect(600, y + 16, 480, 10, '#3a4a4a', a=.14)
            for i in range(5):
                bucket(g, 646 + i * 96, y, 60, F[(i * 2 + k * 3) % 7], k * 10 + i, ('#f3c0a8', '#a8c9d9', '#f0dca8')[(i + k) % 3])
        for k in range(3):
            for i in range(3):
                bucket(g, 1220 + i * 120, 620 + k * 200, 70, F[(i + k) % 7], 70 + k * 10 + i)
                bucket(g, -370 + i * 120, 620 + k * 200, 70, F[(i * 3 + k) % 7], 90 + k * 10 + i)

    def ground(g):
        band(g, 1318, Y1, (0, '#e9dccb'), (1, '#cdbba9'))
        vy, n = 1000, 20
        f = lambda X, Y: 540 + (X - 540) * (Y - vy) / (Y1 - vy)
        ys = [1318 + (Y1 - 1318) * (k / 9) ** 1.6 for k in range(10)]
        for k in range(9):
            for i in range(n):
                a, b = 540 + (i - n / 2) * 240, 540 + (i + 1 - n / 2) * 240
                g.poly([(f(a, ys[k]), ys[k]), (f(b, ys[k]), ys[k]), (f(b, ys[k + 1]), ys[k + 1]), (f(a, ys[k + 1]), ys[k + 1])], '#f4ebdf' if (i + k) % 2 else '#a9c9bd', a=.85)
        g.rect(X0, 1318, WW, 50, lin((0, 1318), (0, 1368), (0, '#3a3a4a', .22), (1, '#3a3a4a', 0)))
        for x, s, c, k in ((-150, 140, 3, 1), (20, 116, 0, 2), (180, 96, 4, 3), (960, 120, 2, 4), (1120, 146, 5, 5), (1300, 120, 1, 6), (1460, 150, 0, 7)):
            g.oval(x, 1404, s * .5, 13, '#3a3a4a', a=.2, blur=5)
            bucket(g, x, 1402, s, F[c], 200 + k, ('#8fb0ba', '#e9b8a0')[k % 2])

    def hang(g, t):
        for i, x in enumerate((-300, -30, 585, 1010, 1400)):
            y, s = 200 + (i % 2) * 70, math.sin(t * .9 + i) * 2
            with g.at(x, Y0, s):
                g.line([(0, 0), (0, y - Y0)], 3, '#8a7a6a')
                bush(g, 0, y - Y0 + 66, 190, 110, '#6fae7a', i, F[i % 7])
                g.poly([(-52, y - Y0 + 40), (52, y - Y0 + 40), (32, y - Y0 + 104), (-32, y - Y0 + 104)], '#d9a078')

    def front(g):
        bucket(g, 20, 2130, 330, F[0], 301)
        bucket(g, 1090, 2150, 330, F[4], 302)
    return [Layer(.32, street), Layer(.80, back), Layer(1., ground), Layer(.92, None, hang), Layer(1.35, front, soft=8, front=True)]


@bg('BG-019', 'Sảnh sân bay', amb='SFX-040', floor='SFX-001', use='Đi xa, đón về, lỡ chuyến, ôm chầm gặp lại.', tags=('yêu xa', 'chia tay', 'gặp lại'), vignette=.14, time='chiều', place='trong nhà', spots=dict(gate=840),
    light=Light(dx=.6, dy=-.7, rim='#ffe8c4', rim_k=.65, tint=(.985, .98, 1.), shadow='#3a4466', shadow_a=.26, shadow_len=.34))
def _():
    def sky(g):
        band(g, Y0, 1300, (0, '#8fc0ea'), (.55, '#dcebf4'), (1, '#ffe6c0'))
        g.glow(860, 860, 620, '#fff2c8', .8)
        for x, y, s, k in ((260, 430, 200, 1), (930, 360, 230, 2), (1500, 560, 210, 3), (-220, 640, 180, 4)):
            cloud(g, x, y, s, seed=k, a=.95)

    def apron(g):
        g.rect(X0, 1120, WW, 260, '#b9c2cc')
        g.rect(X0, 1106, WW, 20, '#93b08f')
        for x in range(X0, X1, 200):
            g.rect(x, 1216, 110, 9, '#ffffff', a=.8)
        with g.at(420, 1140, 0, 1.12):                        # máy bay đậu
            g.poly([(300, -170), (372, -330), (430, -330), (404, -140)], '#e0655f')
            g.blob([(-380, -78), (-330, -146), (-180, -172), (200, -172), (400, -150), (430, -120), (240, -72), (-200, -44), (-340, -50)], lin((0, -172), (0, -44), (0, '#ffffff'), (1, '#c9d4e2')))
            g.poly([(-330, -138), (-280, -140), (-276, -118), (-352, -112)], '#46618a')
            for i in range(13):
                g.rect(-210 + i * 38, -138, 17, 23, '#6f8fba', r=7)
            g.poly([(-30, -92), (90, -92), (230, 4), (170, 4)], '#aebccd')
            g.oval(96, -38, 52, 23, '#8c9cb4')
            g.oval(52, -38, 11, 21, '#46546e')
            g.heart(334, -262, 22, '#ffffff')
            for x in (-250, 60, 100):
                g.line([(x, -52), (x, 0)], 7, '#6f7f99')
                g.circle(x, 4, 13, '#39435a')

    def fly(g, t):
        u = (t * .05 + .3) % 1
        with g.at(lerp(-300, 1500, u), 560 - 190 * u, -7, .5):
            g.blob([(-120, 0), (-90, -20), (90, -20), (128, -2), (90, 12), (-90, 14)], '#ffffff')
            g.poly([(-116, -6), (-140, -62), (-104, -62), (-70, -14)], '#e0655f')
            g.poly([(10, 0), (50, 0), (-20, 52), (-44, 52)], '#c9d4e2')

    def glass(g):
        for x in range(X0, X1 + 1, 292):
            g.rect(x - 11, 190, 22, 1140, lin((x - 11, 0), (x + 11, 0), (0, '#e9eef5'), (1, '#9aa8bd')))
        for y in (560, 940):
            g.rect(X0, y, WW, 12, '#c4cedd')
        for x in range(X0, X1, 292):
            g.poly([(x + 60, 200), (x + 130, 200), (x + 40, 1320), (x - 30 + 41, 1320), (x + 11, 900)], '#ffffff', a=.10)
        g.rect(X0, Y0, WW, 350, lin((0, Y0), (0, 210), (0, '#cfd8e6'), (1, '#eef2f8')))
        for x in range(X0, X1, 292):
            g.line([(x, 206), (x + 146, -80), (x + 292, 206)], 9, '#aab7ca')
        g.rect(X0, 200, WW, 20, '#8c9ab2')
        g.rect(300, 262, 480, 206, '#24344f', r=12)           # bảng chuyến bay
        for x in (380, 700):
            g.rect(x - 4, 214, 8, 50, '#8c9ab2')
        g.text('KHỞI HÀNH', 330, 306, 26, '#ffd98a')
        for i, (a, b, c) in enumerate((('17:20', 'Sài Gòn', 'Đang mở'), ('18:05', 'Đà Lạt', 'Chờ'), ('19:40', 'Nơi có nhau', 'Đúng giờ'))):
            y = 350 + i * 40
            g.text(a, 330, y, 24, '#ffffff', 'thuong')
            g.text(b, 424, y, 24, '#ffffff', 'thuong')
            g.text(c, 752, y, 22, '#8fe0b8' if i != 1 else '#ffc27a', 'thuong', 'right')

    def ground(g):
        band(g, 1318, Y1, (0, '#dfe5ee'), (.4, '#cfd7e4'), (1, '#b4bfd2'))
        f = lambda X, Y: 540 + (X - 540) * (Y - 940) / (Y1 - 940)
        for i in range(-9, 10):
            g.line([(f(540 + i * 260, 1318), 1318), (540 + i * 260, Y1)], 2.6, '#a9b5ca', a=.8)
        for k in range(8):
            y = 1318 + (Y1 - 1318) * (k / 8) ** 1.6
            g.line([(X0, y), (X1, y)], 2.6, '#a9b5ca', a=.7)
        for k in range(8):
            x = X0 + k * 292
            g.poly([(f(x, 1318), 1322), (f(x + 200, 1318), 1322), (x + 260, Y1), (x - 20, Y1)], '#ffffff', a=.16)
        g.rect(X0, 1312, WW, 18, '#8c9ab2')
        for x in (-330, 1180):                                # dãy ghế chờ
            g.rect(x, 1330, 360, 12, '#5f6f8c', r=4)
            for i in range(3):
                g.rect(x + 8 + i * 118, 1224, 104, 96, '#4f83b0', r=14)
                g.rect(x + 4 + i * 118, 1308, 112, 26, '#6fa0c9', r=10)
            for d in (40, 310):
                g.rect(x + d, 1340, 12, 62, '#5f6f8c')
        people(g, (-90, 60, 1090, 1240, 1620), 1346, 300, '#6f7fa0', .55, 9)

    def front(g):
        plant(g, -30, 2120, 400, 6, '#e9eef5', '#4f9a78')
    return [Layer(0., sky, fly), Layer(.30, apron), Layer(.84, glass), Layer(1., ground), Layer(1.35, front, soft=9, front=True)]
