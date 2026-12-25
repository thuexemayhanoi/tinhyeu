"""Diễn hoạt: keyframe nhiều kênh, gia tốc, chuyển động nối tiếp, giữ chân, thở, chớp mắt, đảo mắt, lò xo phụ.

Một động tác (MOT) là dict:
  dur, loop, keys = [(t, {kênh: giá trị, ...}[, kiểu gia tốc]), ...]
Mỗi kênh có đường riêng: kênh nào không nhắc ở một mốc thì đi thẳng tới mốc kế tiếp có nhắc nó.
Gia tốc là của đoạn đi TỚI mốc: 'io' chậm hai đầu, 'out' phanh dần, 'in' lao dần, 'back' vượt quá rồi về,
'anti' lấy đà ngược, 'lin' đều, 'hold' giữ rồi nhảy, 'soft' rất êm.
"""
import math
import random
from functools import lru_cache

from .draw import clamp, lerp, smooth
from .rig import REST, SWAP, TEXT, mirror

EASE = {
    'lin': lambda x: x,
    'io': lambda x: x * x * (3 - 2 * x),
    'soft': lambda x: x ** 3 * (x * (6 * x - 15) + 10),
    'out': lambda x: 1 - (1 - x) ** 3,
    'in': lambda x: x ** 2.4,
    'back': lambda x: 1 + 2.4 * (x - 1) ** 3 + 1.4 * (x - 1) ** 2,
    'anti': lambda x: 2.4 * x ** 3 - 1.4 * x ** 2,
    'hold': lambda x: 0. if x < 1 else 1.,
}
# trễ nối tiếp (giây): hông và ngực đi trước, tay và đầu theo sau, bàn tay sau cùng
LAG = {'nod': .035, 'tilt': .06, 'turn': .0, 'la': .045, 'ra': .045, 'lb': .05, 'rb': .05, 'le': .085, 're': .085, 'lt': .07, 'rt': .07,
       'lq': .11, 'rq': .11, 'lh': .02, 'rh': .02, 'bend': .025}


HANDS = (('lx', 'ly', 'lz', 'lg', 'lw', 'lG'), ('rx', 'ry_', 'rz', 'rg', 'rw', 'rG'))


class Clip:
    def __init__(self, keys, dur=None, loop=False, lag=1., back=None, base=None):
        self.dur = dur or max(k[0] for k in keys)
        self.back = back                                 # hết clip thì quay về mốc này rồi lặp (đoạn mở đầu chỉ diễn một lần)
        self.loop, self.lag = loop, lag
        tr = {}
        for k in sorted(keys, key=lambda k: k[0]):
            e = k[2] if len(k) > 2 else 'io'
            for c, v in k[1].items():
                if isinstance(v, tuple):
                    v, ee = v
                else:
                    ee = e
                tr.setdefault(c, []).append((k[0], v, ee))
        if not loop:                                     # kênh chưa nhắc ở mốc đầu thì xuất phát từ tư thế nền, không lấy trước giá trị về sau
            t0 = min(k[0] for k in keys)
            for c, ks in tr.items():
                if ks[0][0] > t0:
                    ks.insert(0, (t0, {**REST, **(base or {})}.get(c, 0.), 'io'))
        self.tracks = tr

    def channel(self, c, t):
        ks = self.tracks[c]
        if c not in TEXT:
            t = t - LAG.get(c, 0.) * self.lag
        if self.loop:
            t %= self.dur
        elif self.back is not None and t > self.dur:
            t = self.back + (t - self.back) % (self.dur - self.back)
        if t <= ks[0][0] and not (self.loop and len(ks) > 1):
            return ks[0][1]
        prev = nxt = None
        for i, k in enumerate(ks):
            if k[0] > t:
                nxt = k
                prev = ks[i - 1] if i else None
                break
        if nxt is None:
            if not self.loop or len(ks) == 1:
                return ks[-1][1]
            prev, nxt = ks[-1], (ks[0][0] + self.dur, ks[0][1], ks[0][2])
        elif prev is None:
            prev = (ks[-1][0] - self.dur, ks[-1][1], ks[-1][2])
        if isinstance(prev[1], str):
            return prev[1]
        x = (t - prev[0]) / max(1e-6, nxt[0] - prev[0])
        return lerp(prev[1], nxt[1], EASE[nxt[2]](clamp(x)))

    def at(self, t):
        out = {c: self.channel(c, t) for c in self.tracks}
        for h in HANDS:
            self._hand(out, h, t)
        return out

    def _around(self, c, t):
        """Hai mốc kề nhau của kênh c quanh thời điểm t (đã tính vòng lặp)."""
        ks = self.tracks[c]
        if self.loop:
            ks = [(ks[-1][0] - self.dur, *ks[-1][1:]), *ks, (ks[0][0] + self.dur, *ks[0][1:])]
        a = max((k for k in ks if k[0] <= t), key=lambda k: k[0], default=ks[0])
        b = min((k for k in ks if k[0] > t), key=lambda k: k[0], default=ks[-1])
        return a, b

    def _value(self, c, t, base=0.):
        return self.channel(c, t + (0. if c in TEXT else LAG.get(c, 0.) * self.lag)) if c in self.tracks else base

    def _hand(self, out, h, t):
        """Đích của tay (neo + lệch) không nội suy như số thường: đang buông thì đi thẳng tới đích mới, đổi neo thì trộn hai điểm."""
        x, y, z, g, w, _ = h
        if w not in self.tracks and g not in self.tracks:
            return
        t -= LAG.get(x, 0.) * self.lag
        if self.loop:
            t %= self.dur
        elif self.back is not None and t > self.dur:
            t = self.back + (t - self.back) % (self.dur - self.back)

        def aim(u):
            u = min(u, self.dur - 1e-5) if u >= self.dur and self.loop else u
            return self._value(g, u, ''), self._value(x, u), self._value(y, u), self._value(z, u)
        if w in self.tracks:
            a, b = self._around(w, t)
            if a[0] <= t < b[0] and (a[1] < .02) != (b[1] < .02):
                q = aim(b[0] if a[1] < .02 else a[0])
                out[g], out[x], out[y], out[z] = q
                return
        if g in self.tracks:
            _, b = self._around(g, t)
            if b[0] > t:
                a = max(self._around(c, b[0] - 1e-5)[0][0] for c in (x, y, z, g, w) if c in self.tracks)
                p, q = aim(a), aim(b[0])
                if a <= t and p[0] != q[0]:
                    e = EASE[b[2]](clamp((t - a) / max(1e-6, b[0] - a)))
                    out[h[5]] = ((1 - e, *p), (e, *q))


