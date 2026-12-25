"""Cầu nối sang three.js: Python diễn nhân vật và tính máy quay, trang WebGL (engine/three/) dựng sân khấu 3D rồi trả điểm ảnh.

Chạy trên CPU bằng Chromium có sẵn (SwiftShader), không cần GPU, không mở mạng ra ngoài: máy chủ chỉ nghe ở 127.0.0.1.
Mỗi tiến trình dựng đoạn mở một trang riêng. `View(scene, w, h).frames(a, b)` lần lượt trả từng khung đã vẽ xong.
"""
import json
import math
import os
import queue
import shutil
import struct
import subprocess
import tempfile
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import numpy as np
import skia

from .draw import Pen, clamp, lerp, smooth
from .stage import BLURS, H, W, X0, X1, Y0, Y1

HERE = Path(__file__).parent / 'three'
D0 = 960 / math.tan(math.radians(20))                    # máy cách nhân vật, theo pixel; góc nhìn dọc 40 độ
MARGIN = 1.2                                             # nhân vật vẽ dư quanh khung, để máy xoay và bóng đổ không hụt
SIZE = {0: 1., 1: .5, 2: 1 / 3}                          # bản mờ không cần đủ điểm ảnh
RGBA, PRE = skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType
# vật thể 3D riêng và không khí của từng bối cảnh; nơi không ghi ở đây vẫn dựng 3D được, chỉ không có thêm vật thể
SETS = {
    'BG-004': dict(sets=['đèn lồng'], drop=[4], wet=.75, motes=dict(n=70, colors=['#ffb765', '#ff8a5c', '#ffd98c'], up=26, size=[2.5, 6], a=.55)),
    'BG-005': dict(motes=dict(n=40, colors=['#9fb8ff', '#ffd9a8'], up=6, size=[2, 5], a=.35)),
    'BG-006': dict(sets=['ánh trăng'], motes=dict(n=55, colors=['#a9c4ff', '#ffe0a8'], up=7, size=[2, 5], a=.42)),
    'BG-008': dict(wet=.8),
    'BG-009': dict(motes=dict(n=50, colors=['#ffc98a', '#ffe6b8'], up=9, size=[2, 6], a=.4)),
    'BG-011': dict(motes=dict(n=45, colors=['#bcd0ff', '#ffe2a8'], up=8, size=[2, 5], a=.4)),
}


def browser():
    for p in (os.environ.get('TY_CHROMIUM'), '/opt/pw-browsers/chromium', *map(shutil.which, ('chromium', 'google-chrome', 'chromium-browser'))):
        if p and Path(p).exists():
            return p
    raise RuntimeError('không thấy Chromium; đặt đường dẫn vào biến TY_CHROMIUM')


def pixels(img, w, h):
    s = skia.Surface.MakeRaster(skia.ImageInfo.Make(w, h, RGBA, PRE))
    s.getCanvas().clear(0)
    s.getCanvas().drawImageRect(img, skia.Rect.MakeWH(w, h), skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear))
    return s.makeImageSnapshot().tobytes()


