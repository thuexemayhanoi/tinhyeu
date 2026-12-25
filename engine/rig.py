"""Rig người que 2,5D: xương có chiều sâu, xoay quanh trục đứng rồi chiếu xuống mặt phẳng.

Hệ thân (đơn vị = chiều cao H): f ra trước, s sang trái nhân vật, u lên trên.
`yaw` (độ): 0 nhìn thẳng khán giả, +90 quay hẳn sang phải màn hình, −90 sang trái, 180 quay lưng.
Nhờ vậy quay người, nhìn nghiêng 3/4 và quay lưng dùng chung một tư thế, không cần lật hình.

Kênh tư thế (thiếu kênh nào lấy ở REST):
  gốc    x z hop ry rs · thân lean side bend twist · đầu nod turn tilt · vai lh rh · sq co giãn
  tay    l*/r*: a vung ra trước, b dang ngang, e gập khuỷu, t xoay vào trong (FK, độ)
         w trọng số IK, x trước / y cao / z sang trái (tính từ hõm cổ), k hướng khuỷu, q xoay bàn tay
         lg/rg neo để nắm (chuỗi), ls/rs dáng bàn tay (chuỗi)
  chân   L*/R*: x y z bàn chân so với gốc, p nhón (+) hay hất mũi (−), k đầu gối mở ra ngoài

Công thức IK hai đoạn và nhịp dáng đi phát triển từ historical/core của thuexemayhanoi/stickman-studio (cùng chủ sở hữu).
"""
import math
from dataclasses import dataclass, field

from .draw import clamp, lerp, smooth

BUILD = dict(h=1., head=.150, wide=1.04, neck=.026, torso=.222, shoulder=.058, hip=.034, thigh=.200, shin=.200, ankle=.026,
             upper=.150, fore=.142, hand=.026, foot=.066, limb=.032, tilt=.16)

REST = dict(x=0., z=0., hop=0., ry=0., rs=0., yaw=58., lean=0., side=0., bend=0., twist=0., nod=0., turn=-24., tilt=0., lh=0., rh=0., sq=0.,
            la=4., lb=7., le=14., lt=10., lw=0., lx=.1, ly=-.2, lz=.06, lk=0., lq=0.,
            ra=4., rb=7., re=14., rt=10., rw=0., rx=.1, ry_=0., rz=-.06, rk=0., rq=0.,
            Lx=.022, Ly=0., Lz=.040, Lp=0., Lk=8., Rx=-.024, Ry=0., Rz=-.040, Rp=0., Rk=8.,
            ls='relax', rs_='relax', lg='', rg='')
# ry/rs là kênh gốc; cao và dáng tay phải mang tên ry_ và rs_ để không trùng
TEXT = ('ls', 'rs_', 'lg', 'rg')
SWAP = {'la': 'ra', 'lb': 'rb', 'le': 're', 'lt': 'rt', 'lw': 'rw', 'lx': 'rx', 'ly': 'ry_', 'lz': 'rz', 'lk': 'rk', 'lq': 'rq', 'lh': 'rh',
        'ls': 'rs_', 'lg': 'rg', 'Lx': 'Rx', 'Ly': 'Ry', 'Lz': 'Rz', 'Lp': 'Rp', 'Lk': 'Rk'}
SWAP['ol'] = 'or'
SWAP.update({v: k for k, v in SWAP.items()})
FLIP = {'x', 'rs', 'yaw', 'side', 'twist', 'turn', 'tilt', 'lz', 'rz', 'Lz', 'Rz'}


def mirror(p):
    """Tư thế soi gương: người quay phải thành người quay trái."""
    out = {}
    for k, v in p.items():
        q = SWAP.get(k, k)
        out[q] = -v if k in FLIP else v
    for k, q in (('lG', 'rG'), ('rG', 'lG')):
        if p.get(k):
            out[q] = tuple((w, g, x, y, -z) for w, g, x, y, z in p[k])
        elif q in out:
            del out[q]
    return out


def v_add(a, b, k=1.):
    return a[0] + b[0] * k, a[1] + b[1] * k, a[2] + b[2] * k


def v_sub(a, b):
    return a[0] - b[0], a[1] - b[1], a[2] - b[2]


def v_len(a):
    return math.sqrt(a[0] ** 2 + a[1] ** 2 + a[2] ** 2)


def v_mix(a, b, k):
    return tuple(lerp(p, q, k) for p, q in zip(a, b))


