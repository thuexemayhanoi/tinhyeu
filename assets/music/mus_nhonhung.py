"""Năm bản nhớ nhung: yêu xa, chờ tin, tiễn nhau."""
from .kit import S, mus

mus('MUS-007', 'Cửa Sổ Mưa', 'nhớ nhung', 'Một mình bên cửa sổ, trời mưa, nhớ người ở xa', ('melancholy longing music, piano and cello', 'melancholy piano with cello, rainy day longing'),
    key='Mi thứ', bpm=66, tags=('piano', 'cello', 'mưa'),
    voices={'hát': ('piano', 2, .06, -12), 'đệm': ('piano', -4, -.12, -13), 'đối': ('cello', -2, .2, -9), 'nền': ('nen', -12, 0, -10)},
    base={'đệm': 'roll4', 'nền': 'hold'}, registers={'đệm': (38, 59)},
    intro=S(2, 'Em C', dyn=.5),
    body=[S(8, 'Em C G D/F# Em C Am7 B7', 'r:1 B4:1 E5:1 G5:1 | F#5:.5 G5:.5 E5:3 | D5:1 G5:1 B5:2 | A5:2 F#5:1 D5:1 | E5:1.5 F#5:.5 G5:1 B5:1 | G5:3 E5:1 | '
            'C5:1 E5:1 A5:1 G5:1 | F#5:2 D#5:2', dyn=.62),
          S(8, 'C D Bm Em C D Em Em', 'E5:1 G5:1 C6:1.5 B5:.5 | A5:2.5 F#5:.5 D5:1 | D5:1 F#5:1 B5:1.5 A5:.5 | G5:3 r:1 | E5:1 G5:.5 A5:.5 B5:2 | A5:1 F#5:1 D5:1 F#5:1 | E5:4 | r:4',
            đối='G3:2 E3:2 | F#3:3 A3:1 | B3:4 | G3:2 B3:1 E4:1 | C4:3 B3:1 | A3:2 F#3:2 | G3:2 F#3:2 | E3:4', dyn=.78)],
    end=S(3, 'Am7 B7 Em', 'C5:1 E5:1 A5:2 | F#5:1 D#5:1 B4:2 | E5:4', dyn=.52))

mus('MUS-008', 'Tin Nhắn Lúc Nửa Đêm', 'nhớ nhung', 'Nằm nhắn tin, chờ hồi âm, đèn phòng tối', ('sad late night lofi hip hop music, vibraphone and electric piano', 'sad lofi hip hop beat, late night, mellow electric piano'),
    key='La thứ', bpm=70, tags=('lofi', 'đêm'), swing=.8, high=-4.,
    voices={'hát': ('vibes', 1, .1, -10), 'đệm': ('epiano', 0, -.15, -14), 'trầm': ('fbass', -1, 0, -40), 'trống': ('kit_phong', -5, 0, -19), 'bụi': ('bui', -19, 0, -60)},
    base={'đệm': 'late4', 'trầm': 'blofi', 'trống': 'lofi2', 'bụi': 'suốt'},
    intro=S(2, 'Am7 E7', bỏ='trống trầm', dyn=.55),
    body=[S(8, 'Am7 Dm7 G Cmaj7 Fmaj7 Dm7 E7 Am7', 'E5:.5 r:.5 E5:.5 G5:.5 E5:2 | F5:.5 r:.5 D5:.5 F5:.5 A5:2 | B5:1 A5:.5 G5:.5 D5:2 | E5:2 r:1 G4:.5 B4:.5 | '
            'C5:1 E5:1 A5:1.5 G5:.5 | F5:1 D5:1 A4:2 | B4:1 D5:1 E5:1 G#4:1 | A4:3 r:1', dyn=.64),
          S(8, 'Fmaj7 G Em7 Am7 Fmaj7 G Am7 Am7', 'A5:1.5 G5:.5 E5:1 C5:1 | B4:1 D5:1 G5:2 | E5:.5 G5:.5 B5:1 G5:2 | C6:1 B5:.5 A5:.5 E5:2 | C5:.5 E5:.5 A5:1 C6:2 | '
            'B5:1.5 A5:.5 G5:1 D5:1 | E5:1 C5:1 A4:2 | r:4', trống='lofi', dyn=.72)],
    end=S(3, 'Dm7 E7 Am7', 'F5:1 A5:1 D5:2 | B4:1 E5:1 G#4:2 | A4:4', bỏ='trống', dyn=.55))

mus('MUS-009', 'Sân Ga Chiều', 'nhớ nhung', 'Tiễn nhau ở ga, sân bay, nhìn theo tàu', ('sorrowful waltz music, cello and harp', 'slow sorrowful cello waltz with harp and strings'),
    key='Rê thứ', bpm=88, meter=3, tags=('cello', 'harp', 'valse'),
    voices={'hát': ('cello', 2, 0, -10), 'đệm': ('harp', -2, -.22, -11), 'nền': ('strings', -7, .15, -9)},
    base={'đệm': 'harp3', 'nền': 'hold'},
    intro=S(4, 'Dm Bb Gm A7', bỏ='nền', dyn=.52),
    body=[S(8, 'Dm Bb F C Gm Dm A7 A7', 'A4:2 D5:1 | F5:2 D5:1 | C5:2 A4:1 | G4:3 | Bb4:2 D5:1 | A4:1 F4:1 D4:1 | E4:1.5 F4:.5 G4:1 | A4:3', bỏ='nền', dyn=.66),
          S(8, 'Bb C F Dm Gm A7 Dm Dm', 'D5:1 F5:1 Bb5:1 | A5:1 G5:2 | F5:1.5 C5:.5 A4:1 | D5:3 | Bb4:1 D5:1 G5:1 | F5:1 E5:1 C#5:1 | D5:3 | r:3', dyn=.8)],
    end=S(4, 'Gm A7 Dm Dm', 'Bb4:2 G4:1 | A4:2 C#4:1 | D4:3 | r:3', dyn=.55))