class View:
    def __init__(self, scene, w, h):
        self.s, self.w, self.h = scene, w, h
        self.opt = {**SETS.get(scene.back.id, {}), **(scene.three or {})}
        self.jobs, self.out, self.up = queue.Queue(2), queue.Queue(), threading.Event()
        self.cw, self.ch = int(w * MARGIN) // 2 * 2, int(h * MARGIN) // 2 * 2
        self.tex, self.live, self.gpu, self.bad = {}, [], '', []
        self.plan = json.dumps(self._plan(), ensure_ascii=False).encode()
        self.surf = skia.Surface.MakeRaster(skia.ImageInfo.Make(self.cw, self.ch, RGBA, PRE))
        view = self

        class Handler(BaseHTTPRequestHandler):
            protocol_version = 'HTTP/1.1'

            def log_message(self, *a):
                pass

            def give(self, body, kind='application/octet-stream', code=200):
                self.send_response(code)
                self.send_header('Content-Type', kind)
                self.send_header('Content-Length', str(len(body)))
                self.end_headers()
                self.wfile.write(body)

            def do_GET(self):
                p = self.path.split('?')[0]
                if p == '/':
                    self.give((HERE / 'index.html').read_bytes(), 'text/html; charset=utf-8')
                elif p in ('/three/stage.js', '/three/vendor/three.module.js', '/three/vendor/three.core.js'):
                    self.give((HERE.parent / p[1:]).read_bytes(), 'text/javascript; charset=utf-8')
                elif p == '/scene.json':
                    self.give(view.plan, 'application/json')
                elif p.startswith('/tex/'):
                    self.give(view.tex[p[5:]])
                elif p == '/next':
                    self.give(view.jobs.get() or b'')
                else:
                    self.give(b'', code=404)

            def do_POST(self):
                b = self.rfile.read(int(self.headers['Content-Length']))
                self.give(b'')
                if self.path == '/ready':
                    view.gpu = b.decode('utf-8', 'replace')
                    view.up.set()
                elif self.path == '/fail':
                    view.bad.append(RuntimeError('trang 3D: ' + b.decode('utf-8', 'replace')))
                else:
                    view.out.put(b)
        class Server(ThreadingHTTPServer):
            def handle_error(self, *a):                                                          # trang đóng thì kết nối đứt là chuyện thường
                pass
        self.srv = Server(('127.0.0.1', 0), Handler)
        self.srv.daemon_threads = True
        threading.Thread(target=self.srv.serve_forever, daemon=True).start()
        self.dir = tempfile.mkdtemp(prefix='tinhyeu3d-')
        self.log = open(Path(self.dir) / 'log', 'wb')
        self.p = subprocess.Popen([browser(), '--headless=new', '--no-sandbox', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--disable-dev-shm-usage', '--mute-audio', '--no-first-run',
                                   '--disable-background-networking', '--disable-extensions', '--disable-background-timer-throttling', '--disable-renderer-backgrounding', '--enable-logging=stderr', '--no-proxy-server',
                                   f'--user-data-dir={self.dir}/hs', f'http://127.0.0.1:{self.srv.server_port}/'], stdout=self.log, stderr=self.log, start_new_session=True)
        for _ in range(90):
            if self.up.wait(1) or self.bad:
                break
        if not self.up.is_set():
            self.fail(str(self.bad[0]) if self.bad else 'trang 3D không lên')

    def fail(self, why):
        self.log.flush()
        tail = [x for x in Path(self.log.name).read_text('utf-8', 'replace').splitlines() if 'CONSOLE' in x or 'rror' in x][-6:]
        self.close()
        raise RuntimeError(why + '\n' + '\n'.join(tail))

    # ── mô tả cảnh ──
    def _plan(self):
        B, light = self.s.back, self.s.light
        full = (X1 - X0, Y1 - Y0)
        A = np.asarray(self._layer(B.floor, 0.).toarray(colorType=RGBA))[..., 3] == 255          # nền bắt đầu từ hàng nào thì đặc kín tới đáy
        solid = A.mean(1) > .985
        top = Y0 + (len(solid) - int(np.argmin(solid[::-1])) if not solid.all() else 0)
        top = int(clamp(top, 1040, B.ground - 40))
        far = D0 * (B.ground - 960) / (top - 960)                                                # mép xa của mặt nền
        L = []
        for i, q in enumerate(B.layers):
            if i in self.opt.get('drop', ()):
                continue
            d = lerp(.10, 1., q.depth) if q.depth < 1 else q.depth
            kind = 'trước' if q.front else 'nền' if i == B.floor else 'tường' if .6 < q.depth < 1 and i < B.floor else 'xa'
            D = far if kind == 'nền' else D0 / d if q.front or not q.still else max(D0 / d, far * (1.004 + .02 * (B.floor - i)))
            levels = []
            if q.still:
                for k, b in enumerate(BLURS[:1] if q.front else BLURS):
                    n = (int(full[0] * SIZE[k]), int(full[1] * SIZE[k]))
                    self.tex[f'{i}/{k}'] = pixels(self._layer(i, b), *n)
                    levels.append(n)
            live = (full[0] // 2, full[1] // 2) if q.live else None
            if live:
                self.live.append((q, skia.Surface.MakeRaster(skia.ImageInfo.Make(*live, RGBA, PRE)), live))
            L.append(dict(i=i, kind=kind, D=D, levels=levels, live=live))
        dx, dy = light.dx, -light.dy
        v = np.array([dx * .75, .30 + .45 * max(0., dy), .95])
        return dict(w=self.w, h=self.h, D0=D0, ground=B.ground, box=[X0, Y0, X1, Y1], top=top, char=[self.cw, self.ch], layers=L, wet=self.opt.get('wet', 0.), sets=self.opt.get('sets', []),
                    motes=self.opt.get('motes'), hearts=self.opt.get('hearts', []), light=dict(dir=list(v / np.linalg.norm(v)), shadow=light.shadow, shadow_a=light.shadow_a))

    def _layer(self, i, blur):
        """Một lớp nền ở đủ khung thế giới (bản cất sẵn của sân khấu đã cắt phần trống)."""
        img, x, y = self.s.back.still(i, blur)
        s = skia.Surface.MakeRaster(skia.ImageInfo.Make(X1 - X0, Y1 - Y0, RGBA, PRE))
        s.getCanvas().clear(0)
        s.getCanvas().drawImage(img, x - X0, y - Y0)
        return s.makeImageSnapshot()

    # ── từng khung ──
    def orbit(self, i, cam):
        """Máy lượn quanh nhân vật (độ): opt orbit = [ngang đầu, ngang cuối, dọc đầu, dọc cuối]; không ghi thì lượn rất nhẹ."""
        u = smooth(i / max(1, self.s.n - 1))
        a = self.opt.get('orbit')
        yaw, pitch = (lerp(a[0], a[1], u), lerp(a[2], a[3], u) if len(a) > 2 else 0.) if a else (2.6 * math.sin(i / self.s.fps * .42), 0.)
        k = 1 / max(1., cam.z) ** .5                                                             # cận cảnh thì lượn ít lại
        return math.radians(yaw * k), math.radians(pitch * k)

    def pack(self, i):
        s, t = self.s, i / self.s.fps
        cam = s.cam(i)
        ww, wh = W / cam.z * MARGIN, H / cam.z * MARGIN
        win = [cam.x - ww / 2, cam.y - wh / 2, ww, wh]
        c = self.surf.getCanvas()
        c.save()
        c.clear(0)
        c.scale(self.cw / ww, self.ch / wh)
        c.translate(-win[0], -win[1])
        fb = cam.front_blur
        if fb > .02:
            p = skia.Paint()
            p.setImageFilter(skia.ImageFilters.Blur(9 * fb, 9 * fb))
            c.saveLayer(None, p)
        s.world(Pen(c, t), i, t, shadow=False)
        if fb > .02:
            c.restore()
        c.restore()
        parts = [self.surf.makeImageSnapshot().tobytes()]
        for q, sf, (w, h) in self.live:
            c = sf.getCanvas()
            c.save()
            c.clear(0)
            c.scale(w / (X1 - X0), h / (Y1 - Y0))
            c.translate(-X0, -Y0)
            q.live(Pen(c, t), t)
            c.restore()
            parts.append(sf.makeImageSnapshot().tobytes())
        head = dict(t=t, x=cam.x, y=cam.y, z=cam.z, roll=math.radians(cam.roll), blur=clamp(cam.blur), win=win, orbit=self.orbit(i, cam))
        n = 0
        while True:                                                                              # phần đầu dài bao nhiêu thì điểm ảnh bắt đầu sau bấy nhiêu, chẵn 4 byte
            j = json.dumps({**head, 'at': n}).encode()
            if 4 + len(j) <= n:
                break
            n = (4 + len(j) + 7) // 4 * 4
        return b''.join([struct.pack('<I', len(j)), j, b' ' * (n - 4 - len(j)), *parts])

    def frames(self, a, b):
        """-> (i, mảng RGBA lật dọc). Vẽ nhân vật khung sau trong lúc trang dựng khung trước."""
        bad = self.bad

        def feed():
            try:
                for i in range(a, b):
                    self.jobs.put(self.pack(i))
            except BaseException as e:
                bad.append(e)
        threading.Thread(target=feed, daemon=True).start()
        for i in range(a, b):
            for _ in range(120):
                if bad:
                    raise bad[0]
                try:
                    px = self.out.get(timeout=1)
                    break
                except queue.Empty:
                    if self.p.poll() is not None:
                        self.fail('Chromium thoát giữa chừng')
            else:
                self.fail(f'khung {i} quá 120 giây')
            yield i, np.frombuffer(px, np.uint8).reshape(self.h, self.w, 4)

    def finish(self, canvas, i, px):
        """Đặt khung 3D lên canvas rồi vẽ phần phẳng: tối góc, chuyển cảnh, khung chat, phụ đề."""
        img = skia.Image.fromarray(np.ascontiguousarray(px[::-1]), colorType=RGBA, copy=True)
        canvas.drawImageRect(img, skia.Rect.MakeWH(W, H), skia.SamplingOptions(skia.FilterMode.kLinear))
        self.s.post(canvas, i, i / self.s.fps, self.s.cam(i))

    def close(self):
        if self.p.poll() is None:
            try:
                self.jobs.put_nowait(None)
            except queue.Full:
                pass
            os.killpg(self.p.pid, 15)                                                            # chỉ nhóm tiến trình do lớp này mở
            try:
                self.p.wait(5)
            except subprocess.TimeoutExpired:
                os.killpg(self.p.pid, 9)
        self.srv.shutdown()
        self.log.close()
        shutil.rmtree(self.dir, ignore_errors=True)

    def __enter__(self):
        return self

    def __exit__(self, *a):
        self.close()
