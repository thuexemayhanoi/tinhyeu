# Kiến trúc

Python + vector 2D (skia, CPU) + FFmpeg. Không GPU, không API trả phí, không mạng khi dựng.

```
scenes/*.json ──► engine/film.py ──► MP4 + SRT + JPG bìa + report.json
                    │  hình: stage.py (Scene) ─► render.py (nhiều tiến trình, checkpoint)
                    │  tiếng: audio/voice, music, sound ─► audio/mix.py
assets/<nhóm>/*.py ─► engine/registry.py  get('MOT-030')
pipeline/cli.py ─► previews.py (preview thật) ─► qa.py (đo máy) ─► ledger.py (CSV, PROGRESS)
```

## Tài sản

Mỗi tài sản là một mục trong file nguồn ở `assets/<nhóm>/`, đăng ký qua `asset(...)` với ID, tên, công dụng, giấy phép, nguồn gốc. `get(ID).body` là thứ engine dùng thật: hàm vẽ, bảng keyframe, công thức tổng hợp, bản nhạc hoặc hồ sơ giọng. `metadata/ID.json` là bản trích để tra cứu, kèm SHA-256 của file nguồn. `fingerprint(ID)` = nguồn + engine liên quan, làm khóa cho cache và QA.

## Hình

| File | Việc |
|---|---|
| `engine/rig.py` | Xương 2.5D: khung thân (trước, trái, lên) xoay theo `yaw`; IK hai khúc cho tay chân, tay với đích là khớp của người kia hoặc đạo cụ; giữ chân; tránh xuyên người |
| `engine/anim.py` | Keyframe, easing, trễ dây chuyền (đầu, vai, hông, tay không tới cùng lúc), lò xo tóc và phụ kiện, chớp mắt, nhịp thở, dáng đi |
| `engine/face.py`, `body.py` | Mắt, mày, miệng, má độc lập; dáng riêng của Đậu và Mây; ánh sáng viền |
| `engine/stage.py` | `Scene(bg, dur, roles, cams, items)`: bối cảnh nhiều lớp có thị sai, bóng, máy quay, hòa trộn động tác, nhìn nhau, đạo cụ cầm tay, mốc tiếng động |
| `engine/fx.py` | Tim, lấp lánh, mưa, tuyết, chữ cảm thán |
| `engine/render.py` | Khung RGBA đẩy thẳng vào x264. Phim chia đoạn 2 giây, mỗi đoạn một tiến trình; đoạn xong được giữ, đứt giữa chừng chạy lại là tiếp tục |

Tọa độ khung 1080×1920, mặt đất y = 1500, người cao 850. Động tác viết cho người quay phải, engine tự soi gương. Động tác đôi có phần A và B, phải bắt đầu cùng mốc.

## Tiếng

| File | Việc |
|---|---|
| `audio/dsp.py` | EQ, nén, vang, LUFS (BS.1770), đỉnh thật, limiter |
| `audio/foley.py` + `assets/sfx` | 40 tiếng tổng hợp bằng code; lớp người nói xa đọc bằng TTS |
| `audio/music.py` + `assets/music` | Bản nhạc viết bằng chữ (nốt, hợp âm, mẫu đệm) → FluidSynth (FluidR3 GM, MIT) và nhạc cụ tự tổng hợp (đàn bầu, sáo, tiêu, cằm…). `perform(p, dur)` xếp câu và chỉnh nhịp để câu kết rơi đúng cuối; trả bản phối và stem cộng lại khớp từng mẫu |
| `audio/voice.py` | `say(VOX, câu, cảm xúc)`: VieNeu đọc → chỉnh tốc độ, cao độ, hơi → whisper nghe lại, sai nhiều thì đọc lại |
| `audio/lipsync.py` | Tiếng → âm tiết → khẩu hình tiếng Việt theo khung hình |
| `audio/mix.py` | Nhạc và âm nền tự lùi theo cụm thoại (lời hơn nhạc ít nhất 13 dB), limiter đỉnh thật, đưa về −15 LUFS |

## Phim

`python -m pipeline.cli render scenes/THU-001.json`. Khuôn kịch bản ghi ở đầu `engine/film.py`. Mốc giờ có thể bám lời thoại (`"L2-.2"`, `"E1+.4"`), nên đổi giọng hay sửa câu thì động tác và máy quay tự chạy theo. Tiếng bước chân, vải, ôm, hôn... lấy từ mốc khai trong động tác; âm nền và mặt sàn lấy từ bối cảnh. Mỗi cảnh có khóa riêng: sửa một cảnh chỉ dựng lại cảnh ấy, sửa nhạc không dựng lại hình.

