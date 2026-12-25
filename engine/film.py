"""Phim = các cảnh viết bằng dữ liệu (JSON). Gọi tài sản bằng ID, dựng hình theo từng cảnh, trộn tiếng, ghép MP4.

Khuôn kịch bản (ví dụ thật: scenes/THU-001.json):
  id, title, voices {"A": "VOX-001", ...}, music [{"id", "from": 0, "to": 2, "gain": 0}] (tính theo số thứ tự cảnh),
  shots [{ bg, dur (bỏ trống thì theo lời thoại), roles {"A": {chr, x, face, moves, moods, looks, props, fx, ...}},
           cams, items, lines [[giờ, ai, cảm xúc, câu]], sfx [[giờ, ID, gain]], amb, subs,
           chat [{from, to, name, y, type [[giờ, chữ trong ô nhập]], sent: giờ bấm Gửi}] }]
Giờ là số giây trong cảnh, hoặc chữ bám lời thoại: "L1" đầu câu thứ nhất, "E1" cuối câu, "E1+.4" sau đó .4 giây.
Người nói không có mặt trong cảnh (ví dụ "K") là lời dẫn hoặc tiếng ngoài khung, không có khẩu hình.
"""
import hashlib
import json
import re
import subprocess
import time
from pathlib import Path

import numpy as np
import skia

from . import render
from .draw import face
from .registry import ROOT, fingerprint, get, write_json
from .stage import FPS, W, Role, Scene

ROOMS = {'trong nhà': 'phòng', 'ngoài trời': 'ngoài trời'}
CAM_SFX = {'CAM-009': ('SFX-026', 0., .3), 'CAM-010': ('SFX-024', 0., .5), 'CAM-011': ('SFX-027', 0., .42)}     # chuyển cảnh tự có tiếng: (ID, gain, thời điểm cao trào 0..1)
NHAN = 'Giọng nói tạo bằng AI'


def when(v, marks):
    """Số giây, hoặc 'L1', 'E2+.4', 'L1-.2'."""
    if isinstance(v, (int, float)):
        return float(v)
    m = re.fullmatch(r'([LE]\d+)([+-][\d.]+)?', v)
    if not m or m[1] not in marks:
        raise ValueError(f'mốc giờ lạ {v!r}, có {sorted(marks)}')
    return max(0., marks[m[1]] + float(m[2] or 0))


def wrap(text, size, width):
    f, out = skia.Font(face('chu'), float(size)), ['']
    for w in text.split():
        if out[-1] and f.measureText(out[-1] + ' ' + w) > width:
            out.append('')
        out[-1] = (out[-1] + ' ' + w).strip()
    return out


def subtitle(g, text, k=1., y=1610, size=50):
    L = wrap(text, size, 860)
    for w in range(840, 200, -20):                                     # chia dòng cho đều, không để rơi một chữ xuống dòng cuối
        if len(M := wrap(text, size, w)) > len(L):
            break
        L = M
    f = skia.Font(face('chu'), float(size))
    w = max(f.measureText(s) for s in L) + 56
    h = len(L) * size * 1.34 + 26
    g.rect(W / 2 - w / 2, y - h / 2, w, h, '#2a2136', r=26, a=.62 * k)
    for j, s in enumerate(L):
        g.text(s, W / 2, y - h / 2 + 13 + size * (1.02 + 1.34 * j), size, '#fffaf4', align='center', a=k)


def typed(steps, t, cps=26., erase=40.):
    """Chữ trong ô nhập ở giây t: từ bước trước xóa lùi về phần chung rồi gõ tiếp."""
    cur = ''
    for n, (t0, goal) in enumerate(steps):
        if t < t0:
            break
        u = min(t, steps[n + 1][0] if n + 1 < len(steps) else t) - t0
        same = next((j for j, (a, b) in enumerate(zip(cur, goal)) if a != b), min(len(cur), len(goal)))
        back = (len(cur) - same) / erase
        cur = cur[:max(same, len(cur) - int(u * erase))] if u < back else goal[:same + int((u - back) * cps)]
    return cur


