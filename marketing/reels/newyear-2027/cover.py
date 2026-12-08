"""Light cover for the New Year 2027 reel (9:16; the 4:5 grid crop keeps y 285–1635).
Only «حطّمنا الأسعار!» on one line, up in the sky, clear of the CALL RENT sign. usage: python3 cover.py -> final/cover-2027.png"""
import os
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE)
from PIL import Image, ImageFilter
import frames as Fm
W, H = 1080, 1920
SIZE, GAP, CY = 112, -30, 135          # text centre y: high in the sky, where the user marked it (above the grid crop)

def one_line(size):
    a = Fm.outline_text('حطّمنا', size, Fm.OR, stroke=9); b = Fm.outline_text('الأسعار!', size, Fm.WH, stroke=9)
    ab, bb = a.getbbox(), b.getbbox()
    a = a.crop((ab[0], 0, ab[2], a.height)); b = b.crop((bb[0], 0, bb[2], b.height))
    L = Image.new('RGBA', (a.width + GAP + b.width, max(a.height, b.height)), (0, 0, 0, 0))
    L.alpha_composite(b, (0, 0)); L.alpha_composite(a, (b.width + GAP, 0))   # Arabic reads right to left
    return L.crop(L.getbbox())

bg = Image.open('src/office-usd27-perday.png').convert('RGBA').resize((W, H), Image.LANCZOS)
bg = bg.filter(ImageFilter.UnsharpMask(radius=2, percent=50, threshold=2))
Fm.put(bg, one_line(SIZE), W / 2, CY)
bg.convert('RGB').save('final/cover-2027.png'); print('final/cover-2027.png')
