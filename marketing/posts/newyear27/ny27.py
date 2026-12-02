"""New Year 2027 greetings, light, two concepts (2160x2700 posts; stories later).
 winter: a white SUV in snowy Istanbul wearing our plate «34 CR 2027» (34 = Istanbul, CR = CALL & RENT).
 road:   a sunny Istanbul motorway; the blue overhead sign points straight ahead to «2027», with an orange
         exit tab reading CALL & RENT.
Photos: Canva AI (winter.jpg, road.jpg). usage: python3 ny27.py <brand-kit dir> <out dir>"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'services-nov'))
import services_nov as sv
from services_nov import nc, tc, F, D, ar, lt, ink, layer, halo, footer, K, W, H, M, R_, O, Wh, N, AR_BLACK, AR_BOLD, LOGO_NAVY, OX
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import numpy as np
KIT = sys.argv[1]; INTER = '/usr/share/fonts/opentype/inter/Inter-Bold.otf'
GREY = (92, 108, 128); LIGHT = (246, 248, 251)


def photo(name):
    im = Image.open(os.path.join(HERE, name)).convert('RGBA')
    return im.resize((W*K, H*K), Image.LANCZOS)


def wash(cv, bands):
    ys = np.arange(H*K, dtype=np.float32)/K
    for fn, col in bands:
        a = np.clip(fn(ys), 0, 1); lay = Image.new('RGBA', cv.size, col + (0,))
        lay.putalpha(Image.fromarray((np.repeat(a[:, None], W*K, 1)*255).astype(np.uint8))); cv.alpha_composite(lay)


def logo(cv, x=None):
    lg = Image.open(LOGO_NAVY).convert('RGBA'); lw = 270; lh = round(lw*lg.height/lg.width)
    x = (W - lw)/2 if x is None else x
    cv.alpha_composite(lg.resize((lw*K, lh*K), Image.LANCZOS), (round(x*K), 50*K)); return 50 + lh


def warp(cv, flat, quad):
    w = flat.transform(cv.size, Image.PERSPECTIVE, tc.perspective_coeffs([(x*K, y*K) for x, y in quad],
                       [(0, 0), (flat.width, 0), (flat.width, flat.height), (0, flat.height)]), Image.BICUBIC)
    cv.alpha_composite(w.filter(ImageFilter.GaussianBlur(0.5*K)))


def lines_c(cv, rows, top, gap=26, glow=(255, 255, 255)):
    """centred lines placed from measured ink; returns the ink bottom."""
    y = top; prev = None; draws = []
    for t, col, size in rows:
        f = F(AR_BLACK, size); u, dn, w = ink(t, f)
        y = y + u if prev is None else y + prev + gap + u
        draws.append(((W/2, y), t, f, 'ms', col)); prev = dn
    halo(cv, [(xy, t, f, a) for xy, t, f, a, _ in draws], glow, r=18, alpha=1.7)
    d = D(cv)
    for xy, t, f, a, col in draws: ar(d, xy, t, f, col, a)
    return y + prev


# ---------------------------------------------------------------- winter: the 2027 plate
def winter():
    cv = photo('winter.jpg')
    wash(cv, [(lambda y: np.clip(1 - y/620, 0, 1)**1.3*0.80, LIGHT), (lambda y: (y - 1170)/110*0.92, LIGHT)])
    logo(cv)
    end = lines_c(cv, [('عامٌ جديد.. وطريقٌ جديد', N, 60), ('كل عام وأنتم بخير', O, 78)], 330)
    sub = end
    # the plate: blue TR strip + «34 CR 2027» in a plate face, on the car's blank plate (measured corners)
    pw, ph = 1720, 440; flat = Image.new('RGBA', (pw, ph), (0, 0, 0, 0)); fd = ImageDraw.Draw(flat)
    fd.rounded_rectangle((0, 0, pw - 1, ph - 1), radius=26, fill=(244, 246, 249, 255), outline=(30, 34, 40, 255), width=10)
    sw = 190; fd.rounded_rectangle((10, 10, sw, ph - 11), radius=18, fill=(24, 64, 170, 255)); fd.rectangle((sw - 20, 10, sw, ph - 11), fill=(24, 64, 170, 255))
    ft = ImageFont.truetype(INTER, 96); fd.text((10 + (sw - 10)/2, ph*0.78), 'TR', font=ft, fill=(255, 255, 255, 255), anchor='ms')
    fp = ImageFont.truetype(INTER, 300); txt = '34 CR 2027'
    l, tp, r, b = fd.textbbox((0, 0), txt, font=fp, anchor='ls'); s = min(1.0, (pw - sw - 90)/(r - l))
    if s < 1: fp = ImageFont.truetype(INTER, round(300*s)); l, tp, r, b = fd.textbbox((0, 0), txt, font=fp, anchor='ls')
    fd.text((sw + (pw - sw - (r - l))/2 - l, ph/2 + (-tp - b)/2), txt, font=fp, fill=(18, 20, 24, 255), anchor='ls')
    arr = np.asarray(flat).astype(np.float32); arr[..., :3] *= np.array([0.93, 0.95, 0.99]); flat = Image.fromarray(arr.clip(0, 255).astype(np.uint8))
    warp(cv, flat, [(208, 970), (383, 972), (383, 1015), (209, 1013)])
    # a callout: thin orange leader from the plate up to a small tag
    d = D(cv); tag = 'لوحتنا لعام 2027'; ftg = F(AR_BOLD, 27); u, dn, w = ink(tag, ftg)
    tx1, ty = 470, 860; d.rounded_rectangle((tx1 - 22, ty - u - 14, tx1 + w + 22, ty + dn + 14), radius=22, fill=N + (255,))
    ar(d, (tx1 + w, ty), tag, ftg, Wh, 'rs')
    d.line([(388, 990), (430, 990), (452, ty + dn + 14)], fill=O + (255,), width=4, joint='curve'); d.ellipse((380, 983, 394, 997), fill=O + (255,))
    footer(cv, False)
    print('winter: text 330 -', round(sub), '| tag', ty - u - 14, '-', ty + dn + 14)
    return cv


# ---------------------------------------------------------------- road: the 2027 exit
def road():
    cv = photo('road.jpg')
    wash(cv, [(lambda y: np.clip(1 - y/250, 0, 1)**1.2*0.75, LIGHT), (lambda y: (y - 1150)/120*0.93, LIGHT)])
    logo(cv)
    # the sign face (measured): x 244-838, y 341-500; inner white rule 6 units inside
    x0, y0, x1, y1 = 244, 341, 838, 500; S = 8; fw, fh = (x1 - x0)*S, (y1 - y0)*S
    face = Image.new('RGBA', (fw, fh), (0, 0, 0, 0)); fd = ImageDraw.Draw(face); WHT = (246, 248, 252, 255)
    fy = ImageFont.truetype(os.path.join(KIT, 'fonts', 'Oxanium-800.ttf'), 760)
    l, tp, r, b = fd.textbbox((0, 0), '2027', font=fy, anchor='ls'); cx = fw*0.42; base = fh/2 + (-tp)/2 - 10
    fd.text((cx - (r - l)/2 - l, base), '2027', font=fy, fill=WHT, anchor='ls')
    ax = fw*0.86; ay0, ay1 = fh*0.22, fh*0.80; aw = 150                       # straight-ahead arrow
    fd.rectangle((ax - aw*0.22, ay0 + aw*0.9, ax + aw*0.22, ay1), fill=WHT)
    fd.polygon([(ax - aw*0.75, ay0 + aw*1.05), (ax, ay0), (ax + aw*0.75, ay0 + aw*1.05)], fill=WHT)
    fa = ImageFont.truetype(os.path.join(KIT, 'fonts', 'NotoKufiArabic-Black.ttf'), 170)
    fd.text((fw*0.10, fh*0.50), '', font=fa, fill=WHT)
    face = face.filter(ImageFilter.GaussianBlur(1.2))
    lay = face.resize(((x1 - x0)*K, (y1 - y0)*K), Image.LANCZOS); cv.alpha_composite(lay, (x0*K, y0*K))
    # orange exit tab on the sign's top edge, like a motorway exit number
    d = D(cv); tab = 'CALL & RENT'; fl = F(OX, 22); u, dn, w = ink(tab, fl, False)
    tx1 = x1 - 20; ty1 = y0 + 2; th = u + dn + 22
    d.rectangle((tx1 - w - 36, ty1 - th, tx1, ty1), fill=O + (255,), outline=WHT[:3] + (255,), width=3)
    lt(d, (tx1 - w - 18, ty1 - 11 - dn), tab, fl, N)
    # headline under the sign, in the golden sky
    end = lines_c(cv, [('الطريق إلى 2027 يبدأ الآن', N, 56), ('كل عام وأنتم بخير', O, 76)], 552, glow=(255, 248, 236))
    footer(cv, False)
    print('road: tab top', round(ty1 - th), '| text 552 -', round(end))
    return cv


if __name__ == '__main__':
    out = sys.argv[2]; os.makedirs(out, exist_ok=True)
    for n, fn in (('winter', winter), ('road', road)):
        fn().convert('RGB').save(os.path.join(out, f'ny27-{n}.png'), optimize=True)
