"""Backgrounds for the «عندك فكرة» Toyota-history carousel (dark, 2160x2700).

usage: python3 toyota_bgs.py <src dir> <out dir>
Inputs in <src dir> (all through Canva):
  o-<car>.png  the original Wikimedia photo, exported from Canva at full size
  <car>.png    the same photo with Canva's background removal (used only as a MASK)
  loom.png     Canva AI textile mill
Real photos stay whole: the car keeps its own light and ground. Everything behind it is pushed back
like a shallow-focus shot (blurred, desaturated, darkened, tinted to the brand navy) and the frame is
extended with a heavily blurred copy of the same photo, so nothing looks cut out and pasted.
Number plates and the museum sign are blanked. Writes toy-*.jpg into <out dir>.
"""
import sys, os
import numpy as np
from PIL import Image, ImageFilter, ImageDraw, ImageEnhance

SRC, OUT = sys.argv[1], sys.argv[2]
W, H = 2160, 2700
NAVY = np.array((8, 24, 41), np.float32)
CARS = ('aa', 'corolla', 'gt', 'supra')
HIDE = {  # photo pixels -> fill colour (plates become blank plates)
    'aa': [((18, 18, 20), [(280, 655), (420, 655), (420, 765), (280, 765)])],
    'gt': [((20, 22, 24), [(1440, 875), (1632, 875), (1632, 942), (1440, 942)])],
    'supra': [((236, 237, 238), [(1555, 715), (1730, 665), (1730, 785), (1535, 850)]),
              ((22, 23, 26), [(1510, 850), (1742, 783), (1742, 897), (1495, 962)])]}


def arr(im): return np.asarray(im).astype(np.float32)
def img(a): return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def push_back(rgb, blur, dark, sat):
    """Background treatment: blur, desaturate, darken, tint toward navy."""
    b = arr(rgb.filter(ImageFilter.GaussianBlur(blur)))
    g = b.mean(2, keepdims=True); b = g + (b - g)*sat
    return b*dark + NAVY*(1 - dark)*0.9


def graded(name):
    """(photo with car sharp + background pushed back, car mask) at the photo's own size."""
    ph = Image.open(os.path.join(SRC, f'o-{name}.png')).convert('RGB')
    for col, poly in HIDE.get(name, []):                 # privacy blur on plates / museum sign
        pm = Image.new('L', ph.size, 0); ImageDraw.Draw(pm).polygon(poly, fill=255)
        pm = pm.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(5))
        ph = Image.composite(ph.filter(ImageFilter.GaussianBlur(16)), ph, pm)
    m = Image.open(os.path.join(SRC, f'{name}.png')).getchannel('A')
    mk = arr(m.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(4)))[..., None]/255
    # depth falls off with distance from the car: near ground stays almost real, far scene recedes
    near = arr(m.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(90)))[..., None]/255
    near = np.clip(near*1.8, 0, 1)
    far = push_back(ph, 9, 0.42, 0.45); close = push_back(ph, 2, 0.72, 0.8)
    bg = close*near + far*(1 - near)
    car = arr(ImageEnhance.Contrast(ph).enhance(1.06))
    return img(car*mk + bg*(1 - mk)), m


