"""Năm bản buồn: cãi nhau, im lặng, chia tay."""
from .kit import S, mus

mus('MUS-017', 'Ghế Trống', 'buồn', 'Ngồi một mình, chỗ bên cạnh không còn ai', ('very sad lonely music, slow solo piano', 'very sad slow solo piano, lonely and sparse'),
    key='Đô thứ', bpm=58, tags=('piano', 'cô đơn'),
    voices={'hát': ('piano', 2, .05, -10), 'đệm': ('piano', -4, -.12, -11)},
    base={'đệm': 'thin4'}, registers={'đệm': (36, 58)},
    intro=S(2, 'Cm Ab', dyn=.45),
    body=[S(8, 'Cm Ab Eb Bb Cm Ab Fm7 G7', 'r:1 G4:1 C5:1 D5:1 | Eb5:3 C5:1 | Bb4:2 G4:1 Eb5:1 | D5:4 | r:1 G4:1 C5:1 Eb5:1 | G5:1.5 Eb5:.5 C5:2 | '
            'Ab4:1 C5:1 F5:1 Eb5:1 | D5:2 B4:2', dyn=.58),
          S(8, 'Ab Bb Gm Cm Fm7 G7 Cm Cm', 'C5:1 Eb5:1 Ab5:2 | F5:1 D5:1 Bb4:2 | Bb4:1 D5:1 G5:1.5 F5:.5 | Eb5:3 r:1 | Ab4:1 C5:1 F5:1 Ab5:1 | G5:1.5 F5:.5 D5:1 B4:1 | C5:4 | r:4',
            đệm='roll4', dyn=.72)],
    end=S(3, 'Fm7 G7 Cm', 'C5:1 Ab4:1 F4:2 | G4:1 F4:1 D4:2 | C4:4', dyn=.45))

mus('MUS-018', 'Tin Chưa Đọc', 'buồn', 'Chờ mãi không trả lời, nước mắt rơi', ('heartbreaking sad music, violin and strings', 'emotional sad violin with strings and harp, heartbreaking'),
    key='Fa thăng thứ', bpm=64, tags=('violin', 'dây'),
    voices={'hát': ('violin', 1, .05, -9), 'đệm': ('harp', -3, -.22, -11), 'nền': ('strings', -5, .12, -9), 'trầm': ('cello', -6, .1, -11)},
    base={'đệm': 'arp4', 'nền': 'hold', 'trầm': 'root'}, registers={'trầm': (42, 60)},
    intro=S(2, 'F#m D', bỏ='nền trầm', dyn=.5),
    body=[S(8, 'F#m D A E F#m D Bm C#7', 'C#5:2 F#5:1 A5:1 | F#5:2.5 E5:.5 D5:1 | E5:1 C#5:1 A4:2 | B4:3 G#4:1 | A4:1 C#5:1 F#5:1.5 G#5:.5 | A5:2 F#5:1 D5:1 | '
            'F#5:1.5 E5:.5 D5:1 B4:1 | C#5:2 F5:2', bỏ='trầm', dyn=.64),
          S(8, 'D E C#m F#m Bm C#7 F#m F#m', 'A5:1.5 F#5:.5~ D5:2 | B5:1.5 G#5:.5~ E5:2 | C#6:1 G#5:1 E5:1 G#5:1 | A5:3 r:1 | D6:1 B5:1 F#5:2 | F5:1 G#5:1 B5:1 G#5:1 | F#5:4 | r:4', dyn=.84)],
    end=S(3, 'Bm C#7 F#m', 'D5:1 F#5:1 B4:2 | C#5:1 G#4:1 F4:2 | F#4:4', dyn=.5))

mus('MUS-019', 'Khoảng Lặng', 'buồn', 'Hai người im lặng sau cãi vã, không ai mở lời', ('dark melancholic ambient music, sparse piano and drone', 'dark melancholic ambient drone with sparse piano and cello'),
    key='Sol thứ', bpm=56, tags=('ambient', 'im lặng'), room='mơ',
    voices={'hát': ('piano', 1, .05, -7), 'nền': ('nen', -5, 0, -9), 'đối': ('cello', -2, -.2, -8), 'hơi': ('hoi', -12, .1, -8)},
    base={'nền': 'hold', 'hơi': 'root'}, registers={'hơi': (55, 72)},
    intro=S(2, 'Gm Eb', đối='G2:4 | Bb2:3 G2:1', dyn=.5),
    body=[S(8, 'Gm Eb Bb F Gm Eb Bb F', 'D5:3 Bb4:1 | G4:2 Bb4:2 | F5:2.5 D5:1.5 | C5:4 | D5:2 G5:2 | Eb5:3 D5:1 | D5:1 C5:1 Bb4:2 | A4:3 r:1',
            đối='G2:4 | r:4 | Bb2:4 | r:4 | G3:3 F3:1 | Eb3:4 | D3:4 | C3:4', dyn=.6),
          S(8, 'Cm7 Dm7 Eb F Cm7 D7 Gm Gm', 'Eb5:1 G5:1 C5:2 | F5:1 A5:1 D5:2 | G5:1.5 Bb5:.5 Eb5:2 | F5:2 C5:2 | Eb5:1 D5:1 C5:1 G4:1 | F#4:2 A4:1 C5:1 | Bb4:2 G4:2 | r:4',
            đối='C3:4 | D3:4 | Eb3:3 G3:1 | A3:2 F3:2 | Eb3:2 C3:2 | D3:4 | G2:4 | G2:4', dyn=.72)],
    end=S(2, 'Eb Gm', 'G4:2 Bb4:2 | D5:4', đối='Eb3:4 | G2:4', dyn=.48))

