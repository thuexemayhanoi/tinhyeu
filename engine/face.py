"""Gương mặt: mắt, mày, miệng, má nằm trên quả cầu đầu nên quay đầu là nét mặt trôi theo đúng phối cảnh.

Kênh mặt (thiếu lấy ở CALM):
  mắt    ul ur mí trên khép 0..1 (âm = mở to) · ll lr mí dưới đẩy lên · arc mắt cười ^ ^ · es cỡ mắt · gx gy hướng nhìn −1..1
         hl đốm sáng · shim ngấn nước
  mày    byl byr cao thấp · bal bar góc (+ đầu trong nhướng: buồn/lo, − đầu trong hạ: giận) · bc độ cong · bw độ dày
  miệng  mw rộng · mc cong (+ cười) · mo há · mr chu tròn · mk lệch · mt răng · mz môi run · mp chu môi · mg lưỡi
  da     blush má hồng · puff phồng má · nose mũi đỏ · gloom bóng tối trên trán
  nước   tear đọng mi · drip lệ lăn · sweat mồ hôi
  phụ    acc tâm trạng phụ kiện trên đầu −1 rũ … +1 vươn · quiver độ run
"""
import math

import skia

from .draw import clamp, lerp, mix, poly, rad, smooth, spline, tone

CALM = dict(ul=.05, ur=.05, ll=0., lr=0., arc=0., es=1., gx=0., gy=0., hl=1., shim=0., byl=0., byr=0., bal=0., bar=0., bc=.35, bw=1.,
            mw=1., mc=.35, mo=0., mr=0., mk=0., mt=0., mz=0., mp=0., mg=.5, blush=.25, puff=0., nose=0., gloom=0.,
            tear=0., drip=0., sweat=0., acc=0., quiver=0.)

# hình miệng khi nói: (há, rộng, tròn, răng, lưỡi)
VISEMES = {'X': (0, 1, 0, 0, 0), 'M': (0, .92, 0, 0, 0), 'F': (.16, .96, 0, .9, 0), 'L': (.40, 1.0, 0, .5, .9), 'K': (.36, 1.04, 0, .5, .3),
           'A': (1., 1.08, .10, .4, .6), 'E': (.46, 1.28, 0, .8, .5), 'O': (.76, .74, .85, 0, .3), 'U': (.38, .52, 1., 0, 0)}


def blend(a, b, k):
    out = dict(CALM)
    out.update(a)
    for c, v in b.items():
        out[c] = lerp(out.get(c, CALM.get(c, 0.)), v, k)
    return out


def speak(f, v, opened):
    """Đè khẩu hình lên biểu cảm: giữ độ cong và tâm trạng, chỉ đổi độ há, bề rộng, độ tròn."""
    if not v or v == 'X':
        return {**f, 'mo': f.get('mo', 0.) * .35}
    mo, mw, mr, mt, mg = VISEMES[v]
    out = {**CALM, **f}
    out.update(mo=clamp(mo * (.30 + .70 * opened) * .92 + .10 * (v not in 'MX')) if v != 'M' else 0., mw=lerp(1., mw, .9) * lerp(1., out['mw'], .45),
               mr=mr, mt=mt, mg=mg, mz=0., mp=out['mp'] * .3, mc=out['mc'] * .75)
    return out