`report.json` đo trên MP4 cuối: số khung, LUFS, đỉnh thật, lệch hình–tiếng, độ sai từng câu thoại, danh sách tài sản đã dùng.

## QA

- **Máy** (`pipeline/qa.py`): mỗi phép đo quy ra thang 10 theo ba mốc (tốt nhất, ngưỡng 7,5, tệ nhất); điểm tài sản là phép đo thấp nhất.
- **Xem** (`qa/review.json`): bốn tiêu chí theo nhóm, chấm khi xem khung hình của preview thật; gắn với SHA của file.
- **Máy nghe** (`pipeline/listen.py`, chỉ để kiểm): CLAP nhận loại tiếng và không khí nhạc, Audiobox-Aesthetics chấm chất lượng thu. Kết quả gắn SHA file ogg ở `qa/listen.json`.
- **Nghe thật**: cột riêng `nghe_thuc_te`; để `CHƯA` tới khi có người nghe.
- `qa/ASSET_QA.csv` là bảng tổng hợp, `docs/PROGRESS.md` là checkpoint; cả hai tự sinh.

## Cài đặt

```bash
sudo apt-get install -y ffmpeg fluidsynth fluid-soundfont-gm
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
```

**Giọng nói** (cần khi dựng thoại; khoảng 770 MB model + 1,6 GB whisper): VieNeu-TTS v3 Turbo trong venv riêng `~/.vieneu-tts` (đổi bằng `VIENEU_TTS_HOME`), cài bằng `install.sh --with-asr` của skill vieneu-tts. Sau khi cài chạy offline.

**Máy nghe QA** (chỉ khi thêm hoặc sửa tài sản tiếng): venv khác có `torch transformers audiobox_aesthetics`; chạy `python pipeline/listen.py SFX MUS VOX`.

## Giấy phép thành phần

| Thành phần | Giấy phép | Dùng cho |
|---|---|---|
| skia-python, numpy, scipy, soundfile | BSD / BSD / BSD / BSD | hình, tiếng |
| FFmpeg (x264: GPL, gọi như chương trình ngoài) | LGPL/GPL | mã hóa |
| FluidSynth; FluidR3 GM SoundFont | LGPL; MIT | nhạc cụ |
| VieNeu-TTS v3 Turbo | Apache-2.0 | giọng |
| whisper large-v3-turbo | MIT | nghe lại lời |
| CLAP htsat-unfused | Apache-2.0 | chỉ QA |
| Audiobox-Aesthetics | CC BY 4.0 (phần WavLM: MIT) | chỉ QA |
| Be Vietnam Pro, Patrick Hand | OFL | chữ |

## Sân khấu 3D bằng three.js

- Bật bằng `"engine": "three"` ở đầu file kịch bản (ví dụ `scenes/TY-003.json`). Không ghi thì phim dựng phẳng bằng Skia như trước; cảnh chia đôi màn hình (CAM-012) luôn dựng phẳng.
- `engine/stage3d.py` diễn nhân vật, tính máy quay và mở Chromium có sẵn; `engine/three/stage.js` dựng cảnh bằng WebGL (SwiftShader, chạy CPU). Máy chủ chỉ nghe ở 127.0.0.1. three.js r188 để sẵn trong `engine/three/vendor/` (MIT, kèm LICENSE), không tải gì khi dựng.
- Tranh nền được chiếu từ máy quay gốc lên khối thật: tường đứng xa, nền nằm ngang. Bóng đổ và phản chiếu đường ướt tính bằng lần tia trong shader. Cả 20 bối cảnh dùng được; `SETS` trong `stage3d.py` ghi vật thể 3D riêng (BG-004 đèn lồng, BG-006 ánh trăng), bụi sáng, độ ướt.
- Nhân vật vẫn là hình 2D trên một mặt phẳng, nên máy lượn quanh tối đa khoảng 9 độ mỗi bên.
- Tùy chọn từng cảnh, khóa `three`: `orbit` [ngang đầu, ngang cuối, dọc đầu, dọc cuối] theo độ; `hearts` [[từ, đến, x, số tim]]. Khung tin nhắn dùng khóa `chat`.
- Tốc độ đo ngày 2026-12-25, 4 vCPU: 450 khung 1080×1920 mất 142 giây, tức 3,2 khung/giây với 2 tiến trình (dựng phẳng 16–25). Đặt đường dẫn trình duyệt khác bằng biến `TY_CHROMIUM`.
