"""Turkey traffic fines 2027 - light carousel (6 slides, 2160x2700). Photos: Canva AI (fines27-*.jpg).
Amounts = 2026 fine x 1.2783 (the 2027 revaluation rate from TÜİK's October PPI), applied from 1 January 2027.
usage: python3 fines27.py <brand-kit dir> <out dir>"""
import sys, os
import news_carousel as nc
from PIL import Image, ImageFilter
import numpy as np
nc.hires(); nc.THEME = 'light'; nc.SECTION = 'news'
SRC = nc.SOURCE = 'المصدر: هيئة الإحصاء التركية TÜİK وصحيفة Sabah'
K, W, H, M, R_ = nc.K, nc.W, nc.H, nc.M, nc.R_
O, N, Wh, LIGHT = nc.O, nc.LOGONAVY, nc.Wh, nc.LIGHT
GREY = (128, 140, 156); HERE = os.path.dirname(os.path.abspath(__file__)); TOTAL = 6
F = lambda n, s: nc.F(n, s)
AR, ARB, LT = nc.AR_BLACK, nc.AR_BOLD, nc.LT_TEXT


def ink(t, f, ar=True):
    kw = dict(direction='rtl', language='ar') if ar else dict(direction='ltr', language='en')
    l, tp, r, b = nc._m.textbbox((0, 0), t, font=f.real, anchor='ls', **kw); return -tp/K, b/K, (r - l)/K


def icon(name, px, col):
    a = Image.open(os.path.join(HERE, 'icons27', name + '.png')).split()[3]; a = a.crop(a.getbbox())
    s = px*K/max(a.size); a = a.resize((round(a.width*s), round(a.height*s)), Image.LANCZOS)
    im = Image.new('RGBA', a.size, col + (0,)); im.putalpha(a); return im


def paste_c(cv, im, cx, cy): cv.alpha_composite(im, (round(cx*K - im.width/2), round(cy*K - im.height/2)))


def soft_bg(name, blur=14, wash=0.80):
    cv = nc.bg(name).filter(ImageFilter.GaussianBlur(blur*K))
    return Image.blend(cv, Image.new('RGBA', cv.size, LIGHT + (255,)), wash)


def photo_bg(name, wash_from=470, wash_to=720, top_wash=0.88):
    """The photo stays visible; a soft white wash rises under the cards and behind the logo row."""
    cv = nc.bg(name); ys = np.arange(H*K, dtype=np.float32)/K
    for a_ in (np.clip(1 - ys/260, 0, 1)**0.9*top_wash, np.clip((ys - wash_from)/(wash_to - wash_from), 0, 1)**1.2*0.88):
        lay = Image.new('RGBA', cv.size, LIGHT + (0,))
        lay.putalpha(Image.fromarray((np.repeat(a_[:, None], W*K, 1)*255).astype(np.uint8))); cv.alpha_composite(lay)
    return cv


def tag(d, x, y, t, f, col, bg_):
    u, dn, w = ink(t, f); d.rounded_rectangle((x - w - 28, y, x, y + u + dn + 18), radius=8, fill=bg_ + (255,))
    d.text((x - 14, y + 9 + u), t, font=f, fill=col + (255,), anchor='rs', direction='rtl', language='ar'); return y + u + dn + 18


def shadow_card(cv, box, r=24, a=40):
    lay = Image.new('RGBA', cv.size, (0, 0, 0, 0)); d = nc.Draw(lay)
    d.rounded_rectangle((box[0], box[1] + 8, box[2], box[3] + 8), radius=r, fill=(20, 40, 70, a))
    cv.alpha_composite(lay.filter(ImageFilter.GaussianBlur(14*K)))
    d = nc.Draw(cv); d.rounded_rectangle(box, radius=r, fill=(255, 255, 255, 255))


def chip(d, t, y, x=None):
    f = F(ARB, 30); u, dn, w = ink(t, f); ew = w + 44; eh = 56; x1 = R_ if x is None else x
    d.rectangle((x1 - ew, y, x1, y + eh), fill=O + (255,))
    d.text((x1 - ew/2, y + eh/2 + 2), t, font=f, fill=N + (255,), anchor='mm', direction='rtl', language='ar')
    return y + eh


