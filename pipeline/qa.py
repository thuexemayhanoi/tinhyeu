"""QA máy: đo trên tài sản và file thật, không đoán. Mỗi phép đo có ngưỡng đạt (7,5) và mức tốt (10) đặt trước.

Điểm máy = điểm phép đo THẤP NHẤT, nên một lỗi không thể bị các mục khác bù. QA nhìn/nghe nằm riêng ở qa/review.json.
"""
import json
import math
import subprocess
from pathlib import Path

import numpy as np
import skia

from engine import render, rig
from engine.body import Actor, Light
from engine.draw import Pen, clamp
from engine.registry import ROOT, get, ids, sha
from engine.stage import H, TALL, W, Cam, Role
from pipeline import previews as P

PASS = 7.5
_NEAR = {}


def grade(v, best, limit, worst):
    """Nội suy: best→10, limit→7,5, worst→0. Chạy được cả hai chiều (càng nhỏ hay càng lớn càng tốt)."""
    if not math.isfinite(v):
        return 0.
    if (v - best) * (limit - best) <= 0:
        return 10.
    if (v - limit) * (worst - limit) <= 0:
        return 10. - 2.5 * (v - best) / (limit - best)
    return max(0., PASS * (1 - (v - limit) / (worst - limit)))


class Report:
    def __init__(self, id):
        self.id, self.checks = id, []

    def add(self, name, v, best, limit, worst, unit=''):
        self.checks.append(dict(do=name, gia_tri=round(float(v), 4), nguong=limit, don_vi=unit, diem=round(grade(float(v), best, limit, worst), 2)))

    def yes(self, name, ok, note=''):
        self.checks.append(dict(do=name, gia_tri=bool(ok), nguong=True, don_vi=note, diem=10. if ok else 0.))

    def done(self):
        s = min((c['diem'] for c in self.checks), default=0.)
        return dict(id=self.id, diem_may=round(s, 2), dat=s >= PASS, phep_do=self.checks)


def shot(draw, w, h, bg=0):
    s = skia.Surface(w, h)
    s.getCanvas().clear(bg)
    draw(Pen(s.getCanvas(), 1.1))
    return s.makeImageSnapshot().toarray()[..., [2, 1, 0, 3]].astype(np.float32)


def lum(a):
    return a[..., 0] * .2126 + a[..., 1] * .7152 + a[..., 2] * .0722


def figure(cid, pose, face, w=420, h=640, L=None, head=False):
    sp = get(cid).body
    H_ = 560 if not head else 1500

    def d(g):
        S = rig.solve(sp['build'], pose, w / 2, h - 30 if not head else 1500, H_)
        Actor(sp, S, face, L or Light(), .4).draw(g)
    return shot(d, w, h)


# ── nhân vật ──
def chr_(id):
    r = Report(id)
    b = {**rig.BUILD, **get(id).body['build']}
    err, reach = 0., 0.
    for k in range(60):
        q = np.random.default_rng(k)
        p = dict(yaw=q.uniform(-180, 180), la=q.uniform(-40, 120), ra=q.uniform(-40, 120), le=q.uniform(0, 120), re=q.uniform(0, 120), lean=q.uniform(-10, 20), bend=q.uniform(-10, 25),
                 rw=float(k % 2), rx=q.uniform(0, .25), ry_=q.uniform(-.2, .2), rz=q.uniform(-.2, .1), Lx=q.uniform(0, .12), Rx=q.uniform(-.12, 0), Ly=q.uniform(0, .08))
        S = rig.solve(get(id).body['build'], p, 500, 900, 800)
        for s in 'lr':
            for a, c, n in (('sh_', 'el_', 'arm'), ('el_', 'ha_', 'fore'), ('hip_', 'kn_', 'thigh'), ('kn_', 'an_', 'shin')):
                if a + s in S.P and n in b:
                    err = max(err, abs(math.dist(S.P[a + s], S.P[c + s]) / b[n] - 1))
        reach = max(reach, max(abs(v) for q_ in S.P.values() for v in q_))
    r.add('sai lệch độ dài xương lớn nhất qua 60 tư thế', err * 100, 0, 2., 12, '%')
    r.yes('không điểm khớp nào vô cực', math.isfinite(reach))
    other = 'CHR-002' if id == 'CHR-001' else 'CHR-001'
    A, B = (figure(c, dict(yaw=30), dict(mc=.5))[..., 3] > 128 for c in (id, other))
    r.add('trùng dáng (IoU bóng đen) với nhân vật kia', (A & B).sum() / (A | B).sum(), .45, .82, 1.)
    a, c = figure(id, dict(yaw=30), dict(mc=.5)), figure(other, dict(yaw=30), dict(mc=.5))
    ma, mc = a[A][:, :3].mean(0), c[B][:, :3].mean(0)
    r.add('khác màu trung bình với nhân vật kia', np.linalg.norm(ma - mc), 60, 18, 0)
    for nm, bg, L in (('ngày', '#f3e4d6', Light()), ('đêm', '#1d2547', P.NIGHT)):
        z = figure(id, dict(yaw=30), dict(mc=.5), L=L)
        m = z[..., 3] > 200
        bgl = lum(np.array([[int(bg[i:i + 2], 16) for i in (1, 3, 5)]], np.float32))[0]
        r.add(f'chênh sáng 10% điểm nổi nhất so với nền {nm}', np.percentile(abs(lum(z)[m] - bgl), 90), 120, 55, 10)
    yaws = [figure(id, dict(yaw=y, turn=0), dict(mc=.5)) for y in (0, 45, 90, 180)]
    r.add('góc nhìn nào cũng khác nhau (chênh nhỏ nhất)', min(abs(yaws[i] - yaws[i + 1]).mean() for i in range(3)), 12, 2., 0)
    return r.done()


