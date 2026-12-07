"""Small «10+ DAYS» line under the ice $27. usage: python3 days_tag.py -> days-tag-options.jpg"""
import os
from PIL import Image, ImageDraw
import frames as Fm
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE)
W, H, OR, WH, NAVY = Fm.W, Fm.H, Fm.OR, Fm.WH, Fm.NAVY
Y = 1530                                    # just under the ice $27

def opt_a(fr):                              # outline text, house style
    Fm.put(fr, Fm.outline_text('10+ DAYS', 92, WH, stroke=8, font=Fm.B.LT_BOLD, rtl=False), W / 2, Y)
def opt_b(fr):                              # navy pill, orange plus
    Fm.put(fr, Fm.chip('10+ DAYS', 70, NAVY, WH, font=Fm.B.LT_BOLD, rtl=False), W / 2, Y)
def opt_c(fr):                              # Arabic
    Fm.put(fr, Fm.chip('لعقود 10 أيام أو أكثر', 56, NAVY, WH), W / 2, Y)

if __name__ == '__main__':
    bg = Image.open('src/office-usd27.png').convert('RGBA').resize((W, H))
    fs = []
    for f in (opt_a, opt_b, opt_c):
        fr = bg.copy(); Fm.text(fr, 'هذا هو سعر 2027', 280, 92); f(fr); fs.append(fr)
    sheet = Image.new('RGB', (3300, 1990), (11, 14, 20)); d = ImageDraw.Draw(sheet)
    for i, (fr, lab) in enumerate(zip(fs, ('A · نص بحدود', 'B · شريط كحلي', 'C · بالعربي'))):
        sheet.paste(fr.convert('RGB'), (20 + i * 1100, 20)); d.text((560 + i * 1100, 1960), lab, font=Fm.F(Fm.B.AR_BLACK, 40), fill=OR, anchor='mm', **Fm.AR)
    sheet.resize((1650, 995)).save('days-tag-options.jpg', quality=90); print('days-tag-options.jpg')
