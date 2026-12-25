"""Sáu bản ngọt ngào: những lúc yên bình, tán tỉnh, ở cạnh nhau."""
from .kit import S, mus

mus('MUS-001', 'Nắng Trên Vai', 'ngọt ngào', 'Hai người ngồi cạnh nhau ngoài trời, cảnh mở đầu yên bình', ('sweet romantic folk music, flute and acoustic guitar', 'gentle acoustic guitar and flute, warm sweet romantic folk music'),
    key='Sol trưởng', bpm=82, tags=('guitar', 'sáo'), low=0.,
    voices={'hát': ('flute', 1, .08, -13), 'đệm': ('guitar', 0, -.18, -18), 'trầm': ('bass', -3, 0, -26), 'nền': ('strings', -9, .1, -10)},
    base={'đệm': 'travis', 'trầm': 'b13', 'nền': 'hold'},
    intro=S(2, 'G Cadd9', bỏ='trầm nền', dyn=.55),
    body=[S(8, 'G D/F# Em7 Cmaj7 G D/F# Cadd9 D', 'r:1 B4:.5 D5:.5 G5:1.5 F#5:.5 | E5:1 D5:.5 A4:.5 D5:2 | r:.5 G4:.5 B4:.5 D5:.5 E5:1.5 D5:.5 | C5:1 B4:.5 C5:.5 E5:2 | '
            'r:1 B4:.5 D5:.5 G5:1 A5:1 | F#5:1.5 E5:.5 D5:2 | E5:.5 D5:.5 C5:1 E5:1 G5:1 | F#5:1 E5:.5 F#5:.5 D5:2', bỏ='nền', dyn=.62),
          S(8, 'Em7 Bm7 Cmaj7 G Am7 Bm7 C D', 'B5:1.5 G5:.5 E5:2 | A5:1.5 F#5:.5 D5:2 | G5:1 E5:.5 G5:.5 B5:2 | B5:.5 A5:.5 G5:1 D5:2 | '
            'C5:.5 D5:.5 E5:1 G5:1 A5:1 | F#5:1.5 D5:.5 B4:2 | E5:1 G5:1 C6:1.5 B5:.5 | A5:3 r:1', dyn=.76)],
    end=S(3, 'Cmaj7 D G', 'E5:1 D5:1 C5:1 E5:1 | D5:2 A4:1 B4:1 | G4:4', dyn=.6))

mus('MUS-002', 'Kẹo Bông', 'ngọt ngào', 'Chạm mắt lần đầu, quà nhỏ, những khoảnh khắc đáng yêu', ('cute playful waltz music, music box and pizzicato strings', 'music box waltz, cute sweet lullaby'),
    key='Đô trưởng', bpm=112, meter=3, tags=('hộp nhạc', 'valse'), high=-2.,
    voices={'hát': ('musicbox', 2, .05, -11), 'đệm': ('pizz', -4, -.2, -14), 'nền': ('strings', -8, .15, -9), 'đối': ('celesta', -5, .3, -10)},
    base={'đệm': 'waltz', 'nền': 'hold'}, registers={'đệm': (43, 60)},
    intro=S(4, 'C Am F G', bỏ='nền', dyn=.55),
    body=[S(8, 'C G/B Am Em F C/E Dm7 G', 'E5:1 G5:1 C6:1 | B5:2 G5:1 | A5:1 E5:1 C5:1 | B4:2 G4:1 | A4:1 C5:1 F5:1 | E5:2 G5:1 | F5:1 D5:1 A4:1 | B4:3', bỏ='nền', dyn=.62),
          S(8, 'F G Em Am F G C C', 'C6:1.5 A5:.5 F5:1 | B5:1.5 G5:.5 D5:1 | G5:1 B5:1 E6:1 | C6:2 r:1 | A5:.5 B5:.5 C6:1 A5:1 | D6:2 B5:1 | C6:3 | r:1 G5:1 E5:1',
            đối='r:2 A4:1 | r:2 G4:1 | r:2 G4:1 | E5:1 A4:1 C5:1 | r:3 | r:1 G4:1 B4:1 | E5:1 G5:1 E5:1 | C5:3', dyn=.76)],
    end=S(4, 'F G C C', 'A5:1 F5:1 C5:1 | D5:1 B4:1 G4:1 | C5:3 | r:3', dyn=.58))

