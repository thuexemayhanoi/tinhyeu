"""Mười ba động tác đôi. A quay phải đứng trái, B quay trái đứng phải (trừ khi `faces` ghi khác). xs: vị trí hai người so với tâm.

Tay chạm người kia bằng neo 'O.…' nên khoảng cách, chiều cao và vai nam nữ có đổi thì tay vẫn đặt đúng chỗ.
"""
from assets.motions.kit import *

NHAM = dict(ul=.96, ur=.96, byl=.10, byr=.10, mc=.55, mw=.8, blush=.85, acc=.8)
CHU = dict(ul=.96, ur=.96, mp=1., mc=.15, mw=.52, blush=.8, acc=.9)
HA = dict(ul=-.1, ur=-.1, byl=.45, byr=.45, mo=.78, mr=.35, mw=.95, mt=.3, mc=.4, blush=.5, acc=.5)

mot('MOT-028', 'Nắm tay đi dạo', 1., faces=(1, 1), xs=(-.176, .172),
    A=dict(gait=dict(stride=.52, arm=16, elbow=16, sway=.012), speed=.46, turn=-22, over=[(0, dict(z=.03, **L(.0, .006, .0, 'O.ha_n', s='hold'), tilt=5)), (1.2, dict(tilt=1), 'io'), (2.4, dict(tilt=5), 'io')], over_dur=2.4, moods=[(0, 'EXP-002')]),
    B=dict(gait=dict(stride=.52, arm=16, elbow=16, sway=.012), speed=.46, turn=-30, over=[(0, dict(ra=-47, rb=10, re=8, rt=0, rs_='hold', turn=-30, tilt=0)), (.8, dict(ra=-42, turn=-34), 'io'), (1.3, dict(ra=-49, turn=-92, tilt=-8), 'io'), (2.0, dict(ra=-43, turn=-90, tilt=-9), 'io'), (2.4, dict(ra=-47, turn=-30, tilt=0), 'io')], over_dur=2.4, moods=[(0, 'EXP-003')]),
    use='Đi dạo phố, công viên; người đi trước ngoái lại cười.', tags=('hẹn hò', 'đi'))

mot('MOT-029', 'Chạm tay ngập ngừng rồi nắm', 4.6, xs=(-.205, .205),
    A=dict(base=dict(yaw=36, turn=0), keys=[
        (0, dict(**fk('l', 4), **fk('r', 4), turn=-8, nod=2)), (.7, dict(**L(.060, -.250, .135, s='relax'), nod=8, turn=4, bend=3), 'io'), (1.15, dict(lz=.175, lx=.065, ly=-.235, nod=9), 'io'),
        (1.40, dict(lz=.085, lx=.030, ly=-.250, turn=-52, nod=-4, lh=.6, rh=.6, tilt=-4), 'out'), (2.2, dict(turn=-50, nod=-3), 'soft'),
        (2.7, dict(lz=.13, turn=2, nod=8, lh=.2, rh=.2, tilt=2), 'io'), (3.05, dict(lx=.085, lz=.192, ly=-.220), 'io'), (3.5, dict(turn=26, nod=4, tilt=7, bend=2, side=1.5), 'io'), (4.6, dict(tilt=8, nod=3), 'soft')],
        moods=[(0, 'EXP-005'), (3.1, 'EXP-002')]),
    B=dict(base=dict(yaw=36, turn=0), keys=[
        (0, dict(**fk('l', 4), **fk('r', 4), turn=-16, nod=4)), (1.05, dict(la=8, lb=16, le=12, nod=6)), (1.25, dict(la=-10, lb=4, le=26, lh=.8, rh=.6, nod=-4, turn=-30, bend=-3), 'out'),
        (2.0, dict(la=4, lb=8, le=14, lh=.3, rh=.3, turn=-46, nod=8), 'io'), (2.9, dict(turn=-44, nod=9)), (3.10, dict(**L(.0, .010, .0, 'O.ha_f', s='hold'), turn=-10), 'io'), (3.7, dict(turn=22, nod=6, tilt=6, side=1.5), 'io'), (4.6, dict(nod=5, tilt=8), 'soft')],
        moods=[(0, 'EXP-005'), (1.12, 'EXP-008'), (1.7, 'EXP-005'), (3.6, 'EXP-006')], cues=[(1.15, 'SFX-024', .4), (3.1, 'SFX-008', .8)]),
    back=None, use='Lần đầu nắm tay: chạm, rụt lại, rồi nắm.', tags=('ngại', 'yêu'))