def heading(d, lines, top, x=R_, anchor='rs', gap=20):
    y = top; prev = None
    for t, col, size in lines:
        f = F(AR, size); u, dn, w = ink(t, f)
        y = y + u if prev is None else y + prev + gap + u
        d.text((x, y), t, font=f, fill=col + (255,), anchor=anchor, direction='rtl', language='ar'); prev = dn
    return y + prev


def fines_slide(page, bgname, chip_t, title, rows, note):
    cv = photo_bg(bgname, 430, 640); d = nc.Draw(cv); nc.chrome(cv, d, page, TOTAL)
    n = len(rows); rh, gap = (134, 16) if n <= 3 else (118, 14)
    top = 1196 - (n*(rh + gap) - gap) - 44                     # rows end above the note line
    ft = F(AR, 52); u, dn, w = ink(title, ft); th = u + dn + 34; tt = top - 26 - th
    d.rectangle((R_ - w - 60, tt, R_, tt + th), fill=N + (255,)); d.rectangle((R_ - 8, tt, R_, tt + th), fill=O + (255,))
    d.text((R_ - 30, tt + 17 + u), title, font=ft, fill=Wh + (255,), anchor='rs', direction='rtl', language='ar')
    chip(d, chip_t, tt - 56)
    for i, (ic, name, small, old, new) in enumerate(rows):
        y0 = top + i*(rh + gap); box = (M, y0, R_, y0 + rh); shadow_card(cv, box); d = nc.Draw(cv)
        cy = y0 + rh/2
        d.ellipse((R_ - 30 - 70, cy - 35, R_ - 30, cy + 35), fill=(253, 236, 226, 255))
        paste_c(cv, icon(ic, 38, O), R_ - 65, cy); d = nc.Draw(cv)
        fa = F(LT, 46); ua, da, wa = ink(new, fa, False); fo = F(LT, 25); uo, do, wo = ink(old, fo, False)
        room = (R_ - 122) - (M + 30 + wa + 14 + 80) - 28
        fn = F(AR, 34); fs = F(ARB, 23)
        while True:
            u, dn, w = ink(name, fn); us, ds, ws = ink(small, fs) if small else (0, 0, 0)
            if max(w, ws) <= room or fn.size <= 26: break
            fn = F(AR, fn.size - 1)
        if small:                                              # name, then its qualifier smaller underneath
            blk = u + dn + 8 + us + ds; b1 = cy - blk/2 + u
            d.text((R_ - 122, b1), name, font=fn, fill=N + (255,), anchor='rs', direction='rtl', language='ar')
            d.text((R_ - 122, b1 + dn + 8 + us), small, font=fs, fill=GREY + (255,), anchor='rs', direction='rtl', language='ar')
        else:
            d.text((R_ - 122, cy + (u - dn)/2), name, font=fn, fill=N + (255,), anchor='rs', direction='rtl', language='ar')
        blk = ua + da + 12 + uo + do; by = cy - blk/2
        d.text((M + 32, by + ua), new, font=fa, fill=N + (255,), anchor='ls', direction='ltr', language='en')
        ob = by + ua + da + 12 + uo
        d.text((M + 32, ob), old, font=fo, fill=GREY + (255,), anchor='ls', direction='ltr', language='en')
        d.line([(M + 30, ob - uo*0.38), (M + 34 + wo, ob - uo*0.38)], fill=GREY + (255,), width=2)
        d.rounded_rectangle((M + 30 + wa + 14, by + ua - 34, M + 30 + wa + 14 + 80, by + ua - 4), radius=15, fill=O + (255,))
        d.text((M + 30 + wa + 14 + 40, by + ua - 19), '2027', font=F(LT, 21), fill=N + (255,), anchor='mm', direction='ltr', language='en')
    end = top + n*(rh + gap) - gap
    fnote = F(ARB, 25); u, dn, w = ink(note, fnote)
    d.text((R_, end + 24 + u), note, font=fnote, fill=GREY + (255,), anchor='rs', direction='rtl', language='ar')
    print(page, 'chip', round(tt - 56), '| title', round(tt), '-', round(tt + th), '| rows', round(top), '-', round(end), '| note bottom', round(end + 24 + u + dn))
    return cv