def _eye(g, S, C, f, side, lash, t):
    s = 1 if side == 'l' else -1
    lon, lat = 25 * s + f['gx'] * 7.5, -5 + f['gy'] * 7
    (x, y), z = S.face(lon, lat)
    if z < .10:
        return
    vis = clamp((z - .10) / .5)
    r = S.r
    rx, ry = r * .118 * f['es'] * lerp(.45, 1., vis), r * .188 * f['es']
    up, lo = f['u' + side], f['l' + side]
    roll = S.head_roll
    ink = C('#2a2333')
    a = smooth(vis * 2.2)
    with g.at(x, y, roll):
        if f['arc'] > .5:                                      # mắt cười cong
            k = ry * (.62 + .1 * f['arc'])
            g.curve([(-rx * 1.35, k * .42), (0, -k * .55), (rx * 1.35, k * .42)], r * .062, ink, a=a)
            if lash:
                g.curve([(s * rx * 1.35, k * .42), (s * rx * 1.75, k * .22)], r * .042, ink, a=a)
            return
        shut = clamp(up)
        if shut > .90:                                         # nhắm
            k = ry * .34
            g.curve([(-rx * 1.25, -k * .1), (0, k), (rx * 1.25, -k * .1)], r * .055, ink, a=a)
            if lash:
                for q, d in ((.75, .9), (1.25, .55)):
                    g.line([(s * rx * q, k * .45), (s * rx * (q + .38), k * .45 + r * .05 * d)], r * .034, ink, a=a)
            return
        top = -ry * (1 - 2 * shut) if shut > 0 else -ry * (1 - up * .22)
        bot = ry * (1 - 1.05 * lo)
        el = skia.Path()
        el.addOval(skia.Rect.MakeLTRB(-rx, min(-ry, top), rx, ry))
        box = poly([(-rx * 2, top + ry * .10 * s * 0), (rx * 2, top), (rx * 2, bot + ry * .0), (-rx * 2, bot)])
        # mí trên và mí dưới là hai cung cong
        lid = spline([(-rx * 1.6, top + ry * .20), (0, top - ry * .02), (rx * 1.6, top + ry * .20)])
        dip = ry * (.06 + .42 * lo)                             # má đẩy mí dưới lên thành cung, không cắt phẳng
        lid.lineTo(rx * 1.6, bot + dip)
        lid.cubicTo(rx * .75, bot - dip * .42, -rx * .75, bot - dip * .42, -rx * 1.6, bot + dip)
        lid.close()
        with g.clip(lid if (shut > .02 or lo > .02) else box):
            g.fill(el, rad((0, ry * .35), ry * 1.5, (0, C('#5b4560')), (.62, ink), (1, ink)), a=a)
            hx, hy = -rx * .30, -ry * .42
            wob = math.sin(t * 9) * .05 * f['shim']
            h = f['hl']
            if h > .02:
                g.oval(hx, hy, rx * .36 * h * (1 + wob), ry * .27 * h * (1 - wob), '#ffffff', a=a)
                g.oval(rx * .34, ry * .40, rx * .20 * h, ry * .13 * h, '#ffffff', a=a * .85)
            if f['shim'] > .02:
                g.oval(0, ry * .78 + wob * ry, rx * .82, ry * .22, '#cfe8ff', a=a * .75 * f['shim'])
        if shut > .10:
            g.curve([(-rx * 1.12, top + ry * .17), (0, top - ry * .02), (rx * 1.12, top + ry * .17)], r * .048, ink, a=a * clamp(shut * 5 - .5))
        if lash and top < ry * .6:
            for q, d in ((.96, .34), (1.05, .02)):
                g.line([(s * rx * q * .92, top + ry * (.42 - d)), (s * rx * (q + .52), top + ry * (.24 - d))], r * .036, ink, a=a)
        if lo > .18:
            g.curve([(-rx * 1.02, bot + dip * .52), (0, bot - dip * .22), (rx * 1.02, bot + dip * .52)], r * .034, ink, a=a * clamp(lo * 3.2 - .5))


def _brow(g, S, C, f, side, thick):
    s = 1 if side == 'l' else -1
    lift, ang = f['by' + side], f['ba' + side]
    pts = []
    for q in (0., .5, 1.):
        lon = s * lerp(13, 37, q) + f['gx'] * 2
        lat = 21 + lift * 13 + ang * lerp(11, -7, q) + f['bc'] * 7 * math.sin(math.pi * q) - q * 2
        p, z = S.face(lon, lat, 1.)
        if z < .06:
            return
        pts.append(p)
    g.curve(pts, S.r * .052 * thick * f['bw'], C('#4a3a52'))