def ik(a, t, l1, l2, pole):
    """Hai đoạn xương trong không gian, khớp giữa ngả về hướng `pole`. Trả (khớp giữa, đầu mút đã giới hạn)."""
    d = v_sub(t, a)
    h = v_len(d) or 1e-6
    u = tuple(c / h for c in d)
    m = clamp(h, abs(l1 - l2) + 1e-4, (l1 + l2) * .9995)
    along = (l1 * l1 - l2 * l2 + m * m) / (2 * m)
    off = math.sqrt(max(0., l1 * l1 - along * along))
    dot = sum(p * q for p, q in zip(pole, u))
    n = tuple(p - dot * q for p, q in zip(pole, u))
    k = v_len(n) or 1e-6
    return tuple(a[i] + u[i] * along + n[i] / k * off for i in range(3)), tuple(a[i] + u[i] * m for i in range(3))


def swing(o, a, b, w, s):
    """Bàn tay đi từ a tới b theo cung quanh vai, không cắt thẳng qua thân."""
    p, q = v_sub(a, o), v_sub(b, o)
    m, n = v_len(p) or 1e-6, v_len(q) or 1e-6
    u, v = tuple(c / m for c in p), tuple(c / n for c in q)
    k = 3.2 * w * (1 - w) * clamp(.15 - sum(i * j for i, j in zip(u, v)))      # hai hướng gần ngược nhau thì vòng ra trước và ra ngoài
    d = tuple(i * (1 - w) + j * w + c * k for i, j, c in zip(u, v, (.62, s * .78, 0.)))
    r = lerp(m, n, w) / (v_len(d) or 1e-6)
    return v_add(o, d, r)


def turned(v, deg):
    """Xoay quanh trục đứng trong hệ thân: + là về phía trái nhân vật … theo cùng chiều yaw màn hình."""
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    return v[0] * c - v[1] * s, v[0] * s + v[1] * c, v[2]


@dataclass
class Skel:
    """Kết quả giải: P là khớp trong hệ thân; `at(tên)` cho điểm màn hình, `z(tên)` cho độ sâu (px, + gần khán giả)."""
    x: float
    y: float
    zb: float
    h: float
    yaw: float
    p: dict
    b: dict
    P: dict = field(default_factory=dict)
    head_yaw: float = 0.
    head_nod: float = 0.
    head_roll: float = 0.
    r: float = 0.

    def __post_init__(self):
        a = math.radians(self.yaw)
        self._s, self._c = math.sin(a), math.cos(a)

    def proj(self, q):
        """(f, s, u) → (x, y, z) màn hình."""
        z = (q[0] * self._c - q[1] * self._s) * self.h
        return self.x + (q[0] * self._s + q[1] * self._c) * self.h, self.y - q[2] * self.h * (1 + self.p['sq']) + z * self.b['tilt'], z + self.zb

    def unproj(self, w):
        """Điểm màn hình (x, y, z) → hệ thân; nghịch đảo của proj."""
        z = (w[2] - self.zb) / self.h
        x = (w[0] - self.x) / self.h
        return x * self._s + z * self._c, x * self._c - z * self._s, (self.y - w[1] + z * self.h * self.b['tilt']) / (self.h * (1 + self.p['sq']))

    def at(self, name):
        q = self.proj(self.P[name])
        return q[0], q[1]

    def z(self, name):
        return self.proj(self.P[name])[2]

    # ── đầu ──
    def skull(self, x, y):
        """Điểm phẳng trên đầu: x sang phải màn hình, y lên trên, đơn vị bán kính đầu."""
        a = math.radians(self.head_roll)
        px, py = x * self.r * self.b['wide'], -y * self.r
        cx, cy = self.at('head')
        return cx + px * math.cos(a) - py * math.sin(a), cy + px * math.sin(a) + py * math.cos(a)

    def ball(self, lon, lat, out=1.):
        """Điểm trên quả cầu đầu (lon 0 là sống mũi, + sang trái nhân vật). Trả (x, y chuẩn hóa, độ hướng về khán giả)."""
        a, b, n, w = math.radians(lon), math.radians(lat), math.radians(self.head_nod), math.radians(self.head_yaw)
        f, s, u = math.cos(b) * math.cos(a), math.cos(b) * math.sin(a), math.sin(b)
        f, u = f * math.cos(n) + u * math.sin(n), u * math.cos(n) - f * math.sin(n)
        return (f * math.sin(w) + s * math.cos(w)) * out, u * out, (f * math.cos(w) - s * math.sin(w)) * out

    def unball(self, x, y, z):
        """Nghịch đảo của ball: điểm trên quả cầu nhìn từ khán giả → (lon, lat)."""
        n, w = math.radians(self.head_nod), math.radians(self.head_yaw)
        f, s = x * math.sin(w) + z * math.cos(w), x * math.cos(w) - z * math.sin(w)
        f, u = f * math.cos(n) - y * math.sin(n), f * math.sin(n) + y * math.cos(n)
        return math.degrees(math.atan2(s, f)), math.degrees(math.asin(clamp(u, -1, 1)))

    def face(self, lon, lat, out=1.):
        x, y, z = self.ball(lon, lat, out)
        return self.skull(x, y), z

    def anchor(self, name):
        """Điểm để người khác hoặc bàn tay chạm vào: trả tọa độ màn hình (x, y, z)."""
        if name in FACE_AT:
            lon, lat, out = FACE_AT[name]
            (x, y), z = self.face(lon, lat, out)
            return x, y, self.z('head') + z * self.r
        if name in BODY_AT:
            k, (f, s, u) = BODY_AT[name]
            q = self.P[k]
            return self.proj((q[0] + f, q[1] + s, q[2] + u))
        return self.proj(self.P[name])


