"""12 camera và chuyển cảnh. Máy quay: fn(cảnh, khung, giây đã chạy, thời lượng cú máy, tùy chọn) → Cam. Chuyển cảnh: fn(cảnh, canvas, khung, u 0..1, tùy chọn)."""
from .kit import *


@cam('CAM-001', 'Toàn cảnh thở', use='Mở cảnh, giới thiệu nơi chốn; máy lơ lửng rất nhẹ nên khung không chết.', tags=('toàn cảnh',))
def _(s, i, u, d, o):
    x, _, _ = pair(s, i, o, 14)
    k = ease(u / d)
    return fit(Cam(lerp(x, 540, o.get('hold', .35)) + 9 * wob(1, u, .5), 960 - 26 * k, lerp(o.get('z', 1.03), o.get('z1', 1.12), k)))


@cam('CAM-002', 'Trung cảnh đôi', use='Hai người nói chuyện; tự chọn độ phóng để đủ cả hai khuôn mặt.', tags=('đối thoại',))
def _(s, i, u, d, o):
    x, y, w = pair(s, i, o, 12)
    z = clamp(W * .80 / (w + 330), 1.12, 1.62) * lerp(1., 1.05, ease(u / d))
    return aim(x, y, z, .5, .36, blur=.4)


@cam('CAM-003', 'Cận mặt đẩy vào', use='Khoảnh khắc rung động, nước mắt, câu nói quan trọng.', tags=('cận', 'cảm xúc'))
def _(s, i, u, d, o):
    w = o.get('who') or next(iter(s.roles))
    x, y = head(s, i, w, 12)
    z = lerp(o.get('z', 1.85), o.get('z1', 2.35), ease(u / d))
    return aim(x, y, z, .5 - .07 * facing(s, i, w), .43, blur=lerp(.7, 1., ease(u / d)))


@cam('CAM-004', 'Tracking theo bước', use='Đi dạo, chạy theo, nắm tay bước cùng nhau; chừa khoảng trống phía trước mặt.', tags=('tracking', 'đi'))
def _(s, i, u, d, o):
    x, y, w = pair(s, i, o, 18)
    n = max(0, i - 15), min(len(s.frames) - 1, i + 15)
    v = (pair(s, n[1], o, 10)[0] - pair(s, n[0], o, 10)[0]) / max(1, n[1] - n[0]) * s.fps
    z = o.get('z') or clamp(W * .78 / (w + 380), 1.10, 1.42)
    return aim(x + clamp(v * .22, -90, 90), lerp(y, 780, .6), z, .5, .37, far=1500. if s.back.b.get('loop') else 0., blur=.4)


@cam('CAM-005', 'Lia nối ánh nhìn', use='Từ mặt người này sang mặt người kia: phản ứng, lén nhìn, chờ câu trả lời.', tags=('pan', 'ánh nhìn'))
def _(s, i, u, d, o):
    ks = list(s.roles)
    a, b = o.get('a', ks[0]), o.get('b', ks[-1])
    t0, T = o.get('hold', .28) * d, o.get('move', min(1.3, d * .38))
    k = ease((u - t0) / T)
    k += .018 * math.sin(math.pi * clamp((u - t0 - T) / .5)) * (1 if u > t0 + T else 0)
    A, B = head(s, i, a, 12), head(s, i, b, 12)
    z = o.get('z', 1.9) - .22 * math.sin(math.pi * clamp(k))                 # nới khung một chút khi lia cho mắt đọc được không gian
    return aim(lerp(A[0], B[0], k), lerp(A[1], B[1], k), z, .5, .42, blur=.85)


@cam('CAM-006', 'Lùi xa cô đơn', use='Còn lại một mình, chia tay, nhớ nhau; người nhỏ dần trong khoảng trống.', tags=('zoom out', 'buồn'))
def _(s, i, u, d, o):
    w = o.get('who') or next(iter(s.roles))
    x, y = head(s, i, w, 14)
    k = ease(u / d) ** .9
    z = lerp(o.get('z', 2.1), 1.0, k)
    c = aim(x, y, z, .5, .42, blur=lerp(.9, 0., clamp(k * 1.25)))
    side = o.get('side', -facing(s, i, w))
    far = fit(Cam(x - side * 210, 930, 1.0))
    return fit(cam_mix(c, Cam(far.x, far.y, z, 0., c.blur), smooth((k - .15) / .85)))


