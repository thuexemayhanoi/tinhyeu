"""Dụng cụ chung cho máy quay: tìm chủ thể, đặt khuôn mặt vào khung 9:16, giữ khung trong vùng bối cảnh đã vẽ."""
import math

import numpy as np
import skia

from engine.draw import Pen, clamp, lerp, lin, rad, smooth
from engine.registry import asset, get
from engine.stage import H, TALL, W, X0, X1, Y0, Y1, Cam, cam_mix

__all__ = ['math', 'np', 'skia', 'Pen', 'clamp', 'lerp', 'lin', 'rad', 'smooth', 'asset', 'get', 'H', 'TALL', 'W', 'Cam', 'cam_mix', 'cam', 'trans', 'fit', 'head', 'pair', 'aim', 'ease', 'soft', 'wob', 'facing', 'grab']


def cam(id, name, *, use, tags=()):
    def keep(f):
        asset(id, name, group='camera', tags=('camera', *tags), use=use)(dict(kind='cam', fn=f))
        return f
    return keep


def trans(id, name, *, use, dur, tags=(), kind='trans', **extra):
    def keep(f):
        asset(id, name, group='camera', tags=('chuyển cảnh', *tags), use=use)(dict(kind=kind, fn=f, dur=dur, **extra))
        return f
    return keep


def fit(c, far=0.):
    """Đẩy khung vào trong vùng bối cảnh đã vẽ (không bao giờ hở mép), kể cả khi nghiêng máy. far: quãng được đi quá mép (nền nối gương)."""
    z = max(1., c.z)
    r = abs(math.radians(c.roll))
    hw, hh = (W / 2 * math.cos(r) + H / 2 * math.sin(r)) / z, (H / 2 * math.cos(r) + W / 2 * math.sin(r)) / z
    return Cam(clamp(c.x, X0 - far + hw, X1 + far - hw), clamp(c.y, Y0 + hh, Y1 - hh), z, c.roll, clamp(c.blur), clamp(c.front_blur))


def head(s, i, who, r=8):
    """Vị trí đầu đã làm mượt quanh khung i (bake xong nên nhìn được cả tương lai: máy đi trước, không rượt theo)."""
    F = s.frames
    a, b = max(0, i - r), min(len(F), i + r + 1)
    p = np.array([F[j].S[who].at('head') for j in range(a, b)])
    w = np.array([1 - abs(j - i) / (r + 1) for j in range(a, b)])
    x, y = (p * w[:, None]).sum(0) / w.sum()
    return float(x), float(y)


def pair(s, i, opt, r=8):
    ks = opt.get('who') and [opt['who']] or list(s.roles)
    P = [head(s, i, k, r) for k in ks]
    xs, ys = [p[0] for p in P], [p[1] for p in P]
    return (min(xs) + max(xs)) / 2, sum(ys) / len(ys), max(xs) - min(xs)


def aim(x, y, z, sx=.5, sy=.40, far=0., **k):
    """Máy quay sao cho điểm (x, y) của thế giới rơi vào vị trí (sx, sy) của khung hình."""
    return fit(Cam(x + W * (.5 - sx) / z, y + H * (.5 - sy) / z, z, **k), far)


def facing(s, i, who):
    return 1 if s.frames[i].S[who]._s >= 0 else -1


def ease(u):
    u = clamp(u)
    return u * u * u * (u * (u * 6 - 15) + 10)


def soft(u):
    """Vào nhanh ra rất chậm."""
    return 1 - (1 - clamp(u)) ** 3


def wob(seed, t, f=1.):
    """Nhiễu mượt không lặp, khoảng −1..1."""
    return sum(math.sin(t * f * w + seed * p) * a for w, p, a in ((1.7, 1.3, .5), (2.9, 4.1, .3), (4.7, 2.2, .2)))


def grab(canvas):
    return canvas.getSurface().makeImageSnapshot() if canvas.getSurface() else None
