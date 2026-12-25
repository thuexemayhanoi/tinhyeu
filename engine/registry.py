"""Sổ đăng ký tài sản: mỗi ID một mục, file nguồn thật, giấy phép, nhóm. Gọi `get(ID)` là dùng được ngay trong engine."""
import hashlib
import importlib
import json
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GROUPS = {'CHR': ('characters', 2), 'MOT': ('motions', 40), 'EXP': ('expressions', 24), 'BG': ('backgrounds', 20), 'PRP': ('props', 24),
          'CAM': ('camera', 12), 'VOX': ('voices', 6), 'MUS': ('music', 30), 'SFX': ('sfx', 40)}
OWN = 'Tự sáng tác cho dự án Tình Yêu; © chủ dự án, dùng thương mại được'
_ALL, _LOADED = {}, set()


@dataclass
class Asset:
    id: str
    name: str
    group: str
    body: object
    source: str
    tags: tuple = ()
    use: str = ''
    license: str = OWN
    origin: str = 'Vẽ và lập trình trong repo này'
    extra: dict = field(default_factory=dict)

    @property
    def kind(self):
        return self.id.split('-')[0]

    @property
    def path(self):
        return ROOT / self.source


def asset(id, name, *, group, tags=(), use='', license=OWN, origin='Vẽ và lập trình trong repo này', src=None, **extra):
    if not re.fullmatch(r'(%s)-\d{3}' % '|'.join(GROUPS), id):
        raise ValueError(f'mã sai: {id}')

    def keep(body):
        fr = sys._getframe(1)
        while Path(fr.f_globals['__file__']).stem.startswith('kit'):      # hàm rút gọn trong kit.py không phải nguồn của tài sản
            fr = fr.f_back
        file = src or fr.f_globals['__file__']
        if id in _ALL and _ALL[id].source != str(Path(file).resolve().relative_to(ROOT)):
            raise ValueError(f'trùng mã {id}')
        _ALL[id] = Asset(id, name, group, body, str(Path(file).resolve().relative_to(ROOT)), tuple(tags), use, license, origin, extra)
        return body
    return keep


def load(kind):
    if kind in _LOADED:
        return
    _LOADED.add(kind)
    d = GROUPS[kind][0]
    for f in sorted((ROOT / 'assets' / d).glob(f'{kind.lower()}_*.py')):
        importlib.import_module(f'assets.{d}.{f.stem}')


def get(id):
    kind = id.split('-')[0]
    if kind not in GROUPS:
        raise KeyError(f'nhóm lạ: {id}')
    load(kind)
    if id not in _ALL:
        raise KeyError(f'chưa có tài sản {id}')
    return _ALL[id]


def ids(kind=None):
    for k in ([kind] if kind else GROUPS):
        load(k)
    return sorted((i for i in _ALL if kind is None or i.startswith(kind + '-')), key=lambda i: (list(GROUPS).index(i.split('-')[0]), i))


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def engine_sha():
    h = hashlib.sha256()
    for f in sorted((ROOT / 'engine').rglob('*.py')):
        h.update(f.read_bytes())
    return h.hexdigest()


def fingerprint(id, extra=''):
    """Khóa cache: nguồn tài sản + engine liên quan. Đổi một trong hai là cache cũ hết hiệu lực."""
    a = get(id)
    audio = a.kind in ('VOX', 'MUS', 'SFX')
    h = hashlib.sha256((id + sha(a.path) + extra).encode())
    for f in sorted((ROOT / 'engine').rglob('*.py')):
        if ('audio' in f.parts) == audio and f.name not in ('mix.py', 'film.py', 'stage3d.py'):    # khâu ghép phim không làm đổi tài sản
            h.update(f.read_bytes())
    for f in a.extra.get('files', ()):
        h.update((ROOT / f).read_bytes())
    for f in sorted(a.path.parent.glob('kit*.py')):
        h.update(f.read_bytes())
    return h.hexdigest()[:16]


def dump(id):
    a = get(id)
    return dict(id=a.id, name=a.name, group=a.group, source=a.source, source_sha256=sha(a.path), license=a.license, origin=a.origin,
                tags=list(a.tags), use=a.use, **{k: v for k, v in a.extra.items() if isinstance(v, (str, int, float, bool, list, tuple, dict))})


def write_json(path, data):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=1, sort_keys=False) + '\n', 'utf-8')