mot('MOT-030', 'Ôm chầm lấy nhau', 4., xs=(-.300, .300),
    A=dict(keys=[(0, dict(**fk('l', 16, 14, 30), **fk('r', 14, 14, 30), lean=4)), (.45, dict(x=.120, lean=12, **L(.215, .02, .07, s='open'), **R(.200, -.01, -.09, s='open')), 'in'),
                 (.82, dict(x=.195, lean=2, bend=5, z=-.030, **L(.0, .0, .0, 'O.back_f', s='flat'), **R(.0, .0, .0, 'O.back_n', s='flat', k=20), nod=10, turn=-22, tilt=-4), 'out'),
                 (1.05, dict(x=.188, bend=7, ry=-.008), 'io'), (1.8, dict(side=.6, tilt=-1, ry=-.004, ry_=.012), 'soft'), (2.7, dict(side=-2.4, tilt=-5, ry_=-.012), 'soft'), (3.4, dict(side=.2, ry_=.010, tilt=-2), 'soft'), (4., dict(side=.6, tilt=-1, ry_=.012), 'soft')],
           moods=[(0, 'EXP-003'), (.8, dict(face=NHAM, fade=.3))]),
    B=dict(keys=[(0, dict(**fk('l', 16, 14, 30), **fk('r', 14, 14, 30), lean=4)), (.42, dict(x=.150, lean=13, **L(.215, .05, .07, s='open'), **R(.200, .03, -.09, s='open')), 'in'),
                 (.80, dict(x=.215, lean=3, bend=2, z=.030, Lp=16, Rp=16, ry=.016, **L(.0, .0, .0, 'O.back_f', s='flat'), **R(.0, -.02, .0, 'O.back_n', s='flat', k=10), nod=2, turn=-40, tilt=13), 'out'),
                 (1.2, dict(ry=0., Lp=0., Rp=0., nod=6, bend=5), 'io'), (1.8, dict(side=-1.6, tilt=15), 'soft'), (2.7, dict(side=1.4, tilt=12), 'soft'), (3.4, dict(side=-1.2, tilt=14), 'soft'), (4., dict(side=-1.6, tilt=15), 'soft')],
           moods=[(0, 'EXP-003'), (.8, dict(face=NHAM, fade=.3))], cues=[(.78, 'SFX-006', 1.), (1.1, 'SFX-008', .7)]),
    back=1.8, use='Gặp lại sau yêu xa, làm lành.', tags=('ôm', 'gặp lại'))

mot('MOT-031', 'Ôm từ phía sau', 4., faces=(1, 1), xs=(-.158, .080),
    A=dict(keys=[(0, dict(x=-.10, **fk('l', 20, 12, 40), **fk('r', 20, 12, 40), z=.035)), (.7, dict(x=.0, lean=6, bend=8, **L(.005, .010, .010, 'O.belly', s='relax'), **R(-.030, .0, -.045, 'O.belly', s='relax', k=20), nod=4, turn=-30, tilt=-7, side=-3, z=.035), 'io'),
                 (1.7, dict(side=-1.5, tilt=-4), 'soft'), (2.8, dict(side=-4.2, tilt=-8), 'soft'), (4., dict(side=-1.5, tilt=-4), 'soft')], moods=[(0, 'EXP-021'), (.6, dict(face=NHAM, fade=.35))]),
    B=dict(keys=[(0, dict(**fk('l', 6), **fk('r', 6), turn=-20, z=-.035)), (.62, dict(ry=.006, lh=.8, rh=.8, nod=-6, bend=-3), 'out'), (1.1, dict(**L(.0, .012, .0, 'O.ha_f', s='relax'), **R(.0, .016, .0, 'O.ha_n', s='relax', k=24), lh=.2, rh=.2, ry=0., nod=7, turn=-26, tilt=9, bend=2, lean=3), 'io'),
                 (1.7, dict(side=2.4, tilt=11), 'soft'), (2.8, dict(side=-.4, tilt=7), 'soft'), (4., dict(side=2.4, tilt=11), 'soft')], moods=[(0, 'EXP-001'), (.5, 'EXP-008'), (1.1, 'EXP-006')], cues=[(.65, 'SFX-006', .7)]),
    back=1.7, use='Bất ngờ ôm từ sau trong bếp, ban công, bờ biển.', tags=('ôm', 'bất ngờ'))

