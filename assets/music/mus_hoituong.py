"""Bốn bản hồi tưởng: ngày đầu quen nhau, ảnh cũ, mùa hè đã qua."""
from .kit import S, mus

mus('MUS-022', 'Ảnh Cũ Ngả Màu', 'hồi tưởng', 'Lật ảnh cũ, chuyển vào hồi tưởng', ('nostalgic dreamy waltz music, old music box and piano', 'nostalgic old music box with piano, childhood memories, dreamy waltz'),
    key='La giáng trưởng', bpm=82, meter=3, tags=('hộp nhạc', 'piano'), room='mơ', high=-4.,
    voices={'hát': ('musicbox', 1, .1, -8), 'đệm': ('piano', -2, -.15, -11), 'nền': ('choir', -12, 0, -8), 'bụi': ('bui', -19, 0, -60)},
    base={'đệm': 'arp3', 'nền': 'hold', 'bụi': 'suốt'}, registers={'đệm': (41, 60)},
    intro=S(4, 'Ab Fm Db Eb', bỏ='nền', dyn=.5),
    body=[S(8, 'Ab Eb/G Fm Db Ab/C Bbm7 Eb Eb', 'C5:1 Eb5:1 Ab5:1 | G5:2 Eb5:1 | F5:1 Ab5:1 C6:1 | Ab5:2 F5:1 | Eb5:1.5 F5:.5 Ab5:1 | Db5:1 F5:1 Ab5:1 | Bb5:2 G5:1 | Eb5:3', bỏ='nền', dyn=.62),
          S(8, 'Db Eb Cm7 Fm Db Eb Ab Ab', 'F5:1 Ab5:1 Db6:1 | Bb5:2 Eb5:1 | G5:1 Bb5:1 Eb6:1 | C6:2 Ab5:1 | Ab5:1 F5:1 Db5:1 | Eb5:1 G5:1 Bb5:1 | Ab5:3 | r:3', dyn=.74)],
    end=S(4, 'Db Eb Ab Ab', 'F5:1 Db5:1 Ab4:1 | Bb4:1 Db5:1 G4:1 | Ab4:3 | r:3', dyn=.5))

mus('MUS-023', 'Mùa Hè Năm Ấy', 'hồi tưởng', 'Nhớ lại những ngày vui đã qua', ('nostalgic folk music, harmonica and acoustic guitar', 'nostalgic harmonica and acoustic guitar folk, warm memories'),
    key='Đô trưởng', bpm=90, tags=('harmonica', 'guitar'),
    voices={'hát': ('harmonica', 0, .08, -13), 'đệm': ('steel', 0, -.2, -18), 'trầm': ('bass', -3, 0, -28), 'nền': ('strings', -10, .1, -10)},
    base={'đệm': 'pick8', 'trầm': 'b13', 'nền': 'hold'}, registers={'đệm': (43, 60)},
    intro=S(2, 'C F', bỏ='trầm nền', dyn=.56),
    body=[S(8, 'C Em F C Am Em F G', 'G4:.5 C5:.5 E5:1.5 D5:.5 C5:1 | B4:1 E5:1 G5:2 | A5:1 G5:.5 F5:.5 C5:2 | E5:3 r:1 | C5:.5 E5:.5 A5:1.5 G5:.5 E5:1 | G5:1.5 E5:.5 B4:2 | '
            'A4:1 C5:1 F5:1 A5:1 | G5:3 r:1', bỏ='nền', dyn=.66),
          S(8, 'F G C Am F G C C', 'C6:1 A5:1 F5:1 A5:1 | B5:1.5 G5:.5 D5:2 | E5:.5 G5:.5 C6:1 G5:1 E5:1 | C5:1 E5:1 A5:2 | A5:1 G5:.5 A5:.5 C6:1 F5:1 | D5:1 G5:1 B5:1 D6:1 | '
            'C6:3 G5:1 | E5:2 r:2', dyn=.78)],
    end=S(3, 'F G C', 'A5:1 F5:1 C5:2 | D5:1 B4:1 G4:2 | C5:4', dyn=.58))

