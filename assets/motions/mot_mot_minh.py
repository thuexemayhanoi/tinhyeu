"""Động tác một người: vẫy, ngại, cười, giận, buồn, nhớ, nhắn tin, tặng quà."""
from assets.motions.kit import *
from engine.draw import INK, clamp, lerp, smooth

# ── vui, ngại ──
_vay = [(0, dict(**fk('l', 6), **fk('r', 4, 8, 18), turn=-26, yaw=58)),
        (.30, dict(**L(.075, .06, .16, k=30, s='open', q=-10), yaw=42, turn=-14, lean=-2, nod=-2, side=2), 'io')]
for i in range(5):
    _vay.append((.52 + i * .24, dict(lx=.150 if i % 2 == 0 else .070, ly=.150 if i % 2 == 0 else .185, lz=.205 if i % 2 == 0 else .165, lk=30, lq=16 if i % 2 == 0 else -22, tilt=-4 if i % 2 == 0 else -1,
                                      ry=.004 if i % 2 else -.004, side=3), 'io'))
mot('MOT-009', 'Vẫy tay chào', 2.4, _vay + [(1.80, dict(lx=.12, ly=.13, side=2), 'io'), (2.3, dict(**fk('l', 6), side=0, tilt=0, lean=0, nod=0, ry=0., yaw=58, turn=-24), 'soft'), (2.4, {})],
    use='Chào từ xa, tạm biệt ở ga.', tags=('chào',), cues=[(.35, 'SFX-005', .5)])

_gai = [(.45 + i * .17, dict(ry_=.022 if i % 2 else -.014, rx=-.012 if i % 2 else .008, tilt=9 if i % 2 else 6), 'io') for i in range(7)]
mot('MOT-010', 'Ngại ngùng gãi đầu', 3., [
    (0, dict(**fk('r', 6), **fk('l', 6))),
    (.55, dict(**{'or': 1.}, **R(-.015, .0, -.02, 'side_n', k=60, s='relax'), **L(-.055, -.215, .01, k=40, s='fist'), tilt=7, nod=8, bend=4, turn=-32, lh=.35, rh=.5, rs=.010), 'io'),
    *_gai, (1.75, dict(tilt=8, nod=10, Rp=0., rs=.012), 'io'), (2.0, dict(Rx=.060, Rp=26, side=2), 'io'), (2.25, dict(Rx=.045, Rz=-.055, Rp=30), 'io'), (2.5, dict(Rx=.065, Rz=-.040, Rp=26), 'io'),
    (3., dict(Rx=.05, Rp=24, nod=8, tilt=6))], back=1.7,
    use='Được khen, lỡ nói thích người ta; mũi chân di di dưới đất.', tags=('ngại',), moods=[(0, 'EXP-001'), (.25, 'EXP-005')])

mot('MOT-011', 'Che miệng cười', 2.6, [
    (0, dict(**fk('r', 6), **fk('l', 6))),
    (.34, dict(**R(.040, -.012, -.02, 'mouth', k=5, q=-10, s='flat'), **L(.085, -.135, -.045, k=0, s='relax'), bend=7, nod=8, tilt=6, lh=.5, rh=.6), 'out'),
    *[(.34 + .14 * i, dict(ry=-.006 if i % 2 else .003, bend=9 if i % 2 else 6, nod=9 if i % 2 else 5, lh=.7 if i % 2 else .4, rh=.8 if i % 2 else .5), 'io') for i in range(1, 9)],
    (1.8, dict(side=-5, tilt=-5, bend=3, nod=1, turn=-44, ry=0.), 'io'), (2.6, dict(side=-4, tilt=-4, bend=4, nod=2, turn=-42, lh=.4, rh=.5), 'soft')],
    use='Cười duyên khi bị trêu.', tags=('vui', 'ngại'), moods=[(0, 'EXP-002'), (.2, 'EXP-004')])