_ghe = {**SIT, 'yaw': 32., 'Lx': .175, 'Rx': .185, 'Lz': .040, 'Rz': -.045}
mot('MOT-032', 'Ngồi tựa vai', 5., xs=(-.170, .165),
    A=dict(base=dict(**_ghe, z=-.02, turn=-6), keys=[(0, dict(**L(.0, .02, 0, 'knee_f', s='relax'), **R(.0, .02, 0, 'knee_n', s='relax'), tilt=0, nod=2)),
        (.9, dict(tilt=-3, nod=-3, turn=2, lh=.5), 'io'), (1.7, dict(**L(-.005, -.030, .0, 'O.shoulder_n', s='relax', k=20), ol=-1., tilt=3, nod=6, turn=-26, side=-2, lh=0., bend=2), 'io'),
        (3., dict(tilt=6, bend=3.2, side=-1), 'soft'), (4., dict(tilt=4, bend=2, side=-2), 'soft'), (5., dict(tilt=6, bend=3, side=-1), 'soft')], moods=[(0, 'EXP-001'), (.9, 'EXP-005'), (2.0, 'EXP-002')]),
    B=dict(base=dict(**_ghe, z=.03, turn=-6), keys=[(0, dict(**L(.0, .02, 0, 'knee_f', s='relax'), **R(.0, .02, 0, 'knee_n', s='relax'), tilt=0, nod=4)),
        (.45, dict(turn=16, nod=2), 'io'), (1.0, dict(x=.030, side=7, tilt=22, nod=4, turn=0, bend=2, **R(.05, .04, .02, 'lap', s='relax'), **L(.05, .04, -.02, 'lap', s='relax')), 'io'),
        (2., dict(side=8, tilt=25, nod=6), 'soft'), (3., dict(bend=3.2), 'soft'), (4., dict(bend=2, tilt=24), 'soft'), (5., dict(bend=3.2, tilt=25), 'soft')], moods=[(0, 'EXP-002'), (1.1, dict(face={**NHAM, 'acc': .6}, fade=.5))]),
    back=3., use='Ghế công viên, bến xe, hiên nhà; ghế băng PRP-019 đặt đúng tâm hai người.', tags=('ngồi', 'bình yên'))

_xoa = [(.95 + .22 * i, dict(rx=-.020 if i % 2 else -.056, ry_=.034 if i % 2 else .026, rq=8 if i % 2 else -8), 'io') for i in range(7)]
mot('MOT-033', 'Xoa đầu', 3.4, xs=(-.165, .165),
    A=dict(keys=[(0, dict(**fk('r', 6), **fk('l', 6))), (.40, dict(**R(.13, .10, -.05, s='flat', k=20), lean=4), 'io'), (.75, dict(**R(-.05, .030, .0, 'O.brow', s='flat', k=20), lean=8, bend=3, nod=8, turn=-14, tilt=4), 'io'), *_xoa,
                 (2.52, dict(rx=-.085, ry_=.070), 'io'), (2.95, dict(**R(.13, -.10, -.03, s='relax'), lean=3, nod=4), 'io'), (3.4, dict(**fk('r', 10, 8, 26), lean=1, bend=1), 'soft')], moods=[(0, 'EXP-002')]),
    B=dict(keys=[(0, dict(**fk('l', 6), **fk('r', 6), nod=-4)), (.70, dict(nod=8, ry=-.018, lh=.8, rh=.8, **L(.07, -.13, -.03, s='fist'), **R(.08, -.14, .02, s='fist')), 'io'),
                 *[(.95 + .22 * i, dict(tilt=5 if i % 2 else -5, ry=-.024 if i % 2 else -.016, nod=11 if i % 2 else 8), 'io') for i in range(7)], (2.8, dict(tilt=3, ry=0., nod=-3, lh=.3, rh=.3), 'io'), (3.4, dict(nod=0, tilt=4), 'soft')], moods=[(0, 'EXP-001'), (.7, dict(face={**NHAM, 'arc': 1.}, fade=.2)), (2.7, 'EXP-005')], cues=[(.8, 'SFX-005', .5)]),
    use='An ủi, khen ngoan; người thấp hơn rụt cổ thích thú.', tags=('chăm sóc',))

