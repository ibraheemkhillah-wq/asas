"""New Year 2027, round 4: showroom. «نهنئكم بحلول عام» then a monumental 2027 (Istanbul photo inside the
numerals), our Chery Tiggo 8 Pro (CALL & RENT plate) in front on a glossy pearl floor with its reflection.
usage: python3 ny27d.py <brand-kit dir> <out dir> [winter|classic]"""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from ny27 import sv, F, D, ar, ink, footer, K, W, H, O, N, AR_BLACK, AR_BOLD, KIT, logo
from ny27c import pearl
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageEnhance
import numpy as np
LOGO_NAVY = sv.LOGO_NAVY


def car_with_plate():
    car = Image.open(os.path.join(HERE, '..', 'tiggo8-cutout.png')).convert('RGBA')
    px0, py0, px1, py1 = 241, 468, 469, 527
    A = np.asarray(car.convert('RGB')).astype(np.float32); plate = tuple(int(v) for v in A[py0+4:py1-4, px0+6:px1-6].reshape(-1, 3).mean(0))
    s = 4; pl = Image.new('RGBA', ((px1 - px0)*s, (py1 - py0)*s), plate + (255,))
    lg = Image.open(LOGO_NAVY).convert('RGBA'); lh = round(pl.height*0.72); lw = round(lh*lg.width/lg.height)
    if lw > pl.width*0.86: lw = round(pl.width*0.86); lh = round(lw*lg.height/lg.width)
    pl.alpha_composite(lg.resize((lw, lh), Image.LANCZOS), ((pl.width - lw)//2, (pl.height - lh)//2))
    car.alpha_composite(pl.resize((px1 - px0, py1 - py0), Image.LANCZOS), (px0, py0))
    return car.crop(car.getbbox())


def design(photo_name, focus_y):
    cv = pearl()
    # studio floor: a soft horizon and a slightly cooler glossy floor below it
    FL = 1040; ys = np.arange(H*K, dtype=np.float32)/K
    a = np.clip((ys - (FL - 40))/80, 0, 1)*0.10; lay = Image.new('RGBA', cv.size, (180, 192, 208, 0))
    lay.putalpha(Image.fromarray((np.repeat(a[:, None], W*K, 1)*255).astype(np.uint8))); cv.alpha_composite(lay)
    logo(cv)
    d = D(cv); f1 = F(AR_BLACK, 56); t1 = 'نهنئكم بحلول عام'; u, dn, w = ink(t1, f1)
    ar(d, (W/2, 290 + u), t1, f1, N, 'ms'); y = 290 + u + dn
    # 2027, tall, photo inside
    f = ImageFont.truetype(os.path.join(KIT, 'fonts', 'Oxanium-800.ttf'), 600*K)
    m0 = Image.new('L', cv.size, 0); md = ImageDraw.Draw(m0)
    l, t, r, b = md.textbbox((0, 0), '2027', font=f, anchor='ls'); f = f.font_variant(size=round(600*K*960*K/(r - l)))
    l, t, r, b = md.textbbox((0, 0), '2027', font=f, anchor='ls'); md.text(((W*K - (r - l))/2 - l, 400*K - t), '2027', font=f, fill=255, anchor='ls')
    bb0 = m0.getbbox(); hh = bb0[3] - bb0[1]
    m = Image.new('L', cv.size, 0); m.paste(m0.crop(bb0).resize((bb0[2] - bb0[0], round(hh*1.40)), Image.LANCZOS), (bb0[0], round((y + 44)*K)))
    bb = m.getbbox()
    sh = Image.new('RGBA', cv.size, (20, 40, 70, 0)); sh.putalpha(m.point(lambda v: int(v*0.32)))
    cv.alpha_composite(sh.transform(cv.size, Image.AFFINE, (1, 0, 0, 0, 1, -24*K)).filter(ImageFilter.GaussianBlur(28*K)))
    ph = Image.open(os.path.join(HERE, photo_name)).convert('RGB')
    ph = ImageEnhance.Contrast(ImageEnhance.Color(ph).enhance(1.35)).enhance(1.18).convert('RGBA')
    hgt = bb[3] - bb[1]; sc = max((bb[2] - bb[0])/ph.width, hgt*1.9/ph.height)
    ph = ph.resize((round(ph.width*sc), round(ph.height*sc)), Image.LANCZOS)
    fill = Image.new('RGBA', cv.size, (0, 0, 0, 0)); fill.paste(ph, ((W*K - ph.width)//2, bb[1] - round(ph.height*focus_y - hgt/2))); fill.putalpha(m)
    cv.alpha_composite(fill)
    rim = Image.new('RGBA', cv.size, (255, 255, 255, 0)); rim.putalpha(m.filter(ImageFilter.FIND_EDGES).filter(ImageFilter.MaxFilter(3)).point(lambda v: int(v*0.55))); cv.alpha_composite(rim)
    # the car in front, wheels on the floor line, reflection below
    car = car_with_plate(); cw = 600*K; car = car.resize((cw, round(car.height*cw/car.width)), Image.LANCZOS)
    cx0 = (W*K - cw)//2 + 20*K; cy1 = FL*K + 80*K; cy0 = cy1 - car.height
    ref = car.transpose(Image.FLIP_TOP_BOTTOM); ra = np.asarray(ref.split()[3]).astype(np.float32)
    g = np.clip(1 - np.arange(ref.height)/(ref.height*0.30), 0, 1)[:, None]*0.26
    ref.putalpha(Image.fromarray((ra*g).astype(np.uint8))); cv.alpha_composite(ref.filter(ImageFilter.GaussianBlur(2*K)), (cx0, cy1 - 6*K))
    s2, sd = sv.layer(); sd.ellipse((cx0/K + 30, cy1/K - 26, cx0/K + cw/K - 20, cy1/K + 16), fill=(20, 28, 40, 150))
    cv.alpha_composite(s2.filter(ImageFilter.GaussianBlur(14*K))); cv.alpha_composite(car, (cx0, cy0))
    yb, dn = 0, 0
    footer(cv, False)
    print(photo_name, 'title', 290, '-', round(y), '| digits', round(bb[1]/K), '-', round(bb[3]/K), '| car', round(cy0/K), '-', round(cy1/K), '| line bottom', round(yb + dn))
    return cv


if __name__ == '__main__':
    out = sys.argv[2]; os.makedirs(out, exist_ok=True)
    design('snow2.jpg', 0.36).convert('RGB').save(os.path.join(out, 'ny27-show-winter.png'), optimize=True)
    design('prom.jpg', 0.30).convert('RGB').save(os.path.join(out, 'ny27-show-classic.png'), optimize=True)
