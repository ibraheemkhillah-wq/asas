"""«حطّمنا الأسعار!» title mock-ups over the grey Clio office shot. usage: python3 smash_text.py -> smash-text-options.jpg"""
import os, math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import frames as Fm
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE)
W, H, OR, WH, NAVY = Fm.W, Fm.H, Fm.OR, Fm.WH, Fm.NAVY

def two_tone(size=132):
    """«حطّمنا» orange above «الأسعار!» white, both in the house outline style."""
    a = Fm.outline_text('حطّمنا', size, OR, stroke=9); b = Fm.outline_text('الأسعار!', size, WH, stroke=9)
    L = Image.new('RGBA', (max(a.width, b.width), a.height + b.height - 150), (0, 0, 0, 0))
    L.alpha_composite(a, ((L.width - a.width) // 2, 0)); L.alpha_composite(b, ((L.width - b.width) // 2, a.height - 150)); return L

def cracked(L, seed=4, gap=10):
    """Split the title along a jagged crack and push the two halves apart, like broken ice."""
    rng = np.random.default_rng(seed); w, h = L.size
    xs = np.linspace(-20, w + 20, 9); ys = h * 0.5 + rng.uniform(-h * 0.22, h * 0.22, len(xs))
    top = Image.new('L', (w, h), 0); ImageDraw.Draw(top).polygon([(0, 0), (w, 0)] + list(zip(xs[::-1], ys[::-1])), fill=255)
    A = np.asarray(L.split()[3]); t = np.asarray(top) > 0
    up = L.copy(); up.putalpha(Image.fromarray(np.where(t, A, 0).astype('uint8')))
    dn = L.copy(); dn.putalpha(Image.fromarray(np.where(~t, A, 0).astype('uint8')))
    out = Image.new('RGBA', (w + 40, h + 40), (0, 0, 0, 0))
    out.alpha_composite(up.rotate(-1.5, Image.BICUBIC), (14, 20 - gap)); out.alpha_composite(dn.rotate(1.2, Image.BICUBIC), (26, 20 + gap))
    d = ImageDraw.Draw(out)                                   # glints along the crack
    for x, y in zip(xs[1:-1:2], ys[1:-1:2]): Fm.sparkle(out, x + 20, y + 20, 22, (255, 255, 255))
    return out

def shards(fr, cx, cy, n=26, seed=2):
    rng = np.random.default_rng(seed); L = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    for _ in range(n):
        a = rng.uniform(0, 2 * math.pi); r = rng.uniform(120, 520); s = rng.uniform(10, 34)
        x, y = cx + math.cos(a) * r, cy + math.sin(a) * r * 0.6; ang = rng.uniform(0, math.pi)
        pts = [(x + s * math.cos(ang + k * 2.1) * rng.uniform(0.6, 1.2), y + s * math.sin(ang + k * 2.1) * rng.uniform(0.6, 1.2)) for k in range(3)]
        d.polygon(pts, fill=(225, 240, 255, 230), outline=(255, 255, 255, 255))
    fr.alpha_composite(L)

if __name__ == '__main__':
    bg = Image.open('src/office-clio24-grey-sunny.png').convert('RGBA').resize((W, H))
    A = bg.copy(); Fm.put(A, two_tone(), W / 2, 330)
    Bf = bg.copy(); shards(Bf, W / 2, 330); Fm.put(Bf, cracked(two_tone()), W / 2, 330)
    sheet = Image.new('RGB', (2200, 1960), (11, 14, 20)); sheet.paste(A.convert('RGB'), (20, 20)); sheet.paste(Bf.convert('RGB'), (1100, 20))
    d = ImageDraw.Draw(sheet); f = Fm.F(Fm.B.AR_BLACK, 40)
    d.text((570, 1900), 'A · نظيف', font=f, fill=WH, anchor='mm'); d.text((1650, 1900), 'B · مكسور كالجليد', font=f, fill=OR, anchor='mm', **Fm.AR)
    sheet.resize((1100, 980)).save('smash-text-options.jpg', quality=90); print('smash-text-options.jpg')
