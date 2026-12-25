"""CHR-002 Mây: nữ, thấp hơn nửa cái đầu, tóc bồng như mây, váy san hô, đám mây nhỏ lơ lửng trên đầu đổi thời tiết theo tâm trạng."""
import math

from engine.body import cap_path, puffs
from engine.draw import clamp, lerp, mix, poly, spline, tone
from engine.face import drop
from engine.registry import asset

CORAL, HAIR = '#f27d72', '#7a4658'
BACK = [(180, 30, .56), (150, 58, .50), (-150, 58, .50), (140, 8, .52), (-140, 8, .52), (120, -34, .44), (-120, -34, .44), (158, -46, .42), (-158, -46, .42),
        (100, 34, .46), (-100, 34, .46), (0, 84, .52), (60, 62, .44), (-60, 62, .44), (98, -14, .36), (-98, -14, .36)]
FRONT = [(-46, 57, .32), (-14, 63, .37), (22, 62, .36), (52, 54, .31), (78, 32, .27), (-78, 32, .27), (92, 4, .27), (-92, 4, .27), (102, -24, .28), (-102, -24, .28)]
NAPE = [(120, 40, .40), (-120, 40, .40), (128, 0, .42), (-128, 0, .42), (134, -38, .38), (-134, -38, .38), (180, 40, .5), (180, -4, .5), (180, -44, .42), (155, 62, .42), (-155, 62, .42)]


def _pts(A, items, front):
    S, r, out = A.S, A.S.r, []
    sw = A.dyn.get('hair', 0.)
    for lon, lat, k in items:
        x, y, z = S.ball(lon, lat, 1. if front else .92)
        if front != (z > .02):
            if not front and z > .35:
                continue
            if front:
                continue
        px, py = S.skull(x, y)
        low = clamp((20 - lat) / 60)
        out.append((px - sw * r * .22 * low, py, r * k * (1 if front else 1.)))
    return out


def hair_back(g, A):
    # phía xa nguồn sáng tối hơn để tách khỏi mái
    puffs(g, A, _pts(A, BACK, False), A.C(tone(HAIR, -.20)), lit=.22)


def hairline(lon):
    a = abs((lon + 180) % 360 - 180)
    return lerp(58, 40, a / 60) if a < 60 else lerp(40, -30, (a - 60) / 45) if a < 105 else -48


def hair_front(g, A):
    S = A.S
    got = cap_path(S, hairline, lambda a: 1.10)
    c = A.C(HAIR)
    if got:
        p = poly(got[0] + got[1])
        g.stroke(p, A.ol * 2, A.ink)
        nape = _pts(A, NAPE, True)
        for x, y, r in nape:
            g.circle(x, y, r + A.ol, A.ink)
        g.fill(p, c)
        for x, y, r in nape:
            g.circle(x, y, r, c)
        for x, y, r in nape:
            g.circle(x + A.light.dx * r * .3, y + A.light.dy * r * .3, r * .5, tone(c, .22), a=.45, blur=r * .22)
            g.curve([(x - r * .55, y + r * .52), (x, y + r * .80), (x + r * .55, y + r * .52)], A.ol * .7, tone(c, -.35), a=.45)
    puffs(g, A, _pts(A, FRONT, True), c)
    cloud(g, A)


