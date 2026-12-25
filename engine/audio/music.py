"""Nhạc nền nguyên bản: bản nhạc viết bằng chữ trong assets/music, dựng bằng nhạc cụ tự tổng hợp và bộ tiếng FluidR3_GM (MIT).

    perform(bản, dur=None, seed=0) -> (bản phối (n, 2), {bè: stem}, {bè: nốt})

Có `dur` thì bản nhạc tự chọn số câu giữa và co giãn nhịp để câu kết rơi đúng cuối, không cắt ngang và không lặp y nguyên.
Các stem cộng lại đúng bằng bản phối vì khâu cuối chỉ có EQ và một đường mức chung cho mọi bè. Chuyển và mở rộng từ stickman-studio (cùng chủ).

Bản nhạc là dict: bpm, meter, room, voices {bè: (nhạc cụ, dB, pan, vang dB)}, intro, body [câu...], end, swing 0..1.
Mỗi câu: bars, chords (một hợp âm mỗi ô), parts {bè: chuỗi nốt hoặc tên mẫu đệm hoặc tên nhịp trống}, dyn 0..1.
Nốt: `A4:1.5` cao độ:số phách, `D3+A3:4` nhiều nốt, `r:1` nghỉ, `|` vạch ô nhịp. Đuôi: `~` luyến từ nốt trước, `v` rung sâu,
`h` bồi âm, `!` nhấn, `-` khẽ, `'` ngắt tiếng.
"""
import re
import subprocess
import tempfile
from pathlib import Path

import numpy as np
import soundfile as sf

from . import dsp

SR = dsp.SR
SF2 = Path('/usr/share/sounds/sf2/FluidR3_GM.sf2')
SEMI = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}
QUAL = {'': (0, 4, 7), 'm': (0, 3, 7), '5': (0, 7, 12), 'sus2': (0, 2, 7), 'sus4': (0, 5, 7), 'm7': (0, 3, 7, 10), 'maj7': (0, 4, 7, 11),
        'add9': (0, 4, 7, 14), 'madd9': (0, 3, 7, 14), '6': (0, 4, 7, 9), '7': (0, 4, 7, 10), 'maj9': (0, 4, 7, 11, 14), 'm9': (0, 3, 7, 10, 14)}
