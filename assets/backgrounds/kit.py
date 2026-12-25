"""Bộ vẽ bối cảnh: trời, cây, nhà, đèn, sàn phối cảnh, mưa, lá… Nền ít viền và nhạt hơn nhân vật để hai người luôn nổi lên."""
import math

import skia

from engine.body import Light
from engine.draw import Pen, clamp, lerp, lin, mix, poly, rad, spline, tone
from engine.registry import asset
from engine.stage import X0, X1, Y0, Y1, Layer

WW = X1 - X0
__all__ = ['math', 'skia', 'Light', 'Pen', 'clamp', 'lerp', 'lin', 'mix', 'poly', 'rad', 'spline', 'tone', 'X0', 'X1', 'Y0', 'Y1', 'WW', 'Layer', 'bg', 'band', 'cloud', 'hills', 'tree', 'bush', 'palm',
           'grass', 'house', 'lamp', 'planks', 'pavers', 'stars', 'moon', 'window', 'hole', 'curtain', 'shelf', 'plant', 'bulbs', 'rain', 'drift', 'water', 'lantern', 'bench_far', 'flowers', 'people', 'pendant', 'fire', 'pool', 'wires', 'frame']


def bg(id, name, *, amb, floor, use, tags=(), spots=None, ground=1500, light=None, vignette=.14, time='ngày', place='ngoài trời', loop=False):
    """Trang trí cho hàm trả về danh sách lớp. loop: nền không có chữ nên nối gương được để đi dạo dài."""
    def keep(f):
        asset(id, name, group='backgrounds', tags=('bối cảnh', place, time, *tags), use=use, ambience=amb, floor=floor, time=time, place=place)(
            dict(layers=f(), light=light or Light(), ground=ground, spots=spots or {}, vignette=vignette, amb=amb, floor=floor, loop=loop))
        return f
    return keep


# ── trời và xa ──
def band(g, y0, y1, *stops):
    g.rect(X0, y0, WW, y1 - y0, lin((0, y0), (0, y1), *stops))


def cloud(g, x, y, s, top='#ffffff', bot='#e4e9f7', a=1., seed=0):
    r, p = g.rng(f'mây{seed}{x}'), skia.Path()
    n = 6
    for i in range(n):
        u = i / (n - 1)
        q = s * (.30 + .34 * math.sin(math.pi * (u * .86 + .07))) * r.uniform(.88, 1.12)
        c = skia.Path()
        c.addCircle(x + (u - .5) * s * 1.9, y - q * .62, q)
        p = skia.Op(p, c, skia.kUnion_PathOp) if i else c
    b = skia.Path()
    b.addRoundRect(skia.Rect.MakeLTRB(x - s * 1.22, y - s * .30, x + s * 1.22, y + s * .06), s * .18, s * .18)
    p = skia.Op(p, b, skia.kUnion_PathOp)
    g.fill(p, lin((x, y - s), (x, y + s * .06), (0, top), (.55, top), (1, bot)), a=a)
    with g.clip(p):
        g.curve([(x - s * .5, y - s * .16), (x - s * .1, y - s * .28), (x + s * .3, y - s * .14)], s * .05, bot, a=a * .8)


def hills(g, y, amp, color, seed=0, step=150, shade=None):
    r = g.rng(f'đồi{seed}')
    pts = [(X0 - 60 + i * step, y + r.uniform(-amp, amp)) for i in range(int(WW / step) + 3)]
    p = spline(pts)
    p.lineTo(X1 + 200, Y1)
    p.lineTo(X0 - 200, Y1)
    p.close()
    g.fill(p, lin((0, y - amp), (0, y + 420), (0, color), (1, shade or tone(color, -.18))))
    return pts


def stars(g, n, y1, seed=0, color='#ffffff', a=.9, y0=Y0):
    r = g.rng(f'sao{seed}')
    for _ in range(n):
        x, y, q = r.uniform(X0, X1), r.uniform(y0, y1), r.uniform(1., 3.1) ** 1.05
        g.circle(x, y, q, color, a=a * r.uniform(.3, 1) * (1 - .6 * (y - y0) / (y1 - y0)))


def moon(g, x, y, r, color='#fff4cf'):
    g.glow(x, y, r * 4.2, color, .34)
    g.circle(x, y, r, lin((x - r, y - r), (x + r, y + r), (0, '#ffffff'), (1, color)))
    for dx, dy, q in ((-.3, -.2, .20), (.32, .22, .15), (.02, .46, .11), (.36, -.36, .09)):
        g.circle(x + dx * r, y + dy * r, q * r, tone(color, -.10), a=.55)


