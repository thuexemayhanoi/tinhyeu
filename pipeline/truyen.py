"""Dựng truyện ngắn không lời thoại (chữ trên hình + nhạc) từ kịch bản rất gọn ở truyen/TR-xxx.json.

    python -m pipeline.truyen xem  TR-001            # bảng khung hình + kiểm máy, chưa dựng phim
    python -m pipeline.truyen dung TR-001 [TR-013…]  # MP4 1080x1920 + JPG bìa + báo cáo đo ở truyen/bao_cao/
    python -m pipeline.truyen bai  TR-001            # kiểm bài đăng: 100–150 từ, 3–5 hashtag

Khuôn kịch bản:
  tr, ten, mo (chữ mở đầu, | là xuống dòng), nhac [[ID, từ cảnh, đến trước cảnh]], chot (câu chốt), bai (bài đăng), the [hashtag]
  canh [{bg, a, b, do, may, ke, noi, vat, chat, sfx, giay}]
    a, b   Đậu, Mây viết bằng chữ tắt: "250> ng m24 m21@2.5 e2 e8@1.2 n=B p7r fhearts@1-3"
           250> đứng ở x=250 quay phải (< là trái) · ng ngồi · m24 = MOT-024, @giây, *.5 là tốc độ đi, /1.6 là dừng đi sau 1.6 giây, +p1 đổi đạo cụ
           e2 = EXP-002 · n=B|cam|down|up|off hoặc n=800,700 nhìn · p7r cầm PRP-007 tay phải · f… ký hiệu quanh đầu
    do     đạo cụ đặt sẵn: tên bộ (BO) hoặc [ID, x, {…}]
    may    góc máy: "rong", "gan", "doi", "can A", "giat A", "lui A", "lia", "theo", "tay" hoặc danh sách [[giây, tên]]
    ke     lời kể trên thẻ chữ · noi [[ai, câu]] bong bóng thoại có nhép miệng · vat [kiểu, chữ hoặc [[giây, chữ]]] vật có chữ, đặt ở vat_x, vat_y
    giay   bỏ trống thì tính theo tốc độ đọc
"""
import json
import re
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
import skia

from engine import film, render
from engine.audio import dsp, mix, sound
from engine.draw import argb, face, smooth
from engine.registry import ROOT, get, write_json
from engine.stage import FPS, H, W

KICH, OUT, TOI_DA = ROOT / 'truyen', ROOT / 'out/truyen', 9.6e6
INK, DOC = '#2a2136', 15.                                                   # DOC: số ký tự người xem đọc mỗi giây
NGOI = {'sit': 1., 'Lx': .185, 'Rx': .170, 'Lz': .045, 'Rz': -.040, 'Lk': 10, 'Rk': 10}
BO = {
    'ban2': [['PRP-021', 250, {'face': 1}], ['PRP-021', 840, {'face': -1}], ['PRP-020', 545, {'mid': True, 's': .98}]],
    'coc2': [['PRP-007', 470, {'mid': True, 'y': -330}], ['PRP-007', 625, {'mid': True, 'y': -330, 'color': '#7fb7c9'}]],
    'coc1': [['PRP-007', 470, {'mid': True, 'y': -330}]],
    'banB': [['PRP-021', 840, {'face': -1}], ['PRP-020', 545, {'mid': True, 's': .98}]],
    'banA': [['PRP-021', 250, {'face': 1}], ['PRP-020', 545, {'mid': True, 's': .98}]],
    'ghe': [['PRP-019', 540, {}]],
}
MAY = {'rong': ('CAM-001', {'z': 1.03, 'z1': 1.12}), 'gan': ('CAM-001', {'z': 1.16, 'z1': 1.26, 'hold': .1}), 'doi': ('CAM-002', {}), 'can': ('CAM-003', {'z': 1.55, 'z1': 1.8}), 'giat': ('CAM-009', {'zs': [1.08, 1.35, 1.62, 1.9]}),
       'lui': ('CAM-006', {'z': 1.7}), 'lia': ('CAM-005', {'z': 1.6}), 'theo': ('CAM-004', {}), 'tay': ('CAM-008', {'k': .8})}


