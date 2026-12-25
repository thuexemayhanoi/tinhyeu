"""Ký hiệu cảm xúc và hạt trang trí vẽ quanh nhân vật: tim, hơi giận, chấm than, nốt nhạc, ngủ gật, lấp lánh."""
import math

from .draw import INK, clamp, lerp, tone
from .face import drop


def _pop(u):
    """Bật ra rồi giữ rồi tan, u 0..1."""
    s = 1 - math.exp(-u * 14) * math.cos(u * 26)
    return s * clamp((1 - u) * 6)


def hearts(g, x, y, r, t, k=1., n=5, color='#ff6b8b'):
    for i in range(n):
        u = (t * .42 + i / n) % 1
        q = i * 2.4
        px = x + math.sin(q) * r * 1.0 + math.sin(u * 5 + q) * r * .16
        py = y - r * (.2 + 1.35 * u)
        s = r * (.13 + .07 * math.sin(q * 3)) * clamp(u * 6)
        a = clamp((1 - u) * 2.4) * k
        g.heart(px, py, s * 1.18, '#ffffff', rot=math.sin(u * 4 + q) * 16, a=a)
        g.heart(px, py, s, color, rot=math.sin(u * 4 + q) * 16, a=a)
        g.oval(px - s * .42, py - s * .42, s * .16, s * .22, '#ffffff', a=a * .8)


def steam(g, x, y, r, t, k=1.):
    """Hơi giận xì hai bên đầu."""
    for s in (-1, 1):
        for i in range(3):
            u = (t * 1.1 + i / 3) % 1
            px, py = x + s * r * (1.02 + .62 * u), y - r * (.30 + .34 * u)
            R = r * lerp(.07, .20, u)
            a = clamp((1 - u) * 2) * clamp(u * 8) * k
            g.circle(px, py, R + 3, '#8b7f95', a=a * .7)
            g.circle(px, py, R, '#ffffff', a=a)


def vein(g, x, y, r, t, k=1.):
    """Dấu gân giận."""
    p = 1 + .10 * math.sin(t * 13)
    with g.at(x, y, 12, r * .22 * p * clamp(k)):
        for a in range(4):
            with g.at(0, 0, a * 90):
                g.curve([(.16, -.95), (.20, -.28), (.90, -.18)], .42, '#ffffff')
                g.curve([(.16, -.95), (.20, -.28), (.90, -.18)], .24, '#e8425a')


def mark(g, x, y, r, t, k=1., s='!'):
    u = clamp(t / 1.2)
    p = _pop(u * .82) * k
    if p <= .01:
        return
    with g.at(x, y, 10, r * .012 * p):
        for c, w in (('#ffffff', 16), ('#ff7a59' if s == '!' else '#5a8fe0', 0)):
            if s == '!':
                g.line([(0, -52), (0, -14)], 14 + w, c)
                g.circle(0, 8, 8 + w / 2, c)
            else:
                g.curve([(-17, -40), (-6, -56), (13, -52), (17, -36), (2, -22), (0, -10)], 13 + w, c)
                g.circle(0, 9, 8 + w / 2, c)


def notes(g, x, y, r, t, k=1.):
    for i in range(3):
        u = (t * .38 + i / 3) % 1
        px, py = x + r * (.55 + .5 * u) * (1 if i % 2 else -1) + math.sin(u * 7 + i) * r * .1, y - r * (.1 + 1.1 * u)
        a, s = clamp((1 - u) * 2.5) * clamp(u * 6) * k, r * .0085
        with g.at(px, py, math.sin(u * 6 + i) * 14, s):
            for c, w in (('#ffffff', 9), (('#ef7f79', '#2f9a94', '#8c6fd1')[i], 0)):
                g.oval(-8, 14, 10 + w / 2, 7.5 + w / 2, c, a=a, rot=-18)
                g.line([(1, 12), (1, -22), (16, -14)], 5 + w, c, a=a)


def zzz(g, x, y, r, t, k=1.):
    for i in range(3):
        u = (t * .32 + i / 3) % 1
        a = clamp((1 - u) * 2.5) * clamp(u * 5) * k
        px, py = x + r * (.55 + .55 * u + .08 * math.sin(u * 9)), y - r * (.15 + 1.0 * u)
        s = r * lerp(.10, .24, u)
        q = [(px - s, py - s), (px + s, py - s), (px - s, py + s), (px + s, py + s)]
        g.line(q, r * .13, '#ffffff', a=a)
        g.line(q, r * .062, '#6d78c9', a=a)


