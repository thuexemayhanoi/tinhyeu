"""Sân khấu: bối cảnh nhiều lớp có chiều sâu, máy quay, diễn viên đã tính sẵn (bake), đạo cụ, hậu kỳ.

`Scene.bake()` chạy tuần tự một lần để tính tư thế, giữ chân, lò xo, hướng nhìn. `Scene.draw(canvas, i)` vẽ được bất kỳ khung nào
nên nhiều tiến trình chia nhau các đoạn. Mọi thứ gọi bằng ID.
"""
import math
from dataclasses import dataclass, field, replace

import numpy as np
import skia

from . import fx, rig
from .anim import EASE, Clip, Spring, add_pose, blink, drift, gait, life, mix_pose
from .body import Actor, Light
from .draw import Pen, argb, clamp, grade, lerp, lin, rad, smooth
from .face import CALM, blend, speak
from .registry import get
from .rig import mirror

W, H, FPS = 1080, 1920, 30
X0, X1, Y0, Y1 = -420, 1920, -140, 2060                  # vùng thế giới mà bối cảnh phải phủ kín
TALL = 850.                                              # chiều cao chuẩn của Đậu ở toàn cảnh


@dataclass
class Layer:
    """depth: 0 vô cực … 1 mặt phẳng nhân vật … >1 tiền cảnh. still(g) vẽ một lần; live(g, t) vẽ mỗi khung."""
    depth: float
    still: object = None
    live: object = None
    soft: float = 0.
    front: bool = False


@dataclass
class Cam:
    x: float = 540.
    y: float = 960.
    z: float = 1.
    roll: float = 0.
    blur: float = 0.                                     # mờ hậu cảnh 0..1
    front_blur: float = 0.                               # mờ nhân vật (kéo nét)


def cam_mix(a, b, k):
    return Cam(*(lerp(getattr(a, f), getattr(b, f), k) for f in ('x', 'y', 'z', 'roll', 'blur', 'front_blur')))


_STILL = {}


def _bleed(a):
    """Lớp xa có chân phẳng suốt bề ngang (tường, nước, phố) được kéo dài xuống đáy, để cận cảnh không hở khe giữa hai lớp."""
    on = a[..., 3] >= 250
    low = np.where(on.any(0), on.shape[0] - 1 - on[::-1].argmax(0), -1)
    mid = int(np.median(low))
    ok = abs(low - mid) <= 30
    if mid < 0 or mid >= on.shape[0] - 2 or ok.mean() < .95:
        return a
    a = a.copy()
    row = a[max(0, mid - 34):mid - 2][:, ok].reshape(-1, 4)
    a[mid - 2:] = np.median(row, axis=0).astype(np.uint8)
    return a


def still_image(bgid, i, layer, soft, bleed=False):
    key = (bgid, i, soft)
    if key not in _STILL:
        w, h = X1 - X0, Y1 - Y0
        s = skia.Surface(w, h)
        c = s.getCanvas()
        c.clear(0)
        c.translate(-X0, -Y0)
        layer.still(Pen(c, 0.))
        img = s.makeImageSnapshot()
        if bleed:
            img = skia.Image.fromarray(_bleed(img.toarray(colorType=skia.kRGBA_8888_ColorType)), colorType=skia.kRGBA_8888_ColorType, copy=True)
        k = max(soft, layer.soft)
        if k:
            s = skia.Surface(w, h)
            s.getCanvas().clear(0)
            p = skia.Paint()
            p.setImageFilter(skia.ImageFilters.Blur(k, k, skia.TileMode.kClamp))
            s.getCanvas().drawImage(img, 0, 0, skia.SamplingOptions(), p)
            img = s.makeImageSnapshot()
        A = img.toarray(colorType=skia.kRGBA_8888_ColorType)[..., 3]
        ys, xs = np.where(A.any(1))[0], np.where(A.any(0))[0]
        if not len(xs):
            ys = xs = np.array([0])
        x0, y0, x1, y1 = int(xs[0]), int(ys[0]), int(xs[-1]) + 1, int(ys[-1]) + 1
        solid = bool(A[y0:y1, x0:x1].min() == 255)               # cắt phần trống và đánh dấu lớp đục để vẽ nhanh
        s = skia.Surface.MakeRaster(skia.ImageInfo.MakeN32(x1 - x0, y1 - y0, skia.kOpaque_AlphaType if solid else skia.kPremul_AlphaType))
        s.getCanvas().clear(0)
        s.getCanvas().drawImage(img, -x0, -y0)
        _STILL[key] = s.makeImageSnapshot().makeRasterImage(), X0 + x0, Y0 + y0
    return _STILL[key]


BLURS = (0., .4, 1.)                                    # các mức mờ hậu cảnh vẽ sẵn; mức ở giữa được hòa từ hai mức cạnh


