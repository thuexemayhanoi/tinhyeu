"""Dựng preview thật của từng tài sản bằng chính engine: JPG nhiều khung + MP4 ngắn (hình), OGG (tiếng)."""
import math
import subprocess
from pathlib import Path

import numpy as np
import skia

from engine import render
from engine.body import Light
from engine.draw import Pen, lerp, lin, rad
from engine.registry import get
from engine.stage import H, TALL, W, X0, X1, Y0, Y1, Cam, Layer, Role, Scene


def _studio(top='#fbe9dc', bot='#f3cfc4', floor='#e9b9ac', light=None):
    def still(g):
        g.rect(X0, Y0, X1 - X0, Y1 - Y0, lin((0, 0), (0, 1500), (0, top), (1, bot)))
        g.circle(540, 800, 760, rad((540, 800), 760, (0, '#fff8ee', .85), (1, '#fff8ee', 0)))
        g.rect(X0, 1392, X1 - X0, Y1 - 1392, lin((0, 1392), (0, 1920), (0, floor), (1, '#d69c94')))
        g.rect(X0, 1386, X1 - X0, 9, '#ffffff', a=.35)
    return dict(id='phong-thu', layers=[Layer(1., still)], ground=1500, light=light or Light(), vignette=.12)


STUDIO = _studio()
HEAD = Cam(540, 770, 2.25)