TOKEN = re.compile(r"((?:[A-G][#b]?\d)(?:\+[A-G][#b]?\d)*|r):([\d.]+)([~vh!'\-]*)$")
# mẫu đệm: (phách, vai, lực, dài). Vai: b bè trầm, 8 trầm lên quãng tám, 5 quãng năm trên bè trầm, c cả hợp âm, 1 2 3 từng nốt từ dưới lên, 4 là nốt 1 lên quãng tám
PATTERNS = {
    'hold': [(0, 'c', .8, 9)], 'root': [(0, 'b', .8, 9)],
    'arp3': [(0, 'b', .9, 3), (.5, '1', .5, 2), (1, '2', .6, 2), (1.5, '3', .62, 1.5), (2, '2', .5, 1), (2.5, '1', .42, .6)],
    'waltz': [(0, 'b', .9, 1), (1, 'c', .5, .8), (2, 'c', .45, .8)],
    'harp3': [(0, 'b', .85, 3), (.5, '5', .5, 2.5), (1, '1', .55, 2), (1.5, '2', .55, 1.5), (2, '3', .6, 1), (2.5, '4', .45, .5)],
    'arp4': [(0, 'b', .9, 4), (1, '1', .5, 2), (1.5, '2', .55, 2), (2, '3', .66, 2), (3, '2', .5, 1), (3.5, '1', .4, .7)],
    'pick8': [(0, 'b', .9, 2), (.5, '2', .5, 1.5), (1, '3', .6, 1.5), (1.5, '1', .45, 1), (2, '5', .72, 2), (2.5, '2', .5, 1.2), (3, '3', .58, 1), (3.5, '1', .42, .5)],
    'travis': [(0, 'b', .9, 1), (.5, '3', .5, 1.5), (1, '8', .6, 1), (1.5, '2', .5, 1.5), (2, '5', .8, 1), (2.5, '1', .48, 1.2), (3, '8', .58, 1), (3.5, '3', .46, .5)],
    'roll4': [(0, 'b', .85, 4), (.5, '5', .5, 3), (1, '1', .5, 3), (1.5, '2', .52, 2.5), (2, '3', .6, 2), (2.5, '4', .5, 1.5)],
    'thin4': [(0, 'b', .8, 4), (1.5, '2', .45, 2.4), (2.5, '3', .5, 1.6)],
    'half4': [(0, 'c', .7, 2), (2, 'c', .55, 2)],
    'pulse4': [(0, 'c', .75, .95), (1, 'c', .5, .95), (2, 'c', .62, .95), (3, 'c', .5, .95)],
    'late4': [(0, 'c', .62, 1.4), (1.5, 'c', .42, 1), (2.5, 'c', .52, 1.4)],
    'ep4': [(0, 'c', .66, 2.4), (2.5, 'c', .46, 1.4)],
    'strum': [(0, 'c', .8, .9), (1, 'c', .55, .45), (1.5, 'c', .42, .45), (2.5, 'c', .5, .45), (3, 'c', .62, .45), (3.5, 'c', .42, .4)],
    'uke': [(0, 'c', .75, .4), (.5, 'c', .35, .3), (1, 'c', .6, .4), (1.5, 'c', .4, .3), (2, 'c', .7, .4), (2.5, 'c', .35, .3), (3, 'c', .6, .4), (3.5, 'c', .42, .3)],
    'bossa': [(0, 'c', .7, .8), (1, 'c', .5, .4), (1.5, 'c', .55, 1), (2.5, 'c', .6, .8), (3.5, 'c', .5, .5)],
    'chug': [(.5, 'c', .5, .22), (1.5, 'c', .58, .22), (2.5, 'c', .5, .22), (3.5, 'c', .58, .22)],
    'offbeat': [(1, 'c', .55, .3), (3, 'c', .55, .3)],
    'tick': [(0, '1', .6, .5), (.5, '2', .4, .5), (1, '3', .5, .5), (1.5, '2', .4, .5), (2, '4', .6, .5), (2.5, '3', .4, .5), (3, '2', .5, .5), (3.5, '3', .4, .5)],
    'b1': [(0, 'b', .8, 3.6)], 'b13': [(0, 'b', .85, 1.8), (2, '5', .65, 1.6)], 'bw': [(0, 'b', .8, 2.6)],
    'blofi': [(0, 'b', .85, 1.4), (1.5, 'b', .55, .45), (2.5, '5', .6, 1.2)],
    'bbossa': [(0, 'b', .85, 1.4), (1.5, '5', .6, .5), (2, '5', .75, 1.4), (3.5, 'b', .6, .5)],
    'bwalk': [(0, 'b', .85, .95), (1, '5', .65, .95), (2, '8', .72, .95), (3, '5', .62, .95)],
    'boct': [(0, 'b', .85, .45), (.5, 'b', .5, .4), (1, '8', .65, .4), (1.5, 'b', .5, .4), (2, 'b', .8, .45), (2.5, 'b', .5, .4), (3, '8', .65, .4), (3.5, '5', .55, .4)],
}
# nhịp trống: (phách, tiếng, lực). o trống trầm, x trống con, s gõ cạnh, h mũ khép, H mũ mở, m lắc, r đĩa ngân, b chổi quét, t tom, p vỗ tay
HIT = {'o': 36, 'x': 38, 's': 37, 'h': 42, 'H': 46, 'm': 70, 'r': 51, 'b': 40, 't': 45, 'p': 39, 'g': 81}
DRUMS = {
    'lofi': [(0, 'o', .8), (1, 'x', .55), (2.5, 'o', .6), (3, 'x', .58), *((i / 2, 'h', .40 if i % 2 == 0 else .24) for i in range(8))],
    'lofi2': [(0, 'o', .8), (1, 's', .55), (1.75, 'o', .4), (2.5, 'o', .62), (3, 's', .6), *((i / 2, 'h', .36 if i % 2 == 0 else .22) for i in range(8)), (3.75, 'h', .2)],
    'ballad': [(0, 'o', .75), (2, 's', .55), (2.5, 'o', .4), *((i, 'h', .34) for i in range(4)), (.5, 'h', .2), (1.5, 'h', .2), (2.5, 'h', .2), (3.5, 'h', .22)],
    'pop': [(0, 'o', .85), (1, 'x', .6), (2, 'o', .6), (2.5, 'o', .5), (3, 'x', .62), *((i / 2, 'h', .42 if i % 2 == 0 else .28) for i in range(8))],
    'four': [*((i, 'o', .72) for i in range(4)), (1, 'p', .42), (3, 'p', .45), *((i + .5, 'h', .40) for i in range(4)), *((i / 4, 'm', .18) for i in range(16))],
    'folk': [(0, 'o', .75), (1, 'p', .38), (2, 'o', .6), (3, 'p', .42), *((i / 2, 'm', .34 if i % 2 else .22) for i in range(8))],
    'bossa': [(0, 'o', .6), (1.5, 'o', .4), (2, 'o', .5), (3.5, 'o', .38), (0, 's', .5), (1.5, 's', .45), (3, 's', .48), *((i / 2, 'm', .30 if i % 2 == 0 else .20) for i in range(8))],
    'swing': [(0, 'r', .5), (1, 'r', .42), (1.5, 'r', .28), (2, 'r', .48), (3, 'r', .42), (3.5, 'r', .28), (1, 'b', .35), (3, 'b', .38), (0, 'o', .35), (2, 'o', .28)],
    'waltz': [(0, 'o', .55), (1, 'b', .32), (2, 'b', .28), (1, 'r', .22)], 'toc': [(0, 'o', .5), (1, 's', .42), (2, 'o', .4), (2.5, 's', .3), (3, 's', .45)],
    'lacnhe': [(i / 2, 'm', .30 if i % 2 == 0 else .18) for i in range(8)],
}
KITS = {'kit_nhac': 48, 'kit': 0, 'kit_phong': 8, 'kit_jazz': 32, 'kit_choi': 40}
GM = {'piano': 0, 'epiano': 4, 'celesta': 8, 'glock': 9, 'musicbox': 10, 'vibes': 11, 'marimba': 12, 'reed': 20, 'accordion': 21, 'harmonica': 22, 'guitar': 24, 'steel': 25,
      'jazzgtr': 26, 'bass': 32, 'fbass': 33, 'violin': 40, 'cello': 42, 'contra': 43, 'pizz': 45, 'harp': 46, 'strings': 49, 'choir': 52, 'horn': 60, 'oboe': 68, 'bassoon': 70,
      'clarinet': 71, 'flute': 73, 'panflute': 75, 'shakuhachi': 77, 'whistle': 78, 'square': 80, 'warm': 89, 'koto': 107}