mot('MOT-034', 'Đút kem cho nhau', 3.8, xs=(-.195, .195),
    A=dict(keys=[(0, dict(**R(.120, -.110, .0, s='hold'), **fk('l', 6), nod=4)), (.7, dict(**R(-.062, -.090, .0, 'O.mouth', s='hold', k=0), lean=5, nod=2, tilt=5), 'io'), (1.15, dict(rx=-.034, ry_=-.088), 'io'),
                 (1.6, dict(rx=-.105, ry_=-.130), 'io'), (2.2, dict(**R(.140, -.085, .0, s='hold'), lean=-2, nod=-4, tilt=-3), 'io'), (3.8, dict(nod=0, tilt=4, lean=0), 'soft')], moods=[(0, 'EXP-021'), (1.6, 'EXP-003')],
           props=[(0, None, 'n', 'PRP-009', dict(s=.92, bite=lambda u: 1. if u > 1.2 else 0.))]),
    B=dict(keys=[(0, dict(**fk('l', 6), **fk('r', 6))), (.6, dict(lean=6, bend=3, nod=-6, **L(-.03, -.20, .02, s='relax'), **R(-.03, -.20, -.02, s='relax')), 'io'), (1.05, dict(lean=11, nod=0), 'io'), (1.22, dict(lean=12, nod=9), 'in'), (1.5, dict(lean=2, nod=2), 'out'),
                 (1.8, dict(**L(.045, -.035, .03, 'cheek_f', s='flat'), **R(.045, -.035, -.03, 'cheek_n', s='flat'), lh=.6, rh=.6, tilt=6), 'io'), *[(2.0 + .16 * i, dict(ry=-.007 if i % 2 else .004, tilt=7 if i % 2 else 3), 'io') for i in range(8)], (3.8, dict(ry=0., tilt=6), 'soft')],
           moods=[(0, 'EXP-007'), (.6, dict(face=HA, fade=.25)), (1.18, dict(face=dict(arc=1., mc=.9, mw=.7, puff=.8, mz=.5, blush=.8, acc=.8), fade=.12)), (2.6, 'EXP-006')], cues=[(1.2, 'SFX-025', .7)]),
    use='Hẹn hò, làm hòa bằng đồ ăn; đổi prop sang PRP-008 hoặc PRP-016 được.', tags=('hẹn hò', 'hài'))

mot('MOT-035', 'Hôn lên trán', 3.8, xs=(-.162, .162),
    A=dict(keys=[(0, dict(**fk('l', 6), **fk('r', 6), z=.04)), (.55, dict(**L(-.035, .010, .0, 'O.shoulder_f', s='flat'), **R(-.115, -.060, .0, 'O.shoulder_n', s='flat', k=14), nod=10, turn=-10), 'io'),
                 (1.25, dict(x=.016, Lp=18, Rp=18, ry=.024, lean=6, bend=4, nod=14, turn=4), 'io'), (1.55, dict(x=.026, lean=8, nod=13)), (2.1, dict(x=.026, nod=13)), (2.6, dict(x=.0, Lp=0., Rp=0., ry=0., lean=2, bend=1, nod=9, turn=-14, tilt=5), 'io'), (3.8, dict(nod=8, tilt=6), 'soft')],
           moods=[(0, 'EXP-006'), (1.0, dict(face=CHU, fade=.3)), (2.35, 'EXP-002')]),
    B=dict(keys=[(0, dict(**fk('l', 6), **fk('r', 6), nod=-8, z=-.04)), (.7, dict(**L(.0, -.012, .0, 'O.el_f', s='relax'), **R(.0, -.012, .0, 'O.el_n', s='relax'), nod=-6), 'io'), (1.3, dict(nod=16, ry=-.020, lh=.5, rh=.5, turn=-10), 'io'), (2.2, dict(nod=17)),
                 (2.8, dict(nod=-6, ry=0., lh=.2, rh=.2, turn=-22, tilt=6), 'io'), (3.8, dict(nod=-4, tilt=7), 'soft')], moods=[(0, 'EXP-006'), (.95, dict(face=NHAM, fade=.3)), (2.6, 'EXP-005')], cues=[(1.62, 'SFX-007', .9), (1.9, 'SFX-008', .6)]),
    use='Tạm biệt, chúc ngủ ngon, xin lỗi xong.', tags=('hôn', 'yêu'))

