"""Đồ nghề chung cho đạo cụ. Đơn vị là pixel khi Đậu cao 850. Đồ cầm tay: gốc (0,0) là chỗ nắm. Đồ đặt sàn: gốc là giữa đáy."""
import math

from engine.draw import INK, clamp, lerp, lin, mix, rad, rgb, smooth, spline, poly, tone
from engine.registry import asset

OL = 5.


def prp(id, name, draw, *, use, tags=(), grip='tay', seat=None, follow=None, rot=0., flip=True, states='', **extra):
    asset(id, name, group='props', tags=('đạo cụ', *tags), use=use, grip=grip, states=states, **extra)(
        dict(draw=draw, seat=seat, follow=follow, rot=rot, flip=flip, grip=grip))


def tinted(L):
    def C(c):
        return tuple(int(clamp(v * k + L.lift * 255 * (1 - v / 255), 0, 255)) for v, k in zip(rgb(c), L.tint))
    return C


def vol(x0, x1, c, k=.22):
    """Gradient ngang tạo khối tròn."""
    return lin((x0, 0), (x1, 0), (0, tone(c, k)), (.35, c), (1, tone(c, -k)))


def drop_shadow(g, L, rx, ry=9, x=0, y=2):
    if L.shadow_a > .01:
        g.oval(x, y, rx, ry, L.shadow, a=min(.6, L.shadow_a * 1.35), blur=7)


def bow(g, x, y, s, c, ink, ol=OL):
    for d in (-1, 1):
        g.blob([(x, y), (x + d * s * .55, y - s * .55), (x + d * s * 1.05, y - s * .30), (x + d * s * 1.0, y + s * .30), (x + d * s * .5, y + s * .34)], c, ol, ink)
        g.curve([(x + d * s * .18, y), (x + d * s * .52, y - s * .10), (x + d * s * .74, y - s * .08)], ol * .7, tone(c, -.35))
        g.blob([(x, y + s * .05), (x + d * s * .5, y + s * .95), (x + d * s * .18, y + s * .85)], tone(c, -.10), ol * .8, ink)
    g.circle(x, y, s * .24, c, line=ol, ink=ink)
