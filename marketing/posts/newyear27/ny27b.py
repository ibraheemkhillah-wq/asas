"""New Year 2027, round 2 (light, 2160x2700): 2027 big and clear.
 plate: a giant Turkish plate «34 CR 2027» standing in fresh snow on the Bosphorus (Ortaköy), snow on its top edge.
 giant: a monumental 3D «2027» on an Istanbul waterfront promenade, our Chery Tiggo 8 Pro in front wearing «34 CR 2027».
usage: python3 ny27b.py <brand-kit dir> <out dir>"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from ny27 import (sv, nc, tc, F, D, ar, ink, halo, footer, K, W, H, O, Wh, N, AR_BLACK, AR_BOLD, KIT, INTER,
                  photo, wash, logo, warp, lines_c, LIGHT)
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import numpy as np


def plate_face(pw, txt='34 CR 2027'):
    ph = round(pw*0.215); im = Image.new('RGBA', (pw, ph), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    r = ph*0.08; bd = max(6, pw//170)
    d.rounded_rectangle((0, 0, pw - 1, ph - 1), radius=r, fill=(247, 248, 250, 255), outline=(22, 24, 28, 255), width=bd)
    sw = round(ph*0.42); d.rounded_rectangle((bd, bd, sw, ph - 1 - bd), radius=r*0.7, fill=(22, 62, 168, 255))
    d.rectangle((sw - r, bd, sw, ph - 1 - bd), fill=(22, 62, 168, 255))
    ft = ImageFont.truetype(INTER, round(ph*0.24)); d.text(((bd + sw)/2, ph*0.80), 'TR', font=ft, fill=(255, 255, 255, 255), anchor='ms')
    size = round(ph*0.70); fp = ImageFont.truetype(INTER, size)
    while True:
        l, tp, rr, b = d.textbbox((0, 0), txt, font=fp, anchor='ls')
        if rr - l <= pw - sw - ph*0.30: break
        size -= 4; fp = ImageFont.truetype(INTER, size)
    d.text((sw + (pw - sw - (rr - l))/2 - l, ph/2 + (-tp - b)/2), txt, font=fp, fill=(16, 18, 22, 255), anchor='ls')
    return im


# ---------------------------------------------------------------- giant plate in the snow
def plate():
    cv = photo('snow2.jpg')
    wash(cv, [(lambda y: np.clip(1 - y/560, 0, 1)**1.2*0.70, LIGHT), (lambda y: np.clip((y - 1180)/100, 0, 1)*0.9, LIGHT)])
    logo(cv)
    top_end = lines_c(cv, [('كل عام وأنتم بخير', N, 74)], 330)
    # plate, slightly turned (left edge nearer), standing on the snow
    pw = 2000; fl = plate_face(pw); fh = fl.height
    x0, x1, yt, yb = 110, 970, 790, 975; lean = 14                      # units; right edge a little smaller (perspective)
    quad = [(x0, yt), (x1, yt + lean), (x1, yb - lean*0.6), (x0, yb)]
    # thickness: a dark lip under and right of the face
    lay, ld = sv.layer(); ld.polygon([(x0 + 4, yb), (x1, yb - lean*0.6), (x1 + 8, yb - lean*0.6 + 12), (x0 + 12, yb + 12)], fill=(30, 34, 40, 255))
    # cast shadow on the snow (soft, behind-right)
    sh, sd = sv.layer(); sd.polygon([(x0 + 40, yb + 8), (x1 + 30, yb - 4), (x1 + 120, yb + 60), (x0 + 120, yb + 78)], fill=(90, 110, 140, 55))
    cv.alpha_composite(sh.filter(ImageFilter.GaussianBlur(18*K)))
    cv.alpha_composite(lay); warp(cv, fl, quad)
    # the plate's foot sinks into the snow: a soft white bank over its lower edge
    sn, snd = sv.layer(); snd.polygon([(x0 - 30, yb + 24), (x0 - 10, yb - 6), (x1 + 10, yb - lean*0.6 - 6), (x1 + 30, yb - lean*0.6 + 24)], fill=(250, 251, 254, 255))
    cv.alpha_composite(sn.filter(ImageFilter.GaussianBlur(11*K)))
    # snow cap on the top edge
    cap, cd = sv.layer(); pts = []
    for i in range(61):
        t = i/60; x = x0 + (x1 - x0)*t; y = yt + lean*t
        h = 15 + 9*math.sin(t*9.0 + 1) + 6*math.sin(t*23.0) ; h *= min(1, t*8, (1 - t)*8)
        pts.append((x, y - h))
    poly = pts + [(x1, yt + lean + 4), (x0, yt + 4)]
    cd.polygon(poly, fill=(252, 253, 255, 255))
    capi = cap.filter(ImageFilter.GaussianBlur(1.6*K))
    shade_, shd = sv.layer(); shd.polygon([(x, y + 6) for x, y in pts] + [(x1, yt + lean + 10), (x0, yt + 10)], fill=(150, 170, 200, 120))
    cv.alpha_composite(shade_.filter(ImageFilter.GaussianBlur(4*K))); cv.alpha_composite(capi)
    # line under the plate
    d = D(cv); f = F(AR_BOLD, 36); t = 'عامٌ جديد.. ورحلات جديدة معكم'
    u, dn, w = ink(t, f); b = 1092 + u
    halo(cv, [((W/2, b), t, f, 'ms')], (255, 255, 255), r=14, alpha=1.6); d = D(cv); ar(d, (W/2, b), t, f, N, 'ms')
    footer(cv, False)
    print('plate: title 330 -', round(top_end), '| plate', yt - 25, '-', yb + 12, '| line', 1092, '-', round(b + dn))
    return cv


# ---------------------------------------------------------------- giant 3D 2027 + our car
def digits_layer(txt, size, face_cols, depth=40):
    f = ImageFont.truetype(os.path.join(KIT, 'fonts', 'Oxanium-800.ttf'), size*K)
    tmp = ImageDraw.Draw(Image.new('L', (8, 8))); widths = [tmp.textbbox((0, 0), ch, font=f, anchor='ls') for ch in txt]
    gap = size*K*0.04; tot = sum(b[2] - b[0] for b in widths) + gap*(len(txt) - 1)
    Wd, Hd = round(tot + depth*K*2 + 40), round(size*K*1.15 + depth*K + 40)
    out = Image.new('RGBA', (Wd, Hd), (0, 0, 0, 0)); x = 20
    base = size*K*0.98 + 20
    for ch, b, col in zip(txt, widths, face_cols):
        m = Image.new('L', (Wd, Hd), 0); ImageDraw.Draw(m).text((x - b[0], base), ch, font=f, fill=255, anchor='ls')
        dark = tuple(int(c*0.55) for c in col)
        for k in range(depth*K, 0, -2):                                 # extrusion toward lower right
            sh = Image.new('RGBA', (Wd, Hd), dark + (0,)); t = k/(depth*K)
            sh.putalpha(m.transform(m.size, Image.AFFINE, (1, 0, -k*0.55, 0, 1, -k*0.42)))
            shade = tuple(int(c*(0.45 + 0.25*(1 - t))) for c in col); sh2 = Image.new('RGBA', (Wd, Hd), shade + (255,)); sh2.putalpha(sh.split()[3])
            out.alpha_composite(sh2)
        face = Image.new('RGBA', (Wd, Hd), col + (0,))
        g = np.linspace(1.12, 0.92, Hd)[:, None]; arr = np.zeros((Hd, Wd, 4), np.float32); arr[..., :3] = np.clip(np.array(col)*g[..., None], 0, 255)
        arr[..., 3] = np.asarray(m); out.alpha_composite(Image.fromarray(arr.astype(np.uint8), 'RGBA'))
        x += b[2] - b[0] + gap
    return out


def giant():
    cv = photo('prom.jpg')
    wash(cv, [(lambda y: np.clip(1 - y/520, 0, 1)**1.2*0.65, LIGHT), (lambda y: np.clip((y - 1185)/95, 0, 1)*0.9, LIGHT)])
    logo(cv)
    top_end = lines_c(cv, [('كل عام وأنتم بخير', N, 74)], 330)
    NAVY2 = (29, 69, 99)
    dl = digits_layer('2027', 330, [NAVY2, NAVY2, NAVY2, O], depth=34)
    dl = dl.crop(dl.getbbox()); dw = 880*K; dl = dl.resize((dw, round(dl.height*dw/dl.width)), Image.LANCZOS)
    BASE = 905; bx, by = (W*K - dw)//2, round(BASE*K - dl.height)        # standing on the paving by the railing
    sh, sd = sv.layer()                                                # long soft shadow to the right
    sd.polygon([(bx/K + 20, BASE), (bx/K + dw/K, BASE), (bx/K + dw/K + 110, BASE + 36), (bx/K + 90, BASE + 42)], fill=(40, 50, 70, 120))
    cv.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14*K))); cv.alpha_composite(dl, (bx, by))
    # our Tiggo 8 Pro with the «34 CR 2027» plate
    car = Image.open(os.path.join(HERE, '..', 'tiggo8-cutout.png')).convert('RGBA')
    px0, py0, px1, py1 = 241, 468, 469, 527
    pf = plate_face(px1 - px0 + 0, '34 CR 2027').resize((px1 - px0, py1 - py0), Image.LANCZOS)
    pf = Image.fromarray((np.asarray(pf).astype(np.float32)*np.array([0.92, 0.93, 0.95, 1])).astype(np.uint8))
    car.alpha_composite(pf, (px0, py0)); car = car.crop(car.getbbox())
    cw = 470*K; car = car.resize((cw, round(car.height*cw/car.width)), Image.LANCZOS)
    cx0 = round((W/2 - 235 - 150)*K); cy1 = 1215*K; cy0 = cy1 - car.height
    cs, csd = sv.layer(); csd.ellipse((cx0/K + 20, cy1/K - 30, cx0/K + cw/K - 10, cy1/K + 18), fill=(20, 26, 36, 170))
    cv.alpha_composite(cs.filter(ImageFilter.GaussianBlur(12*K))); cv.alpha_composite(car, (cx0, cy0))
    footer(cv, False)
    print('giant: title 330 -', round(top_end), '| digits', round(by/K), '-', BASE, '| car', round(cy0/K), '-', round(cy1/K))
    return cv


if __name__ == '__main__':
    out = sys.argv[2]; os.makedirs(out, exist_ok=True)
    for n, fn in (('plate', plate), ('giant', giant)):
        fn().convert('RGB').save(os.path.join(out, f'ny27-{n}.png'), optimize=True)