mot('MOT-036', 'Móc ngoéo hứa', 3.6, xs=(-.215, .215),
    A=dict(keys=[(0, dict(**fk('l', 6), **fk('r', 6))), (.5, dict(**L(.175, -.050, .010, s='pinky', q=0), nod=6, lean=2), 'io'), (.95, dict(lx=.190, ly=-.055), 'io'), *[(1.2 + .2 * i, dict(ly=-.030 if i % 2 == 0 else -.085, nod=8 if i % 2 else 3), 'io') for i in range(6)],
                 (2.5, dict(ly=-.045, lx=.195, nod=4, tilt=6, turn=-14), 'io'), (3.6, dict(nod=3, tilt=7), 'soft')], moods=[(0, 'EXP-022'), (2.2, 'EXP-002')]),
    B=dict(keys=[(0, dict(**fk('l', 6), **fk('r', 6), turn=-50, nod=-4)), (.55, dict(turn=-46, nod=-6), 'soft'), (.9, dict(**L(-.012, .0, .0, 'O.ha_f', s='pinky', q=0), turn=-20, nod=6), 'io'),
                 *[(1.2 + .2 * i, dict(nod=7 if i % 2 else 2, ry=-.005 if i % 2 else .003), 'io') for i in range(6)], (2.5, dict(nod=0, tilt=6, ry=0.), 'io'), (3.6, dict(nod=1, tilt=8), 'soft')], moods=[(0, 'EXP-015'), (1.1, 'EXP-002'), (2.4, 'EXP-003')], cues=[(.95, 'SFX-024', .6)]),
    use='Hứa không để người kia đợi nữa; kết màn làm lành.', tags=('làm lành', 'hứa'))

_choc = []
for i, t in enumerate((.7, 1.25, 1.8)):
    _choc += [(t - .16, dict(rx=-.075), 'io'), (t, dict(rx=-.012), 'in'), (t + .16, dict(rx=-.065), 'out')]
mot('MOT-037', 'Chọc má làm lành', 4., faces=(1, 1), xs=(-.165, .150),
    A=dict(base=dict(z=.03), keys=[(0, dict(**fk('l', -8, 8, 40, 30), **fk('r', 6))), (.42, dict(**R(-.075, -.004, -.01, 'O.cheek_n', s='point', k=20), lean=9, bend=5, tilt=5, turn=-18), 'io'), *_choc,
                 (2.3, dict(**R(.12, -.06, -.02, s='relax'), lean=2, nod=-3, tilt=8), 'io'), (4., dict(nod=2, tilt=6), 'soft')], moods=[(0, 'EXP-022'), (.4, 'EXP-021'), (2.3, 'EXP-002')]),
    B=dict(base=dict(z=-.03), keys=[(0, dict(**R(.088, -.128, .020, k=16, s='fist'), **L(.040, -.088, -.112, k=22, s='relax'), ol=1., turn=-18, nod=-7, bend=-2, lh=.4, rh=.4)),
                 *[k for t in (.7, 1.25) for k in ((t, dict(turn=-18, tilt=0)), (t + .07, dict(turn=-8, tilt=7, side=2), 'out'), (t + .30, dict(turn=-18, tilt=0, side=0), 'io'))],
                 (1.8, dict(turn=-18, tilt=0)), (1.87, dict(turn=-8, tilt=7), 'out'), (2.15, dict(nod=3, bend=3, tilt=0, turn=-30), 'io'), *[(2.3 + .14 * i, dict(ry=-.006 if i % 2 else .004, lh=.7 if i % 2 else .4, rh=.7 if i % 2 else .4), 'io') for i in range(6)],
                 (3.2, dict(turn=-88, nod=2, tilt=-6, ry=0., bend=0, twist=-14, **R(.09, -.150, -.02, s='relax'), **L(.10, -.160, .02, s='relax')), 'io'), (4., dict(turn=-90, tilt=-8), 'soft')],
           moods=[(0, 'EXP-015'), (1.95, 'EXP-004'), (3.1, 'EXP-005')], cues=[(.7, 'SFX-023', .8), (1.25, 'SFX-023', .8), (1.8, 'SFX-023', 1.)]),
    use='Dỗ người đang dỗi: chọc má ba cái là phì cười.', tags=('làm lành', 'hài', 'dỗi'))