def chat(g, c, t):
    """Khung tin nhắn phóng to trên đầu nhân vật, để người xem đọc được chữ trên điện thoại."""
    if not c['from'] <= t < c['to']:
        return
    k = min(1., (t - c['from']) / .18 + (c['from'] <= 0), (c['to'] - t) / .18)
    x, y, w, h = 110, c.get('y', 236), 860, 330
    sent, size = c.get('sent'), 48
    text = typed(c['type'], t if sent is None else min(t, sent))
    off = (1 - k) * -40
    g.c.save()
    g.c.translate(0, off)
    g.rect(x + 6, y + 14, w, h, '#2a2136', r=44, a=.22 * k, blur=14)
    g.rect(x, y, w, h, '#fffaf4', r=44, a=.97 * k)
    g.circle(x + 62, y + 56, 30, '#ffd3dc', a=k)
    g.heart(x + 62, y + 56, 17, '#ef5d7b', a=k)
    g.text(c.get('name', ''), x + 108, y + 72, 44, '#2a2136', a=k)
    f = skia.Font(face('chu'), float(size))
    if sent is not None and t >= sent:                                 # tin bay lên thành bong bóng, có dấu đã gửi
        u = min(1., (t - sent) / .22)
        e = 1 + 2.2 * (u - 1) ** 3 + 1.2 * (u - 1) ** 2
        bw = f.measureText(text) + 64
        g.rect(x + w - 30 - bw, y + 118 + 90 * (1 - e), bw, 80, '#ef5d7b', r=40, a=k)
        g.text(text, x + w - 62, y + 175 + 90 * (1 - e), size, '#ffffff', align='right', a=k)
        if u >= 1:
            g.text('Đã gửi', x + w - 40, y + 228, 30, '#8d8298', 'thuong', align='right', a=k)
        text = ''
    box = y + h - 96
    g.rect(x + 28, box, w - 150, 72, '#f1e8e4', r=36, a=k)
    if text:
        g.text(text, x + 58, box + 53, size, '#2a2136', a=k)
    if t % .8 < .5:
        g.rect(x + 62 + (f.measureText(text) if text else 0), box + 14, 4, 44, '#ef5d7b', a=k)
    hit = 0. if sent is None else max(0., 1 - abs(t - sent) / .12)
    g.circle(x + w - 64, box + 36, 36 * (1 - .16 * hit), '#ef5d7b' if text or hit else '#d9ccd2', a=k)
    p = skia.Path()
    p.addPoly([skia.Point(*map(float, q)) for q in ((x + w - 78, box + 19), (x + w - 44, box + 36), (x + w - 78, box + 53), (x + w - 71, box + 36))], True)
    g.fill(p, '#ffffff', a=k)
    g.c.restore()


