"""Backgrounds for the Ferrari 80th-anniversary news carousel (light, 2160x2700).

usage: python3 ferrari_bgs.py <brand-kit dir> <new-emblem crop> <classic-shield crop> <out dir> [car crop]
The two logo crops come from screenshots the user supplied. The new emblem (white on navy) is
re-cut as a clean alpha mask and set crisp on a black card; the classic shield keeps its photo.
Writes fer-1-cover.jpg, fer-2-compare.jpg and, given a car crop (also from the user's screenshots),
fer-3-ferrari.jpg: the car as a rounded photo card above the text panel. fer-4 is a Canva photo.
"""
import sys, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, sys.argv[1])
from brand import F, AR_BLACK, AR_BOLD, LOGONAVY as N, ORANGE as O, w_ar

NEW, OLD, OUT = sys.argv[2], sys.argv[3], sys.argv[4]
K = 2; W, H = 1080*K, 1350*K
def S(v): return round(v*K)
INK = (10, 12, 16)


def page():
    ys, xs = np.mgrid[0:H, 0:W].astype(np.float32)
    g = np.clip(np.sqrt(((xs - W/2)/W)**2 + ((ys - H*0.42)/H)**2)/0.8, 0, 1)[..., None]
    bg = np.array((255, 255, 255), np.float32)*(1 - g) + np.array((228, 234, 241), np.float32)*g
    return Image.fromarray(bg.astype(np.uint8)).convert('RGB')


def emblem(width):
    """White-silver emblem on transparent, rebuilt from the screenshot's luminance."""
    im = Image.open(NEW).convert('RGB'); a = np.asarray(im).astype(np.float32)
    L = a.mean(2)
    alpha = np.clip((L - 70)/90, 0, 1)                       # navy background -> 0, white strokes -> 1
    m = Image.fromarray((alpha*255).astype(np.uint8)); m = m.crop(m.point(lambda v: 255 if v > 40 else 0).getbbox())
    s = width/m.width
    m = m.resize((round(m.width*s), round(m.height*s)), Image.LANCZOS).filter(ImageFilter.GaussianBlur(0.8))
    m = m.point(lambda v: 0 if v < 60 else min(255, int((v - 60)*1.5)))     # re-sharpen the edge
    g = np.linspace(1.0, 0.80, m.height)[:, None]                            # soft silver gradient
    col = (np.array((246, 247, 249))*g[..., None]).astype(np.uint8)
    out = Image.fromarray(np.repeat(col, m.width, 1)); out.putalpha(m)
    return out


def card(cv, box, r=S(34)):
    x0, y0, x1, y1 = box
    sh = Image.new('L', (W, H), 0); ImageDraw.Draw(sh).rounded_rectangle((x0, y0 + S(14), x1, y1 + S(14)), radius=r, fill=90)
    cv.paste(Image.new('RGB', (W, H), (40, 56, 76)), (0, 0), sh.filter(ImageFilter.GaussianBlur(S(22))))


def black_card(cv, box, emb_w):
    x0, y0, x1, y1 = box; card(cv, box)
    m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).rounded_rectangle(box, radius=S(34), fill=255)
    bgc = Image.new('RGB', (W, H), INK)
    # faint radial lift behind the emblem
    ys, xs = np.mgrid[0:H, 0:W].astype(np.float32)
    cx, cy = (x0 + x1)/2, (y0 + y1)/2
    gl = np.clip(1 - np.sqrt(((xs - cx)/((x1 - x0)*0.6))**2 + ((ys - cy)/((y1 - y0)*0.7))**2), 0, 1)[..., None]
    bgc = Image.fromarray((np.array(INK, np.float32) + gl*np.array((26, 30, 38))).astype(np.uint8))
    cv.paste(bgc, (0, 0), m)
    e = emblem(emb_w); cv.paste(e, (round(cx - e.width/2), round(cy - e.height/2)), e)


def photo_card(cv, box, path):
    x0, y0, x1, y1 = box; card(cv, box)
    im = Image.open(path).convert('RGB'); w, h = x1 - x0, y1 - y0
    s = max(w/im.width, h/im.height)*1.04
    im = im.resize((round(im.width*s), round(im.height*s)), Image.LANCZOS).filter(ImageFilter.UnsharpMask(2, 60, 2))
    l, t = (im.width - w)//2, (im.height - h)//2; im = im.crop((l, t, l + w, t + h))
    m = Image.new('L', (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), radius=S(34), fill=255)
    cv.paste(im, (x0, y0), m)


def label(d, cx, y, text, fill, ink):
    f = F(AR_BOLD, S(26)); tw = w_ar(text, f) + S(44); h = S(56)
    d.rounded_rectangle((cx - tw/2, y, cx + tw/2, y + h), radius=S(28), fill=fill)
    d.text((cx, y + h/2 + S(2)), text, font=f, fill=ink, anchor='mm', direction='rtl', language='ar')


if __name__ == '__main__':
    # cover: the new emblem on a big black card
    cv = page(); M = S(64)
    black_card(cv, (M, S(206), W - M, S(744)), S(820))
    cv.save(os.path.join(OUT, 'fer-1-cover.jpg'), quality=94)
    # comparison: classic (right, read first) vs new (left)
    cv = page(); gap = S(28); cw = (W - 2*M - gap)//2; top, bot = S(206), S(652)
    photo_card(cv, (W - M - cw, top, W - M, bot), OLD)
    black_card(cv, (M, top, M + cw, bot), cw - S(70))
    d = ImageDraw.Draw(cv)
    label(d, W - M - cw/2, bot + S(26), 'الشعار الكلاسيكي', (255, 255, 255), N)
    label(d, M + cw/2, bot + S(26), 'الشعار الاحتفالي 2027', N, (255, 255, 255))
    # arrow between the cards, pointing from classic to new (right -> left)
    ay = (top + bot)/2; ax = W/2
    d.ellipse((ax - S(30), ay - S(30), ax + S(30), ay + S(30)), fill=O)
    d.polygon([(ax - S(12), ay), (ax + S(8), ay - S(13)), (ax + S(8), ay + S(13))], fill=(255, 255, 255))
    cv.save(os.path.join(OUT, 'fer-2-compare.jpg'), quality=94)
    if len(sys.argv) > 5:                                    # slide 3: the Ferrari as a photo card
        cv = page(); photo_card(cv, (M, S(176), W - M, S(640)), sys.argv[5])
        cv.save(os.path.join(OUT, 'fer-3-ferrari.jpg'), quality=94)
    print('ok')