BOWED = {'reed', 'accordion', 'harmonica', 'violin', 'cello', 'contra', 'strings', 'choir', 'horn', 'oboe', 'bassoon', 'clarinet', 'flute', 'panflute', 'shakuhachi', 'whistle', 'square', 'warm'}
STILL = {'reed', 'accordion', 'warm'}                   # không nắn hơi từng nốt
TONE = {'piano': [('hp', 45), ('high', 3200, -6, .7)], 'epiano': [('hp', 60), ('high', 3500, -5, .7)], 'strings': [('hp', 90), ('high', 5000, -4, .7)], 'reed': [('hp', 70), ('high', 2200, -8, .7)],
        'accordion': [('hp', 120), ('high', 3000, -6, .7)], 'harmonica': [('hp', 200), ('high', 4000, -5, .7)], 'marimba': [('high', 3000, -4, .7)], 'cello': [('hp', 50), ('high', 4500, -3, .7)],
        'celesta': [('high', 4000, -5, .7)], 'musicbox': [('high', 5000, -4, .7)], 'glock': [('high', 5000, -5, .7)], 'violin': [('hp', 160), ('high', 4500, -6, .7)],
        'clarinet': [('high', 4500, -4, .7)], 'oboe': [('high', 4000, -4, .7)], 'flute': [('hp', 180), ('high', 6000, -3, .7)], 'steel': [('hp', 70), ('peak', 250, -2, 1.), ('high', 6000, -2, .7)],
        'whistle': [('hp', 300), ('high', 4000, -4, .7)], 'square': [('hp', 200), ('high', 2600, -10, .7)], 'warm': [('hp', 90), ('high', 3500, -5, .7)], 'horn': [('high', 3000, -3, .7)]}


# ── đọc bản nhạc ─────────────────────────────────────────────
def midi(name):
    m = re.match(r'([A-G])([#b]?)(\d)$', name)
    return 12 * (int(m[3]) + 1) + SEMI[m[1]] + {'#': 1, 'b': -1, '': 0}[m[2]]


def chord(name):
    top, _, bass = name.partition('/')
    m = re.match(r'([A-G][#b]?)(.*)$', top)
    root = midi(m[1] + '0') % 12
    return root, [(root + i) % 12 for i in QUAL[m[2]]], midi((bass or m[1]) + '0') % 12


def read(text, beats, where=''):
    """Chuỗi nốt -> [(phách, dài, [cao độ], cờ)]."""
    out, t = [], 0.
    for tok in text.replace('|', ' ').split():
        m = TOKEN.match(tok)
        if not m:
            raise ValueError(f'{where}: không đọc được "{tok}"')
        d = float(m[2])
        if m[1] != 'r':
            out.append((t, d, [midi(p) for p in m[1].split('+')], m[3]))
        t += d
    if abs(t - beats) > 1e-6:
        raise ValueError(f'{where}: {t} phách, cần {beats}')
    return out


def comp(names, pattern, meter, low=43, center=60):
    """Đệm theo hợp âm: bè trầm quanh `low`, các nốt trên đi gần nhau nhất."""
    out, prev = [], center
    for bar, name in enumerate(names):
        root, tones, bass = chord(name)
        b = low + (bass - low) % 12
        want = tones if len(tones) < 4 else tones[1:]       # hợp âm bốn nốt: bè trầm đã giữ nốt gốc
        up = sorted((p for pc in want for p in range(center - 9, center + 12) if p % 12 == pc and p > b + 4), key=lambda p: abs(p - prev))[:3]
        up.sort()
        prev = .5 * np.mean(up) + .5 * center
        for at, what, v, d in PATTERNS[pattern]:
            if at >= meter:
                continue
            ps = {'b': [b], '5': [b + 7], '8': [b + 12], 'c': up, '4': [up[0] + 12]}.get(what) or [up[min(int(what), len(up)) - 1]]
            out.append((bar * meter + at, min(d, meter - at) if d < 9 else meter, ps, '', v))
    return out


def beat(name, bars, meter, rng):
    """Nhịp trống theo ô; ô cuối câu bỏ bớt trống trầm giữa và thêm một nhấn tom nhỏ."""
    out = []
    for bar in range(bars):
        last = bar == bars - 1 and bars >= 4
        for at, k, v in DRUMS[name]:
            if at < meter and not (last and at >= meter - 1 and k in 'hr'):
                out.append((bar * meter + at, .3, [HIT[k]], '', v * rng.uniform(.88, 1.08)))
        if last and name not in ('lacnhe', 'waltz', 'swing'):
            out += [(bar * meter + meter - .5, .3, [HIT['x' if name != 'toc' else 's']], '', .30), (bar * meter + meter - .25, .3, [HIT['t']], '', .26)]
    return out