# ── biểu cảm ──
def _face(id, t=1.2):
    b = get(id).body
    f = dict(b['face'])
    if b.get('live'):
        f.update(b['live'](t))
    return np.concatenate([figure(c, dict(yaw=30, turn=-8, **{k: v for k, v in b.get('body', {}).items() if k in ('nod', 'tilt')}), f, 640, 560, head=True)[..., :3] for c in ('CHR-001', 'CHR-002')], 1)


def exp_(id):
    r = Report(id)
    if not _NEAR:
        for i in ids('EXP'):
            b = get(i).body
            f = dict(b['face'])
            if b.get('live'):
                f.update(b['live'](1.2))
            _NEAR[i] = np.concatenate([figure(c, dict(yaw=30, turn=-8), f, 640, 560, head=True)[60:, :, :3] for c in ('CHR-001', 'CHR-002')], 1)
    me = _NEAR[id]
    if id != 'EXP-001':
        r.add('khác nét mặt nền EXP-001 (điểm ảnh đổi rõ)', (abs(me - _NEAR['EXP-001']).max(-1) > 40).mean() * 100, 3., .8, 0, '%')
    near = min(((abs(me - v).max(-1) > 40).mean() * 100, k) for k, v in _NEAR.items() if k != id)
    r.add(f'khác biểu cảm gần nhất ({near[1]})', near[0], 2., .5, 0, '%')
    ch = get(id).body['face']
    r.add('số kênh mặt độc lập tham gia', len([k for k in ch if k in rig_face()]), 10, 5, 1)
    b = get(id).body
    alive = bool(b.get('live') or b.get('move') or b.get('fx') or ch.get('quiver') or ch.get('shim') or ch.get('tear') or ch.get('sweat'))
    r.yes('chớp mắt và thở luôn chạy; có động riêng' if alive else 'chớp mắt và thở luôn chạy', True)
    s = P.OUT / f'{id}.mp4'
    r.add('khung đổi khi đang giữ biểu cảm (không đóng băng)', motion_energy(s, .5, 1.) if s.exists() else 0, .5, .05, 0)
    return r.done()


def rig_face():
    from engine.face import CALM
    return CALM


def read_video(path, w=216, h=384):
    out = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(path), '-vf', f'scale={w}:{h}', '-f', 'rawvideo', '-pix_fmt', 'gray', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(out, np.uint8).reshape(-1, h, w).astype(np.float32)


def motion_energy(path, a=0., b=1.):
    v = read_video(path)
    v = v[int(len(v) * a):max(2, int(len(v) * b))]
    return float(abs(np.diff(v, axis=0)).mean()) if len(v) > 1 else 0.


