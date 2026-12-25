"""Đi, chạy, dừng, ngồi, đứng: nền chuyển động cơ bản. Bàn chân trụ luôn đứng yên trên sàn."""
from assets.motions.kit import *

mot('MOT-001', 'Đứng chờ, đổi trọng tâm', 6., [
    (0, dict(rs=.012, side=1.5, tilt=2, Lx=.034, Rx=-.034, Lk=14, Rk=6, **fk('l', 8, 6, 30, 22), **fk('r', 2, 8, 18, 14))),
    (1.6, dict(rs=.014, side=2, tilt=3, nod=2, turn=-30), 'soft'),
    (2.5, dict(rs=-.013, side=-2, tilt=-2, nod=-1, turn=-10, Rk=14, Lk=6, **fk('l', 2, 8, 16, 12), **fk('r', 12, 6, 34, 26)), 'soft'),
    (4.4, dict(rs=-.012, side=-1.6, tilt=-3, turn=-18), 'soft'),
    (5.2, dict(ry=-.004, nod=3), 'soft'),
    (6., dict(rs=.012, side=1.5, tilt=2, nod=0, ry=0, turn=-24, Rk=6, Lk=14, **fk('l', 8, 6, 30, 22), **fk('r', 2, 8, 18, 14)), 'soft')],
    loop=True, use='Nền đứng khi nói chuyện hoặc đợi; chuyển trọng tâm từ chân này sang chân kia.', tags=('nền', 'chờ'))

mot('MOT-002', 'Đi thong thả', 1., gait=dict(stride=.54, arm=22, elbow=18, bounce=.013, sway=.013), speed=.52, turn=-30,
    use='Dạo phố, đi về nhà. Tùy chọn speed, stop.', tags=('đi',))
mot('MOT-003', 'Chạy tới', 1., gait=dict(stride=1.02, lift=.075, bounce=.026, sway=.008, lean=13, arm=52, elbow=78, duty=.40, crouch=.030, kick=.14, head=2.4), speed=1.75, yaw=70., turn=-24,
    use='Chạy ra đón, chạy theo xin lỗi, đuổi kịp chuyến tàu.', tags=('chạy', 'gấp'))
mot('MOT-004', 'Rón rén', 1., gait=dict(stride=.36, lift=.105, bounce=.012, sway=.010, lean=15, duty=.62, crouch=.048, toe=8, head=2.5), speed=.25, yaw=64., turn=-26,
    over=[(0, {**R(.13, -.035, -.045, k=20, q=40, s='relax'), **L(.17, -.055, .03, k=20, q=40, s='relax'), 'lh': .7, 'rh': .7, 'turn': -20}),
          (.72, {'ry_': -.060, 'ly': -.030, 'turn': -34}, 'io'), (1.44, {'ry_': -.035, 'ly': -.055, 'turn': -20}, 'io')], over_dur=1.44, over_add=False,
    use='Lén tới gần để tạo bất ngờ, trốn khi đang bị giận.', tags=('đi', 'hài'))

mot('MOT-005', 'Dừng lại ngoái nhìn', 3.4, [
    (0, dict(yaw=78, turn=-14, Lx=.075, Rx=-.085, Rz=-.030, Lz=.030, **fk('l', -14, 7, 16), **fk('r', 16, 7, 20))),
    (.28, dict(turn=-16, nod=6, ry=-.012), 'out'),
    (.85, dict(yaw=60, turn=-104, nod=-1, tilt=-7, twist=-24, bend=-3, ry=-.004, rs=.012, **fk('l', 4, 9, 26, 16), **fk('r', -20, 14, 26)), 'back'),
    (2.4, dict(turn=-106, tilt=-10, nod=1, twist=-25, rs=.014), 'soft'),
    (3.1, dict(yaw=74, turn=-22, tilt=0, nod=7, twist=0, rs=0, bend=3, **fk('l', -4, 7, 14), **fk('r', 4, 7, 14)), 'io'),
    (3.4, dict(nod=6))],
    use='Lưu luyến lúc chia tay; đang giận mà vẫn ngoái xem người kia có theo không.', tags=('chia tay', 'dỗi'))