def half(s, meter):
    """Nửa đầu của một câu tám ô, dừng ở chỗ ngắt giữa câu."""
    bars = s['bars'] // 2
    out = {}
    for k, v in s['parts'].items():
        if ':' in v:
            keep, t = [], 0.
            for tok in v.replace('|', ' ').split():
                m = TOKEN.match(tok)
                d = min(float(m[2]), bars * meter - t)
                if d <= 0:
                    break
                keep.append(f'{m[1]}:{d:g}{m[3]}')
                t += d
            v = ' '.join(keep)
        out[k] = v
    return {**s, 'bars': bars, 'chords': ' '.join(s['chords'].split()[:bars]), 'parts': out}


def plan(p, dur):
    """Chọn dãy câu và tỉ lệ nhịp cho vừa `dur`. Trả (các câu, tỉ lệ nhịp, có câu kết hay không)."""
    beat = 60 / p['bpm']
    size = lambda s: s['bars'] * p['meter'] * beat
    body, ring = p['body'], p.get('ring', 3.5)
    if dur is None:
        return [p['intro'], *body, p['end']], 1., True, ring
    cut = [half(b, p['meter']) if b['bars'] >= 8 else b for b in body]
    opens = [([p['intro']], 0), ([], .08)] + ([([half(p['intro'], p['meter'])], .05)] if p['intro']['bars'] % 2 == 0 else [])
    for low, high in ((.84, 1.18), (.72, 1.36)):    # cue lỡ cỡ thì cho co giãn nhiều hơn một chút
        best = None
        for intro, dear in opens:
            for k in range(0, 200):
                for tail in (False, True):          # câu giữa cuối cùng chơi đủ hay chỉ nửa đầu
                    if tail and not k:
                        continue
                    mid = [body[i % len(body)] for i in range(k)]
                    if tail:
                        mid[-1] = cut[(k - 1) % len(body)]
                    seq = intro + mid + [p['end']]
                    t = sum(map(size, seq))
                    for f in (1., 1.5, .7):         # nốt cuối ngân dài hay ngắn hơn cho đỡ phải co nhịp
                        w = f * min(ring, .18 * dur)
                        r = (dur - w) / t
                        cost = abs(np.log(r)) + dear + (.25 if k == 0 else 0) + (.06 if tail else 0) + (0 if f == 1 else .05)
                        if low <= r <= high and (best is None or cost < best[0]):
                            best = (cost, seq, r, w)
                if t > dur * 2:
                    break
        if best:
            return best[1], best[2], True, best[3]
    return [p['intro'], *body], 1., False, 0.           # cue quá ngắn: chơi từ đầu rồi buông


def echo(ev, rng):
    """Câu trở lại thì tay đàn nhắc khẽ một vài nốt, để lần sau không y như lần trước."""
    out = []
    for t, d, m, flag, v in ev:
        if d >= 1 and '~' not in flag and 'h' not in flag and rng.random() < .22:
            out += [(t, d / 2, m, flag, v), (t + d / 2, d / 2, m, flag.replace('!', '') + '-', v)]
        else:
            out.append((t, d, m, flag, v))
    return out


