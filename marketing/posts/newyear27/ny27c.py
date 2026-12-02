"""New Year 2027, round 3: luxury minimal. Pearl field, a monumental «2027» cut out of an Istanbul photo
(winter: snowy Bosphorus; classic: sunny Galata), fine orange rule, short greeting. 2160x2700.
usage: python3 ny27c.py <brand-kit dir> <out dir>"""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from ny27 import sv, F, D, ar, ink, footer, K, W, H, O, N, AR_BLACK, AR_BOLD, KIT, logo
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import numpy as np
GREY = (110, 124, 142)


def pearl():
    yy, xx = np.mgrid[0:H*K, 0:W*K].astype(np.float32)
    r = np.hypot((xx - W*K*0.5)/(W*K), (yy - H*K*0.42)/(H*K))
    v = 252 - 16*np.clip(r*1.4, 0, 1)**1.6
    arr = np.dstack([v - 3, v - 1, v + 2]).clip(0, 255) + np.random.default_rng(3).normal(0, 0.8, (H*K, W*K, 1))
    return Image.fromarray(arr.clip(0, 255).astype(np.uint8), 'RGB').convert('RGBA')


def design(photo_name, focus_y):
    cv = pearl(); logo(cv)
    f = ImageFont.truetype(os.path.join(KIT, 'fonts', 'Oxanium-800.ttf'), 600*K)
    m = Image.new('L', cv.size, 0); md = ImageDraw.Draw(m)
    l, t, r, b = md.textbbox((0, 0), '2027', font=f, anchor='ls'); s = 960*K/(r - l)
    f = f.font_variant(size=round(600*K*s)); l, t, r, b = md.textbbox((0, 0), '2027', font=f, anchor='ls')
    top = 300*K; x = (W*K - (r - l))/2 - l; base = top - t
    md.text((x, base), '2027', font=f, fill=255, anchor='ls')
    bb0 = m.getbbox(); hh = bb0[3] - bb0[1]; st = 1.45                  # stretch the numerals upward: taller, more elegant
    tall = m.crop(bb0).resize((bb0[2] - bb0[0], round(hh*st)), Image.LANCZOS)
    m = Image.new('L', cv.size, 0); m.paste(tall, (bb0[0], 340*K)); bb = m.getbbox()
    sh = Image.new('RGBA', cv.size, (20, 40, 70, 0)); sh.putalpha(m.point(lambda v: int(v*0.35)))
    cv.alpha_composite(sh.transform(cv.size, Image.AFFINE, (1, 0, 0, 0, 1, -26*K)).filter(ImageFilter.GaussianBlur(30*K)))
    from PIL import ImageEnhance
    ph = Image.open(os.path.join(HERE, photo_name)).convert('RGB')
    ph = ImageEnhance.Contrast(ImageEnhance.Color(ph).enhance(1.35)).enhance(1.18).convert('RGBA')
    pano = ph
    hgt = bb[3] - bb[1]; sc = max((bb[2] - bb[0])/ph.width, hgt*1.9/ph.height)
    ph = ph.resize((round(ph.width*sc), round(ph.height*sc)), Image.LANCZOS)
    py = bb[1] - round(ph.height*focus_y - hgt/2); px = (W*K - ph.width)//2
    fill = Image.new('RGBA', cv.size, (0, 0, 0, 0)); fill.paste(ph, (px, py)); fill.putalpha(m)
    cv.alpha_composite(fill)
    e = m.filter(ImageFilter.FIND_EDGES).filter(ImageFilter.MaxFilter(3))      # fine white rim
    rim = Image.new('RGBA', cv.size, (255, 255, 255, 0)); rim.putalpha(e.point(lambda v: int(v*0.55))); cv.alpha_composite(rim)
    # the same city as a soft panorama along the bottom, fading up into the pearl
    pw_ = W*K; pz = pano.resize((pw_, round(pano.height*pw_/pano.width)), Image.LANCZOS)
    band = pz.crop((0, round(pz.height*focus_y) - 200*K, pw_, round(pz.height*focus_y) + 160*K))
    a = np.clip((np.arange(band.height)/band.height - 0.38)/0.42, 0, 1)**1.2*0.95
    band.putalpha(Image.fromarray((np.repeat(a[:, None], pw_, 1)*255).astype(np.uint8)))
    cv.alpha_composite(band, (0, H*K - band.height - 120*K))
    lw = np.clip((np.arange(H*K)/K - 1190)/60, 0, 1)*0.9; lay = Image.new('RGBA', cv.size, (248, 249, 251, 0))
    lay.putalpha(Image.fromarray((np.repeat(lw[:, None], W*K, 1)*255).astype(np.uint8))); cv.alpha_composite(lay)
    d = D(cv); y = bb[3]/K + 64
    d.rectangle((W/2 - 60, y, W/2 + 60, y + 5), fill=O + (255,)); y += 5 + 56
    fh = F(AR_BLACK, 70); u, dn, w = ink('كل عام وأنتم بخير', fh); ar(d, (W/2, y + u), 'كل عام وأنتم بخير', fh, N, 'ms'); y += u + dn + 30
    fs = F(AR_BOLD, 34); t2 = 'عامٌ جديد سعيد، ورحلات آمنة معكم'; u, dn, w = ink(t2, fs)
    ar(d, (W/2, y + u), t2, fs, GREY, 'ms'); y += u + dn
    footer(cv, False)
    print(photo_name, 'digits', round(bb[1]/K), '-', round(bb[3]/K), '| text bottom', round(y))
    return cv


if __name__ == '__main__':
    out = sys.argv[2]; os.makedirs(out, exist_ok=True)
    design('snow2.jpg', 0.36).convert('RGB').save(os.path.join(out, 'ny27-lux-winter.png'), optimize=True)
    design('prom.jpg', 0.30).convert('RGB').save(os.path.join(out, 'ny27-lux-classic.png'), optimize=True)