# ── nhạc lấy từ bản nghe thử có sẵn trong repo khi máy không có FluidSynth ──
def _ogg(i):
    import soundfile as sf
    x, sr = sf.read(ROOT / f'previews/{i}.ogg', always_2d=True)
    assert sr == dsp.SR, sr
    return np.repeat(x, 2, 1) if x.shape[1] == 1 else x


DAU = set()                                                                 # bản nhạc lấy phần đầu bài; các bản khác lấy phần cuối để rơi đúng câu kết


def _nhac(i, dur=None, seed=0):
    x, n = _ogg(i), round(dur * dsp.SR)
    if i in DAU:
        return dsp.fade(x[:n].copy(), .02, 1.2)
    e = np.abs(x).max(1)
    end = len(x) - int(np.argmax(e[::-1] > .004))
    a = max(0, end - n)
    return dsp.fade(x[a:a + n].copy(), .35, .3)


_vong = sound.loop
sound.music = _nhac
sound.loop = lambda i, seed=0: _ogg(i) if i in ('SFX-036', 'SFX-040') else _vong(i, seed)     # hai âm nền này vốn đọc bằng TTS


# ── đọc chữ tắt ──
def vai(chr_, s):
    r = dict(chr=chr_, x=540, face=1, moves=[], moods=[], looks=[], props=[], fx=[])
    for w in s.split():
        w, _, at = w.partition('@')
        t = [float(v) for v in at.split('-')] if at else [0.]
        if re.fullmatch(r'-?\d+[<>]', w):
            r['x'], r['face'] = float(w[:-1]), 1 if w[-1] == '>' else -1
        elif w == 'ng':
            r['pose'] = NGOI
        elif m := re.fullmatch(r'm(\d+)([<>])?(?:\*([\d.]+))?(?:/([\d.]+))?(?:\+p(\d+))?', w):
            o = {}
            if m[2]:
                o['face'] = 1 if m[2] == '>' else -1
            if m[3]:
                o['speed'] = float(m[3])
            if m[4]:
                o['stop'] = float(m[4])
            if m[5]:
                o['prop'] = f'PRP-{int(m[5]):03d}'
            r['moves'].append([t[0], f'MOT-{int(m[1]):03d}', o])
        elif m := re.fullmatch(r'e(\d+)', w):
            r['moods'].append([t[0], f'EXP-{int(m[1]):03d}'])
        elif w[:2] == 'n=':
            r['looks'].append([t[0], [float(v) for v in w[2:].split(',')] if ',' in w else w[2:]])
        elif m := re.fullmatch(r'p(\d+)([lr])', w):
            r['props'].append([t[0], t[1] if len(t) > 1 else 99., m[2], f'PRP-{int(m[1]):03d}', {}])
        elif w[0] == 'f':
            r['fx'].append([t[0], t[1] if len(t) > 1 else 99., w[1:]])
        else:
            raise ValueError(f'chữ tắt lạ {w!r}')
    r['moves'] = r['moves'] or [[0, 'MOT-001']]
    return r


def doc(s):
    return len(s.replace('|', ' ')) / DOC


# ── chữ trên hình ──
def _dong(s, size, width, font='chu'):
    f, out = skia.Font(face(font), float(size)), []
    for part in s.split('|'):
        L = _goi(f, part, width)
        for w in range(int(width) - 20, 200, -20):                          # chia dòng đều, không rơi một chữ xuống cuối
            if len(M := _goi(f, part, w)) > len(L):
                break
            L = M
        out += L
    return out, max(f.measureText(q) for q in out)


def _goi(f, s, width):
    out = ['']
    for w in s.split():
        if out[-1] and f.measureText(out[-1] + ' ' + w) > width:
            out.append('')
        out[-1] = (out[-1] + ' ' + w).strip()
    return out


def _nay(u):
    u = min(1., max(0., u))
    return 1 + 2.4 * (u - 1) ** 3 + 1.4 * (u - 1) ** 2


