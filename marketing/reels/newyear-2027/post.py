"""Instagram post 1080x1350 for the New Year 2027 offer: grey Clio beside the ice $27 PER DAY (Canva MAHdK4-bRrg),
plus a small line «لعقود 10 أيام أو أكثر» under PER DAY. usage: python3 post.py -> final/post-2027.png"""
import os
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE)
from PIL import Image, ImageFilter
import frames as Fm
bg = Image.open('src/post-clio-usd27.png').convert('RGBA')
bg = bg.filter(ImageFilter.UnsharpMask(radius=2, percent=40, threshold=2))
Fm.put(bg, Fm.outline_text('لعقود 10 أيام أو أكثر', 40, Fm.WH, 5), 815, 1150)
bg.convert('RGB').save('final/post-2027.png'); print('final/post-2027.png')
