"""New Year 2027, round 5: «the road into 2027». Top-down drone shot; 2027 is painted on the asphalt ahead of the car
(the 7 in our orange), a worn, fading 2026 lies behind it. Winter (snowy pines) + classic (Bosphorus shore). 2160x2700.
usage: python3 ny27e.py <brand-kit dir> <out dir>"""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from ny27 import sv, F, D, ar, ink, halo, footer, K, W, H, O, N, AR_BLACK, AR_BOLD, KIT, logo, wash, LIGHT
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import numpy as np


def road_paint(cv, txt, cols, box, stretch=2.1, wear=0.0, seed=1):
    """road-marking numerals: elongated along the road, white/orange paint with grain and the asphalt showing through."""
    x0, y0, x1, y1 = [v*K for v in box]; f = ImageFont.truetype(os.path.join(KIT, 'fonts', 'Oxanium-800.ttf'), 400*K)
    tmp = Image.new('L', (8, 8)); td = ImageDraw.Draw(tmp)
    widths = [td.textbbox((0, 0), c, font=f, anchor='ls') for c in txt]; gap = 26*K
    tot = sum(b[2] - b[0] for b in widths) + gap*(len(txt) - 1); hgt = max(b[3] - b[1] for b in widths)
    layer = Image.new('RGBA', (round(tot), round(hgt)), (0, 0, 0, 0)); x = 0
    for c, b, col in zip(txt, widths, cols):
        m = Image.new('L', layer.size, 0); ImageDraw.Draw(m).text((x - b[0], hgt), c, font=f, fill=255, anchor='ls')
        layer.paste(Image.new('RGBA', layer.size, col + (255,)), (0, 0), m); x += b[2] - b[0] + gap
    tw, th = x1 - x0, (x1 - x0)*hgt/tot*stretch
    if th > y1 - y0: th = y1 - y0; tw = th/(hgt*stretch)*tot
    layer = layer.resize((round(tw), round(th)), Image.LANCZOS)
    rng = np.random.default_rng(seed); A = np.asarray(layer).astype(np.float32)
    grain = rng.random(A.shape[:2]); speck = np.asarray(Image.fromarray((grain > (0.985 if wear else 0.997)).astype(np.uint8)*255).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(1.5)))/255
    keep = np.clip((0.88 if wear else 0.97) + 0.03*rng.random(A.shape[:2]) - 0.7*speck, 0, 1)
    if wear:
        blot = np.asarray(Image.fromarray((rng.random((A.shape[0]//40 + 1, A.shape[1]//40 + 1))*255).astype(np.uint8)).resize(A.shape[1::-1], Image.BICUBIC))/255
        keep *= np.clip(1 - wear*(0.5 + blot), 0.05, 1)*0.6
    A[..., 3] *= keep*0.92
    lay = Image.fromarray(A.astype(np.uint8), 'RGBA').filter(ImageFilter.GaussianBlur(0.8*K))
    cv.alpha_composite(lay, (round((x0 + x1)/2 - tw/2), round(y0 + (y1 - y0 - th)/2)))
    return (y0 + (y1 - y0 - th)/2)/K, (y0 + (y1 - y0 + th)/2)/K


def design(name, road, car_top, car_bot):
    cv = Image.open(os.path.join(HERE, name)).convert('RGBA').resize((W*K, H*K), Image.LANCZOS)
    rx0, rx1 = road; m = 26
    t27, b27 = road_paint(cv, '2027', [(250, 250, 250)]*3 + [O], (rx0 + m, 330, rx1 - m, car_top - 34), seed=2)
    t26, b26 = road_paint(cv, '2026', [(250, 250, 250)]*4, (rx0 + m, car_bot + 40, rx1 - m, 1190), wear=0.75, seed=5)
    wash(cv, [(lambda y: np.clip(1 - y/300, 0, 1)**1.0*0.94, LIGHT), (lambda y: np.clip((y - 1200)/70, 0, 1)*0.94, LIGHT)])
    logo(cv)
    d = D(cv); f = F(AR_BLACK, 48); t = 'نهنئكم بحلول عام'; u, dn, w = ink(t, f)   # navy plate, orange corner (brand badge)
    pw, ph_ = w + 80, u + dn + 40; px, py = W/2 - pw/2, 186
    sh, sd = sv.layer(); sd.rectangle((px, py + 8, px + pw, py + ph_ + 8), fill=(10, 25, 45, 90)); cv.alpha_composite(sh.filter(ImageFilter.GaussianBlur(12*K)))
    d = D(cv); d.rectangle((px, py, px + pw, py + ph_), fill=N + (255,)); d.polygon([(px, py + ph_ - 26), (px, py + ph_), (px + 26, py + ph_)], fill=O + (255,))
    ar(d, (W/2, py + 20 + u), t, f, (255, 255, 255), 'ms'); u = ph_ - 10; dn = 0
    footer(cv, False)
    print(name, 'title 186 -', round(186 + u + 10), '| 2027', round(t27), '-', round(b27), '| 2026', round(t26), '-', round(b26))
    return cv


if __name__ == '__main__':
    out = sys.argv[2]; os.makedirs(out, exist_ok=True)
    design('top-snow.jpg', (300, 780), 640, 912).convert('RGB').save(os.path.join(out, 'ny27-road-winter.png'), optimize=True)
    design('top-sea.jpg', (292, 718), 728, 948).convert('RGB').save(os.path.join(out, 'ny27-road-classic.png'), optimize=True)