# ── dỗi, giận ──
_khoanh = dict(**R(.088, -.128, .020, k=16, s='fist'), **L(.040, -.088, -.112, k=22, s='relax'), ol=1.)
mot('MOT-012', 'Khoanh tay quay mặt đi', 3.6, [
    (0, dict(**fk('r', 6), **fk('l', 6))),
    (.20, dict(lean=4, nod=6, turn=-10), 'io'),
    (.55, dict(**_khoanh, lean=-4, bend=-4, nod=-12, turn=-96, twist=-14, tilt=-3, lh=.45, rh=.45, rs=-.012), 'back'),
    (1.0, dict(nod=-9, turn=-92, Rp=0.)),
    *[(1.2 + .3 * i, dict(Rp=-20 if i % 2 == 0 else 0), 'io') for i in range(4)],
    (2.3, dict(Rp=0., turn=-92, nod=-9)), (2.55, dict(turn=-58, nod=-5), 'io'), (2.9, dict(turn=-56, nod=-5)), (3.05, dict(turn=-98, nod=-14, lh=.7, rh=.7), 'out'), (3.6, dict(turn=-92, nod=-9, lh=.45, rh=.45), 'soft')],
    back=1.0, use='Dỗi: hất mặt đi, nhịp mũi chân, thỉnh thoảng liếc xem người kia có dỗ không.', tags=('dỗi', 'giận'), moods=[(0, 'EXP-017'), (.35, 'EXP-015')])

_dam = [(0, dict(**fk('r', 4), **fk('l', 4)))]
for i in range(3):
    t, q = .30 + i * .52, 'R' if i % 2 == 0 else 'L'
    o = 'L' if q == 'R' else 'R'
    _dam += [(t, {o + 'y': 0., q + 'y': .115, q + 'x': .075, q + 'p': -14, 'ry': .008, 'lh': 1.1, 'rh': 1.1, 'nod': -6, 'lean': -3, **fk('r', -16, 20, 22, s='fist'), **fk('l', -16, 20, 22, s='fist')}, 'out'),
             (t + .13, {o + 'y': 0., q + 'y': 0., q + 'x': .03, q + 'p': 0, 'ry': -.034, 'lh': .1, 'rh': .1, 'nod': 13, 'lean': 7, **fk('r', -4, 24, 6, s='fist'), **fk('l', -4, 24, 6, s='fist')}, 'in'),
             (t + .24, {'ry': -.010, 'nod': 6, 'lean': 3}, 'back')]
mot('MOT-013', 'Giậm chân bực bội', 2.4, _dam + [(2.0, dict(ry=0., lean=6, nod=8, lh=.8, rh=.8, bend=4), 'io'), (2.4, dict(lean=5, lh=.7, rh=.7))],
    use='Ấm ức vì bị trêu hoặc bị cho leo cây; hài.', tags=('giận', 'hài'), moods=[(0, 'EXP-016')], cues=[(.43, 'SFX-021', 1.), (.95, 'SFX-021', 1.), (1.47, 'SFX-021', 1.), (1.6, 'SFX-022', .8)])

# ── buồn ──
mot('MOT-014', 'Thở dài rũ vai', 3.2, [
    (0, dict(**fk('r', 5), **fk('l', 5))),
    (.75, dict(bend=-7, lean=-2, lh=1.2, rh=1.2, nod=-11, ry=.005, la=-3, ra=-3), 'io'),
    (1.0, dict(bend=-7, lh=1.25, rh=1.25)),
    (1.8, dict(bend=14, lean=4, lh=-1.1, rh=-1.1, nod=17, ry=-.022, Lk=16, Rk=16, turn=-32, **fk('l', 15, 4, 8, 4), **fk('r', 13, 4, 8, 4)), 'io'),
    (2.3, dict(bend=12, nod=15, la=12, ra=15), 'soft'), (3.2, dict(bend=13, nod=16, la=14, ra=12, side=1.5), 'soft')],
    use='Tin nhắn không hồi âm; hết giận mà chưa biết mở lời.', tags=('buồn',), moods=[(0, 'EXP-011'), (.9, 'EXP-019')])

mot('MOT-015', 'Ôm gối ngồi buồn', 4.4, [
    (0, dict(lean=4, bend=20, nod=9, turn=-34, tilt=0, side=0)),
    (1.5, dict(lean=6, bend=22, nod=13, tilt=3, side=1.5), 'soft'),
    (2.4, dict(lean=5, bend=21, nod=10), 'soft'),
    (3.2, dict(lean=2, bend=17, nod=-8, turn=-20, tilt=5, side=-1), 'soft'),
    (4.4, dict(lean=4, bend=20, nod=9, turn=-34, tilt=0, side=0), 'soft')], loop=True,
    base=dict(**FLOOR, **L(.055, -.075, -.045, 'knee_f', k=10, s='relax'), **R(.050, -.080, .035, 'knee_n', k=10, s='relax'), lh=.4, rh=.4),
    use='Ngồi bệt co gối ở góc phòng, sân thượng, bờ hồ.', tags=('buồn', 'nhớ', 'ngồi'), moods=[(0, 'EXP-011')])