mus('MUS-003', 'Góc Quán Quen', 'ngọt ngào', 'Hẹn hò quán cà phê, trò chuyện nhẹ', ('cozy lofi hip hop music, jazz guitar and electric piano', 'chill lofi hip hop beat with electric piano and jazz guitar, cozy cafe'),
    key='Fa trưởng', bpm=74, tags=('lofi', 'quán cà phê'), swing=1., high=-3.,
    voices={'hát': ('jazzgtr', 1, .12, -15), 'đệm': ('epiano', 0, -.15, -16), 'trầm': ('fbass', -1, 0, -40), 'trống': ('kit_phong', -4, 0, -20), 'bụi': ('bui', -20, 0, -60)},
    base={'đệm': 'ep4', 'trầm': 'blofi', 'trống': 'lofi', 'bụi': 'suốt'},
    intro=S(2, 'Bbmaj7 C7', bỏ='trống trầm', dyn=.6),
    body=[S(8, 'Bbmaj7 Am7 Gm7 C7 Bbmaj7 Am7 Dm7 C7', 'r:1.5 A4:.5 D5:.5 F5:.5 A5:1 | G5:1.5 E5:.5 C5:2 | r:1 Bb4:.5 D5:.5 F5:1 G5:1 | E5:3 r:1 | '
            'r:1.5 D5:.5 F5:.5 A5:.5 C6:1 | G5:1 A5:1 E5:2 | F5:1.5 E5:.5 D5:1 A4:1 | C5:2.5 r:1.5', dyn=.68),
          S(8, 'Gm7 Am7 Bbmaj7 C7 Gm7 Am7 Bbmaj7 C7', 'D5:.5 F5:.5 Bb5:1 A5:1 F5:1 | E5:2 r:.5 C5:.5 E5:.5 G5:.5 | F5:1.5 D5:.5 A4:2 | Bb4:1 G4:1 E5:2 | '
            'Bb5:1 A5:.5 G5:.5 D5:2 | C6:1.5 A5:.5 E5:2 | D5:1 F5:1 A5:1 G5:1 | G5:2 E5:1 r:1', trống='lofi2', dyn=.74)],
    end=S(3, 'Bbmaj7 C7 Fmaj7', 'D5:1 F5:1 A5:2 | G5:2 E5:2 | F5:4', bỏ='trống', dyn=.6))

mus('MUS-004', 'Thư Tay Màu Hồng', 'ngọt ngào', 'Viết thư, đọc thư, lời tỏ tình chậm rãi', ('tender romantic ballad music, piano and cello', 'tender romantic solo piano ballad with cello'),
    key='Rê trưởng', bpm=70, tags=('piano', 'cello'),
    voices={'hát': ('piano', 2, .05, -13), 'đệm': ('piano', -4, -.12, -14), 'đối': ('cello', -3, .2, -10)},
    base={'đệm': 'arp4'}, registers={'đệm': (38, 57)},
    intro=S(2, 'D G', dyn=.5),
    body=[S(8, 'D A/C# Bm F#m G D/F# Em7 A', 'F#5:2 A5:1 D5:1 | E5:2.5 C#5:.5 A4:1 | D5:1.5 E5:.5 F#5:2 | A5:1 F#5:1 C#5:2 | B4:1 D5:1 G5:1.5 F#5:.5 | F#5:1 E5:1 D5:2 | '
            'G5:1.5 F#5:.5 E5:1 B4:1 | C#5:2 E5:2', dyn=.64),
          S(8, 'Bm G D A Bm G Em7 A', 'D6:1.5 C#6:.5 B5:2 | B5:1 A5:.5 G5:.5 D5:2 | A5:1.5 F#5:.5 D5:2 | E5:1 A5:1 C#6:2 | D6:1 B5:1 F#5:1 B5:1 | G5:1.5 A5:.5 B5:2 | '
            'G5:1 F#5:1 E5:1 G5:1 | E5:3 r:1', đối='F#3:4 | G3:2 B3:2 | A3:3 F#3:1 | E3:2 C#4:2 | D4:4 | B3:2 G3:2 | E3:2 G3:2 | A3:4', dyn=.8)],
    end=S(3, 'G A D', 'B4:1 D5:1 G5:2 | E5:1 C#5:1 A4:2 | D5:4', dyn=.56))