class Backdrop:
    def __init__(self, bgid):
        self.id = bgid if isinstance(bgid, str) else bgid['id']
        b = get(bgid).body if isinstance(bgid, str) else bgid
        self.b = b() if callable(b) else b
        self.layers = self.b['layers']
        self.light = self.b.get('light', Light())
        self.ground = self.b.get('ground', 1500)
        self.spots = self.b.get('spots', {})
        self.floor = next((i for i, L in enumerate(self.layers) if L.depth == 1 and L.still), 0)

    def warm(self):
        """Vẽ sẵn mọi lớp tĩnh (bản nét và bản mờ) trước khi tách tiến trình."""
        for i, L in enumerate(self.layers):
            if L.still:
                for q in BLURS[:1 if L.front else None]:
                    self.still(i, q)

    def still(self, i, q):
        L = self.layers[i]
        return still_image(self.id, i, L, q * 13 * (1.15 - .5 * L.depth), i < self.floor)

    def place(self, c, cam, depth):
        """Biến đổi máy quay cho một độ sâu: vật xa trôi chậm và phóng ít hơn."""
        z = 1 + (cam.z - 1) * lerp(.45, 1., min(depth, 1.)) * (1 if depth <= 1 else lerp(1, depth, .6))
        d = lerp(.10, 1., depth) if depth < 1 else depth
        c.translate(W / 2, H / 2)
        if cam.roll:
            c.rotate(cam.roll)
        c.scale(z, z)
        c.translate(-(540 + (cam.x - 540) * d), -(960 + (cam.y - 960) * lerp(.30, 1., min(depth, 1.))))

    def draw(self, c, cam, t, front=False):
        smp = skia.SamplingOptions(skia.FilterMode.kLinear)
        for i, L in enumerate(self.layers):
            if L.front != front:
                continue
            c.save()
            self.place(c, cam, L.depth)
            box = c.getLocalClipBounds()
            for edge in self.tiles(box):
                c.save()
                if edge is not None:                             # ra ngoài mép: nối bằng bản soi gương nên đi dạo dài vẫn liền cảnh
                    c.translate(2 * edge, 0)
                    c.scale(-1, 1)
                    c.clipRect(skia.Rect.MakeLTRB(X0, Y0 - 900, X1, Y1 + 900))
                if L.still:
                    k = clamp(cam.blur) if not front else 0.
                    hi = next(n for n, q in enumerate(BLURS) if q >= k - .02)
                    lo = max(0, hi - 1)
                    a = 1. if hi == 0 or BLURS[hi] - k < .02 else (k - BLURS[lo]) / (BLURS[hi] - BLURS[lo])
                    if a < 1:
                        c.drawImage(*self.still(i, BLURS[lo]), smp)
                    p = skia.Paint()
                    p.setAlphaf(a)
                    c.drawImage(*self.still(i, BLURS[hi]), smp, p)
                if L.live:
                    L.live(Pen(c, t), t)
                c.restore()
            c.restore()

    @staticmethod
    def tiles(box):
        """Bản gốc, cộng bản soi gương ở mép nào đang lộ trong khung."""
        return [None] + [X0] * (box.left() < X0) + [X1] * (box.right() > X1)


# ── nhân vật trong cảnh ─────────────────────────────────────
@dataclass
class Role:
    chr: str
    x: float = 540.
    face: int = 1                                        # +1 quay phải, −1 quay trái
    h: float = TALL
    seed: str = ''
    z: float = 0.
    moves: list = field(default_factory=list)            # [(t, 'MOT-xxx', {tùy chọn})]
    moods: list = field(default_factory=list)            # [(t, 'EXP-xxx')]
    looks: list = field(default_factory=list)            # [(t, 'B' | 'cam' | 'down' | 'up' | 'off' | (x, y))]
    says: list = field(default_factory=list)             # [(t, track khẩu hình)]
    props: list = field(default_factory=list)            # [(t0, t1, 'l'|'r', 'PRP-xxx', {trạng thái})]
    fx: list = field(default_factory=list)               # [(t0, t1, tên)]
    alive: float = 1.
    y: float = 0.                                        # lệch đứng khỏi mặt đất chung
    pose: dict = None                                    # kênh tư thế ghi đè suốt cảnh, ví dụ tay cầm đồ (viết cho người quay phải)