mot('MOT-016', 'Lau nước mắt', 3.4, [
    (0, dict(**fk('r', 5), **fk('l', 5), nod=10, bend=6)),
    (.45, dict(**R(.03, .01, .0, 'eye_n', k=20, q=-20, s='fist'), **L(.095, -.140, -.050, s='fist'), nod=14, bend=9, lh=.5, rh=.7, tilt=-3), 'io'),
    (.80, dict(rx=.025, ry_=-.055, rz=-.015, tilt=2), 'io'), (1.05, dict(rx=.04, ry_=.012, rz=.0, tilt=-3), 'io'), (1.40, dict(rx=.025, ry_=-.060, rz=-.015, tilt=2), 'io'),
    (1.62, dict(bend=5, lh=1.0, rh=1.1, ry=.004), 'out'), (1.80, dict(bend=10, lh=.4, rh=.5, ry=0.), 'in'), (1.98, dict(bend=6, lh=.9, rh=1.0), 'out'), (2.15, dict(bend=9, lh=.4, rh=.5), 'in'),
    (2.6, dict(**R(.10, -.115, .0, s='relax'), nod=2, bend=4, tilt=0), 'io'), (3.4, dict(nod=4, bend=5, lh=.3, rh=.3), 'soft')],
    use='Khóc xong tự lau, nấc hai nhịp rồi lấy lại bình tĩnh.', tags=('buồn', 'khóc'), moods=[(0, 'EXP-013'), (2.3, 'EXP-014')], cues=[(.7, 'SFX-005', .4)])

# ── yêu xa ──
_phone = [(0, 60, 'n', 'PRP-004', dict(mode='typing', rot=10))]
_nhan = [(i * .16, dict(rq=14 if i % 2 else 2, lq=-6 if i % 2 else 8, ry_=-.092 + (.004 if i % 2 else 0)), 'io') for i in range(1, 13)]
mot('MOT-017', 'Đứng nhắn tin', 4.8, [
    (0, dict(nod=20, turn=-30, bend=7, tilt=2, rs=.01)), *_nhan,
    (2.2, dict(nod=20, turn=-30, bend=7)), (2.6, dict(nod=-9, turn=-14, bend=0, tilt=8, side=2, rq=6, lq=0), 'io'), (3.6, dict(nod=-11, turn=-10, tilt=9, side=2), 'soft'),
    (4.1, dict(nod=20, turn=-30, bend=7, tilt=2, side=0), 'io'), (4.8, dict(rq=0, lq=0, ry_=-.092))], loop=True,
    base=dict(**R(.140, -.092, .010, k=6, s='hold'), **L(.126, -.108, -.008, k=4, s='hold')), props=[(0, None, 'n', 'PRP-004', dict(mode='typing', rot=8))],
    use='Gõ tin nhắn, ngẩng lên mơ màng nghĩ câu trả lời rồi gõ tiếp.', tags=('yêu xa', 'nhắn tin'), moods=[(0, 'EXP-002')], cues=[(.1, 'SFX-010', .8)])

mot('MOT-018', 'Vừa đi vừa nghe điện thoại', 1., gait=dict(stride=.40, arm=14, elbow=16, bounce=.010, sway=.014, lean=1), speed=.27, turn=-34,
    over=[(0, {**R(.02, -.035, -.022, 'ear_n', k=45, q=0, s='hold'), 'tilt': 7, 'nod': 2, **L(.13, -.12, .06, k=10, s='open')}), (1., dict(ly=-.07, lx=.17, lq=-14, nod=-3, tilt=5), 'io'), (2., dict(ly=-.12, lx=.12, lq=8, nod=4, tilt=9), 'io'),
          (3., dict(ly=-.10, lx=.15, lq=0, nod=0, tilt=6), 'io'), (4., dict(ly=-.12, lx=.13, lq=0, nod=2, tilt=7), 'io')], over_dur=4., over_add=False,
    props=[(0, None, 'n', 'PRP-004', dict(mode='dark', rot=-6, glow=0.))], use='Gọi điện đêm khuya, đi qua đi lại trong phòng.', tags=('yêu xa', 'gọi điện'), moods=[(0, 'EXP-002')])

