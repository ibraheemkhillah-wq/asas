"""Turkey traffic fines 2027 - light carousel (6 slides, 2160x2700). Photos: Canva AI (fines27-*.jpg).
Amounts = 2026 fine x 1.2783 (the 2027 revaluation rate from TÜİK's October PPI), applied from 1 January 2027.
usage: python3 fines27.py <brand-kit dir> <out dir>"""
import sys, os
import news_carousel as nc
from PIL import Image, ImageFilter
import numpy as np
nc.hires(); nc.THEME = 'light'; nc.SECTION = 'news'
nc.SOURCE = 'المصدر: هيئة الإحصاء التركية TÜİK وصحيفة Sabah'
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


def fines_slide(page, chip_t, title, rows, note):
    cv = soft_bg('fines27-2-form.jpg'); d = nc.Draw(cv); nc.chrome(cv, d, page, TOTAL)
    y = chip(d, chip_t, 236)
    y = heading(d, title, y + 30)
    rh, gap = 150, 20; top = y + 40
    for i, (ic, name, old, new) in enumerate(rows):
        y0 = top + i*(rh + gap); box = (M, y0, R_, y0 + rh); shadow_card(cv, box); d = nc.Draw(cv)
        cy = y0 + rh/2
        d.ellipse((R_ - 30 - 72, cy - 36, R_ - 30, cy + 36), fill=(253, 236, 226, 255))
        paste_c(cv, icon(ic, 40, O), R_ - 66, cy); d = nc.Draw(cv)
        fa = F(LT, 48); ua, da, wa = ink(new, fa, False)
        room = (R_ - 124) - (M + 30 + wa + 14 + 80) - 28              # clear of the amount and its 2027 tag
        fn = F(AR, 35); u, dn, w = ink(name, fn)
        while w > room: fn = F(AR, fn.size - 1); u, dn, w = ink(name, fn)
        d.text((R_ - 124, cy + (u - dn)/2), name, font=fn, fill=N + (255,), anchor='rs', direction='rtl', language='ar')
        fa = F(LT, 48); ua, da, wa = ink(new, fa, False); fo = F(LT, 26); uo, do, wo = ink(old, fo, False)
        blk = ua + da + 12 + uo + do; by = cy - blk/2
        d.text((M + 32, by + ua), new, font=fa, fill=N + (255,), anchor='ls', direction='ltr', language='en')
        ob = by + ua + da + 12 + uo
        d.text((M + 32, ob), old, font=fo, fill=GREY + (255,), anchor='ls', direction='ltr', language='en')
        d.line([(M + 30, ob - uo*0.38), (M + 34 + wo, ob - uo*0.38)], fill=GREY + (255,), width=2)
        d.rounded_rectangle((M + 30 + wa + 14, by + ua - 34, M + 30 + wa + 14 + 80, by + ua - 4), radius=15, fill=O + (255,))
        d.text((M + 30 + wa + 14 + 40, by + ua - 19), '2027', font=F(LT, 21), fill=N + (255,), anchor='mm', direction='ltr', language='en')
    end = top + len(rows)*(rh + gap) - gap
    fnote = F(ARB, 25); u, dn, w = ink(note, fnote)
    d.text((R_, end + 26 + u), note, font=fnote, fill=GREY + (255,), anchor='rs', direction='rtl', language='ar')
    nc.source_line(d, R_, 1252)
    print(page, 'title->', round(y), '| rows', round(top), '-', round(end), '| note bottom', round(end + 26 + u + dn))
    return cv


def rate_slide(page):
    cv = soft_bg('fines27-2-form.jpg', blur=10, wash=0.72); d = nc.Draw(cv); nc.chrome(cv, d, page, TOTAL)
    box = (M, 290, R_, 1190); shadow_card(cv, box, r=30, a=45); d = nc.Draw(cv)
    cx = W/2; y = chip(d, 'ما الذي تغيّر؟', 404, x=cx + 120)
    f = F(LT, 200); u, dn, w = ink('27.83%', f, False); base = y + 40 + u
    d.text((cx, base), '27.83%', font=f, fill=N + (255,), anchor='ms', direction='ltr', language='en')
    d.rounded_rectangle((cx - 90, base + dn + 18, cx + 90, base + dn + 28), radius=5, fill=O + (255,))
    y = heading(d, [('زيادة على جميع غرامات المرور', N, 42), ('اعتباراً من 1 يناير 2027', GREY, 34)], base + dn + 60, x=cx, anchor='ms', gap=24)
    # example: red light
    ey = y + 56; d.line([(M + 60, ey), (R_ - 60, ey)], fill=(226, 231, 238, 255), width=2); ey += 40
    fl = F(ARB, 30); u, dn, w = ink('مثال: تجاوز الإشارة الحمراء', fl)
    d.text((cx, ey + u), 'مثال: تجاوز الإشارة الحمراء', font=fl, fill=GREY + (255,), anchor='ms', direction='rtl', language='ar')
    ry = ey + u + dn + 34
    fo = F(LT, 44); fn = F(LT, 60); uo, do, wo = ink('5,000 TL', fo, False); un, dn2, wn = ink('6,391 TL', fn, False)
    gapx = 90; tot = wo + gapx + wn; x0 = cx - tot/2; base = ry + un
    d.text((x0, base), '5,000 TL', font=fo, fill=GREY + (255,), anchor='ls', direction='ltr', language='en')
    d.line([(x0 - 2, base - uo*0.38), (x0 + wo + 2, base - uo*0.38)], fill=GREY + (255,), width=3)
    ax = x0 + wo + gapx/2; d.polygon([(ax - 14, base - un/2 - 14), (ax + 14, base - un/2), (ax - 14, base - un/2 + 14)], fill=O + (255,))
    d.text((x0 + wo + gapx, base), '6,391 TL', font=fn, fill=N + (255,), anchor='ls', direction='ltr', language='en')
    ft = F(ARB, 26); u2, d2, w2 = ink('2026', ft, False)
    d.text((x0 + wo/2, base + dn2 + 22 + u2), '2026', font=ft, fill=GREY + (255,), anchor='ms', direction='ltr', language='en')
    d.text((x0 + wo + gapx + wn/2, base + dn2 + 22 + u2), '2027', font=ft, fill=O + (255,), anchor='ms', direction='ltr', language='en')
    nc.source_line(d, R_, 1252)
    print(page, 'rate card 300-1180 | example bottom', round(base + dn2 + 22 + u2 + d2))
    return cv


