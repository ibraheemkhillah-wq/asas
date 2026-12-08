"""Story 1080x1920 of the New Year 2027 post: a little sky added on top in code, the same popped post photo, then
more real snowy pavement below (from Canva MAHdLEvLjKk, src/story-ground-tall.png) with the texts on the ground like
the post: dates + terms on the left, contacts on the right. usage: python3 story.py -> final/story-2027.png"""
import os
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE)
import numpy as np
from PIL import Image, ImageFilter
import frames as Fm, post
W, H, PH = 1080, 1920, 1350
TOP = 120                                             # code sky above the photo
GY = TOP + PH                                         # 1470: where the extra ground starts
FE = 110                                              # feather between the photo's pavement and the new ground

def sky_top(ph, n):
    a = np.asarray(ph.convert('RGB')).astype(np.float32)
    top = np.asarray(Image.fromarray(np.clip(a[:6].mean(0)[None], 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(6))).astype(np.float32)[0]
    deep = np.array([96, 145, 208], np.float32)
    t = (1 - np.arange(n, dtype=np.float32) / n)[:, None, None] ** 1.3
    return Image.fromarray(np.clip(top[None] * (1 - 0.25 * t) + deep[None, None] * 0.25 * t, 0, 255).astype(np.uint8))

ph = post.photo()
ground = Image.open('src/story-ground-tall.png').convert('RGBA').resize((W, H))
S = Image.new('RGBA', (W, H)); S.paste(sky_top(ph, TOP), (0, 0)); S.alpha_composite(ground.crop((0, GY - FE, W, H)), (0, GY - FE))
m = np.full((PH, W), 255, np.uint8); m[PH - FE:] = (255 * (1 - np.linspace(0, 1, FE)) ** 1.1)[:, None].astype(np.uint8)
ph.putalpha(Image.fromarray(m)); S.alpha_composite(ph, (0, TOP))

Fm.put(S, Fm.outline_text('لعقود 10 أيام أو أكثر', 44, Fm.WH, 5, ol=Fm.OR), 290, 1165 + TOP + 4)   # under PER DAY, like the post
NOTE = lambda t, s: Fm.outline_text(t, s, Fm.WH, 4, 'NotoKufiArabic-Medium.ttf')
Fm.put(S, NOTE('من 1 يناير حتى 1 فبراير 2027', 34), 262, 1560)                              # left: dates
Fm.put(S, NOTE('الأسعار وفق الشروط والأحكام', 34), 262, 1612)                                 #       and terms
Fm.put(S, post.contacts(36), 815, 1586)                                                      # right: contacts
S.convert('RGB').save('final/story-2027.png'); print('final/story-2027.png')
