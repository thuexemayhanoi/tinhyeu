"""Kiểm thử nhanh, chạy được khi chưa cài model giọng. `python -m pytest -q`; bài cần giọng tự bỏ qua nếu thiếu."""
import copy
import json
import os
import signal
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
import pytest

from engine import film, render, rig
from engine.audio import dsp, lipsync, mix, music, sound, voice
from engine.registry import GROUPS, ROOT, fingerprint, get, ids
from engine.stage import Role, Scene

ALL = ids()


# ── sổ tài sản ──
def test_du_198_ma_lien_tuc():
    assert len(ALL) == 198
    for k, (_, n) in GROUPS.items():
        assert ids(k) == [f'{k}-{i:03d}' for i in range(1, n + 1)]


def test_moi_tai_san_co_nguon_giay_phep_metadata_preview():
    for i in ALL:
        a = get(i)
        assert a.path.stat().st_size > 400 and a.license and a.origin and a.name and a.use, i
        m = json.loads((ROOT / f'metadata/{i}.json').read_text('utf-8'))
        assert m['id'] == i and m['source'] == a.source, i
        assert (ROOT / f'previews/{i}.jpg').stat().st_size > 3000, i
    for k in GROUPS:                                    # nhân vật và giọng của họ được trùng tên, cùng nhóm thì không
        names = [get(i).name for i in ids(k)]
        assert len(set(names)) == len(names), k


def test_khoa_phien_ban_doi_khi_nguon_doi():
    assert fingerprint('MOT-001') != fingerprint('MOT-002')
    assert fingerprint('MUS-001') == fingerprint('MUS-001')


# ── xương và chuyển động ──
def test_dung_thang_dau_tren_hong_tren_chan():
    S = rig.solve(get('CHR-001').body['build'], {}, 540, 1500, 850)
    assert abs(S.at('an_l')[1] - S.at('an_r')[1]) < 6 and S.at('head')[1] < S.at('pelvis')[1] < S.at('an_l')[1]


def test_chan_tru_khong_truot():
    sc = Scene('BG-001', 2., {'A': Role('CHR-001', 200, 1, moves=[(0, 'MOT-002')])}).bake()
    foot = {q: np.array([[*F.S['A'].at('an_' + q), F.S['A'].p[q.upper() + 'y']] for F in sc.frames]) for q in 'lr'}
    for q in 'lr':
        d = foot[q]
        still = (d[1:, 2] < .002) & (d[:-1, 2] < .002)
        assert still.sum() > 8 and np.percentile(np.abs(np.diff(d[:, 0]))[still], 90) < 4
    assert len(sc.steps('A')) >= 2


def test_moi_dong_tac_ra_so_huu_han():
    for i in ids('MOT'):
        b = get(i).body
        r = {'A': Role('CHR-001', 380, 1, moves=[(0, i)]), 'B': Role('CHR-002', 700, -1, moves=[(0, i if b.get('pair') else 'MOT-001')])}
        sc = Scene('BG-001', .5, r).bake()
        assert all(np.isfinite(F.S[k].at(j)).all() for F in sc.frames for k in 'AB' for j in ('head', 'an_l', 'an_r', 'ha_l', 'ha_r')), i


def test_khung_hinh_giong_het_khi_dung_lai():
    mk = lambda: render.frame(Scene('BG-005', 1., {'B': Role('CHR-002', 540, 1, moves=[(0, 'MOT-011')])}, cams=[(0, 'CAM-003')]).bake(), 12, .25).makeImageSnapshot().toarray()
    assert np.array_equal(mk(), mk())


# ── tiếng ──
def test_am_nen_lap_lien():
    x = sound.loop('SFX-037')
    jump = np.abs(x[0] - x[-1]).max()
    assert jump < 6 * np.percentile(np.abs(np.diff(x[:, 0])), 99) + 1e-3


@pytest.mark.parametrize('d', [12., 21.5])
def test_nhac_vua_khit_va_stem_cong_khop(d):
    y, st, _, closed = music.perform(get('MUS-004').body(), d)
    assert len(y) == round(d * dsp.SR) and closed
    assert np.abs(sum(st.values()) - y).max() < 1e-4


def test_nhac_lui_duoi_loi(tmp_path):
    import soundfile as sf
    t = np.arange(int(1.5 * dsp.SR)) / dsp.SR
    x = np.sin(2 * np.pi * 180 * t) * (.5 + .5 * np.sin(2 * np.pi * 4 * t)) * .2
    sf.write(tmp_path / 'a.wav', x, dsp.SR)
    y, st, r = mix.build(8., says=[(3., tmp_path / 'a.wav', 0, 'phòng', 0)], music=[(0, 8., 'MUS-004', 0)], beds=[(0, 8., 'SFX-035', 0)], sfx=[(1., 'SFX-024', 0, 0, 0)])
    assert -15.7 <= r['lufs'] <= -14.3 and r['true_peak'] <= -1.5
    assert min(r['thoai_hon_nhac_db']) >= mix.GAP - 1.5
    assert mix.part(st['nhạc'], 1., 2.4) - mix.part(st['nhạc'], 3.2, 4.3) > 3      # to khi im lời, nhỏ khi có lời


def test_khau_hinh():
    assert [s for s, _ in lipsync.shapes('mẹ')][0] == 'M'
    assert lipsync.words('Anh nhớ em.')[-1][1]


def test_cer():
    assert voice.cer('Anh nhớ em.', 'anh nhớ em') == 0 and voice.cer('Anh nhớ em', 'Anh ghét em') > .2