def star4(g, x, y, s, color, a=1., rot=0.):
    pts = []
    for i in range(8):
        R = s if i % 2 == 0 else s * .30
        q = math.radians(i * 45 + rot)
        pts.append((x + R * math.sin(q), y - R * math.cos(q)))
    g.poly(pts, color, a=a)


def sparkle(g, x, y, r, t, k=1., n=6, color='#ffd65c'):
    for i in range(n):
        u = (t * .8 + i * .37) % 1
        q = i * 2.39996
        px, py = x + math.cos(q) * r * (1.12 + .22 * math.sin(i * 5)), y + math.sin(q) * r * .92
        s = r * .15 * math.sin(math.pi * u)
        star4(g, px, py, s * 1.35, '#ffffff', a=k * .9)
        star4(g, px, py, s, color, a=k)


def shock(g, x, y, r, t, k=1.):
    """Vạch giật mình toả quanh đầu."""
    u = clamp(t / .8)
    for i in range(9):
        a = math.radians(-172 + i * 20.5)
        r0, r1 = r * lerp(1.12, 1.40, u ** .5), r * lerp(1.30, 1.66, u ** .5)
        g.line([(x + math.cos(a) * r0, y + math.sin(a) * r0), (x + math.cos(a) * r1, y + math.sin(a) * r1)], r * .042 * (1 - u) + .1, INK, a=k * clamp((1 - u) * 3))


def dots(g, x, y, r, t, k=1.):
    """Ba chấm ngập ngừng."""
    for i in range(3):
        a = clamp(((t * 1.6) % 4) - i * .8)
        g.circle(x + (i - 1) * r * .24, y, r * .085, '#ffffff', a=a * k)
        g.circle(x + (i - 1) * r * .24, y, r * .060, '#6b6380', a=a * k)


def sigh(g, x, y, r, t, k=1., dir=1):
    """Hơi thở dài bay khỏi miệng."""
    u = (t * .5) % 1
    if u < .75:
        v = u / .75
        px, py = x + dir * r * (.25 + .75 * v), y + r * (.05 + .10 * v)
        a = clamp(v * 5) * clamp((1 - v) * 2) * k * .9
        for q, w, c in ((0, .13, 0), (.17, .10, .06), (-.13, .09, .05)):
            g.circle(px + q * r, py - c * r, r * w * lerp(.7, 1.5, v) + 3, '#8f93ad', a=a * .5)
        for q, w, c in ((0, .13, 0), (.17, .10, .06), (-.13, .09, .05)):
            g.circle(px + q * r, py - c * r, r * w * lerp(.7, 1.5, v), '#ffffff', a=a)


HEAD_FX = {'hearts': hearts, 'steam': steam, 'notes': notes, 'zzz': zzz, 'sparkle': sparkle, 'shock': shock}


def on_actor(g, A, name, t, k=1.):
    """Đặt một ký hiệu theo đầu nhân vật. t là giây kể từ khi ký hiệu bật."""
    S = A.S
    x, y = S.at('head')
    r = S.r
    side = 1 if S._s < 0 else -1
    if name == 'vein':
        px, py = S.face(-58 if S.head_yaw > 0 else 58, 42, 1.1)[0]
        vein(g, px, py, r, t, k)
    elif name in ('!', '?'):
        mark(g, x - side * r * .95, y - r * 1.02, r, t, k, name)
    elif name == 'dots':
        dots(g, x - side * r * 1.15, y - r * .85, r, t, k)
    elif name == 'sigh':
        (px, py), _ = S.face(0, -36, 1.1)
        sigh(g, px, py, r, t, k, 1 if S._s >= 0 else -1)
    elif name == 'sweat':
        px, py = S.face(-60 if S.head_yaw > 0 else 60, 30, 1.05)[0]
        u = (t * .8) % 1
        drop(g, px, py + u * r * .3, r * .13, clamp(u * 6) * clamp((1 - u) * 4) * k)
    else:
        HEAD_FX[name](g, x, y, r, t, k)
