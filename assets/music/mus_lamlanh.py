"""Năm bản làm lành: xin lỗi, nắm tay lại, ấm áp trở lại."""
from .kit import S, mus

mus('MUS-026', 'Xin Lỗi Nhé', 'làm lành', 'Lời xin lỗi, bắt đầu ngập ngừng rồi mở lòng', ('hopeful emotional music, piano and strings', 'hopeful emotional piano with rising strings, heartfelt apology'),
    key='Mi giáng trưởng', bpm=74, tags=('piano', 'dây', 'hy vọng'),
    voices={'hát': ('piano', 2, .06, -12), 'đệm': ('piano', -4, -.12, -14), 'nền': ('strings', -4, .1, -9), 'đối': ('horn', -8, -.15, -9)},
    base={'đệm': 'arp4', 'nền': 'hold'}, registers={'đệm': (41, 59)},
    intro=S(2, 'Cm Ab', bỏ='nền', dyn=.48),
    body=[S(8, 'Cm Ab Eb Bb Cm Ab Eb Bb', 'Eb5:1 D5:.5 Eb5:.5 G5:2 | C5:1 Eb5:1 Ab5:2 | G5:1 F5:.5 Eb5:.5 Bb4:2 | D5:1 F5:1 Bb5:2 | Eb5:1 G5:1 C6:1 Bb5:1 | Ab5:1.5 G5:.5 Eb5:2 | '
            'G5:1 Eb5:1 F5:1 G5:1 | F5:3 r:1', bỏ='nền', dyn=.6),
          S(8, 'Ab Bb Gm Cm Ab Bb Eb Eb', 'C6:1.5 Bb5:.5 Ab5:1 Eb5:1 | D5:1 F5:1 Bb5:2 | Bb5:1 G5:.5 Bb5:.5 D6:2 | Eb6:1.5 D6:.5 C6:2 | C6:1 Ab5:1 Eb5:1 Ab5:1 | Bb5:1 F5:1 D5:1 F5:1 | '
            'G5:1.5 F5:.5 Eb5:2 | r:4', đối='Ab3:2 C4:2 | Bb3:4 | G3:2 D4:2 | Eb4:4 | C4:4 | D4:2 Bb3:2 | G3:4 | r:4', dyn=.84)],
    end=S(3, 'Ab Bb Eb', 'C5:1 Eb5:1 Ab5:2 | F5:1 D5:1 Bb4:2 | Eb5:4', dyn=.58))

mus('MUS-027', 'Nắm Tay Về Nhà', 'làm lành', 'Làm lành rồi cùng đi về, bước chậm bên nhau', ('warm heartwarming folk music, violin and acoustic guitar', 'warm heartwarming acoustic guitar with violin and light drums'),
    key='La trưởng', bpm=88, tags=('guitar', 'violin'),
    voices={'hát': ('violin', -1, .08, -12), 'đệm': ('steel', 1, -.2, -19), 'trầm': ('bass', -1, 0, -30), 'nền': ('cello', -6, .15, -11), 'trống': ('kit_choi', -7, 0, -17)},
    base={'đệm': 'travis', 'trầm': 'b13', 'nền': 'root', 'trống': 'ballad'}, registers={'đệm': (45, 61)},
    intro=S(2, 'A D', bỏ='nền trống trầm', dyn=.58),
    body=[S(8, 'A E F#m D A E D E', 'E5:1 C#5:.5 E5:.5 A5:2 | G#5:1 B5:1 E5:2 | A5:1 F#5:.5 A5:.5 C#6:2 | D6:1 C#6:.5 A5:.5 F#5:2 | E5:1 A5:1 C#6:1.5 B5:.5 | B5:2 G#5:1 E5:1 | '
            'F#5:1 A5:1 D6:1 F#5:1 | E5:3 r:1', bỏ='trống', dyn=.68),
          S(8, 'D E C#m F#m Bm7 E A A', 'F#5:1.5 A5:.5 D6:2 | B5:1.5 G#5:.5 E5:2 | E5:1 G#5:1 C#6:2 | A5:2 F#5:1 C#5:1 | D5:1 F#5:1 B5:1 A5:1 | G#5:1 B5:1 E6:1 D6:1 | C#6:3 A5:1 | E5:2 r:2', dyn=.8)],
    end=S(3, 'D E A', 'F#5:1 A5:1 D5:2 | E5:1 G#5:1 B5:2 | A5:4', dyn=.62))

mus('MUS-028', 'Cốc Cacao Nóng', 'làm lành', 'Pha đồ uống làm hòa, ngồi cạnh nhau trong bếp', ('warm soothing lofi hip hop music, nylon guitar and electric piano', 'warm cozy lofi beat with nylon guitar and soft electric piano, soothing'),
    key='Rê giáng trưởng', bpm=80, tags=('lofi', 'ấm'), swing=1., high=-3.,
    voices={'hát': ('guitar', 2, .12, -13), 'đệm': ('epiano', -1, -.15, -15), 'trầm': ('fbass', -1, 0, -40), 'trống': ('kit_phong', -4, 0, -20), 'nền': ('warm', -10, 0, -12), 'bụi': ('bui', -21, 0, -60)},
    base={'đệm': 'ep4', 'trầm': 'blofi', 'trống': 'lofi2', 'nền': 'hold', 'bụi': 'suốt'},
    intro=S(2, 'Gbmaj7 Ab', bỏ='trống trầm', dyn=.58),
    body=[S(8, 'Gbmaj7 Ab Fm7 Bbm7 Gbmaj7 Ab Fm7 Bbm7', 'Db5:.5 F5:.5 Bb5:1 Ab5:1 F5:1 | Eb5:1.5 C5:.5 Ab4:2 | Ab4:.5 C5:.5 Eb5:1 Ab5:1.5 Eb5:.5 | F5:2.5 r:1.5 | Bb5:1 Ab5:.5 F5:.5 Db5:2 | '
            'C5:1 Eb5:1 Ab5:2 | C6:1 Ab5:1 F5:1 Eb5:1 | Db5:2 F5:1 r:1', bỏ='nền', dyn=.7),
          S(8, 'Ebm7 Fm7 Gbmaj7 Ab Ebm7 Fm7 Gbmaj7 Dbmaj7', 'Gb5:1 Eb5:.5 Gb5:.5 Bb5:2 | Ab5:1 F5:.5 Ab5:.5 C6:2 | Db6:1.5 Bb5:.5 F5:2 | Eb5:1 Ab5:1 C6:1 Ab5:1 | Bb5:1 Gb5:1 Db5:2 | '
            'C5:1 F5:1 Ab5:2 | F5:1 Db5:1 Bb4:1 Db5:1 | F5:3 r:1', trống='lofi', dyn=.78)],
    end=S(3, 'Gbmaj7 Ab Dbmaj7', 'Bb4:1 Db5:1 F5:2 | Eb5:1 C5:1 Ab4:2 | Db5:4', bỏ='trống', dyn=.6))