@cam('CAM-007', 'Chuyển nét xa gần', use='Người mờ đi, kỷ niệm phía sau hiện rõ; hoặc ngược lại, từ phong cảnh về người.', tags=('rack focus', 'nhớ nhung'))
def _(s, i, u, d, o):
    x, y, w = pair(s, i, o, 12)
    z = clamp(W * .80 / (w + 330), 1.2, 1.7) * lerp(1., 1.05, ease(u / d))
    k = ease((u - o.get('at', .36) * d) / o.get('move', min(.8, d * .3)))
    if o.get('back'):
        k = 1 - k
    return aim(x, y, z, .5, .38, blur=lerp(.95, 0., k), front_blur=lerp(0., 1., k))


@cam('CAM-008', 'Cầm tay run nhẹ', use='Cãi nhau, chạy tới, hồi hộp; khung sống và gấp hơn.', tags=('cầm tay', 'căng'))
def _(s, i, u, d, o):
    x, y, w = pair(s, i, o, 10)
    k, z = o.get('k', 1.), clamp(W * .82 / (w + 320), 1.2, 1.8)
    return aim(x + 15 * k * wob(3, u, 1.5), y + 12 * k * wob(8, u, 1.35), z * (1 + .012 * k * wob(5, u, 1.1)), .5, .39, roll=.85 * k * wob(6, u, .95), blur=.4)


@cam('CAM-009', 'Giật cận hài', use='Phản ứng sốc, giận dỗi buồn cười; ba nấc zoom gắt vào mặt.', tags=('punch-in', 'hài'))
def _(s, i, u, d, o):
    w = o.get('who') or next(iter(s.roles))
    x, y = head(s, i, w, 8)
    t0, gap = o.get('at', .55), o.get('gap', .34)
    Z = o.get('zs', (1.08, 1.5, 2.05, 2.75))
    j = sum(u >= t0 + n * gap for n in range(len(Z) - 1))
    v = u - t0 - (j - 1) * gap
    k = 1 - math.exp(-v * 30) * math.cos(v * 34) if j else 1.                 # nảy qua đích rồi đứng, tắt trong khoảng 5 khung
    z = lerp(Z[j - 1], Z[j], k) if j else Z[0]
    q = math.exp(-v * 13) * 9 if j else 0.
    c = aim(x, y, max(1., z), .5, .44, blur=min(1., .22 * j + .1))
    return fit(Cam(c.x + q * math.sin(v * 90) / z, c.y + q * math.cos(v * 71) / z, c.z, 1.1 * j * (-1) ** j if o.get('tilt', True) else 0., c.blur))


def heart_path(x, y, s):
    p = skia.Path()
    p.moveTo(x, y + s * .92)
    p.cubicTo(x - s * 1.55, y - s * .12, x - s * .95, y - s * 1.12, x, y - s * .42)
    p.cubicTo(x + s * .95, y - s * 1.12, x + s * 1.55, y - s * .12, x, y + s * .92)
    p.close()
    return p


@trans('CAM-010', 'Khép mở hình tim', dur=1.4, use='Kết cảnh ngọt hoặc nối hai cảnh; giữa chuyển cảnh màn hình kín màu nên giấu được chỗ cắt.', tags=('iris', 'ngọt'))
def _(s, c, i, u, o):
    mode = o.get('mode', 'nối')                                              # 'khép' chỉ đóng, 'mở' chỉ mở, 'nối' đóng rồi mở
    k = {'khép': u, 'mở': 1 - u, 'nối': clamp(1 - abs(u - .5) / .42)}[mode]
    v = s.cam(i)
    w = o.get('who') or next(iter(s.roles), None)
    x, y = W / 2, H * .42
    if w:
        hx, hy = head(s, i, w, 10) if o.get('who') else pair(s, i, {}, 10)[:2]
        x, y = clamp(W / 2 + (hx - v.x) * v.z, 260, W - 260), clamp(H / 2 + (hy - v.y) * v.z, 420, H - 560)
    e = ease(k)
    r = 2300 * (1 - e) ** 1.7
    if k > .55 and mode != 'mở':                                              # nhịp đập nhỏ trước khi khép hẳn
        r += 26 * math.sin((k - .55) / .45 * math.pi * 2) * (1 - e) ** .5
    r = max(0., r)
    g = Pen(c)
    p = skia.Path()
    p.addRect(skia.Rect.MakeWH(W, H))
    if r > 1:
        p.addPath(heart_path(x, y, r))
        p.setFillType(skia.PathFillType.kEvenOdd)
    g.fill(p, lin((0, 0), (0, H), (0, o.get('color', '#ff8fa8')), (1, o.get('color2', '#e8607f'))))
    if 1 < r < 1700:
        g.stroke(heart_path(x, y, r), clamp(r * .06, 6, 26), '#ffffff', a=.95)
        g.stroke(heart_path(x, y, r + clamp(r * .10, 10, 44)), 6, '#ffd3dc', a=.8)