# ── cây cỏ ──
def tree(g, x, y, s, leaf=('#5f9d62', '#82bd74', '#b3dc92'), trunk='#8a6650', seed=0, bloom=None, sway=0., bare=False):
    """Gốc ở (x, y), cao khoảng s."""
    r = g.rng(f'cây{seed}')
    top = y - s * .62
    p = skia.Path()
    w = s * .050
    p.moveTo(x - w * 1.7, y)
    p.cubicTo(x - w * .8, y - s * .16, x - w * .9, y - s * .34, x - w * .55, top)
    p.lineTo(x + w * .55, top)
    p.cubicTo(x + w * .9, y - s * .34, x + w * .8, y - s * .16, x + w * 1.9, y)
    p.close()
    g.fill(p, lin((x - w * 1.6, 0), (x + w * 1.6, 0), (0, tone(trunk, .18)), (.45, trunk), (1, tone(trunk, -.30))))
    for d, h, ln in ((-1, .42, .24), (1, .36, .27), (-1, .55, .15), (1, .54, .16)):
        g.curve([(x, y - s * h), (x + d * s * ln * .55, y - s * (h + .10)), (x + d * s * ln, y - s * (h + .22))], w * .85, tone(trunk, -.10))
    C = [(-.27, .66, .17), (.28, .64, .18), (0, .60, .18), (-.17, .81, .19), (.18, .80, .19), (0, .92, .17), (-.36, .74, .11), (.38, .76, .11)]
    C = [(x + a * s + r.uniform(-.02, .02) * s + sway * b * s, y - b * s + r.uniform(-.02, .02) * s, q * s * r.uniform(.94, 1.06)) for a, b, q in C]
    for k, (dx, dy, m) in enumerate(((.03, .035, 1.), (0, 0, .94), (-.045, -.05, .62))):
        for a, b, q in C:
            pts = [(a + dx * s + math.cos(i / 9 * math.tau) * q * m * (1 + .10 * ((i * 7 + k) % 3 - 1)), b + dy * s + math.sin(i / 9 * math.tau) * q * m * (.94 + .10 * ((i * 5 + k) % 3 - 1))) for i in range(9)]
            g.blob(pts, leaf[k], a=1. if k < 2 else .62)
    for a, b, q in C:                                    # đốm lá sáng, tạo chất
        for _ in range(9):
            u, v = r.uniform(0, math.tau), r.uniform(.2, .95)
            X, Y = a + math.cos(u) * q * v, b + math.sin(u) * q * v
            c = bloom if bloom and r.random() < .8 else leaf[2] if Y < b else leaf[0]
            g.oval(X, Y, s * .016, s * .009, c, a=.85 if bloom else .55, rot=r.uniform(0, 180))


def bush(g, x, y, w, h, color='#6fae6a', seed=0, bloom=None):
    r = g.rng(f'bụi{seed}{x}')
    for k, (c, m, d) in enumerate(((tone(color, -.22), 1., 0), (color, .90, -.06), (tone(color, .22), .55, -.20))):
        n = 7
        pts = [(x - w / 2 * m, y)] + [(x + (i / (n - 1) - .5) * w * m, y + d * h - h * m * math.sin(math.pi * (.12 + .76 * i / (n - 1))) * r.uniform(.84, 1.08)) for i in range(n)] + [(x + w / 2 * m, y)]
        q = spline(pts, True, .42)
        g.fill(q, c, a=1 if k < 2 else .55)
    for _ in range(int(w / 9)):
        u, v = r.uniform(-.42, .42), r.uniform(.12, .82)
        X, Y = x + u * w, y - v * h * (1 - abs(u) * .9)
        if bloom:
            for i in range(5):
                g.circle(X + math.cos(i * 1.257) * 5, Y + math.sin(i * 1.257) * 5, 4.2, bloom)
            g.circle(X, Y, 3, '#fff2b0')
        else:
            g.oval(X, Y, 8, 4, tone(color, .3), a=.5, rot=r.uniform(-60, 60))


def palm(g, x, y, s, color='#3f8f74', trunk='#8d6a52', lean=.12, t=0.):
    top = (x + lean * s, y - s)
    g.stroke(spline([(x, y), (x + lean * s * .25, y - s * .5), top]), s * .045, trunk)
    for i in range(9):
        u = math.radians(-172 + i * 20.5) + math.sin(t * 1.1 + i) * .03
        L = s * (.44 + .05 * (i % 3))
        e = top[0] + math.cos(u) * L, top[1] + math.sin(u) * L * .62 + s * .10
        m = top[0] + math.cos(u) * L * .55, top[1] + math.sin(u) * L * .62 - s * .06
        p = skia.Path()
        p.moveTo(*top)
        p.quadTo(m[0], m[1] - s * .035, *e)
        p.quadTo(m[0], m[1] + s * .055, *top)
        g.fill(p, tone(color, .16 if i % 2 else -.10))


