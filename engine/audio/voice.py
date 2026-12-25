"""Lời thoại tiếng Việt offline theo hồ sơ VOX: `say('VOX-001', 'Anh nhớ em.', 'khẽ')` trả về đường dẫn wav khô 48 kHz và siêu dữ liệu.

Model VieNeu-TTS v3 Turbo (Apache-2.0) chạy ở tiến trình riêng trong ~/.vieneu-tts; whisper nghe lại từng câu, sai nhiều thì đọc lại.
Kết quả giữ trong out/cache/voice theo lời + hồ sơ + cách xử lý. Cạnh wav có `.align.json` để lipsync căn chữ. Chuyển và rút gọn từ stickman-studio (cùng chủ).
"""
import atexit
import hashlib
import json
import os
import re
import subprocess
import sys
import unicodedata
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy import signal

from engine.registry import ROOT, get
from . import dsp

SR = dsp.SR
HOME = Path(os.environ.get('VIENEU_TTS_HOME', Path.home() / '.vieneu-tts'))
CACHE = ROOT / 'out/cache/voice'
LEVEL = -20.                      # LUFS mỗi câu trước khi trộn
REV = 1                           # đổi khi đổi cách xử lý tiếng
FAIL, DOUBT = .25, .12            # sai lệch ký tự: trên mức nghi thì đọc lại, giữ bản rõ nhất

# Cảm xúc: tốc độ nhân, cao độ cộng (nửa cung), hơi, mức (dB), nhiệt độ, nhãn đứng đầu câu cho model, độ thì thầm, EQ thêm
TONES = {
    'thường': {},
    'ngọt': dict(speed=.95, pitch=.3, breath=.07, temperature=.05, eq=[('high', 6500, 1., .7)]),
    'khẽ': dict(speed=.92, breath=.12, gain=-3., eq=[('high', 4500, -1.5, .7), ('low', 220, 1.5, .7)]),
    'thì thầm': dict(speed=.92, gain=-6., whisper=.70),
    'vui': dict(speed=1.05, pitch=.7, gain=.5, temperature=.1, eq=[('peak', 3000, 1.5, .9)]),
    'buồn': dict(speed=.87, pitch=-.6, gain=-2., breath=.08, temperature=-.05, eq=[('high', 5000, -2., .7)]),
    'dỗi': dict(speed=1.02, pitch=.4, gain=0., temperature=.1, eq=[('peak', 1500, 1.5, 1.)]),
    'giận': dict(speed=1.10, pitch=.5, gain=1.5, temperature=.1, eq=[('peak', 2600, 2.5, .9), ('low', 200, -2., .7)]),
    'gọi': dict(speed=.97, pitch=.8, gain=2., eq=[('peak', 2600, 2.5, .9), ('low', 200, -2., .7)]),
    'cười': dict(tag='[cười] ', temperature=.05, pitch=.3),
    'thở dài': dict(tag='[thở dài] ', speed=.93, gain=-1.5, pitch=-.3),
}


class Worker:
    """Tiến trình VieNeu + whisper, nạp model một lần rồi giữ sống giữa các câu."""

    def __init__(self):
        py = HOME / 'venv/bin/python'
        if not py.exists():
            raise RuntimeError(f'chưa cài VieNeu-TTS ở {HOME}; xem docs/ARCHITECTURE.md, mục Giọng nói')
        env = dict(os.environ, OMP_NUM_THREADS=os.environ.get('TY_AUDIO_THREADS', '2'))
        self.log = open(CACHE / 'worker.log', 'a')
        self.p = subprocess.Popen([str(py), str(Path(__file__).with_name('voice_worker.py')), 'int8'], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=self.log, text=True, env=env)

    def ask(self, **job):
        self.p.stdin.write(json.dumps(job, ensure_ascii=False) + '\n')
        self.p.stdin.flush()
        line = self.p.stdout.readline()
        if not line:
            raise RuntimeError(f'tiến trình giọng chết, xem {CACHE}/worker.log')
        res = json.loads(line)
        if not res.pop('ok'):
            raise RuntimeError(res['error'])
        return res

    def close(self):
        if self.p.poll() is None:
            self.p.stdin.close()
            self.p.wait(timeout=20)
        self.log.close()


_live = {}


def worker():
    w = _live.get(os.getpid())
    if w is None or w.p.poll() is not None:
        CACHE.mkdir(parents=True, exist_ok=True)
        w = _live[os.getpid()] = Worker()
        atexit.register(w.close)
    return w


# ── xử lý tiếng ──────────────────────────────────────────────
def trim(x, head=.04, tail=.11, floor=-46.):
    n = int(.01 * SR)
    k = len(x) // n
    lev = 10 * np.log10(np.mean(x[:k * n].reshape(k, n) ** 2, axis=1) + 1e-12)
    on = np.flatnonzero(lev > max(floor, lev.max() - 45))
    if not len(on):
        return x
    return x[max(0, on[0] * n - int(head * SR)):min(len(x), (on[-1] + 1) * n + int(tail * SR))]


