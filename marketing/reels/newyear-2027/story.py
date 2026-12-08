"""Story 1080x1920 of the New Year 2027 post: the same popped photo at the bottom, the sky extended above it
(code only, a clean gradient, no blur), and the offer dates, terms and contacts moved up into that sky (out of the
Instagram reply bar). «لعقود 10 أيام أو أكثر» stays under PER DAY. usage: python3 story.py -> final/story-2027.png"""
import os
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE)
import numpy as np
from PIL import Image, ImageFilter
import frames as Fm, post
W, H, PH = 1080, 1920, 1350
DY = H - PH                                           # 570: the photo sits at the bottom

def sky_top(ph):
    """Extend the sky upward: each column continues its own top colour, easing to a slightly deeper blue."""
    a = np.asarray(ph.convert('RGB')).astype(np.float32)
    top = a[:6].mean(0)
    top = np.asarray(Image.fromarray(np.clip(top[None], 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(6))).astype(np.float32)[0]
    deep = np.array([88, 136, 204], np.float32)
    t = (1 - np.arange(DY, dtype=np.float32) / DY)[:, None, None] ** 1.3  # 1 at the very top -> 0 at the seam
    ext = top[None] * (1 - 0.4 * t) + deep[None, None] * 0.4 * t
    return Image.fromarray(np.clip(ext, 0, 255).astype(np.uint8))

ph = post.photo()
S = Image.new('RGBA', (W, H)); S.paste(sky_top(ph), (0, 0)); S.alpha_composite(ph, (0, DY))
Fm.put(S, Fm.outline_text('لعقود 10 أيام أو أكثر', 40, Fm.WH, 5, ol=Fm.OR), 290, 1165 + DY)   # same as the post
NOTE = lambda t, s=40: Fm.outline_text(t, s, Fm.WH, 4, 'NotoKufiArabic-Medium.ttf')
Fm.put(S, NOTE('من 1 يناير حتى 1 فبراير 2027'), W / 2, 330)
Fm.put(S, NOTE('الأسعار وفق الشروط والأحكام', 32), W / 2, 392)
Fm.put(S, post.contacts(42), W / 2, 525)
S.convert('RGB').save('final/story-2027.png'); print('final/story-2027.png')