def discount_slide(page):
    cv = soft_bg('fines27-2-form.jpg', blur=10, wash=0.72); d = nc.Draw(cv); nc.chrome(cv, d, page, TOTAL)
    box = (M, 290, R_, 1190); shadow_card(cv, box, r=30, a=45); d = nc.Draw(cv)
    cx = W/2; y = chip(d, 'نصيحة توفّر عليك', 380, x=cx + 135)
    f = F(LT, 210); u, dn, w = ink('25%', f, False); base = y + 40 + u
    d.text((cx, base), '25%', font=f, fill=N + (255,), anchor='ms', direction='ltr', language='en')
    d.rounded_rectangle((cx - 90, base + dn + 18, cx + 90, base + dn + 28), radius=5, fill=O + (255,))
    y = heading(d, [('خصم عند دفع الغرامة', N, 46), ('خلال 15 يوماً من تاريخ التبليغ', GREY, 34)], base + dn + 60, x=cx, anchor='ms', gap=24)
    ey = y + 56; d.line([(M + 60, ey), (R_ - 60, ey)], fill=(226, 231, 238, 255), width=2); ey += 40
    fl = F(ARB, 30); u, dn, w = ink('غرامة الإشارة الحمراء في 2027', fl)
    d.text((cx, ey + u), 'غرامة الإشارة الحمراء في 2027', font=fl, fill=GREY + (255,), anchor='ms', direction='rtl', language='ar')
    ry = ey + u + dn + 34
    fo = F(LT, 44); fn = F(LT, 60); uo, do, wo = ink('6,391 TL', fo, False); un, dn2, wn = ink('4,793 TL', fn, False)
    gapx = 90; tot = wo + gapx + wn; x0 = cx - tot/2; base = ry + un
    d.text((x0, base), '6,391 TL', font=fo, fill=GREY + (255,), anchor='ls', direction='ltr', language='en')
    d.line([(x0 - 2, base - uo*0.38), (x0 + wo + 2, base - uo*0.38)], fill=GREY + (255,), width=3)
    ax = x0 + wo + gapx/2; d.polygon([(ax - 14, base - un/2 - 14), (ax + 14, base - un/2), (ax - 14, base - un/2 + 14)], fill=O + (255,))
    d.text((x0 + wo + gapx, base), '4,793 TL', font=fn, fill=N + (255,), anchor='ls', direction='ltr', language='en')
    ft = F(ARB, 26); u2, d2, w2 = ink('بعد الخصم', ft)
    d.text((x0 + wo + gapx + wn/2, base + dn2 + 22 + u2), 'بعد الخصم', font=ft, fill=O + (255,), anchor='ms', direction='rtl', language='ar')
    nc.source_line(d, R_, 1252)
    print(page, 'discount example bottom', round(base + dn2 + 22 + u2 + d2))
    return cv


NOTE = 'المبالغ محسوبة بنسبة 27.83% وتُطبّق من 1 يناير 2027'
SLIDES = [
    lambda p: nc.cover(dict(bg='fines27-1-cover.jpg', stack=[
        ('غرامات المرور في تركيا', N, Wh, 58), ('ترتفع 27.83%', Wh, N, 84), ('من 1 يناير 2027', O, N, 62)]), p, TOTAL),
    rate_slide,
    lambda p: fines_slide(p, 'مخالفات يومية شائعة', [('كم ستدفع في 2027؟', N, 58)], [
        ('traffic', 'تجاوز الإشارة الحمراء', '5,000 TL', '6,391 TL'),
        ('smartphone', 'استخدام الهاتف أثناء القيادة', '5,000 TL', '6,391 TL'),
        ('airline_seat_recline_normal', 'عدم ربط حزام الأمان', '2,500 TL', '3,196 TL'),
        ('speed', 'تجاوز السرعة (حتى)', '30,000 TL', '38,349 TL')], NOTE),
    lambda p: fines_slide(p, 'المخالفات الأشدّ', [('غرامات بمئات الآلاف', N, 58)], [
        ('sports_mma', 'النزول من السيارة للشجار', '180,000 TL', '230,094 TL'),
        ('tire_repair', 'التفحيط (الدرفت)', '140,000 TL', '178,962 TL'),
        ('swap_horiz', 'التنقل الخطِر بين المسارات', '90,000 TL', '115,047 TL'),
        ('no_drinks', 'القيادة تحت تأثير الكحول', '25,000 TL', '31,958 TL')], NOTE),
    discount_slide,
    lambda p: nc.ask(dict(bg='fines27-4-ask-low.jpg', chip='شاركنا رأيك', top=470, lines=[
        ('برأيك.. أيّ مخالفة', N, 70), ('هي الأخطر؟', O, 100)]), p, TOTAL),
]

if __name__ == '__main__':
    out = sys.argv[2]; os.makedirs(out, exist_ok=True)
    for i, fn in enumerate(SLIDES, 1):
        p = os.path.join(out, f'fines27-{i}.png'); fn(i).convert('RGB').save(p, optimize=True)
