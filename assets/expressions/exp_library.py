"""24 biểu cảm. Mỗi biểu cảm gồm nét mặt tĩnh (`face`), dáng đầu vai đi kèm (`body`), nét mặt biến đổi theo giây (`live`),
nhịp người (`move`) và ký hiệu cảm xúc (`fx`). Kênh xem engine/face.py và engine/rig.py."""
import math

from engine.anim import drift
from engine.draw import clamp, smooth
from engine.registry import asset


def exp(id, name, mood, face, *, body=None, live=None, move=None, fx=(), fade=.24, use='', tags=()):
    asset(id, name, group='expressions', tags=('biểu cảm', mood, *tags), use=use, mood=mood)(
        dict(face=face, body=body or {}, live=live, move=move, fx=fx, fade=fade))


def shake(rate, amp, on=.55, off=.45):
    """Vai rung từng tràng: cười khúc khích, nấc."""
    def f(t):
        g = 1. if (t % (on + off)) < on else 0.
        v = abs(math.sin(math.pi * rate * t)) * g * amp
        return dict(ry=.004 * v, lh=.55 * v, rh=.55 * v, nod=-2.2 * v, bend=1.2 * v)
    return f


exp('EXP-001', 'Bình yên', 'ấm', dict(ul=.12, ur=.12, ll=.12, lr=.12, mc=.50, mw=.85, blush=.34, acc=.1), body=dict(tilt=1.5),
    use='Trạng thái nền khi nghe người kia nói, ngồi cạnh nhau.')
exp('EXP-002', 'Mỉm cười dịu dàng', 'ấm', dict(ul=.10, ur=.10, ll=.34, lr=.34, byl=.18, byr=.18, mc=.95, mw=1.12, blush=.55, hl=1.15, acc=.35), body=dict(tilt=4, nod=2),
    use='Nhìn người thương lúc người kia không để ý.')
exp('EXP-003', 'Cười rạng rỡ', 'vui', dict(arc=1., byl=.42, byr=.42, bc=.7, mc=1.05, mo=.72, mw=1.32, mt=1., mg=.7, blush=.62, acc=.65), body=dict(nod=-6, lh=.25, rh=.25),
    live=lambda t: dict(mo=.72 + .10 * math.sin(t * 9) * math.exp(-t * .5)), move=lambda t: dict(ry=.004 * abs(math.sin(t * 7)) * math.exp(-t * .4), tilt=2.5 * math.sin(t * 2.2)),
    use='Gặp lại, nhận quà, tin vui.')
exp('EXP-004', 'Cười khúc khích', 'vui', dict(arc=1., byl=.30, byr=.30, mc=1.1, mo=.22, mw=.95, mt=.6, blush=.72, acc=.5), body=dict(nod=7, bend=4, lh=.4, rh=.4), move=shake(5.2, 1.),
    live=lambda t: dict(mo=.18 + .14 * abs(math.sin(t * 16)) * ((t % 1.) < .55)), use='Bị chọc cười, nén cười.')
exp('EXP-005', 'Ngại ngùng đỏ mặt', 'yêu', dict(ul=.26, ur=.26, gx=.45, gy=-.65, byl=.22, byr=.22, bal=.55, bar=.55, mc=.55, mw=.62, mz=.0, blush=1., acc=.45, hl=1.1), body=dict(nod=10, turn=-8, tilt=6, lh=.45, rh=.45),
    live=lambda t: dict(gx=.45 if (t % 2.6) < 1.7 else -.25, gy=-.65 if (t % 2.6) < 1.7 else -.1, mz=.25 * (1 - smooth(t / .8))), use='Được khen, chạm tay lần đầu.')
exp('EXP-006', 'Say đắm', 'yêu', dict(es=1.10, ul=0., ur=0., ll=.12, lr=.12, hl=1.65, shim=.35, byl=.38, byr=.38, bal=.3, bar=.3, bc=.6, mc=.85, mo=.16, mw=.80, mr=.2, mt=0., blush=.95, acc=1.), body=dict(tilt=7, nod=-2), fx=('hearts',),
    use='Yêu từ cái nhìn đầu, ngắm người kia.')
exp('EXP-007', 'Ngóng chờ', 'mong', dict(ul=-.45, ur=-.45, es=1.10, gy=.25, byl=.85, byr=.85, bal=.60, bar=.60, hl=1.45, mc=.55, mo=.13, mr=.5, mw=.60, blush=.5, acc=.3), body=dict(nod=-9, bend=3, lean=3, lh=.35, rh=.35),
    move=lambda t: dict(ry=.006 * smooth(math.sin(t * 3.4) * .5 + .5), nod=-1.5 * math.sin(t * 1.7)), use='Chờ tin nhắn, chờ ở điểm hẹn.')
