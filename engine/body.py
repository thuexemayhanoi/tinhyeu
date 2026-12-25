"""Vẽ nhân vật từ bộ xương đã giải: tay chân nét que, thân áo khối tròn xoay, tóc và đầu, bóng đổ, ven sáng."""
import math
from dataclasses import dataclass

import skia

from . import face as facelib
from .draw import INK, clamp, lerp, mix, rad, lin, rgb, smooth, spline, tone


@dataclass(frozen=True)
class Light:
    """Ánh sáng của bối cảnh lên nhân vật. dx, dy: hướng tới nguồn sáng trên màn hình."""
    dx: float = -.55
    dy: float = -.80
    rim: str = '#fff1cf'
    rim_k: float = .55
    tint: tuple = (1., 1., 1.)
    lift: float = 0.
    shadow: str = '#3b2f52'
    shadow_a: float = .30
    shadow_len: float = .30
    halo: str = '#ffffff'
    halo_a: float = 0.


def limb_path(a, m, c, bend=.26):
    p = skia.Path()
    p.moveTo(*a)
    p.lineTo(lerp(m[0], a[0], bend), lerp(m[1], a[1], bend))
    p.quadTo(m[0], m[1], lerp(m[0], c[0], bend), lerp(m[1], c[1], bend))
    p.lineTo(*c)
    return p


def part_path(a, m, c, k, bend=.26):
    """Phần đầu của chi, dài k (0..1 tới khớp giữa, 1..2 qua khớp)."""
    if k <= 1:
        q = lerp(a[0], m[0], k), lerp(a[1], m[1], k)
        p = skia.Path()
        p.moveTo(*a)
        p.lineTo(*q)
        return p
    return limb_path(a, m, (lerp(m[0], c[0], k - 1), lerp(m[1], c[1], k - 1)), min(bend, .5 * (k - 1) + .05))


