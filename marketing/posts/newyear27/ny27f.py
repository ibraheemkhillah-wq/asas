"""New Year 2027 - approved concept (winter, top-down road), professional pass. 2160x2700.
Road-marking numerals: Inter ExtraBold, elongated x2.6 along the road like real carriageway lettering; thermoplastic
paint lit by the asphalt underneath (texture shows through), slightly rough edges. 2026 behind the car is worn
and scuffed along the wheel paths. usage: python3 ny27f.py <brand-kit dir> <out dir>"""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from ny27 import sv, F, D, ar, ink, footer, K, W, H, O, N, AR_BLACK, logo, wash, LIGHT
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from scipy.ndimage import gaussian_filter, map_coordinates
import numpy as np
FONT = '/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf'


def marking(txt, cols, width, stretch=2.6, gap=0.10):
    f = ImageFont.truetype(FONT, 400*K); td = ImageDraw.Draw(Image.new('L', (8, 8)))
    bbs = [td.textbbox((0, 0), c, font=f, anchor='ls') for c in txt]; g = 400*K*gap
    tot = sum(b[2] - b[0] for b in bbs) + g*(len(txt) - 1); hgt = max(-b[1] for b in bbs)
    rgb = Image.new('RGB', (round(tot), round(hgt)), cols[0]); a = Image.new('L', rgb.size, 0); x = 0
    for c, b, col in zip(txt, bbs, cols):
        m = Image.new('L', rgb.size, 0); ImageDraw.Draw(m).text((x - b[0], hgt), c, font=f, fill=255, anchor='ls')
        rgb.paste(col, (0, 0), m.filter(ImageFilter.MaxFilter(9)) if col != cols[0] else m); a.paste(255, (0, 0), m); x += b[2] - b[0] + g
    th = round(width*hgt/tot*stretch)
    return rgb.resize((round(width), th), Image.LANCZOS), a.resize((round(width), th), Image.LANCZOS)


def lay_paint(cv, rgb, a, cx, cy, worn=0.0, wheel_x=(), seed=1):
    w, h = rgb.size; x0, y0 = round(cx - w/2), round(cy - h/2)
    base = np.asarray(cv.crop((x0, y0, x0 + w, y0 + h)).convert('RGB')).astype(np.float32)
    L = base.mean(-1); tex = (L - gaussian_filter(L, 6)) / 255                       # asphalt grain under the paint
    rng = np.random.default_rng(seed); A = np.asarray(a).astype(np.float32)/255
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)                                  # rough paint edges
    jx = gaussian_filter(rng.normal(0, 1, (h, w)), 2)*3.0; jy = gaussian_filter(rng.normal(0, 1, (h, w)), 2)*3.0
    A = map_coordinates(A, [yy + jy, xx + jx], order=1)
    P = np.asarray(rgb).astype(np.float32)
    lit = np.clip(0.93 + tex[..., None]*2.6, 0.75, 1.05)
    P = P*lit
    keep = 0.96 - np.clip(-tex*4, 0, 0.35)                                          # pits in the asphalt stay dark
    if worn:
        blot = gaussian_filter(rng.random((h, w)), 14); blot = (blot - blot.min())/(blot.max() - blot.min())
        keep = keep*np.clip(1 - worn*(0.35 + 0.9*blot), 0.0, 1)
        for wx in wheel_x:                                                            # scuffed along the wheel paths
            keep *= 1 - 0.75*np.exp(-0.5*((xx - (wx*K - x0))/(22*K))**2)
        keep *= 0.62
    out = np.dstack([P, np.clip(A*keep, 0, 1)*255]).clip(0, 255).astype(np.uint8)
    cv.alpha_composite(Image.fromarray(out, 'RGBA').filter(ImageFilter.GaussianBlur(0.6*K)), (x0, y0))
    return y0/K, (y0 + h)/K


def design():
    cv = Image.open(os.path.join(HERE, 'top-snow.jpg')).convert('RGBA').resize((W*K, H*K), Image.LANCZOS)
    WHITE = (246, 247, 248); OR = (238, 132, 66)
    rx0, rx1 = 300, 780; inner = (rx1 - rx0) - 70
    rgb, a = marking('2027', [WHITE]*3 + [OR], inner*K)
    t27, b27 = lay_paint(cv, rgb, a, (rx0 + rx1)/2*K, (330 + 620)/2*K, seed=3)
    rgb, a = marking('2026', [WHITE]*4, inner*K)
    t26, b26 = lay_paint(cv, rgb, a, (rx0 + rx1)/2*K, (950 + 1215)/2*K, worn=0.55, wheel_x=(605, 690), seed=7)
    wash(cv, [(lambda y: np.clip(1 - y/300, 0, 1)*0.94, LIGHT), (lambda y: np.clip((y - 1215)/60, 0, 1)*0.95, LIGHT)])
    logo(cv)
    d = D(cv); f = F(AR_BLACK, 48); t = 'نهنئكم بحلول عام'; u, dn, w = ink(t, f)
    pw, ph_ = w + 84, u + dn + 40; px, py = W/2 - pw/2, 184
    sh, sd = sv.layer(); sd.rectangle((px, py + 10, px + pw, py + ph_ + 10), fill=(10, 25, 45, 80)); cv.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14*K)))
    d = D(cv); d.rectangle((px, py, px + pw, py + ph_), fill=N + (255,))
    d.polygon([(px, py + ph_ - 26), (px, py + ph_), (px + 26, py + ph_)], fill=O + (255,))
    ar(d, (W/2, py + 20 + u), t, f, (255, 255, 255), 'ms')
    footer(cv, False)
    print('plate', py, '-', round(py + ph_), '| 2027', round(t27), '-', round(b27), '| 2026', round(t26), '-', round(b26))
    return cv


if __name__ == '__main__':
    out = sys.argv[2]; os.makedirs(out, exist_ok=True)
    design().convert('RGB').save(os.path.join(out, 'ny27-final-winter.png'), optimize=True)