def rubber(x, tempo=1., pitch=0., formant=0.):
    """Đổi tốc độ, cao độ và cộng hưởng ống thanh độc lập (nửa cung)."""
    steps = []
    if abs(formant) > .01:
        steps.append(f'rubberband=pitch={2 ** (formant / 12):.6f}:tempo={tempo:.5f}:pitchq=quality:formant=shifted')
        tempo = 1.
    if abs(pitch - formant) > .01 or abs(tempo - 1) > .002:
        steps.append(f'rubberband=pitch={2 ** ((pitch - formant) / 12):.6f}:tempo={tempo:.5f}:pitchq=quality:formant=preserved')
    if not steps:
        return x
    x = np.pad(x, int(.2 * SR))                             # rubberband làm mờ mép: chừa lặng, cắt lại sau
    raw = ['-f', 'f32le', '-ar', str(SR), '-ac', '1']
    p = subprocess.run(['ffmpeg', '-v', 'error', *raw, '-i', 'pipe:0', '-af', ','.join(steps), *raw, 'pipe:1'], input=x.astype(np.float32).tobytes(), capture_output=True, check=True)
    return np.frombuffer(p.stdout, np.float32).astype(np.float64)


def breathy(x, amount, rng):
    """Trộn lớp hơi: giữ đường bao phổ của lời, thay nguồn rung bằng nhiễu."""
    n = 1024
    _, _, z = signal.stft(x, SR, nperseg=n, noverlap=n * 3 // 4)
    mag = signal.convolve2d(np.abs(z), np.hanning(13)[:, None] / np.hanning(13).sum(), 'same')
    f = np.fft.rfftfreq(n, 1 / SR)[:, None]
    mag = mag * np.clip((f / 1200) ** .8, .05, 1.6) * (f < 11000)
    _, air = signal.istft(mag * np.exp(2j * np.pi * rng.random(z.shape)), SR, nperseg=n, noverlap=n * 3 // 4)
    air = np.pad(air, (0, max(0, len(x) - len(air))))[:len(x)]
    air *= np.sqrt(np.mean(x ** 2) / (np.mean(air ** 2) + 1e-12))
    return x * np.cos(amount * np.pi / 2) + air * np.sin(amount * np.pi / 2) * .8


def dress(raw, prof, tone, seed):
    """Từ tiếng model trả ra tới tiếng nhân vật."""
    rng = np.random.default_rng(seed)
    x = trim(np.asarray(raw, float))
    x = rubber(x, prof['speed'] * tone.get('speed', 1.), prof['pitch'] + tone.get('pitch', 0.), prof['formant'])
    x = trim(x, .06, .13)
    air = tone.get('whisper') or min(1., prof['breath'] + tone.get('breath', 0.))
    if air:
        x = breathy(x, air, rng)
    x = dsp.eq(x, list(prof['eq']) + list(tone.get('eq', [])))
    x = dsp.compress(x * dsp.undb(-20 - dsp.lufs(x)), thresh=-20, ratio=2.2)
    x = trim(x)
    x *= dsp.undb(LEVEL + tone.get('gain', 0.) - dsp.lufs(x))
    if np.max(np.abs(x)) > .7:                              # đỉnh lẻ: ghìm mềm, không cắt vuông
        x = np.where(np.abs(x) > .5, np.sign(x) * (.5 + .22 * np.tanh((np.abs(x) - .5) / .22)), x)
    return dsp.fade(x, .012, .04)


# ── kiểm và đệm ──────────────────────────────────────────────
def plain(text):
    return re.sub(r'[\W_]+', '', unicodedata.normalize('NFC', text.lower()))


def cer(ref, hyp):
    a, b = plain(ref), plain(hyp)
    prev = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        cur = [i]
        for j, y in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[-1] + 1, prev[j - 1] + (x != y)))
        prev = cur
    return prev[-1] / max(1, len(a))