mus('MUS-005', 'Dưới Giàn Hoa Giấy', 'ngọt ngào', 'Dạo phố, hẹn hò buổi chiều, không khí dịu và duyên', ('relaxed romantic bossa nova music, clarinet and nylon guitar', 'soft bossa nova with nylon guitar and clarinet, relaxed romantic'),
    key='La trưởng', bpm=122, tags=('bossa nova', 'clarinet'),
    voices={'hát': ('clarinet', 1, .1, -14), 'đệm': ('guitar', 0, -.2, -20), 'trầm': ('bass', -1, 0, -30), 'trống': ('kit_choi', -7, .1, -18), 'nền': ('vibes', -8, .28, -12)},
    base={'đệm': 'bossa', 'trầm': 'bbossa', 'trống': 'bossa', 'nền': 'hold'}, registers={'nền': (43, 67)},
    intro=S(4, 'Amaj7 F#m7 Bm7 E7', bỏ='nền', dyn=.6),
    body=[S(8, 'Amaj7 Amaj7 Bm7 E7 Amaj7 F#m7 Bm7 E7', 'r:1 C#5:1.5 E5:.5 G#5:1 | F#5:1.5 E5:.5 C#5:2 | r:1 D5:1.5 F#5:.5 A5:1 | G#5:1.5 F#5:.5 E5:2 | '
            'r:.5 E5:1 C#5:.5 B4:1 A4:1 | C#5:2.5 A4:.5 F#4:1 | B4:1.5 C#5:.5 D5:1 F#5:1 | E5:3 r:1', bỏ='nền', dyn=.68),
          S(8, 'Dmaj7 C#m7 Bm7 Amaj7 Dmaj7 C#m7 Bm7 E7', 'F#5:1.5 A5:.5 C#6:2 | B5:1.5 G#5:.5 E5:2 | D5:1.5 F#5:.5 A5:2 | G#5:2.5 r:1.5 | '
            'A5:1 F#5:1.5 D5:1.5 | G#5:1 E5:1.5 C#5:1.5 | F#5:1 D5:1 B4:1 D5:1 | E5:2 G#4:1 B4:1', dyn=.76)],
    end=S(3, 'Bm7 E7 Amaj7', 'D5:1.5 F#5:.5 A5:2 | G#5:1 F#5:1 E5:2 | C#5:4', bỏ='nền', dyn=.62))

mus('MUS-006', 'Ly Kem Hai Thìa', 'ngọt ngào', 'Đút kem, chọc má, trêu nhau vui vẻ', ('cute happy folk music, whistling and ukulele', 'cute happy ukulele and whistling tune'),
    key='Fa trưởng', bpm=96, tags=('ukulele', 'huýt sáo'),
    voices={'hát': ('whistle', 0, .05, -15), 'đệm': ('guitar', 0, -.2, -22), 'trầm': ('bass', -2, 0, -30), 'đối': ('glock', -8, .3, -13), 'trống': ('kit_phong', -9, 0, -18)},
    base={'đệm': 'uke', 'trầm': 'b13', 'trống': 'folk'}, registers={'đệm': (55, 70)},
    intro=S(2, 'F C', bỏ='trống trầm', dyn=.6),
    body=[S(8, 'F Dm Bb C F Dm Gm C', 'C5:.5 F5:.5 A5:1 G5:.5 F5:.5 C5:1 | D5:.5 F5:.5 A5:1 r:1 A5:.5 G5:.5 | F5:1 D5:.5 F5:.5 Bb5:1 A5:1 | G5:2 r:2 | '
            'C5:.5 F5:.5 A5:1 C6:.5 A5:.5 F5:1 | A5:1 F5:.5 D5:.5 r:2 | Bb4:.5 D5:.5 G5:1 F5:1 D5:1 | E5:1 G5:.5 E5:.5 C5:2',
            đối='r:4 | r:2 D6:.5 F6:.5 r:1 | r:4 | r:2 C6:.5 E6:.5 G6:1 | r:4 | r:2 A5:.5 D6:.5 F6:1 | r:4 | r:4', dyn=.68),
          S(8, 'Bb C Am Dm Bb C F F', 'D5:1 F5:.5 Bb5:.5 D6:2 | C6:1 G5:.5 E5:.5 G5:2 | E5:1 A5:.5 C6:.5 E6:1 C6:1 | A5:1.5 F5:.5 D5:2 | '
            'D5:.5 F5:.5 Bb5:1 A5:1 G5:1 | E5:.5 G5:.5 C6:1 Bb5:.5 A5:.5 G5:1 | A5:3 r:1 | r:1 F5:.5 r:.5 C5:.5 r:.5 F5:1',
            đối='r:2 F6:.5 D6:.5 r:1 | r:2 E6:.5 C6:.5 r:1 | r:4 | r:4 | r:4 | r:4 | r:2 C6:.5 F6:.5 A6:1 | r:4', dyn=.78)],
    end=S(2, 'C F', 'E5:.5 G5:.5 Bb5:1 A5:1 G5:1 | F5:2 r:2', bỏ='trống', dyn=.66))