mus('MUS-020', 'Mình Dừng Ở Đây', 'buồn', 'Chia tay, quay lưng đi hai ngả', ('dramatic sad ballad music, oboe and piano with drums', 'dramatic sad breakup ballad with oboe, piano, strings and slow drums'),
    key='Fa thứ', bpm=72, tags=('ballad', 'chia tay'),
    voices={'hát': ('oboe', 1, .08, -11), 'đệm': ('piano', -1, -.12, -15), 'trầm': ('fbass', -4, 0, -40), 'nền': ('strings', -5, .1, -10), 'trống': ('kit_phong', -6, 0, -15)},
    base={'đệm': 'pick8', 'trầm': 'b13', 'nền': 'hold', 'trống': 'ballad'}, registers={'đệm': (41, 60)},
    intro=S(2, 'Fm Db', bỏ='trầm nền trống', dyn=.52),
    body=[S(8, 'Fm Db Ab Eb Fm Db Bbm C7', 'C5:1 F5:1 Ab5:1.5 G5:.5 | F5:3 Db5:1 | C5:1 Eb5:1 Ab5:1 C6:1 | Bb5:2.5 G5:1.5 | Ab5:1 G5:.5 F5:.5 C5:2 | Db5:1 F5:1 Ab5:2 | '
            'Bb5:1 Ab5:.5 F5:.5 Db5:2 | C5:2 E5:2', bỏ='trống nền', dyn=.64),
          S(8, 'Db Eb Cm7 Fm Db Eb Fm Fm', 'F5:.5 Ab5:.5 Db6:1 C6:1 Ab5:1 | Bb5:1.5 G5:.5 Eb5:2 | Eb5:.5 G5:.5 C6:1 Bb5:1 G5:1 | Ab5:3 r:1 | Db6:1.5 C6:.5 Ab5:1 F5:1 | '
            'G5:1 Bb5:1 Eb6:2 | C6:1.5 Ab5:.5 F5:2 | r:4', dyn=.84)],
    end=S(3, 'Bbm C7 Fm', 'Db5:1 F5:1 Bb5:2 | G5:1 E5:1 C5:2 | F5:4', bỏ='trống', dyn=.55))

mus('MUS-021', 'Mưa Không Ô', 'buồn', 'Đi bộ dưới mưa một mình, hối hận', ('moody sad lofi music, acoustic guitar', 'sad acoustic guitar lofi, slow and moody'),
    key='Đô thăng thứ', bpm=68, tags=('guitar', 'lofi', 'mưa'), swing=.6, high=-3.,
    voices={'hát': ('steel', 2, .1, -11), 'đệm': ('guitar', -2, -.2, -15), 'trầm': ('fbass', -2, 0, -40), 'nền': ('warm', -9, 0, -12), 'trống': ('kit_phong', -7, 0, -16), 'bụi': ('bui', -21, 0, -60)},
    base={'đệm': 'pick8', 'trầm': 'blofi', 'nền': 'hold', 'trống': 'lofi2', 'bụi': 'suốt'}, registers={'đệm': (40, 59)},
    intro=S(2, 'C#m7 A', bỏ='trầm trống nền', dyn=.52),
    body=[S(8, 'C#m7 A E B C#m7 A E B', 'G#4:.5 C#5:.5 E5:1 D#5:1 B4:1 | C#5:3 r:1 | B4:.5 E5:.5 G#5:1 F#5:1 E5:1 | F#5:2 D#5:2 | G#5:1.5 E5:.5 C#5:2 | '
            'A4:.5 C#5:.5 E5:1 A5:1 G#5:1 | G#5:1 E5:1 B4:2 | D#5:1 B4:1 F#4:2', dyn=.64),
          S(8, 'A B G#m C#m A B C#m C#m', 'E5:1 C#5:.5 E5:.5 A5:2 | F#5:1 D#5:.5 F#5:.5 B5:2 | B5:1 G#5:1 D#5:2 | E5:3 r:1 | C#6:1.5 B5:.5 A5:1 E5:1 | D#5:1 F#5:1 B5:1 F#5:1 | '
            'G#5:1 E5:1 C#5:2 | r:4', trống='lofi', dyn=.74)],
    end=S(3, 'A B C#m', 'C#5:1 E5:1 A4:2 | D#5:1 B4:1 F#4:2 | C#5:4', bỏ='trống', dyn=.54))
