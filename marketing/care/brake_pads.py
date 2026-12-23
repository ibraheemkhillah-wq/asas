"""«اعتنِ بسيارتك»: how thick are your brake pads? — one DARK post, 2160x2700.

usage: python3 brake_pads.py <brand-kit dir> <out dir>
Photo: brake-pads-bg.jpg (Canva AI: orange caliper on a disc behind a dark wheel).
A thickness gauge 12 mm -> 0 mm (read right to left) with three zones, then three wear signs.
Layout in 1080 units; every line is placed from its measured ink box with >= 24 units clear.
"""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, sys.argv[1])
from PIL import Image, ImageDraw, ImageFilter
import numpy as np
from brand import ORANGE as O, WHITE as Wh, F, AR_BLACK, AR_BOLD, CT_FONT, LT_BOLD, LOGO_WHITE, load_icons, w_ar

K = 2; W, H = 1080*K, 1350*K; M = 64*K; R_ = W - M
TEAL = (22, 138, 128); DEEP = (8, 24, 41); SOFT = (176, 190, 206)
GREEN, YELLOW, RED = (52, 168, 96), (238, 178, 40), (222, 58, 52)
def S(v): return round(v*K)
_m = ImageDraw.Draw(Image.new('RGB', (8, 8)))
def ink(t, f, rtl=True):
    kw = dict(direction='rtl', language='ar') if rtl else {}
    b = _m.textbbox((0, 0), t, font=f, anchor='ls', **kw); return b      # (l, top, r, bottom) around baseline
def ar(d, xy, t, f, col, anchor='ms'): d.text(xy, t, font=f, fill=col, anchor=anchor, direction='rtl', language='ar')


def background():
    src = Image.open(os.path.join(HERE, 'brake-pads-bg.jpg')).convert('RGB').resize((W, H), Image.LANCZOS)
    SH = S(280)                                    # lower the photo: the caliper fills the band between title and panel
    im = Image.new('RGB', (W, H)); im.paste(src, (0, SH))
    fill = src.crop((0, 0, W, S(60))).resize((W, SH + S(60)), Image.LANCZOS).filter(ImageFilter.GaussianBlur(40))
    m = Image.linear_gradient('L').resize((W, SH + S(60))).point(lambda v: 255 if v < 200 else int(255*(255 - v)/55))
    im.paste(fill, (0, 0), m)
    a = np.asarray(im).astype(np.float32)
    ys = np.arange(H, dtype=np.float32)/K
    top = np.clip(1 - (ys - 300)/240, 0, 1)**1.2*0.86                 # calm dark top for the title
    bot = np.clip((ys - 740)/120, 0, 1)*0.9                           # deep floor for the gauge and signs
    k = np.maximum(top, bot)[:, None, None]
    return Image.fromarray((a*(1 - k) + np.array(DEEP, np.float32)*k).astype(np.uint8))


def chrome(cv):
    d = ImageDraw.Draw(cv)
    lg = Image.open(LOGO_WHITE).convert('RGBA'); lw = S(270); lg = lg.resize((lw, round(lw*lg.height/lg.width)), Image.LANCZOS)
    cv.paste(lg, (M - S(6), S(46)), lg)
    fb = F(AR_BOLD, S(26)); bh = S(58); by = S(50); label = 'اعتنِ بسيارتك'
    bw = w_ar(label, fb) + S(64); bx = R_ - bw
    d.rounded_rectangle((bx, by, R_, by + bh), radius=S(6), fill=TEAL)
    d.polygon([(bx, by + bh - S(22)), (bx, by + bh), (bx + S(22), by + bh)], fill=O)
    ar(d, (bx + bw/2, by + bh/2 + S(2)), label, fb, Wh, 'mm')
    ic = load_icons(S(34)); fc = F(CT_FONT, S(29)); y = S(1292); x = M
    for k_ in ('ig', 'fb'):
        cv.paste(ic[k_], (x, y - S(17)), ic[k_]); x += S(44)
    d.text((x + S(6), y + S(2)), 'callrenttr', font=fc, fill=Wh, anchor='lm')