def _mouth(g, S, C, f, t):
    r = S.r
    lat = -36 + f['mp'] * 3 - f['puff'] * 1
    mo, rnd = clamp(f['mo'], 0, 1.3), clamp(f['mr'])
    W = 13.5 * f['mw'] * (1 - .30 * rnd) * (1 - .45 * f['mp'])
    cur = f['mc']
    lift = cur * 8.5 * (1 - .65 * rnd)
    sk = f['mk'] * 5
    c, z = S.face(sk, lat)
    if z < .04:
        return
    a = smooth(clamp(z * 4))

    def q(u, v):                                               # u −1..1 theo bề ngang, v độ vĩ lệch
        return S.face(sk + u * W, lat + v)[0]
    ink = C('#3a2836')
    lw = r * .050
    cl, cr = lift + f['mk'] * 2.4, lift - f['mk'] * 2.4
    if f['mz'] > .05 and mo < .12:                             # môi mếu run
        n, k = 8, f['mz']
        pts = [q(lerp(-1, 1, i / n), lerp(cr, cl, i / n) * abs(lerp(-1, 1, i / n)) ** 1.3 + k * 2.0 * math.sin(i * 2.4 + t * 11) * (1 - .3 * abs(lerp(-1, 1, i / n)))) for i in range(n + 1)]
        g.curve(pts, lw, ink, a=a)
        return
    if mo < .045:
        if f['mp'] > .4:                                       # chu môi
            g.curve([q(-.8, -1.5), q(0, 2.2), q(.8, -1.5)], lw, ink, a=a)
            g.curve([q(-.42, -6), q(0, -7.4), q(.42, -6)], lw * .7, ink, a=a * .55)
            return
        g.curve([q(-1, cr), q(-.5, cr * .22 - cur * 1.3), q(0, -cur * 2.6), q(.5, cl * .22 - cur * 1.3), q(1, cl)], lw, ink, a=a)
        if cur > .3:
            for u, v in ((-1, cr), (1, cl)):
                g.curve([q(u * .97, v + 1.8), q(u * 1.10, v - .4)], lw * .72, ink, a=a * clamp((cur - .3) * 2.2))
        return
    dep = 22 * mo * (1 + .18 * rnd)
    top = 4.2 * mo * (.35 + rnd) - cur * 1.4 * (1 - rnd)
    path = spline([q(-1, cr * (1 - .5 * rnd)), q(-.52, top + cr * .14), q(0, top * .92), q(.52, top + cl * .14), q(1, cl * (1 - .5 * rnd)),
                   q(.74, -dep * .62), q(0, -dep), q(-.74, -dep * .62)], True)
    g.fill(path, C('#6e2438'), a)
    with g.clip(path):
        if f['mt'] > .05 and mo > .10:
            hgt = min(5.0, dep * .36) * f['mt']
            g.fill(spline([q(-.84, 9), q(.84, 9), q(.80, top - hgt), q(0, top - hgt - .8), q(-.80, top - hgt)], True, .3), '#fffaf2', a)
        if f['mg'] > .05:
            g.fill(spline([q(-.62, -dep * 1.02), q(-.30, -dep * lerp(.80, .42, f['mg'])), q(.30, -dep * lerp(.80, .42, f['mg'])), q(.62, -dep * 1.02), q(0, -dep * 1.3)], True), C('#f0808a'), a)
    g.stroke(path, lw * .92, ink, a)


