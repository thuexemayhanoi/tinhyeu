"""Năm bản vui: đi chơi, trêu nhau, khoảnh khắc hài."""
from .kit import S, mus

mus('MUS-012', 'Xe Đạp Đôi', 'vui', 'Đi chơi, đạp xe, chạy nhảy ngoài trời', ('cheerful upbeat folk music, glockenspiel and strummed guitar with claps', 'upbeat cheerful acoustic folk with strumming guitar, claps and glockenspiel'),
    key='Rê trưởng', bpm=128, tags=('guitar', 'vỗ tay'),
    voices={'hát': ('glock', 0, .12, -14), 'hai': ('whistle', -4, -.1, -14), 'đệm': ('steel', 0, -.2, -22), 'trầm': ('bass', -1, 0, -30), 'trống': ('kit_phong', -5, 0, -18)},
    base={'đệm': 'strum', 'trầm': 'b13', 'trống': 'folk'}, registers={'đệm': (48, 64)},
    intro=S(4, 'D G D A', bỏ='trống trầm', dyn=.65),
    body=[S(8, 'D G D A Bm G A D', 'F#5:.5 A5:.5 F#5:.5 E5:.5 D5:1 A4:1 | B4:.5 D5:.5 G5:1 F#5:.5 E5:.5 D5:1 | F#5:.5 A5:.5 F#5:.5 E5:.5 D5:1 F#5:1 | E5:2 A5:1 r:1 | '
            'D6:.5 C#6:.5 B5:1 F#5:1 B5:1 | B5:.5 A5:.5 G5:1 D5:1 G5:1 | F#5:.5 G5:.5 A5:1 E5:1 C#5:1 | D5:2 r:2', dyn=.72),
          S(8, 'G A F#m Bm G A D D', 'B5:1 D6:.5 B5:.5 G5:1 r:1 | C#6:1 E6:.5 C#6:.5 A5:1 r:1 | A5:.5 C#6:.5 A5:.5 F#5:.5 C#5:2 | D5:.5 F#5:.5 B5:1 A5:.5 F#5:.5 D5:1 | '
            'G5:1 B5:1 D6:1 B5:1 | A5:1 E5:.5 A5:.5 C#6:1 E6:1 | D6:2 A5:1 F#5:1 | D5:1 r:3', hai='G5:4 | A5:4 | F#5:4 | D5:2 F#5:2 | B5:4 | C#6:4 | D6:4 | r:4', dyn=.82)],
    end=S(2, 'A D', 'C#5:.5 E5:.5 A5:1 C#6:1 E6:1 | D6:2 r:2', dyn=.75))

mus('MUS-013', 'Chợ Đêm Rộn Ràng', 'vui', 'Đi chợ đêm, ăn vặt, phố lồng đèn', ('groovy fun funk music, marimba and electric piano', 'groovy light funk with electric piano, bass and marimba, fun city night'),
    key='La trưởng', bpm=104, tags=('funk nhẹ', 'phố'),
    voices={'hát': ('marimba', 1, .12, -17), 'đệm': ('epiano', -2, -.2, -20), 'gảy': ('jazzgtr', -7, .3, -20), 'trầm': ('fbass', 1, 0, -40), 'trống': ('kit', -3, 0, -20)},
    base={'đệm': 'ep4', 'gảy': 'chug', 'trầm': 'boct', 'trống': 'pop'}, registers={'gảy': (52, 67)},
    intro=S(2, 'Bm7 E7', bỏ='đệm', dyn=.68),
    body=[S(8, 'Bm7 E7 Amaj7 F#m7 Bm7 E7 Amaj7 F#m7', 'B4:.5 D5:.5 F#5:.5 A5:1 F#5:.5 D5:1 | E5:.5 G#5:.5 B5:1 G#5:.5 E5:1.5 | C#5:.5 E5:.5 A5:.5 G#5:1 E5:.5 C#5:1 | A4:.5 C#5:.5 F#5:1 r:2 | '
            'F#5:1 D5:.5 F#5:1 A5:.5 B5:1 | G#5:1.5 E5:.5 B4:1 D5:1 | C#5:1 E5:.5 A5:1.5 G#5:1 | F#5:1 r:3', dyn=.76),
          S(8, 'Dmaj7 E7 C#m7 F#m7 Dmaj7 E7 Amaj7 Amaj7', 'A5:1.5 F#5:.5 D5:1 F#5:1 | B5:1.5 G#5:.5 E5:2 | G#5:.5 B5:.5 E5:1 C#5:1 E5:1 | F#5:1 A5:1 C#6:2 | '
            'D6:1 C#6:.5 A5:.5 F#5:1 A5:1 | G#5:1 B5:.5 D6:.5 B5:1 G#5:1 | A5:3 r:1 | r:4', dyn=.82)],
    end=S(2, 'E7 Amaj7', 'D5:.5 E5:.5 G#5:1 B5:1 D6:1 | C#6:1 A5:1 r:2', dyn=.75))