def mix_pose(a, b, k):
    """Trộn hai tư thế, k là phần của b. Kênh chữ nhảy ở giữa."""
    if k <= 0:
        return dict(a)
    out = dict(a)
    for c in set(a) | set(b):
        p, q = a.get(c, REST.get(c, 0.)), b.get(c, REST.get(c, 0.))
        if c in ('lG', 'rG'):
            continue
        out[c] = (q if k > .5 else p) if isinstance(p, str) or isinstance(q, str) else lerp(p, q, k)
    for h in HANDS:
        x, y, z, g, w, G = h
        out.pop(G, None)
        val = lambda d: d.get(G) or ((1., d.get(g, ''), d.get(x, 0.), d.get(y, 0.), d.get(z, 0.)),)
        wa, wb = a.get(w, 0.), b.get(w, 0.)
        one = b if wa < .02 else a if wb < .02 else None
        if one is not None:
            for c in (x, y, z, g):
                out[c] = one.get(c, REST.get(c, 0.))
            if one.get(G):
                out[G] = one[G]
        elif val(a) != val(b):
            out[G] = tuple((i[0] * (1 - k), *i[1:]) for i in val(a)) + tuple((i[0] * k, *i[1:]) for i in val(b))
    return out


def add_pose(a, d, k=1.):
    out = dict(a)
    for c, v in d.items():
        if not isinstance(v, str):
            out[c] = out.get(c, REST.get(c, 0.)) + v * k
    return out


# ── dáng đi ──────────────────────────────────────────────────
GAIT = dict(stride=.52, lift=.045, bounce=.014, sway=.012, lean=3., arm=24., elbow=20., duty=.60, crouch=.014, kick=.0, hip=.0, side=0., toe=0., head=1.4)