def rate_slide(page):
    cv = photo_bg('fines27-2-road.jpg', 520, 700); d = nc.Draw(cv); nc.chrome(cv, d, page, TOTAL)
    box = (M, 500, R_, 1212); shadow_card(cv, box, r=30, a=55); d = nc.Draw(cv)
    cx = W/2; y = chip(d, 'ما الذي تغيّر؟', 532, x=cx + 120)
    f = F(LT, 150); u, dn, w = ink('27.83%', f, False); base = y + 40 + u
    d.text((cx, base), '27.83%', font=f, fill=N + (255,), anchor='ms', direction='ltr', language='en')
    d.rounded_rectangle((cx - 90, base + dn + 18, cx + 90, base + dn + 28), radius=5, fill=O + (255,))
    y = heading(d, [('زيادة على جميع غرامات المرور', N, 42), ('اعتباراً من 1 يناير 2027', GREY, 34)], base + dn + 50, x=cx, anchor='ms', gap=18)
    # example: red light
    ey = y + 34; d.line([(M + 60, ey), (R_ - 60, ey)], fill=(226, 231, 238, 255), width=2); ey += 40
    fl = F(ARB, 30); u, dn, w = ink('مثال: تجاوز الإشارة الحمراء (المرة الأولى)', fl)
    d.text((cx, ey + u), 'مثال: تجاوز الإشارة الحمراء (المرة الأولى)', font=fl, fill=GREY + (255,), anchor='ms', direction='rtl', language='ar')
    ry = ey + u + dn + 28
    fo = F(LT, 44); fn = F(LT, 60); uo, do, wo = ink('5,000 TL', fo, False); un, dn2, wn = ink('6,391 TL', fn, False)
    gapx = 90; tot = wo + gapx + wn; x0 = cx - tot/2; base = ry + un
    d.text((x0, base), '5,000 TL', font=fo, fill=GREY + (255,), anchor='ls', direction='ltr', language='en')
    d.line([(x0 - 2, base - uo*0.38), (x0 + wo + 2, base - uo*0.38)], fill=GREY + (255,), width=3)
    ax = x0 + wo + gapx/2; d.polygon([(ax - 14, base - un/2 - 14), (ax + 14, base - un/2), (ax - 14, base - un/2 + 14)], fill=O + (255,))
    d.text((x0 + wo + gapx, base), '6,391 TL', font=fn, fill=N + (255,), anchor='ls', direction='ltr', language='en')
    ft = F(ARB, 26); u2, d2, w2 = ink('2026', ft, False)
    d.text((x0 + wo/2, base + dn2 + 22 + u2), '2026', font=ft, fill=GREY + (255,), anchor='ms', direction='ltr', language='en')
    d.text((x0 + wo + gapx + wn/2, base + dn2 + 22 + u2), '2027', font=ft, fill=O + (255,), anchor='ms', direction='ltr', language='en')
    print(page, 'rate card 300-1180 | example bottom', round(base + dn2 + 22 + u2 + d2))
    return cv


def discount_slide(page):
    cv = photo_bg('fines27-5-pay.jpg', 520, 700); d = nc.Draw(cv); nc.chrome(cv, d, page, TOTAL)
    box = (M, 500, R_, 1212); shadow_card(cv, box, r=30, a=55); d = nc.Draw(cv)
    cx = W/2; y = chip(d, 'نصيحة توفّر عليك', 532, x=cx + 135)
    f = F(LT, 160); u, dn, w = ink('25%', f, False); base = y + 40 + u
    d.text((cx, base), '25%', font=f, fill=N + (255,), anchor='ms', direction='ltr', language='en')
    d.rounded_rectangle((cx - 90, base + dn + 18, cx + 90, base + dn + 28), radius=5, fill=O + (255,))
    y = heading(d, [('خصم عند دفع الغرامة', N, 46), ('خلال 15 يوماً من تاريخ التبليغ', GREY, 34)], base + dn + 50, x=cx, anchor='ms', gap=18)
    ey = y + 34; d.line([(M + 60, ey), (R_ - 60, ey)], fill=(226, 231, 238, 255), width=2); ey += 40
    fl = F(ARB, 30); u, dn, w = ink('غرامة الإشارة الحمراء في 2027', fl)
    d.text((cx, ey + u), 'غرامة الإشارة الحمراء في 2027', font=fl, fill=GREY + (255,), anchor='ms', direction='rtl', language='ar')
    ry = ey + u + dn + 28
    fo = F(LT, 44); fn = F(LT, 60); uo, do, wo = ink('6,391 TL', fo, False); un, dn2, wn = ink('4,793 TL', fn, False)
    gapx = 90; tot = wo + gapx + wn; x0 = cx - tot/2; base = ry + un
    d.text((x0, base), '6,391 TL', font=fo, fill=GREY + (255,), anchor='ls', direction='ltr', language='en')
    d.line([(x0 - 2, base - uo*0.38), (x0 + wo + 2, base - uo*0.38)], fill=GREY + (255,), width=3)
    ax = x0 + wo + gapx/2; d.polygon([(ax - 14, base - un/2 - 14), (ax + 14, base - un/2), (ax - 14, base - un/2 + 14)], fill=O + (255,))
    d.text((x0 + wo + gapx, base), '4,793 TL', font=fn, fill=N + (255,), anchor='ls', direction='ltr', language='en')
    ft = F(ARB, 26); u2, d2, w2 = ink('بعد الخصم', ft)
    d.text((x0 + wo + gapx + wn/2, base + dn2 + 22 + u2), 'بعد الخصم', font=ft, fill=O + (255,), anchor='ms', direction='rtl', language='ar')
    print(page, 'discount example bottom', round(base + dn2 + 22 + u2 + d2))
    return cv