mus('MUS-014', 'Công Viên Thứ Bảy', 'vui', 'Cuối tuần thong thả, dắt nhau đi dạo, chụp ảnh', ('playful swing jazz music, accordion and walking bass', 'swing jazz with accordion, walking bass and brushes, playful french cafe'),
    key='Fa trưởng', bpm=136, tags=('swing', 'accordion'), swing=1.,
    voices={'hát': ('accordion', 0, .1, -16), 'đệm': ('piano', -4, -.2, -18), 'trầm': ('bass', 0, 0, -28), 'trống': ('kit_choi', -5, .05, -18)},
    base={'đệm': 'offbeat', 'trầm': 'bwalk', 'trống': 'swing'},
    intro=S(4, 'F D7 Gm7 C7', dyn=.62),
    body=[S(8, 'F D7 Gm7 C7 F D7 Gm7 C7', 'C5:1 A4:.5 C5:.5 F5:1 A5:1 | F#5:1 A5:1 D5:2 | Bb4:.5 D5:.5 G5:1 F5:1 D5:1 | E5:1 G5:1 Bb5:1 G5:1 | A5:1.5 F5:.5 C5:1 F5:1 | '
            'A5:1 F#5:1 D5:1 C5:1 | Bb4:1 D5:1 G5:1 F5:1 | E5:1 G5:1 C5:2', dyn=.72),
          S(8, 'Bbmaj7 C7 Am7 D7 Gm7 C7 F F', 'D5:1 F5:.5 A5:.5 Bb5:2 | G5:1 E5:.5 G5:.5 C6:2 | C6:1 A5:1 G5:1 E5:1 | F#5:2 A5:1 D5:1 | Bb5:1 G5:.5 D5:.5 F5:2 | '
            'E5:1 G5:1 Bb5:1 E5:1 | F5:2 C5:1 A4:1 | F4:2 r:2', dyn=.8)],
    end=S(3, 'Gm7 C7 F', 'Bb5:1 A5:1 G5:1 D5:1 | E5:1 G5:.5 E5:.5 C5:2 | F5:2 r:2', dyn=.72))

