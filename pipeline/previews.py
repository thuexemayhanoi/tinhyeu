"""Dựng preview thật của từng tài sản bằng chính engine: JPG nhiều khung + MP4 ngắn (hình), OGG (tiếng)."""
import math
from pathlib import Path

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


def expression(id, dur=3.0):
    """Cận mặt cả hai người: từ bình yên chuyển sang biểu cảm rồi giữ, để thấy chuyển tiếp thật."""
    base = dict(face=dict(mc=.35))
    r = {'A': Role('CHR-001', 300, 1, h=700, moods=[(0, base), (.5, id)]), 'B': Role('CHR-002', 780, -1, h=700, moods=[(0, base), (.5, id)], seed='b')}
    return Scene(STUDIO, dur, r, cams=[], fps=30)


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