def schedule(p, dur, rng):
    """-> {bè: [(t, dài, cao độ, lực, cờ)]} tính bằng giây, và thời điểm hết nốt."""
    seq, ratio, closed, ring = plan(p, dur)
    meter, base = p['meter'], 60 / p['bpm'] * ratio
    beats = [s['bars'] * meter for s in seq]
    total = sum(beats)
    hard = any(v[0] in KITS for v in p['voices'].values())        # có trống thì giữ nhịp chắc
    soft, lean = (.006, .0) if hard else (.032, .06)
    # nhịp thở: trôi chậm, mỗi câu hơi dồn giữa và chùng cuối, câu kết chậm hẳn
    grid = np.arange(0, total + .25, .25)
    knots = rng.normal(0, 1, len(grid) // 8 + 4)
    slow = 1 + p.get('rubato', soft) * np.interp(np.arange(len(grid)) / 8, np.arange(len(knots)), knots)
    start = 0
    for s, b in zip(seq, beats):
        u = (grid - start) / b
        inside = (u >= 0) & (u < 1)
        slow[inside] *= 1 - (.0 if hard else .025) * np.sin(np.pi * u[inside]) + p.get('lean', lean) * np.clip(u[inside] - .86, 0, 1) / .14
        start += b
    if closed:
        last = min(beats[-1], 8)
        slow *= 1 + (.12 if hard else .30) * np.clip((grid - (total - last)) / last, 0, 1) ** 2
    clock = np.concatenate([[0], np.cumsum(slow[:-1] * .25 * base)])
    if closed and dur is not None:
        clock *= (dur - ring) / clock[-1]

    def when(b):
        return float(np.interp(b, grid, clock))
    parts, at = {k: [] for k in p['voices']}, 0
    for i, (s, b) in enumerate(zip(seq, beats)):
        names = s.get('chords', '').split()
        turn = sum(q is s for q in seq[:i])     # lần thứ mấy câu này trở lại
        for who, what in s['parts'].items():
            where = f"{p.get('id', '')} câu {i} bè {who}"
            if isinstance(what, str) and ':' in what:
                ev = [(*e, None) for e in read(what, b, where)]
                if turn and p['voices'][who][0] in ('cam', 'go', 'bau', 'celesta', 'piano', 'musicbox', 'guitar', 'vibes'):
                    ev = echo(ev, rng)
            elif what in DRUMS:
                ev = beat(what, s['bars'], meter, rng)
            elif what == 'suốt':
                ev = [(0., b, [60], '', .7)]
            else:
                if len(names) != s['bars']:
                    raise ValueError(f'{where}: {len(names)} hợp âm cho {s["bars"]} ô')
                ev = comp(names, what, meter, *p.get('registers', {}).get(who, (43, 60)))
            for t, d, pitch, flag, v in ev:
                if p.get('swing') and abs(t % 1 - .5) < .01:
                    t += p['swing'] / 6
                arc = .70 + .30 * np.sin(np.pi * min(1, (t + .5) / b))
                pulse = 1. if t % meter < .01 else .90 if t % 1 < .01 else .82
                vel = (v or .78) * arc * pulse * s.get('dyn', .7) * (1 - .07 * min(turn, 2)) * rng.lognormal(0, .07)
                vel *= (1.25 if '!' in flag else 1) * (.62 if '-' in flag else 1)
                if turn and v and rng.random() < .10 and what not in DRUMS and what != 'suốt':
                    continue                    # lần trở lại bỏ bớt vài nốt đệm
                t0, t1 = when(at + t), when(at + t + d)
                jit = rng.normal(0, .005 if hard else .011) + p.get('lag', {}).get(who, 0)
                for j, x in enumerate(pitch):
                    parts[who].append((max(0, t0 + jit + j * rng.uniform(.006, .022)), t1 - t0, x, float(np.clip(vel, .05, 1.2)), flag))
        at += b
    for v in parts.values():
        v.sort(key=lambda e: e[0])
    return parts, float(clock[-1]), closed


# ── nhạc cụ tự tổng hợp ──────────────────────────────────────
def hz(m):
    return 440 * 2 ** ((np.asarray(m, float) - 69) / 12)


def bend(n, marks, rng, scoop=0., vib=(.2, 5., .3), drift=.03):
    """Đường cao độ (midi) từ các mốc [(mẫu, cao độ, giây trượt)]; rung vào dần sau `vib[2]` giây mỗi nốt."""
    y = np.full(n, float(marks[0][1]))
    depth = np.zeros(n)
    t = np.arange(n) / SR
    for i, (a, m, g) in enumerate(marks):
        if i:
            k = max(2, int(g * SR))
            s = max(0, a - k // 2)
            y += (m - marks[i - 1][1]) * (.5 - .5 * np.cos(np.pi * np.clip((np.arange(n) - s) / k, 0, 1)))
        e = marks[i + 1][0] if i + 1 < len(marks) else n
        depth[a:e] = np.clip((t[a:e] - a / SR - vib[2]) / .35, 0, 1)
    if scoop:
        y -= scoop * np.exp(-t / .045)
    depth = np.clip(dsp.smooth(depth, 60), 0, 1)
    rate = vib[1] * (1 + .10 * dsp.wander(rng, n, .7))
    y += vib[0] * depth * np.sin(2 * np.pi * np.cumsum(rate) / SR)
    return y + drift * dsp.wander(rng, n, 1.1)


def chains(notes, hold):
    """Gộp nốt luyến `~` vào dây đang ngân. -> [(t, hết, [(t, cao độ)], lực, cờ)]"""
    out = []
    for t, d, m, v, flag in notes:
        if '~' in flag and out and t - out[-1][0] > .28 * hold:      # dây đã gần tắt: gảy lại ở nốt cũ rồi uốn sang nốt mới
            out.append([t, t + max(d, hold), [(t, out[-1][2][-1][1]), (t + .06, m)], v, flag])
        elif '~' in flag and out:
            out[-1][2].append((t, m))
            out[-1][1] = t + max(d, hold * .6)
        else:
            out.append([t, t + (d + .10 if "'" in flag else max(d, hold)), [(t, m)], v, flag])
    return out


def string(rng, n, mid, vel, *, part, t60, bright, inh, pos, harm=False):
    """Dây gảy bằng cộng bồi âm: mỗi bồi âm tắt một tốc độ, gảy mạnh thì sáng hơn."""
    f = hz(mid)
    ph = 2 * np.pi * np.cumsum(f) / SR
    t = np.arange(n) / SR
    f0 = float(f[0])
    out = np.zeros(n)
    cut = bright * (.55 + .75 * vel)
    for k in range(1, part + 1):
        fk = f0 * k * np.sqrt(1 + inh * k * k)
        if fk > 14000 or (harm and k % 2):
            continue
        a = np.sin(np.pi * k * pos) / k ** .9 / np.sqrt(1 + (fk / cut) ** 3)
        d = t60 * (110 / f0) ** .35 / (1 + .16 * (k - 1) ** 1.25)
        m = min(n, int(d * 1.15 * SR))
        out[:m] += a * np.sin(ph[:m] * k * np.sqrt(1 + inh * k * k) + rng.uniform(-.3, .3)) * np.exp(-6.9 * t[:m] / d)
    return out * np.clip(t / .0015, 0, 1)


def plucked(notes, n, rng, kind):
    """cam: đàn cầm. bau: đàn một dây. go: đàn thùng gỗ dây mềm."""
    cfg = {'cam': dict(part=26, t60=5.2, bright=2300, inh=1.4e-4, pos=.13), 'bau': dict(part=9, t60=11., bright=1500, inh=0, pos=.38),
           'go': dict(part=22, t60=3.2, bright=2700, inh=2.4e-4, pos=.21)}[kind]
    vib = {'cam': (.13, 4.6, .35), 'bau': (.34, 5.1, .30), 'go': (.03, 5, .5)}[kind]
    slide = {'cam': .20, 'bau': .26, 'go': .10}[kind]
    out = np.zeros((n, 2))
    runs = chains(notes, {'cam': 4.2, 'bau': 3.4, 'go': 2.8}[kind])
    for i, (t, end, marks, v, flag) in enumerate(runs):
        if kind == 'bau' and i + 1 < len(runs):
            end = min(end, runs[i + 1][0] + .05)
        a = int(t * SR)
        k = min(n - a, int((end - t) * SR))
        if k < 400:
            continue
        depth = vib if 'v' not in flag else (vib[0] * 2.4, vib[1], .16)
        mid = bend(k, [(int((q - t) * SR), m, slide) for q, m in marks], rng, vib=depth, drift=.015)
        x = string(rng, k, mid, v, harm='h' in flag, **cfg) * v ** 1.2
        if kind != 'bau':                       # ngón tay chạm dây và thùng đàn đáp lại
            z = min(k, SR // 5)
            u = np.arange(z) / SR
            tap = dsp.noise(rng, z + 64, -2)[:z] * np.exp(-u / .010)
            box = ((104, 1, .05), (212, .6, .035), (395, .3, .02)) if kind == 'go' else ((86, 1, .06), (171, .6, .04), (318, .3, .02))
            x[:z] += (.035 * dsp.lp(tap, 2600) + .06 * sum(g * np.sin(2 * np.pi * f * u) * np.exp(-u / d) for f, g, d in box)) * v
        if kind == 'cam':                       # tiếng miết trên dây tơ
            for q, _ in marks[1:]:
                s, w = int((q - t - .10) * SR), int(.22 * SR)
                if 0 <= s < k - w:
                    x[s:s + w] += dsp.bp(dsp.noise(rng, w, -1), 1400, 5200) * np.hanning(w) * .016 * v
        x = dsp.fade(x, 0, min(.12, k / SR / 3))
        dsp.add(out, dsp.pan(x, float(np.clip((marks[0][1] - 60) / 60, -.35, .35)) if kind != 'bau' else 0), a)
    return out


def breath(notes, n, rng, kind):
    """Tiêu trúc: cả câu là một đường cao độ hơi liền."""
    out, group, groups = np.zeros(n), [], []
    notes = [(e[0], e[1] - (.26 if e[1] > 1.4 and i + 1 < len(notes) and '~' not in notes[i + 1][4] else 0), *e[2:])
             for i, e in enumerate(notes)]      # nốt dài thì nhả sớm để lấy hơi
    for e in notes:
        if group and e[0] - (group[-1][0] + group[-1][1]) > .10:
            groups.append(group)
            group = []
        group.append(e)
    if group:
        groups.append(group)
    for g in groups:
        t0 = g[0][0]
        rel = .30
        k = min(int((g[-1][0] + g[-1][1] - t0 + rel) * SR), n - int(t0 * SR))
        if k < 4000:
            continue
        t = np.arange(k) / SR
        marks = [(int((e[0] - t0) * SR), e[2], .19 if '~' in e[4] else .06) for e in g]
        deep = any('v' in e[4] for e in g)
        mid = bend(k, marks, rng, scoop=.25, vib=((.22 if deep else .13), 4.5, .40), drift=.05)
        env = np.zeros(k)
        for i, e in enumerate(g):
            a = marks[i][0]
            b = marks[i + 1][0] if i + 1 < len(g) else k
            u = np.arange(max(0, b - a)) / max(1, b - a)
            env[a:b] = e[3] * (.84 + .16 * np.sin(np.pi * u ** .8))
        env = np.clip(dsp.smooth(env, 70), 0, None)
        for i, e in enumerate(g[1:], 1):        # lấy lưỡi giữa hai nốt không luyến
            if '~' not in e[4]:
                env *= 1 - .28 * np.exp(-((t - marks[i][0] / SR) / .022) ** 2)
        env *= np.clip(t / .11, 0, 1) ** 1.3 * np.clip((k / SR - t) / rel, 0, 1) ** 1.5
        env = np.clip(env * (1 + .05 * dsp.wander(rng, k, 3)), 0, None)
        f = hz(mid)
        ph = 2 * np.pi * np.cumsum(f) / SR
        x = np.zeros(k)
        for h, a in enumerate((1, .40, .17, .07, .035), 1):
            x += a * np.sin(h * ph + .4 * h) * env ** (.9 + .35 * h)
        air = dsp.bp(dsp.noise(rng, k, -1), 700, 5200)
        x += air * (.030 * env ** .7 + .06 * np.exp(-t / .05) * g[0][3]) * np.clip(t / .01, 0, 1)
        z = dsp.lp(rng.standard_normal((k, 2)), 70, 2)
        narrow = z[:, 0] * np.cos(ph) + z[:, 1] * np.sin(ph)
        x += narrow / (np.std(narrow) + 1e-9) * env * .055
        dsp.add(out, x, int(t0 * SR))
    return dsp.stereo(out)


def pad(notes, n, rng, kind):
    """nen: nền ấm phồng xẹp chậm. hoi: nền gần như chỉ có hơi."""
    out = np.zeros((n, 2))
    for t, d, m, v, _ in notes:
        a = int(t * SR)
        k = min(int((d + 1.6) * SR), n - a)
        if k < 4000:
            continue
        u = np.arange(k) / SR
        env = np.clip(u / min(1.8, d * .45 + .3), 0, 1) ** 1.4 * np.clip((k / SR - u) / 1.9, 0, 1) ** 1.4
        env = env * (1 + .16 * dsp.wander(rng, k, .35))
        x = np.zeros((k, 2))
        f = float(hz(m))
        for side in (0, 1):
            for det in (-.0035, .0008, .0041):
                f1 = f * (1 + det * (1.2 if side else .9))
                ph = 2 * np.pi * np.cumsum(f1 * (1 + .0012 * dsp.wander(rng, k, .8))) / SR
                for h in range(1, 7):
                    if f1 * h < 3000:
                        x[:, side] += np.sin(h * ph + rng.uniform(0, 6)) / h ** (2.1 if kind == 'nen' else 3)
            if kind == 'hoi':
                z = dsp.lp(rng.standard_normal((k, 2)), 14, 2)
                w = z[:, 0] * np.cos(4 * np.pi * f * u) + z[:, 1] * np.sin(4 * np.pi * f * u)
                x[:, side] = .45 * x[:, side] + .9 * w / (w.std() + 1e-9)
        dsp.add(out, x * env[:, None] * v, a)
    return out


def dust(notes, n, rng, kind):
    """bụi: tiếng đĩa than cũ, xì rất khẽ và lách tách thưa."""
    out = np.zeros((n, 2))
    a, b = int(notes[0][0] * SR), min(n, int((notes[-1][0] + notes[-1][1]) * SR))
    k = b - a
    x = np.stack([dsp.bp(dsp.noise(rng, k, -1), 700, 6500) for _ in range(2)], 1) * .06
    for _ in range(int(k / SR * 9)):
        w = int(rng.uniform(.0006, .003) * SR)
        s = rng.integers(0, k - w)
        x[s:s + w] += (rng.standard_normal(w) * np.hanning(w) * rng.lognormal(-1.6, .7))[:, None] * rng.uniform(.4, 1, 2)
    out[a:b] = dsp.lp(x, 6000) * np.clip(np.minimum(np.arange(k), np.arange(k)[::-1]) / SR / 1.5, 0, 1)[:, None]
    return out


# ── nhạc cụ thu mẫu FluidR3_GM ───────────────────────────────
def _var(x):
    out = [x & 127]
    while x > 127:
        x >>= 7
        out.append(x & 127 | 128)
    return bytes(out[::-1])


def smf(events):
    """[(giây, bytes)] -> tệp MIDI một rãnh, 1920 tick mỗi giây."""
    body, last = b'\x00\xff\x51\x03\x07\xa1\x20', 0
    for t, msg in sorted(events, key=lambda e: e[0]):
        tick = max(last, int(round(t * 1920)))
        body += _var(tick - last) + msg
        last = tick
    body += b'\x00\xff\x2f\x00'
    return b'MThd\x00\x00\x00\x06\x00\x00\x00\x01\x03\xc0' + b'MTrk' + len(body).to_bytes(4, 'big') + body


def synth(ev, n):
    """[(giây, bytes)] -> âm thanh khô qua fluidsynth, tắt vang và chorus của nó."""
    ev = [(q + .02, msg) for q, msg in ev]
    with tempfile.TemporaryDirectory() as tmp:
        mid, wav = Path(tmp) / 'a.mid', Path(tmp) / 'a.wav'
        mid.write_bytes(smf(ev))
        subprocess.run(['fluidsynth', '-ni', '-q', '-r', str(SR), '-R', '0', '-C', '0', '-g', '0.5', '-O', 'float', '-T', 'wav', '-F', str(wav), str(SF2), str(mid)],
                       check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        x = sf.read(wav, always_2d=True)[0]
    x = x[:n]
    return np.pad(x, ((0, n - len(x)), (0, 0)))


def drums(notes, n, rng, kind):
    ev = [(0, bytes([0xB9, 0, 0])), (0, bytes([0xC9, KITS[kind]]))]
    for t, d, m, v, _ in notes:
        ev += [(t, bytes([0x99, int(m), int(np.clip(20 + 96 * v, 8, 118))])), (t + .12, bytes([0x89, int(m), 40]))]
    x = synth(ev, n)
    return dsp.eq(x, [('hp', 45), ('low', 110, 1.5, .7), ('high', 5500, -7, .7)] if kind in ('kit_phong', 'kit') else [('hp', 40), ('high', 7000, -4, .7)])


def sampled(notes, n, rng, kind):
    """Nhạc cụ có mẫu thu. Bè kéo và thổi có nắn hơi (CC11) và luyến (pitch bend)."""
    bow, ev, runs = kind in BOWED, [], []
    for e in notes:                             # nốt luyến không gảy lại mà uốn từ nốt đang ngân
        if '~' in e[4] and runs and abs(e[2] - runs[-1][0][2]) <= 11 and e[0] - (runs[-1][-1][0] + runs[-1][-1][1]) < .3:
            runs[-1].append(e)
        else:
            runs.append([e])
    for c in range(8):
        ev += [(0, bytes([0xC0 | c, GM[kind]])), *((0, bytes([0xB0 | c, k, v])) for k, v in ((101, 0), (100, 0), (6, 12), (7, 100)))]
    for i, run in enumerate(runs):
        c, (t, d, m, v, _) = i % 8, run[0]      # mỗi câu một kênh, để đuôi ngân câu trước không bị uốn theo
        end = run[-1][0] + (run[-1][1] + .05 if bow else max(run[-1][1], .3) * 1.02)
        if kind in LIFT:
            up = sum(u for lo, hi, u in LIFT[kind] if lo <= m <= hi) - 9
            ev.append((t, bytes([0xB0 | c, 7, round(100 * 10 ** (up / 40))])))
        ev += [(t, bytes([0xE0 | c, 0, 64])), (t + .001, bytes([0x90 | c, int(m), int(np.clip(28 + 78 * v, 12, 118))])), (end, bytes([0x80 | c, int(m), 40]))]
        for old, (q, _, x, _, _) in zip(run, run[1:]):
            for j in range(13):
                at = old[2] + (x - old[2]) * (.5 - .5 * np.cos(np.pi * j / 12)) - m
                val = int(np.clip(8192 + at / 12 * 8191, 0, 16383))
                ev.append((q - .05 + .15 * j / 12, bytes([0xE0 | c, val & 127, val >> 7])))
        if bow and kind not in STILL:
            for q, w, _, u, _ in run:
                k = max(3, int(w * 16))
                for j in range(k):
                    e = .60 + .40 * np.sin(np.pi * (j / (k - 1)) ** .75) if w > .8 and len(run) == 1 else .92
                    ev.append((q + j / (k - 1) * w, bytes([0xB0 | c, 11, int(np.clip(127 * e * (.75 + .3 * u), 1, 127))])))
    x = synth(ev, n)
    return dsp.eq(x, TONE[kind]) if kind in TONE else x


LIFT = {'vibes': ((64, 66, 4.), (79, 85, 9.), (86, 108, 7.))}      # quãng mẫu thu bị nhỏ trong bộ tiếng: (từ, đến, bù dB)


PLAYERS = {**{k: plucked for k in ('cam', 'bau', 'go')}, 'tieu': breath, 'nen': pad, 'hoi': pad, 'bui': dust, **{k: drums for k in KITS}, **{k: sampled for k in GM}}


# ── dựng ─────────────────────────────────────────────────────
LEVEL = -18.                    # LUFS của bản phối khi đứng một mình; mức trong phim do bản trộn quyết định


def perform(p, dur=None, seed=0):
    """Trả (bản phối, stem từng bè, nốt từng bè, chơi trọn câu kết hay không). Stem cộng lại đúng bằng bản phối."""
    rng = np.random.default_rng([p.get('so', 0), seed])
    score, stop, closed = schedule(p, dur, rng)
    n = int(round((dur if dur is not None else stop + p.get('ring', 3.)) * SR))
    stems = {}
    for who, notes in score.items():
        notes = [e for e in notes if e[0] * SR < n - 4000]
        if not notes:
            continue
        inst, gain, pan, wet = p['voices'][who]
        x = PLAYERS[inst](notes, n, rng, inst)
        x = dsp.pan(x, pan) if pan else x
        loud = np.percentile(dsp.block_loudness(x), 95)
        if loud < -90:
            continue
        x = dsp.space(x * dsp.undb(-20 + gain - loud), p.get('room', 'nhạc'), wet)[:n]
        x = dsp.eq(np.pad(x, ((0, n - len(x)), (0, 0))), [('hp', 32), ('low', 110, p.get('low', -1.), .7), ('peak', 320, -1.5, .8), ('high', 8000, p.get('high', -1.), .7)])
        stems[who] = dsp.fade(x, .01, min(1.0, n / SR / 6) if closed else min(3., n / SR / 3))
    g = dsp.undb(LEVEL - dsp.lufs(sum(stems.values())))
    ride = dsp.limiter(sum(stems.values()) * g, -2.)[1][:, None]         # một đường ghìm đỉnh chung cho mọi bè nên tổng vẫn khớp
    stems = {k: (v * g * ride).astype(np.float32) for k, v in stems.items()}
    return sum(stems.values()), stems, score, closed