class _Mover:
    """Chuỗi động tác của một người, có hòa trộn khi đổi động tác.

    Động tác đôi có hai phần 'A', 'B'. Neo viết kiểu 'O.mouth' (người kia) và hậu tố `_n`/`_f` (bên gần/xa khán giả)
    được đổi thành tên thật theo hướng đang quay của từng người, nên soi gương hay đổi vai vẫn chạm đúng chỗ.
    """

    def __init__(self, who, role, scene):
        self.role, self.who, self.h, self.scene = role, who, role.h, scene
        self.scale = get(role.chr).body['build'].get('h', 1.)
        self.items = []
        face = role.face
        for m in sorted(role.moves, key=lambda m: m[0]):
            t0, mid, opt = m[0], m[1], (m[2] if len(m) > 2 else {})
            b = get(mid).body
            part = opt.get('as', who) if b.get('pair') else None
            it = dict(t=t0, id=mid, b=b, opt=opt, part=part, face=opt.get('face', face), x=opt.get('x', None))
            face = it['face']
            src = {**b, **b[part]} if part else b
            it['src'] = src
            if 'gait' in src:
                it['speed'] = opt.get('speed', src.get('speed', .6))
                g = dict(src['gait'])
                if part:                                 # đi đôi: cùng tốc độ và nhịp bước trên màn hình
                    q = TALL / (self.h * self.scale)
                    it['speed'] *= q
                    g['stride'] = g.get('stride', .52) * q
                it['gait'] = g
                if src.get('over'):
                    it['over'] = Clip(src['over'], src.get('over_dur'), True)
            else:
                it['clip'] = Clip(src['keys'], b['dur'], b.get('loop', False), b.get('lag', 1.), b.get('back'), src.get('base'))
            self.items.append(it)

    def pick(self, t):
        return max([j for j, it in enumerate(self.items) if it['t'] <= t + 1e-6] or [0])

    def face_at(self, t):
        """(hướng, phần đã quay sang hướng ấy từ hướng trước 0..1)"""
        if not self.items:
            return self.role.face, 1., self.role.face
        i = self.pick(t)
        it = self.items[i]
        old = self.items[i - 1]['face'] if i else it['face']
        return it['face'], smooth((t - it['t']) / it['opt'].get('fade', it['b'].get('fade', .30))) if i else 1., old

    def mate(self, it):
        o = it['opt'].get('with')
        return o or next((k for k in self.scene.roles if k != self.who), self.who)

    def base(self, i, t):
        """Vị trí gốc theo thời gian: cộng dồn quãng đi của mọi động tác trước đó."""
        x = self.role.x
        for j, it in enumerate(self.items[:i + 1]):
            if it['x'] is not None:
                x = it['x']
            if 'speed' in it:
                end = self.items[j + 1]['t'] if j + 1 < len(self.items) else 1e9
                x += self.dist(it, min(t, end) - it['t'], True) * it['face'] * self.h * self.scale
        return x

    @staticmethod
    def dist(it, u, root=False):
        """Quãng đi có khởi động và phanh êm (đơn vị H). opt: hot=đang đi sẵn, stop=giây dừng, still=băng chuyền (gốc đứng yên)."""
        u = max(0., u)
        v, ramp, hot = it['speed'], .30, it['opt'].get('hot') or it['opt'].get('still')
        if it['opt'].get('still'):                       # chân bước tại chỗ; chỉ dùng khi máy quay bám theo và nền tự trôi
            return 0. if root else v * u
        stop = it['opt'].get('stop')
        d = v * u if hot else v * (u * u / (2 * ramp) if u < ramp else u - ramp / 2)
        if stop is not None and u > stop - ramp:
            q = stop - ramp
            w = min(u, stop) - q
            d = v * (q if hot else q - ramp / 2) + v * (w - w * w / (2 * ramp))
        return d

    def pose(self, i, t):
        it = self.items[i]
        u = t - it['t']
        b = it['src']
        if 'gait' in it:
            yaw = b.get('yaw', 66.)
            p = gait(it['gait'], self.dist(it, u))
            if 'over' in it:                             # thân trên diễn riêng trong lúc chân bước
                q = it['over'].at(u)
                p = add_pose(p, q) if b.get('over_add') else {**p, **q}
            c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
            for q, z in (('L', .034), ('R', -.034)):
                X = p[q + 'x']
                p[q + 'x'], p[q + 'z'] = X * s, X * c + z
            p['yaw'] = yaw
            p.setdefault('turn', b.get('turn', -28.))
            p['_gait'] = 1.
            stop = it['opt'].get('stop')
            if stop is not None and u > stop - .30:
                p = mix_pose({k: v for k, v in p.items() if k != '_gait'}, {**rig.REST, **{k: v for k, v in p.items() if isinstance(v, str)}, **b.get('rest', {})}, smooth((u - stop + .30) / .45))
        else:
            p = dict(b.get('base', {}))
            p.update(it['clip'].at(u * it['opt'].get('rate', 1.) + it['opt'].get('from', 0.)))
        if it['face'] < 0:
            g = p.pop('_gait', None)
            p = mirror({**rig.REST, **p})
            if g:
                p['_gait'] = 1.
        for c in ('lg', 'rg'):
            if p.get(c):
                p[c] = self.anchor(p[c], it, t)
            G = p.get(c[0] + 'G')
            if G:
                p[c[0] + 'G'] = tuple((w, self.anchor(g, it, t) if g else g, *o) for w, g, *o in G)
        return p

    def anchor(self, a, it, t):
        who, name = a.split('.') if '.' in a else ('', a)
        face = it['face']
        if who == 'O':
            who = self.mate(it)
            face = self.scene.mov[who].face_at(t)[0]
        if name[-2:] in ('_n', '_f'):
            name = name[:-1] + ('r' if (name[-1] == 'n') == (face > 0) else 'l')
        return f'{who}.{name}' if who else name

    def at(self, t):
        if not self.items:
            return dict(rig.REST) if self.role.face > 0 else mirror(dict(rig.REST)), self.role.x, None
        i = self.pick(t)
        it = self.items[i]
        p, x = self.pose(i, t), self.base(i, t)
        fade = it['opt'].get('fade', it['b'].get('fade', .30))
        u = t - it['t']
        if i and u < fade:
            old = self.items[i - 1]
            q, xq = self.pose(i - 1, it['t'] if 'gait' in old else t), self.base(i - 1, it['t'])
            k = smooth(u / fade)
            q.pop('_gait', None)
            g = p.pop('_gait', None)
            p = mix_pose(q, p, k)
            if g:
                p['_gait'] = 1.
            if it['x'] is not None:
                x = lerp(xq, x, k)
        return p, x, it