def sheet(scene, picks, path, crop=None, cols=None, w=330, labels=None, cam=None):
    """Ghép nhiều khung hình thật vào một tờ JPG. crop = (x, y, rộng, cao) trên khung 1080×1920."""
    cols = cols or len(picks)
    cx, cy, cw, ch = crop or (0, 0, W, H)
    h = int(w * ch / cw)
    rows = -(-len(picks) // cols)
    out = skia.Surface(cols * w + (cols - 1) * 4, rows * h + (rows - 1) * 4)
    c = out.getCanvas()
    c.clear(0xffffffff)
    smp = skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear)
    for j, i in enumerate(picks):
        img = render.frame(scene, i, min(1., w * 1.25 / cw)).makeImageSnapshot()
        k = img.width() / W
        x, y = (j % cols) * (w + 4), (j // cols) * (h + 4)
        c.drawImageRect(img, skia.Rect.MakeXYWH(cx * k, cy * k, cw * k, ch * k), skia.Rect.MakeXYWH(x, y, w, h), smp)
        g = Pen(c)
        s = labels[j] if labels else f'{i / scene.fps:.2f}s'
        if s:
            g.rect(x + 4, y + 4, 9 + 7.2 * len(s), 19, '#2f2a3d', r=6, a=.72)
            g.text(s, x + 9, y + 18, 12.5, '#ffffff')
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    out.makeImageSnapshot().save(str(path), skia.kJPEG, 84)


class Fixed(Scene):
    """Cảnh với một máy quay cố định, dùng cho preview."""
    view = Cam()

    def cam(self, i):
        return self.view


class Follow(Scene):
    """Máy quay bám ngang theo nhóm nhân vật (preview động tác đi)."""
    zoom = 1.

    def cam(self, i):
        F = self.frames[i]
        x = sum(S.x for S in F.S.values()) / len(F.S)
        return Cam(x if self.follow else 540, 1080, self.zoom)
    follow = False


def _lines(g):
    """Vạch sàn để mắt thấy bàn chân có trượt hay không."""
    for x in range(-1600, 6000, 120):
        g.line([(x, 1500), (x - 40, 1640)], 4, '#ffffff', a=.35)


WALKROOM = dict(STUDIO, id='phong-thu-vach', layers=[Layer(0., STUDIO['layers'][0].still), Layer(1., None, lambda g, t: _lines(g))])
BENCH, TABLE = ('PRP-019', dict(w=560)), ('PRP-020', dict(front=True))
FURN = {'MOT-006': 'ghế', 'MOT-007': 'ghế', 'MOT-008': 'ghế', 'MOT-023': 'bàn', 'MOT-024': '', 'MOT-027': 'bàn', 'MOT-032': 'băng'}


def motion(id, dur=None):
    """Động tác đơn: Đậu (quay phải) và Mây (quay trái, tức bản soi gương) cùng diễn. Động tác đôi: hai người diễn với nhau."""
    b = get(id).body
    kind = FURN.get(id, '')
    if b.get('pair'):
        dur = dur or max(3.2, b['dur'] if 'gait' not in b['A'] else 3.2)
        gait = 'gait' in b['A']
        r = {'A': Role('CHR-001', 380, 1, moves=[(0, id)]), 'B': Role('CHR-002', 700, -1, moves=[(0, id)], seed='b')}
        s = Follow(WALKROOM if gait else STUDIO, dur, r, items=[('PRP-019', 540, dict(w=640))] if kind == 'băng' else [])
        s.follow, s.zoom = gait, 1.
        return s
    if 'gait' in b:
        dur = dur or min(3.2, max(2.2, 1.9 / b['speed']))
        r = {'A': Role('CHR-001', 200, 1, moves=[(0, id, dict(hot=True))]), 'B': Role('CHR-002', 640, 1, moves=[(0, id, dict(hot=True, speed=b['speed'] / .9))], seed='b')}
        s = Follow(WALKROOM, dur, r)
        s.follow = True
        return s
    dur = dur or max(2.4, b['dur'] + (.6 if not b['loop'] else 0))
    seat = b['base'].get('seat', 205.)
    items = []
    if kind == 'ghế':
        off = .115 * TALL if id in ('MOT-006', 'MOT-007') else 0
        items = [('PRP-021', 250 - off + 8, dict(face=1, s=seat / 205)), ('PRP-021', 830 + off * .9 - 8, dict(face=-1, s=seat / 205))]
    if kind == 'bàn':
        items = [('PRP-021', 150, dict(face=1)), ('PRP-021', 930, dict(face=-1)), ('PRP-020', 340, dict(mid=True, s=.98)), ('PRP-020', 750, dict(mid=True, s=.98))]
        return Follow(STUDIO, dur, {'A': Role('CHR-001', 155, 1, moves=[(0, id)]), 'B': Role('CHR-002', 925, -1, moves=[(0, id)], seed='b')}, items=items)
    return Follow(STUDIO, dur, {'A': Role('CHR-001', 250, 1, moves=[(0, id)]), 'B': Role('CHR-002', 830, -1, moves=[(0, id)], seed='b')}, items=items)


# ── ghi preview ra file ──
OUT = Path(__file__).resolve().parents[1] / 'previews'
NIGHT = Light(dx=.7, dy=-.6, rim='#bcd0ff', rim_k=.7, tint=(.74, .77, .97), lift=.10, shadow='#0d1230', shadow_a=.40, halo='#8fa4ff', halo_a=.16)


def clip(scene, id, crf=27, scale=.4):
    """MP4 ngắn không tiếng, một luồng, dành cho preview."""
    p = OUT / f'{id}.mp4'
    if not scene.frames:
        scene.bake()
    render._segment(scene, 0, scene.n, p, scale, crf, 'medium')
    return p


def _canvas(w, h, bg):
    s = skia.Surface(w, h)
    s.getCanvas().clear(0xff000000)
    g = Pen(s.getCanvas(), 1.1)
    g.rect(0, 0, w, h, bg)
    return s, g


def _save(s, id):
    p = OUT / f'{id}.jpg'
    s.makeImageSnapshot().save(str(p), skia.kJPEG, 86)
    return p


def make_chr(id):
    from engine import body, rig
    sp = get(id).body
    s, g = _canvas(1640, 1230, '#f3e4d6')
    for i, (y, a) in enumerate(((0, 0), (45, .9), (90, -.8), (180, 0), (-45, .3))):
        S = rig.solve(sp['build'], dict(yaw=y, turn=0), 170 + i * 325, 690, 600)
        A = body.Actor(sp, S, dict(mc=.6, acc=a), Light(), .4)
        A.shadow(g, 690)
        A.draw(g)
        g.text(('chính diện', '3/4', 'ngang', 'sau lưng', '3/4 trái')[i], 60 + i * 325, 748, 20, '#5a4a52')
    for i, (e, L, bg) in enumerate((('EXP-003', Light(), '#ffe9d8'), ('EXP-015', Light(), '#ffdcd4'), ('EXP-010', Light(), '#dfe6f2'), ('EXP-005', NIGHT, '#1d2547'), ('EXP-002', NIGHT, '#1d2547'))):
        x = 4 + i * 328
        g.c.save()
        g.c.clipRect(skia.Rect.MakeXYWH(x, 760, 320, 460))
        g.rect(x, 760, 320, 460, bg)
        S = rig.solve(sp['build'], dict(yaw=28, turn=-6), x + 160, 1560, 860)
        body.Actor(sp, S, {**get(e).body['face']}, L, .4).draw(g)
        g.c.restore()
    jpg = _save(s, id)
    return [jpg, clip(acting(id), id)]


def acting(id):
    return Follow(STUDIO, 4.2, {'A': Role(id, 540, 1, moods=[(0, 'EXP-001'), (1.4, 'EXP-003'), (2.8, 'EXP-005')], moves=[(0, 'MOT-010' if id == 'CHR-001' else 'MOT-011'), (3.0, 'MOT-001')])})


def feeling(id):
    base = dict(face=dict(mc=.35))
    r = {'A': Role('CHR-001', 392, 1, h=760, moods=[(0, base), (.4, id)]), 'B': Role('CHR-002', 690, -1, h=760, moods=[(0, base), (.4, id)], seed='b')}
    v = Fixed(STUDIO, 2.4, r)
    v.view = Cam(540, 960, 1.72)
    return v


def make_exp(id):
    v = feeling(id)
    n = v.fps
    sheet(v.bake(), [int(.25 * n), int(.60 * n), int(.95 * n), int(2.1 * n)], OUT / f'{id}.jpg', crop=(0, 560, 1080, 880), cols=4, w=520,
          labels=['bình thường', 'đang chuyển', f'{id} · {get(id).name}', 'giữ 1,7 s'])
    return [OUT / f'{id}.jpg', clip(v, id, scale=.34)]


def bbox(draw, L=None, t=1.1, **kw):
    """Khung bao phần mực thật của một đạo cụ, đơn vị gốc của nó."""
    s = skia.Surface(1400, 1400)
    s.getCanvas().clear(0)
    g = Pen(s.getCanvas(), t)
    with g.at(700, 900):
        draw(g, t, L or Light(), **kw)
    a = s.makeImageSnapshot().toarray()[..., 3] > 200
    ys, xs = np.where(a.any(1))[0], np.where(a.any(0))[0]
    return (xs[0] - 700, ys[0] - 900, xs[-1] - 700, ys[-1] - 900) if len(xs) else (0, 0, 1, 1)


def using(id):
    """Nhân vật dùng thật đạo cụ: cầm bằng IK, hoặc đứng cạnh để so tỉ lệ."""
    if get(id).body['grip'] == 'tay':
        mv = {'PRP-003': 'MOT-025', 'PRP-004': 'MOT-017'}.get(id)
        r = Role('CHR-002', 420, 1, moves=[(0, mv or 'MOT-001')], props=[] if mv else [(0, 99, 'r', id, {})], pose=None if mv else dict(rx=.135, ry_=-.055, rz=.0, rk=15., rw=1., rs_='hold'))
        sc = Fixed(STUDIO, 1.4, {'A': r})
        sc.view = Cam(520, 1000, 1.45)
    else:
        sc = Fixed(STUDIO, 1.4, {'A': Role('CHR-001', 250, 1)}, items=[(id, 700, {})])
        sc.view = Cam(540, 1040, 1.)
    return sc


def make_prp(id):
    """Ba ô: vật đặt riêng ban ngày, ban đêm, và khi nhân vật dùng thật (cầm bằng IK hoặc đứng cạnh để so tỉ lệ)."""
    from engine import body
    b = get(id).body
    s, g = _canvas(1500, 620, '#f3ddd0')
    x0, y0, x1, y1 = bbox(b['draw'])
    k = min(410 / (x1 - x0), 500 / (y1 - y0), 3.2)
    for j, (L, bg) in enumerate(((Light(), '#f6e2d5'), (NIGHT, '#232b52'))):
        g.c.save()
        g.c.clipRect(skia.Rect.MakeXYWH(j * 500, 0, 498, 620))
        g.rect(j * 500, 0, 498, 620, bg)
        with g.at(j * 500 + 250 - k * (x0 + x1) / 2, 325 - k * (y0 + y1) / 2, 0, k):
            b['draw'](g, 1.1 + j * .7, L)
        g.c.restore()
    img = render.frame(using(id).bake(), 36, .62).makeImageSnapshot()
    kx = 498 / img.width()
    g.c.save()
    g.c.clipRect(skia.Rect.MakeXYWH(1002, 0, 498, 620))
    g.c.drawImageRect(img, skia.Rect.MakeXYWH(1002, -110, 498, img.height() * kx), skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear))
    g.c.restore()
    g.text(f'{id} · {get(id).name}', 14, 30, 21, '#2f2a3d')
    return [_save(s, id)]