def grass(g, y0, y1, n, color, seed=0, h=(18, 46), x0=X0, x1=X1, lean=0., tip=None):
    r = g.rng(f'cỏ{seed}')
    for _ in range(n):
        y = lerp(y0, y1, r.random() ** .7)
        x, q = r.uniform(x0, x1), r.uniform(*h) * lerp(.55, 1.25, (y - y0) / max(1, y1 - y0))
        d = r.uniform(-.35, .35) + lean
        g.curve([(x, y), (x + d * q * .4, y - q * .6), (x + d * q, y - q)], max(1.4, q * .085), mix(color, tip or tone(color, .35), r.random()), a=.85)


def flowers(g, y0, y1, n, colors, seed=0, x0=X0, x1=X1, s=1.):
    r = g.rng(f'hoa{seed}')
    for _ in range(n):
        y = r.uniform(y0, y1)
        x, q = r.uniform(x0, x1), s * lerp(4, 9, (y - y0) / max(1, y1 - y0))
        c = r.choice(colors)
        g.line([(x, y + q * 3.2), (x, y)], max(1.3, q * .28), '#5d9660')
        for i in range(5):
            g.circle(x + math.cos(i * 1.257) * q * .75, y + math.sin(i * 1.257) * q * .7, q * .58, c)
        g.circle(x, y, q * .42, '#ffe38a')


# ── nhà cửa ──
def house(g, x, y, w, h, body, *, floors=3, cols=2, roof=None, trim='#fff3dd', shut='#5b8f84', lit=0., seed=0, awn=None, door=True, balcony=True, sign=None):
    """Mặt tiền nhà ống, chân nhà ở y. lit = tỉ lệ cửa sổ sáng đèn."""
    r = g.rng(f'nhà{seed}{x}')
    g.rect(x, y - h, w, h, lin((x, 0), (x + w, 0), (0, tone(body, .12)), (.6, body), (1, tone(body, -.10))))
    for _ in range(int(h / 60)):                          # vệt tường cũ
        X, Y = r.uniform(x, x + w * .8), r.uniform(y - h, y)
        g.rect(X, Y, r.uniform(20, w * .3), r.uniform(5, 16), tone(body, r.choice((-.12, .16))), r=5, a=.35)
    if roof:
        g.poly([(x - 16, y - h + 6), (x + 10, y - h - h * .10), (x + w - 10, y - h - h * .10), (x + w + 16, y - h + 6)], lin((0, y - h * 1.1), (0, y - h), (0, tone(roof, .10)), (1, tone(roof, -.14))))
        for i in range(int(w / 20)):
            g.line([(x + 14 + i * 20, y - h * 1.095), (x + 2 + i * 20.8, y - h + 4)], 2, tone(roof, -.26), a=.5)
    else:
        g.rect(x - 8, y - h - 10, w + 16, 20, trim, r=3)
    base = h * .30 if door else 0
    fh = (h - base) / floors
    for f in range(floors):
        Y = y - h + f * fh + fh * .18
        if f:
            g.rect(x, y - h + f * fh - 4, w, 8, trim, a=.8)
        for c in range(cols):
            W_ = w / cols * .50
            X = x + w * (c + .5) / cols - W_ / 2
            H_ = fh * .60
            on = r.random() < lit
            g.rect(X - 5, Y - 5, W_ + 10, H_ + 10, trim, r=4)
            g.rect(X, Y, W_, H_, lin((0, Y), (0, Y + H_), (0, '#ffd98a' if on else tone(shut, -.45)), (1, '#ffb765' if on else tone(shut, -.25))), r=2)
            if on:
                g.glow(X + W_ / 2, Y + H_ / 2, W_ * 1.7, '#ffb765', .30)
            else:
                g.poly([(X + W_ * .1, Y), (X + W_ * .4, Y), (X + W_ * .1, Y + H_ * .5)], '#ffffff', a=.10)
            g.line([(X + W_ / 2, Y), (X + W_ / 2, Y + H_)], 3, trim)
            g.line([(X, Y + H_ * .35), (X + W_, Y + H_ * .35)], 3, trim)
            for d in (-1, 1):                              # cánh chớp gỗ
                sx = X - W_ * .34 if d < 0 else X + W_
                g.rect(sx, Y - 2, W_ * .34, H_ + 4, shut, r=2)
                for q in range(5):
                    g.line([(sx + 3, Y + H_ * (q + .7) / 5.4), (sx + W_ * .34 - 3, Y + H_ * (q + .7) / 5.4)], 2, tone(shut, -.25), a=.8)
            if balcony and (f + c) % 2 == 0:
                g.rect(X - W_ * .35, Y + H_ + 6, W_ * 1.7, 6, tone(trim, -.35))
                for q in range(8):
                    g.line([(X - W_ * .33 + q * W_ * .235, Y + H_ * .74), (X - W_ * .33 + q * W_ * .235, Y + H_ + 8)], 2.4, tone(trim, -.45))
                g.line([(X - W_ * .35, Y + H_ * .74), (X + W_ * 1.33, Y + H_ * .74)], 4, tone(trim, -.45))
                bush(g, X + W_ * .5, Y + H_ + 6, W_ * .9, H_ * .28, '#5fa067', seed + f * 7 + c, r.choice((None, '#ff8fa8', '#ffd1e0')))
    if door:
        dy = y - base * .86
        g.rect(x + w * .10, dy, w * .80, base * .86, tone(body, -.42), r=4)
        if lit > .2:
            g.rect(x + w * .12, dy + 4, w * .76, base * .82, lin((0, dy), (0, y), (0, '#ffcf80'), (1, '#e98d52')), r=3, a=.92)
            g.glow(x + w * .5, y - base * .3, w * .8, '#ffb765', .32)
        for i in range(1, 4):
            g.line([(x + w * (.10 + .2 * i), dy), (x + w * (.10 + .2 * i), y)], 4, tone(shut, -.3))
    if awn:
        ay = y - base * .98
        n = 6
        for i in range(n):
            q = [(x + w * i / n, ay), (x + w * (i + 1) / n, ay), (x + w * (i + 1) / n + (i - n / 2 + 1) * 4, ay + 52), (x + w * i / n + (i - n / 2) * 4, ay + 52)]
            g.poly(q, awn if i % 2 else '#fff6e6')
            g.circle((q[2][0] + q[3][0]) / 2, ay + 52, w / n / 2, awn if i % 2 else '#fff6e6')
    if sign:
        g.rect(x + w * .14, y - base * 1.28, w * .72, 40, tone(body, -.5), r=6)
        g.text(sign, x + w * .5, y - base * 1.28 + 29, 24, '#ffeec4', align='center')