def faults(x, text, speed):
    """Lỗi thấy được bằng số, đủ để đọc lại."""
    if not len(x) or not np.isfinite(x).all():
        return ['rỗng hoặc NaN']
    from .lipsync import words
    n, dur = len(words(text)), len(x) / SR
    out = []
    if n >= 4 and not 1.8 <= n / dur / speed <= 8.5:
        out.append(f'tốc độ {n / dur:.1f} âm tiết/giây')
    if n < 4 and dur > 1.2 + n:
        out.append(f'{n} chữ mà dài {dur:.1f}s')
    k = int(.02 * SR)
    lev = 10 * np.log10(np.mean(x[:len(x) // k * k].reshape(-1, k) ** 2, axis=1) + 1e-12)
    run = longest = 0
    for v in lev < lev.max() - 42:
        run = run + 1 if v else 0
        longest = max(longest, run)
    if longest * .02 > 1.5:
        out.append(f'hở giữa câu {longest * .02:.1f}s')
    return out


def _save(path, write):
    tmp = path.with_name(f'.{os.getpid()}-{path.name}')
    write(tmp)
    os.replace(tmp, path)


def say(vox, text, tone='thường', take=0, asr=True, retries=2):
    """Một câu thoại -> (đường dẫn wav, dict dur/lufs/cer/heard/words/issues...). `take` đổi để lấy cách đọc khác."""
    prof = vox if isinstance(vox, dict) else get(vox).body()
    if tone not in TONES:
        raise ValueError(f'tone lạ {tone!r}, có {list(TONES)}')
    tn = TONES[tone]
    text = unicodedata.normalize('NFC', ' '.join(text.split()))
    bare = re.sub(r'\[[^\]]*\]', ' ', text)
    sig = json.dumps([REV, take, text, prof, tone, tn], ensure_ascii=False, sort_keys=True)
    h = hashlib.sha256(sig.encode()).hexdigest()[:20]
    CACHE.mkdir(parents=True, exist_ok=True)
    wav, js = CACHE / f'{h}.wav', CACHE / f'{h}.json'
    if wav.exists() and js.exists():
        meta = json.loads(js.read_text('utf-8'))
        if not asr or meta['cer'] is not None:
            return wav, meta
    eng, best = worker(), None
    raw, tmp = CACHE / f'.raw-{os.getpid()}.wav', CACHE / f'.dress-{os.getpid()}.wav'
    speed = prof['speed'] * tn.get('speed', 1.)
    for k in range(retries + 1):
        s = (int(h[:6], 16) + 7919 * k) % 2 ** 31
        eng.ask(op='tts', text=tn.get('tag', '') + text, voice=prof['voice'], seed=s, out=str(raw), temperature=prof['temperature'] + tn.get('temperature', 0.))
        x = dress(sf.read(raw)[0], prof, tn, s)
        bad = faults(x, bare, speed)
        meta = dict(voice=prof['voice'], tone=tone, text=text, seed=s, dur=round(len(x) / SR, 4), lufs=round(dsp.lufs(x), 2), cer=None, heard=None, words=[], norm=None)
        if asr and not bad:
            sf.write(tmp, x, SR, subtype='PCM_24')
            ear = eng.ask(op='asr', wav=str(tmp), text=bare)
            meta.update(heard=ear['heard'], cer=round(cer(ear['norm'], ear['heard_norm']), 3), words=ear['words'], norm=ear['norm'])
            if meta['cer'] > (FAIL if k else DOUBT) + (.15 if tn.get('whisper') else 0) and len(plain(bare)) > 12:    # câu một hai chữ whisper hay đoán sai
                bad.append(f"CER {meta['cer']:.2f}")
        meta['issues'] = [b for b in bad if not b.startswith('CER') or meta['cer'] > FAIL]
        rank = (sum(not b.startswith('CER') for b in bad), meta['cer'] or 0)
        if best is None or rank < best[0]:
            best = rank, x, meta
        if not bad:
            break
        print(f"  đọc lại {text[:30]!r}: {'; '.join(bad)}", file=sys.stderr, flush=True)
    for p in (raw, tmp):
        p.unlink(missing_ok=True)
    _, x, meta = best
    _save(wav, lambda p: sf.write(p, x, SR, subtype='PCM_24', format='WAV'))
    _save(Path(f'{wav}.align.json'), lambda p: p.write_text(json.dumps(dict(text=text, norm=meta['norm'] or text, words=meta['words']), ensure_ascii=False), 'utf-8'))
    _save(js, lambda p: p.write_text(json.dumps(meta, ensure_ascii=False), 'utf-8'))
    return wav, meta


def read(wav):
    return sf.read(wav)[0]


def pitch(x, lo=70, hi=420):
    """F0 trung vị và độ trải (nửa cung, 10–90%) của phần hữu thanh, bằng tự tương quan."""
    n, hop = int(.04 * SR), int(.01 * SR)
    y = dsp.lp(np.asarray(x, float), 1000)[::4]
    n, hop, sr = n // 4, hop // 4, SR // 4
    out = []
    top = np.sqrt(np.mean(y ** 2))
    for a in range(0, len(y) - 2 * n, hop):
        w = y[a:a + 2 * n] * np.hanning(2 * n)
        if np.sqrt(np.mean(w ** 2)) < .25 * top:
            continue
        r = np.fft.irfft(np.abs(np.fft.rfft(w, 4 * n)) ** 2)[:2 * n]
        a0, b0 = sr // hi, min(sr // lo, 2 * n - 1)
        k = a0 + int(np.argmax(r[a0:b0]))
        if r[k] > .45 * r[0]:
            out.append(sr / k)
    if not out:
        return 0., 0.
    q = np.percentile(out, [10, 50, 90])
    return float(q[1]), float(12 * np.log2(q[2] / q[0]))