def tua(g, s, t):
    """Chữ mở đầu: to, viền đậm, dòng cuối vàng. Hiện ngay từ khung đầu vì khung ấy là ảnh bìa."""
    f = skia.Font(face('chu'), 78.)
    size = min(78., 78 * 930 / max(f.measureText(q) for q in s.split('|')))  # mỗi vế một dòng nếu chữ còn đủ to
    L = s.split('|') if size >= 62 else _dong(s, 78, 900)[0]
    size = size if size >= 62 else 78.
    f = skia.Font(face('chu'), float(size))
    for j, q in enumerate(L):
        x, y = W / 2 - f.measureText(q) / 2, 318 + j * 98
        p = skia.Paint(AntiAlias=True, Color=argb(INK, 1.), Style=skia.Paint.kStroke_Style, StrokeWidth=22, StrokeJoin=skia.Paint.kRound_Join)
        g.c.drawString(q, x, y, f, p)
        g.text(q, x, y, size, '#ffe27a' if j == len(L) - 1 else '#ffffff')
    return 250, 318 + len(L) * 98 - 60


def the_ke(g, s, t, left):
    k = _nay(t / .3) * min(1., max(0., left / .15))
    L, w = _dong(s, 52, 850)
    h, w = len(L) * 70 + 44, w + 84
    y = 250 - 30 * (1 - k)
    g.rect(W / 2 - w / 2 + 5, y + 12, w, h, INK, r=34, a=.25 * min(1., k), blur=12)
    g.rect(W / 2 - w / 2, y, w, h, '#fffaf4', r=34, a=.97 * min(1., k))
    for j, q in enumerate(L):
        g.text(q, W / 2, y + 76 + j * 70, 52, INK, align='center', a=min(1., k))
    return 250, 250 + h


def the_chot(g, s, t):
    k = _nay(t / .45)
    L, w = _dong(s, 74, 820, 'tay')
    h, w = len(L) * 88 + 120, w + 110
    with g.at(W / 2, 250 + h / 2, -1.2, .8 + .2 * k):
        g.rect(-w / 2 + 6, -h / 2 + 16, w, h, INK, r=44, a=.28 * k, blur=16)
        g.rect(-w / 2, -h / 2, w, h, '#ff6f8f', r=44, a=min(1., k))
        g.rect(-w / 2 + 14, -h / 2 + 14, w - 28, h - 28, '#ff6f8f', r=34, line=4, ink='#ffd3dc', a=0, la=min(1., k))
        g.heart(0, -h / 2 + 46, 24, '#ffffff', a=min(1., k))
        for j, q in enumerate(L):
            g.text(q, 0, -h / 2 + 136 + j * 88, 74, '#ffffff', 'tay', align='center', a=min(1., k))
    return 250, 250 + h


def bong(g, s, x, dau, duoi, t, left, tren):
    """Bong bóng thoại: đuôi chỉ về đầu người nói; đáy nằm trên đỉnh đầu, không đè thẻ chữ."""
    k = _nay(t / .22) * min(1., max(0., left / .12))
    if k <= .02:
        return None
    L, w = _dong(s, 50, 560)
    h, w = len(L) * 64 + 46, w + 76
    cx = min(W - 60 - w / 2, max(60 + w / 2, x))
    y1 = max(tren + 20 + h, dau - 46)
    with g.at(cx, y1, 0, .6 + .4 * k):
        p = skia.Path()
        p.addRoundRect(skia.Rect.MakeLTRB(-w / 2, -h, w / 2, 0), 38, 38)
        q = skia.Path()
        dx = min(w / 2 - 70, max(-w / 2 + 70, x - cx))
        q.addPoly([skia.Point(float(dx - 24), -8.), skia.Point(float(dx + 24), -8.), skia.Point(float(dx + (x - cx - dx) * .4), 40.)], True)
        p = skia.Op(p, q, skia.kUnion_PathOp)
        g.fill(p, INK, a=.22 * min(1., k), blur=14)
        g.fill(p, '#ffffff', a=min(1., k))
        g.stroke(p, 5, INK, a=min(1., k))
        for j, z in enumerate(L):
            g.text(z, 0, -h + 72 + j * 64 - 10, 50, INK, align='center', a=min(1., k))
    return cx - w / 2, y1 - h, cx + w / 2, y1


