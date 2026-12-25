"""Khuôn đăng ký tiếng động. `shot`: tiếng rời, có mốc va chạm `hit`. `bed`: âm nền lặp."""
import numpy as np

from engine.audio import dsp, foley
from engine.registry import ROOT, asset

SR = dsp.SR
HOW = 'Tổng hợp thủ tục bằng numpy/scipy trong repo này; không dùng mẫu thu âm'


def cloth(rng, env, lo, hi, slope=-2, jerk=6., flutter=40., power=1., crisp=.2, low=.3):
    """Vải: nhiễu dốc trầm bị bóp nhả thất thường ở hai tốc độ (tay kéo `jerk`, thớ vải `flutter`), thêm sợi bật li ti. `env` là đường bao theo mẫu."""
    n = len(env)
    e = env * np.clip(.6 + .5 * dsp.wander(rng, n, jerk), .05, None) * np.abs(.4 + .6 * dsp.wander(rng, n, flutter)) ** power
    bits = [foley.burst(rng, foley.secs(.02), rng.uniform(.001, .004), lo, hi, .0005) for _ in range(8)]
    x = foley.unit(dsp.bp(dsp.noise(rng, n, slope), lo, hi)) * e
    x += crisp * .5 * foley.unit(foley.shower(rng, n, 700, bits, .9, 0, e + 1e-4)[:, 0])
    return x + low * foley.unit(dsp.bp(dsp.noise(rng, n, -4), 90, 500)) * e


def rubs(rng, n, k, wide, first=0.):
    """Đường bao của `k` nhịp cọ nối nhau, mỗi nhịp chừng `wide` giây."""
    env, t = np.zeros(n), first
    for _ in range(k):
        w = foley.secs(wide * rng.uniform(.6, 1.5))
        a = min(foley.secs(t), n - w)
        env[a:a + w] = np.maximum(env[a:a + w], rng.uniform(.4, 1) * foley.lobe(w, rng.uniform(.3, .6), 1.4))
        t += wide * rng.uniform(.5, 1.2)
    return env


def calm(x, level, meter, crest):
    """Đưa về đúng mức `level`, ghìm đỉnh gai cao hơn mức ấy quá `crest` dB (hai lượt vì ghìm xong mức tụt nhẹ)."""
    for _ in range(2):
        x = dsp.limiter(x * dsp.undb(level - meter(x)), level + crest, .06)[0]
    return x * dsp.undb(level - meter(x))


def shot(id, name, level, use, hear, tags=(), room='phòng', demo=(0,), hit=0.):
    """level: LUFS tức thời lúc to nhất. hear: mô tả tiếng Anh để máy nghe độc lập đối chiếu. hit: giây va chạm tính từ đầu tiếng. demo: các mốc phát trong bản nghe thử."""
    def wrap(fn):
        def run(rng):
            x = foley.tidy(dsp.space(np.asarray(fn(rng), float), room) if room else dsp.stereo(np.asarray(fn(rng), float)), .8, -56)
            return calm(x, level, foley.loud, 21)
        run.__doc__ = fn.__doc__
        return asset(id, name, group='tiếng rời', tags=tags, use=use, origin=HOW, level=level, loop=False, hit=hit, hear=hear, demo=list(demo))(run)
    return wrap


def bed(id, name, level, use, hear, tags=(), base=16., files=(), origin=HOW):
    """level: LUFS cả vòng. Thân hàm (rng, n) -> n mẫu; kit tự nối vòng."""
    def wrap(fn):
        def run(rng):
            xf = 1.
            x = dsp.hp(dsp.stereo(np.asarray(fn(rng, int((base + xf) * SR) + SR // 4), float)), 28)[SR // 4:]
            x = dsp.loop_seam(x, xf)
            x = x - x.mean(axis=0)
            return calm(x, level, dsp.lufs, 17)
        run.__doc__ = fn.__doc__
        return asset(id, name, group='âm nền', tags=tags, use=use, origin=origin, level=level, loop=True, hit=0., hear=hear, demo=[0],
                     files=[str(f.relative_to(ROOT)) for f in files])(run)
    return wrap