def make_mot(id):
    sc = motion(id).bake()
    n = 8
    sheet(sc, [int((j + .35) * sc.n / n) for j in range(n)], OUT / f'{id}.jpg', crop=(0, 320, 1080, 1290), cols=4, w=380)
    return [OUT / f'{id}.jpg', clip(sc, id)]


class Pan(Scene):
    """Máy quay lia ngang và đẩy nhẹ qua bối cảnh để lộ thị sai giữa các lớp."""
    path = None

    def cam(self, i):
        return self.path(i / max(1, self.n - 1))


def place(id, dur=3.):
    r = {'A': Role('CHR-001', 420, 1, moves=[(0, 'MOT-001')], moods=[(0, 'EXP-002')], looks=[(0, 'B')]), 'B': Role('CHR-002', 830, -1, moves=[(0, 'MOT-001')], moods=[(0, 'EXP-005')], looks=[(0, 'A')], seed='b')}
    s = Pan(id, dur, r)
    s.path = lambda u: Cam(lerp(150, 1090, u * u * (3 - 2 * u)), 960, 1 + .10 * math.sin(math.pi * u))
    return s


def make_bg(id):
    """Bốn khung: đứng trống người, toàn cảnh có hai người, lia hết trái và cận cảnh nền mờ. MP4 lia ngang."""
    sc = place(id).bake()
    out = skia.Surface(4 * 432 + 12, 768)
    c = out.getCanvas()
    c.clear(0xffffffff)
    smp = skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear)
    for j, (v, empty, s) in enumerate(((Cam(620), True, 'trống'), (Cam(620), False, 'toàn cảnh'), (Cam(150), True, 'lia hết trái'), (Cam(620, 830, 1.75, 0, 1.), False, 'cận, nền mờ'))):
        q = skia.Surface(540, 960)
        k = q.getCanvas()
        k.clear(0xff000000)
        k.scale(.5, .5)
        if empty:
            sc.back.draw(k, v, 1.2)
            sc.back.draw(k, v, 1.2, front=True)
        else:
            sc.draw(k, 36, v)
        x = j * 436
        c.drawImageRect(q.makeImageSnapshot(), skia.Rect.MakeXYWH(x, 0, 432, 768), smp)
        g = Pen(c)
        g.rect(x + 4, 4, 14 + 9.6 * len(s), 26, '#2f2a3d', r=7, a=.72)
        g.text(s, x + 12, 23, 16, '#ffffff')
    return [_save(out, id), clip(sc, id, crf=29, scale=.36)]


