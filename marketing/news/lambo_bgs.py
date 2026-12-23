"""Backgrounds for the «عندك فكرة» carousel on Lamborghini's scissor doors (light, 2160x2700).

usage: python3 lambo_bgs.py <brand-kit dir> <crops dir> <out dir>
The car photos are cropped from screenshots the user supplied (photos only, no text or logos from the
source posts). Each photo sits in a rounded card on the light page, above the text panel; the models
slide is a clean 2x3 grid of named tiles. Writes lam-*.jpg into <out dir>.
"""
import sys, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, sys.argv[1])
from brand import F, AR_BLACK, AR_BOLD, LT_BOLD, LOGONAVY as N, ORANGE as O, w_ar

SRC, OUT = sys.argv[2], sys.argv[3]
K = 2; W, H = 1080*K, 1350*K; M = 64*K
def S(v): return round(v*K)


def page():
    ys, xs = np.mgrid[0:H, 0:W].astype(np.float32)
    g = np.clip(np.sqrt(((xs - W/2)/W)**2 + ((ys - H*0.42)/H)**2)/0.8, 0, 1)[..., None]
    bg = np.array((255, 255, 255), np.float32)*(1 - g) + np.array((228, 234, 241), np.float32)*g
    return Image.fromarray(bg.astype(np.uint8)).convert('RGB')


def shadow(cv, box, r):
    x0, y0, x1, y1 = box
    sh = Image.new('L', (W, H), 0); ImageDraw.Draw(sh).rounded_rectangle((x0, y0 + S(12), x1, y1 + S(12)), radius=r, fill=80)
    cv.paste(Image.new('RGB', (W, H), (40, 56, 76)), (0, 0), sh.filter(ImageFilter.GaussianBlur(S(20))))


def fit(path, w, h, focus=0.5):
    im = Image.open(path).convert('RGB'); s = max(w/im.width, h/im.height)
    im = im.resize((round(im.width*s), round(im.height*s)), Image.LANCZOS).filter(ImageFilter.UnsharpMask(2, 70, 2))
    l = (im.width - w)//2; t = int((im.height - h)*focus)
    return im.crop((l, t, l + w, t + h))


def photo(cv, box, name, r=S(32), focus=0.5):
    x0, y0, x1, y1 = box; shadow(cv, box, r)
    im = fit(os.path.join(SRC, f'{name}.png'), x1 - x0, y1 - y0, focus)
    m = Image.new('L', im.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, im.width - 1, im.height - 1), radius=r, fill=255)
    cv.paste(im, (x0, y0), m)


def tag(d, box, text, latin=False):
    """Name pill on the lower right of a tile."""
    x0, y0, x1, y1 = box
    f = F(LT_BOLD, S(26)) if latin else F(AR_BOLD, S(26))
    tw = (d.textlength(text, font=f) if latin else w_ar(text, f)) + S(40); h = S(52)
    px1, py1 = x1 - S(16), y1 - S(16)
    d.rounded_rectangle((px1 - tw, py1 - h, px1, py1), radius=S(26), fill=O)
    kw = {} if latin else dict(direction='rtl', language='ar')
    d.text((px1 - tw/2, py1 - h/2 + S(2)), text, font=f, fill=(255, 255, 255), anchor='mm', **kw)


def single(name, out, top=S(176), bot=S(640), focus=0.5):
    cv = page(); photo(cv, (M, top, W - M, bot), name, focus=focus); cv.save(os.path.join(OUT, out), quality=94)


def grid(out):
    cv = page(); top, bot, gap = S(176), S(786), S(20)
    cw = (W - 2*M - gap)//2; rh = (bot - top - 2*gap)//3
    tiles = [('t_countach', 'كونتاش'), ('t_diablo', 'ديابلو'), ('t_murci', 'مورسيلاغو'),
             ('t_avent', 'أفينتادور'), ('t_revu', 'ريفويلتو'), (None, None)]
    d = ImageDraw.Draw(cv)
    for i, (n, label) in enumerate(tiles):
        col, row = i % 2, i//2
        x1 = W - M - col*(cw + gap); x0 = x1 - cw; y0 = top + row*(rh + gap); box = (x0, y0, x1, y0 + rh)
        if n:
            photo(cv, box, n, r=S(24)); d = ImageDraw.Draw(cv); tag(d, box, label)
        else:                                               # sixth tile: the V12 key
            shadow(cv, box, S(24)); d = ImageDraw.Draw(cv)
            d.rounded_rectangle(box, radius=S(24), fill=N)
            cx, cy = (x0 + x1)/2, (y0 + y0 + rh)/2
            d.text((cx, cy - S(14)), 'V12', font=F(LT_BOLD, S(96)), fill=O, anchor='mm')
            d.text((cx, cy + S(64)), 'محرك الطرازات الرائدة', font=F(AR_BOLD, S(26)), fill=(255, 255, 255), anchor='mm', direction='rtl', language='ar')
    cv.save(os.path.join(OUT, out), quality=94)


if __name__ == '__main__':
    single('p1', 'lam-1-cover.jpg', S(176), S(780), 0.45)
    single('p2', 'lam-2-start.jpg', focus=0.6)
    single('p3', 'lam-3-reverse.jpg', focus=0.45)
    grid('lam-4-models.jpg')
    single('p5', 'lam-5-identity.jpg', focus=0.55)
    single('p1', 'lam-6-ask.jpg', S(760), S(1232), 0.5)
    print('ok')
