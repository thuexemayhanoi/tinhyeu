"""Tiến trình phụ chạy trong venv VieNeu: nạp model một lần, nhận việc qua stdin (mỗi dòng một JSON).

Việc:   {"op":"tts","text","voice","seed","temperature","out"}  -> wav float 48 kHz
        {"op":"spk","wav"} -> {"emb"} vector đặc trưng người nói, để chứng minh các giọng khác nhau
        {"op":"asr","wav","text"}  -> {"heard","norm","heard_norm","words":[[t0,t1,"chữ"]]}
Trả lời: một dòng JSON trên stdout. Chuyển từ stickman-studio (cùng chủ). Không gọi mạng, không nhân bản giọng, chỉ giọng v3 Turbo có sẵn.
"""
import json
import os
import sys
from pathlib import Path

out = os.fdopen(os.dup(1), 'w', encoding='utf-8')
os.dup2(2, 1)                       # thư viện C in linh tinh ra stderr, stdout chỉ còn JSON
os.environ['HF_HUB_OFFLINE'] = '1'
os.environ['HF_HUB_DISABLE_TELEMETRY'] = '1'

import numpy as np                  # noqa: E402
import soundfile as sf              # noqa: E402

HOME = Path(os.environ.get('VIENEU_TTS_HOME', Path.home() / '.vieneu-tts'))
SR = 48000
THREADS = int(os.environ.get('TY_AUDIO_THREADS', '2'))
# Giọng v2 giấy phép CC BY-NC: cấm.
BANNED = {'Binh', 'Tuyen', 'Vinh', 'Doan', 'Ly', 'Ngoc'}


class Voice:
    def __init__(self, precision):
        pins = json.loads((HOME / 'models/manifest.json').read_text('utf-8'))['pins']
        vdir = Path(pins['vieneu-v3-turbo']['dir'])
        cdir = pins['moss-codec-nano-onnx']['dir']
        sub = {'int8': 'onnx_int8', 'fp32': 'onnx_update'}[precision]
        import vieneu._v3_turbo_engine.onnx_runtime_lite as orl
        orig = orl.OnnxV3LiteEngine.__init__

        def init(self_, *a, **kw):
            kw.setdefault('codec_dir', str(cdir))
            return orig(self_, *a, **kw)
        orl.OnnxV3LiteEngine.__init__ = init
        from vieneu import Vieneu
        self.tts = Vieneu(mode='v3turbo', backend='onnx', backbone_repo=str(vdir),
                          onnx_dir=str(vdir / sub), threads=THREADS)
        self.names = {name for _, name in self.tts.list_preset_voices()} - BANNED

    def say(self, job):
        if job['voice'] not in self.names:
            raise ValueError(f"không có giọng v3 {job['voice']}")
        np.random.seed(job['seed'] % 2 ** 32)
        wav = self.tts.infer(job['text'], voice=job['voice'], apply_watermark=False,
                             temperature=job.get('temperature', 0.8))
        sf.write(job['out'], np.asarray(wav, np.float32), SR, subtype='FLOAT')
        return {'dur': len(wav) / SR}

    def embed(self, job):
        x, _ = sf.read(job['wav'], dtype='float32')
        e = np.asarray(self.tts.engine._ensure_speaker_encoder().embed(x, SR), np.float64).ravel()
        return {'emb': (e / (np.linalg.norm(e) + 1e-9)).round(5).tolist()}


def normalise(text):
    from vieneu_utils.phonemize_text import normalize_to_chunks_v3_with_gaps
    chunks, _ = normalize_to_chunks_v3_with_gaps(text, max_chars=256)
    return ' '.join(chunks)


class Ear:
    """whisper: nghe lại để tính sai lệch, và căn chữ vào thời gian."""

    def __init__(self):
        from faster_whisper import WhisperModel
        from faster_whisper.tokenizer import Tokenizer
        folder = next(HOME.glob('models/whisper-*'))
        self.m = WhisperModel(str(folder), device='cpu', compute_type='int8', cpu_threads=THREADS)
        self.tok = Tokenizer(self.m.hf_tokenizer, True, task='transcribe', language='vi')

    def hear(self, job):
        import soxr
        x, sr = sf.read(job['wav'], dtype='float32')
        x = x.mean(axis=1) if x.ndim > 1 else x
        x = soxr.resample(x, sr, 16000)
        lead = 0.3
        x = np.concatenate([np.zeros(int(lead * 16000), np.float32), x, np.zeros(8000, np.float32)])
        segs, _ = self.m.transcribe(x, language='vi', beam_size=1, vad_filter=False,
                                    condition_on_previous_text=False)
        heard = ' '.join(s.text.strip() for s in segs)
        norm = normalise(job['text'])
        words = []
        if job.get('align', True) and len(x) < 29.5 * 16000:
            feats = self.m.feature_extractor(x)
            frames = feats.shape[-1]
            from faster_whisper.audio import pad_or_trim
            enc = self.m.encode(pad_or_trim(feats))
            tokens = [t for t in self.tok.encode(' ' + norm) if t < self.tok.eot]
            al = self.m.find_alignment(self.tok, [tokens], enc, min(frames, 3000))[0]
            words = [[round(w['start'] - lead, 3), round(w['end'] - lead, 3), w['word'].strip()] for w in al]
        return {'heard': heard, 'norm': norm, 'heard_norm': normalise(heard) if heard else '', 'words': words}


def main():
    voice = ear = None
    precision = sys.argv[1] if len(sys.argv) > 1 else 'int8'
    for line in sys.stdin:
        job = json.loads(line)
        try:
            if job['op'] in ('tts', 'spk'):
                voice = voice or Voice(precision)
                res = voice.say(job) if job['op'] == 'tts' else voice.embed(job)
            else:
                ear = ear or Ear()
                res = ear.hear(job)
            res['ok'] = True
        except Exception as e:                      # báo lại cho bên gọi, tiến trình sống tiếp
            res = {'ok': False, 'error': f'{type(e).__name__}: {e}'}
        out.write(json.dumps(res, ensure_ascii=False) + '\n')
        out.flush()


main()