FACE_AT = {'mouth': (0, -36, 1.12), 'cheek_l': (52, -20, 1.05), 'cheek_r': (-52, -20, 1.05), 'chin': (0, -72, 1.08), 'brow': (0, 34, 1.04),
           'eye_l': (26, -2, 1.1), 'eye_r': (-26, -2, 1.1), 'top': (0, 88, 1.12), 'nape': (180, -30, 1.05), 'ear_l': (92, -6, 1.1),
           'ear_r': (-92, -6, 1.1), 'crown_l': (90, 58, 1.12), 'crown_r': (-90, 58, 1.12), 'nose': (0, -14, 1.08),
           'occ_l': (138, -16, 1.12), 'occ_r': (-138, -16, 1.12), 'side_l': (104, 34, 1.16), 'side_r': (-104, 34, 1.16)}
BODY_AT = {'heart': ('chest', (.050, .012, -.055)), 'back': ('chest', (-.050, 0, -.075)), 'waist_back': ('pelvis', (-.045, 0, .055)),
           'waist_l': ('pelvis', (.0, .055, .055)), 'waist_r': ('pelvis', (.0, -.055, .055)), 'belly': ('pelvis', (.055, 0, .070)),
           'lap': ('pelvis', (.150, 0, .030)), 'shoulder_l': ('sh_l', (0, .012, .016)), 'shoulder_r': ('sh_r', (0, -.012, .016)),
           'back_l': ('chest', (-.052, .030, -.06)), 'back_r': ('chest', (-.052, -.030, -.06)), 'hug_l': ('chest', (-.060, .02, -.03)),
           'hug_r': ('chest', (-.060, -.02, -.10)), 'sleeve_l': ('el_l', (0, 0, -.03)), 'sleeve_r': ('el_r', (0, 0, -.03)),
           'knee_l': ('kn_l', (0, 0, .025)), 'knee_r': ('kn_r', (0, 0, .025)), 'collar': ('chest', (.03, 0, -.01))}


