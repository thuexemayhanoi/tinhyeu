"""Khuôn đăng ký giọng. Mỗi giọng là một hồ sơ cho engine/audio/voice.py: giọng gốc có sẵn trong model + cách chỉnh cho ra nhân vật."""
from engine.registry import asset

LICENSE = 'Giọng có sẵn trong VieNeu-TTS v3 Turbo (Apache-2.0, dùng thương mại được); hồ sơ chỉnh giọng © chủ dự án'
ORIGIN = ('Tổng hợp offline bằng VieNeu-TTS v3 Turbo, giọng dựng sẵn «{}»; không nhân bản giọng ai. Nhà phát triển model không công bố nguồn thu của từng giọng nên không tự kiểm chứng được. '
          'Phát hành phim phải gắn nhãn âm thanh AI (Luật 134/2025/QH15).')


def vox(id, name, sex, region, use, *, voice, lines, speed=1., pitch=0., formant=0., breath=0., eq=(), temperature=.75, tags=()):
    """lines: [(cảm xúc, câu)] đọc trong bản nghe thử và khi chấm. pitch, formant tính bằng nửa cung."""
    prof = dict(voice=voice, speed=speed, pitch=pitch, formant=formant, breath=breath, eq=[list(e) for e in eq], temperature=temperature)
    asset(id, name, group=sex, tags=(region, *tags), use=use, license=LICENSE, origin=ORIGIN.format(voice), region=region, lines=[list(q) for q in lines], profile=prof)(lambda: dict(prof))
