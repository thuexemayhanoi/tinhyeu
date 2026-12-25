"""Bút vẽ vector trên Skia (CPU). Tọa độ là pixel thế giới, y hướng xuống.

Màu: '#rrggbb' hoặc (r, g, b). Mọi hàm nhận `a` (0..1) là độ đục, `blur` là sigma làm mềm biên.
"""
import math
import random
from contextlib import contextmanager
from functools import lru_cache
from pathlib import Path

import skia

FONTS = Path(__file__).resolve().parents[1] / 'assets/fonts'
INK = '#2f2a3d'


def clamp(x, lo=0., hi=1.):
    return lo if x < lo else hi if x > hi else x


def lerp(a, b, k):
    return a + (b - a) * k


def smooth(x):
    x = clamp(x)
    return x * x * (3 - 2 * x)


@lru_cache(maxsize=8192)
def rgb(c):
    if isinstance(c, str):
        h = c.lstrip('#')
        return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
    return tuple(int(v) for v in c[:3])


def mix(a, b, k):
    a, b = rgb(a), rgb(b)
    return tuple(round(x + (y - x) * k) for x, y in zip(a, b))


def tone(c, k):
    """k < 0 tối và lạnh đi, k > 0 sáng và ấm lên."""
    return mix(c, (28, 22, 52), -k) if k < 0 else mix(c, (255, 248, 232), k)


def argb(c, a=1.):
    r, g, b = rgb(c)
    return skia.ColorSetARGB(round(clamp(a) * 255), r, g, b)


def _stops(stops):
    cols, pos = [], []
    for s in stops:
        cols.append(argb(s[1], s[2] if len(s) > 2 else 1.))
        pos.append(float(s[0]))
    return cols, pos


def lin(p0, p1, *stops):
    """Gradient thẳng; stops = (vị trí 0..1, màu[, độ đục])."""
    c, p = _stops(stops)
    return skia.GradientShader.MakeLinear([skia.Point(*p0), skia.Point(*p1)], c, p)


def rad(c, r, *stops):
    k, p = _stops(stops)
    return skia.GradientShader.MakeRadial(skia.Point(*c), float(r), k, p)


def spline(pts, closed=False, k=.5):
    """Đường cong Catmull-Rom đi qua mọi điểm."""
    p, n = skia.Path(), len(pts)
    p.moveTo(*map(float, pts[0]))
    if n == 2:
        p.lineTo(*map(float, pts[1]))
        return p
    for i in range(n if closed else n - 1):
        if closed:
            a, b, c, d = pts[(i - 1) % n], pts[i], pts[(i + 1) % n], pts[(i + 2) % n]
        else:
            a, b, c, d = pts[max(i - 1, 0)], pts[i], pts[i + 1], pts[min(i + 2, n - 1)]
        p.cubicTo(b[0] + (c[0] - a[0]) * k / 3, b[1] + (c[1] - a[1]) * k / 3,
                  c[0] - (d[0] - b[0]) * k / 3, c[1] - (d[1] - b[1]) * k / 3, float(c[0]), float(c[1]))
    if closed:
        p.close()
    return p


def poly(pts, closed=True):
    p = skia.Path()
    p.moveTo(*map(float, pts[0]))
    for q in pts[1:]:
        p.lineTo(*map(float, q))
    if closed:
        p.close()
    return p


@lru_cache(maxsize=16)
def face(name):
    f = {'chu': 'BeVietnamPro-SemiBold.ttf', 'thuong': 'BeVietnamPro-Regular.ttf', 'tay': 'PatrickHand-Regular.ttf'}[name]
    return skia.Typeface.MakeFromFile(str(FONTS / f))


@lru_cache(maxsize=256)
def _blur(s):
    return skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, s)


BLEND = {None: skia.BlendMode.kSrcOver, 'add': skia.BlendMode.kPlus, 'screen': skia.BlendMode.kScreen,
         'multiply': skia.BlendMode.kMultiply, 'overlay': skia.BlendMode.kOverlay, 'soft': skia.BlendMode.kSoftLight,
         'atop': skia.BlendMode.kSrcATop, 'in': skia.BlendMode.kSrcIn, 'dstin': skia.BlendMode.kDstIn}


