"""Optimize large photos: trim rounded white corners and resize/compress."""
import os
from PIL import Image

D = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'assets', 'img')
TARGETS = ['hero1', 'hero2', 'hero3', 'hero4', 'prog2-face', 'prog2-body', 'prog2-total',
           'prog2-slim', 'prog2-maternity', 'prog2-wedding', 'event-bg']
for n in TARGETS:
    p = os.path.join(D, n + '.webp')
    im = Image.open(p).convert('RGB')
    w, h = im.size
    c = im.getpixel((1, 1))
    # rounded-corner frame -> corner pixel is near white while inner is not
    inner = im.getpixel((w // 20, h // 20))
    if sum(c) > 740 and abs(sum(c) - sum(inner)) > 20:
        m = int(w * 0.025)
        im = im.crop((m, m, w - m, h - m))
        print(n, 'trimmed corners')
    if im.width > 1920:
        im = im.resize((1920, round(im.height * 1920 / im.width)), Image.LANCZOS)
    before = os.path.getsize(p)
    im.save(p, 'WEBP', quality=80, method=6)
    print(n, im.size, before, '->', os.path.getsize(p))
