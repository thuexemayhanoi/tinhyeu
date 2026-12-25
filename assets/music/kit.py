"""Khai báo một bản nhạc: `mus(...)` giữ bản nhạc viết tay trong file nguồn, engine dựng thành âm thanh khi được gọi.

S(bars, hợp âm, giai điệu, đối=..., bỏ='trống trầm', dyn=.., bè=mẫu) là một câu. `base` là mẫu đệm chung cho mọi câu.
"""
from engine.registry import asset

HOW = 'Giai điệu, hòa âm và phối khí viết riêng cho dự án; tiếng nhạc cụ từ engine/audio/music.py và bộ tiếng FluidR3_GM (MIT)'
LIC = 'Tự sáng tác cho dự án Tình Yêu; © chủ dự án, dùng thương mại được. Bộ tiếng FluidR3_GM: MIT (Frank Wen)'
MOODS = ('ngọt ngào', 'nhớ nhung', 'vui', 'buồn', 'hồi tưởng', 'làm lành')


def S(bars, chords, lead=None, dyn=.7, bỏ='', **parts):
    return dict(bars=bars, chords=chords, lead=lead, dyn=dyn, bỏ=bỏ.split(), parts=parts)


def mus(id, name, mood, use, hear, *, key, bpm, meter=4, voices, base, intro, body, end, tags=(), **more):
    """voices: {bè: (nhạc cụ, dB, pan, vang dB)}; bè 'hát' là giai điệu. hear: hai cách tả bằng tiếng Anh (không khí + nhạc cụ thật sự có trong bài) để máy nghe độc lập đối chiếu."""
    assert mood in MOODS, mood

    def full(s):
        parts = {**{k: v for k, v in base.items() if k not in s['bỏ']}, **s['parts']}
        if s['lead']:
            parts['hát'] = s['lead']
        assert set(parts) <= set(voices), f'{id}: bè lạ {set(parts) - set(voices)}'
        return dict(bars=s['bars'], chords=s['chords'], dyn=s['dyn'], parts=parts)

    def score():
        return dict(so=int(id[-3:]), id=id, bpm=bpm, meter=meter, voices=voices, intro=full(intro), body=[full(b) for b in body], end=full(end), **more)
    score.__doc__ = use
    return asset(id, name, group=mood, tags=(mood, *tags), use=use, license=LIC, origin=HOW, hear=list(hear), mood=mood, key=key, bpm=bpm, meter=meter,
                 stems=[f'{k}: {v[0]}' for k, v in voices.items()])(score)