mus('MUS-024', 'Cuộn Băng Cát-xét', 'hồi tưởng', 'Hồi ức mờ nhòe, phim tua lại, giấc mơ', ('hazy retro ambient music, vintage electric piano and synth pad', 'dreamy vintage synth ambient, hazy retro memories'),
    key='Si giáng trưởng', bpm=76, tags=('synth', 'mơ'), room='mơ', high=-4.,
    voices={'hát': ('epiano', 1, .1, -7), 'đệm': ('vibes', -5, -.25, -8), 'trầm': ('fbass', -3, 0, -30), 'nền': ('warm', -3, 0, -10), 'dây': ('choir', -9, .1, -8), 'bụi': ('bui', -18, 0, -60)},
    base={'đệm': 'late4', 'trầm': 'b1', 'nền': 'hold', 'dây': 'hold', 'bụi': 'suốt'}, registers={'dây': (48, 67)},
    intro=S(2, 'Ebmaj7 F', bỏ='trầm dây', dyn=.55),
    body=[S(8, 'Ebmaj7 F Dm7 Gm7 Ebmaj7 F Bbmaj7 Bbmaj7', 'G5:2 Bb5:1 D5:1 | A5:1.5 F5:.5 C5:2 | D5:.5 F5:.5 A5:1 C6:2 | Bb5:3 r:1 | D6:1.5 C6:.5 Bb5:1 G5:1 | A5:1 C6:1 F5:2 | D5:1 F5:1 A5:2 | r:4',
            bỏ='dây', dyn=.64),
          S(8, 'Cm7 F Bbmaj7 Gm7 Cm7 F Bbmaj7 Bbmaj7', 'Eb5:1 G5:1 Bb5:2 | A5:1 C5:1 F5:2 | D5:1 F5:1 Bb5:1 A5:1 | G5:2 D5:2 | C5:.5 Eb5:.5 G5:1 C6:2 | C6:1 A5:1 F5:1 Eb5:1 | D5:4 | r:4', dyn=.76)],
    end=S(3, 'Ebmaj7 F Bbmaj7', 'G5:1 D5:1 Bb4:2 | A4:1 C5:1 F5:2 | D5:4', dyn=.55))

mus('MUS-025', 'Lời Ru Trong Phố', 'hồi tưởng', 'Ký ức tuổi thơ, chuyện kể của người lớn, làng cũ', ('nostalgic vietnamese folk music, monochord and harp', 'vietnamese traditional monochord lullaby with harp, tender and nostalgic'),
    key='Fa ngũ cung', bpm=60, tags=('đàn bầu', 'ru'),
    voices={'hát': ('bau', 3, 0, -10), 'đệm': ('harp', -2, -.2, -12), 'nền': ('nen', -10, 0, -10), 'đối': ('tieu', -8, .25, -8)},
    base={'đệm': 'roll4', 'nền': 'hold'}, registers={'đệm': (41, 60)},
    intro=S(2, 'F Dm', bỏ='nền', dyn=.52),
    body=[S(8, 'F Dm Bb C F Gm7 Csus4 F', 'C5:1 F5:1 G5:1 A5:1~ | A5:2v F5:1~ D5:1~ | D5:1 F5:1~ D5:2v | C5:4v | A4:1 C5:1~ F5:1 A5:1~ | G5:1.5 F5:.5~ D5:2v | C5:1 D5:1~ F5:1 G5:1~ | F5:4v', dyn=.66),
          S(8, 'Dm Am Bb F Dm Am Csus4 F', 'A5:1 C6:1~ D6:2v | C6:2 A5:2~ | F5:1 G5:1~ D5:2v | C5:3v r:1 | D5:1 F5:1~ A5:2v | C6:1.5 A5:.5~ C5:2 | G5:1 F5:.5~ G5:.5~ C5:2 | F5:4v',
            đối='D5:4 | C5:4 | D5:4 | r:1 A5:1 G5:1 F5:1 | D5:4 | C5:4 | r:2 C5:1 D5:1 | F5:4', dyn=.78)],
    end=S(3, 'Bb Csus4 F', 'D5:1 F5:1~ G5:2v | C5:1 D5:1~ G4:2 | F4:4v', dyn=.52))