def solve(build, pose, x, y, height, others=None, zb=0.):
    """Giải một tư thế. x, y là điểm đứng trên màn hình; `others` = {'A': Skel, 'B': Skel} cho neo của người khác."""
    b = {**BUILD, **build}
    p = {**REST, **pose}
    h = height * b['h']
    r = b['head']
    yaw = p['yaw']
    S = Skel(x, y, zb, h, yaw, p, b)
    S.x += p['x'] * h * 1.
    S.zb += p['z'] * h
    S.y += p['z'] * h * b['tilt']
    S.r = r * h
    leg = b['thigh'] + b['shin'] + b['ankle']
    pel = (0., p['rs'], leg * .992 + p['ry'] + p['hop'])
    if p['hop'] < .004:                                          # chân đang trụ mà với không tới thì hông tự hạ, bàn chân không bị nhấc theo
        top = pel[2]
        for q, s in (('L', 1), ('R', -1)):
            if p[q + 'y'] < .004:
                hv = turned((0., s * b['hip'], 0.), p['twist'] * .3)
                an = b['ankle'] + p[q + 'y'] + max(0., math.sin(math.radians(p[q + 'p']))) * b['foot'] * .85
                flat = math.hypot(p[q + 'x'] - hv[0], p[q + 'z'] - hv[1] - p['rs'])
                L = (b['thigh'] + b['shin']) * .9985
                top = min(top, an + math.sqrt(max(0., L * L - flat * flat)) + s * p['rs'] * .35)
        pel = (0., p['rs'], top)
    ln, sd = math.radians(p['lean']), math.radians(p['side'])
    up = math.radians(p['lean'] + p['bend'])
    half = b['torso'] / 2
    mid = v_add(pel, (half * math.sin(ln), half * math.sin(sd) * .6, half * math.cos(ln) * math.cos(sd)))
    chest = v_add(mid, (half * math.sin(up), half * math.sin(sd) * 1.4, half * math.cos(up) * math.cos(sd)))
    sq = p['sq']
    P = S.P
    P.update(pelvis=pel, waist=mid, chest=chest)
    # vai xoay theo twist
    for side, s in (('l', 1), ('r', -1)):
        v = turned((0., s * b['shoulder'], 0.), p['twist'])
        P['sh_' + side] = v_add(chest, (v[0], v[1], -.030 + p[side + 'h'] * .035 - s * math.sin(sd) * b['shoulder']))
        v = turned((0., s * b['hip'], 0.), p['twist'] * .3)
        P['hip_' + side] = v_add(pel, (v[0], v[1], -s * p['rs'] * .35))
    # đầu
    na = up * .75 + math.radians(p['nod']) * .32
    ns = sd * 1.1 + math.radians(p['tilt']) * .30
    reach = b['neck'] + r * .93
    P['neck'] = chest
    P['head'] = v_add(chest, (reach * math.sin(na), reach * math.sin(ns), reach * math.cos(na) * math.cos(ns)))
    S.head_yaw = yaw + p['twist'] * .6 + p['turn']
    S.head_nod = p['nod'] + math.degrees(up) * .55
    c = math.cos(math.radians(yaw))
    S.head_roll = (p['tilt'] + p['side'] * .8) * lerp(.55, 1., abs(c)) + math.degrees(up) * .30 * S._s
    # chân
    for side, s, q in (('l', 1, 'L'), ('r', -1, 'R')):
        pitch = math.radians(p[q + 'p'])
        foot = (p[q + 'x'] + (b['foot'] * (1 - math.cos(pitch)) if pitch > 0 else 0.), p[q + 'z'], b['ankle'] + p[q + 'y'] + p['hop'] + max(0., math.sin(pitch)) * b['foot'] * .85)
        k = math.radians(p[q + 'k'])
        pole = (math.cos(k), s * math.sin(k), .12)
        kn, an = ik(P['hip_' + side], foot, b['thigh'], b['shin'], pole)
        P['kn_' + side], P['an_' + side] = kn, an
        P['to_' + side] = (an[0] + b['foot'] * math.cos(pitch), an[1] + s * .010, an[2] - b['ankle'] * .55 - math.sin(pitch) * b['foot'] * .85)
    # tay
    for side, s in (('l', 1), ('r', -1)):
        a, bb, e, t = (math.radians(p[side + k]) for k in 'abet')
        a += up * .35
        sh = P['sh_' + side]
        d = (math.sin(a) * math.cos(bb), s * math.sin(bb), -math.cos(a) * math.cos(bb))
        el = v_add(sh, d, b['upper'])
        a2 = a + e
        inw = math.sin(t) * math.sin(min(e, math.pi / 2))
        d2 = (math.sin(a2) * math.cos(t) * math.cos(bb), s * (math.sin(bb) * math.cos(e) - inw), -math.cos(a2) * math.cos(bb))
        k = v_len(d2) or 1.
        d2 = tuple(c_ / k for c_ in d2)
        P['el_' + side], P['ha_' + side] = el, v_add(el, d2, b['fore'])
    for side, s in (('l', 1), ('r', -1)):
        w = clamp(p[side + 'w'])
        if w <= .001:
            continue
        sh, ha = P['sh_' + side], P['ha_' + side]
        goal = (0., 0., 0.)
        for k, g, gx, gy, gz in p.get(side + 'G') or ((1., p[side + 'g'], p[side + 'x'], p['ly' if side == 'l' else 'ry_'], p[side + 'z']),):
            if g:
                who, name = g.split('.') if '.' in g else ('', g)
                src = S if not who else (others or {}).get(who)
                q = S.unproj(src.anchor(name)) if src else ha
                q = q[0] + gx, q[1] + gz, q[2] + gy
            else:
                q = v_add(chest, turned((gx, gz, 0.), p['twist']))
                q = q[0], q[1], q[2] + gy
            goal = v_add(goal, q, k)
        t = goal if w >= 1 else swing(sh, ha, goal, w, s)
        k = math.radians(p[side + 'k'])
        pole = (-.55 * math.cos(k) + .2 * math.sin(k), s * (.45 + .9 * math.sin(k)), -.72 * math.cos(k) + .55 * math.sin(k))
        if w < 1:                                                # khuỷu đi liên tục từ thế FK sang thế IK
            ax, el = v_sub(ha, sh), v_sub(P['el_' + side], sh)
            m = sum(i * j for i, j in zip(ax, el)) / (sum(i * i for i in ax) or 1e-9)
            own = v_sub(el, tuple(i * m for i in ax))
            u, m = smooth(w), v_len(pole)
            pole = v_mix(tuple(i / (v_len(own) or 1e-9) for i in own), tuple(i / m for i in pole), u)
        P['el_' + side], P['ha_' + side] = ik(sh, t, b['upper'], b['fore'], pole)
        P['goal_' + side] = goal
    return S


def solve_pair(items):
    """items: {'A': dict(build, pose, x, y, height, zb), ...}. Lặp ba vòng để neo chéo giữa hai người hội tụ."""
    got = {}
    for _ in range(3):
        for k, it in items.items():
            got[k] = solve(**it, others=got)
    return got