def cloud(g, A):
    """Mây nhỏ lơ lửng: acc −1 xám mưa, 0 trắng, +1 hồng có tim; f['storm'] có chớp."""
    S, r, t = A.S, A.S.r, A.t
    k, storm = clamp(A.f['acc'], -1, 1), A.f.get('storm', 0.)
    lag = A.dyn.get('acc', 0.)
    (x, y), _ = S.face(-20, 80, 1.0)
    x += -lag * r * .42 + math.sin(t * 1.3) * r * .03
    y += -r * .62 + math.sin(t * 1.9) * r * .045 + abs(lag) * r * .06 + max(0, -k) * r * .06
    dark = max(max(0., -k) * .8, storm)
    c = mix('#ffffff', '#8c90ab', dark)
    if k > 0:
        c = mix(c, '#ffc2cf', k * .85)
    c = A.C(c)
    sh = 1 + .05 * math.sin(t * 2.3) + (.05 * math.sin(t * 41) if storm > .3 else 0)
    it = [(x - r * .27, y + r * .03, r * .155 * sh), (x - r * .09, y - r * .09, r * .20 * sh), (x + r * .13, y - r * .05, r * .185 * sh), (x + r * .30, y + r * .05, r * .135 * sh),
          (x, y + r * .07, r * .15), (x + r * .16, y + r * .08, r * .13), (x - r * .14, y + r * .08, r * .13)]
    puffs(g, A, it, c, ol=A.ol * .8, lit=.6)
    for s in (-1, 1):                                             # mặt mây tí hon
        g.circle(x + s * r * .075, y + r * .015, r * .020, A.ink)
    if dark > .35:
        g.curve([(x - r * .04, y + r * .10), (x, y + r * .075), (x + r * .04, y + r * .10)], r * .018, A.ink)
    else:
        g.curve([(x - r * .04, y + r * .070), (x, y + r * .10), (x + r * .04, y + r * .070)], r * .018, A.ink)
    if k < -.35 and storm < .3:
        for i in range(4):
            u = (t * 1.25 + i * .27) % 1
            g.line([(x + (i - 1.5) * r * .15, y + r * (.20 + .30 * u)), (x + (i - 1.5) * r * .15 - r * .015, y + r * (.27 + .30 * u))], r * .035, '#8ccbf5', a=clamp((1 - u) * 2.2) * clamp(u * 6))
    if storm > .3 and (t * 1.7) % 1 < .55:
        z = [(x + r * .03, y + r * .14), (x - r * .07, y + r * .32), (x + r * .02, y + r * .31), (x - r * .05, y + r * .50), (x + r * .12, y + r * .26), (x + r * .03, y + r * .27), (x + r * .09, y + r * .14)]
        g.poly(z, '#ffd84a', A.ol * .7, A.ink)
    if k > .5:
        for i in range(2):
            u = (t * .55 + i * .5) % 1
            g.heart(x + r * (.34 * (i * 2 - 1) * (.6 + u * .5)), y - r * (.18 + .42 * u), r * .085 * smooth_in(u), '#ff6f91', a=clamp((1 - u) * 2.5) * (k - .4) * 1.6, rot=(i * 2 - 1) * 12)


def smooth_in(u):
    return clamp(u * 4) * (1 + .15 * math.sin(u * 9))