mot('MOT-019', 'Giơ máy gọi video', 4., [
    (0, dict(tilt=5, nod=-3, side=0)), (.9, dict(tilt=8, nod=-5, side=2), 'soft'),
    *[(1.2 + .2 * i, dict(rz=-.300 if i % 2 else -.225, rq=18 if i % 2 else -16), 'io') for i in range(7)],
    (2.8, dict(tilt=-4, nod=0, side=-2, rz=-.26, rq=0, ly=.100), 'soft'), (4., dict(tilt=5, nod=-3, side=0, ly=.090), 'soft')], loop=True,
    base=dict(yaw=50, turn=-6, **L(.262, .090, .030, k=8, q=-20, s='hold'), **R(.02, .075, -.26, k=55, s='open'), rs=.008),
    props=[(0, None, 'f', 'PRP-004', dict(mode='call', s=1.12, rot=4))], use='Gọi video, vẫy vào màn hình; cặp với CAM-012 chia đôi khung hình.', tags=('yêu xa', 'video'), moods=[(0, 'EXP-003')])

mot('MOT-020', 'Ngước nhìn trời', 5., [
    (0, dict(**fk('r', -14, 8, 12, 30), **fk('l', -14, 8, 12, 30), nod=0)),
    (.9, dict(nod=-22, bend=-6, lean=-2, turn=-26, tilt=4, **R(-.070, -.215, .010, k=40, s='relax'), **L(-.072, -.222, -.012, k=40, s='relax')), 'soft'),
    (2.0, dict(nod=-24, tilt=7, Lp=0., Rp=0., ry=0.), 'soft'), (2.6, dict(ry=.024, Lp=22, Rp=22, nod=-26), 'io'), (3.3, dict(ry=.022, Lp=21, Rp=21), 'soft'), (3.9, dict(ry=0., Lp=0., Rp=0., nod=-22, tilt=3), 'io'), (5., dict(nod=-22, tilt=4), 'soft')], back=.9,
    use='Nhớ người ở xa, ngắm sao, ngắm pháo hoa.', tags=('nhớ', 'đêm'), moods=[(0, 'EXP-024')])


def _nhay(t, h):
    up = dict(**R(.0, .190, -.195, k=35, s='fist'), **L(.05, .190, .195, k=35, s='fist'))
    up['rw'] = up['lw'] = (1., 'io')
    return [(t, dict(ry=-.058, lean=8, nod=10, bend=8, Lk=14, Rk=14, **fk('r', -20, 14, 40, s='fist'), **fk('l', -20, 14, 40, s='fist')), 'io'),
            (t + .13, dict(ry=.0, hop=.02, lean=-3, nod=-10, bend=-5, Lp=30, Rp=30), 'in'),
            (t + .30, dict(**up, hop=h, Ly=.050, Lx=-.09, Ry=.030, Rx=.04, Lp=40, Rp=26, nod=-14), 'out'),
            (t + .45, dict(**up, hop=.02, Ly=.0, Lx=-.02, Ry=0., Rx=.02, Lp=10, Rp=10, nod=-4), 'in'),
            (t + .60, dict(rw=1., lw=1., rx=(.05, 'io'), ry_=(.13, 'io'), rz=(-.215, 'io'), lx=(.06, 'io'), ly=(.13, 'io'), lz=(.215, 'io'), hop=0., ry=-.044, lean=5, nod=9, bend=6, Lp=0., Rp=0.), 'out')]


mot('MOT-021', 'Nhảy cẫng lên mừng', 2.4, [(0, dict(**fk('r', 5), **fk('l', 5))), *_nhay(.22, .115), *_nhay(1.06, .135),
                                          (2.0, dict(ry=0., lean=-2, nod=-5, bend=-3, **R(.07, .02, -.105, k=20, s='fist'), **L(.09, .02, .100, k=20, s='fist')), 'back'), (2.4, dict(nod=-4), 'soft')],
    use='Người ấy đồng ý hẹn, được tha lỗi, vé máy bay đã đặt.', tags=('vui', 'hài'), moods=[(0, 'EXP-003')], cues=[(.38, 'SFX-028', .9), (.78, 'SFX-004', .7), (1.22, 'SFX-028', .9), (1.62, 'SFX-004', .7)])