def render(out):
    cv = background(); d = ImageDraw.Draw(cv)
    # ---- title, first ink top low under the header
    f1, f2 = F(AR_BLACK, S(62)), F(AR_BLACK, S(98))
    t1, t2 = 'كم بقي من سُمك', 'فحمات الفرامل؟'
    b1, b2 = ink(t1, f1), ink(t2, f2)
    y1 = S(236) - b1[1]; ar(d, (W/2, y1), t1, f1, Wh)
    y2 = y1 + b1[3] + S(28) - b2[1]; ar(d, (W/2, y2), t2, f2, O)

    # ---- gauge: 12 mm at the right, 0 at the left
    gx0, gx1 = M + S(24), R_ - S(24)
    X = lambda mm: gx0 + (gx1 - gx0)*mm/12
    zones = [(12, 6, GREEN, 'جيدة', 'لا داعي للقلق'),
             (6, 3, YELLOW, 'راقبها', 'افحصها كل شهر'),
             (3, 0, RED, 'بدّلها فوراً', 'الكبح أضعف وأخطر')]
    fz, fn = F(AR_BLACK, S(30)), F(AR_BOLD, S(22))
    nb = [ink(z[3], fz) for z in zones]; sb = [ink(z[4], fn) for z in zones]
    panel_top = S(806)
    yz = panel_top + S(40) - min(b[1] for b in nb)                     # zone names
    bar_top = yz + max(b[3] for b in nb) + S(24); bar_h = S(20)
    fnum = F(LT_BOLD, S(26))
    num_top = bar_top + bar_h + S(28)
    ynum = num_top - ink('12', fnum, False)[1]
    ynote = ynum + ink('12', fnum, False)[3] + S(26) - min(b[1] for b in sb)
    notes_bottom = ynote + max(b[3] for b in sb)

    # ---- wear signs
    fh = F(AR_BLACK, S(27)); hb = ink('علامات تآكل الفحمات', fh)
    yh = notes_bottom + S(40) - hb[1]
    chip_top = yh + hb[3] + S(24); chip_h = S(60)
    panel_bot = chip_top + chip_h + S(30)

    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    ld.rounded_rectangle((M, panel_top, R_, panel_bot), radius=S(26), fill=(10, 28, 48, 205), outline=(46, 72, 100, 255), width=S(2))
    cv = Image.alpha_composite(cv.convert('RGBA'), lay); d = ImageDraw.Draw(cv)

    for hi, lo, col, name, note in zones:
        a, b = X(12 - hi), X(12 - lo)                                    # pixel span (right = 12 mm)
        a, b = gx1 - (a - gx0), gx1 - (b - gx0)
        l, r = min(a, b), max(a, b)
        d.rounded_rectangle((l + S(3), bar_top, r - S(3), bar_top + bar_h), radius=S(11), fill=col)
        cx = (l + r)/2
        ar(d, (cx, yz), name, fz, col)
        ar(d, (cx, ynote), note, fn, SOFT)
    for mm in (12, 9, 6, 3, 0):
        x = gx1 - (X(12 - mm) - gx0)
        d.line((x, bar_top + bar_h + S(6), x, bar_top + bar_h + S(16)), fill=SOFT, width=S(2))
        d.text((x, ynum), f'{mm}', font=fnum, fill=Wh, anchor='ms')
    # unit, beside the 0 mark
    ar(d, (X(0) + S(46), ynum), 'مم', F(AR_BOLD, S(22)), SOFT)

    ar(d, (W/2, yh), 'علامات تآكل الفحمات', fh, Wh)
    signs = ['صرير عند الكبح', 'اهتزاز في الدواسة', 'مسافة توقّف أطول']
    fc = F(AR_BOLD, S(24)); gap = S(18); cw = (gx1 - gx0 - 2*gap)/3
    for i, t in enumerate(signs):
        x1 = gx1 - i*(cw + gap); x0 = x1 - cw
        d.rounded_rectangle((x0, chip_top, x1, chip_top + chip_h), radius=S(30), outline=O, width=S(3))
        b = ink(t, fc); ar(d, ((x0 + x1)/2, chip_top + chip_h/2 - (b[1] + b[3])/2), t, fc, Wh)
    chrome(cv)
    cv.convert('RGB').save(out, optimize=True); print(out, cv.size)
    return dict(title_bottom=(y2 + b2[3])/K, panel=(panel_top/K, panel_bot/K))


if __name__ == '__main__':
    os.makedirs(sys.argv[2], exist_ok=True)
    print(render(os.path.join(sys.argv[2], 'brake-pads.png')))
