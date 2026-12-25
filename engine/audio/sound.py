"""Lấy âm thanh theo ID: hiệu ứng rời, âm nền lặp liền mạch, nhạc nền vừa khít thời lượng. Kết quả dựng xong được giữ trong out/cache theo khóa phiên bản."""
import os

import numpy as np

from engine.registry import ROOT, fingerprint, get
from . import dsp, music as score

SR = dsp.SR
CACHE = ROOT / 'out/cache/audio'


def cached(id, tag, make):
    p = CACHE / f'{id}-{fingerprint(id)}-{tag}.npy'
    if p.exists():
        return np.load(p)
    x = np.asarray(make(), np.float32)
    CACHE.mkdir(parents=True, exist_ok=True)
    tmp = p.with_name(f'.{os.getpid()}-{p.name}')
    np.save(tmp, x)
    os.replace(tmp, p)
    return x


def _rng(id, seed):
    return np.random.default_rng([int(id[-3:]), seed, 7])


def sfx(id, seed=0):
    """Tiếng rời đôi kênh, đã đúng mức. Khoảnh khắc va chạm nằm ở giây `get(id).extra['hit']`."""
    a = get(id)
    if a.extra['loop']:
        raise ValueError(f'{id} là âm nền, dùng bed()')
    return cached(id, f's{seed}', lambda: a.body(_rng(id, seed)))


def loop(id, seed=0):
    """Một vòng âm nền; đuôi nối thẳng vào đầu."""
    return cached(id, f's{seed}', lambda: get(id).body(_rng(id, seed)))


def bed(id, dur, seed=0, start=0.):
    """Âm nền dài đúng `dur` giây, lặp không vết nối."""
    x = loop(id, seed)
    n, a = int(round(dur * SR)), int(start * SR) % len(x)
    k = -(-(n + a) // len(x))
    return np.tile(x, (k, 1))[a:a + n]


def music(id, dur=None, seed=0):
    """Bản nhạc dài đúng `dur` giây, câu kết rơi vào cuối; bỏ trống `dur` là chơi trọn bài. −18 LUFS."""
    return cached(id, f"m{seed}-{'tron' if dur is None else f'{dur:.3f}'}", lambda: score.perform(get(id).body(), dur, seed)[0])


def stems(id, dur=None, seed=0):
    """{bè: âm thanh}; cộng lại đúng bằng `music(id, dur, seed)`."""
    return score.perform(get(id).body(), dur, seed)[1]