mot('MOT-022', 'Giấu quà sau lưng rồi chìa ra', 3.6, [
    (0, dict(**L(-.095, -.190, .020, k=30, q=0, s='hold'), **fk('r', 4), ol=-1, nod=2, tilt=6)),
    (.6, dict(side=3, tilt=9, rs=.012, turn=-34), 'soft'), (1.2, dict(side=-3, tilt=3, rs=-.012, turn=-20), 'soft'),
    (1.55, dict(bend=-4, nod=-6, lh=.5, rh=.4, side=0, lx=-.10, ly=-.17), 'io'),
    (1.80, dict(lx=.05, ly=-.17, lz=.17, ol=-1), 'in'), (1.81, dict(ol=1.)),
    (2.05, dict(**L(.235, -.060, .010, k=5, s='hold'), **R(.170, -.105, .020, k=5, s='relax'), bend=9, lean=6, nod=5, tilt=4, lh=.3, rh=.3, turn=-22), 'back'),
    (3.0, dict(ry=-.010, nod=7, tilt=6, bend=10), 'soft'), (3.6, dict(nod=6, tilt=5), 'soft')],
    props=[(0, None, 'f', 'PRP-001', dict(rot=8, s=.92, bloom=1.))], use='Tặng quà: đổi đạo cụ bằng tùy chọn prop (PRP-001, 002, 006, 010, 013).', tags=('tặng quà', 'bất ngờ'), moods=[(0, 'EXP-021'), (1.9, 'EXP-005')], cues=[(1.8, 'SFX-005', .7), (2.0, 'SFX-024', .8)])


def pen(g, t, L_, held=False, **_):
    g.line([(-6, 12), (20, -40)], 11, INK)
    g.line([(-6, 12), (20, -40)], 5.5, '#ef5d78')
    g.line([(-11, 22), (-6, 12)], 4.5, INK)


mot('MOT-023', 'Ngồi viết thư', 4., [
    (0, dict(nod=22, bend=20, tilt=0)), *[(.12 + .16 * i, dict(rx=.205 + .0045 * i, ry_=-.066 + (.006 if i % 2 else -.004), rq=6 if i % 2 else -6), 'io') for i in range(12)],
    (2.2, dict(rx=.200, ry_=-.045, nod=20, bend=19), 'io'), (2.6, dict(nod=-6, turn=-14, tilt=9, bend=10, rx=.14, ry_=.02, rk=10), 'io'),
    (3.3, dict(nod=-8, tilt=10), 'soft'), (3.8, dict(nod=22, bend=20, tilt=0, turn=-24, rx=.20, ry_=-.064), 'io'), (4., dict(rx=.205))], loop=True,
    base=dict(**SIT, lean=6, ol=1., **R(.205, -.066, -.035, k=30, s='hold'), **L(.215, -.060, .030, k=30, s='flat')), props=[(0, None, 'n', pen, {})],
    use='Viết thư tay ở bàn (PRP-020 hoặc bàn học); dừng bút nghĩ ngợi.', tags=('yêu xa', 'thư', 'ngồi'), moods=[(0, 'EXP-002')], cues=[(.1, 'SFX-014', .8)])