def lamp(g, x, y, h, color='#4a4a63', lit=0., arm=0):
    g.rect(x - 5, y - h, 10, h, lin((x - 5, 0), (x + 5, 0), (0, tone(color, .25)), (1, tone(color, -.2))))
    g.rect(x - 15, y - 26, 30, 26, tone(color, -.1), r=5)
    g.rect(x - 10, y - h * .34, 20, 9, color, r=4)
    X = x + arm
    if arm:
        g.curve([(x, y - h + 10), (x + arm * .4, y - h - 40), (X, y - h - 20)], 8, color)
    g.poly([(X - 20, y - h - 6), (X + 20, y - h - 6), (X + 27, y - h - 60), (X - 27, y - h - 60)], mix('#e8edf5', '#ffe2a0', lit))
    g.poly([(X - 34, y - h - 58), (X + 34, y - h - 58), (X, y - h - 90)], color)
    if lit:
        g.glow(X, y - h - 34, 210, '#ffc875', .55 * lit, core=.06)


def pool(g, x, y, r, color='#ffca7d', a=.4):
    """Vũng sáng elip trên mặt đất."""
    with g.at(x, y, 0, sx=1, sy=.24):
        g.glow(0, 0, r, color, a)


def lantern(g, x, y, r, color='#f2654f', lit=1., line=60, t=None, seed=0):
    sw = math.sin((t or 0) * 1.3 + seed) * 2.6
    with g.at(x, y - line, sw):
        g.line([(0, 0), (0, line)], 2.4, '#3a3145')
        if lit:
            g.glow(0, line + r, r * 3.4, mix(color, '#ffcf7a', .5), .42 * lit)
        g.oval(0, line + r, r, r * .84, rad((0, line + r), r * 1.1, (0, mix(color, '#fff0a8', .75 * lit)), (.6, mix(color, '#ffc070', .30 * lit)), (1, tone(color, -.16))))
        for k in (-.62, -.24, .24, .62):
            g.stroke(spline([(k * r * .5, line + r * .18), (k * r, line + r), (k * r * .5, line + r * 1.82)]), 1.8, tone(color, -.30), a=.6)
        g.rect(-r * .34, line + r * .06, r * .68, r * .16, '#5a3b34', r=2)
        g.rect(-r * .34, line + r * 1.76, r * .68, r * .16, '#5a3b34', r=2)
        g.line([(0, line + r * 1.9), (0, line + r * 2.6)], 3, '#e9b04f')