exp('EXP-008', 'Ngạc nhiên', 'bất ngờ', dict(ul=-.8, ur=-.8, es=1.16, byl=.95, byr=.95, bc=.8, hl=.85, mo=.62, mr=.85, mw=.72, mc=0., mt=0., mg=.2, blush=.2, acc=.2), body=dict(nod=-8, bend=-4, lh=.7, rh=.7), fade=.12, fx=('shock',),
    live=lambda t: dict(es=1.16 + .12 * math.exp(-t * 6) * math.cos(t * 22), mo=.62 + .2 * math.exp(-t * 5)), use='Bất ngờ gặp, nhận quà không báo trước.')
exp('EXP-009', 'Bối rối', 'rối', dict(ul=-.1, ur=.16, gx=.35, gy=.25, byl=.62, byr=-.05, bal=.2, bar=.25, mc=-.15, mk=.8, mw=.72, mo=0., mz=.30, sweat=.9, blush=.35, acc=-.15, quiver=.25), body=dict(tilt=-8, nod=2), fx=('?',),
    live=lambda t: dict(gx=.38 * math.sin(t * 2.6)), use='Không hiểu vì sao người kia giận.')
exp('EXP-010', 'Lo lắng', 'lo', dict(ul=-.18, ur=-.18, byl=.30, byr=.30, bal=1.0, bar=1.0, bc=.15, mc=-.55, mw=.70, mz=.35, hl=.9, blush=.12, sweat=.55, acc=-.35, quiver=.35), body=dict(nod=3, lh=.5, rh=.5, bend=3),
    live=lambda t: dict(gx=.16 * drift('lo', t, 2.4)), use='Đợi mãi không thấy trả lời.')
exp('EXP-011', 'Buồn man mác', 'buồn', dict(ul=.40, ur=.40, gy=-.55, byl=.02, byr=.02, bal=.85, bar=.85, bc=.2, mc=-.55, mw=.78, hl=.85, blush=.14, acc=-.6, shim=.15), body=dict(nod=12, bend=5, lh=-.3, rh=-.3), fade=.5,
    use='Nhớ chuyện cũ, một mình trên đường về.')
exp('EXP-012', 'Rưng rưng', 'buồn', dict(ul=.08, ur=.08, ll=.30, lr=.30, byl=.18, byr=.18, bal=1.15, bar=1.15, mc=-.55, mw=.72, mz=.55, hl=1.45, shim=1., tear=1., blush=.42, nose=.45, acc=-.65), body=dict(nod=2, tilt=3, lh=.35, rh=.35), fade=.4,
    use='Sắp khóc, chưa rơi lệ.')
exp('EXP-013', 'Khóc', 'buồn', dict(ul=.93, ur=.93, byl=.12, byr=.12, bal=1.35, bar=1.35, mc=-1.0, mo=.42, mw=1.05, mt=.5, mg=.5, tear=1., drip=1., blush=.62, nose=.75, acc=-1.), body=dict(nod=9, bend=7, lh=.6, rh=.6), fade=.35, move=shake(3.6, .8, .8, .5),
    live=lambda t: dict(mo=.38 + .16 * abs(math.sin(t * 5.6))), use='Cao trào buồn, chia xa.')
exp('EXP-014', 'Nén khóc', 'buồn', dict(ul=.12, ur=.12, ll=.52, lr=.52, gy=.45, byl=-.08, byr=-.08, bal=1.0, bar=1.0, mc=-.75, mw=.66, mz=.95, hl=1.3, shim=.85, tear=.7, puff=.35, blush=.5, nose=.55, acc=-.55, quiver=.5), body=dict(nod=-3, lh=.65, rh=.65), fade=.35,
    use='Cố tỏ ra ổn lúc tiễn người yêu.')
exp('EXP-015', 'Dỗi phụng phịu', 'dỗi', dict(ul=.30, ur=.30, gx=-.55, gy=.1, byl=-.12, byr=-.12, bal=-.75, bar=-.75, bc=.1, mp=1., mc=-.35, mw=.72, puff=1., blush=.72, acc=-.1, storm=.0), body=dict(turn=-16, nod=-5, tilt=-4, lh=.35, rh=.35), fade=.22,
    live=lambda t: dict(gx=-.55 if (t % 3.2) < 2.3 else .75), use='Dỗi yêu, chờ được dỗ; liếc trộm rồi quay đi.')
exp('EXP-016', 'Giận thật', 'giận', dict(ul=.20, ur=.20, ll=.18, lr=.18, byl=-.34, byr=-.34, bal=-1.45, bar=-1.45, bc=-.1, bw=1.2, mc=-.80, mo=.0, mw=.95, hl=.6, blush=.55, acc=-.2, storm=1., quiver=.4), body=dict(nod=5, lh=.55, rh=.55, bend=3), fade=.18, fx=('steam', 'vein'),
    move=lambda t: dict(tilt=.8 * math.sin(t * 26), lh=.12 * math.sin(t * 24)), use='Giận vì lỡ hẹn, bị nói dối.')
