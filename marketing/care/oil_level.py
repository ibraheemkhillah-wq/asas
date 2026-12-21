"""«اعتنِ بسيارتك»: how to read the engine-oil dipstick — one LIGHT post, 2160x2700.

usage: python3 oil_level.py <brand-kit dir> <out dir>
Photo: oil-dipstick.jpg (Canva AI, stick on white, tip left, MIN hole x~310, MAX hole x~1200 at 3200 px).
The amber film is trimmed back to midway between the holes (the ideal reading), the stick is
multiplied onto the page so its white backdrop vanishes, and a three-zone gauge sits under it.
Every line is placed from measured textbbox ink, with >= 24 units between neighbours.
"""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, sys.argv[1])
from PIL import Image, ImageDraw, ImageChops
import numpy as np
from brand import ORANGE as O, LOGONAVY as N, WHITE as Wh, F, AR_BLACK, AR_BOLD, CT_FONT, LT_BOLD, LOGO_NAVY, load_icons, w_ar

K = 2; W, H = 1080*K, 1350*K; M = 64*K; R_ = W - M
TEAL = (22, 138, 128); SOFTN = (96, 114, 136)
RED, GREEN, AMBER = (214, 52, 48), (40, 150, 84), (226, 150, 30)
def S(v): return round(v*K)
def ar(d, xy, t, f, fill, anchor='rs'): d.text(xy, t, font=f, fill=fill, anchor=anchor, direction='rtl', language='ar')
def ink(t, f, rtl=True):
    kw = dict(direction='rtl', language='ar') if rtl else {}
    return ImageDraw.Draw(Image.new('L', (1, 1))).textbbox((0, 0), t, font=f, anchor='ls', **kw)   # (l, top, r, bottom) vs baseline


def page():
    ys, xs = np.mgrid[0:H, 0:W].astype(np.float32)
    g = np.clip(np.sqrt(((xs - W/2)/W)**2 + ((ys - H*0.5)/H)**2)/0.75, 0, 1)[..., None]
    bg = np.array((255, 255, 255), np.float32)*(1 - g) + np.array((230, 236, 243), np.float32)*g
    return Image.fromarray(bg.astype(np.uint8)).convert('RGB')


def navy_icon(im):
    a = np.array(im).astype(np.float32); L = a[..., :3].mean(2, keepdims=True)/255
    a[..., :3] = np.array(N, np.float32)*L + 255*(1 - L)
    return Image.fromarray(a.astype(np.uint8), 'RGBA')


def chrome(cv):
    d = ImageDraw.Draw(cv)
    lg = Image.open(LOGO_NAVY).convert('RGBA'); lw = S(270); lg = lg.resize((lw, round(lw*lg.height/lg.width)), Image.LANCZOS)
    cv.paste(lg, (M - S(6), S(46)), lg)
    fb = F(AR_BOLD, S(26)); bh = S(58); by = S(50); label = 'اعتنِ بسيارتك'
    bw = w_ar(label, fb) + S(64); bx = R_ - bw
    d.rounded_rectangle((bx, by, R_, by + bh), radius=S(6), fill=TEAL)
    d.polygon([(bx, by + bh - S(22)), (bx, by + bh), (bx + S(22), by + bh)], fill=O)
    ar(d, (bx + bw/2, by + bh/2 + S(2)), label, fb, Wh, 'mm')
    ic = load_icons(S(34)); fc = F(CT_FONT, S(29)); y = S(1292); x = M
    for k in ('ig', 'fb'):
        im = navy_icon(ic[k]); cv.paste(im, (x, y - S(17)), im); x += S(44)
    d.text((x + S(6), y + S(2)), 'callrenttr', font=fc, fill=N, anchor='lm')


SRC_W, MIN_X, MAX_X, OIL_END = 3200, 310, 1200, 760   # photo coordinates
CROP = (20, 640, 2400, 900)


def stick_img(width):
    im = Image.open(os.path.join(HERE, 'oil-dipstick.jpg')).convert('RGB')
    a = np.asarray(im).astype(np.float32)
    # trim the amber film back to OIL_END: past it the knurled section turns to bare steel (feathered)
    xs = np.arange(a.shape[1], dtype=np.float32)
    keep = np.clip((OIL_END + 30 - xs)/60, 0, 1)[None, :, None]
    grey = a.mean(2, keepdims=True)*np.array([0.98, 1.0, 1.04]) + 14
    a = a*keep + np.clip(grey, 0, 255)*(1 - keep)
    im = Image.fromarray(a.clip(0, 255).astype(np.uint8)).crop(CROP)
    s = width/im.width
    return im.resize((width, round(im.height*s)), Image.LANCZOS), s


def put(cv, im, xy):
    x, y = xy; box = (x, y, x + im.width, y + im.height)
    base = cv.crop(box); mixed = ImageChops.multiply(base, im)
    ramp = np.clip((im.width - np.arange(im.width, dtype=np.float32))/(im.width*0.18), 0, 1)   # cut end fades out
    v = np.arange(im.height, dtype=np.float32)
    vr = np.clip(np.minimum(v, im.height - 1 - v)/(im.height*0.22), 0, 1)                   # soft top/bottom edge
    mask = Image.fromarray((np.outer(vr, ramp)*255).astype(np.uint8))
    cv.paste(Image.composite(mixed, base, mask), box)