class Shot:
    """Một cảnh đã tính giờ: Scene để vẽ và các mốc tiếng (tính từ đầu cảnh)."""

    def __init__(self, spec, film, j):
        from .audio import lipsync, voice
        self.spec, self.j = spec, j
        marks, clock, self.says, subs = {}, .35, [], []
        roles = {}
        voices = film.get('voices', {})
        said = {}
        for n, (t, who, tone, text, *opt) in enumerate(spec.get('lines', ()), 1):
            opt = opt[0] if opt else {}
            t = clock + float(t) if isinstance(t, str) and t[0] in '+-' else when(t, marks)
            wav, meta = voice.say(opt.get('vox') or voices[who], text, tone, opt.get('take', 0))
            marks[f'L{n}'], marks[f'E{n}'] = t, t + meta['dur']
            clock = t + meta['dur']
            self.says.append(dict(t=t, who=who, wav=wav, meta=meta, gain=opt.get('gain', 0.)))
            subs.append((t, clock, text))
            if who in spec['roles']:
                said.setdefault(who, []).append((t, lipsync.track(wav, text, FPS)))
        dur = spec.get('dur') or clock + spec.get('tail', .8)
        self.dur = round(dur * FPS) / FPS
        T = lambda v: when(v, marks)
        for k, r in spec['roles'].items():
            r = dict(r)
            for f in ('moves', 'moods', 'looks'):
                r[f] = [(T(q[0]), *[tuple(v) if isinstance(v, list) else v for v in q[1:]]) for q in r.get(f, ())]
            r['props'] = [(T(a), T(b), *q) for a, b, *q in r.get('props', ())]
            r['fx'] = [(T(a), T(b), *q) for a, b, *q in r.get('fx', ())]
            roles[k] = Role(says=said.get(k, []), seed=r.pop('seed', k), **r)
        cams = []
        for t, c, *o in spec.get('cams', ((0, 'CAM-001'),)):
            o = dict(o[0]) if o else {}
            if isinstance(o.get('other'), dict):                       # màn hình chia đôi: nửa kia là một cảnh con cùng độ dài
                o['other'] = Shot({**o['other'], 'dur': self.dur, 'lines': (), 'subs': False}, film, j).scene
            cams.append((T(t), c, o))
        chats = [{**c, 'from': T(c['from']), 'to': T(c['to']), 'type': [(T(a), b) for a, b in c['type']], **({'sent': T(c['sent'])} if 'sent' in c else {})} for c in spec.get('chat', ())]
        low = film.get('sub_y', 1610)
        show, label = spec.get('subs', film.get('subs', True)), film.get('label', True) and j == 0

        def over(g, i, t):
            for c in chats:
                chat(g, c, t)
            for a, b, text in subs if show else ():
                if a - .05 <= t < b + .25:
                    subtitle(g, text, min(1., (t - a + .05) / .12, (b + .25 - t) / .15), y=low)
            if label and t < 3:
                k = min(1., (3 - t) / .4)
                g.rect(36, 130, 330, 52, '#2a2136', r=26, a=.55 * k)
                g.text(NHAN, 201, 166, 27, '#fffaf4', 'thuong', align='center', a=k)
        self.scene = Scene(spec['bg'], self.dur, roles, cams=cams, items=[tuple(q) for q in spec.get('items', ())], extra=over, three=self.three(spec, film, T))
        self.marks = marks

    @staticmethod
    def three(spec, film, T):
        """Phim ghi "engine": "three" thì dựng bằng sân khấu 3D; opt của cảnh: orbit [ngang đầu, ngang cuối, dọc đầu, dọc cuối], hearts [[từ, đến, x, số tim]]."""
        if film.get('engine') != 'three':
            return None
        o = dict(spec.get('three', {}))
        o['hearts'] = [[T(a), T(b), *q] for a, b, *q in o.get('hearts', ())]
        return o

    def ids(self):
        s = self.spec
        out = {s['bg']}
        for r in s['roles'].values():
            out |= {r['chr'], *(q[1] for q in r.get('moves', ())), *(q[1] for q in r.get('moods', ()) if isinstance(q[1], str)), *(q[3] for q in r.get('props', ()))}
        out |= {q[1] for q in s.get('cams', ())} | {q[0] for q in s.get('items', ())}
        return out

    def key(self):
        """Khóa của phần hình: kịch bản cảnh, tài sản hình, engine và giọng (vì miệng và độ dài theo giọng)."""
        h = hashlib.sha256(json.dumps(self.spec, ensure_ascii=False, sort_keys=True).encode() + Path(__file__).read_bytes())
        for i in sorted(self.ids()):
            h.update(fingerprint(i).encode())
        for s in self.says:
            h.update(s['wav'].name.encode())
        if self.scene.three is not None:
            for f in (ROOT / 'engine/stage3d.py', ROOT / 'engine/three/stage.js'):
                h.update(f.read_bytes())
        return h.hexdigest()[:20]

    def sounds(self, t0):
        """-> (thoại, âm nền, tiếng động) theo giờ của cả phim."""
        sc, bg = self.scene, get(self.spec['bg'])
        if not sc.frames:
            sc.bake()
        side = lambda x: float(np.clip((x - 540) / 540, -1, 1) * .3)
        room = ROOMS[bg.extra['place']]
        says, beds, fx = [], [], []
        for s in self.says:
            on = s['who'] in sc.roles
            x = sc.frames[min(sc.n - 1, int(s['t'] * FPS))].S[s['who']].at('head')[0] if on else 540
            says.append((t0 + s['t'], s['wav'], side(x), room if on else 'thu âm', s['gain']))
        amb = self.spec.get('amb', bg.extra['ambience'])
        if amb:
            beds.append((t0, t0 + self.dur, amb, 0.))
        for k in sc.roles:
            at = lambda t: sc.frames[min(sc.n - 1, max(0, int(t * FPS)))].S[k].at('head')[0]
            for t, sid, g in sc.auto[k]['cues']:
                if t < self.dur:
                    fx.append((t0 + t, sid, 20 * np.log10(max(g, .05)), side(at(t)), int(t * 10) % 4))
            for n, (t, x) in enumerate(sc.steps(k)):
                fx.append((t0 + t, bg.extra['floor'], -1.5 * (n % 2), side(x), n % 5))
        for t, c, *o in self.spec.get('cams', ()):
            if c in CAM_SFX:
                sid, g, peak = CAM_SFX[c]
                fx.append((t0 + when(t, self.marks) + (o[0] if o else {}).get('dur', get(c).body.get('dur', 1.)) * peak, sid, g, 0., 0))
        for t, sid, *g in self.spec.get('sfx', ()):
            fx.append((t0 + when(t, self.marks), sid, g[0] if g else 0., 0., 0))
        return says, beds, fx