def vat(g, kieu, rows, t, y, cx=W / 2):
    """Vật có chữ, phóng to để đọc được trên điện thoại. rows [[giây, chữ]]: chữ đổi thì vật nảy lại."""
    on = [r for r in rows if r[0] <= t]
    if not on:
        return None
    t0, s = on[-1]
    k, first = _nay((t - t0) / .28), len(on) == 1
    z = (.5 + .5 * k) if first else 1 + .10 * (1 - min(1., (t - t0) / .28))
    a = min(1., k) if first else 1.
    if kieu == 'coc':
        with g.at(cx, y + 170, -3, z):
            g.poly([(-120, -150), (120, -150), (92, 170), (-92, 170)], '#fffaf4', line=7, a=a)
            g.poly([(-113, -80), (113, -80), (99, 85), (-99, 85)], '#c98f5e', a=a)
            g.rect(-134, -182, 268, 40, '#6b4a36', r=16, line=7, a=a)
            f = skia.Font(face('tay'), 78.)
            size = min(78., 78 * 176 / max(1., f.measureText(s)))
            g.text(s, 0, 24, size, '#fffaf4', 'tay', align='center', a=a)
        return cx - 134, y - 14, cx + 134, y + 342
    if kieu == 'lich':
        so, _, chu = s.partition('|')
        with g.at(cx, y + 140, 2, z):
            g.rect(-150, -140, 300, 290, '#fffaf4', r=26, line=7, a=a)
            g.rect(-150, -140, 300, 70, '#ef5d7b', r=26, line=7, a=a)
            g.text(chu or 'Ngày', 0, -90, 42, '#ffffff', align='center', a=a)
            g.text(so, 0, 100, 128 if len(so) < 4 else 96, INK, align='center', a=a)
        return cx - 155, y, cx + 155, y + 295
    font, size, w0 = {'giay': ('tay', 66, 620), 'bang': ('tay', 66, 640), 'may': ('chu', 46, 640), 've': ('chu', 48, 620)}[kieu]
    L, w = _dong(s, size, w0, font)
    lh = size * 1.28
    h, w = len(L) * lh + (56 if kieu != 'may' else 116), w + 96
    if kieu == 'may':
        w = max(w, 560)
    with g.at(cx, y + h / 2, {'giay': -2.2, 'bang': 0, 'may': 0, 've': 1.6}[kieu], z):
        g.rect(-w / 2 + 6, -h / 2 + 14, w, h, INK, r=24, a=.25 * a, blur=12)
        if kieu == 'giay':
            g.rect(-w / 2, -h / 2, w, h, '#fff3b8', r=8, line=5, a=a)
            g.rect(-70, -h / 2 - 22, 140, 40, '#ffd3dc', a=.85 * a)
        elif kieu == 'bang':
            g.rect(-w / 2, -h / 2, w, h, '#2f5d50', r=16, line=14, ink='#a8744a', a=a)
        elif kieu == 've':
            g.rect(-w / 2, -h / 2, w, h, '#dff0ff', r=26, line=6, a=a)
            for q in (-w / 2, w / 2):
                g.circle(q, 0, 22, '#8fb6d9', line=6, a=a)
        else:
            g.rect(-w / 2, -h / 2, w, h, '#ffffff', r=40, line=5, a=a)
            g.circle(-w / 2 + 58, -h / 2 + 48, 24, '#ffd3dc', a=a)
            g.heart(-w / 2 + 58, -h / 2 + 48, 13, '#ef5d7b', a=a)
            ten, _, _ = s.partition(': ')
        col = '#f3f7ee' if kieu == 'bang' else INK
        top = -h / 2 + (28 if kieu != 'may' else 86)
        if kieu == 'may':
            g.text('Tin nhắn mới', -w / 2 + 98, -h / 2 + 63, 36, '#8d8298', 'thuong', a=a)
        for j, q in enumerate(L):
            g.text(q, 0, top + size * .92 + j * lh, size, col, font, align='center', a=a)
    return cx - w / 2, y, cx + w / 2, y + h


