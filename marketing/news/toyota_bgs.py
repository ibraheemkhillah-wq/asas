"""Backgrounds for the «عندك فكرة» Toyota-history carousel (dark, 2160x2700).

usage: python3 toyota_bgs.py <cutouts dir> <out dir>
Inputs (from Canva: Wikimedia photos imported, background removed, exported with alpha):
  aa.png corolla.png gt.png supra.png  + studio.png (Canva AI dark studio) + loom.png (Canva AI mill)
Each car is set on the studio floor with a contact shadow and a soft floor reflection. Number plates and
the museum sign are blurred/painted out. Writes toy-*.jpg next to the story file.
"""
import sys, os
import numpy as np
from PIL import Image, ImageFilter, ImageDraw, ImageEnhance

SRC, OUT = sys.argv[1], sys.argv[2]
W, H = 2160, 2700
CREDITS = {  # file: (author, licence)
    'aa': ('Mytho88', 'CC BY-SA 3.0'), 'corolla': ('TTTNIS', 'CC0'),
    'gt': ('MrWalkr', 'CC BY-SA 4.0'), 'supra': ('Dinkun Chen', 'CC BY-SA 4.0')}
HIDE = {  # boxes in cutout pixels: ('blur'|'paint', box)
    'aa': [('rect', (280, 655, 420, 765))],
    'gt': [('poly', (20, 22, 24), [(1440, 875), (1632, 875), (1632, 942), (1440, 942)])],
    'supra': [('poly', (236, 237, 238), [(1555, 715), (1730, 665), (1730, 785), (1535, 850)]),
              ('poly', (22, 23, 26), [(1510, 850), (1742, 783), (1742, 897), (1495, 962)])]}


def car(name):
    im = Image.open(os.path.join(SRC, f'{name}.png')).convert('RGBA')
    for how, *args in HIDE.get(name, []):                   # number plates / museum sign -> blank
        d = ImageDraw.Draw(im)
        if how == 'poly':
            d.polygon(args[1], fill=args[0] + (255,))
        else:
            d.rectangle(args[0], fill=(18, 18, 20, 255))
    return im.crop(im.getchannel('A').getbbox())


def studio():
    bg = Image.open(os.path.join(SRC, 'studio.png')).convert('RGB').resize((W, H), Image.LANCZOS)
    UP = 300                                   # lift the floor's light pool to meet the cars
    cv = Image.new('RGB', (W, H)); cv.paste(bg.crop((0, UP, W, H)), (0, 0))
    tail = bg.crop((0, H - UP, W, H)).transpose(Image.FLIP_TOP_BOTTOM); cv.paste(tail, (0, H - UP))
    return ImageEnhance.Brightness(cv).enhance(0.9)


def place(cv, im, cx, bottom, width):
    s = width/im.width; im = im.resize((round(width), round(im.height*s)), Image.LANCZOS)
    x, y = round(cx - im.width/2), round(bottom - im.height)
    # contact shadow
    sh = Image.new('L', (W, H), 0); d = ImageDraw.Draw(sh)
    d.ellipse((x + im.width*0.06, bottom - im.height*0.06, x + im.width*0.94, bottom + im.height*0.05), fill=200)
    sh = sh.filter(ImageFilter.GaussianBlur(28))
    cv.paste(Image.new('RGB', (W, H), (0, 0, 0)), (0, 0), sh)
    # floor reflection: flipped, faded
    ref = im.transpose(Image.FLIP_TOP_BOTTOM); a = np.asarray(ref.getchannel('A')).astype(np.float32)
    fade = np.clip(1 - np.arange(ref.height)/(ref.height*0.45), 0, 1)[:, None]*0.22
    ref.putalpha(Image.fromarray((a*fade).astype(np.uint8))); ref = ref.filter(ImageFilter.GaussianBlur(3))
    cv.paste(ref, (x, bottom - 4), ref)
    cv.paste(im, (x, y), im)
    return cv


def save(cv, name):
    p = os.path.join(OUT, f'toy-{name}.jpg'); cv.convert('RGB').save(p, quality=93); print(p)


if __name__ == '__main__':
    cars = {n: car(n) for n in CREDITS}
    for n, w in (('aa', 1700), ('corolla', 1820), ('gt', 1760), ('supra', 1700)):
        save(place(studio(), cars[n], W/2, 1410, w*0.93), n)
    # cover: the oldest and a modern icon
    cv = studio(); place(cv, cars['aa'], 560, 1560, 980); place(cv, cars['supra'], 1570, 1640, 1100); save(cv, 'cover')
    # ask: the four together, two rows
    cv = studio()
    place(cv, cars['aa'], 590, 1960, 820); place(cv, cars['corolla'], 1570, 1960, 860)
    place(cv, cars['gt'], 590, 2420, 860); place(cv, cars['supra'], 1570, 2420, 800); save(cv, 'ask')
    loom = Image.open(os.path.join(SRC, 'loom.png')).convert('RGB').resize((W, H), Image.LANCZOS); save(loom, 'loom')