def render(out):
    cv = page(); d = ImageDraw.Draw(cv); G = S(24)
    # ---- title: two lines, first ink top low under the header
    f1, f2 = F(AR_BLACK, S(68)), F(AR_BLACK, S(100))
    t1, t2 = 'كيف تقرأ مقياس', 'زيت المحرك؟'
    b1, b2 = ink(t1, f1), ink(t2, f2)
    y1 = S(236) - b1[1]; ar(d, (W/2, y1), t1, f1, N, 'ms')
    y2 = y1 + b1[3] + S(30) - b2[1]; ar(d, (W/2, y2), t2, f2, O, 'ms')
    title_bottom = y2 + b2[3]

    # ---- MIN / MAX tags, then the stick
    st, s = stick_img(W - 2*M + S(40)); sx = M - S(20)
    hx = lambda px: sx + (px - CROP[0])*s
    ft = F(LT_BOLD, S(24)); tag_h = S(44)
    tag_top = title_bottom + S(56)
    for label, px in (('MIN', MIN_X), ('MAX', MAX_X)):
        cx = hx(px); tw = d.textlength(label, font=ft) + S(32)
        d.rounded_rectangle((cx - tw/2, tag_top, cx + tw/2, tag_top + tag_h), radius=S(22), fill=N)
        d.text((cx, tag_top + tag_h/2 + S(1)), label, font=ft, fill=Wh, anchor='mm')
        d.polygon([(cx - S(10), tag_top + tag_h), (cx + S(10), tag_top + tag_h), (cx, tag_top + tag_h + S(12))], fill=N)
    stick_band = (680 - CROP[1])*s, (862 - CROP[1])*s          # metal ink rows inside the crop
    sy = round(tag_top + tag_h + S(36) - stick_band[0])
    put(cv, st, (sx, sy)); d = ImageDraw.Draw(cv)
    stick_bottom = sy + stick_band[1]

    # ---- three-zone gauge under the stick, aligned to the holes
    gy = stick_bottom + S(34); gh = S(16)
    x_tip, x_min, x_max = hx(55), hx(MIN_X), hx(MAX_X); x_end = x_max + (x_max - x_min)*0.55
    zones = [(x_tip, x_min, RED, 'منخفض', 'أضف زيتاً'),
             (x_min, x_max, GREEN, 'سليم', 'بين العلامتين'),
             (x_max, x_end, AMBER, 'زائد', 'يضرّ المحرك')]
    fz, fs = F(AR_BLACK, S(30)), F(AR_BOLD, S(22))
    nb = [ink(z[3], fz) for z in zones]; sb = [ink(z[4], fs) for z in zones]
    yn = gy + gh + S(28) - min(b[1] for b in nb)                      # one baseline per row
    ys_ = yn + max(b[3] for b in nb) + S(24) - min(b[1] for b in sb)
    gauge_bottom = ys_ + max(b[3] for b in sb)
    for i, (a, b, col, name, note) in enumerate(zones):
        d.rounded_rectangle((a + S(3), gy, b - S(3), gy + gh), radius=S(8), fill=col)
        half = max(w_ar(name, fz), w_ar(note, fs))/2
        cx = max((a + b)/2, M + half)                                  # keep labels inside the margin
        ar(d, (cx, yn), name, fz, col, 'ms')
        ar(d, (cx, ys_), note, fs, SOFTN, 'ms')
    # ---- steps card
    steps = ['أوقف المحرك على أرض مستوية وانتظر 5 إلى 10 دقائق',
             'اسحب المقياس وامسحه بقطعة قماش نظيفة',
             'أعِده إلى مكانه حتى النهاية ثم اسحبه مجدداً',
             'اقرأ أثر الزيت: يجب أن يكون بين العلامتين']
    top = gauge_bottom + S(44); bar_h = S(74); bar_gap = S(30); foot_top = S(1262)
    bot = foot_top - bar_gap - bar_h - bar_gap
    d.rounded_rectangle((M, top, R_, bot), radius=S(24), fill=(255, 255, 255), outline=(222, 229, 238), width=S(2))
    fst, fn = F(AR_BOLD, S(29)), F(LT_BOLD, S(26))
    rows = len(steps); rh = (bot - top - S(24))/rows
    for i, t in enumerate(steps):
        cy = top + S(12) + rh*(i + 0.5)
        cx = R_ - S(58); rr = S(24)
        d.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), fill=TEAL)
        d.text((cx, cy + S(1)), str(i + 1), font=fn, fill=Wh, anchor='mm')
        b = ink(t, fst); ar(d, (cx - rr - S(22), cy - (b[1] + b[3])/2), t, fst, N)
        if i < rows - 1:
            ly = top + S(12) + rh*(i + 1)
            d.line((M + S(40), ly, R_ - S(40), ly), fill=(232, 237, 244), width=S(2))
    # ---- tip bar: navy plate, teal side line
    ty = bot + bar_gap
    d.rounded_rectangle((M, ty, R_, ty + bar_h), radius=S(14), fill=N)
    d.rectangle((R_ - S(10), ty, R_, ty + bar_h), fill=TEAL)
    tip = 'افحص المستوى قبل كل سفر طويل، وغيّر الزيت في موعده'
    ftp = F(AR_BOLD, S(27)); b = ink(tip, ftp)
    ar(d, (W/2, ty + bar_h/2 - (b[1] + b[3])/2), tip, ftp, Wh, 'ms')
    chrome(cv)
    cv.save(out, optimize=True); print(out, cv.size)
    return dict(title_bottom=title_bottom/K, tag_top=tag_top/K, stick=(sy/K, stick_bottom/K),
                gauge=(gy/K, gauge_bottom/K), card=(top/K, bot/K), bar=(ty/K, (ty + bar_h)/K))


if __name__ == '__main__':
    os.makedirs(sys.argv[2], exist_ok=True)
    print(render(os.path.join(sys.argv[2], 'oil-level.png')))
