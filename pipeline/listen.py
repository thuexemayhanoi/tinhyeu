"""Máy nghe độc lập: mô hình CLAP (laion/clap-htsat-unfused, Apache-2.0) nghe file ogg thật rồi chọn mô tả khớp nhất.

Chạy bằng môi trường có torch + transformers (docs/ARCHITECTURE.md): `python pipeline/listen.py SFX MUS [ID ...]`.
Chỉ dùng để kiểm; engine không cần mô hình này. Đây không thay cho tai người.
"""
import hashlib
import json
import subprocess
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
# ngưỡng chọn trước khi đo: hạng ≤ 5 trong các bản khác cảm xúc, chất lượng ≥ 6,5, dễ nghe ≥ 6
MODEL = 'laion/clap-htsat-unfused'
# tiếng cùng một loại vật chỉ khác bề mặt hay cách dùng: chọn nhầm trong họ không tính là sai loại
HO = [('SFX-001', 'SFX-002', 'SFX-003', 'SFX-004', 'SFX-021'), ('SFX-005', 'SFX-006'), ('SFX-013', 'SFX-014', 'SFX-015'), ('SFX-009', 'SFX-011'),
      ('SFX-017', 'SFX-019'), ('SFX-023', 'SFX-025'), ('SFX-036', 'SFX-040')]


def pcm(path, fill=True):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(path), '-f', 'f32le', '-ac', '1', '-ar', '48000', '-'], capture_output=True, check=True)
    x = np.frombuffer(r.stdout, np.float32)
    return np.tile(x, max(1, -(-480000 // len(x))))[:480000] if fill and len(x) < 480000 else x


def judge(mine, res):
    """Audiobox-Aesthetics (Meta, trọng số CC BY 4.0) chấm chất lượng thu (PQ) và độ dễ nghe (CE), thang 1–10."""
    if not mine:
        return
    import torch
    from audiobox_aesthetics.infer import initialize_predictor
    model = initialize_predictor()
    for a in range(0, len(mine), 4):
        batch = [dict(path=torch.from_numpy(pcm(ROOT / f'previews/{i}.ogg', False)[None].copy()), sample_rate=48000) for i in mine[a:a + 4]]
        for i, r in zip(mine[a:a + 4], model.forward(batch)):
            res[i].update(chat_luong=round(r['PQ'], 2), de_nghe=round(r['CE'], 2))
            print(i, 'chất lượng', res[i]['chat_luong'], 'dễ nghe', res[i]['de_nghe'])


def main(want):
    import torch
    from transformers import ClapModel, ClapProcessor
    torch.set_num_threads(4)
    meta = {p.stem: json.loads(p.read_text('utf-8')) for p in (ROOT / 'metadata').glob('*.json')}
    out = ROOT / 'qa/listen.json'
    res = json.loads(out.read_text('utf-8')) if out.exists() else {}
    model, proc = ClapModel.from_pretrained(MODEL).eval(), ClapProcessor.from_pretrained(MODEL)

    def vec(o):
        return torch.nn.functional.normalize(o if torch.is_tensor(o) else o.pooler_output, dim=-1)
    for kind in ('SFX', 'MUS'):
        mine = sorted(i for i in meta if i.startswith(kind) and (kind in want or i in want))
        if not mine:
            continue
        labels = {}
        for i in sorted(meta):
            if i.startswith(kind):
                labels.setdefault(meta[i]['hear'], []).append(i)
        L = list(labels)
        every = sorted(i for i in meta if i.startswith(kind) and (ROOT / f'previews/{i}.ogg').exists())
        with torch.no_grad():
            T = vec(model.get_text_features(**proc(text=['the sound of ' + s if kind == 'SFX' else s for s in L], return_tensors='pt', padding=True)))
            A = {}
            for i in every:
                x = pcm(ROOT / f'previews/{i}.ogg')
                cuts = [x[a:a + 480000] for a in range(0, max(1, len(x) - 240000), 480000)]
                cuts = [np.pad(c, (0, 480000 - len(c))) for c in cuts]
                A[i] = vec(model.get_audio_features(**proc(audio=cuts, sampling_rate=48000, return_tensors='pt'))).mean(0)
        # Vài mô tả ("pop", "whoosh") gần với mọi tiếng; trừ nửa độ gần trung bình của từng mô tả (kiểu CSLS) để hạng không bị chúng chiếm chỗ.
        S = torch.stack([T @ A[i] for i in every]).numpy()
        hub = .5 * S.mean(0)
        for i in mine:
            s = S[every.index(i)] - hub
            me = L.index(meta[i]['hear'])
            kin = next((g for g in HO if i in g), ()) if kind == 'SFX' else [j for j in meta if meta[j].get('mood') == meta[i]['mood']]
            rival = [j for j, t in enumerate(L) if j != me and not set(labels[t]) & set(kin)]
            order = np.argsort(-s)
            res[i] = dict(ogg=hashlib.sha256((ROOT / f'previews/{i}.ogg').read_bytes()).hexdigest()[:16], hang=int((s[rival] > s[me]).sum()) + 1, tren=len(rival) + 1,
                          khop=round(float(s[me] + hub[me]), 3), nghe_ra=[f'{L[j]} ({s[j] + hub[j]:.2f})' for j in order[:3]], mo_hinh=MODEL)
            print(i, 'hạng', res[i]['hang'], '/', len(rival) + 1, res[i]['khop'], '|', meta[i]['name'], '→', ' · '.join(res[i]['nghe_ra']))
    judge([i for i in res if i.startswith(('MUS', 'VOX')) and (i[:3] in want or i in want)], res)
    out.write_text(json.dumps({k: res[k] for k in sorted(res)}, ensure_ascii=False, indent=1) + '\n', 'utf-8')


if __name__ == '__main__':
    main(sys.argv[1:] or ['SFX', 'MUS'])