_ngoi = {**SIT, 'x': -.115}
mot('MOT-006', 'Ngồi xuống ghế', 2., [
    (0, dict(sit=0., x=0., Lx=.022, Rx=-.024, **fk('l', 6), **fk('r', 6))),
    (.35, dict(lean=6, nod=10, turn=-30, ry=-.010, **fk('l', 18, 9, 30), **fk('r', -16, 14, 20)), 'io'),
    (.85, dict(sit=.62, x=-.070, lean=30, bend=6, nod=-4, ry=0., Lx=.115, Rx=.06), 'io'),
    (1.18, dict(sit=1.06, x=-.115, lean=16, bend=8, nod=2, Lx=.185, Rx=.170, Lz=.045, Rz=-.040, Lk=10, Rk=10, **fk('l', 34, 6, 34, 20), **fk('r', 28, 6, 40, 20)), 'in'),
    (1.42, dict(sit=.985, lean=2, bend=5, nod=0, turn=-24, **L(.02, .03, 0, 'knee_f', w=.9), **R(.0, .03, 0, 'knee_n', w=.9)), 'back'),
    (2., dict(sit=1., lean=0, bend=3, nod=0), 'soft')],
    use='Ngồi xuống ghế băng hoặc ghế quán (mặt ghế 205 px, đổi bằng kênh seat).', tags=('ngồi',))
mot('MOT-007', 'Đứng lên khỏi ghế', 1.6, [
    (0, dict(**_ngoi, lean=0, bend=3, **L(.02, .03, 0, 'knee_f', w=.9), **R(.0, .03, 0, 'knee_n', w=.9))),
    (.40, dict(sit=.99, x=-.105, lean=32, bend=10, nod=-14, Lx=.170, Rx=.085), 'io'),
    (.80, dict(sit=.38, x=-.030, lean=22, nod=-8, Lx=.11, Rx=.03, lw=.2, rw=.2, **{k: v for k, v in fk('l', 20, 9, 30).items() if k != 'lw'}, **{k: v for k, v in fk('r', 20, 9, 30).items() if k != 'rw'}), 'io'),
    (1.12, dict(sit=-.03, x=0., lean=-3, bend=-3, nod=2, Lx=.022, Rx=-.024, Lz=.04, Rz=-.04, Lk=8, Rk=8, lw=0., rw=0., la=-6, ra=-6, le=12, re=12), 'out'),
    (1.6, dict(sit=0., lean=0, bend=0, nod=0, la=4, ra=4, le=14, re=14), 'soft')],
    use='Đứng dậy khi người kia tới, hoặc bỏ đi vì dỗi.', tags=('đứng',))


def _dua(u):
    out = {}
    for q, p in (('L', 0.), ('R', .5)):
        a = 34 * S(u, p) + 16
        x, y = .185 + .185 * math.sin(math.radians(a)) - .02, .052 + .185 * (1 - math.cos(math.radians(a)))
        out.update({q + 'x': x, q + 'y': y, q + 'p': -a * .55})
    return {**out, 'side': 1.8 * S(u, .1), 'tilt': 3 * S(u, .2), 'bend': 2 + 1.2 * C(u * 2), 'nod': 2 * S(u * 2, .1)}


mot('MOT-008', 'Ngồi đung đưa chân', 1.5, wave(_dua, 1.5), loop=True,
    base=dict(sit=1., seat=236., Lz=.045, Rz=-.040, Lk=8, Rk=8, **L(-.02, -.205, .085, k=-10, s='flat'), **R(-.02, -.205, -.085, k=-10, s='flat')),
    use='Ngồi ghế cao, thành cầu, lan can; tâm trạng vui hoặc hồi hộp chờ.', tags=('ngồi', 'vui'))