def wires(g, y, seed=0, color='#3c3850', n=4, a=.6):
    r = g.rng(f'dây{seed}')
    for i in range(n):
        q = y + i * 16
        g.curve([(X0, q), (X0 + WW * .3, q + r.uniform(20, 50)), (X0 + WW * .5, q - 6), (X0 + WW * .78, q + r.uniform(20, 50)), (X1, q)], 2.6, color, a=a)


# ── nền đất ──
def planks(g, y, color, *, vx=540, vy=None, n=26, gap=None, seed=0, shine=None):
    """Sàn ván hội tụ về điểm tụ; y là chân tường."""
    vy = vy if vy is not None else y - 420
    band(g, y, Y1, (0, tone(color, -.10)), (.35, color), (1, tone(color, -.16)))
    r = g.rng(f'ván{seed}')
    xs = [vx + (i - n / 2) * (WW * 1.9 / n) for i in range(n + 1)]
    f = lambda X, Y: vx + (X - vx) * (Y - vy) / (Y1 - vy)
    for i in range(n):
        c = tone(color, r.uniform(-.09, .10))
        g.poly([(f(xs[i], y), y), (f(xs[i + 1], y), y), (xs[i + 1], Y1), (xs[i], Y1)], c, a=.55)
        g.line([(f(xs[i], y), y), (xs[i], Y1)], 2.6, gap or tone(color, -.30), a=.55)
        for _ in range(2):
            Y = lerp(y, Y1, r.random() ** 1.4)
            g.line([(f(xs[i], Y), Y), (f(xs[i + 1], Y), Y)], 2.6, gap or tone(color, -.30), a=.5)
    if shine:
        g.oval(540, y + 190, 620, 130, rad((540, y + 190), 620, (0, shine, .5), (1, shine, 0)))
    g.rect(X0, y, WW, 60, lin((0, y), (0, y + 60), (0, '#241c36', .22), (1, '#241c36', 0)))


def pavers(g, y, color, *, vx=540, vy=None, cols=22, rows=11, seed=0, wet=None):
    vy = vy if vy is not None else y - 320
    band(g, y, Y1, (0, tone(color, -.06)), (1, tone(color, -.14)))
    r = g.rng(f'gạch{seed}')
    ys = [y + (Y1 - y) * (k / rows) ** 1.8 for k in range(rows + 1)]
    f = lambda X, Y: vx + (X - vx) * (Y - vy) / (Y1 - vy)
    st = WW * 2.0 / cols
    for k in range(rows):
        for i in range(cols + 1):
            a, b = vx + (i - cols / 2 - (k % 2) * .5) * st, vx + (i + 1 - cols / 2 - (k % 2) * .5) * st
            q = [(f(a, ys[k]) + 1.5, ys[k] + 1.2), (f(b, ys[k]) - 1.5, ys[k] + 1.2), (f(b, ys[k + 1]) - 2, ys[k + 1] - 1.6), (f(a, ys[k + 1]) + 2, ys[k + 1] - 1.6)]
            g.poly(q, tone(color, r.uniform(-.07, .12)), a=.9)
            if wet and r.random() < .35:
                g.poly(q, wet, a=r.uniform(.08, .26))


def water(g, y0, y1, t, color='#ffffff', n=60, seed=0, x0=X0, x1=X1, a=.5, cx=None, spread=260):
    """Ánh lấp lánh trên mặt nước; cx: cột sáng của mặt trời/trăng."""
    r = g.rng(f'nước{seed}')
    for i in range(n):
        u = r.random()
        y = lerp(y0, y1, u ** 1.5)
        x = r.uniform(x0, x1) if cx is None else cx + r.gauss(0, 1) * spread * (.25 + u)
        k = .5 + .5 * math.sin(t * r.uniform(1., 2.4) + r.uniform(0, 6.28))
        w = lerp(10, 74, u) * (.5 + k * .7)
        g.oval(x + math.sin(t * .6 + i) * 6, y, w, lerp(1.2, 4., u), color, a=a * k * k)


