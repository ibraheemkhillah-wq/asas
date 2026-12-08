"""Instagram post 1080x1350 for the New Year 2027 offer: big ice $27 PER DAY on the left, grey Clio on the right
(Canva MAHdK1Mw2XM), plus «لعقود 10 أيام أو أكثر», offer dates, contacts and the terms note in the house text style.
usage: python3 post.py -> final/post-2027.png"""
import os
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE)
from PIL import Image, ImageDraw, ImageFilter
import frames as Fm
B, WH, NAVY = Fm.B, Fm.WH, Fm.NAVY
W, H = 1080, 1350

def styled(L, stroke=4, alpha=170):                     # navy outline + soft drop shadow (same as the reel)
    pad = 40
    big = Image.new('RGBA', (L.width + 2 * pad, L.height + 2 * pad), (0, 0, 0, 0)); big.alpha_composite(L, (pad, pad)); A = big.split()[3]
    ol = Image.new('RGBA', big.size, NAVY + (255,)); ol.putalpha(A.filter(ImageFilter.MaxFilter(2 * stroke + 1)))
    sh = Image.new('RGBA', big.size, (10, 30, 50, 255)); sh.putalpha(A.filter(ImageFilter.MaxFilter(2 * stroke + 9)).filter(ImageFilter.GaussianBlur(12)).point(lambda v: int(v * alpha / 255)))
    out = Image.new('RGBA', big.size, (0, 0, 0, 0)); out.alpha_composite(sh, (0, 8)); out.alpha_composite(ol); out.alpha_composite(big); return out

def contacts(size=50):
    lay = Image.new('RGBA', (W, 200), (0, 0, 0, 0))
    B.draw_contacts(ImageDraw.Draw(lay), lay, 40, B.F(B.CT_FONT, size), B.load_icons(size + 2), int(size * 1.75), size + 2)
    return styled(lay.crop(lay.getbbox()), 3)

import ice_pop
GLINTS = [(70, 712, 34), (262, 735, 26), (512, 738, 30), (150, 1012, 22), (468, 1022, 20), (215, 905, 18)]

def photo():
    """The 1080x1350 photo with the ice $27 PER DAY popped, no texts."""
    bg = Image.open('src/post-usd27-left-clio-right.png').convert('RGBA')
    bg = bg.filter(ImageFilter.UnsharpMask(radius=2, percent=40, threshold=2))
    return ice_pop.pop(bg, 'src/post-ice-mask.png', 0, 690, GLINTS)

def texts(bg, dy=0):
    """The post texts; dy shifts them down (the story puts the photo at y 285)."""
    Fm.put(bg, Fm.outline_text('لعقود 10 أيام أو أكثر', 40, WH, 5, ol=Fm.OR), 290, 1165 + dy)        # small, under PER DAY
    NOTE = lambda t: Fm.outline_text(t, 30, WH, 4, 'NotoKufiArabic-Medium.ttf')                     # one small style for date + terms
    Fm.put(bg, NOTE('من 1 يناير حتى 1 فبراير 2027'), 250, 1262 + dy)                               # bottom left: offer dates
    Fm.put(bg, NOTE('الأسعار وفق الشروط والأحكام'), 250, 1308 + dy)                                 #   and the terms under them
    Fm.put(bg, contacts(32), 815, 1283 + dy)                                                       # bottom right: contacts
    return bg

if __name__ == '__main__':
    texts(photo()).convert('RGB').save('final/post-2027.png'); print('final/post-2027.png')