mus('MUS-015', 'Nhảy Dưới Mưa', 'vui', 'Cảnh phấn khích, nhảy cẫng, chạy tới ôm nhau', ('happy upbeat synth pop dance music, synthesizer and piano', 'bright happy synth pop dance music, upbeat'),
    key='Mi trưởng', bpm=112, tags=('synth pop', 'nhảy'),
    voices={'hát': ('square', 1.5, .06, -15), 'đệm': ('piano', -3, -.18, -20), 'lấp': ('celesta', -8, .3, -13), 'trầm': ('fbass', 0, 0, -40), 'nền': ('warm', -7, 0, -14), 'trống': ('kit', -2, 0, -22)},
    base={'đệm': 'pulse4', 'lấp': 'tick', 'trầm': 'boct', 'nền': 'hold', 'trống': 'four'}, registers={'lấp': (52, 71)},
    intro=S(2, 'C#m A', bỏ='trống trầm', dyn=.65),
    body=[S(8, 'E B C#m A E B C#m A', 'G#5:.5 B5:.5 E5:1 G#5:.5 F#5:.5 E5:1 | F#5:1.5 D#5:.5 B4:2 | E5:.5 G#5:.5 C#6:1 B5:.5 G#5:.5 E5:1 | C#5:.5 E5:.5 A5:1 G#5:.5 F#5:.5 E5:1 | '
            'G#5:1 r:.5 G#5:.5 B5:1 E6:1 | D#6:1.5 B5:.5 F#5:2 | E5:.5 G#5:.5 C#6:1 E6:1 C#6:1 | C#6:1 A5:1 E5:2', bỏ='lấp', dyn=.74),
          S(8, 'A B G#m C#m A B E E', 'C#6:1 A5:.5 C#6:.5 E6:2 | D#6:1 B5:.5 D#6:.5 F#5:2 | B5:1 G#5:.5 B5:.5 D#6:1 B5:1 | C#6:1.5 G#5:.5 E5:2 | E5:.5 A5:.5 C#6:1 B5:1 A5:1 | '
            'F#5:.5 B5:.5 D#6:1 C#6:1 B5:1 | B5:.5 G#5:.5 E5:3 | r:4', dyn=.84)],
    end=S(2, 'B E', 'D#5:.5 F#5:.5 B5:1 D#6:1 F#6:1 | E6:2 r:2', dyn=.76))

mus('MUS-016', 'Gấu Bông Đi Lạc', 'vui', 'Tình huống dở khóc dở cười, dỗi yêu, rón rén', ('funny sneaky cartoon music, bassoon and pizzicato strings', 'playful comedic pizzicato strings and bassoon, sneaky funny cartoon music'),
    key='Đô trưởng', bpm=106, tags=('hài', 'pizzicato'),
    voices={'hát': ('bassoon', 1, .1, -18), 'đệm': ('pizz', 0, -.2, -17), 'trầm': ('pizz', 0, .05, -18), 'đối': ('marimba', -4, .28, -17), 'trống': ('kit_choi', -10, 0, -18)},
    base={'đệm': 'chug', 'trầm': 'b13', 'trống': 'toc'},
    intro=S(2, 'C G7', bỏ='trống', dyn=.62),
    body=[S(8, 'C F G C Am D7 G7 C', 'G4:.5 r:.5 E4:.5 G4:.5 C5:.5 r:.5 G4:1 | A4:.5 r:.5 F4:.5 A4:.5 C5:1 r:1 | B4:.5 D5:.5 B4:.5 G4:.5 F4:.5 r:.5 D4:1 | E4:1 G4:1 r:2 | '
            "C5:.5 r:.5 A4:.5 C5:.5 E5:.5 r:.5 C5:1 | D5:.5 C5:.5 A4:.5 F#4:.5 D4:1 r:1 | G4:.5 B4:.5 D5:.5 F5:.5 D5:1 B4:1 | C5:1 r:3",
            đối='r:4 | r:3 A5:.5 C6:.5 | r:4 | r:2 E5:.5 G5:.5 C6:1 | r:4 | r:3 A5:.5 F#5:.5 | r:4 | r:1 G5:.5 E5:.5 C5:1 r:1', dyn=.72),
          S(8, 'F C/E D7 G F C/E G7 C', 'A4:.5 C5:.5 F5:1 r:.5 C5:.5 A4:1 | G4:.5 C5:.5 E5:1 r:.5 C5:.5 G4:1 | F#4:.5 A4:.5 D5:.5 C5:.5 A4:1 F#4:1 | G4:1 B4:1 G4:1 r:1 | '
            'A4:.5 C5:.5 F5:1 A5:1 F5:1 | E5:.5 r:.5 C5:.5 r:.5 G4:1 r:1 | B4:.5 D5:.5 F5:.5 D5:.5 B4:.5 G4:.5 F4:1 | E4:.5 r:.5 C5:1 r:2', dyn=.8)],
    end=S(2, 'G7 C', 'D5:.5 B4:.5 G4:.5 F4:.5 D4:1 B3:1 | C4:1 r:.5 C5:.5 r:2', bỏ='trống', dyn=.7))