exp('EXP-017', 'Ghen nhẹ', 'dỗi', dict(ul=.44, ur=.30, gx=.95, gy=.05, byl=-.10, byr=.36, bal=-.7, bar=-.35, mc=-.38, mk=-.9, mw=.70, blush=.38, acc=-.2), body=dict(turn=-14, nod=3, tilt=-5), use='Liếc sang khi người kia khen ai đó; hài, không kiểm soát.')
exp('EXP-018', 'Lạnh nhạt', 'giận', dict(ul=.48, ur=.48, ll=.05, lr=.05, gx=-.30, byl=-.10, byr=-.10, bal=0., bar=0., bc=0., mc=-.08, mw=.70, hl=.45, blush=.05, acc=-.35), body=dict(turn=-10, nod=-4), fade=.35, use='Im lặng khi còn giận.')
exp('EXP-019', 'Thở dài mệt mỏi', 'mệt', dict(ul=.55, ur=.55, gy=-.4, byl=.05, byr=.05, bal=.55, bar=.55, mc=-.25, mo=.20, mr=.6, mw=.60, mt=0., hl=.7, blush=.12, gloom=.6, acc=-.75), body=dict(nod=13, bend=8, lh=-.6, rh=-.6), fade=.4, fx=('sigh',),
    move=lambda t: dict(lh=.7 * math.sin(clamp(t % 2., 0, 1) * math.pi), rh=.7 * math.sin(clamp(t % 2., 0, 1) * math.pi), bend=-3 * math.sin(clamp(t % 2., 0, 1) * math.pi)),
    live=lambda t: dict(mo=.26 if t % 2. > .7 else .05), use='Hết ngày dài, lời xin lỗi chưa gửi.')
exp('EXP-020', 'Buồn ngủ', 'mệt', dict(ul=.72, ur=.80, byl=.25, byr=.18, bal=.3, bar=.3, mc=.10, mo=.0, mw=.62, hl=.6, blush=.32, acc=-.4), body=dict(nod=10, tilt=9), fade=.5, fx=('zzz',),
    live=lambda t: dict(ul=.72 + .28 * smooth(math.sin(t * 1.5) * 1.4), ur=.78 + .22 * smooth(math.sin(t * 1.5) * 1.4)), move=lambda t: dict(nod=7 * max(0., math.sin(t * 1.5)) ** 2, tilt=3 * math.sin(t * 1.5)),
    use='Gọi video khuya, ngủ gật trên vai.')
exp('EXP-021', 'Tinh nghịch nháy mắt', 'vui', dict(ul=.0, ur=0., byl=.52, byr=-.05, bal=.1, bar=-.2, mc=1.0, mk=.95, mw=1.0, mo=.0, blush=.5, hl=1.25, acc=.5), body=dict(tilt=9, nod=-2), fade=.16, fx=('sparkle',),
    live=lambda t: dict(ur=smooth((t - .15) / .10) * (1 - smooth((t - 1.15) / .16)) if t < 1.6 else 0., mo=.12 * smooth(t / .3), mt=1.), use='Trêu chọc, giấu quà sau lưng.')
exp('EXP-022', 'Hối lỗi mắt cún', 'làm lành', dict(es=1.14, ul=.04, ur=.04, gy=.55, byl=.42, byr=.42, bal=1.25, bar=1.25, hl=1.6, shim=.7, mc=-.42, mw=.56, mz=.18, blush=.55, acc=-.5), body=dict(nod=9, lh=.5, rh=.5, bend=4), fade=.3,
    use='Xin lỗi, năn nỉ.')
exp('EXP-023', 'Cười trong nước mắt', 'làm lành', dict(ul=.12, ur=.12, ll=.62, lr=.62, byl=.32, byr=.32, bal=.95, bar=.95, mc=1.0, mo=.26, mw=1.05, mt=1., hl=1.4, shim=.9, tear=1., drip=.8, blush=.80, nose=.5, acc=.55), body=dict(tilt=4, nod=-1), fade=.45,
    move=shake(3.2, .45, .7, .7), use='Làm lành, gặp lại sau yêu xa.')
exp('EXP-024', 'Nhớ nhung mơ màng', 'nhớ', dict(ul=.32, ur=.32, gx=.40, gy=.60, byl=.30, byr=.30, bal=.62, bar=.62, bc=.5, mc=.32, mw=.66, hl=1.25, shim=.35, blush=.48, acc=.05), body=dict(nod=-8, tilt=8), fade=.5,
    move=lambda t: dict(tilt=2.5 * math.sin(t * .9), rs=.006 * math.sin(t * .9)), use='Nhìn trời, đọc lại tin nhắn cũ.')