# ── một cảnh ──
class Canh(film.Shot):
    def __init__(self, q, k, j, last):
        self.q, noi = q, q.get('noi', [])
        ke = q.get('ke', '')
        tu = q.get('noi_tu', (.35 + .75 * doc(ke) if ke else .5) if j or not k.get('mo') else 1.6)
        self.noi = []
        for ai, cau, *o in noi:
            t = max(tu, o[0]) if o else tu
            d = max(1.35, doc(cau) + .7)
            self.noi.append((t, t + d, ai, cau))
            tu = t + d + .12
        v = q.get('vat')
        self.vat = v and (v[0], v[1] if isinstance(v[1], list) else [[v[2] if len(v) > 2 else .5, v[1]]])
        het = [doc(ke) + 1.1, self.noi[-1][1] + .25 if noi else 0, max(t + doc(s) + 1.0 for t, s in self.vat[1]) if v else 0, 2.4]
        if j == 0 and k.get('mo'):
            het.append(doc(k['mo']) + 1.2)
        if last:
            het.append(q.get('chot_tu', .8) + doc(k['chot']) + 2.6)
        for c in q.get('chat', ()):
            het.append(c.get('sent', 0) + 1.3)
        dur = q.get('giay') or max(het)
        roles = {n: vai(c, q[s]) for n, s, c in (('A', 'a', 'CHR-001'), ('B', 'b', 'CHR-002')) if q.get(s)}
        items = []
        for d in q.get('do', ()):
            items += BO[d] if isinstance(d, str) else [d if len(d) > 2 else [*d, {}]]
        cams = []
        may = q.get('may', 'rong')
        for t, m in may if isinstance(may, list) else [[0, may]]:
            n, _, who = m.partition(' ')
            cams.append([t, MAY[n][0], {**MAY[n][1], **({'who': who} if who else {})}])
        if last:
            cams.append([dur - 1.05, 'CAM-010', {'mode': 'khép', 'dur': 1.1}])
        sfx = [list(s) for s in q.get('sfx', ())] + [[a, 'SFX-023', -7] for a, *_ in self.noi]
        if v:
            sfx += [[t, 'SFX-009' if v[0] == 'may' else 'SFX-013' if v[0] in ('giay', 've') and not n else 'SFX-023', -4] for n, (t, _) in enumerate(self.vat[1])]
        if last:
            sfx.append([q.get('chot_tu', .8), 'SFX-024', -2])
        sfx = [s for s in sfx if s[0] < dur]
        spec = dict(bg=q['bg'], dur=dur, roles=roles, items=items, cams=cams, sfx=sfx, chat=q.get('chat', []), **({'amb': q['amb']} if 'amb' in q else {}))
        super().__init__(spec, {'label': False}, j)
        for a, b, ai, cau in self.noi:                                       # nhép miệng theo số âm tiết
            n = max(2, len(cau.split()))
            m = int((b - a - .55) * FPS)
            tr = [dict(v='AOEAUE'[int(i / m * n) % 6], open=.25 + .75 * abs(np.sin(np.pi * i / m * n))) for i in range(m)]
            if ai in self.scene.roles:
                self.scene.roles[ai].says.append((a, dict(fps=FPS, frames=tr)))
        self.mo, self.chot = k.get('mo') if j == 0 else None, k['chot'] if last else None
        cu = self.scene.extra

        def ve(g, i, t):
            cu(g, i, t)
            self.hop = self.chu(g, i, t)
        self.scene.extra = ve

    def dau(self, i, ai):
        """Đầu của một người trên màn hình: (x, y tâm, bán kính)."""
        sc = self.scene
        S, cam = sc.frames[i].S[ai], sc.cam(i)
        x, y = S.at('head')
        return W / 2 + cam.z * (x - cam.x), H / 2 + cam.z * (y - cam.y), S.r * cam.z

    def chu(self, g, i, t):
        hop, tren, left = [], 240, self.dur - t
        ke = self.q.get('ke')
        tc = self.q.get('chot_tu', .8)
        if self.mo:
            a, tren = tua(g, self.mo, t)
            hop.append((90, a, 990, tren))
        elif self.chot and t >= tc:
            a, tren = the_chot(g, self.chot, t - tc)
            hop.append((90, a, 990, tren))
        elif ke:
            a, tren = the_ke(g, ke, t, (tc - t) if self.chot else 9)
            hop.append((90, a, 990, tren))
        if self.vat:
            b = vat(g, *self.vat, t, self.q.get('vat_y', tren + 40), self.q.get('vat_x', W / 2))
            b and hop.append(b)
        for a, b, ai, cau in self.noi:
            if a <= t < b:
                x, y, r = self.dau(i, ai) if ai in self.scene.roles else (self.q.get('noi_x', 900), 760, 0)
                q = bong(g, cau, x, y - r * 1.55, y, t - a, b - t, tren)
                q and hop.append(q)
        return hop

    def key(self):
        import hashlib
        import inspect
        ma = ''.join(map(inspect.getsource, (vai, _dong, _goi, _nay, tua, the_ke, the_chot, bong, vat, Canh)))     # chỉ phần vẽ: sửa khâu ghép không dựng lại hình
        return hashlib.sha256((super().key() + json.dumps([self.q, self.mo, self.chot, BO, MAY], ensure_ascii=False) + ma).encode()).hexdigest()[:20]

    def soat(self):
        """Kiểm máy bốn thời điểm: đầu người có trong khung không, chữ có đè mặt không, chữ có tràn mép không."""
        loi = []
        sc = self.scene
        for u in (.12, .4, .7, .93):
            i = int(u * (sc.n - 1))
            if self.chot and u > .9:
                continue
            render.frame(sc, i, .25)
            for ai in sc.roles:
                x, y, r = self.dau(i, ai)
                if not (r * .5 < x < W - r * .5 and y > r):
                    loi.append(f'cảnh {self.j + 1} {u:.0%}: đầu {ai} ra ngoài khung ({x:.0f}, {y:.0f})')
                for a, b, c, d in self.hop:
                    if a < x + r * .8 and c > x - r * .8 and b < y + r * .5 and d > y - r * .55:
                        loi.append(f'cảnh {self.j + 1} {u:.0%}: chữ đè mặt {ai}')
            for a, b, c, d in self.hop:
                if a < 40 or c > W - 40 or d > 1500:
                    loi.append(f'cảnh {self.j + 1} {u:.0%}: chữ tràn mép')
        return loi