mus('MUS-010', 'Hai Múi Giờ', 'nhớ nhung', 'Gọi video đường dài, chia đôi màn hình, hai nơi cách xa', ('dreamy ambient electronic music, vibraphone and synth pad', 'dreamy ambient electronic with vibraphone and soft synth pads'),
    key='Si thứ', bpm=78, tags=('synth', 'yêu xa'), room='mơ',
    voices={'hát': ('vibes', 2, .08, -9), 'đệm': ('celesta', -5, -.3, -9), 'trầm': ('fbass', -3, 0, -40), 'nền': ('warm', -4, 0, -12), 'trống': ('kit_phong', -11, 0, -14)},
    base={'đệm': 'tick', 'trầm': 'b1', 'nền': 'hold', 'trống': 'lacnhe'}, registers={'đệm': (47, 66)},
    intro=S(2, 'Bm7 Gmaj7', bỏ='trầm trống', dyn=.55),
    body=[S(8, 'Bm7 Gmaj7 D A Bm7 Gmaj7 D A', 'F#5:1.5 D5:.5 B4:2 | r:1 D5:.5 G5:.5 F#5:1 D5:1 | A5:1.5 F#5:.5 D5:2 | r:1 C#5:.5 E5:.5 A5:2 | B5:1.5 A5:.5 F#5:2 | '
            'r:1 G5:.5 A5:.5 B5:1 D6:1 | A5:3 F#5:1 | E5:3 r:1', dyn=.64),
          S(8, 'Em7 F#m7 Gmaj7 A Em7 F#m7 Gmaj7 Gmaj7', 'G5:1 B5:1 E5:2 | A5:1 C#6:1 F#5:2 | B5:1 D6:1 F#5:1 G5:1 | A5:1 E5:1 C#5:2 | B4:.5 E5:.5 G5:1 B5:2 | '
            'C#5:.5 F#5:.5 A5:1 C#6:2 | D6:4 | r:4', dyn=.76)],
    end=S(3, 'Gmaj7 A Bm7', 'B5:1 G5:1 D5:2 | C#5:1 E5:1 A5:2 | F#5:4', bỏ='trống', dyn=.55))

mus('MUS-011', 'Bến Gió', 'nhớ nhung', 'Nhớ quê, nhớ người cũ, cảnh sông nước, đồi gió', ('lonely traditional asian music, bamboo flute and koto', 'traditional asian bamboo flute with zither, nostalgic and lonely'),
    key='Rê ngũ cung', bpm=62, tags=('sáo trúc', 'đàn tranh', 'dân gian'), room='mơ',
    voices={'hát': ('tieu', 2, .05, -9), 'đệm': ('koto', -3, -.2, -12), 'nền': ('hoi', -9, 0, -10), 'đối': ('cam', -4, .25, -12)},
    base={'đệm': 'thin4', 'nền': 'hold'}, registers={'đệm': (45, 62)},
    intro=S(2, 'Dm F6', đối='D3:1 A3:1 D4:2 | C4:1 A3:1 F3:2', dyn=.52),
    body=[S(8, 'Dm F6 Gsus4 C Am7 Gsus4 Am7 Dm', 'A4:1.5 C5:.5 D5:2 | F5:1 D5:1~ C5:2 | D5:.5 F5:.5 G5:2 A5:1 | G5:3 r:1 | A5:1.5 C6:.5 A5:1 G5:1~ | F5:1 D5:1 G5:2v | '
            'A4:1 C5:1 D5:1 F5:1 | D5:4v', dyn=.66),
          S(8, 'C Dm7 F Dm Am7 F6 Gsus4 Dm', 'C6:1.5 A5:.5~ G5:2 | A5:1 G5:.5 F5:.5 D5:2 | F5:1 G5:1 A5:1 C6:1 | D6:3v r:1 | C6:.5 D6:.5 C6:.5 A5:.5 G5:2 | F5:1.5 G5:.5 A5:2 | '
            'G5:1 F5:1 D5:1 C5:1 | D5:4v', đối='r:2 E3:1 G3:1 | r:2 A3:1 D4:1 | r:4 | r:1 A3:.5 D4:.5 F4:2 | r:4 | r:2 A3:1 C4:1 | r:4 | D3:1 A3:1 D4:2', dyn=.78)],
    end=S(3, 'Am7 Gsus4 Dm', 'C5:1 A4:1 G4:2 | A4:1 C5:1 D5:2 | D5:4v', dyn=.52))