def mirror_face(f):
    """Nét mặt viết cho người quay phải → người quay trái."""
    out = dict(f)
    for a, b in (('ul', 'ur'), ('ll', 'lr'), ('byl', 'byr'), ('bal', 'bar')):
        if a in f or b in f:
            out[a], out[b] = f.get(b, 0.), f.get(a, 0.)
    for c in ('gx', 'mk'):
        if c in f:
            out[c] = -f[c]
    return out


_GROUP = {**{k: 0. for k in ('ul', 'ur', 'll', 'lr', 'arc', 'es', 'gx', 'gy', 'hl', 'byl', 'byr', 'bal', 'bar', 'bc', 'bw')},
          **{k: .05 for k in ('mw', 'mc', 'mo', 'mr', 'mk', 'mt', 'mz', 'mp', 'mg', 'puff')},
          **{k: .18 for k in ('blush', 'nose', 'gloom', 'tear', 'drip', 'sweat', 'acc', 'shim', 'storm', 'quiver')}}


class _Mood:
    def __init__(self, items):
        self.items = [(t, get(i).body if isinstance(i, str) else i, i) for t, i in sorted(items, key=lambda m: m[0])] or [(0., dict(face={}), '')]

    @staticmethod
    def _val(b, u):
        f = dict(b.get('face', {}))
        if b.get('live'):
            f.update(b['live'](u))
        return f

    def at(self, t):
        """Mắt đổi trước, miệng theo sau 50 ms, màu da và nước mắt tới chậm hơn."""
        cur = None
        for i, (t0, b, _) in enumerate(self.items):
            f = {**CALM, 'storm': 0., **self._val(b, max(0., t - t0))}
            if cur is None:
                cur = (f, b, t0)
                continue
            if t < t0:
                break
            fade = b.get('fade', .24)
            old = cur[0]
            new = {}
            for c in f:
                k = smooth((t - t0 - _GROUP.get(c, 0.)) / (fade * (2.2 if _GROUP.get(c, 0) > .1 else 1.)))
                new[c] = lerp(old.get(c, 0.), f[c], k)
            cur = (new, b, t0, old)
        f, b, t0 = cur[:3]
        return f, b, t - t0

    def body(self, t):
        out = {}
        for i, (t0, b, _) in enumerate(self.items):
            k = 1. if i == 0 else smooth((t - t0) / .42)
            if t < t0 and i:
                break
            tgt = b.get('body', {})
            if b.get('move'):
                tgt = add_pose(tgt, b['move'](max(0., t - t0)))
                tgt = {c: v for c, v in tgt.items() if c in b['move'](0.) or c in b.get('body', {})}
                base0 = b.get('body', {})
                mv = b['move'](max(0., t - t0))
                tgt = {c: base0.get(c, 0.) + mv.get(c, 0.) for c in set(base0) | set(mv)}
            out = {c: lerp(out.get(c, 0.), tgt.get(c, 0.), k) for c in set(out) | set(tgt)}
        return out


@dataclass
class Frame:
    S: dict
    face: dict
    dyn: dict
    fx: dict