class Actor:
    """Một người trong một khung hình. spec là dict của tài sản CHR; dyn là trạng thái lò xo phụ (tóc, váy, phụ kiện)."""

    def __init__(self, spec, S, face, light, t=0., dyn=None, held=None):
        self.spec, self.S, self.f, self.light, self.t = spec, S, {**facelib.CALM, **face}, light, t
        self.dyn = dyn or {}
        self.held = held or {}
        self.h = S.h
        self.ol = max(2.2, S.h * .0066)
        self.ink = self.C(INK)
        self._cache = {}

    def C(self, c):
        r, g, b = rgb(c)
        L = self.light
        return tuple(int(clamp(v * k + L.lift * 255 * (1 - v / 255), 0, 255)) for v, k in zip((r, g, b), L.tint))

    # ── thứ tự ──
    def arm_front(self, side):
        k = self.S.p.get('o' + side, 0)
        if k:
            return k > 0
        S = self.S
        return (S.z('el_' + side) + S.z('ha_' + side) * 2) / 3 > S.z('chest') - .004 * self.h

    def draw(self, g):
        self.back(g)
        self.main(g)
        self.front(g)

    def back(self, g):
        for s in 'lr':
            if not self.arm_front(s):
                self.arm(g, s)

    def main(self, g):
        S = self.S
        self.hair(g, 'hair_back')
        order = sorted('lr', key=lambda s: S.z('kn_' + s) + S.z('an_' + s))
        for s in order:
            self.leg(g, s)
        self.spec['outfit'](g, self)
        self.neck(g)
        self.head(g)

    def front(self, g):
        for s in sorted((s for s in 'lr' if self.arm_front(s)), key=lambda s: self.S.z('ha_' + s)):
            self.arm(g, s)

    # ── chi ──
    def stick(self, g, path, w, c):
        L = self.light
        if L.halo_a > .01:
            g.stroke(path, w + self.h * .016, L.halo, a=L.halo_a, blur=self.h * .006)
        g.stroke(path, w, c)
        if L.rim_k > .02:
            g.c.save()
            g.c.translate(L.dx * w * .27, L.dy * w * .27)
            g.stroke(path, w * .24, self.C(L.rim) if L.lift else L.rim, a=L.rim_k * .62)
            g.c.restore()

    def leg(self, g, s):
        S, h = self.S, self.h
        a, m, c = S.at('hip_' + s), S.at('kn_' + s), S.at('an_' + s)
        self.stick(g, limb_path(a, m, c), S.b['limb'] * h, self.C(self.spec.get('limb', INK)))
        self.shoe(g, s)

    def shoe(self, g, s):
        S, h = self.S, self.h
        an, to = S.at('an_' + s), S.at('to_' + s)
        dx, dy = to[0] - an[0], to[1] - an[1]
        # nhìn thẳng: bàn chân ngắn lại, vẫn thấy mũi giày
        front = clamp(S.z('to_' + s) - S.z('an_' + s), 0, h) / (S.b['foot'] * h)
        f = 1 if dx >= 0 else -1
        L = max(math.hypot(dx, dy), h * .012)
        rot = math.degrees(math.atan2(dy * f, dx * f)) - math.degrees(math.atan2(.0143, S.b['foot'])) * f * (1 - front)
        sp = self.spec
        c, sole = self.C(sp['shoe']), self.C(sp.get('sole', '#fff7ea'))
        w = h * .034
        if front > .88 or S.z('to_' + s) < S.z('an_' + s) - .80 * S.b['foot'] * h:        # nhìn thẳng mũi giày hoặc gót giày
            away = front < .5
            x, y = lerp(an[0], to[0], .7), max(an[1], to[1])
            with g.at(x, y, -math.degrees(math.sin(math.radians(S.p[('L' if s == 'l' else 'R') + 'p']))) * .1):
                g.blob([(-w * .55, -w * .95), (w * .55, -w * .95), (w * .84, -w * .05), (w * .80, w * .60), (0, w * .70), (-w * .80, w * .60), (-w * .84, -w * .05)], c, self.ol, self.ink)
                g.curve([(-w * .72, w * .46), (0, w * .56), (w * .72, w * .46)], w * .24, sole)
                if away:
                    g.line([(0, -w * .85), (0, w * .2)], w * .12, tone(c, -.3))
                else:
                    for k in (-.55, -.2):
                        g.line([(-w * .28, w * k), (w * .28, w * k)], w * .11, sole, a=.95)
            return
        with g.at(an[0], an[1], rot, sx=f, sy=1):
            wide = lerp(1., 1.18, front)
            pts = [(-w * .72, -w * .55), (w * .55, -w * .60), (L * .66 + w * .1, -w * .22), (L + w * .42, w * .18 * wide), (L + w * .40, w * .66),
                   (-w * .62, w * .66), (-w * .86, w * .10)]
            g.blob(pts, c, self.ol, self.ink)
            g.curve([(-w * .60, w * .58), (L * .5, w * .64), (L + w * .30, w * .56)], w * .24, sole)
            g.curve([(L * .1 + w * .3, -w * .28), (L * .30 + w * .35, -w * .02)], w * .10, sole, a=.9)
            g.curve([(-w * .4, -w * .28), (w * .1, -w * .38)], w * .12, '#ffffff', a=.35)

    def arm(self, g, s):
        S, h, sp = self.S, self.h, self.spec
        a, m, c = S.at('sh_' + s), S.at('el_' + s), S.at('ha_' + s)
        far = S.z('sh_' + s) < S.z('chest') - .012 * h
        self.stick(g, limb_path(a, m, c), S.b['limb'] * h * .92, self.C(sp.get('limb', INK)))
        col = self.C(tone(sp['sleeve'], -.13 if far else 0.))
        w, k = sp['sleeve_w'] * h, sp['sleeve_k']
        if sp.get('puff'):
            q = lerp(a[0], m[0], .13), lerp(a[1], m[1], .13)
            g.circle(q[0], q[1], w * .74, col, line=self.ol, ink=self.ink)
            g.circle(q[0] + self.light.dx * w * .28, q[1] + self.light.dy * w * .28, w * .34, tone(col, .4), a=.55, blur=w * .12)
        else:
            p = part_path(a, m, c, k)
            g.stroke(p, w + self.ol * 2, self.ink, cap='butt')
            g.stroke(part_path(a, m, c, .02), w + self.ol * 2, self.ink)
            g.stroke(part_path(a, m, c, max(.03, k - .06)), w, col, cap='round')
            e = part_path(a, m, c, k)
            meas = skia.PathMeasure(e, False)
            n = meas.getLength()
            (p1, tan) = meas.getPosTan(n)[:2] if isinstance(meas.getPosTan(n), tuple) else (e.getLastPt(), skia.Point(1, 0))
            ang = math.degrees(math.atan2(tan.y(), tan.x()))
            with g.at(p1.x(), p1.y(), ang):
                g.rect(-w * .26, -w * .60, w * .34, w * 1.20, tone(col, -.14), r=w * .14, line=self.ol, ink=self.ink)
            g.c.save()
            g.c.translate(self.light.dx * w * .24, self.light.dy * w * .24)
            g.stroke(part_path(a, m, c, max(.03, k - .16)), w * .22, tone(col, .5), a=.45)
            g.c.restore()
        self.hand(g, s)

    def hand(self, g, s):
        S, h = self.S, self.h
        ha, el = S.at('ha_' + s), S.at('el_' + s)
        ang = math.degrees(math.atan2(ha[1] - el[1], ha[0] - el[0])) + S.p[s + 'q']
        form = S.p['ls' if s == 'l' else 'rs_']
        r = S.b['hand'] * h * 1.02
        skin, ol, ink = self.C(self.spec['skin']), self.ol * .92, self.ink
        # ngón cái luôn ở phía trên màn hình khi tay duỗi ngang
        up = -1 if math.cos(math.radians(ang)) >= 0 else 1
        held = self.held.get(s)

        def finger(x0, y0, x1, y1, w):
            q = [(x0, y0 * up * -1), (x1, y1 * up * -1)]
            g.line(q, w + ol * 2, ink)
            g.line(q, w, skin)
        with g.at(ha[0], ha[1], ang):
            if form == 'open':
                fan = ((-.62, 26), (-.22, 9), (.20, -8), (.56, -26))
                for y, d in fan:
                    a = math.radians(-d)
                    finger(r * .65, y * r * .9, r * .65 + r * 1.02 * math.cos(a), y * r * .9 + r * 1.02 * math.sin(a), r * .40)
                finger(r * .05, r * .5, r * .62, r * 1.38, r * .42)
            elif form == 'point':
                finger(r * .6, r * .30, r * 1.95, r * .34, r * .42)
            elif form == 'flat':
                g.oval(r * .95, 0, r * 1.05, r * .70, skin, line=ol, ink=ink)
                finger(r * .15, r * .5, r * .75, r * 1.05, r * .40)
            elif form == 'pinky':
                finger(r * .62, -r * .62, r * 1.70, -r * .80, r * .36)
            elif form == 'thumb':
                finger(r * .25, r * .45, r * .35, r * 1.55, r * .46)
            g.oval(r * .40, 0, r * (1.0 if form != 'relax' else 1.06), r * (.90 if form != 'relax' else .82), skin, line=ol, ink=ink)
            if form == 'relax':
                g.curve([(r * .15, -up * r * -.55), (r * .62, up * r * .62 * -1 * -1), (r * .98, up * r * .40)], ol * .8, ink, a=.75)
        if held:
            held(g, self, ha[0], ha[1], ang)
        if form in ('hold', 'fist', 'point'):
            with g.at(ha[0], ha[1], ang):
                for k in (-.42, 0., .42):
                    g.oval(r * .84, k * r * 1.0, r * .42, r * .25, skin, line=ol * .75, ink=ink)
                finger(r * .10, r * .42, r * .72, r * .52, r * .38)

    # ── thân tròn xoay ──
    def spine(self, u):
        """u 0 hông → 1 hõm cổ; <0 kéo dài xuống. Trả (x, y, tiếp tuyến lên)."""
        P = self.S.P
        a, m, c = P['pelvis'], P['waist'], P['chest']
        if u <= .5:
            q = tuple(lerp(i, j, u * 2) for i, j in zip(a, m))
        else:
            q = tuple(lerp(i, j, u * 2 - 1) for i, j in zip(m, c))
        return self.S.proj(q)

    def lathe(self, rows, twist=0.):
        """rows [(u, nửa rộng ngang, nửa dày trước sau)] → đường viền kín theo góc nhìn."""
        S, h = self.S, self.h
        L, R = [], []
        for u, w, d in rows:
            a = math.radians(S.yaw + S.p['twist'] * clamp(u))
            hw = math.hypot(w * math.cos(a), d * math.sin(a)) * h
            x, y, _ = self.spine(u)
            x1, y1, _ = self.spine(u + .06)
            x0, y0, _ = self.spine(u - .06)
            tx, ty = x1 - x0, y1 - y0
            n = math.hypot(tx, ty) or 1.
            nx, ny = -ty / n, tx / n
            L.append((x - nx * hw, y - ny * hw))
            R.append((x + nx * hw, y + ny * hw))
        return L + R[::-1]

    def shade(self, box, c, k=.20):
        """Gradient khối: sáng phía nguồn, tối phía khuất."""
        x0, y0, x1, y1 = box
        L = self.light
        cx, cy, w = (x0 + x1) / 2, (y0 + y1) / 2, max(x1 - x0, y1 - y0) / 2
        return lin((cx + L.dx * w, cy + L.dy * w), (cx - L.dx * w, cy - L.dy * w), (0, tone(c, k * .9)), (.45, c), (1, tone(c, -k)))

    @staticmethod
    def box(pts):
        xs, ys = [p[0] for p in pts], [p[1] for p in pts]
        return min(xs), min(ys), max(xs), max(ys)

    def front_at(self, u, ang, d, w=None):
        """Điểm trên mặt thân: ang độ lệch khỏi giữa ngực (+ trái nhân vật). Trả (x, y, hướng)."""
        S, h = self.S, self.h
        a = math.radians(S.yaw + S.p['twist'] * clamp(u) + ang)
        x, y, _ = self.spine(u)
        return x + math.sin(a) * d * h, y, math.cos(a)

    def neck(self, g):
        S, h = self.S, self.h
        a, b = S.at('chest'), S.at('head')
        g.line([a, (lerp(a[0], b[0], .5), lerp(a[1], b[1], .5))], h * .034 + self.ol * 2, self.ink)
        g.line([a, (lerp(a[0], b[0], .5), lerp(a[1], b[1], .5))], h * .034, self.C(tone(self.spec['skin'], -.12)))

    def head(self, g):
        S, sp, r = self.S, self.spec, self.S.r
        skin = self.C(sp['skin'])
        cx, cy = S.at('head')
        L = self.light
        if L.halo_a > .01:
            g.circle(cx, cy, r * 1.1, L.halo, a=L.halo_a * .8, blur=r * .12)
        for side, lon in (('l', 92), ('r', -92)):                 # tai
            (x, y), z = S.face(lon, -8, .98)
            if z > -.25:
                g.oval(x, y, r * .15, r * .20, tone(skin, -.04), line=self.ol, ink=self.ink, rot=S.head_roll)
        puff = self.f['puff']
        pts = []
        d = math.sin(math.radians(S.head_yaw))
        for i in range(36):
            a = math.tau * i / 36
            x, y = math.cos(a), math.sin(a)
            k = 1.
            if y < 0:                                             # má đầy, cằm nhỏ
                k += .045 * math.sin(math.pi * min(1., -y * 1.4)) * (1 + 1.6 * puff)
            if x * d > 0:                                         # sống mũi nhô nhẹ khi nhìn nghiêng
                k += .055 * smooth((abs(d) - .72) / .28) * math.exp(-((y + .10) / .13) ** 2)
            jaw = self.f['mo'] * .05 * max(0, -y) ** 3
            pts.append(S.skull(x * k + d * .05 * max(0, -y), y * (1 + jaw)))
        p = spline(pts, True)
        lx, ly = cx + L.dx * r * .5, cy + L.dy * r * .5
        g.fill(p, rad((lx, ly), r * 1.9, (0, tone(skin, .35)), (.45, skin), (1, tone(skin, -.24))))
        self.head_path = p
        with g.clip(p):
            facelib.draw(g, S, self.C, self.f, sp['look'], self.t)
            g.stroke(p, self.ol * 2.4, L.rim, a=L.rim_k * .5, blur=self.ol)
        g.stroke(p, self.ol, self.ink)
        self.hair(g, 'hair_front')

    def hair(self, g, layer):
        """Ngửa mặt nhiều thì chân tóc chỉ lùi một phần (quy ước hoạt hình) để trán không thành hói."""
        S, n = self.S, self.S.head_nod
        S.head_nod = n if n > -8 else -8 + (n + 8) * .30
        self.spec[layer](g, self)
        S.head_nod = n

    # ── bóng ──
    def shadow(self, g, ground):
        """Bóng đổ nghiêng theo hướng sáng và vệt tối tiếp đất dưới chân."""
        L, S, h = self.light, self.S, self.h
        if L.shadow_a <= .01:
            return
        for s in 'lr':
            x, y = S.at('an_' + s)
            up = clamp((ground + S.z('an_' + s) * S.b['tilt'] - y) / h - S.b['ankle'], 0, .4)
            k = clamp(1 - up * 5)
            if k > 0:
                yy = ground + S.z('an_' + s) * S.b['tilt'] + h * .004
                tx = S.at('to_' + s)[0]
                g.oval((x + tx) / 2, yy, h * (.044 + abs(tx - x) / h * .5), h * .0115, L.shadow, a=L.shadow_a * 1.5 * k, blur=h * .006)
        if L.shadow_len <= 0:
            return
        m = skia.Matrix()
        k = L.shadow_len
        sk = clamp(-L.dx * 1.1, -1.2, 1.2) * k
        # (x, y) → (x + sk·(ground−y), ground − (ground−y)·k·.55), đổ ra phía trước khán giả
        m.setAll(1, -sk, sk * ground, 0, -k * .55, ground + ground * k * .55, 0, 0, 1)
        w = S.b['limb'] * h * 1.2
        b = skia.Rect.MakeLTRB(S.x - h * .75, ground - h * .06, S.x + h * .75, ground + h * .62 * k + h * .05)
        with g.layer(L.shadow_a, (b.left(), b.top(), b.right(), b.bottom())):
            g.c.save()
            g.c.concat(m)
            bl = h * .010
            for s in 'lr':
                g.stroke(limb_path(S.at('hip_' + s), S.at('kn_' + s), S.at('an_' + s)), w * 1.3, L.shadow, blur=bl)
                g.stroke(limb_path(S.at('sh_' + s), S.at('el_' + s), S.at('ha_' + s)), w * 1.4, L.shadow, blur=bl)
            g.stroke(spline([S.at('pelvis'), S.at('waist'), S.at('chest')]), h * .115, L.shadow, blur=bl)
            g.line([S.at('chest'), S.at('head')], h * .06, L.shadow, blur=bl)
            g.circle(*S.at('head'), S.r * 1.12, L.shadow, blur=bl * 1.4)
            g.c.restore()