# ── phim ──
def test_moc_gio_bam_loi():
    m = {'L1': 1., 'E1': 2.5}
    assert film.when('E1+.4', m) == 2.9 and film.when('L1-.2', m) == .8 and film.when(3, m) == 3
    with pytest.raises(ValueError):
        film.when('L9', m)


PHIM = {'id': 'KT', 'label': False, 'music': [{'id': 'MUS-004'}], 'shots': [
    {'bg': 'BG-001', 'dur': 1.2, 'roles': {'A': {'chr': 'CHR-001', 'x': 300, 'moves': [[0, 'MOT-002']]}}, 'cams': [[0, 'CAM-004']]},
    {'bg': 'BG-002', 'dur': 1.0, 'roles': {'B': {'chr': 'CHR-002', 'x': 540, 'moves': [[0, 'MOT-021']]}}, 'cams': [[0, 'CAM-002']]}]}


def test_phim_khong_loi_dung_tron_va_dung_lai_canh_da_xong(tmp_path):
    r = film.make(PHIM, tmp_path, scale=.25, say=lambda *_: None)
    assert r['so_khung'] == r['so_khung_can'] == 66 and r['khung'] == [270, 480] and r['fps'] == '30/1'
    assert -16 <= r['lufs_mp4'] <= -14 and r['true_peak_mp4'] <= -1 and r['canh_dung_lai'] == 0
    s = copy.deepcopy(PHIM)
    s['shots'][1]['bg'] = 'BG-015'                                  # đổi một cảnh thì chỉ cảnh ấy dựng lại
    assert film.make(s, tmp_path, scale=.25, say=lambda *_: None)['canh_dung_lai'] == 1


def test_ngat_giua_chung_chay_tiep(tmp_path):
    """Giết tiến trình dựng khi đã xong vài đoạn, chạy lại phải dùng tiếp các đoạn đó và ra đủ khung."""
    code = f"""import sys; sys.path.insert(0, {str(ROOT)!r})
from engine import render
from engine.stage import Scene, Role
sc = Scene('BG-001', 4., {{'A': Role('CHR-001', 300, 1, moves=[(0, 'MOT-002')])}})
print(render.video(sc, {str(tmp_path / 'a.mp4')!r}, scale=.5, jobs=1, seg=.5, key='k')['reused'], sc.n)"""
    p = subprocess.Popen([sys.executable, '-c', code], cwd=ROOT, start_new_session=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    seg = tmp_path / 'a.seg'
    end = time.time() + 40
    while time.time() < end and len([f for f in seg.glob('*.mp4') if '.part' not in f.name]) < 2:
        time.sleep(.05)
    os.killpg(p.pid, signal.SIGKILL)
    p.wait()
    done = len([f for f in seg.glob('*.mp4') if '.part' not in f.name])
    assert done >= 2 and not (tmp_path / 'a.mp4').exists()
    out = subprocess.run([sys.executable, '-c', code], cwd=ROOT, capture_output=True, text=True, check=True).stdout.split()
    assert int(out[-2]) >= 2 and film.ffprobe(tmp_path / 'a.mp4')['video']['nb_read_frames'] == out[-1]


@pytest.mark.skipif(not (voice.HOME / 'venv/bin/python').exists(), reason='chưa cài VieNeu-TTS')
def test_doc_thoai_va_khop_mieng():
    wav, m = voice.say('VOX-001', 'Em ăn sáng chưa, anh mua bánh mì cho em này.', 'thường')
    assert m['cer'] <= .15 and not m['issues']
    q = lipsync.score(lipsync.track(wav, m['text']), wav)
    assert q['closed_in_silence'] > .9 and q['corr_open_energy'] > .4


def test_matrix_chi_dung_ma_co_that():
    import csv
    import re
    rows = list(csv.DictReader(open(ROOT / 'matrix/MASTER_MATRIX.csv', encoding='utf-8-sig')))
    assert len(rows) == 10 and len({r['tieu_de'] for r in rows}) == 10
    used = {i for r in rows for v in r.values() for i in re.findall(r'\b(?:%s)-\d{3}\b' % '|'.join(GROUPS), v or '')}
    assert used <= set(ALL)
    for r in rows:                                      # chưa dựng thì không được ghi có MP4; đã ghi thì file phải có thật
        assert (ROOT / r['mp4']).stat().st_size > 1e6 if r['mp4'] else r['trang_thai'] == 'CHỜ LỆNH SẢN XUẤT', r['id']


def test_san_khau_three_js():
    """Trang WebGL dựng đúng khung cần, hai lần ra như nhau, và thật sự có chiều sâu: máy lượn thì nền trượt khác nhân vật."""
    from engine.stage import Role, Scene
    from engine.stage3d import View

    def shot(yaw):
        sc = Scene('BG-006', 1., {'A': Role('CHR-001', x=540, moves=[(0, 'MOT-001')])}, cams=[(0, 'CAM-001')], three=dict(orbit=[yaw, yaw], motes=None))
        sc.bake()
        with View(sc, 216, 384) as v:
            return [px[..., :3].astype(int) for _, px in v.frames(10, 12)]
    a, b, c = shot(0.), shot(0.), shot(6.)
    assert len(a) == 2 and a[0].shape == (384, 216, 3) and a[0].std() > 20
    assert np.abs(a[0] - b[0]).max() <= 2
    assert np.abs(a[0] - c[0]).mean() > 3


def test_chu_trong_khung_chat():
    from engine.film import typed
    st = [(0, 'Anh thích em'), (2, 'Em ngủ chưa?')]
    assert typed(st, .1).startswith('An') and typed(st, 1.9) == 'Anh thích em' and typed(st, 4) == 'Em ngủ chưa?'
    assert len(typed(st, 2.15)) < 12