@trans('CAM-011', 'Lóe sáng hồi tưởng', dur=1.5, use='Vào hoặc ra khỏi ký ức; đỉnh sáng che chỗ cắt, sau đó khung còn ám vàng rồi trả màu.', tags=('hồi tưởng', 'flash'))
def _(s, c, i, u, o):
    f = math.exp(-((u - .42) / .13) ** 2)
    m = clamp(u / .30) * clamp((1 - u) / .40)
    if m > .01:
        L = skia.Rect.MakeWH(W, H)
        sep = [.62 + .38 * (1 - m), .30 * m, .10 * m, 0, .05 * m, .22 * m, .66 + .34 * (1 - m), .08 * m, 0, .03 * m, .17 * m, .28 * m, .42 + .58 * (1 - m), 0, 0, 0, 0, 0, 1, 0]
        img = grab(c)
        if img:
            p = skia.Paint(ColorFilter=skia.ColorFilters.Matrix(sep))
            c.save()
            c.resetMatrix()
            c.drawImage(img, 0, 0, skia.SamplingOptions(), p)
            q = skia.Paint(BlendMode=skia.BlendMode.kScreen, ImageFilter=skia.ImageFilters.Blur(22 * img.width() / W, 22 * img.width() / W, skia.TileMode.kClamp))
            q.setAlphaf(.55 * m)
            c.drawImage(img, 0, 0, skia.SamplingOptions(), q)
            c.restore()
    g = Pen(c)
    with g.at(W * .5, H * .40, u * 26):
        for k in range(14):                                                 # tia sáng xoay chậm
            a = k / 14 * math.tau
            g.fill(_ray(a, .055 + .03 * (k % 3), 1700), '#fff3cf', a=.34 * m, blend='screen', blur=14)
    g.glow(W * .5, H * .40, 1500, '#fff6d8', .9 * f + .25 * m)
    g.rect(0, 0, W, H, '#fffaf0', a=clamp(f * 1.12))


def _ray(a, w, r):
    p = skia.Path()
    p.moveTo(0, 0)
    p.lineTo(math.cos(a - w) * r, math.sin(a - w) * r)
    p.lineTo(math.cos(a + w) * r, math.sin(a + w) * r)
    p.close()
    return p


@trans('CAM-012', 'Chia đôi màn hình yêu xa', dur=1e9, kind='split', use='Hai người hai nơi, gọi điện hoặc nhớ nhau cùng lúc. opt: other=Scene thứ hai, who/who2=chủ thể mỗi ô.', tags=('split screen', 'yêu xa'))
def _(s, c, i, u, o):
    t = i / s.fps - o.get('t0', 0.)
    b = o['other']
    k = ease(t / o.get('open', .9)) if o.get('open', .9) else 1.
    mid, sl = H * lerp(1.06, .5, k), 46.
    A, B = o.get('who') or next(iter(s.roles)), o.get('who2') or next(iter(b.roles))
    j = min(i, len(b.frames) - 1)
    z = o.get('z', 1.72) * lerp(1., 1.05, clamp(t / 6))
    hx, hy = head(s, i, A, 12)
    kx, ky = head(b, j, B, 12)
    top = aim(hx, hy, lerp(z * .86, z, k), .5, lerp(.42, .275, k), blur=.4)
    bot = aim(kx, ky, z, .5, .5 + .285, blur=.4)
    s.draw(c, i, top)
    p = skia.Path()
    p.addPoly([skia.Point(0, mid + sl), skia.Point(W, mid - sl), skia.Point(W, H + 200), skia.Point(0, H + 200)], True)
    c.save()
    c.clipPath(p, doAntiAlias=True)
    c.translate(0, H * .5 * (1 - k))
    b.draw(c, j, bot)
    c.restore()
    g = Pen(c, t)
    g.line([(-20, mid + sl), (W + 20, mid - sl)], 26, '#ffffff', a=.95)
    g.line([(-20, mid + sl), (W + 20, mid - sl)], 7, '#ff8fa8')
    beat = 1 + .10 * max(0, math.sin(t * 5.2)) ** 6 + .06 * max(0, math.sin(t * 5.2 - .7)) ** 6
    if k > .6:
        q = smooth((k - .6) / .4)
        for n in range(5):                                                   # tín hiệu chạy qua lại giữa hai nơi
            v = (t * .45 + n / 5) % 1
            x = W * (v if n % 2 else 1 - v)
            g.heart(x, mid + sl - 2 * sl * x / W, 11 * math.sin(math.pi * v), '#ff6b8b', a=q)
        g.glow(W / 2, mid, 170, '#ff9fb4', .5 * q)
        g.heart(W / 2, mid - 4, 62 * beat * q, '#ffffff')
        g.heart(W / 2, mid - 4, 48 * beat * q, '#ff5f82')