def mo(tr):
    k = json.loads((KICH / f'{tr}.json').read_text('utf-8'))
    n = len(k['canh'])
    return k, [Canh(q, k, j, j == n - 1) for j, q in enumerate(k['canh'])]


def bai(k):
    """Kiểm bài đăng: đếm từ không kể hashtag."""
    n = len(re.findall(r'\w+', k['bai']))
    loi = [] if 100 <= n <= 150 else [f'bài {n} từ']
    loi += [] if 3 <= len(k['the']) <= 5 else ['số hashtag']
    loi += ['có gạch dài'] if re.search('[–—]', k['bai']) else []
    return n, loi


def xem(tr, cot=3, w=216):
    """Bảng khung hình của cả phim, mỗi cảnh `cot` khung: thứ duy nhất cần nhìn trước khi dựng."""
    k, S = mo(tr)
    h, loi, im = w * 16 // 9, bai(k)[1], []
    for s in S:
        s.scene.bake()
        loi += s.soat()
        for u in ((.2, .55, .85) if cot == 3 else (.3, .75)):
            im.append(render.frame(s.scene, int(u * (s.scene.n - 1)), w / W).makeImageSnapshot())
    cols = min(9 if cot == 3 else 8, len(im))
    b = skia.Surface(cols * w, -(-len(im) // cols) * h)
    for n, q in enumerate(im):
        b.getCanvas().drawImage(q, n % cols * w, n // cols * h)
    OUT.mkdir(parents=True, exist_ok=True)
    b.makeImageSnapshot().save(str(OUT / f'{tr}_xem.jpg'), skia.kJPEG, 82)
    print(tr, f'{sum(s.dur for s in S):.1f}s', [round(s.dur, 1) for s in S], f'bài {bai(k)[0]} từ', 'LỖI: ' + '; '.join(loi) if loi else 'không lỗi')
    return loi


def dung(tr, jobs=None):
    import soundfile as sf
    t0 = time.time()
    k, S = mo(tr)
    out, L = OUT / tr, []
    out.mkdir(parents=True, exist_ok=True)
    for s in S:
        f = out / f'{s.j:02d}-{s.key()}.mp4'
        if not f.exists():
            for old in out.glob(f'{s.j:02d}-*.mp4'):
                old.unlink()
            render.video(s.scene, f, jobs=jobs, crf=21, preset='veryfast', key=s.key(), work=out / f'{s.j:02d}.seg')
        L.append(f"file '{f.resolve()}'\n")
    (out / 'list.txt').write_text(''.join(L))
    st = np.cumsum([0., *(s.dur for s in S)])
    beds, fx = [], []
    for j, s in enumerate(S):
        _, b, c = s.sounds(float(st[j]))
        beds += b
        fx += c
        if j and k['canh'][j]['bg'] != k['canh'][j - 1]['bg']:
            fx.append((float(st[j]), 'SFX-026', -9., 0., 0))
    DAU.clear()
    DAU.update(q[0] for q in k['nhac'][:-1])
    mus = [(float(st[a]), float(st[min(b, len(S))]), i, 0.) for i, a, b in k['nhac']]
    y, _, rep = mix.build(float(st[-1]), [], mus, beds, fx)
    sf.write(out / 'mix.wav', y, dsp.SR, subtype='PCM_24')
    mp4 = out / f'{tr}.mp4'
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', str(out / 'list.txt'), '-i', str(out / 'mix.wav'), '-map', '0:v', '-map', '1:a', '-c:v', 'copy',
                    '-c:a', 'aac', '-b:a', '160k', '-metadata', f"title={k['ten']}", '-movflags', '+faststart', str(mp4)], check=True)
    if mp4.stat().st_size > TOI_DA:                                          # trình duyệt đám mây chỉ tải lên được file dưới 10 MB
        kb = int(TOI_DA * 8 / st[-1] / 1000 * .975) - 160
        nho = out / 'nho.mp4'
        for luot in (1, 2):
            subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', str(mp4), '-c:v', 'libx264', '-preset', 'medium', '-b:v', f'{kb}k', '-pass', str(luot), '-passlogfile', str(out / 'pass'), '-pix_fmt', 'yuv420p',
                            *(['-an', '-f', 'null', '/dev/null'] if luot == 1 else ['-c:a', 'copy', '-movflags', '+faststart', str(nho)])], check=True)
        nho.replace(mp4)
    render.still(S[0].scene, 20, out / f'{tr}.jpg')
    a, p = film.decode_audio(mp4), film.ffprobe(mp4)
    v = p['video']
    ids = sorted(set().union(*(s.ids() for s in S), {m[2] for m in mus}, {b[2] for b in beds}, {f[1] for f in fx}))
    r = dict(tr=tr, ten=k['ten'], khung=[v['width'], v['height']], so_khung=int(v['nb_read_frames']), so_khung_can=sum(s.scene.n for s in S), giay=round(float(st[-1]), 2), lufs=round(dsp.lufs(a), 2),
             dinh_that=round(dsp.true_peak(a), 2), lech_ms=round(abs(float(v['duration']) - float(p['audio']['duration'])) * 1000, 1), mb=round(mp4.stat().st_size / 1e6, 2),
             giong_ai=False, tai_san=ids, dung_giay=round(time.time() - t0, 1))
    r['dat'] = bool(-16 <= r['lufs'] <= -14 and r['dinh_that'] <= -1 and r['so_khung'] == r['so_khung_can'] and r['lech_ms'] < 50 and v['width'] == W and v['height'] == H)
    write_json(KICH / f'bao_cao/{tr}.json', r)
    print({q: r[q] for q in ('tr', 'giay', 'lufs', 'dinh_that', 'lech_ms', 'mb', 'dung_giay', 'dat')})
    return r


if __name__ == '__main__':
    viec, *ma = sys.argv[1:]
    ma = ma or sorted(p.stem for p in KICH.glob('TR-*.json'))
    if viec == 'xem' and len(ma) > 1:                                        # mỗi truyện một tiến trình
        from concurrent.futures import ProcessPoolExecutor
        with ProcessPoolExecutor(4) as ex:
            sys.exit(any(ex.map(xem, ma)))
    for tr in ma:
        if viec == 'bai':
            print(tr, *bai(json.loads((KICH / f'{tr}.json').read_text('utf-8'))))
        else:
            {'xem': xem, 'dung': dung}[viec](tr)