mot('MOT-038', 'Kéo tay áo năn nỉ', 4., faces=(1, 1), xs=(-.138, .128),
    A=dict(base=dict(z=.03), keys=[(0, dict(**fk('l', 6), **fk('r', 6))), (.45, dict(**R(-.028, -.005, .0, 'O.sleeve_n', s='fist'), **L(-.028, -.045, .0, 'O.sleeve_n', s='fist'), ry=-.030, lean=4, bend=5, nod=-6, Lk=18, Rk=18), 'io'),
                 *[(.75 + .32 * i, dict(side=5 if i % 2 else -5, tilt=9 if i % 2 else -6, ry=-.040 if i % 2 else -.022, rs=.016 if i % 2 else -.016), 'io') for i in range(8)], (3.4, dict(side=0, tilt=7, ry=-.012, rs=0), 'io'), (4., dict(nod=-4, tilt=8), 'soft')], moods=[(0, 'EXP-022'), (3.3, 'EXP-002')]),
    B=dict(base=dict(z=-.03), keys=[(0, dict(turn=-16, nod=-8, bend=-3, **fk('r', -2, 10, 74, 12, s='fist'), **fk('l', 20, 6, 84, 20, s='fist'), lh=.4, rh=.4)), *[(.75 + .32 * i, dict(ra=2 if i % 2 else -14, side=2 if i % 2 else -2, rb=14 if i % 2 else 5), 'io') for i in range(8)],
                 (1.6, dict(turn=-14, nod=-9)), (1.95, dict(turn=-58, nod=-4), 'io'), (2.3, dict(turn=-14, nod=-11), 'io'), (3.0, dict(turn=-20, nod=-4)), (3.5, dict(turn=-88, nod=6, tilt=-7, bend=2, ra=-4, side=0, rb=10, lh=.1, rh=.1), 'io'), (4., dict(tilt=-8), 'soft')],
           moods=[(0, 'EXP-018'), (1.9, 'EXP-017'), (2.4, 'EXP-015'), (3.3, 'EXP-005')], cues=[(.6, 'SFX-005', .6), (1.4, 'SFX-005', .4)]),
    use='Xin lỗi bằng cách đung đưa tay áo; người dỗi mềm lòng dần.', tags=('làm lành', 'năn nỉ'))

mot('MOT-039', 'Che chung một chiếc ô', 5., xs=(-.165, .165),
    A=dict(base=dict(yaw=44, z=-.02), keys=[(0, dict(**L(.135, -.085, .020, s='hold'), **fk('r', 6), turn=-20, tilt=0, nod=0)), (1., dict(lx=.160, turn=-4, nod=9, tilt=6, bend=2), 'io'), (2., dict(lx=.172, ly=-.080, nod=8, tilt=7), 'soft'),
        (3., dict(nod=-12, turn=-14, tilt=2), 'io'), (4., dict(nod=8, turn=-4, tilt=6, lx=.165), 'io'), (5., dict(lx=.172, tilt=7), 'soft')], moods=[(0, 'EXP-001'), (.9, 'EXP-002')], props=[(0, None, 'f', 'PRP-003', dict(s=1.0, rot=lambda u: 5 * min(1., u)))]),
    B=dict(base=dict(yaw=44, z=.02), keys=[(0, dict(**L(.07, -.10, -.03, s='relax', k=20), **R(.075, -.12, .03, s='relax', k=20), lh=.8, rh=.8, nod=4, turn=-16, x=0.)), (1., dict(x=.030, **L(.0, -.02, .0, 'O.sleeve_f', s='relax'), nod=-8, turn=-4, tilt=6, lh=.4, rh=.4), 'io'),
        (2., dict(nod=-7, tilt=9, side=2), 'soft'), (3., dict(nod=8, turn=-16, tilt=12, side=4), 'io'), (4., dict(nod=7, tilt=13), 'soft'), (5., dict(nod=-7, turn=-4, tilt=9, side=2), 'soft')], moods=[(0, 'EXP-010'), (.9, 'EXP-005'), (3.0, dict(face=NHAM, fade=.4)), (4.6, 'EXP-006')]),
    back=2., use='Trú mưa chung ô; ô nghiêng dần về phía người kia.', tags=('mưa', 'chăm sóc'))