# ── trong nhà ──
def hole(g, path):
    q = skia.Paint(AntiAlias=True)
    q.setBlendMode(skia.BlendMode.kClear)
    g.c.drawPath(path, q)


def window(g, x, y, w, h, view=None, frame_='#fff6e8', bars=(2, 2), sill=True):
    """Cửa sổ. view(g) vẽ cảnh sau kính; không có view thì khoét thủng tường để lớp ngoài trời (độ sâu nhỏ) lộ ra và trôi riêng khi máy lia."""
    p = skia.Path()
    p.addRect(skia.Rect.MakeXYWH(x, y, w, h))
    g.rect(x - 22, y - 22, w + 44, h + 44, tone(frame_, -.14), r=6)
    g.rect(x - 16, y - 16, w + 32, h + 32, frame_, r=5)
    with g.clip(p):
        if view:
            view(g)
        else:
            hole(g, p)
        g.poly([(x + w * .08, y), (x + w * .30, y), (x - w * .02, y + h * .7), (x - w * .24, y + h * .7)], '#ffffff', a=.12)
    for i in range(1, bars[0]):
        g.rect(x + w * i / bars[0] - 6, y, 12, h, frame_)
    for i in range(1, bars[1]):
        g.rect(x, y + h * i / bars[1] - 6, w, 12, frame_)
    g.rect(x, y, w, 12, '#2a2140', a=.12)
    if sill:
        g.rect(x - 34, y + h + 16, w + 68, 24, tone(frame_, .1), r=4)
        g.rect(x - 34, y + h + 36, w + 68, 8, tone(frame_, -.3), r=3, a=.7)


def curtain(g, x, y, w, h, color, side=1, t=0., tie=True):
    n, sway = 6, math.sin(t * .8) * 6
    top = [(x + w * i / n, y) for i in range(n + 1)]
    pinch = .42 if tie else 1.
    for i in range(n):
        a, b = i / n, (i + 1) / n
        ax, bx = (a, b) if side > 0 else (1 - (1 - a), 1 - (1 - b))
        m = lambda u: x + (w * u * pinch if side > 0 else w * (1 - (1 - u) * pinch))
        e = lambda u: x + (w * u * lerp(pinch, 1, .5) if side > 0 else w * (1 - (1 - u) * lerp(pinch, 1, .5))) + sway
        p = skia.Path()
        p.moveTo(top[i][0], y)
        p.lineTo(top[i + 1][0], y)
        p.cubicTo(top[i + 1][0], y + h * .35, m(bx), y + h * .45, m(bx), y + h * .60)
        p.cubicTo(m(bx), y + h * .75, e(bx), y + h * .85, e(bx), y + h)
        p.lineTo(e(ax), y + h)
        p.cubicTo(e(ax), y + h * .85, m(ax), y + h * .75, m(ax), y + h * .60)
        p.cubicTo(m(ax), y + h * .45, top[i][0], y + h * .35, top[i][0], y)
        p.close()
        g.fill(p, tone(color, .16 if i % 2 else -.08))
    if tie:
        X = x if side > 0 else x + w * (1 - pinch)
        g.rect(X - 4, y + h * .585, w * pinch + 8, 20, tone(color, -.30), r=9)


def shelf(g, x, y, w, h, wood='#b98a63', rows=4, seed=0, back=None, full=.9):
    r = g.rng(f'kệ{seed}{x}')
    g.rect(x, y, w, h, back or tone(wood, -.35), r=5)
    rh = h / rows
    for k in range(rows):
        yb = y + (k + 1) * rh
        X = x + 14
        while X < x + w - 30:
            if r.random() > full:
                kind = r.random()
                if kind < .5:
                    plant(g, X + 24, yb - 8, 40, r.randint(0, 99))
                else:
                    g.rect(X + 4, yb - 56, 44, 48, '#f3dfc0', r=3)
                    g.heart(X + 26, yb - 32, 12, '#e88a8a')
                X += 58
                continue
            bw, bh = r.uniform(13, 27), rh * r.uniform(.52, .80)
            c = r.choice(('#d9776a', '#e0a35b', '#6f9e95', '#7c86b8', '#e7d2a8', '#a86f8f', '#5f7f9f', '#c9b18f'))
            g.rect(X, yb - 8 - bh, bw, bh, lin((X, 0), (X + bw, 0), (0, tone(c, .18)), (1, tone(c, -.14))), r=2)
            g.rect(X + 2, yb - 8 - bh * .82, bw - 4, 4, tone(c, .5), a=.8)
            X += bw + 2
        g.rect(x, yb - 9, w, 13, wood)
        g.rect(x, yb + 4, w, 12, '#1d1630', a=.20)
    g.rect(x - 7, y - 7, w + 14, 16, tone(wood, .12), r=3)
    for X in (x - 7, x + w - 7):
        g.rect(X, y, 14, h, tone(wood, -.05))