def draw(g, S, C, f, look, t):
    """Vẽ mặt lên đầu đã tô. look: dict(lash, brow, blush)."""
    f = {**CALM, **f}
    if f['quiver']:
        f['gx'] += .05 * f['quiver'] * math.sin(t * 31)
    r = S.r
    if f['gloom'] > .02:
        for i in range(4):
            lon = -18 + i * 12
            (x0, y0), z = S.face(lon, 40)
            (x1, y1), _ = S.face(lon, 22 - (i % 2) * 5)
            if z > .1:
                g.line([(x0, y0), (x1, y1)], r * .022, C('#5a5f86'), a=.55 * f['gloom'])
    if f['blush'] > .02:
        for s in (1, -1):
            (x, y), z = S.face(47 * s, -25)
            if z > .05:
                k = clamp(z * 2)
                R = r * (.25 + .05 * f['blush'])
                with g.at(x, y, S.head_roll, sx=lerp(.5, 1, k), sy=.66):
                    g.circle(0, 0, R, rad((0, 0), R, (0, C(look['blush']), 1), (.5, C(look['blush']), .7), (1, C(look['blush']), 0)), a=clamp(f['blush']) * .85 * k)
                if f['blush'] > .62:
                    for d in (-1, 0, 1):
                        g.line([(x + d * r * .085 * k + r * .025, y - r * .05), (x + d * r * .085 * k - r * .025, y + r * .05)], r * .022, C('#e0566a'), a=(f['blush'] - .62) * 1.9 * k)
    if f['nose'] > .02:
        (x, y), z = S.face(0, -17)
        if z > .1:
            g.circle(x, y, r * .12, C('#f0808a'), a=.6 * f['nose'], blur=r * .05)
    (x, y), z = S.face(0, -15, 1.0)
    if z > .02:                                                # sống mũi nhỏ cho biết hướng mặt
        d = math.sin(math.radians(S.head_yaw))
        with g.at(x, y, S.head_roll):
            g.curve([(d * r * .025, -r * .045), (d * r * .060, r * .012), (d * r * .005, r * .040)], r * .034, C('#a77f78'), a=.75 * clamp(abs(d) * 2.2))
    _mouth(g, S, C, f, t)
    for side in 'lr':
        _eye(g, S, C, f, side, look.get('lash'), t)
        _brow(g, S, C, f, side, look.get('brow', 1.))
    _wet(g, S, C, f, t)


def drop(g, x, y, s, a=1., color='#8fd0ff'):
    """Giọt nước hình lê."""
    p = skia.Path()
    p.moveTo(0, -1.25)
    p.cubicTo(.25, -.6, .72, -.15, .72, .30)
    p.cubicTo(.72, .75, .38, 1, 0, 1)
    p.cubicTo(-.38, 1, -.72, .75, -.72, .30)
    p.cubicTo(-.72, -.15, -.25, -.6, 0, -1.25)
    with g.at(x, y, 0, s):
        g.fill(p, rad((-.1, .1), 1.4, (0, '#e8f7ff'), (.55, color), (1, tone(color, -.18))), a=a)
        g.oval(-.24, .22, .15, .24, '#ffffff', a=a * .9)


def _wet(g, S, C, f, t):
    r = S.r
    if f['tear'] > .02:
        for s in (1, -1):
            (x, y), z = S.face(29 * s, -17)
            if z > .12:
                g.oval(x, y, r * .070 * f['tear'], r * .052 * f['tear'], '#dff3ff', a=.95)
                g.oval(x, y, r * .070 * f['tear'], r * .052 * f['tear'], '#7fbfee', a=.35)
    if f['drip'] > .02:
        for s, ph in ((1, 0.), (-1, .52)):
            u = (t * .62 + ph) % 1.
            lat = -15 - 58 * u ** 1.5
            (x, y), z = S.face((31 + 9 * u) * s, lat, 1.02)
            if z > .05:
                a = clamp(u * 7) * clamp((1 - u) * 6) * f['drip']
                (x0, y0), _ = S.face(30 * s, -14)
                g.line([(x0, y0), (x, y)], r * .035, '#cbe9ff', a=a * .55)
                drop(g, x, y, r * .072, a)
    if f['sweat'] > .02:
        (x, y), _ = S.face(-62 if S.head_yaw > 0 else 62, 34, 1.03)
        u = (t * .5) % 1.
        drop(g, x, y + u * r * .22, r * .11 * f['sweat'], clamp(u * 6) * clamp((1 - u) * 4))