mot('MOT-024', 'Nhấp ngụm cà phê', 4., [
    (0, dict(**R(.165, -.115, .000, k=5, s='hold'), **L(.150, -.125, .030, k=5, s='flat'), nod=5, bend=3)),
    (.7, dict(rx=.120, ry_=-.010, rz=.01, lx=.115, ly=-.030, lz=.02, nod=8, bend=6), 'io'), (1.1, dict(nod=10, bend=7, lh=.3, rh=.3)),
    (1.5, dict(rx=.118, ry_=.052, rz=.005, lx=.115, ly=.010, nod=-4, bend=1, rq=-14), 'io'), (2.1, dict(rx=.114, ry_=.066, nod=-10, rq=-24), 'soft'),
    (2.6, dict(rx=.150, ry_=-.080, rq=0, lx=.145, ly=-.095, nod=2, bend=2, lh=0., rh=0.), 'io'), (3.1, dict(bend=-4, nod=-6, lh=.6, rh=.6, tilt=5), 'io'), (4., dict(rx=.165, ry_=-.115, rz=0., lx=.150, ly=-.125, lz=.03, bend=3, nod=5, tilt=0, lh=0., rh=0.), 'soft')], loop=True,
    props=[(0, None, 'n', 'PRP-007', dict(s=.92))], use='Thổi, nhấp một ngụm rồi khoan khoái; dùng khi đứng, thêm base SIT để ngồi.', tags=('quán',), moods=[(0, 'EXP-001')], cues=[(1.6, 'SFX-018', .8), (2.7, 'SFX-017', .3)])

mot('MOT-025', 'Bung ô', 2.4, [
    (0, dict(**R(.125, -.150, .0, k=5, q=0, s='hold'), **L(.135, -.080, -.02, k=5, s='hold'), nod=10, bend=5)),
    (.40, dict(ry_=-.170, ly=-.115, bend=8, nod=12), 'io'), (.62, dict(ly=.09, lx=.145, ry_=-.110, bend=-2, nod=-12), 'in'),
    (.95, dict(rx=.115, ry_=-.045, rz=-.02, lh=.4, rh=.6, **fk('l', 10, 8, 26)), 'back'), (1.5, dict(nod=-16, tilt=6), 'soft'), (2.4, dict(nod=0, bend=0, tilt=3, rh=.3, lh=0.), 'soft')],
    props=[(0, None, 'n', 'PRP-003', dict(open=lambda u: smooth((u - .52) / .26) + .06 * math.sin(clamp((u - .78) / .4) * math.pi * 2) * (u > .78), rot=4, s=.94))],
    use='Trời đổ mưa, bật ô đón người yêu.', tags=('mưa',), moods=[(0, 'EXP-001')], cues=[(.55, 'SFX-016', 1.)])

mot('MOT-026', 'Nhón chân gọi với theo', 2.8, [
    (0, dict(**fk('r', 6), **fk('l', 6))),
    (.30, dict(ry=-.022, lean=4, nod=6, **fk('l', 4, 10, 40)), 'io'),
    (.76, dict(yaw=42, turn=-10, ry=.024, Lp=24, Rp=20, Rx=-.050, Lx=.060, lean=6, nod=-10, **L(.155, .165, .150, k=15, s='open', q=-10), **R(.055, -.016, -.055, 'mouth', k=35, s='flat', q=-30)), 'io'),
    (.92, dict(lx=.205, ly=.175, lq=16, nod=-7), 'io'), (1.10, dict(lx=.165, ly=.205, lq=-14, nod=-12), 'io'), (1.35, dict(lx=.205, ly=.175, lq=16, nod=-7), 'io'), (1.60, dict(lx=.165, ly=.205, lq=-14, nod=-12), 'io'),
    (2.1, dict(ry=0., Lp=0., Rp=0., lx=.16, ly=.06, lean=3, nod=0), 'io'), (2.8, dict(yaw=58, turn=-24, **fk('l', 14, 7, 20), **R(.09, -.10, -.02, s='relax'), lean=0), 'soft')],
    use='Gọi người yêu giữa đám đông, đuổi theo chuyến xe.', tags=('gọi',), moods=[(0, 'EXP-007'), (.5, 'EXP-003')])

mot('MOT-027', 'Gục xuống bàn ngủ quên', 4., [
    (0, dict(bend=41, ry=0., tilt=43, lh=0., rh=0.)), (1.8, dict(bend=36, ry=.006, tilt=39, lh=.35, rh=.35), 'soft'), (4., dict(bend=41, ry=0., tilt=43, lh=0., rh=0.), 'soft')], loop=True,
    base=dict(**SIT, lean=24, turn=-66, nod=-30, ol=1., **R(.150, -.045, .030, k=66, s='relax'), **L(.215, -.060, .055, k=66, s='relax')),
    use='Chờ tin nhắn đến ngủ quên trên bàn; ghép với PRP-012 để người kia khoác áo cho.', tags=('mệt', 'chờ', 'ngồi'), moods=[(0, 'EXP-020')])