def plant(g, x, y, s, seed=0, pot='#d98a6a', leaf='#5fa276'):
    r = g.rng(f'chậu{seed}')
    n = 7
    for i in range(n):
        u = math.radians(-160 + i * 140 / (n - 1) + r.uniform(-8, 8))
        L = s * r.uniform(.9, 1.35)
        e = x + math.cos(u) * L, y - s * .55 + math.sin(u) * L
        m = x + math.cos(u) * L * .5, y - s * .55 + math.sin(u) * L * .62
        p = skia.Path()
        p.moveTo(x, y - s * .5)
        p.quadTo(m[0] - s * .16, m[1], *e)
        p.quadTo(m[0] + s * .18, m[1] + s * .1, x, y - s * .5)
        g.fill(p, tone(leaf, .16 if i % 2 else -.14))
        g.line([(x, y - s * .5), (lerp(x, e[0], .86), lerp(y - s * .5, e[1], .86))], max(1., s * .02), tone(leaf, -.3), a=.5)
    g.poly([(x - s * .34, y - s * .56), (x + s * .34, y - s * .56), (x + s * .25, y), (x - s * .25, y)], lin((x - s * .3, 0), (x + s * .3, 0), (0, tone(pot, .18)), (1, tone(pot, -.18))))
    g.rect(x - s * .38, y - s * .64, s * .76, s * .15, tone(pot, .08), r=3)


def frame(g, x, y, w, h, draw=None, wood='#c99a6b', paper='#fff6e4'):
    g.rect(x + 6, y + 9, w, h, '#241c36', r=4, a=.16)
    g.rect(x, y, w, h, wood, r=4)
    g.rect(x + 9, y + 9, w - 18, h - 18, paper)
    if draw:
        p = skia.Path()
        p.addRect(skia.Rect.MakeXYWH(x + 14, y + 14, w - 28, h - 28))
        with g.clip(p):
            draw(g, x + 14, y + 14, w - 28, h - 28)


def bulbs(g, pts, t, color='#ffd27a', n=16, sag=70, r=9, on=1.):
    """Dây đèn võng giữa các điểm."""
    k = 0
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        q = [(lerp(ax, bx, i / n), lerp(ay, by, i / n) + sag * 4 * (i / n) * (1 - i / n)) for i in range(n + 1)]
        g.curve(q, 2.6, '#3f3850', a=.75)
        for x, y in q[1:-1:1]:
            k += 1
            f = .80 + .20 * math.sin(t * 2.1 + k * 1.7)
            if on:
                g.glow(x, y + r + 4, r * 4.2, color, .42 * f * on)
            g.oval(x, y + r + 4, r * .72, r, mix(color, '#fffbe8', .5 * f))
            g.rect(x - 3, y, 6, 6, '#3f3850')


def pendant(g, x, y0, y, r=70, color='#e5875f', on=1.):
    g.line([(x, y0), (x, y - r * .8)], 4, '#3b3348')
    g.glow(x, y + 10, r * 4.6, '#ffce85', .40 * on)
    p = skia.Path()
    p.moveTo(x - r * .22, y - r * .85)
    p.cubicTo(x - r * .4, y - r * .5, x - r, y - r * .35, x - r, y)
    p.lineTo(x + r, y)
    p.cubicTo(x + r, y - r * .35, x + r * .4, y - r * .5, x + r * .22, y - r * .85)
    p.close()
    g.fill(p, lin((x - r, 0), (x + r, 0), (0, tone(color, .2)), (1, tone(color, -.2))))
    g.oval(x, y, r, r * .13, '#ffe9b8')
    g.circle(x, y + 5, r * .20, '#fffaf0')


def bench_far(g, x, y, w=220, color='#a97955'):
    for i in range(3):
        g.rect(x, y - 92 + i * 17, w, 11, tone(color, .06 * i), r=3)
    g.rect(x - 6, y - 40, w + 12, 12, color, r=3)
    for X in (x + 16, x + w - 24):
        g.rect(X, y - 92, 8, 92, '#4a4558')


