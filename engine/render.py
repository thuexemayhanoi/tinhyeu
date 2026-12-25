"""Kết xuất: chia đoạn cho nhiều tiến trình, đẩy RGBA thẳng vào FFmpeg, ghép không nén lại, checkpoint theo đoạn."""
import json
import os
import subprocess
import time
from pathlib import Path

import numpy as np
import skia

from .registry import get
from .stage import FPS, H, W

INFO = skia.ImageInfo.Make


def flat(scene):
    """Cảnh dựng phẳng bằng Skia, không qua three.js (mặc định, và cảnh chia đôi màn hình)."""
    return scene.three is None or any(get(c[1]).body.get('kind') == 'split' for c in scene.cams)


def frame(scene, i, scale=1.):
    w, h = int(W * scale), int(H * scale)
    s = skia.Surface(w, h)
    c = s.getCanvas()
    c.clear(0xff000000)
    c.scale(scale, scale)
    if flat(scene):
        scene.draw(c, i)
        return s
    from .stage3d import View
    if not scene.frames:
        scene.bake()
    with View(scene, w, h) as v:
        for n, px in v.frames(i, i + 1):
            v.finish(c, n, px)
    return s


def still(scene, i, path, scale=1., q=86):
    frame(scene, i, scale).makeImageSnapshot().save(str(path), skia.kJPEG, q)


def encoder(path, w, h, fps, crf=19, preset='veryfast', threads=1):
    return subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{w}x{h}', '-r', str(fps), '-i', '-',
                             '-an', '-c:v', 'libx264', '-preset', preset, '-crf', str(crf), '-threads', str(threads), '-pix_fmt', 'yuv420p',
                             '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-vf', 'scale=out_color_matrix=bt709:out_range=tv',
                             '-g', str(fps * 2), '-movflags', '+faststart', str(path)], stdin=subprocess.PIPE)


def _segment(scene, a, b, path, scale, crf, preset):
    w, h = int(W * scale) // 2 * 2, int(H * scale) // 2 * 2
    enc = encoder(str(path) + '.part.mp4', w, h, scene.fps, crf, preset)
    s = skia.Surface(w, h)
    c = s.getCanvas()
    buf = np.empty((h, w, 4), np.uint8)
    info = INFO(w, h, skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType)

    def put(paint):
        c.save()
        c.clear(0xff000000)
        c.scale(w / W, h / H)
        paint()
        c.restore()
        s.readPixels(info, buf, w * 4)
        enc.stdin.write(buf)
    if flat(scene):
        for i in range(a, b):
            put(lambda: scene.draw(c, i))
    else:
        from .stage3d import View
        with View(scene, w, h) as v:
            for i, px in v.frames(a, b):
                put(lambda: v.finish(c, i, px))
    enc.stdin.close()
    if enc.wait():
        raise RuntimeError('ffmpeg lỗi khi mã hóa đoạn')
    os.replace(str(path) + '.part.mp4', path)


def video(scene, out, *, scale=1., jobs=None, crf=19, preset='veryfast', key='', seg=2., work=None):
    """Dựng hình không tiếng. Đoạn đã xong (cùng khóa) được dùng lại nên ngắt giữa chừng vẫn chạy tiếp."""
    out = Path(out)
    jobs = jobs or os.cpu_count() or 2
    work = Path(work or out.parent / (out.stem + '.seg'))
    work.mkdir(parents=True, exist_ok=True)
    mark = work / 'key.json'
    tag = dict(key=key, n=scene.n, fps=scene.fps, scale=scale, crf=crf)
    if not mark.exists() or json.loads(mark.read_text()) != tag:
        for f in work.glob('*.mp4'):
            f.unlink()
        mark.write_text(json.dumps(tag))
    step = max(1, int(seg * scene.fps))
    segs = [(a, min(scene.n, a + step), work / f'{a:06d}.mp4') for a in range(0, scene.n, step)]
    todo = [s for s in segs if not s[2].exists()]
    t0 = time.time()
    if not scene.frames:
        scene.bake()
    run = {}
    queue = list(todo)
    if queue:
        for q in [scene] + [c[2]['other'] for c in scene.cams if c[2].get('other') is not None]:
            q.back.warm()                                        # nạp lớp nền trước khi tách tiến trình
    while queue or run:
        while queue and len(run) < jobs:
            a, b, p = queue.pop(0)
            pid = os.fork()
            if pid == 0:
                code = 0
                try:
                    _segment(scene, a, b, p, scale, crf, preset)
                except BaseException:
                    import traceback
                    traceback.print_exc()
                    code = 1
                os._exit(code)
            run[pid] = p
        pid, st = os.wait()
        if pid in run:
            p = run.pop(pid)
            if st:
                raise RuntimeError(f'đoạn {p.name} hỏng')
    lst = work / 'list.txt'
    lst.write_text(''.join(f"file '{s[2].resolve()}'\n" for s in segs))
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', str(lst), '-c', 'copy', '-movflags', '+faststart', str(out)], check=True)
    for s in segs:
        s[2].unlink()
    mark.unlink()
    lst.unlink()
    work.rmdir()
    return dict(frames=scene.n, reused=len(segs) - len(todo), seconds=round(time.time() - t0, 2))