def outfit(g, A):
    S, h = A.S, A.h
    c = A.C(A.spec['cloth'])
    P = S.P
    # trục váy bám theo đùi khi ngồi, thả thẳng khi đứng
    kn = tuple((P['kn_l'][i] + P['kn_r'][i]) / 2 - P['pelvis'][i] for i in range(3))
    n = math.sqrt(sum(v * v for v in kn)) or 1
    sit = clamp((-kn[2] / n - .45) / .45)
    axis = tuple(lerp(v / n, w, .35 * sit) for v, w in zip(kn, (0, 0, -1)))
    sw = A.dyn.get('skirt', 0.)
    pel = P['pelvis']
    spread = clamp(abs(P['kn_l'][0] - P['kn_r'][0]) / .20) * .024 + clamp(abs(P['kn_l'][1] - P['kn_r'][1]) / .2 - .3) * .03
    flare = S.p.get('flare', 0.)                                  # xoay người thì váy xòe
    rows = []
    low = clamp((axis[2] + .15) / .45)                            # ngồi bệt, đùi chếch lên: vạt váy phủ cả hông phía dưới
    if low > .02:
        q = S.proj(tuple(pel[i] - axis[i] * .040 * low - (0, 0, .012)[i] for i in range(3)))
        rows.append((q[0], q[1], .040 * h))
    for u, w in ((-.02, .062), (.35, .080), (.70, .098), (1., .108 + spread)):
        L = .172 * u * (1 - .10 * flare)
        w += .075 * flare * u * u
        q = S.proj((pel[0] + axis[0] * L, pel[1] + axis[1] * L, pel[2] + axis[2] * L))
        rows.append((q[0] - sw * h * .045 * u * u, q[1], w * h * lerp(.80, 1., sit)))
    a0, a1 = S.proj(pel), S.proj(tuple(p + a for p, a in zip(pel, axis)))
    dx, dy = a1[0] - a0[0], a1[1] - a0[1]
    m = math.hypot(dx, dy) or 1
    nx, ny = -dy / m, dx / m
    if m < .25 * h:                                               # váy hướng thẳng vào khán giả khi ngồi chính diện
        nx, ny = 1, 0
    if nx < 0:
        nx, ny = -nx, -ny
    top = A.lathe([(.30, .046, .040), (.62, .054, .046), (.90, .050, .041), (1.04, .026, .026)])
    k = len(top) // 2
    lft, rgt = top[:k], top[k:]
    if lft[0][0] > rgt[-1][0]:
        lft, rgt = [p for p in rgt[::-1]], [p for p in lft[::-1]]
    left = [(x - nx * w, y - ny * w) for x, y, w in rows]
    right = [(x + nx * w, y + ny * w) for x, y, w in rows]
    hem = []
    for i in range(1, 6):
        u = i / 6
        hx, hy = lerp(left[-1][0], right[-1][0], u), lerp(left[-1][1], right[-1][1], u)
        wav = (.010 + .006 * math.sin(i * 2.1 + A.t * 2.4 + sw * 3)) * h * (1 if i % 2 else -.2)
        hem.append((hx + dx / m * wav, hy + dy / m * wav))
    pts = lft[::-1] + left + hem + right[::-1] + rgt[::-1]
    p = spline(pts, True, .42)
    if low > .3:                                                  # mông váy tròn chạm đất
        hx, hy, _ = S.proj(pel)
        g.circle(hx, hy - h * .006, h * .056 + A.ol, A.ink)
        g.circle(hx, hy - h * .006, h * .056, tone(c, -.12))
    g.fill(p, A.shade(A.box(pts), c, .22))
    with g.clip(p):
        for u in (.27, .50, .74):                                 # nếp váy
            i = lerp(left[-1][0], right[-1][0], u), lerp(left[-1][1], right[-1][1], u)
            j = lerp(left[0][0], right[0][0], u), lerp(left[0][1], right[0][1], u)
            g.curve([(lerp(j[0], i[0], .30), lerp(j[1], i[1], .30)), (lerp(j[0], i[0], .7) + sw * h * .006, lerp(j[1], i[1], .7)), i], A.ol * .8, tone(c, -.30), a=.6)
        band = [(lerp(l[0], left[-1][0], 0), l[1]) for l in left[-2:]]
        e = [(lerp(left[-1][0], left[-2][0], .26), lerp(left[-1][1], left[-2][1], .26)), (lerp(right[-1][0], right[-2][0], .26), lerp(right[-1][1], right[-2][1], .26))]
        g.curve([e[0], ((e[0][0] + e[1][0]) / 2 + dx / m * h * .010, (e[0][1] + e[1][1]) / 2 + dy / m * h * .010), e[1]], h * .0075, A.C('#ffe9dc'), a=.95)
        g.stroke(p, A.ol * 2.6, A.light.rim, a=A.light.rim_k * .30, blur=A.ol)
    g.stroke(p, A.ol, A.ink)
    bl, br = left[0], right[0]
    x, y, z = A.front_at(.12, 0, .05)
    q = [(lerp(bl[0], lft[0][0], .35), lerp(bl[1], lft[0][1], .35)), (lerp(br[0], rgt[-1][0], .35), lerp(br[1], rgt[-1][1], .35))]
    if low < .3:
        g.curve([q[0], ((q[0][0] + q[1][0]) / 2, (q[0][1] + q[1][1]) / 2 + h * .006), q[1]], h * .0125, A.C('#ffe9dc'))
    for ang in (-24, 24):                                         # cổ sen
        x, y, z = A.front_at(.99, ang, .030)
        if z > -.1:
            g.oval(x, y + h * .006, h * .023 * lerp(.7, 1, max(z, 0)), h * .0145, A.C('#fff6ec'), line=A.ol * .75, ink=A.ink, rot=ang * .8)


SPEC = dict(build=dict(h=.90, head=.164, shoulder=.048, hip=.036, limb=.0315, torso=.208, neck=.022, thigh=.192, shin=.192), skin='#ffefe0', cloth=CORAL, sleeve=CORAL, sleeve_w=.052, sleeve_k=.4, puff=True,
            shoe='#c8455e', limb='#2f2a3d', look=dict(lash=True, brow=.95, blush='#ff8f92'),
            hair_back=hair_back, hair_front=hair_front, outfit=outfit)

asset('CHR-002', 'Mây', group='characters', tags=('nữ', 'nhỏ nhắn', 'lém lỉnh', 'hay dỗi'),
      use='Nữ chính. Mây nhỏ trên đầu đổi thời tiết theo kênh acc và storm: mưa khi buồn, chớp khi giận, hồng khi yêu.')(SPEC)
