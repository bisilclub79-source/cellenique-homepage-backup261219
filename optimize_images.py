"""Optimize large hero/program WebP photos in common/images: trim rounded white corners and resize/compress."""
import pathlib
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parent
TARGETS = [
    ('hero', 'hero1'),
    ('hero', 'hero2'),
    ('hero', 'hero3'),
    ('hero', 'hero4'),
    ('hero', 'event-bg'),
    ('programs', 'prog2-face'),
    ('programs', 'prog2-body'),
    ('programs', 'prog2-total'),
    ('programs', 'prog2-slim'),
    ('programs', 'prog2-maternity'),
    ('programs', 'prog2-wedding'),
]

for bucket, name in TARGETS:
    p = ROOT / 'common' / 'images' / bucket / f'{name}.webp'
    im = Image.open(p).convert('RGB')
    w, h = im.size
    c = im.getpixel((1, 1))
    inner = im.getpixel((w // 20, h // 20))
    if sum(c) > 740 and abs(sum(c) - sum(inner)) > 20:
        m = int(w * 0.025)
        im = im.crop((m, m, w - m, h - m))
        print(name, 'trimmed corners')
    if im.width > 1920:
        im = im.resize((1920, round(im.height * 1920 / im.width)), Image.LANCZOS)
    before = p.stat().st_size
    im.save(p, 'WEBP', quality=80, method=6)
    print(name, im.size, before, '->', p.stat().st_size)