def cover(page):
    cv = nc.bg('fines27-1-cover.jpg'); ys = np.arange(H*K, dtype=np.float32)/K
    for a_ in (np.clip(1 - ys/230, 0, 1)**1.4*0.55, np.clip((ys - 1150)/150, 0, 1)*0.85):
        lay = Image.new('RGBA', cv.size, LIGHT + (0,))
        lay.putalpha(Image.fromarray((np.repeat(a_[:, None], W*K, 1)*255).astype(np.uint8))); cv.alpha_composite(lay)
    d = nc.Draw(cv); nc.chrome(cv, d, page, TOTAL)
    y = 330
    for txt, fill, inkc, size in (('غرامات المرور في تركيا', N, Wh, 50), ('ترتفع 27.83%', Wh, N, 74), ('من 1 يناير 2027', O, N, 54)):
        f = F(AR, size); u, dn, w = ink(txt, f); h = u + dn + 2*round(size*0.36); bw = w + 60
        d.rectangle((R_ - bw, y, R_, y + h), fill=fill + (255,), outline=(N + (255,)) if fill == Wh else None, width=3 if fill == Wh else 0)
        d.text((R_ - 30, y + round(size*0.36) + u), txt, font=f, fill=inkc + (255,), anchor='rs', direction='rtl', language='ar'); y += h
    nc.source_line(d, R_, 1252)
    print(page, 'cover plates 330 -', round(y))
    return cv


NOTE = 'المبالغ محسوبة بنسبة 27.83% وتُطبّق من 1 يناير 2027'
SLIDES = [
    cover,
    rate_slide,
    lambda p: fines_slide(p, 'fines27-3-city.jpg', 'مخالفات يومية شائعة', 'كم ستدفع في 2027؟', [
        ('traffic', 'تجاوز الإشارة الحمراء', '(المرة الأولى)', '5,000 TL', '6,391 TL'),
        ('smartphone', 'استخدام الهاتف أثناء القيادة', None, '5,000 TL', '6,391 TL'),
        ('airline_seat_recline_normal', 'عدم ربط حزام الأمان', None, '2,500 TL', '3,196 TL'),
        ('speed', 'تجاوز السرعة', '(تصل إلى)', '30,000 TL', '38,349 TL')], NOTE),
    lambda p: fines_slide(p, 'fines27-4-police.jpg', 'المخالفات الأشدّ', 'غرامات تتجاوز 100 ألف ليرة', [
        ('sports_mma', 'النزول من السيارة بغرض الشجار', None, '180,000 TL', '230,094 TL'),
        ('tire_repair', 'التفحيط (الدرفت)', None, '140,000 TL', '178,962 TL'),
        ('swap_horiz', 'التنقل الخطِر بين المسارات', None, '90,000 TL', '115,047 TL')], NOTE),
    discount_slide,
    lambda p: nc.ask(dict(bg='fines27-4-ask-low.jpg', chip='شاركنا رأيك', top=470, lines=[
        ('برأيك.. أيّ مخالفة', N, 70), ('هي الأخطر؟', O, 100)]), p, TOTAL),
]

if __name__ == '__main__':
    out = sys.argv[2]; os.makedirs(out, exist_ok=True)
    for i, fn in enumerate(SLIDES, 1):
        nc.SOURCE = SRC if i == 1 else None
        p = os.path.join(out, f'fines27-{i}.png'); fn(i).convert('RGB').save(p, optimize=True)
