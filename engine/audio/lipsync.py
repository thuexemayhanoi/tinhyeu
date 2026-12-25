"""Khẩu hình tiếng Việt từ một câu đọc: căn từng âm tiết vào sóng âm rồi sinh hình miệng theo khung.

    track(wav, text, fps=30) -> {'fps', 'frames': [{'v', 'open'}], 'syllables': [[t0, t1, 'chữ']]}
    score(track, wav)        -> số đo khớp

Tiếng Việt đơn âm tiết nên mỗi chữ là một âm tiết. Quy hoạch động chọn ranh giới sao cho: âm tiết
không trùm lên khoảng lặng, dài hợp với cấu tạo vần, bắt đầu ở chỗ phổ đổi, phụ âm xát rơi vào chỗ
nhiều cao tần, nguyên âm trước/sau rơi đúng vùng phổ. Nếu cạnh wav có `<wav>.align.json` (tts.py
sinh bằng whisper) thì dùng làm neo mềm, không phụ thuộc hẳn vào nó.

v: X nghỉ · M môi khép · F răng chạm môi · L đầu lưỡi · K hở hẹp · A E O U nguyên âm.  open: 0..1

Nguồn: chuyển thể từ thuexemayhanoi/stickman-studio@5885196 (historical/audio/lipsync.py), cùng chủ sở hữu, chủ dự án cho phép dùng lại.
"""
import json
import re
import unicodedata
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy import signal

HOP = .01                       # bước căn âm tiết
LEAD = .025                     # miệng đi trước tiếng chừng nửa khung
JAW = {'X': 0., 'M': 0., 'F': .14, 'L': .42, 'K': .38, 'E': .62, 'U': .42, 'O': .80, 'A': 1.}
ONSETS = ('ngh', 'ng', 'nh', 'ch', 'tr', 'th', 'ph', 'kh', 'gh', 'gi', 'qu', 'b', 'c', 'd', 'đ', 'g', 'h',
          'k', 'l', 'm', 'n', 'p', 'q', 'r', 's', 't', 'v', 'x')
ONSET_V = {**dict.fromkeys(('m', 'b', 'p'), 'M'), **dict.fromkeys(('ph', 'v'), 'F'),
           **dict.fromkeys(('l', 'n', 't', 'đ', 'd', 'th', 'nh', 'gi'), 'L')}
VOWEL_V = {**dict.fromkeys('aăâ', 'A'), **dict.fromkeys('eêiy', 'E'), **dict.fromkeys('oôơ', 'O'),
           **dict.fromkeys('uư', 'U')}
HISS = {'s': 1., 'x': 1., 'ch': .8, 'tr': .8, 'gi': .6, 'd': .6, 'r': .5, 'kh': .5, 'th': .5, 'ph': .5, 'h': .3,
        't': .5, 'k': .3, 'c': .3, 'qu': .3}
# số bước 10 ms từ đầu âm tiết (lúc bắt đầu khép/xát) tới lúc nguyên âm bật ra
ONSET_LEN = {**dict.fromkeys(('s', 'x'), 10), **dict.fromkeys(('ch', 'tr', 'kh', 'th', 'ph'), 8),
             **dict.fromkeys(('h', 'gi', 'd', 'r', 'qu', 't', 'k', 'c'), 6), '': 1}
FRONT = {'E': 1., 'A': 0., 'O': -.8, 'U': -.8}
LIGHT = set('là và mà thì của đã có cho với ở được cũng một những các đi ra vào lại rồi'.split())
TONES = dict.fromkeys(map(ord, '\u0300\u0301\u0303\u0309\u0323'))


def bare(word):
    """Bỏ dấu thanh, giữ ă â ê ô ơ ư đ."""
    return unicodedata.normalize('NFC', unicodedata.normalize('NFD', word.lower()).translate(TONES))