def shot(id, dur=None):
    """Cảnh thử đúng công dụng của từng camera / chuyển cảnh."""
    A, B = 'CHR-001', 'CHR-002'
    two = lambda ma='MOT-001', mb='MOT-001', ea='EXP-002', eb='EXP-005', xa=330, xb=750: {
        'A': Role(A, xa, 1, moves=[(0, ma)], moods=[(0, ea)], looks=[(0, 'B')]), 'B': Role(B, xb, -1, moves=[(0, mb)], moods=[(0, eb)], looks=[(0, 'A')], seed='b')}
    n = int(id[-3:])
    if n == 1:
        return Scene('BG-009', dur or 4., two(), cams=[(0, id)])
    if n == 2:
        return Scene('BG-002', dur or 4., two('MOT-010', 'MOT-011', 'EXP-009', 'EXP-004'), cams=[(0, id)])
    if n == 3:
        return Scene('BG-005', dur or 3.6, {'B': Role(B, 540, 1, moods=[(0, 'EXP-012')], moves=[(0, 'MOT-001')])}, cams=[(0, id)])
    if n == 4:
        return Scene('BG-018', dur or 4., {'A': Role(A, 420, 1, moves=[(0, 'MOT-028')]), 'B': Role(B, 720, 1, moves=[(0, 'MOT-028')], seed='b')}, cams=[(0, id)])
    if n == 5:
        return Scene('BG-014', dur or 3.6, two(ea='EXP-005', eb='EXP-002', xa=250, xb=860), cams=[(0, id)])
    if n == 6:
        return Scene('BG-010', dur or 4.2, {'A': Role(A, 640, -1, moods=[(0, 'EXP-011')], moves=[(0, 'MOT-001'), (1.2, 'MOT-014')])}, cams=[(0, id)])
    if n == 7:
        return Scene('BG-020', dur or 3.4, {'A': Role(A, 420, 1, moods=[(0, 'EXP-024')], moves=[(0, 'MOT-001')])}, cams=[(0, id)])
    if n == 8:
        return Scene('BG-016', dur or 3., two('MOT-013', 'MOT-012', 'EXP-016', 'EXP-015', 320, 770), cams=[(0, id)])
    if n == 9:
        return Scene('BG-007', dur or 2.6, {'A': Role(A, 540, 1, moods=[(0, 'EXP-001'), (.5, 'EXP-008')], moves=[(0, 'MOT-001')])}, cams=[(0, id)])
    if n == 10:
        return Scene('BG-004', dur or 3., two(), cams=[(0, 'CAM-002'), (.8, id)])
    if n == 11:
        return Scene('BG-018', dur or 3., two(), cams=[(0, 'CAM-002'), (.7, id)])
    b = Scene('BG-005', dur or 4., {'B': Role(B, 540, -1, moods=[(0, 'EXP-024')], moves=[(0, 'MOT-019')], seed='b')})
    return Scene('BG-006', dur or 4., {'A': Role(A, 540, 1, moods=[(0, 'EXP-002')], moves=[(0, 'MOT-019')])}, cams=[(0, 'CAM-001'), (.6, id, dict(other=b))])