def people(g, xs, y, h, color='#5b5878', a=.5, seed=0):
    """Bóng người xa, mờ, để phố và nhà ga có sự sống mà không tranh nhân vật."""
    r = g.rng(f'người{seed}')
    for x in xs:
        q = h * r.uniform(.88, 1.08)
        c = mix(color, r.choice(('#c97b6b', '#6b8fc9', '#c9a86b', '#8f6bc9')), .35)
        g.circle(x, y - q * .88, q * .12, c, a=a)
        p = skia.Path()
        p.addRoundRect(skia.Rect.MakeXYWH(x - q * .12, y - q * .75, q * .24, q * .40), q * .08, q * .08)
        g.fill(p, c, a=a)
        g.line([(x - q * .05, y - q * .38), (x - q * .08, y)], q * .06, c, a=a)
        g.line([(x + q * .05, y - q * .38), (x + q * .09, y)], q * .06, c, a=a)


# ── chuyển động nền ──
def rain(g, t, n=120, color='#dfeaff', a=.42, slant=-.16, speed=1500., ground=1500, seed=0, splash=True, ln=46):
    r = g.rng(f'mưa{seed}')
    H_ = Y1 - Y0
    p = skia.Path()
    for i in range(n):
        x, o, v = r.uniform(X0, X1 + 300), r.random(), r.uniform(.8, 1.2)
        y = Y0 + ((o + t * speed * v / H_) % 1) * H_
        X = x + slant * (y - Y0)
        p.moveTo(X, y)
        p.lineTo(X + slant * ln * v, y + ln * v)
    g.stroke(p, 2.6, color, a=a)
    if splash:
        for i in range(n // 3):
            x, y, o = r.uniform(X0, X1), r.uniform(ground - 120, Y1 - 60), r.random()
            u = (t * 1.6 + o) % 1
            k = int(t * 1.6 + o)
            x = X0 + (x - X0 + k * 397) % WW
            if u < .5:
                g.stroke(poly([(x - 14 * u * 2, y), (x, y - 3), (x + 14 * u * 2, y)], False), 2.2, color, a=a * (1 - u * 2))


def drift(g, t, n, colors, kind='lá', seed=0, speed=70., wind=38., s=10., a=.95, y0=Y0, y1=1980):
    """Vật rơi hoặc bay theo gió: 'lá', 'cánh hoa', 'đom đóm', 'tuyết hoa'."""
    r = g.rng(f'bay{seed}')
    H_ = y1 - y0
    for i in range(n):
        x, o, v, f, q = r.uniform(X0, X1), r.random(), r.uniform(.7, 1.3), r.uniform(0, 6.28), s * r.uniform(.7, 1.3)
        c = r.choice(colors)
        if kind == 'đom đóm':
            X, Y = x + math.sin(t * .5 * v + f) * 60, y0 + o * H_ + math.sin(t * .8 * v + f * 2) * 40
            k = clamp(math.sin(t * 1.6 * v + f * 3) * .8 + .5)
            g.glow(X, Y, q * 4, c, .7 * k)
            g.circle(X, Y, q * .35, '#fffbe0', a=k)
            continue
        Y = y0 + ((o + t * speed * v / H_) % 1) * H_
        X = X0 + (x - X0 + t * wind * v + math.sin(t * 1.4 * v + f) * 34) % WW
        w = abs(math.cos(t * 2.0 * v + f)) * .8 + .2
        ang = math.degrees(math.sin(t * 1.3 * v + f)) * .9 + 30
        fade = clamp((Y - y0) / 90) * clamp((y1 - Y) / 60)
        if kind == 'lá':
            with g.at(X, Y, ang, sx=1, sy=w):
                L = skia.Path()
                L.moveTo(-q * 1.5, 0)
                L.quadTo(0, -q * 1.1, q * 1.5, 0)
                L.quadTo(0, q * 1.1, -q * 1.5, 0)
                g.fill(L, c, a=a * fade)
                g.line([(-q * 1.8, 0), (q * 1.1, 0)], 1.6, tone(c, -.3), a=a * fade * .7)
        else:
            g.oval(X, Y, q, q * .62 * w, c, a=a * fade, rot=ang)


def fire(g, x, y, s, t):
    for k, c in ((1., '#ff9b4a'), (.62, '#ffd668'), (.30, '#fff6cf')):
        w = 1 + .08 * math.sin(t * 9 + k * 5)
        g.blob([(x - s * .2 * k, y), (x - s * .12 * k, y - s * .35 * k * w), (x + s * .03 * math.sin(t * 7), y - s * .75 * k * w), (x + s * .13 * k, y - s * .33 * k), (x + s * .2 * k, y)], c)