def parts(word):
    """Chữ -> (phụ âm đầu, vần nguyên âm, phụ âm cuối)."""
    w = bare(word)
    on = next((o for o in ONSETS if w.startswith(o)), '')
    if on == 'gi' and (len(w) == 2 or w[2] not in 'aăâeêioôơuư'):
        return 'gi', 'i', w[2:]                                 # gì, gìn
    rest = w[len(on):]
    m = re.match(r'[aăâeêioôơuưy]+', rest)
    if not m:
        return on, '', rest
    return on, m.group(), rest[m.end():]


def shapes(word):
    """Chuỗi (khẩu hình, tỉ lệ thời gian) của một âm tiết."""
    on, vow, coda = parts(word)
    seq = []
    if on:
        seq.append((ONSET_V.get(on, 'K'), .24))
    if on == 'qu':
        seq.append(('U', .12))
    if not vow:                                                 # tiếng ngoại hay viết tắt
        vow = 'ơ'
    v = [VOWEL_V[c] for c in vow]
    core = .52 if coda else .72
    if vow in ('ia', 'iê', 'yê'):
        run = [('E', .7), ('A' if vow == 'ia' else 'E', .3)]
    elif vow in ('ua', 'uô', 'ưa', 'ươ'):
        run = [('U', .55), ('A' if vow[1] == 'a' else 'O', .45)]
    elif len(v) == 1:
        run = [(v[0], 1.)]
    elif len(v) == 2 and vow in ('oa', 'oe', 'oă', 'uê', 'uy', 'uâ', 'uơ'):
        run = [('U', .25), (v[1], .75)]                         # âm đệm lướt nhanh
    elif len(v) == 2:
        run = [(v[0], .62), (v[1], .38)]                        # nguyên âm chính + bán âm cuối
    else:
        run = [('U' if vow[0] in 'ou' else v[0], .3), (v[1], .42), (v[-1], .28)]
    seq += [(s, r * core) for s, r in run]
    if coda in ('m', 'p'):
        seq.append(('M', .24))
    elif coda in ('ng', 'c') and vow[-1] in 'oôu':
        seq += [('U', .10), ('M', .14)]                         # ông, học: khép môi khi đóng lưỡi
    elif coda:
        seq.append(('L' if coda in ('n', 't') else 'K', .22))
    total = sum(r for _, r in seq)
    out = []
    for s, r in seq:
        if out and out[-1][0] == s:
            out[-1] = (s, out[-1][1] + r / total)
        else:
            out.append((s, r / total))
    return out


DIGITS = 'không một hai ba bốn năm sáu bảy tám chín'.split()


def words(text):
    """[(chữ, có dấu ngắt ngay sau không)]. Số viết bằng chữ số nên được chuẩn hóa trước (tts.py đã làm)."""
    text = re.sub(r'\[[^\]]*\]', ' ', text)
    text = re.sub(r'\d', lambda m: f' {DIGITS[int(m.group())]} ', text)
    out = []
    for m in re.finditer(r'[^\W\d_]+|[.,;:!?…—–-]', unicodedata.normalize('NFC', text)):
        if m.group()[0].isalpha():
            out.append([m.group(), False])
        elif out and m.group() not in '-':
            out[-1][1] = True
    if out:
        out[-1][1] = True
    return [tuple(w) for w in out]


def load(wav):
    if isinstance(wav, np.ndarray):
        return wav.astype(np.float64), 48000
    x, sr = sf.read(str(wav), dtype='float64')
    return (x.mean(axis=1) if x.ndim > 1 else x), sr