def frame(name, car_w, cx, bottom):
    """Place a graded photo on the 4:5 canvas: car width car_w px, centred on cx, car bottom at `bottom`."""
    ph, m = graded(name); bb = m.getbbox()
    s = car_w/(bb[2] - bb[0])
    ph = ph.resize((round(ph.width*s), round(ph.height*s)), Image.LANCZOS)
    m = m.resize(ph.size, Image.LANCZOS)
    ox = round(cx - (bb[0] + bb[2])/2*s); oy = round(bottom - bb[3]*s)
    # canvas: the same photo, cover-filled and heavily blurred/darkened
    k = max(W/ph.width, H/ph.height)*1.15
    base = ph.resize((round(ph.width*k), round(ph.height*k)), Image.LANCZOS)
    bx, by = (base.width - W)//2, (base.height - H)//2
    cv = push_back(base.crop((bx, by, bx + W, by + H)), 60, 0.45, 0.5)
    # the sharp photo on top, its edges feathered into the blurred extension (car itself never faded)
    F = 220
    ramp = lambda n: np.clip(np.minimum(np.arange(n), np.arange(n)[::-1])/F, 0, 1)
    a = ramp(ph.height)[:, None]*ramp(ph.width)[None, :]
    a = np.maximum(a, arr(m.filter(ImageFilter.GaussianBlur(6)))/255)[..., None]
    lay = np.zeros((H, W, 3), np.float32); al = np.zeros((H, W, 1), np.float32)
    x0, y0 = max(ox, 0), max(oy, 0); x1, y1 = min(ox + ph.width, W), min(oy + ph.height, H)
    lay[y0:y1, x0:x1] = arr(ph)[y0 - oy:y1 - oy, x0 - ox:x1 - ox]
    al[y0:y1, x0:x1] = a[y0 - oy:y1 - oy, x0 - ox:x1 - ox]
    cv = lay*al + cv*(1 - al)
    # gentle vignette so the text panels sit on calm dark
    ys, xs = np.mgrid[0:H, 0:W].astype(np.float32)
    v = np.clip(np.sqrt(((xs - W/2)/(W*0.75))**2 + ((ys - bottom*0.8)/(H*0.7))**2), 0, 1)[..., None]**1.6
    return img(cv*(1 - 0.45*v) + NAVY*0.45*v)


def tile(name, w, h):
    """A graded photo cropped around its car, for the grid on the last slide."""
    ph, m = graded(name); bb = m.getbbox()
    s = min(w/((bb[2] - bb[0])*1.12), h/((bb[3] - bb[1])*1.25))
    cx, cy = (bb[0] + bb[2])/2*s, (bb[1] + bb[3])/2*s
    ph = ph.resize((round(ph.width*s), round(ph.height*s)), Image.LANCZOS)
    if ph.width < w or ph.height < h:      # never upscale past the frame: cover-fit instead
        k = max(w/ph.width, h/ph.height); ph = ph.resize((round(ph.width*k), round(ph.height*k)), Image.LANCZOS); cx *= k; cy *= k
    x0 = int(np.clip(cx - w/2, 0, ph.width - w)); y0 = int(np.clip(cy - h/2 + h*0.04, 0, ph.height - h))
    return ph.crop((x0, y0, x0 + w, y0 + h))


def save(im, name):
    p = os.path.join(OUT, f'toy-{name}.jpg'); im.convert('RGB').save(p, quality=93); print(p)


if __name__ == '__main__':
    for n, w in (('aa', 1760), ('corolla', 1840), ('gt', 1800), ('supra', 1700)):
        save(frame(n, w, W/2, 1420), n)
    save(frame('gt', 1940, W/2, 1660), 'cover')
    # last slide: the four as a clean 2x2 grid of photographs over a blurred, dark backdrop
    cv = ImageEnhance.Brightness(frame('supra', 1700, W/2, 1420).filter(ImageFilter.GaussianBlur(50))).enhance(0.45)
    tw, th, gap, top = 940, 500, 40, 1500
    for i, n in enumerate(CARS):
        x = 120 + (i % 2)*(tw + gap); y = top + (i//2)*(th + gap)
        t = tile(n, tw, th); mask = Image.new('L', (tw, th), 0)
        ImageDraw.Draw(mask).rounded_rectangle((0, 0, tw - 1, th - 1), radius=28, fill=255)
        cv.paste(t, (x, y), mask)
        ImageDraw.Draw(cv).rounded_rectangle((x, y, x + tw - 1, y + th - 1), radius=28, outline=(60, 84, 110), width=3)
    save(cv, 'ask')
    loom = Image.open(os.path.join(SRC, 'loom.png')).convert('RGB').resize((W, H), Image.LANCZOS); save(loom, 'loom')