def gait(par, dist, yaw=58.):
    """Tư thế theo quãng đường đã đi (đơn vị H). Bàn chân trụ đứng yên tuyệt đối trên mặt đất: x bàn chân lùi đúng bằng quãng gốc tiến.

    Gốc nhân vật dời trên màn hình theo sin(yaw), nên tọa độ chân tính trên trục ra trước nhân đúng phép chiếu ấy.
    """
    g = {**GAIT, **par}
    st = g['stride']
    cyc = dist / st
    out = {}
    for q, off in (('R', 0.), ('L', .5)):
        ph = (cyc + off) % 1.
        d = g['duty']
        if ph < d:
            x = st * (d / 2 - ph)
            y, pit = 0., 34. * clamp((ph - d * .70) / (d * .30)) ** 2
            if ph < d * .16:
                pit = -16 * (1 - ph / (d * .16))
            pit += g['toe']
        else:
            u = (ph - d) / (1 - d)
            s = smooth(u)
            x = st * lerp(-d / 2, d / 2, s)
            y = g['lift'] * math.sin(math.pi * u ** .85) + g['kick'] * math.sin(math.pi * min(1., u * 1.3)) * (1 - u)
            pit = lerp(34., -16., u ** .7) + g['toe']
        out[q + 'x'], out[q + 'y'], out[q + 'p'] = x, y, pit
    a = math.tau * cyc
    sw = math.cos(a - .15)
    out['ry'] = -g['bounce'] * (1 + math.cos(2 * a - .5)) - g['crouch']
    out['rs'] = -g['sway'] * math.sin(a + .3)
    out['lean'] = g['lean'] + 1.1 * math.sin(2 * a)
    out['side'] = g['side'] + 1.6 * math.sin(a)
    out['twist'] = 5. * sw
    out['ra'], out['la'] = -sw * g['arm'] + 4, sw * g['arm'] + 4
    out['re'] = g['elbow'] + 12 * max(0., -math.cos(a - .55))
    out['le'] = g['elbow'] + 12 * max(0., math.cos(a - .55))
    out['nod'] = g['head'] * math.sin(2 * a + .9)
    out['tilt'] = 1.4 * math.sin(a - .4)
    return out


# ── sự sống ──────────────────────────────────────────────────
@lru_cache(maxsize=256)
def _blinks(seed):
    r, t, out = random.Random(f'chớp {seed}'), .5, []
    while t < 600:
        t += r.uniform(1.8, 4.8)
        out.append(t)
        if r.random() < .16:
            t += .27
            out.append(t)
    return out


def blink(seed, t):
    """0 mở … 1 nhắm; nhắm nhanh, mở chậm hơn."""
    v = 0.
    for m in _blinks(seed):
        if m > t + .2:
            break
        d = t - m
        if -.07 < d <= 0:
            v = max(v, smooth(1 + d / .07))
        elif 0 < d < .13:
            v = max(v, smooth(1 - d / .13))
    return v


@lru_cache(maxsize=65536)
def _u(key, i):
    return random.Random(f'{key}:{i}').uniform(-1, 1)


def drift(key, t, rate=.5):
    """Nhiễu mượt −1..1."""
    x = t * rate
    i = math.floor(x)
    return lerp(_u(key, i), _u(key, i + 1), smooth(x - i))


def life(seed, t, k=1.):
    """Thở, đổi trọng tâm, đảo đầu rất nhẹ. Trả (cộng vào thân, cộng vào mặt)."""
    ph = _u(seed, 77) * 3
    b = math.sin(math.tau * .27 * t + ph)
    b2 = math.sin(math.tau * .27 * t + ph - .7)
    w = drift(f'{seed}w', t, .22)
    body = dict(ry=-.0022 * (1 - b) * k, bend=.9 * b * k, lh=.10 * b2 * k, rh=.10 * b2 * k, rs=.006 * w * k, side=.7 * w * k,
                nod=(.9 * drift(f'{seed}n', t, .45) - .4 * b2) * k, turn=2.2 * drift(f'{seed}q', t, .28) * k, tilt=1.4 * drift(f'{seed}t', t, .25) * k,
                la=1.1 * b2 * k, ra=1.0 * b2 * k, le=1.4 * drift(f'{seed}e', t, .4) * k, re=1.4 * drift(f'{seed}f', t, .37) * k)
    # mắt đảo giật nhẹ (saccade) rồi giữ
    i = math.floor(t * .85 + ph)
    u = clamp((t * .85 + ph - i) * 9)
    gx, gy = (lerp(_u(f'{seed}x', i - 1), _u(f'{seed}x', i), u), lerp(_u(f'{seed}y', i - 1), _u(f'{seed}y', i), u))
    return body, dict(gx=.13 * gx * k, gy=.09 * gy * k)


class Spring:
    """Lò xo giảm chấn cho tóc, váy, phụ kiện: theo vận tốc và gia tốc điểm treo."""

    def __init__(self, freq=2.2, damp=.28, gain=1.):
        self.w, self.d, self.g = math.tau * freq, damp, gain
        self.x = self.v = 0.
        self.last = self.lv = None

    def step(self, pos, dt, n=4):
        if self.last is None:
            self.last, self.lv = pos, 0.
        vel = (pos - self.last) / dt
        acc = (vel - self.lv) / dt
        self.last, self.lv = pos, vel
        force = (acc * .020 + vel * .22) * self.g
        for _ in range(n):
            h = dt / n
            a = self.w ** 2 * (force - self.x) - 2 * self.d * self.w * self.v
            self.v += a * h
            self.x += self.v * h
        self.x = clamp(self.x, -1.6, 1.6)
        return self.x