def features(x, sr):
    """Theo bước 10 ms: mức dB, có tiếng/không, độ xát, độ sáng nguyên âm, độ đổi phổ."""
    n, h = 2048 if sr > 30000 else 1024, int(HOP * sr)
    frames = max(1, len(x) // h)
    pad = np.pad(x, (n // 2, n))
    idx = np.arange(frames)[:, None] * h + np.arange(n)
    p = np.abs(np.fft.rfft(pad[idx] * np.hanning(n), axis=1)) ** 2 + 1e-12
    f = np.fft.rfftfreq(n, 1 / sr)

    def band(lo, hi):
        return p[:, (f >= lo) & (f < hi)].sum(axis=1)
    son = band(80, 4000)
    level = 10 * np.log10(son + band(4000, 11000))
    top = np.percentile(level, 95)
    act = (level > top - 34).astype(float)
    act = signal.medfilt(act, 3)
    hiss = 10 * np.log10(band(3500, 11000) / son)
    front = 10 * np.log10(band(1700, 3300) / band(250, 1000))
    edges = np.geomspace(100, min(9000, sr / 2.2), 25)
    mel = np.stack([10 * np.log10(band(a, b) + 1e-9) for a, b in zip(edges, edges[1:])], axis=1)
    mel = np.maximum(mel, mel.max() - 55)
    k = 3
    m = np.pad(mel, ((k, k), (0, 0)), mode='edge')
    flux = np.sqrt(np.mean((m[2 * k:] - m[:-2 * k]) ** 2, axis=1))
    flux /= np.percentile(flux, 95) + 1e-9
    rise = np.clip(np.gradient(signal.medfilt(level, 3)), -4, 4) / 4

    def z(v):
        s = v[act > 0] if act.any() else v
        return np.clip((v - np.median(s)) / (np.std(s) + 1e-9), -2, 2)
    return dict(level=level, top=top, act=act, hiss=z(hiss), front=z(front), flux=np.clip(flux, 0, 1), rise=rise)


def expected(ws, active):
    """Độ dài chờ đợi (số bước) của từng âm tiết, co cho vừa tổng thời gian có tiếng."""
    d = []
    for i, (w, stop) in enumerate(ws):
        on, vow, coda = parts(w)
        v = 1. + .12 * bool(on) + .12 * (len(vow) > 1) + .10 * (coda in ('m', 'n', 'ng', 'nh'))
        if coda in ('p', 't', 'c', 'ch'):
            v *= .85
        if w.lower() in LIGHT:
            v *= .82
        if stop:
            v *= 1.35
        d.append(v)
    d = np.array(d)
    return d * active / d.sum()


def align(x, sr, text, anchors=None):
    """-> (danh sách [t0, t1, chữ], features)"""
    ws, F = words(text), features(x, sr)
    T, N = len(F['act']), len(ws)
    if not N:
        return [], F
    want = expected(ws, max(F['act'].sum(), N * 4))
    csum = {k: np.concatenate([[0], np.cumsum(F[k])]) for k in ('act', 'hiss', 'front')}
    act = csum['act']
    quiet = np.arange(T + 1) - act
    # nguyên âm bật ra ở chỗ phổ đổi mạnh và năng lượng đang lên
    burst = np.convolve(1.1 * F['flux'] + .5 * F['rise'], [.25, .5, .25], 'same')
    INF = 1e9
    begin = act * 1.0                                          # bỏ sót tiếng ở đầu thì phạt
    E, back_s, back_e = None, [], []
    for i, (w, _) in enumerate(ws):
        on, vow, _c = parts(w)
        lmax = int(np.clip(want[i] * 3.2, 24, 90))
        hiss_want, front_want = HISS.get(on, -.3) * 1.2, None
        core = [s for s, _r in shapes(w) if s in FRONT]
        if core:
            front_want = FRONT[core[len(core) // 2]] * .9
        s = np.arange(T + 1)
        best, arg = np.full(T + 1, INF), np.zeros(T + 1, int)
        lag = ONSET_LEN.get(on, 5)
        head = begin - 1.3 * burst[np.minimum(s + lag, T - 1)]
        a6 = np.minimum(s + max(lag - 1, 3), T)
        head = head + .35 * ((csum['hiss'][a6] - csum['hiss'][s]) / np.maximum(a6 - s, 1) - hiss_want) ** 2
        for L in range(5, min(lmax, T) + 1):
            s0 = s[:T + 1 - L]
            e0 = s0 + L
            c = head[s0] + 2.2 * np.log(L / want[i]) ** 2 + 1.0 * (quiet[e0] - quiet[s0])
            if front_want is not None:
                a, b = s0 + int(L * .35), s0 + max(int(L * .75), int(L * .35) + 1)
                c = c + .5 * ((csum['front'][b] - csum['front'][a]) / (b - a) - front_want) ** 2
            if anchors:
                gap = np.abs((s0 + e0) / 2 * HOP - (anchors[i][0] + anchors[i][1]) / 2) / .07
                c = c + np.where(gap < 2, gap ** 2, 4 * gap - 4) * .9
            hit = c < best[e0]
            best[e0[hit]] = c[hit]
            arg[e0[hit]] = s0[hit]
        E = best
        back_s.append(arg)
        # khoảng hở tới âm tiết sau: chỉ rẻ khi thật sự im
        prev = np.maximum.accumulate(np.arange(T + 1) * 1)
        low = E - act
        run = np.minimum.accumulate(low)
        src = np.where(low <= run, prev, 0)
        src = np.maximum.accumulate(src)
        back_e.append(src)
        jump = .0 if ws[i][1] else .5
        same = E
        moved = run + act + jump
        begin = np.minimum(same, moved)
        back_e[-1] = np.where(same <= moved, np.arange(T + 1), src)
    end = int(np.argmin(E + (act[-1] - act)))
    spans = []
    for i in range(N - 1, -1, -1):
        s0 = int(back_s[i][end])
        spans.append([round(s0 * HOP, 3), round(end * HOP, 3), ws[i][0]])
        if i:
            end = int(back_e[i - 1][s0])
    return spans[::-1], F


def _sidecar(wav):
    if isinstance(wav, (str, Path)):
        p = Path(str(wav) + '.align.json')
        if p.exists():
            return json.loads(p.read_text('utf-8'))
    return None


def _anchors(side, ws):
    """Mốc whisper chỉ dùng khi khớp từng chữ với câu cần căn."""
    got = [(a + .015, b + .015, re.sub(r'[^\w]', '', t).lower()) for a, b, t in side.get('words', [])] if side else []
    got = [g for g in got if g[2]]
    if len(got) != len(ws) or sum(g[2] == w.lower() for g, (w, _) in zip(got, ws)) < .8 * len(ws):
        return None
    return got


def track(wav, text, fps=30):
    x, sr = load(wav)
    side = _sidecar(wav)
    if side and side.get('norm') and side.get('text') == text:
        text = side['norm']                                     # lời đọc thật: số đã thành chữ, tên đã phiên âm
    ws = words(text)
    spans, F = align(x, sr, text, _anchors(side, ws))
    segs = []                                                   # (t0, t1, khẩu hình)
    for t0, t1, w in spans:
        t = t0
        for s, r in shapes(w):
            segs.append([t, t + r * (t1 - t0), s])
            t += r * (t1 - t0)
    return paint(segs, spans, F, int(np.ceil(len(x) / sr * fps)), fps)


def paint(segs, spans, F, count, fps):
    """Chuỗi khẩu hình theo giây -> khung hình miệng, độ mở theo năng lượng tiếng."""
    # độ mở theo năng lượng: vào nhanh, ra chậm
    lev = np.clip((F['level'] - (F['top'] - 30)) / 30, 0, 1) ** 1.25
    env, cur = np.empty_like(lev), 0.
    for i, v in enumerate(lev):
        cur += (v - cur) * (.55 if v > cur else .28)
        env[i] = cur
    # mỗi bước 10 ms một khẩu hình; hở trên 80 ms thì ngậm miệng
    T = len(env)
    lab = np.full(T, 'X')
    for a, b, s in segs:
        lab[int(round(a / HOP)):max(int(round(b / HOP)), int(round(a / HOP)) + 1)] = s
    still = F['act'] < .5
    edge = np.flatnonzero(np.diff(np.concatenate([[0], still.astype(int), [0]])))
    for a, b in edge.reshape(-1, 2):
        if b - a >= 8:
            lab[a:b] = 'X'
    jaw = np.array([JAW[s] for s in lab])
    want = jaw * (.25 + .75 * env)
    want[lab == 'X'] = 0
    k = np.array([1, 2, 3, 2, 1.]) / 9
    want = np.convolve(np.pad(want, 2, mode='edge'), k, 'valid')
    frames = []
    for i in range(count):
        t = int(np.clip(((i + .5) / fps + LEAD) / HOP, 0, T - 1))
        frames.append({'v': str(lab[t]), 'open': round(float(want[t]), 3)})
    # môi khép ngắn hơn một khung vẫn phải hiện: ghim vào khung gần nhất
    for a, b, s in segs:
        if s not in 'MF' or b - a <= 0:
            continue
        i = int(np.clip(((a + b) / 2 - LEAD) * fps, 0, count - 1))
        if frames[i]['v'] != 'X':
            frames[i] = {'v': s, 'open': 0. if s == 'M' else min(frames[i]['open'], .16)}
    for fr in frames:
        if fr['v'] in 'XM':
            fr['open'] = 0.
        elif fr['v'] == 'F':
            fr['open'] = min(fr['open'], .16)
    return {'fps': fps, 'frames': frames, 'syllables': spans}


def score(tr, wav):
    """Đo khớp: tương quan độ mở–năng lượng, miệng khép khi im, môi khép ở M, lệch thời điểm (ms)."""
    x, sr = load(wav)
    F = features(x, sr)
    fps, fr = tr['fps'], tr['frames']
    mid = np.clip(((np.arange(len(fr)) + .5) / fps / HOP).astype(int), 0, len(F['act']) - 1)
    lev = np.clip((F['level'] - (F['top'] - 30)) / 30, 0, 1)
    op = np.array([f['open'] for f in fr])
    e = lev[mid]
    # tương quan tính trên đường mở miệng theo âm tiết (bỏ qua nét khép phụ âm một khung)
    slow = np.array([1, 1, 1.]) / 3
    corr = float(np.corrcoef(np.convolve(op, slow, 'same'), np.convolve(e, slow, 'same'))[0, 1]) if len(op) > 4 else 0.
    # khung im: im cả 60 ms quanh khung
    calm = np.array([F['act'][max(0, m - 3):m + 4].max() < .5 for m in mid])
    quiet_ok = float(np.mean(op[calm] <= .03)) if calm.any() else 1.
    hit = need = 0
    for t0, t1, w in tr['syllables']:
        t = t0
        for s, r in shapes(w):
            d = r * (t1 - t0)
            if s == 'M':
                need += 1
                a = int(np.clip((t - LEAD) * fps - 1, 0, len(fr) - 1))
                b = int(np.clip((t + d - LEAD) * fps + 1, 0, len(fr) - 1))
                hit += any(f['open'] <= .03 for f in fr[a:b + 1])
            t += d
    # lệch thời điểm: đầu âm tiết so với điểm phổ đổi mạnh gần nhất (đỉnh cục bộ), trong ±120 ms
    peaks = signal.find_peaks(F['flux'], height=.25, distance=4)[0] * HOP
    off = [np.min(np.abs(peaks - s[0])) for s in tr['syllables']] if len(peaks) else []
    out = {'corr_open_energy': round(corr, 3), 'closed_in_silence': round(quiet_ok, 3),
           'm_closed': round(hit / need, 3) if need else 1., 'm_count': need,
           'mean_offset_ms': round(float(np.mean(off)) * 1000, 1) if off else None}
    side = _sidecar(wav)
    got = _anchors(side, [(s[2], False) for s in tr['syllables']])
    if got:
        d = [((s[0] + s[1]) - (g[0] + g[1])) / 2 for s, g in zip(tr['syllables'], got)]
        out['vs_whisper_ms'] = round(float(np.mean(np.abs(d))) * 1000, 1)
    return out
