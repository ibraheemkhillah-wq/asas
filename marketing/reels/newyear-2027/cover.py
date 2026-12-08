"""Light cover for the New Year 2027 reel (9:16; the 4:5 grid crop keeps y 285–1635). usage: python3 cover.py -> final/cover-2027.png"""
import os
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE)
from PIL import Image, ImageFilter
import frames as Fm, smash_text
W, H = 1080, 1920
bg = Image.open('src/office-usd27-perday.png').convert('RGBA').resize((W, H), Image.LANCZOS)
bg = bg.filter(ImageFilter.UnsharpMask(radius=2, percent=50, threshold=2))
Fm.put(bg, Fm.outline_text('عرض 2027 الحصري', 74, Fm.WH, 6), W / 2, 360)
Fm.put(bg, smash_text.two_tone(150), W / 2, 590)
bg.convert('RGB').save('final/cover-2027.png'); print('final/cover-2027.png')
