"""Three end-card layouts where $27 is the hero. usage: python3 endcard_options.py -> endcard-options.jpg (+ endcard-opt-{1,2,3}.png)"""
import os
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE)
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import reel as R
Fm, B = R.Fm, R.B
W, H, OR, WH, NAVY = R.W, R.H, R.OR, R.WH, R.NAVY

def price(size, col=OR, stroke=12):                      # "$27" in the brand Latin face, same outline + shadow style
    return Fm.outline_text('$27', size, col, stroke, B.LT_BOLD, rtl=False)
def txt(t, size, col=WH, stroke=7, font=B.AR_BLACK): return R.fit(t, size, col, font=font, stroke=stroke) if font == B.AR_BLACK else Fm.outline_text(t, size, col, stroke, font)
SMALL = 'NotoKufiArabic-Medium.ttf'

def base():
    return R.end_bg()
def footer(fr, y):
    """logo, contacts, date pill, note (same as now)"""
    E = R.E
    Fm.put(fr, E['logo'], W / 2, y)
    cy = y + E['logo'].height / 2 + 30 + E['cont'].height / 2; Fm.put(fr, E['cont'], W / 2, cy)
    Fm.put(fr, E['date'], W / 2, cy + E['cont'].height / 2 + 85)
    Fm.put(fr, E['note'], W / 2, 1800)

def opt1():                                              # giant $27 floating in the middle
    fr = base()
    Fm.put(fr, txt('عرض 2027 الحصري', 84), W / 2, 240)
    Fm.put(fr, txt('أسعارنا تبدأ من', 62), W / 2, 375)
    Fm.put(fr, price(330), W / 2, 625)
    Fm.put(fr, txt('باليوم', 84), W / 2, 845)
    Fm.put(fr, txt('لعقود 10 أيام أو أكثر', 36, WH, 4, SMALL), W / 2, 945)
    footer(fr, 1130); return fr

def badge(r=300):                                        # round orange sticker with the price inside
    pad = 70; S = 2 * (r + pad); L = Image.new('RGBA', (S, S), (0, 0, 0, 0))
    sh = Image.new('RGBA', (S, S), (0, 0, 0, 0)); ImageDraw.Draw(sh).ellipse((pad, pad + 16, S - pad, S - pad + 16), fill=(20, 40, 70, 110))
    L.alpha_composite(sh.filter(ImageFilter.GaussianBlur(18)))
    d = ImageDraw.Draw(L)
    d.ellipse((pad - 10, pad - 10, S - pad + 10, S - pad + 10), fill=WH + (255,))          # white ring
    d.ellipse((pad, pad, S - pad, S - pad), fill=OR + (255,))
    d.ellipse((pad + 22, pad + 22, S - pad - 22, S - pad - 22), outline=(255, 214, 186, 255), width=4)
    c = S / 2
    def mid(t, size, y, font, rtl=True, col=WH):
        kw = dict(font=B.F(font, size), anchor='mm', **(Fm.AR if rtl else {}))
        d.text((c, y), t, fill=col + (255,), stroke_width=3 if not rtl else 0, stroke_fill=NAVY + (255,), **kw)
    mid('تبدأ من', 52, c - 180, B.AR_BLACK)
    mid('$27', 230, c + 5, B.LT_BOLD, rtl=False)
    mid('باليوم', 60, c + 185, B.AR_BLACK)
    return L
def opt2():                                              # round price sticker
    fr = base()
    Fm.put(fr, txt('عرض 2027 الحصري', 90), W / 2, 250)
    Fm.put(fr, badge(270), W / 2, 640)
    Fm.put(fr, txt('لعقود 10 أيام أو أكثر', 36, WH, 4, SMALL), W / 2, 965)
    footer(fr, 1140); return fr

def pill_price():                                        # wide orange pill, huge $27 with the small words beside it
    w, h, pad = 900, 300, 60
    L = Image.new('RGBA', (w + 2 * pad, h + 2 * pad), (0, 0, 0, 0))
    sh = Image.new('RGBA', L.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((pad, pad + 16, pad + w, pad + h + 16), radius=h // 2, fill=(20, 40, 70, 110))
    L.alpha_composite(sh.filter(ImageFilter.GaussianBlur(16)))
    d = ImageDraw.Draw(L); d.rounded_rectangle((pad, pad, pad + w, pad + h), radius=h // 2, fill=OR + (255,))
    d.text((pad + w * 0.40, pad + h / 2 + 8), '$27', font=B.F(B.LT_BOLD, 230), fill=WH + (255,), anchor='mm', stroke_width=4, stroke_fill=NAVY + (255,))
    d.text((pad + w * 0.83, pad + h / 2 - 48), 'تبدأ من', font=B.F(B.AR_BLACK, 50), fill=WH + (255,), anchor='mm', **Fm.AR)
    d.text((pad + w * 0.83, pad + h / 2 + 52), 'باليوم', font=B.F(B.AR_BLACK, 58), fill=WH + (255,), anchor='mm', **Fm.AR)
    return L
def opt3():
    fr = base()
    Fm.put(fr, txt('عرض 2027 الحصري', 92), W / 2, 300)
    Fm.put(fr, txt('أسعارنا', 64), W / 2, 440)
    Fm.put(fr, pill_price(), W / 2, 640)
    Fm.put(fr, txt('لعقود 10 أيام أو أكثر', 36, WH, 4, SMALL), W / 2, 850)
    footer(fr, 1060); return fr

if __name__ == '__main__':
    fs = [opt1(), opt2(), opt3()]
    for i, f in enumerate(fs, 1): f.convert('RGB').save(f'endcard-opt-{i}.png')
    S = Image.new('RGB', (3 * 540 + 80, 1060), (11, 14, 20)); d = ImageDraw.Draw(S)
    for i, f in enumerate(fs):
        S.paste(f.convert('RGB').resize((540, 960), Image.LANCZOS), (20 + i * 560, 20))
        d.text((20 + i * 560 + 270, 1015), str(i + 1), font=B.F(B.LT_BOLD, 44), fill=OR, anchor='mm')
    S.save('endcard-options.jpg', quality=92); print('endcard-options.jpg')