def _xoay(t0, t1, n):
    """Bước chân luân phiên khi xoay người, để bàn chân nhấc rồi đặt chứ không trượt."""
    d = (t1 - t0) / n
    out = [(t0, dict(Ly=0., Ry=0., Lp=0., Rp=0.))]
    for i in range(n):
        a, b = ('L', 'R') if i % 2 else ('R', 'L')
        out += [(t0 + (i + .5) * d, {a + 'y': .026, a + 'p': 14, b + 'y': .0035, b + 'p': 16}, 'io'), (t0 + (i + 1) * d, {a + 'y': .0035, a + 'p': 8, b + 'y': .0035, b + 'p': 8}, 'io')]
    return out + [(t1 + .12, dict(Ly=0., Ry=0., Lp=0., Rp=0.), 'io')]


def _nhip(t0, n, d=.6):
    """Đung đưa theo nhịp waltz."""
    return [(t0 + i * d, dict(x=.020 if i % 2 else -.020, side=3 if i % 2 else -3, ry=-.010 if i % 2 else .0, tilt=5 if i % 2 else 0), 'io') for i in range(n)]


mot('MOT-040', 'Khiêu vũ xoay một vòng', 4.8, xs=(-.158, .158), loop=True,
    A=dict(base=dict(z=-.015), keys=[(0, dict(**L(.150, -.030, .040, s='relax'), **R(-.125, .070, .0, 'O.waist_n', s='flat'), nod=8, turn=-14)), *_nhip(.0, 3), (1.35, dict(lx=.150, ly=-.03, rw=1.)), (1.80, dict(lx=.200, ly=.090, lz=.010, rw=0., ra=10, rb=16, nod=2, x=-.03), 'io'),
        (2.9, dict(lx=.200, ly=.090, rw=0., nod=3)), (3.35, dict(lx=.150, ly=-.030, lz=.04, rw=1., nod=8, x=.02), 'io'), (3.6, dict(x=-.02, side=-3), 'io'), (4.2, dict(x=.02, side=3), 'io'), (4.8, dict(x=-.02, side=-3), 'io')], moods=[(0, 'EXP-006')]),
    B=dict(base=dict(z=.015), keys=[(0, dict(**L(.0, .010, .0, 'O.ha_f', s='relax'), **R(.0, .005, .0, 'O.el_n', s='relax', k=20), nod=-6, turn=-14, yaw=58, flare=0.)), *_nhip(.0, 3), *_xoay(1.42, 3.30, 8), (1.4, dict(yaw=58, rw=1., flare=0.)), (1.72, dict(rw=0., ra=20, rb=34, re=26, yaw=30, nod=-3), 'io'),
        (2.3, dict(yaw=-130, flare=1.), 'lin'), (2.9, dict(yaw=-290, flare=.9, rb=36), 'lin'), (3.2, dict(yaw=-302, flare=.2, rw=0., rb=20), 'out'), (3.6, dict(yaw=-302, rw=1., nod=-6, flare=0., x=-.02, side=3), 'io'), (4.2, dict(x=.02, side=-3), 'io'), (4.799, dict(yaw=-302, x=-.02, side=3), 'io'), (4.8, dict(yaw=58), 'hold')],
           moods=[(0, 'EXP-002'), (1.7, 'EXP-003'), (3.4, 'EXP-006')]),
    use='Ngày kỷ niệm, sân thượng, phòng khách; hợp nhạc valse MUS.', tags=('khiêu vũ', 'yêu'))