def cap_path(S, line, vol, step=6):
    """Mảng tóc ôm đầu: phần cầu nằm trên đường chân tóc line(lon)→lat, viền ngoài vol(góc)→bán kính.

    Trả (đường chân tóc nhìn thấy, cung viền ngoài phía có tóc). Đúng cả khi ngửa mặt, cúi gằm hay quay lưng.
    """
    n = 360 // step

    def hairy(x, y, z=0.):
        lon, lat = S.unball(x, y, z)
        return lat > line(lon)

    def rim(a):
        v = vol(a if a < 270 else a - 360)
        return S.skull(math.cos(math.radians(a)) * v, math.sin(math.radians(a)) * v)
    pts = [S.ball(-180 + i * step, line(-180 + i * step), 1.005) for i in range(n)]
    vis = [p[2] >= 0 for p in pts]
    if not any(vis):
        return ([], [rim(a) for a in range(-90, 270, 7)]) if hairy(0, 0, 1.) else None
    if all(vis):
        ring = [S.skull(p[0], p[1]) for p in pts]
        return (ring, []) if hairy(*S.ball(0, 89)) and S.ball(0, 89)[2] > 0 else None
    runs, i0 = [], next(i for i in range(n) if vis[i] and not vis[i - 1])
    cur = []
    for j in range(n + 1):
        i = (i0 + j) % n
        if j < n and vis[i]:
            cur.append(i)
        elif cur:
            runs.append(cur)
            cur = []
    seg = max(runs, key=len)
    low = [S.skull(pts[i][0], pts[i][1]) for i in seg]
    a0, a1 = (math.degrees(math.atan2(pts[i][1], pts[i][0])) for i in (seg[0], seg[-1]))
    ccw = (a0 - a1) % 360                                         # hai cung có thể nối đầu cuối; chọn cung nằm phía tóc
    best = None
    for d in (ccw, ccw - 360):
        s_ = sum(hairy(math.cos(math.radians(a1 + d * u)) * .999, math.sin(math.radians(a1 + d * u)) * .999) for u in (.2, .35, .5, .65, .8))
        if best is None or s_ > best[0]:
            best = s_, d
    d = best[1]
    m = max(6, int(abs(d) / 7))
    return low, [rim((a1 + d * i / m + 90) % 360 - 90) for i in range(m + 1)]


def puffs(g, A, items, color, ink=None, ol=None, lit=.30):
    """Tóc bồng: nhiều cụm tròn hợp thành một khối có chung đường viền."""
    ol = A.ol if ol is None else ol
    ink = A.ink if ink is None else ink
    for x, y, r in items:
        g.circle(x, y, r + ol, ink)
    for x, y, r in items:
        g.circle(x, y, r, color)
    L = A.light
    for x, y, r in items:
        g.circle(x + L.dx * r * .34, y + L.dy * r * .34, r * .50, tone(color, lit), a=.55, blur=r * .20)
