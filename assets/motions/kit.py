"""Đồ nghề viết động tác. Luôn viết cho người đang quay sang PHẢI màn hình: tay phải (r) gần khán giả, tay trái (l) ở xa.
Người quay trái được engine soi gương tự động. Neo chạm: 'mouth', 'cheek_n' (bên gần), 'O.crown_f' (bên xa, người kia)."""
import math

from engine.registry import asset

SIT = dict(sit=1., Lx=.185, Rx=.170, Lz=.045, Rz=-.040, Lk=10, Rk=10)          # ngồi ghế 205 px, chân chạm đất
FLOOR = dict(sit=1., seat=22., Lx=.205, Rx=.185, Lz=.040, Rz=-.035, Lk=6, Rk=6)  # ngồi bệt co gối


def mot(id, name, dur, keys=None, *, use, tags=(), loop=False, back=None, base=None, A=None, B=None, gait=None, **k):
    """back: hết `dur` thì lặp lại từ giây này. A, B: phần của hai người trong động tác đôi."""
    b = dict(dur=dur, loop=loop, back=back, base=base or {}, **k)
    if keys:
        b['keys'] = keys
    if gait is not None:
        b['gait'] = gait
    if A:
        b.update(pair=True, A=A, B=B)
    asset(id, name, group='motions', tags=(('đôi',) if A else ('đơn',)) + tuple(tags), use=use, seconds=dur, loop=bool(loop or back is not None or gait is not None))(b)


def R(x=0., y=0., z=0., at='', w=1., k=0., q=0., s=None):
    """Tay phải (gần) bằng IK: tới điểm (trước, cao, trái) so với hõm cổ hoặc so với neo `at`."""
    d = dict(rx=x, ry_=y, rz=z, rw=w, rk=k, rq=q, rg=at)
    if s:
        d['rs_'] = s
    return d


def L(x=0., y=0., z=0., at='', w=1., k=0., q=0., s=None):
    """Tay trái (xa) bằng IK."""
    d = dict(lx=x, ly=y, lz=z, lw=w, lk=k, lq=q, lg=at)
    if s:
        d['ls'] = s
    return d


def fk(side, a, b=7., e=14., t=10., q=0., s=None):
    """Tay thả theo góc: a vung trước, b dang, e gập khuỷu, t xoay trong."""
    d = {side + 'a': a, side + 'b': b, side + 'e': e, side + 't': t, side + 'w': 0., side + 'q': q}
    if s:
        d['ls' if side == 'l' else 'rs_'] = s
    return d


def wave(f, dur, n=12, t0=0., ease='lin'):
    """Lấy mẫu hàm f(u 0..1) → keyframe đều, dùng cho nhịp lặp."""
    return [(t0 + dur * i / n, f(i / n), ease) for i in range(n + 1)]


S = lambda u, p=0.: math.sin(math.tau * (u + p))
C = lambda u, p=0.: math.cos(math.tau * (u + p))
