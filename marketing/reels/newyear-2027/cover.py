"""Light cover for the New Year 2027 reel (9:16; the 4:5 grid crop keeps y 285–1635).
Only «حطّمنا الأسعار!» on one line, up in the sky, clear of the CALL RENT sign. usage: python3 cover.py -> final/cover-2027.png"""
import os
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE)
from PIL import Image, ImageFilter
import frames as Fm
W, H = 1080, 1920
SIZE, GAP, CY = 112, -30, 245          # text centre y: in the clear sky, above the minarets

def one_line(size):
    a = Fm.outline_text('حطّمنا', size, Fm.OR, stroke=9); b = Fm.outline_text('الأسعار!', size, Fm.WH, stroke=9)
    ab, bb = a.getbbox(), b.getbbox()
    a = a.crop((ab[0], 0, ab[2], a.height)); b = b.crop((bb[0], 0, bb[2], b.height))
    L = Image.new('RGBA', (a.width + GAP + b.width, max(a.height, b.height)), (0, 0, 0, 0))
    L.alpha_composite(b, (0, 0)); L.alpha_composite(a, (b.width + GAP, 0))   # Arabic reads right to left
    return L.crop(L.getbbox())

bg = Image.open('src/office-usd27-perday.png').convert('RGBA').resize((W, H), Image.LANCZOS)
bg = bg.filter(ImageFilter.UnsharpMask(radius=2, percent=50, threshold=2))
import ice_pop                          # same pop as the post: edge, glow, glints on the ice $27 PER DAY
bg = ice_pop.pop(bg, 'src/cover-ice-mask.png', 100, 980,
                 [(323, 1040, 38), (575, 1078, 28), (872, 1080, 32), (290, 1470, 22), (930, 1480, 22), (470, 1290, 20)])
Fm.put(bg, one_line(SIZE), W / 2, CY)
bg.convert('RGB').save('final/cover-2027.png'); print('final/cover-2027.png')