class Scene:
    """bg: ID bối cảnh. roles: {'A': Role, 'B': Role}. cams: [(t0, 'CAM-xxx', {tùy chọn})]. items: đạo cụ đặt trong cảnh
    [(ID, x, {trạng thái, 'front': bool, 'y': lệch})]."""

    def __init__(self, bg, dur, roles, cams=(), items=(), fps=FPS, subs=(), extra=None, size=1., three=None):
        self.back = Backdrop(bg)
        self.dur, self.fps, self.roles, self.items, self.subs, self.extra = dur, fps, roles, list(items), subs, extra
        self.three = three                              # None: dựng phẳng; dict: dựng bằng three.js (engine/stage3d.py)
        self.n = int(round(dur * fps))
        self.cams = [(c[0], c[1], c[2] if len(c) > 2 else {}) for c in cams]
        self.light = self.back.light
        self.frames = []

    # ── tính trước ──
    def bake(self):
        dt = 1 / self.fps
        ground = self.back.ground
        mood, spr, foot, head = {}, {}, {}, {}
        self.mov = mov = {}
        self.cast(mov)
        for k, r in self.roles.items():
            mood[k] = _Mood(self.auto[k]['moods'])
            spr[k] = dict(acc=Spring(2.6, .16, 1.5), hair=Spring(2.0, .30, 1.0), skirt=Spring(1.5, .34, 1.3), sway=Spring(1.8, .25, 1.))
            foot[k], head[k] = {}, None
        first = True
        self.frames = []
        for _, _, o in self.cams:                                # ô thứ hai của màn hình chia đôi cũng phải tính trước
            if o.get('other') is not None and not o['other'].frames:
                o['other'].bake()
        for i in range(-12, self.n):                             # chạy đà 12 khung cho lò xo ổn định
            t = max(0, i) * dt
            items, faces = {}, {}
            for k, r in self.roles.items():
                seed = r.seed or r.chr
                p, x, it = mov[k].at(t)
                walk = p.pop('_gait', None)
                body, eyes = life(seed, t, r.alive * (.45 if walk else 1.))
                p = add_pose(p, body)
                mb = mood[k].body(t)
                f, _, u = mood[k].at(t)
                face, turned, was = mov[k].face_at(t)
                if r.pose:
                    p.update(mirror(r.pose) if face < 0 else r.pose)
                w = lerp(was < 0, face < 0, turned)              # phần soi gương của nét mặt khi đang quay người
                if w > 0:
                    mb = mirror(mb) if w >= 1 else mix_pose({**dict.fromkeys(mirror(mb), 0.), **mb}, {**dict.fromkeys(mb, 0.), **mirror(mb)}, w)
                    m = mirror_face(f)
                    f = m if w >= 1 else {c: lerp(f[c], m[c], w) for c in f}
                p = add_pose(p, mb)
                sit = p.pop('sit', 0.)
                if sit:                                          # mông đặt đúng mặt ghế cao `seat` px dù người cao hay thấp
                    b = {**rig.BUILD, **get(r.chr).body['build']}
                    seat = p.pop('seat', 205.) + 37.
                    p['ry'] = p.get('ry', 0.) + sit * (seat * r.h / TALL / (r.h * b['h']) - (b['thigh'] + b['shin'] + b['ankle']) * .992)
                p.pop('seat', None)
                f['gx'] += eyes['gx']
                f['gy'] += eyes['gy']
                items[k] = dict(build=get(r.chr).body['build'], pose=p, x=x, y=ground + r.y, height=r.h, zb=r.z)
                faces[k] = [f, walk]
            self._feet(items, foot, faces, dt, first)
            got = rig.solve_pair(items)
            self._look(items, got, faces, head, t, dt, first)
            got = rig.solve_pair(items)
            dyn = {}
            for k, r in self.roles.items():
                S = got[k]
                hx, hy = S.at('head')
                px, _ = S.at('pelvis')
                s = spr[k]
                dyn[k] = dict(acc=s['acc'].step(hx / S.h, dt), hair=s['hair'].step(hx / S.h, dt), skirt=s['skirt'].step((px + .35 * (S.at('kn_l')[0] + S.at('kn_r')[0])) / S.h, dt),
                              sway=s['sway'].step(hx / S.h, dt))
                f = faces[k][0]
                f['ul'] = max(f['ul'], blink(r.seed or r.chr, t)) if f['arc'] < .5 else f['ul']
                f['ur'] = max(f['ur'], blink(r.seed or r.chr, t)) if f['arc'] < .5 else f['ur']
                for t0, tr in r.says:
                    j = (t - t0) * tr['fps']
                    if 0 <= j < len(tr['frames']):
                        a = tr['frames'][int(j)]
                        f = speak(f, a['v'], a['open'])
                        e = np.mean([q['open'] for q in tr['frames'][max(0, int(j) - 3):int(j) + 4]])
                        f['byl'] += .22 * e
                        f['byr'] += .22 * e
                faces[k][0] = f
            if i >= 0:
                self.frames.append(Frame(got, {k: v[0] for k, v in faces.items()}, dyn, {}))
            first = False
        return self

    def cast(self, mov):
        """Xếp vai: đặt chỗ và hướng cho động tác đôi, gom đạo cụ, biểu cảm, tiếng động mà động tác tự khai."""
        for k, r in self.roles.items():
            mov[k] = _Mover(k, r, self)
        duo = sorted({it['t'] for m in mov.values() for it in m.items if it['part']})
        for t in duo:
            got = {it['part']: (m, j, it) for m in mov.values() for j, it in enumerate(m.items) if it['part'] and it['t'] == t}
            if len(got) < 2:
                raise ValueError(f'động tác đôi ở {t}s cần đủ hai người, cùng mốc giờ, phần A và B')
            (ma, ja, ia), (mb, jb, ib) = got['A'], got['B']
            xa, xb = (m.base(j - 1, t) if j else m.role.x for m, j in ((ma, ja), (mb, jb)))
            d = ia['opt'].get('dir', 1 if xa <= xb else -1)
            cx = ia['opt'].get('cx', (xa + xb) / 2)
            b = ia['b']
            for (m, j, it), f, q in zip((got['A'], got['B']), b.get('faces', (1, -1)), b.get('xs', (-.2, .2))):
                it['face'], it['x'] = f * d, cx + q * d * TALL * m.h / TALL
        self.auto = {}
        for k, r in self.roles.items():
            props, moods, cues = list(r.props), list(r.moods), []
            for j, it in enumerate(mov[k].items):
                end = mov[k].items[j + 1]['t'] if j + 1 < len(mov[k].items) else self.dur + 1
                o, near = it['opt'], 'r' if it['face'] > 0 else 'l'
                rate = o.get('rate', 1.)
                if o.get('props', True):
                    for a, b, hand, pid, st in it['src'].get('props', ()):
                        hand = near if hand == 'n' else {'r': 'l', 'l': 'r'}[near]
                        props.append((it['t'] + a / rate, min(end, it['t'] + (b if b is not None else 1e9) / rate), hand, o.get('prop', pid), {**st, **o.get('state', {})}))
                if not r.moods:
                    moods += [(it['t'] + a / rate, e) for a, e in it['src'].get('moods', ())]
                cues += [(it['t'] + a / rate, sid, g) for a, sid, g in it['src'].get('cues', ()) if it['t'] + a / rate < end]
            self.auto[k] = dict(props=props, moods=moods, cues=cues)

    def steps(self, who):
        """Các mốc bàn chân chạm đất khi đi: [(giây, x)], dùng để đặt tiếng bước chân đúng khung."""
        out, was = [], {}
        for i, F in enumerate(self.frames):
            p = F.S[who].p
            for q in 'LR':
                on = p[q + 'y'] < .004 and p['hop'] < .004
                if on and was.get(q) is False:
                    out.append((i / self.fps, F.S[who].at('an_' + q.lower())[0]))
                was[q] = on
        return out

    def _feet(self, items, foot, faces, dt, first):
        """Giữ chân: bàn chân đang chạm đất đứng yên trên sàn; lệch quá ngưỡng thì tự nhấc bước sang chỗ mới."""
        for k, it in items.items():
            p = it['pose'] = {**rig.REST, **it['pose']}
            h = it['height'] * it['build'].get('h', 1.)
            a = math.radians(p['yaw'])
            s, c = math.sin(a), math.cos(a)
            x = it['x'] + p['x'] * h
            busy = any(v.get('go') for v in foot[k].values())
            for q in 'LR':
                f, sd = p[q + 'x'], p[q + 'z']
                want = (x + (f * s + sd * c) * h, (f * c - sd * s) * h)
                st = foot[k].setdefault(q, {})
                free = first or faces[k][1] or p[q + 'y'] > .004 or p['hop'] > .004
                if free or 'at' not in st:
                    st['at'], st['go'] = want, None
                    continue
                far = math.dist(want, st['at']) / h
                if st.get('go'):
                    g = st['go']
                    g['u'] = min(1., g['u'] + dt / g['T'])
                    u = smooth(g['u'])
                    at = lerp(g['a'][0], want[0], u), lerp(g['a'][1], want[1], u)
                    p[q + 'y'] = max(p[q + 'y'], .030 * math.sin(math.pi * g['u']))
                    p[q + 'p'] = p[q + 'p'] + 14 * math.sin(math.pi * g['u'])
                    st['at'] = at
                    if g['u'] >= 1:
                        st['go'] = None
                elif far > (.055 if busy else .030) and p[('R' if q == 'L' else 'L') + 'y'] < .012 or far > .30:   # chân kia đang nhấc thì chân này phải trụ
                    st['go'] = dict(a=st['at'], u=0., T=.24 if far < .2 else .20)
                    busy = True
                at = st['at']
                dx, dz = (at[0] - x) / h, at[1] / h
                p[q + 'x'], p[q + 'z'] = dx * s + dz * c, dx * c - dz * s

    def _look(self, items, got, faces, head, t, dt, first):
        """Mắt tới đích trước, đầu theo sau; cổ có giới hạn."""
        for k, r in self.roles.items():
            tgt, t0 = None, 0
            for a, v in r.looks:
                if a <= t + 1e-6:
                    tgt, t0 = v, a
            S, p, f = got[k], items[k]['pose'], faces[k][0]
            f['_'] = 0
            f.pop('_')
            w = 1.
            if tgt is None or tgt == 'off':
                want = (S.head_yaw, p['nod'])
                w = 0.
            elif tgt == 'cam':
                want = (0., 0.)
            else:
                hx, hy = S.at('head')
                if isinstance(tgt, tuple):
                    tx, ty = tgt
                elif tgt in ('down', 'up'):
                    d = 1 if S._s >= 0 else -1
                    tx, ty = hx + d * S.h * .30, hy + (S.h * .55 if tgt == 'down' else -S.h * .60)
                elif tgt in got:
                    tx, ty = got[tgt].at('head')
                else:
                    who, name = tgt.split('.')
                    tx, ty = got[who].anchor(name)[:2]
                dx, dy = (tx - hx) / S.h, (ty - hy) / S.h
                want = (46 * math.tanh(dx * 3.2), clamp(math.degrees(math.atan2(dy, .32 + abs(dx))) * .62, -30, 32))
            st = head[k]
            if st is None or first:
                st = head[k] = [S.head_yaw if not w else want[0], p['nod'] if not w else want[1], w]
            sp = 1 - math.exp(-dt / .13)
            st[2] += (w - st[2]) * sp
            st[0] += (want[0] - st[0]) * sp
            st[1] += (want[1] - st[1]) * sp
            if st[2] > .01:
                raw = p['turn']
                goal = st[0] - p['yaw'] - p['twist'] * .6
                goal = (goal + 180) % 360 - 180
                goal = clamp(goal, -82, 82)
                p['turn'] = lerp(raw, goal, st[2] * .92)
                p['nod'] = lerp(p['nod'], st[1] + p['nod'] * .35, st[2] * .9)
                e = clamp((want[0] - (p['yaw'] + p['twist'] * .6 + p['turn'])) / 26, -1, 1)
                f['gx'] = clamp(f['gx'] + e * st[2], -1.1, 1.1)
                f['gy'] = clamp(f['gy'] - clamp((want[1] - p['nod']) / 20, -1, 1) * st[2], -1.1, 1.1)
            else:
                st[0], st[1] = S.head_yaw, p['nod']

    # ── máy quay ──
    def cam(self, i):
        t = i / self.fps
        cur = None
        for j, (t0, cid, opt) in enumerate(self.cams):
            if t + 1e-6 < t0 and j:
                break
            b = get(cid).body
            if b.get('kind') != 'cam':
                continue
            end = next((c[0] for c in self.cams[j + 1:] if get(c[1]).body.get('kind') == 'cam'), self.dur)
            c = b['fn'](self, i, t - t0, max(.01, end - t0), opt)
            ease = opt.get('blend', 0.)
            cur = cam_mix(cur, c, smooth((t - t0) / ease)) if cur and ease and t - t0 < ease else c
        return cur or Cam()

    def heads(self, i, who=None):
        F = self.frames[clampi(i, 0, len(self.frames) - 1)]
        ks = [who] if who else list(F.S)
        return [F.S[k].at('head') for k in ks]

    # ── vẽ ──
    def draw(self, canvas, i, cam=None):
        t = i / self.fps
        if cam is None:
            for t0, cid, opt in self.cams:
                b = get(cid).body
                if b.get('kind') == 'split' and t0 <= t < t0 + opt.get('dur', b['dur']):
                    b['fn'](self, canvas, i, 0., {**opt, 't0': t0})
                    self.post(canvas, i, t, None, False)
                    return
            cam = self.cam(i)
        self.back.draw(canvas, cam, t)
        canvas.save()
        self.back.place(canvas, cam, 1.)
        g = Pen(canvas, t)
        fb = cam.front_blur
        if fb > .02:
            p = skia.Paint()
            p.setImageFilter(skia.ImageFilters.Blur(9 * fb / 1., 9 * fb / 1.))
            canvas.saveLayer(None, p)
        self.world(g, i, t)
        if fb > .02:
            canvas.restore()
        canvas.restore()
        self.back.draw(canvas, cam, t, front=True)
        self.post(canvas, i, t, cam)

    def world(self, g, i, t, shadow=True):
        F = self.frames[i]
        gy = self.back.ground
        mid = [i_ for i_ in self.items if i_[2].get('mid')]          # mặt bàn: đè lên thân và chân, nằm dưới tay
        for pid, x, st in self.items:
            if not st.get('front') and not st.get('mid'):
                self.prop(g, pid, x, gy + st.get('y', 0), t, st)
        acts = {}
        for k, r in self.roles.items():
            held = {}
            for t0, t1, hand, pid, st in self.auto[k]['props']:
                if t0 <= t < t1:
                    held[hand] = self._held(pid, t - t0, st, t1 - t)
            acts[k] = Actor(get(r.chr).body, F.S[k], F.face[k], self.light, t, F.dyn[k], held)
        order = sorted(acts, key=lambda k: F.S[k].zb)
        for k in order if shadow else ():
            acts[k].shadow(g, gy + self.roles[k].y)
        near = len(order) > 1 and abs(F.S[order[0]].x - F.S[order[1]].x) < TALL * .42
        if near or mid:
            for k in order:
                acts[k].back(g)
            for k in order:
                acts[k].main(g)
            for pid, x, st in mid:
                self.prop(g, pid, x, gy + st.get('y', 0), t, st)
            for k in order:
                acts[k].front(g)
        else:
            for k in order:
                acts[k].draw(g)
        for pid, x, st in self.items:
            if st.get('front'):
                self.prop(g, pid, x, gy + st.get('y', 0), t, st)
        for k, r in self.roles.items():
            for t0, t1, name in r.fx:
                if t0 <= t < t1:
                    fx.on_actor(g, acts[k], name, t - t0, clamp((t1 - t) * 4) * clamp((t - t0) * 8 + .1))
            md = _Mood(self.auto[k]['moods']).items
            for j, (t0, b, _) in enumerate(md):
                nxt = md[j + 1][0] if j + 1 < len(md) else 1e9
                if t0 <= t < nxt + .2:
                    for name in b.get('fx', ()):
                        fx.on_actor(g, acts[k], name, t - t0, clamp((nxt + .2 - t) * 5) * clamp((t - t0 - .1) * 5))

    def prop(self, g, pid, x, y, t, st):
        with g.at(x, y, st.get('rot', 0), st.get('s', 1.) * TALL / 850):
            get(pid).body['draw'](g, t, self.light, **{k: v for k, v in st.items() if k not in ('front', 'mid', 'y', 's', 'rot')})

    def _held(self, pid, u, st, left):
        b = get(pid).body if isinstance(pid, str) else dict(draw=pid)

        val = lambda q: q(u) if callable(q) else q

        def f(g, A, x, y, ang):
            s = A.h / 850 * val(st.get('s', 1.))
            rot = val(st.get('rot', b.get('rot', 0.)))
            if b.get('follow') == 'hand':
                rot = ang + b.get('rot', 0.) + val(st.get('rot', 0.))
            flip = 1 if A.S._s >= 0 or not b.get('flip', True) else -1
            with g.at(x, y, rot if b.get('follow') == 'hand' else rot * flip, sx=s * (flip if b.get('follow') != 'hand' else 1), sy=s * (1 if b.get('follow') != 'hand' or math.cos(math.radians(ang)) >= 0 else -1)):
                v = {k: val(q) for k, q in st.items() if k not in ('s', 'rot')}
                b['draw'](g, A.t, A.light, held=True, **v)
        return f

    def post(self, canvas, i, t, cam, shade=True):
        if shade:
            canvas.drawImage(vignette(self.back.b.get('vignette', .22)), 0, 0)
        for j, (t0, cid, opt) in enumerate(self.cams):
            c = get(cid).body
            if c.get('kind') == 'trans' and t0 <= t < t0 + opt.get('dur', c.get('dur', 1.)):
                c['fn'](self, canvas, i, (t - t0) / opt.get('dur', c.get('dur', 1.)), opt)
        if self.extra:
            self.extra(Pen(canvas, t), i, t)


def clampi(v, a, b):
    return max(a, min(b, int(v)))


_VIG = {}


def vignette(k):
    if k not in _VIG:
        s = skia.Surface(W, H)
        s.getCanvas().clear(0)
        g = Pen(s.getCanvas())
        with g.at(W / 2, H / 2, sx=W / 1000 * .92, sy=H / 1000 * .92):
            g.rect(-600, -600, 1200, 1200, rad((0, 0), 760, (0, '#1a1030', 0), (.62, '#1a1030', 0), (1, '#1a1030', 1)), a=k)
        _VIG[k] = s.makeImageSnapshot()
    return _VIG[k]