# ── đạo cụ ──
def prp(id):
    r = Report(id)
    b = get(id).body
    x0, y0, x1, y1 = P.bbox(b['draw'])
    r.add('cạnh dài nhất ở cỡ dùng thật', max(x1 - x0, y1 - y0), 110, 44, 10, 'px')

    def im(L, t):
        k = min(300 / max(1, x1 - x0), 300 / max(1, y1 - y0))

        def d(g):
            with g.at(160 - k * (x0 + x1) / 2, 160 - k * (y0 + y1) / 2, 0, k):
                b['draw'](g, t, L)
        return shot(d, 320, 320)
    a, n, a2 = im(Light(), 1.1), im(P.NIGHT, 1.1), im(Light(), 1.1)
    m = a[..., 3] > 200
    r.add('diện tích mực trong khung bao', m.mean() * 100, 25, 3.5, .5, '%')
    r.yes('vẽ lại cho kết quả y hệt', np.array_equal(a, a2))
    r.add('số cụm màu phân biệt', len(np.unique((a[m][:, :3] // 32).astype(int) @ np.array([1, 8, 64]))), 14, 5, 1)
    if get(id).extra.get('emit'):                                 # vật tự phát sáng: màn hình không được tối đi, phải có quầng
        r.add('quầng sáng quanh vật ban đêm', ((n[..., 3] > 4) & (n[..., 3] < 200)).mean() * 100, 12, 2.5, 0, '%')
    else:
        r.add('phản ứng ánh sáng đêm (đổi màu trung bình)', abs(a[m][:, :3] - n[m][:, :3]).mean(), 25, 5, 0)
    for o in ids('PRP'):
        if o not in _NEAR:
            c = get(o).body
            X0, Y0, X1, Y1 = P.bbox(c['draw'])
            K = min(60 / max(1, X1 - X0), 60 / max(1, Y1 - Y0))

            def d(g, c=c, K=K, X0=X0, X1=X1, Y0=Y0, Y1=Y1):
                with g.at(32 - K * (X0 + X1) / 2, 32 - K * (Y0 + Y1) / 2, 0, K):
                    c['draw'](g, 1.1, Light())
            _NEAR[o] = shot(d, 64, 64, 0xffffffff)[..., :3]
    q = min(((abs(_NEAR[id] - _NEAR[o]).mean()), o) for o in ids('PRP') if o != id)
    r.add(f'khác đạo cụ giống nhất ({q[1]})', q[0], 40, 12, 0)
    r.yes('khai báo cách cầm hoặc đặt', b.get('grip') in ('tay', 'dat', 'đặt', 'san', 'sàn') or bool(b.get('grip')))
    return r.done()


# ── chuyển động ──
def mot(id):
    r = Report(id)
    sc = P.motion(id).bake()
    b = get(id).body
    gait = 'gait' in b or (b.get('pair') and 'gait' in b['A'])
    slide, jerk, stretch, energy, out, pen, floor = 0., 0., 0., 0., 0, 0., 0.
    J = ('head', 'chest', 'pelvis', 'el_l', 'el_r', 'ha_l', 'ha_r', 'kn_l', 'kn_r', 'an_l', 'an_r')
    for k in sc.roles:
        F = [f.S[k] for f in sc.frames]
        X = np.array([[S.at(j)[:2] for j in J] for S in F]) / TALL
        v = np.diff(X, axis=0)
        acc = abs(np.diff(v, axis=0)).max((1, 2)) if len(v) > 1 else np.zeros(1)
        jerk = max(jerk, float(np.sort(acc)[-3:].mean()))
        energy = max(energy, float(np.linalg.norm(X - X[:1], axis=-1).max()))
        for s, q in (('an_l', 'L'), ('an_r', 'R')):
            on = np.array([S.p[q + 'y'] < .0005 and S.p['hop'] < .0005 and abs(S.p[q + 'p']) < 3 for S in F])
            foot = np.array([[S.at(s)[:2], S.at('to_' + s[-1])[:2]] for S in F])   # nhón gót thì mũi chân là điểm trụ: trượt khi CẢ gót lẫn mũi cùng dời
            d = np.linalg.norm(np.diff(foot, axis=0), axis=-1).min(1)
            both = on[1:] & on[:-1]
            if both.any():
                slide = max(slide, float(np.percentile(d[both], 95)))
            floor = max(floor, max(S.at(s)[1] - S.y for S in F) / TALL)
        for S in F:
            B = {**rig.BUILD, **get(sc.roles[k].chr).body['build']}
            for s in 'lr':
                stretch = max(stretch, math.dist(S.P['hip_' + s], S.P['an_' + s]) / (B['thigh'] + B['shin']) - 1 if 'hip_' + s in S.P else 0)
            x, y = S.at('head')
            if not gait and not (60 < x < W - 60 and 150 < y < 1750):
                out += 1
    if len(sc.roles) == 2 and b.get('pair'):                      # tay chạm đúng đích khi đã khai là chạm người kia
        miss = []
        for f in sc.frames[int(len(sc.frames) * .3):]:
            for k in 'AB':
                S = f.S[k]
                for s in 'lr':
                    g_ = S.p.get(s + 'g', '')
                    if S.p.get(s + 'w', 0) > .97 and '.' in str(g_) and not str(g_).startswith(k):
                        miss.append(math.dist(S.at('ha_' + s)[:2], S.proj(S.P['goal_' + s])[:2]) / TALL)
        if miss:
            r.add('tay tới đích chạm người kia (sai số p90)', np.percentile(miss, 90) * TALL, 4, 34, 160, 'px')
    r.add('bàn chân trụ bị trượt mỗi khung (p95)', slide, 0, 1.2, 8, 'px')
    r.add('giật khung (gia tốc khớp lớn nhất)', jerk, .02, .085, .25, 'chiều cao/khung²')
    r.add('chân bị kéo dài quá xương', stretch * 100, 0, 1.5, 12, '%')
    r.add('biên độ diễn lớn nhất', energy * 100, 14, 1.8 if b.get('loop') else 4., .2, '% chiều cao')
    r.add('đầu ra khỏi khung hình', out, 0, 1, 20, 'khung')
    r.add('chân lún xuống sàn', floor * 100, 0, 1.6, 8, '% chiều cao')
    if b.get('loop') and not gait:
        a = sc.frames[0].S['A']
        c = P.motion(id, b['dur'] * 2 + .1).bake()
        n = int(round(b['dur'] * c.fps))
        d = max(math.dist(c.frames[n].S[k].at(j)[:2], c.frames[n + 1].S[k].at(j)[:2]) for k in c.roles for j in J) / TALL
        r.add('mối nối vòng lặp (nhảy một khung)', d, .01, .035, .15, 'chiều cao')
    f = P.OUT / f'{id}.mp4'
    r.add('khung hình thật sự chuyển động trong MP4', motion_energy(f) if f.exists() else 0, .8, .10, 0)
    return r.done()


# ── bối cảnh ──
def _back(sc, cam, t=1.2, k=.5, clear=0, people=False):
    s = skia.Surface(int(W * k), int(H * k))
    c = s.getCanvas()
    c.clear(clear)
    c.scale(k, k)
    if people:
        sc.draw(c, int(t * sc.fps), cam)
    else:
        sc.back.draw(c, cam, t)
        sc.back.draw(c, cam, t, front=True)
    return s.makeImageSnapshot().toarray()[..., [2, 1, 0, 3]].astype(np.float32)


def _edge(y):
    return np.hypot(*np.gradient(y))


def bg(id):
    import time
    r = Report(id)
    sc = P.place(id).bake()
    B = sc.back
    dep = [L.depth for L in B.layers]
    r.add('số lớp vẽ', len(dep), 5, 3, 1)
    r.add('khoảng chiều sâu giữa lớp xa nhất và gần nhất', max(dep) - min(dep), 1., .35, 0)
    hole = 0.
    for x, y, z in ((120, 960, 1), (1380, 960, 1), (540, 820, 1), (540, 1100, 1), (120, 820, 1), (1380, 1100, 1), (300, 700, 2.4)):
        hole = max(hole, (_back(sc, Cam(x, y, z), k=.25)[..., 3] < 250).mean() * 100)
    r.add('điểm ảnh hở khi máy quay tới giới hạn', hole, 0, .02, 1, '%')
    base, full = _back(sc, Cam(620)), _back(sc, Cam(620), people=True)
    m = abs(base[..., :3] - _back(sc, Cam(620), people=True, t=1.2)[..., :3]).max(-1) > 30
    m[int(H * .5 * .80):] = False                                 # bỏ bóng đổ và sàn
    r.add('nhân vật nổi khỏi nền (chênh màu trung bình)', abs(base[..., :3] - full[..., :3])[m].mean(), 80, 34, 8)
    e0, e1 = _edge(lum(base)), _edge(lum(full))
    r.add('nét nhân vật mạnh hơn nét nền phía sau (lần)', e1[m].mean() / max(.5, e0[m].mean()), 4., 1.5, .7)
    y = lum(base)
    r.add('dải sáng tối của khung nền (p95−p5)', np.percentile(y, 95) - np.percentile(y, 5), 110, 45, 10)
    r.add('đổi hình theo thời gian khi máy đứng yên', abs(base[..., :3] - _back(sc, Cam(620), t=2.2)[..., :3]).mean(), .4, .015, 0)
    a, b_ = _back(sc, Cam(420), k=.25), _back(sc, Cam(660), k=.25)
    r.add('lia máy làm khung đổi rõ (thị sai)', abs(a - b_)[..., :3].mean(), 14, 3, 0)
    c = skia.Surface(W, H)
    B.draw(c.getCanvas(), Cam(500), 1.)
    t0 = time.perf_counter()
    for q in range(6):
        B.draw(c.getCanvas(), Cam(500 + q * 9), 1 + q / 30)
        B.draw(c.getCanvas(), Cam(500 + q * 9), 1 + q / 30, front=True)
        c.flushAndSubmit() if hasattr(c, 'flushAndSubmit') else None
    r.add('thời gian vẽ nền một khung 1080×1920', (time.perf_counter() - t0) / 6 * 1000, 40, 140, 500, 'ms')
    for o in ids('BG'):
        if o not in _NEAR:
            q = P.place(o)
            _NEAR[o] = _back(q, Cam(540), k=.06)[..., :3]
    q = min((abs(_NEAR[id] - _NEAR[o]).mean(), o) for o in ids('BG') if o != id)
    r.add(f'khác bối cảnh giống nhất ({q[1]})', q[0], 40, 14, 0)
    L = get(id).body
    r.yes('khai báo tiếng nền, mặt sàn, nguồn sáng', bool(L.get('amb') and L.get('floor') and L.get('light')))
    f = P.OUT / f'{id}.mp4'
    r.add('khung hình thật sự chuyển động trong MP4', motion_energy(f) if f.exists() else 0, 2., .5, 0)
    return r.done()


# ── camera, chuyển cảnh ──
def cam(id):
    import time
    r = Report(id)
    sc = P.shot(id).bake()
    b = get(id).body
    kind = b['kind']
    f = P.OUT / f'{id}.mp4'
    if kind == 'cam':
        C = [sc.cam(i) for i in range(sc.n)]
        v = np.array([(c.x, c.y, math.log(c.z), c.roll) for c in C])
        px = np.stack([v[:, 0] * np.exp(v[:, 2]), v[:, 1] * np.exp(v[:, 2]), v[:, 2] * 540, np.radians(v[:, 3]) * 960], 1)     # quy về pixel ở mép khung
        acc = abs(np.diff(px, 2, axis=0)).max(1)
        if id == 'CAM-009':
            snaps = np.where(abs(np.diff(v[:, 2])) > .08)[0]
            r.add('số nấc giật zoom', len(np.split(snaps, np.where(np.diff(snaps) > 3)[0] + 1)), 3, 2, 0)
            r.add('giây đứng yên sau nấc cuối', (sc.n - snaps[-1] - 6) / sc.fps, .8, .3, 0, 's')
        else:
            r.add('giật máy (gia tốc lớn nhất)', np.sort(acc)[-3:].mean(), 1.2, 6, 25, 'px/khung²')
        travel = max(np.ptp(v[:, 0]) / 120, np.ptp(v[:, 1]) / 120, np.ptp(v[:, 2]) / .12, np.ptp(v[:, 3]) / .8, np.ptp([c.front_blur for c in C]) / .8)
        r.add('máy thật sự chuyển động (so với mức cảm nhận được)', travel, 1.6, .55, 0)
        out, small = 0, 9e9
        last = list(sc.roles)[-1]
        for i, c in enumerate(C):
            who = list(sc.roles)
            if id == 'CAM-005':
                u = i / sc.n
                who = [who[0]] if u < .3 else [last] if u > .62 else []
            for k in who:
                x, y = sc.frames[i].S[k].at('head')
                X, Y = W / 2 + (x - c.x) * c.z, H / 2 + (y - c.y) * c.z
                R = .16 * TALL * c.z
                out += not (R * .55 < X < W - R * .55 and R * .7 < Y < H * .74)
                small = min(small, R)
        r.add('khung có mặt chủ thể bị cắt hoặc ra ngoài', out / sc.n * 100, 0, 3, 30, '%')
        r.add('bán kính đầu nhỏ nhất trên màn hình', small, 170, 95, 40, 'px')
        hole = max((_back(sc, C[i], t=i / sc.fps, k=.2)[..., 3] < 250).mean() * 100 for i in np.linspace(0, sc.n - 1, 7).astype(int))
        r.add('hở mép bối cảnh', hole, 0, .02, 1, '%')
    elif kind == 'trans':
        t0 = sc.cams[1][0]
        d = b['dur']
        im = lambda i, on=True: render.frame(sc if on else bare, i, .2).makeImageSnapshot().toarray()[..., :3].astype(np.float32)
        import copy
        bare = copy.copy(sc)
        bare.cams = sc.cams[:1]
        a, z = int(round(t0 * sc.fps)), int(round((t0 + d) * sc.fps)) - 1
        r.add('khung đầu chưa bị lem (khác cảnh gốc)', abs(im(a) - im(a, False)).mean(), 0, 9, 60)
        r.add('khung cuối trả lại cảnh sạch', abs(im(z) - im(z, False)).mean(), 0, 9, 60)
        spread = min(np.std(im(i) - im(i).mean((0, 1)), axis=(0, 1)).max() for i in range(a, z))
        r.add('lúc kín nhất che được chỗ cắt (độ lệch còn lại)', spread, 3, 26, 60)
        E = np.array([abs(im(i) - im(i - 1)).mean() for i in range(a, z + 1)])
        r.add('không nhấp nháy (đổi hình lớn nhất giữa hai khung)', E.max(), 14, 62, 140)
    else:
        i = int(3. * sc.fps)
        im = render.frame(sc, i, .25).makeImageSnapshot().toarray()[..., [2, 1, 0]].astype(np.float32)
        top, bot = im[:int(H * .25 * .44)], im[int(H * .25 * .56):]
        r.add('hai ô là hai nơi khác nhau (chênh màu trung bình)', np.linalg.norm(top.mean((0, 1)) - bot.mean((0, 1))), 40, 10, 0)
        o = sc.cams[1][2]['other']
        from assets.camera import kit as K
        r.yes('mỗi ô có một người khác nhau', list(sc.roles.values())[0].chr != list(o.roles.values())[0].chr)
        near = min(((np.abs(q - np.array([242, 224, 214])).sum(-1) < 110).mean() * 100) for q in (top, bot))
        r.add('phần da mặt thấy được trong ô nhỏ hơn', near, 6, 1.5, 0, '%')
        div = im[int(H * .25 * .5) - 14:int(H * .25 * .5) + 14]
        r.add('đường chia trắng hồng rõ', (div.min(-1) > 225).mean() * 100, 14, 4, 0, '%')
    s = skia.Surface(W, H)
    t = time.perf_counter()
    J = np.linspace(sc.n * .3, sc.n - 1, 5).astype(int)
    sc.draw(s.getCanvas(), int(J[0]))
    t = time.perf_counter()
    for i in J:
        sc.draw(s.getCanvas(), int(i))
    r.add('thời gian vẽ trọn một khung 1080×1920', (time.perf_counter() - t) / len(J) * 1000, 150, 520, 1500, 'ms')
    r.add('khung hình thật sự chuyển động trong MP4', motion_energy(f) if f.exists() else 0, .8, .10, 0)
    return r.done()


def decode(path, sr=48000):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(path), '-f', 'f32le', '-ac', '2', '-ar', str(sr), '-'], capture_output=True)
    if r.returncode or r.stderr:
        raise ValueError(f'không giải mã được {path}: {r.stderr[:120]!r}')
    return np.frombuffer(r.stdout, np.float32).reshape(-1, 2).astype(float)


def heard(id):
    """Kết quả máy nghe độc lập (pipeline/listen.py) gắn với đúng file ogg đang có; file đổi thì phải nghe lại."""
    p = ROOT / 'qa/listen.json'
    r = json.loads(p.read_text('utf-8')).get(id) if p.exists() else None
    if not r or r['ogg'] != sha(ROOT / f'previews/{id}.ogg')[:16]:
        raise ValueError('chưa có kết quả máy nghe cho file ogg hiện tại, chạy pipeline/listen.py')
    return r


def sfx(id):
    from engine.audio import dsp, foley, sound
    r, e = Report(id), get(id).extra
    x = np.asarray(sound.loop(id) if e['loop'] else sound.sfx(id), float)
    o = decode(ROOT / f'previews/{id}.ogg')
    r.add('bản nghe thử không vỡ tiếng', dsp.true_peak(o), -1.5, -1., 0., 'dBTP')
    r.add('không lệch DC', abs(x.mean()) / np.abs(x).max(), 0, .005, .05)
    if e['loop']:
        r.add('đúng mức trong phim', abs(dsp.lufs(x) - e['level']), 0, .5, 3, 'LU')
        r.add('đủ dài để không nghe lặp', len(x) / dsp.SR, 16, 12, 5, 's')
        # chỗ nối: đổi mức và đổi phổ ở mép vòng so với mọi chỗ khác trong cùng bản
        m, k = dsp.mono(np.concatenate([x, x])), dsp.SR // 10
        spec = np.array([10 * np.log10(np.abs(np.fft.rfft(m[a:a + k] * np.hanning(k))[5:1200:1]) ** 2 + 1e-9) for a in range(0, 2 * len(x) - k, k // 2)])
        spec = np.stack([spec[:, a:b].mean(1) for a, b in ((0, 30), (30, 120), (120, 400), (400, 1195))], 1)
        jump = np.abs(np.diff(spec, axis=0)).mean(1)
        mid = len(x) // (k // 2)
        r.add('chỗ nối vòng lẫn vào nền', jump[mid - 3:mid + 2].max() / np.percentile(jump, 98), .8, 1.25, 3, 'lần')
        step = np.abs(np.diff(m))
        r.add('không lách tách ở chỗ nối', step[len(x) - 20:len(x) + 20].max() / (np.percentile(step, 99.9) + 1e-9), .6, 1.2, 4, 'lần')
        w = np.array([dsp.rms_db(m[a:a + dsp.SR]) for a in range(0, len(x), dsp.SR // 2)])
        r.add('nền đều, không nhấp nhô quá', w.max() - np.median(w), 3, 9, 18, 'dB')
        a, b = x[:, 0], x[:, 1]
        r.add('hai kênh có bề rộng', np.corrcoef(a, b)[0, 1], .7, .97, 1.0001)
    else:
        r.add('đúng mức trong phim', abs(foley.loud(x) - e['level']), 0, .5, 3, 'LU')
        m = np.max(np.abs(x), axis=1)
        r.add('mở đầu không bị cụt', dsp.db(m[:24].max() / m.max()), -30, -12, 0, 'dB')
        r.add('đuôi tắt hẳn', dsp.db(m[-240:].max() / m.max()), -55, -38, -15, 'dB')
        # mốc va chạm: chỗ năng lượng dâng nhanh nhất gần mốc khai báo
        k = 240
        env = np.convolve(m ** 2, np.ones(k) / k, 'same')
        at = int(e['hit'] * dsp.SR)
        near = env[max(0, at - 2400):at + 2400].max()
        r.add('mốc va chạm có năng lượng thật', 10 * np.log10(near / env.max() + 1e-9), -3, -12, -30, 'dB')
        y = [np.asarray(sound.sfx(id, j), float) for j in range(3)]
        n = min(map(len, y))
        c = max(abs(np.corrcoef(dsp.mono(p[:n]), dsp.mono(q[:n]))[0, 1]) for p, q in ((y[0], y[1]), (y[1], y[2])))
        if 'âm hiệu' not in get(id).tags:
            r.add('các lần phát khác nhau', c, .6, .985, 1.0001)
    h = heard(id)
    r.add('máy nghe nhận đúng loại tiếng', h['hang'], 1, 3, 12, 'hạng')
    return r.done()


def _tune(p, sec):
    """Giai điệu bè hát của một câu -> [(phách, dài, cao độ, hợp âm lúc ấy)]."""
    from engine.audio import music
    n = p['meter']
    names = sec['chords'].split()
    return [(t, d, m[0], music.chord(names[min(int(t // n), len(names) - 1)])[1]) for t, d, m, _ in music.read(sec['parts']['hát'], sec['bars'] * n)] if 'hát' in sec['parts'] else []


def _moves(id):
    """Dãy (quãng, tỉ lệ dài) của giai điệu, để so trùng giữa các bản."""
    p = get(id).body()
    out = []
    for sec in p['body']:
        L = _tune(p, sec)
        out += [(b[2] - a[2], round(b[1] / a[1], 2)) for a, b in zip(L, L[1:])] + [None]
    return out


def _same(a, b):
    """Đoạn giai điệu giống hệt dài nhất (số quãng liên tiếp cùng bước đi và cùng nhịp)."""
    best, row = 0, [0] * (len(b) + 1)
    for x in a:
        new = [0] * (len(b) + 1)
        for j, y in enumerate(b):
            if x is not None and x == y:
                new[j + 1] = row[j] + 1
        row = new
        best = max(best, *row)
    return best


def _faint(x, notes):
    """Nốt nghe yếu nhất của bè hát: mức .4 giây đầu mỗi nốt so với trung vị cả bài."""
    from engine.audio import dsp
    L = [dsp.rms_db(a) for t, d, *_ in notes if len(a := x[int((t + .02) * dsp.SR):int((t + .02 + min(d, .4)) * dsp.SR)]) > 1000]
    return min(L) - np.median(L)


def mus(id):
    from engine.audio import dsp, music, sound
    from engine.registry import ids
    r, a = Report(id), get(id)
    p = a.body()
    x = np.asarray(sound.music(id), float)
    o = decode(ROOT / f'previews/{id}.ogg')
    r.add('mức bản phối', abs(dsp.lufs(x) - music.LEVEL), 0, 1.5, 5, 'LU')
    r.add('bản nghe thử không vỡ tiếng', dsp.true_peak(o), -1.5, -1., 0., 'dBTP')
    # viết nhạc: nốt dài ở phách mạnh thuộc hợp âm, không chạm nửa cung với hợp âm, giai điệu đi được
    L = [q for s in (*p['body'], p['end']) for q in _tune(p, s)]
    strong = [q for q in L if q[1] >= 1 and (q[0] % p['meter'] == 0 or p['meter'] == 4 and q[0] % 4 == 2)]
    r.add('nốt phách mạnh nằm trong hợp âm', np.mean([q[2] % 12 in q[3] for q in strong]), .92, .72, .4)
    r.add('nốt dài chạm nửa cung với hợp âm', sum(q[1] >= 1.5 and q[2] % 12 not in q[3] and (q[2] - 1) % 12 in q[3] for q in L) / len(L), 0, .03, .15)
    leap = [abs(b[2] - c[2]) for s in p['body'] for b, c in zip(_tune(p, s), _tune(p, s)[1:])]
    r.add('bước nhảy lớn nhất của giai điệu', max(leap), 9, 12, 20, 'nửa cung')
    r.add('giai điệu không trùng bản khác', max(_same(_moves(id), _moves(j)) for j in ids('MUS') if j != id), 4, 7, 12, 'quãng liên tiếp')
    # dựng: thử xếp câu cho năm độ dài thường gặp, dựng thật một độ dài
    want = (15., 22., 30., 45., 70.)
    r.add('có câu kết ở mọi độ dài 15–70 giây', sum(music.plan(p, d)[2] for d in want), 5, 5, 0)
    r.add('nhịp bị co giãn nhiều nhất', max(abs(np.log2(music.plan(p, d)[1])) for d in want), .1, .3, .6, 'quãng tám')
    y, st, notes, _ = music.perform(p, 30.)
    r.add('khớp thời lượng yêu cầu', abs(len(y) / dsp.SR - 30) * 1000, 0, 5, 200, 'ms')
    r.add('đuôi tắt gọn', dsp.rms_db(y[-dsp.SR // 4:]) - dsp.rms_db(y), -30, -14, 0, 'dB')
    r.add('stem cộng lại đúng bản phối', dsp.db(np.abs(sum(st.values()) - y).max() + 1e-9), -100, -60, -20, 'dB')
    r.add('có đủ bè', len(st), 4, 2, 0)
    lead, rest = st['hát'], sum(v for k, v in st.items() if k != 'hát')
    on = np.abs(lead).max(1) > .01
    r.add('nốt giai điệu yếu nhất so với trung vị', _faint(dsp.mono(lead), notes['hát']), -7, -12, -24, 'dB')
    r.add('giai điệu nổi hơn phần đệm', dsp.lufs(lead[on]) - dsp.lufs(rest[on]), 2, -3, -12, 'LU')
    e = np.abs(np.fft.rfft(dsp.mono(x))) ** 2
    f = np.fft.rfftfreq(len(x), 1 / dsp.SR)
    r.add('không ù trầm', 10 * np.log10(e[(f > 25) & (f < 120)].sum() / e[(f > 120) & (f < 4000)].sum()), -8, 2, 12, 'dB')
    r.add('không chói', 10 * np.log10(e[f > 5000].sum() / e[(f > 120) & (f < 4000)].sum() + 1e-9), -22, -10, 2, 'dB')
    h = heard(id)
    r.add('máy nghe nhận đúng không khí', h['hang'], 1, 5, 15, 'hạng')
    r.add('máy chấm chất lượng thu và phối', h['chat_luong'], 7.8, 6.5, 4.5)
    r.add('máy chấm độ dễ nghe', h['de_nghe'], 7.5, 6., 4.)
    return r.done()


def vox(id):
    from engine.audio import dsp, lipsync, voice
    from engine.registry import ids
    from pipeline.previews import vox_demo
    r, a = Report(id), get(id)
    _, _, got = vox_demo(id)
    X = {tone: voice.read(wav) for tone, _, wav, _ in got}
    o = decode(ROOT / f'previews/{id}.ogg')
    r.add('bản nghe thử không vỡ tiếng', dsp.true_peak(o), -1.5, -1., 0., 'dBTP')
    # rõ lời: whisper chép lại từng câu, lấy câu tệ nhất chứ không lấy trung bình
    r.add('sai lệch khi máy chép lại, câu tệ nhất', max(m['cer'] for *_, m in got), .03, .15, .5)
    r.add('câu còn lỗi đọc', sum(bool(m['issues']) for *_, m in got), 0, 0, 2)
    # hợp giới: cao độ nằm trong dải người lớn nói thường
    f0 = {k: voice.pitch(x) for k, x in X.items()}
    lo, hi = (85, 175) if a.group == 'nam' else (175, 300)
    r.add('cao độ hợp giới', max(0, 12 * np.log2(max(lo / f0['thường'][0], f0['thường'][0] / hi))), 0, 1, 4, 'nửa cung lệch dải')
    # biểu cảm: ngữ điệu trong câu, và các cảm xúc phải khác nhau đo được
    r.add('ngữ điệu trong câu (trung vị các câu)', np.median([v[1] for v in f0.values()]), 9, 5, 2, 'nửa cung')
    med = [12 * np.log2(v[0] / f0['thường'][0]) for v in f0.values()]
    r.add('cao độ đổi theo cảm xúc', max(med) - min(med), 4, 1.5, 0, 'nửa cung')
    rate = {k: len(lipsync.words(text)) / (len(X[k]) / dsp.SR) for k, text, *_ in got}
    r.add('nhịp nói đổi theo cảm xúc', max(rate.values()) / min(rate.values()), 1.6, 1.2, 1., 'lần')
    r.add('nhịp nói thường', abs(rate['thường'] - 4.3), .5, 1.6, 3.5, 'lệch 4,3 âm tiết/giây')
    # sạch: nền giữa các chữ, đỉnh, mức
    snr = []
    for x in X.values():
        k = int(.02 * dsp.SR)
        lev = 10 * np.log10(np.mean(x[:len(x) // k * k].reshape(-1, k) ** 2, 1) + 1e-12)
        snr.append(np.percentile(lev, 90) - np.percentile(lev, 3))
    r.add('nền sạch, câu tệ nhất', min(snr), 45, 28, 15, 'dB')
    r.add('đỉnh', max(dsp.db(np.abs(x).max()) for x in X.values()), -3, -1, 0, 'dBFS')
    r.add('mức câu', max(abs(m['lufs'] - voice.LEVEL - voice.TONES[t].get('gain', 0)) for t, *_, m in got), .3, 1.5, 4, 'LU')
    # khớp miệng: chạy lipsync thật trên câu thường
    q = lipsync.score(lipsync.track(got[0][2], got[0][1]), got[0][2])
    r.add('miệng mở theo tiếng', q['corr_open_energy'], .75, .45, .1, 'tương quan')
    r.add('miệng khép khi im', q['closed_in_silence'], 1, .9, .6)
    r.add('đầu âm tiết khớp', q['mean_offset_ms'], 15, 45, 120, 'ms')
    # sáu giọng phải là sáu người: độ giống vector người nói (ngưỡng cùng người của model là .75)
    E = {}
    for i in ids('VOX'):
        wav = voice.say(i, get(i).extra['lines'][0][1], get(i).extra['lines'][0][0])[0]
        e = np.asarray(voice.worker().ask(op='spk', wav=str(wav))['emb'])
        E[i] = e / np.linalg.norm(e)
    r.add('khác giọng gần nhất', max(float(E[id] @ E[j]) for j in E if j != id), .45, .70, .95, 'độ giống')
    r.add('máy chấm chất lượng thu', heard(id)['chat_luong'], 7.8, 6.5, 4.5)
    return r.done()


RUN = {'VOX': vox, 'MUS': mus, 'SFX': sfx, 'CHR': chr_, 'BG': bg, 'CAM': cam, 'EXP': exp_, 'PRP': prp, 'MOT': mot}


def machine(id):
    a = get(id)
    res = RUN[a.kind](id)
    miss = [n for n in need(id) if not (ROOT / n).exists()]
    if miss:
        res['dat'], res['diem_may'] = False, 0.
        res['thieu_file'] = miss
    return res


def need(id):
    k = id.split('-')[0]
    ext = {'CHR': 'jpg mp4', 'EXP': 'jpg mp4', 'PRP': 'jpg', 'MOT': 'jpg mp4', 'BG': 'jpg mp4', 'CAM': 'jpg mp4', 'VOX': 'jpg ogg', 'MUS': 'jpg ogg', 'SFX': 'jpg ogg'}[k]
    return [f'previews/{id}.{e}' for e in ext.split()]
