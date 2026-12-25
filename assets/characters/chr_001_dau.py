"""CHR-001 Đậu: nam, cao gầy, hoodie xanh cổ vịt, mầm cây hai lá trên đầu nói thay tâm trạng (rũ, vươn, chụm thành tim)."""
import math

from engine.body import cap_path
from engine.draw import clamp, lerp, spline, poly, tone
from engine.registry import asset

TEAL, HAIR, LEAF = '#2f9a94', '#43364f', '#7cc05a'


def hairline(lon):
    a = abs((lon + 180) % 360 - 180)
    if a < 62:                                                    # mái lởm chởm rẽ lệch
        k = (lon + 62) / 124
        saw = abs((k * 3.6 + .30) % 1 - .5) * 2
        return 47 - 21 * saw + 9 * math.sin(k * math.pi) * (1 if lon > 8 else .5)
    if a < 100:
        return lerp(38, -6, (a - 62) / 38) + 3 * math.sin(a)
    return lerp(-6, -44, clamp((a - 100) / 50)) + 3.5 * math.sin(a * .55)


def vol(a):
    return 1.085 + .045 * abs(math.sin(math.radians(a * 3.1 + 14)))


def hair_back(g, A):
    S = A.S
    # mũ áo gấp sau gáy
    x, y, z = S.proj((S.P['chest'][0] - .040, S.P['chest'][1], S.P['chest'][2] + .012))
    h = A.h
    c = A.C(tone(TEAL, -.22))
    g.oval(x, y, h * lerp(.058, .040, abs(S._s)), h * .034, c, line=A.ol, ink=A.ink, rot=S.p['lean'] * S._s)


def outfit(g, A):
    S, h = A.S, A.h
    c = A.C(A.spec['cloth'])
    rows = [(-.16, .060, .052), (.0, .066, .056), (.35, .064, .054), (.72, .066, .054), (.92, .058, .046), (1.05, .026, .028)]
    pts = A.lathe(rows)
    p = spline(pts, True)
    g.fill(p, A.shade(A.box(pts), c))
    with g.clip(p):
        x, y, z = A.front_at(.26, 0, .054)                        # túi bụng
        if z > -.2:
            k = max(.25, z)
            q = [(x - h * .044 * k, y - h * .024), (x + h * .044 * k, y - h * .024), (x + h * .060 * k, y + h * .040), (x - h * .060 * k, y + h * .040)]
            g.poly(q, tone(c, -.14))
            g.line([q[3], q[0], q[1], q[2]], A.ol * .6, A.ink, a=.55)
        (x0, y0, _), (x1, y1, _) = A.spine(-.10), A.spine(-.10)
        b = A.box(pts)
        g.rect(b[0], b[3] - h * .020, b[2] - b[0], h * .03, tone(c, -.20))
        g.stroke(p, A.ol * 2.6, A.light.rim, a=A.light.rim_k * .30, blur=A.ol)
    g.stroke(p, A.ol, A.ink)
    # dây mũ
    sw = A.dyn.get('sway', 0.)
    for ang in (-20, 20):
        x, y, z = A.front_at(.90, ang, .046)
        if z > .05:
            q = [(x, y), (x + sw * h * .010, y + h * .030), (x + sw * h * .026, y + h * .052)]
            g.curve(q, A.ol * .95, A.C('#f3f0e2'))
            g.circle(*q[-1], A.ol * .95, A.C('#f3f0e2'))


def hair_front(g, A):
    S, r = A.S, A.S.r
    c = A.C(HAIR)
    got = cap_path(S, hairline, vol, 4)
    if got:
        low, out = got
        p = poly(low + out)
        g.stroke(p, A.ol * 2, A.ink)
        g.fill(p, A.shade(A.box(low + out), c, .30))
        with g.clip(p):                                           # vệt bóng tóc
            for lon, lat, k in ((-34, 66, 1.), (8, 70, .8), (44, 64, .6)):
                (x, y), z = S.face(lon, lat, 1.02)
                if z > .05:
                    g.oval(x, y, r * .20 * k, r * .045, tone(c, .55), a=.5 * z, rot=S.head_roll - 12 * S._s, blur=r * .015)
            g.stroke(p, A.ol * 2.4, A.light.rim, a=A.light.rim_k * .5, blur=A.ol)
    sprout(g, A)


def sprout(g, A):
    """Mầm đậu: acc −1 héo … 0 bình thường … +1 hai lá chụm thành tim."""
    S, r = A.S, A.S.r
    k = clamp(A.f['acc'], -1, 1)
    sway = A.dyn.get('acc', 0.) * 26 + math.sin(A.t * 2.1) * 2.5 + A.f['quiver'] * math.sin(A.t * 37) * 6
    (x, y), _ = S.face(-6, 84, 1.05)
    droop = max(0., -k)
    leaf, stem = A.C(tone(LEAF, -.25 * droop)), A.C('#5c9a48')
    side = 1 if S._s >= 0 else -1
    with g.at(x, y, S.head_roll + sway * .5):
        a = math.radians(-90 + sway * .6 - side * 62 * droop)
        tip = math.cos(a) * r * .40, math.sin(a) * r * lerp(.44, .30, droop)
        mid = tip[0] * .30, -r * .26
        g.curve([(0, r * .05), mid, tip], r * .085 + A.ol * 1.6, A.ink)
        g.curve([(0, r * .05), mid, tip], r * .085, stem)
        base = math.degrees(math.atan2(tip[1] - mid[1], tip[0] - mid[0])) + 90
        for s in (-1, 1):
            spread = lerp(58, 30, max(0, k)) + 62 * droop + sway * .35 * s
            fat = lerp(.50, .66, max(0, k))
            with g.at(tip[0], tip[1], base + s * spread + sway * .4, r * .47):
                q = [(0, 0), (-.36 * fat * 1.6, -.42), (-.30 * fat * 1.6 * (1 + .25 * s * max(0, k)), -.86), (0, -1.12), (.30 * fat * 1.6 * (1 - .25 * s * max(0, k)), -.86), (.36 * fat * 1.6, -.42)]
                g.blob(q, leaf, A.ol / (r * .47), A.ink)
                g.curve([(0, -.10), (.02, -.55), (0, -.92)], .055, tone(leaf, .45), a=.8)
                g.oval(-.16, -.62, .07, .20, '#ffffff', a=.35)


SPEC = dict(build=dict(h=1., shoulder=.060, hip=.033, limb=.032), skin='#fff2df', cloth=TEAL, sleeve=TEAL, sleeve_w=.050, sleeve_k=1.34,
            shoe='#f6b93b', limb='#2f2a3d', look=dict(lash=False, brow=1.25, blush='#f59a8c'),
            hair_back=hair_back, hair_front=hair_front, outfit=outfit)

asset('CHR-001', 'Đậu', group='characters', tags=('nam', 'cao gầy', 'hiền', 'vụng về'),
      use='Nam chính. Mầm trên đầu là đồng hồ cảm xúc: kênh acc −1 rũ, +1 chụm thành tim.')(SPEC)
