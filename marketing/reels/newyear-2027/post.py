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

bg = Image.open('src/post-usd27-left-clio-right.png').convert('RGBA')
bg = bg.filter(ImageFilter.UnsharpMask(radius=2, percent=40, threshold=2))

def pop_ice(bg, x0=0, y0=690):
    """Make the ice $27 PER DAY stand out: navy contact shadow, a glow in the ice's own colours (orange round
    the $, blue round the digits), crisper/brighter ice, a bright rim on the edges and a few glints.
    The mask is Canva's background removal of the 600x450 crop at (0, 690) (src/post-ice-mask.png)."""
    from PIL import ImageEnhance, ImageChops
    M = Image.new('L', bg.size, 0); M.paste(Image.open('src/post-ice-mask.png').convert('L'), (x0, y0))
    src = bg.convert('RGB'); out = bg.copy()
    sh = Image.new('RGBA', bg.size, (12, 32, 60, 0))
    sh.putalpha(M.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(14)).point(lambda v: int(v * 0.6)))
    out.alpha_composite(sh, (0, 10))
    ol = Image.new('RGBA', bg.size, (20, 50, 90, 0))                      # thin cool-blue edge just outside the ice
    ol.putalpha(ImageChops.subtract(M.filter(ImageFilter.MaxFilter(7)), M).filter(ImageFilter.GaussianBlur(1.5)).point(lambda v: int(v * 0.5)))
    out.alpha_composite(ol)
    glow = ImageEnhance.Brightness(src).enhance(1.35).convert('RGBA')
    glow.putalpha(M.filter(ImageFilter.MaxFilter(15)).filter(ImageFilter.GaussianBlur(18)).point(lambda v: int(v * 0.55)))
    out.alpha_composite(glow)
    ice = ImageEnhance.Color(ImageEnhance.Contrast(src).enhance(1.18)).enhance(1.15)
    ice = ImageEnhance.Brightness(ice).enhance(1.06).filter(ImageFilter.UnsharpMask(radius=2, percent=80, threshold=2)).convert('RGBA')
    ice.putalpha(M); out.alpha_composite(ice)
    rim = ImageChops.subtract(M, M.filter(ImageFilter.MinFilter(5))).filter(ImageFilter.GaussianBlur(1.2))
    R = Image.new('RGBA', bg.size, (255, 255, 255, 0)); R.putalpha(rim); out.alpha_composite(R)
    for x, y, s in [(70, 712, 34), (262, 735, 26), (512, 738, 30), (150, 1012, 22), (468, 1022, 20), (215, 905, 18)]:
        for k, a, bl in ((s, 120, 4), (s * 0.55, 255, 1)):
            L = Image.new('RGBA', bg.size, (0, 0, 0, 0)); Fm.sparkle(L, x, y, k, (255, 255, 255))
            L.putalpha(L.split()[3].point(lambda v, a=a: v * a // 255).filter(ImageFilter.GaussianBlur(bl))); out.alpha_composite(L)
    return out
bg = pop_ice(bg)
Fm.put(bg, Fm.outline_text('لعقود 10 أيام أو أكثر', 40, WH, 5), 290, 1165)                # small, under PER DAY
NOTE = lambda t: Fm.outline_text(t, 30, WH, 4, 'NotoKufiArabic-Medium.ttf')                # one small style for date + terms
Fm.put(bg, NOTE('من 1 يناير حتى 1 فبراير 2027'), 250, 1262)                              # bottom left: offer dates
Fm.put(bg, NOTE('الأسعار وفق الشروط والأحكام'), 250, 1308)                                #   and the terms under them
C = contacts(32); Fm.put(bg, C, 815, 1283)                                                 # bottom right: contacts
bg.convert('RGB').save('final/post-2027.png'); print('final/post-2027.png', C.size)