mus('MUS-029', 'Cầu Vồng Sau Mưa', 'làm lành', 'Cao trào hạnh phúc, ôm nhau, kết phim', ('uplifting joyful orchestral music, strings and drums', 'uplifting cinematic orchestral pop, joyful climax with strings, piano and drums'),
    key='Fa trưởng', bpm=94, tags=('hoành tráng', 'kết phim'),
    voices={'hát': ('strings', 3, .05, -10), 'đệm': ('strings', -3, 0, -9), 'trầm': ('contra', 0, 0, -10), 'nền': ('horn', 0, -.1, -8), 'lấp': ('glock', -10, .3, -11), 'trống': ('kit_nhac', -1, 0, -9)},
    base={'đệm': 'pulse4', 'trầm': 'b1', 'nền': 'hold', 'lấp': 'tick', 'trống': 'pop'}, registers={'lấp': (53, 72), 'nền': (41, 57)},
    intro=S(2, 'F Bb', bỏ='trầm nền lấp trống', dyn=.58),
    body=[S(8, 'F C Dm Bb F C Dm Bb', 'A5:1.5 G5:.5 F5:1 C5:1 | E5:1 G5:1 C6:2 | D6:1 C6:.5 A5:.5 F5:2 | D5:1 F5:1 Bb5:2 | C6:1.5 A5:.5 F5:1 A5:1 | G5:2 E5:1 C5:1 | '
            'F5:1 A5:1 D6:1 C6:1 | Bb5:2 G5:1 F5:1', bỏ='lấp trống', dyn=.68),
          S(8, 'Bb C Am Dm Gm7 C F F', 'Bb5:.5 D6:.5 F6:1 D6:2 | E6:1 C6:.5 E6:.5 G5:2 | C6:1 A5:.5 C6:.5 E6:2 | D6:1.5 A5:.5 F5:2 | G5:.5 Bb5:.5 D6:1 F6:1 D6:1 | '
            'E6:1 C6:1 G5:1 C6:1 | A5:3 C6:1 | F5:2 r:2', dyn=.88)],
    end=S(3, 'Bb C F', 'D6:1 Bb5:1 F5:2 | E5:1 G5:1 C6:2 | F5:4', dyn=.74))

mus('MUS-030', 'Điệu Valse Cho Hai Người', 'làm lành', 'Khiêu vũ cùng nhau, cảnh cưới, kết đẹp', ('elegant romantic waltz music, orchestra strings and piano', 'elegant romantic orchestral waltz with strings and piano, ballroom dance'),
    key='Sol trưởng', bpm=138, meter=3, tags=('valse', 'khiêu vũ'),
    voices={'hát': ('strings', 1, .05, -11), 'đệm': ('piano', -2, -.15, -16), 'trầm': ('pizz', -3, 0, -15), 'đối': ('clarinet', -6, .22, -12), 'trống': ('kit_choi', -12, 0, -16)},
    base={'đệm': 'waltz', 'trầm': 'bw', 'trống': 'waltz'}, registers={'đệm': (43, 62)},
    intro=S(4, 'G Em Am7 D7', bỏ='trống', dyn=.58),
    body=[S(8, 'G D/F# Em C G/B Am7 D D7', 'D5:2 B4:1 | A5:2 F#5:1 | G5:1.5 F#5:.5 E5:1 | C5:2 E5:1 | D5:1 G5:1 B5:1 | C6:2 A5:1 | F#5:1 A5:1 D6:1 | C6:1 A5:1 F#5:1', bỏ='trống', dyn=.68),
          S(8, 'C D Bm Em C D7 G G', 'E5:1 G5:1 C6:1 | B5:1 A5:2 | D6:2 B5:1 | G5:2 E5:1 | C6:1.5 B5:.5 G5:1 | F#5:1 C5:1 D5:1 | G5:3 | r:1 D5:1 B4:1',
            đối='G4:3 | F#4:3 | F#4:2 A4:1 | B4:3 | G4:2 E4:1 | A4:3 | B4:1 D5:1 G5:1 | B5:3', dyn=.82),
          S(8, 'Em Bm C G/B Am7 D7 G G', 'B5:2 G5:1 | F#5:1 D5:2 | E5:1 C6:1 B5:1 | A5:1 G5:2 | C5:1 E5:1 A5:1 | F#5:2 A5:1 | B5:3 | r:3', dyn=.78)],
    end=S(4, 'C D7 G G', 'E5:1 G5:1 C6:1 | A5:1 F#5:1 D5:1 | G5:3 | r:3', dyn=.62))