def srt(rows):
    """[(t0, t1, câu)] -> nội dung .srt"""
    def f(t):
        ms = round(t * 1000)
        return f'{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}'
    return '\n'.join(f'{n}\n{f(a)} --> {f(b)}\n{x}\n' for n, (a, b, x) in enumerate(rows, 1))


def ffprobe(path):
    p = subprocess.run(['ffprobe', '-v', 'error', '-count_frames', '-show_entries', 'stream=codec_type,codec_name,width,height,r_frame_rate,nb_read_frames,duration,pix_fmt,sample_rate', '-of', 'json', str(path)], capture_output=True, check=True)
    return {s['codec_type']: s for s in json.loads(p.stdout)['streams']}


def decode_audio(path):
    p = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(path), '-vn', '-f', 'f32le', '-ac', '2', '-ar', '48000', '-'], capture_output=True, check=True)
    return np.frombuffer(p.stdout, np.float32).reshape(-1, 2).astype(float)


def make(spec, outdir=None, *, scale=1., jobs=None, crf=19, preset='veryfast', stems=False, say=print):
    """Dựng cả phim. Cảnh nào đã xong (cùng khóa) thì dùng lại, đứt giữa cảnh thì tiếp từ đoạn dở. -> báo cáo đo trên MP4 cuối."""
    import soundfile as sf
    from .audio import dsp, mix
    if not isinstance(spec, dict):
        spec = json.loads(Path(spec).read_text('utf-8'))
    out = Path(outdir or ROOT / 'out/film' / spec['id'])
    work = out / 'shots'
    work.mkdir(parents=True, exist_ok=True)
    clock, t = {}, time.time()

    def lap(name):
        nonlocal t
        clock[name] = round(clock.get(name, 0) + time.time() - t, 2)
        t = time.time()
    shots = [Shot(s, spec, j) for j, s in enumerate(spec['shots'])]
    lap('thoại và khẩu hình')
    files, reused = [], 0
    for s in shots:
        f = work / f'{s.j:03d}-{s.key()}-{scale:g}-{crf}.mp4'
        if f.exists():
            reused += 1
        else:
            for old in work.glob(f'{s.j:03d}-*.mp4'):
                old.unlink()
            r = render.video(s.scene, f, scale=scale, jobs=jobs, crf=crf, preset=preset, key=s.key(), work=work / f'{s.j:03d}.seg')
            say(f"  cảnh {s.j + 1}/{len(shots)} {s.spec['bg']}: {r['frames']} khung, {r['seconds']} giây")
        files.append(f)
    lap('hình')
    start = np.cumsum([0., *(s.dur for s in shots)])
    dur, says, beds, fx = float(start[-1]), [], [], []
    for s, t0 in zip(shots, start):
        a, b, c = s.sounds(float(t0))
        says += a
        beds += b
        fx += c
    music = [(float(start[m.get('from', 0)]), float(start[m.get('to', len(shots))]), m['id'], m.get('gain', 0.)) for m in spec.get('music', ())]
    y, st, rep = mix.build(dur, says, music, beds, fx)
    sf.write(out / 'mix.wav', y, dsp.SR, subtype='PCM_24')
    if stems:
        for k, v in st.items():
            sf.write(out / f"stem_{k.replace(' ', '_')}.wav", v, dsp.SR, subtype='FLOAT')
    lap('trộn tiếng')
    (work / 'list.txt').write_text(''.join(f"file '{f.resolve()}'\n" for f in files))
    mp4 = out / f"{spec['id']}.mp4"
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', str(work / 'list.txt'), '-i', str(out / 'mix.wav'), '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k',
                    '-ar', '48000', '-metadata', f"title={spec.get('title', spec['id'])}", '-metadata', f'comment={NHAN} (VieNeu-TTS v3 Turbo)', '-movflags', '+faststart', str(mp4)], check=True)
    lines = [(float(t0) + q['t'], float(t0) + q['t'] + q['meta']['dur'], q['meta']['text']) for s, t0 in zip(shots, start) for q in s.says]
    (out / f"{spec['id']}.srt").write_text(srt(lines), 'utf-8')
    c = spec.get('cover', [0, .8])                                     # ảnh bìa: [cảnh, giây trong cảnh]
    k = shots[c[0]].scene
    render.still(k, min(k.n - 1, int(when(c[1], shots[c[0]].marks) * FPS)), out / f"{spec['id']}.jpg")
    # đo lại trên MP4 cuối, không dùng số của khâu trộn
    a, p = decode_audio(mp4), ffprobe(mp4)
    v = p['video']
    res = dict(id=spec['id'], file=str(mp4.relative_to(ROOT)) if mp4.is_relative_to(ROOT) else str(mp4), khung=[v['width'], v['height']], fps=v['r_frame_rate'], so_khung=int(v['nb_read_frames']), so_khung_can=sum(s.scene.n for s in shots), giay=dur,
               lufs_mp4=round(dsp.lufs(a), 2), true_peak_mp4=round(dsp.true_peak(a), 2), lech_hinh_tieng_ms=round(abs(float(v['duration']) - float(p['audio']['duration'])) * 1000, 1),
               tron=rep, thoai=[dict(giay=round(q[0], 2), cau=s['meta']['text'], may_chep=s['meta']['heard'], cer=s['meta']['cer']) for q, s in zip(says, (x for h in shots for x in h.says))],
               canh_dung_lai=reused, thoi_gian=clock, tai_san=sorted(set().union(*(s.ids() for s in shots), {m[2] for m in music}, {b[2] for b in beds}, {f[1] for f in fx}, spec.get('voices', {}).values())))
    res['dat'] = bool(-16 <= res['lufs_mp4'] <= -14 and res['true_peak_mp4'] <= -1 and res['so_khung'] == res['so_khung_can'] and res['lech_hinh_tieng_ms'] < 50 and not rep['canh_bao'])
    write_json(out / 'report.json', res)
    return res