def make_cam(id):
    sc = shot(id).bake()
    n = 6
    sheet(sc, [int((j + .5) * sc.n / n) for j in range(n)], OUT / f'{id}.jpg', cols=n, w=280)
    return [OUT / f'{id}.jpg', clip(sc, id, crf=28, scale=.38)]


def ogg(x, path, rate='64k'):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', '48000', '-ac', '2', '-i', '-', '-c:a', 'libopus', '-b:a', rate, '-map_metadata', '-1', '-fflags', '+bitexact', str(path)],
                   input=np.asarray(x, np.float32).tobytes(), check=True)
    return path


def panel(x, path, title, sub, marks=(), w=960, h=430, rows=None, top=12000):
    """Ảnh kiểm âm: sóng, phổ mel, mốc va chạm. rows: [(nhãn, mảng)] để vẽ thêm từng bè."""
    from engine.audio import dsp
    m = dsp.mono(np.asarray(x, float))
    n, dur = len(m), len(m) / dsp.SR
    s = skia.Surface(w, h)
    c = s.getCanvas()
    c.clear(0xfffff6ee)
    g = Pen(c)
    g.text(title, 18, 32, 22, '#3a2f45')
    g.text(sub, 18, 54, 13, '#8a7a90', 'thuong')
    X = lambda t: 18 + (w - 36) * t / dur
    y0, hh = 112, 42
    g.rect(18, y0 - hh, w - 36, 2 * hh, '#ffffff', r=8)
    k = w - 36
    seg = np.array_split(np.abs(m), k)
    pk = np.array([a.max() if len(a) else 0 for a in seg]) / (np.abs(m).max() + 1e-9)
    for i, v in enumerate(pk):
        g.rect(18 + i, y0 - hh * .95 * v, 1, max(1, 2 * hh * .95 * v), '#e8607f')
    N, hop = 2048, max(256, n // k)
    f = np.arange(0, max(1, n - N), hop)
    P = np.abs(np.fft.rfft(np.pad(m, (0, N))[f[:, None] + np.arange(N)] * np.hanning(N), axis=1)) ** 2
    fr = np.fft.rfftfreq(N, 1 / dsp.SR)
    y1, hs = 168, h - 168 - 30 - (18 * len(rows) if rows else 0)
    ed = np.geomspace(50, top, hs + 1)
    M = np.stack([P[:, max(0, np.searchsorted(fr, a) - 1):np.searchsorted(fr, b) + 1].mean(1) for a, b in zip(ed, ed[1:])], 1)
    D = 10 * np.log10(M + 1e-12)
    D = np.clip((D - D.max() + 72) / 72, 0, 1)
    lut = np.array([[255, 255, 255], [255, 225, 214], [244, 130, 140], [150, 62, 128], [46, 24, 78]], float)
    u = D.T[::-1] * 4
    lo = np.minimum(u.astype(int), 3)
    rgb = lut[lo] + (lut[lo + 1] - lut[lo]) * (u - lo)[..., None]
    im = np.dstack([rgb, np.full(rgb.shape[:2], 255.)]).astype(np.uint8)
    c.drawImageRect(skia.Image.fromarray(np.ascontiguousarray(im), skia.kRGBA_8888_ColorType), skia.Rect.MakeXYWH(18, y1, w - 36, hs), skia.SamplingOptions(skia.FilterMode.kLinear))
    for hz, name in ((100, '100'), (1000, '1k'), (5000, '5k')):
        y = y1 + hs * (1 - np.log(hz / 50) / np.log(top / 50))
        g.text(name, w - 48, y + 4, 11, '#6b5a7a', 'thuong')
    for t in marks:
        g.rect(X(t) - .75, y0 - hh - 4, 1.5, 2 * hh + 8, '#2f8f8a')
    step = next(q for q in (.1, .25, .5, 1, 2, 5, 10, 20) if dur / q <= 12)
    for j in range(int(dur / step) + 1):
        g.text(f'{j * step:g}s', X(j * step), y1 + hs + 16, 11, '#8a7a90', 'thuong')
    for j, (name, a) in enumerate(rows or ()):
        y = y1 + hs + 30 + 18 * j
        b = np.array([np.sqrt(np.mean(q ** 2)) if len(q) else 0 for q in np.array_split(dsp.mono(np.asarray(a, float)), k // 3)])
        for i, v in enumerate(b / (b.max() + 1e-9)):
            g.rect(18 + 3 * i, y + 13 - 13 * v ** .6, 3, max(.5, 13 * v ** .6), '#8fb8a8')
        g.text(name, 22, y + 11, 11, '#3a2f45')
    return _save(s, path.stem)


def sfx_demo(id):
    """Bản nghe thử: tiếng rời phát theo các mốc `demo` với biến thể khác nhau; âm nền phát 4 giây cuối rồi 4 giây đầu để nghe chỗ nối."""
    from engine.audio import dsp, sound
    a = get(id)
    if a.extra['loop']:
        x = sound.loop(id)
        k = 4 * dsp.SR
        return np.concatenate([x[-k:], x[:k]]), [4.]
    L = [sound.sfx(id, j) for j in range(len(a.extra['demo']))]
    n = max(int(t * dsp.SR) + len(x) for t, x in zip(a.extra['demo'], L))
    out = np.zeros((n + 4800, 2))
    for t, x in zip(a.extra['demo'], L):
        dsp.add(out, x, int(t * dsp.SR))
    return out, [t + a.extra['hit'] for t in a.extra['demo']]


def make_sfx(id):
    from engine.audio import dsp, foley
    a = get(id)
    x, marks = sfx_demo(id)
    y = x * min(dsp.undb(-18 - foley.loud(x)), .7 / np.abs(x).max())                # nghe thử để to hơn mức dùng thật trong phim
    what = 'âm nền lặp, vạch xanh là chỗ nối vòng' if a.extra['loop'] else 'vạch xanh là mốc va chạm'
    p = panel(x, OUT / f'{id}.jpg', f'{id}  {a.name}', f"{a.use}  ·  mức trong phim {a.extra['level']} LUFS  ·  {what}", marks)
    return [p, ogg(y, OUT / f'{id}.ogg')]


def make_mus(id):
    from engine.audio import dsp, music
    a = get(id)
    x, st, _, _ = music.perform(a.body())
    p = panel(x, OUT / f'{id}.jpg', f'{id}  {a.name}', f"{a.group}  ·  {a.extra['key']}, {a.extra['bpm']} nhịp/phút, {a.extra['meter']}/4  ·  {a.use}", h=430 + 18 * len(st), rows=list(st.items()), top=9000)
    y = dsp.limiter(x, -3.)[0]                                         # chừa chỗ cho đỉnh vọt khi nén 48 kbps
    return [p, ogg(y, OUT / f'{id}.ogg', '48k')]


def vox_demo(id):
    """Bản nghe thử giọng: từng câu của hồ sơ nối nhau, nghỉ .5 giây. Trả (tiếng, mốc đầu câu, [(cảm xúc, câu, wav, siêu dữ liệu)])."""
    from engine.audio import dsp, voice
    got = [(tone, text, *voice.say(id, text, tone)) for tone, text in get(id).extra['lines']]
    parts, marks, t = [], [], .15
    for *_, wav, _ in got:
        x = voice.read(wav)
        parts.append((t, x))
        marks.append(t)
        t += len(x) / dsp.SR + .5
    out = np.zeros((int(t * dsp.SR), 2))
    for t, x in parts:
        dsp.add(out, dsp.stereo(x), int(t * dsp.SR))
    return out, marks, got


def make_vox(id):
    from engine.audio import dsp
    a = get(id)
    x, marks, got = vox_demo(id)
    rows = []
    for (tone, text, _, m), t0 in zip(got, marks):
        rows.append((f"{tone}: “{text}”   |   máy chép: “{m['heard']}”   |   {t0:.1f}s", np.zeros(900)))
    p = panel(x, OUT / f'{id}.jpg', f'{id}  {a.name}', f"{a.group}, {a.extra['region']}  ·  {a.use}", marks, h=430 + 18 * len(rows), rows=rows, top=9000)
    y = dsp.limiter(x * dsp.undb(-18 - dsp.lufs(x)), -3.)[0]
    return [p, ogg(y, OUT / f'{id}.ogg', '48k')]


MAKE = {'VOX': make_vox, 'MUS': make_mus, 'SFX': make_sfx, 'CHR': make_chr, 'BG': make_bg, 'CAM': make_cam, 'EXP': make_exp, 'PRP': make_prp, 'MOT': make_mot}


SCENE = {'CHR': acting, 'EXP': feeling, 'PRP': using, 'MOT': motion, 'BG': lambda id: place(id), 'CAM': lambda id: shot(id)}


def make(id):
    OUT.mkdir(exist_ok=True)
    return MAKE[id.split('-')[0]](id)