class Pen:
    def __init__(self, canvas, t=0.):
        self.c, self.t = canvas, t

    def paint(self, fill, a=1., blur=0., blend=None):
        p = skia.Paint(AntiAlias=True)
        if isinstance(fill, skia.Shader):
            p.setShader(fill)
            p.setAlphaf(clamp(a))
        else:
            p.setColor(argb(fill, a))
        if blur > .05:
            p.setMaskFilter(_blur(round(float(blur), 1)))
        if blend:
            p.setBlendMode(BLEND[blend])
        return p

    # ── mảng ──
    def fill(self, path, fill, a=1., blur=0., blend=None):
        self.c.drawPath(path, self.paint(fill, a, blur, blend))

    def stroke(self, path, w, color, a=1., blur=0., blend=None, cap='round', dash=None):
        p = self.paint(color, a, blur, blend)
        p.setStyle(skia.Paint.kStroke_Style)
        p.setStrokeWidth(float(w))
        p.setStrokeCap(skia.Paint.kRound_Cap if cap == 'round' else skia.Paint.kButt_Cap)
        p.setStrokeJoin(skia.Paint.kRound_Join)
        if dash:
            p.setPathEffect(skia.DashPathEffect.Make([float(d) for d in dash], 0))
        self.c.drawPath(path, p)

    def poly(self, pts, fill, line=0, ink=INK, **k):
        q = poly(pts)
        self.fill(q, fill, **k)
        if line:
            self.stroke(q, line, ink)

    def blob(self, pts, fill, line=0, ink=INK, **k):
        q = spline(pts, True)
        self.fill(q, fill, **k)
        if line:
            self.stroke(q, line, ink)

    def rect(self, x, y, w, h, fill, r=0, line=0, ink=INK, a=1., blur=0., blend=None, la=1.):
        b = skia.Rect.MakeXYWH(float(x), float(y), float(w), float(h))
        p = self.paint(fill, a, blur, blend)
        self.c.drawRoundRect(b, float(r), float(r), p) if r else self.c.drawRect(b, p)
        if line:
            q = skia.Path()
            q.addRoundRect(b, float(r), float(r))
            self.stroke(q, line, ink, la)

    def oval(self, x, y, rx, ry, fill, line=0, ink=INK, a=1., blur=0., blend=None, rot=0., la=1.):
        b = skia.Rect.MakeLTRB(float(x - rx), float(y - ry), float(x + rx), float(y + ry))
        if rot:
            self.c.save()
            self.c.rotate(float(rot), float(x), float(y))
        self.c.drawOval(b, self.paint(fill, a, blur, blend))
        if line:
            q = skia.Path()
            q.addOval(b)
            self.stroke(q, line, ink, la)
        if rot:
            self.c.restore()

    def circle(self, x, y, r, fill, **k):
        self.oval(x, y, r, r, fill, **k)

    # ── nét ──
    def line(self, pts, w, color, **k):
        self.stroke(poly(pts, False), w, color, **k)

    def curve(self, pts, w, color, closed=False, **k):
        self.stroke(spline(pts, closed), w, color, **k)

    # ── ánh sáng ──
    def glow(self, x, y, r, color, a=.6, blend='screen', core=0.):
        self.circle(x, y, r, rad((x, y), r, (0, color, 1), (max(core, .001), color, 1), (lerp(core, 1, .45), color, .32), (1, color, 0)), a=a, blend=blend)

    def heart(self, x, y, s, fill, rot=0., **k):
        with self.at(x, y, rot, s):
            self.fill(HEART, fill, **k)

    # ── chữ ──
    def text(self, s, x, y, size, color, font='chu', align='left', a=1.):
        f = skia.Font(face(font), float(size))
        w = f.measureText(s)
        x -= w * {'left': 0, 'center': .5, 'right': 1}[align]
        self.c.drawString(s, float(x), float(y), f, self.paint(color, a))
        return w

    # ── hệ tọa độ ──
    @contextmanager
    def at(self, x=0., y=0., rot=0., s=1., sx=None, sy=None):
        self.c.save()
        self.c.translate(float(x), float(y))
        if rot:
            self.c.rotate(float(rot))
        self.c.scale(float(s if sx is None else sx), float(s if sy is None else sy))
        try:
            yield self
        finally:
            self.c.restore()

    @contextmanager
    def layer(self, a=1., bounds=None, filt=None, color=None, blend=None):
        p = skia.Paint()
        p.setAlphaf(clamp(a))
        if filt:
            p.setImageFilter(filt)
        if color:
            p.setColorFilter(color)
        if blend:
            p.setBlendMode(BLEND[blend])
        self.c.saveLayer(skia.Rect.MakeLTRB(*map(float, bounds)) if bounds else None, p)
        try:
            yield self
        finally:
            self.c.restore()

    @contextmanager
    def clip(self, path):
        self.c.save()
        self.c.clipPath(path, skia.ClipOp.kIntersect, True)
        try:
            yield self
        finally:
            self.c.restore()

    @staticmethod
    def rng(key):
        return random.Random(str(key))


def _heart():
    p = skia.Path()
    p.moveTo(0, .92)
    p.cubicTo(-.35, .62, -1.0, .22, -1.0, -.30)
    p.cubicTo(-1.0, -.72, -.70, -.92, -.46, -.92)
    p.cubicTo(-.22, -.92, -.06, -.74, 0, -.54)
    p.cubicTo(.06, -.74, .22, -.92, .46, -.92)
    p.cubicTo(.70, -.92, 1.0, -.72, 1.0, -.30)
    p.cubicTo(1.0, .22, .35, .62, 0, .92)
    p.close()
    return p


HEART = _heart()


def grade(r=1., g=1., b=1., lift=0., sat=1.):
    """Bộ lọc màu: nhân từng kênh, nâng vùng tối, chỉnh độ no màu."""
    lr, lg, lb = .2126, .7152, .0722
    s, i = sat, 1 - sat
    return skia.ColorFilters.Matrix([
        r * (lr * i + s), r * lg * i, r * lb * i, 0, lift,
        g * lr * i, g * (lg * i + s), g * lb * i, 0, lift,
        b * lr * i, b * lg * i, b * (lb * i + s), 0, lift,
        0, 0, 0, 1, 0])
