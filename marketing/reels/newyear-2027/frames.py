"""CALL & RENT · New Year 2027 offer reel «الرقم المخبّى بـ2027» (light winter Istanbul, 9:16).
Offer: Renault Clio from $27/day, contracts of 10 days or more, 1 Jan – 1 Feb 2027, other cars by category.
Shared drawing for the storyboard (sb.py) and the final animation.
"""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'brand-kit'))
import brand as B
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

W, H = 1080, 1920
NAVY, OR, WH = B.LOGONAVY, B.ORANGE, (255, 255, 255)
ICE = (196, 222, 240)                       # pale skyline blue
AR = dict(direction='rtl', language='ar')
F = B.F
CLIO = os.path.join(HERE, '..', '..', 'fleet', 'cars', 'clio5-white-cut.png')
OFFICE = os.path.join(HERE, 'src', 'clio-office-winter.png')

# ---------------------------------------------------------------- background
def _skyline(d, base, col):
    """Line-art Istanbul: Galata tower, a big mosque with minarets, the Bosphorus bridge."""
    # bridge (right)
    d.line([(600, base - 40), (1080, base - 40)], fill=col, width=6)
    for px in (700, 980):
        d.rectangle((px - 7, base - 230, px + 7, base - 40), fill=col)
    for a, b in ((600, 700), (700, 980), (980, 1080)):
        pts = [(x, base - 230 + 190 * (1 - ((x - (a + b) / 2) / ((b - a) / 2)) ** 2) if a == 700 else base - 230 + (190 * (abs(x - (700 if a == 600 else 980)) / 100) if True else 0))
               for x in np.linspace(a, b, 40)]
        if a == 700: d.line(pts, fill=col, width=4)
    d.line([(600, base - 60), (700, base - 228)], fill=col, width=4); d.line([(980, base - 228), (1080, base - 60)], fill=col, width=4)
    # mosque (centre)
    cx = 470
    d.rectangle((cx - 190, base - 120, cx + 190, base), fill=col)
    d.pieslice((cx - 150, base - 280, cx + 150, base - 40), 180, 360, fill=col)
    d.rectangle((cx - 6, base - 320, cx + 6, base - 270), fill=col)
    for sx, sh in ((-120, 130), (120, 130), (-70, 90), (70, 90)):
        d.pieslice((cx + sx - 55, base - 120 - sh / 2 - 30, cx + sx + 55, base - 120 + 60), 180, 360, fill=col)
    for mx, mh in ((cx - 260, 360), (cx + 260, 360), (cx - 215, 300), (cx + 215, 300)):
        d.rectangle((mx - 9, base - mh, mx + 9, base), fill=col)
        d.polygon([(mx - 11, base - mh), (mx + 11, base - mh), (mx, base - mh - 60)], fill=col)
        d.rectangle((mx - 15, base - mh * 0.72, mx + 15, base - mh * 0.72 + 8), fill=col)
    # Galata tower (left)
    gx = 120
    d.rectangle((gx - 34, base - 300, gx + 34, base), fill=col)
    d.rectangle((gx - 44, base - 320, gx + 44, base - 300), fill=col)
    d.polygon([(gx - 40, base - 320), (gx + 40, base - 320), (gx, base - 420)], fill=col)
    # low houses
    for hx, hw, hh in ((0, 60, 80), (190, 80, 110), (720, 70, 70), (820, 90, 95), (940, 60, 60)):
        d.rectangle((hx, base - hh, hx + hw, base), fill=col)

def background(seed=3, flakes=True):
    ys = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]
    top, bot = np.array((250, 252, 255), np.float32), np.array((214, 232, 246), np.float32)
    a = np.broadcast_to(top + (bot - top) * ys ** 1.2, (H, W, 3)).copy()
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    sun = np.exp(-(((xx - 860) / 520) ** 2 + ((yy - 260) / 420) ** 2))[..., None]
    a = a + sun * (np.array((255, 244, 228), np.float32) - a) * 0.55          # soft winter sun, keeps it bright
    im = Image.fromarray(a.clip(0, 255).astype('uint8')).convert('RGBA')
    sk = Image.new('RGBA', (W, H), (0, 0, 0, 0)); _skyline(ImageDraw.Draw(sk), 1585, ICE + (255,))
    im.alpha_composite(sk.filter(ImageFilter.GaussianBlur(1.2)))
    im.alpha_composite(snow_ground())
    if flakes: im.alpha_composite(snowflakes(0.0, seed))
    return im

def snow_ground(y0=1560):
    g = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(g)
    xs = np.linspace(0, W, 120)
    top = y0 + 28 * np.sin(xs / 170) + 14 * np.sin(xs / 61 + 1.3)
    d.polygon([(0, H)] + list(zip(xs, top)) + [(W, H)], fill=(255, 255, 255, 255))
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).line(list(zip(xs, top + 10)), fill=(170, 200, 225, 150), width=16)
    sh = sh.filter(ImageFilter.GaussianBlur(10)); sh.alpha_composite(g); return sh

def snowflakes(t, seed=3, n=170):
    rng = np.random.default_rng(seed); L = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    x0, y0 = rng.uniform(0, W, n), rng.uniform(0, H, n); r = rng.uniform(2, 7, n); sp = 60 + r * 22
    for i in range(n):
        y = (y0[i] + sp[i] * t) % (H + 20) - 10; x = x0[i] + 18 * math.sin(t * 1.3 + i)
        d.ellipse((x - r[i], y - r[i], x + r[i], y + r[i]), fill=(255, 255, 255, 235))
        d.ellipse((x - r[i] - 1.5, y - r[i] - 1.5, x + r[i] + 1.5, y + r[i] + 1.5), outline=(170, 200, 225, 90), width=1)
    return L

# ---------------------------------------------------------------- type
def outline_text(t, size, col=WH, stroke=7, font=B.AR_BLACK, rtl=True, ol=None):
    """House style: fill + navy outline (or `ol`) + soft drop shadow (same as the other reels)."""
    f = F(font, size); kw = dict(font=f, anchor='mm', **(AR if rtl else {}))
    bb = ImageDraw.Draw(Image.new('L', (4, 4))).textbbox((0, 0), t, stroke_width=stroke, **kw)
    w, h = bb[2] - bb[0] + 180, bb[3] - bb[1] + 180
    L = Image.new('RGBA', (w, h), (0, 0, 0, 0)); sh = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(sh).text((w / 2, h / 2 + 8), t, fill=(10, 30, 50, 120), stroke_width=stroke + 6, stroke_fill=(10, 30, 50, 120), **kw)
    ImageDraw.Draw(L).text((w / 2, h / 2), t, fill=col + (255,), stroke_width=stroke, stroke_fill=(ol or NAVY) + (255,), **kw)
    sh = sh.filter(ImageFilter.GaussianBlur(12)); sh.alpha_composite(L); return sh

def put(fr, L, cx, cy, alpha=1.0, scale=1.0, rot=0.0):
    if alpha <= 0: return
    if scale != 1.0: L = L.resize((max(1, int(L.width * scale)), max(1, int(L.height * scale))), Image.LANCZOS)
    if rot: L = L.rotate(rot, Image.BICUBIC, expand=True)
    if alpha < 1: L = L.copy(); L.putalpha(L.split()[3].point(lambda v: int(v * alpha)))
    fr.alpha_composite(L, (int(cx - L.width / 2), int(cy - L.height / 2)))

def text(fr, t, cy, size, col=WH, **k): put(fr, outline_text(t, size, col, **k), W / 2, cy)

# ---------------------------------------------------------------- flip-clock cards
CW, CH = 224, 330
def card(ch, col=NAVY, flip=None, w=CW, h=CH, size=290, bg=(255, 255, 255)):
    """A white split-flap card. flip=(new_ch, p) shows the top flap mid-turn (p 0..1)."""
    pad = 40; c = Image.new('RGBA', (w + 2 * pad, h + 2 * pad), (0, 0, 0, 0))
    sh = Image.new('RGBA', c.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((pad, pad + 14, pad + w, pad + h + 14), radius=30, fill=(40, 80, 120, 70))
    c.alpha_composite(sh.filter(ImageFilter.GaussianBlur(16)))
    face = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(face)
    d.rounded_rectangle((0, 0, w - 1, h - 1), radius=30, fill=bg + (255,))
    d.rounded_rectangle((0, h // 2, w - 1, h - 1), radius=30, fill=tuple(max(0, v - 10) for v in bg) + (255,))
    d.rectangle((0, h // 2, w - 1, h // 2 + 30), fill=tuple(max(0, v - 10) for v in bg) + (255,))
    f = F(B.LT_BOLD, size)
    def glyph(chx):
        g = Image.new('RGBA', (w, h), (0, 0, 0, 0)); ImageDraw.Draw(g).text((w / 2, h / 2 + 6), chx, font=f, fill=col + (255,), anchor='mm'); return g
    if flip is None:
        face.alpha_composite(glyph(ch))
    else:
        new, p = flip
        top_new, bot_old = glyph(new).crop((0, 0, w, h // 2)), glyph(ch).crop((0, h // 2, w, h))
        face.alpha_composite(top_new, (0, 0)); face.alpha_composite(bot_old, (0, h // 2))
        if p < 0.5:                                  # old top flap falling toward us
            fl = glyph(ch).crop((0, 0, w, h // 2)); fh = max(1, int(h // 2 * (1 - 2 * p)))
            flap = Image.new('RGBA', (w, h // 2), bg + (255,)); flap.alpha_composite(fl); flap = flap.resize((w, fh))
            face.alpha_composite(flap, (0, h // 2 - fh))
        else:                                        # new bottom flap landing
            fl = glyph(new).crop((0, h // 2, w, h)); fh = max(1, int(h // 2 * (2 * p - 1)))
            flap = Image.new('RGBA', (w, h // 2), tuple(max(0, v - 10) for v in bg) + (255,)); flap.alpha_composite(fl); flap = flap.resize((w, fh))
            face.alpha_composite(flap, (0, h // 2))
    m = Image.new('L', (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), radius=30, fill=255)
    face.putalpha(Image.fromarray(np.minimum(np.asarray(face.split()[3]), np.asarray(m))))
    ImageDraw.Draw(face).line((8, h // 2, w - 8, h // 2), fill=(150, 175, 200, 255), width=4)
    c.alpha_composite(face, (pad, pad)); return c

def row(fr, chars, cy, gap=22, **kw):
    """chars: list of (ch, col, flip, dx, dy, rot, alpha) or plain strings; centred row."""
    items = [(c, NAVY, None, 0, 0, 0, 1) if isinstance(c, str) else c for c in chars]
    cw = kw.get('w', CW); n = len(items); x0 = W / 2 - (n * cw + (n - 1) * gap) / 2 + cw / 2
    for i, (ch, col, fl, dx, dy, rot, al) in enumerate(items):
        put(fr, card(ch, col, fl, **kw), x0 + i * (cw + gap) + dx, cy + dy, al, 1.0, rot)

def puff(fr, cx, cy, s=1.0, seed=1):
    rng = np.random.default_rng(seed); L = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    for _ in range(46):
        a = rng.uniform(math.pi, 2 * math.pi); rr = rng.uniform(20, 170) * s; r = rng.uniform(10, 34) * s
        x, y = cx + math.cos(a) * rr * 1.5, cy + math.sin(a) * rr * 0.7
        d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 255, 255, 230))
    fr.alpha_composite(L.filter(ImageFilter.GaussianBlur(3)))

def sparkle(fr, cx, cy, s=60, col=OR):
    L = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    d.polygon([(cx, cy - s), (cx + s * 0.18, cy - s * 0.18), (cx + s, cy), (cx + s * 0.18, cy + s * 0.18), (cx, cy + s), (cx - s * 0.18, cy + s * 0.18), (cx - s, cy), (cx - s * 0.18, cy - s * 0.18)], fill=col + (255,))
    fr.alpha_composite(L)

def chip(t, size=54, bg=OR, fg=WH, pad=(44, 20), font=B.AR_BLACK, rtl=True):
    f = F(font, size); kw = dict(font=f, anchor='mm', **(AR if rtl else {}))
    bb = ImageDraw.Draw(Image.new('L', (4, 4))).textbbox((0, 0), t, **kw)
    w, h = bb[2] - bb[0] + 2 * pad[0], bb[3] - bb[1] + 2 * pad[1] + 10
    m = 70; c = Image.new('RGBA', (w + 2 * m, h + 2 * m), (0, 0, 0, 0))
    s = Image.new('RGBA', c.size, (0, 0, 0, 0)); ImageDraw.Draw(s).rounded_rectangle((m, m + 10, m + w, m + 10 + h), radius=h // 2, fill=(40, 80, 120, 80))
    c.alpha_composite(s.filter(ImageFilter.GaussianBlur(12)))
    d = ImageDraw.Draw(c); d.rounded_rectangle((m, m, m + w, m + h), radius=h // 2, fill=bg + (255,))
    d.text((m + w / 2, m + h / 2 + 4), t, fill=fg + (255,), **kw); return c

def clio(width=900):
    im = Image.open(CLIO).convert('RGBA'); im = im.crop(im.getbbox())
    return im.resize((width, int(width * im.height / im.width)), Image.LANCZOS)

def logo_navy(w=520):
    lg = Image.open(B.LOGO_NAVY).convert('RGBA'); return lg.resize((w, int(w * lg.height / lg.width)), Image.LANCZOS)

def contacts_navy(fr, y, col=NAVY):
    fc = F(B.CT_FONT, 50); isz = 52; d = ImageDraw.Draw(fr)
    ic = {}
    for k, v in B.load_icons(isz).items():
        m = (np.asarray(v, np.float32)[..., 3] * np.asarray(v.convert('L'), np.float32) / 255).astype('uint8')
        ic[k] = Image.new('RGBA', (isz, isz), col + (255,)); ic[k].putalpha(Image.fromarray(m))
    for keys, t in ((('ig', 'fb'), 'callrenttr'), (('wa', 'ph'), '+90 555 034 22 00')):
        w = len(keys) * (isz + 10) + 8 + d.textbbox((0, 0), t, font=fc)[2]; x = (W - w) / 2
        for k in keys: fr.alpha_composite(ic[k], (int(x), int(y - isz / 2))); x += isz + 10
        d.text((x + 8, y), t, font=fc, fill=col, anchor='lm'); y += 84

# ---------------------------------------------------------------- key frames (storyboard)
CY = 860
def f1_hook():
    fr = background(); row(fr, list('2026'), CY)
    text(fr, 'في رقمٍ مخبّأ', 300, 100); text(fr, 'داخل السنة الجديدة', 430, 72, OR); text(fr, 'هل تراه؟', 540, 72, OR)
    return fr
def f2_flip():
    fr = background(seed=4)
    row(fr, ['2', '0', '2', ('6', NAVY, ('7', 0.82), 0, 0, 0, 1)], CY)
    sparkle(fr, 990, CY - 210, 46); sparkle(fr, 930, CY - 270, 22, (120, 180, 230))
    text(fr, 'أهلاً 2027', 340, 104)
    return fr
def f3_drop():
    fr = background(seed=5)
    sh = -(CW + 22)                                   # the surviving «27» slides to the centre
    row(fr, [('2', NAVY, None, -60, 560, -24, 1), ('0', NAVY, None, -20, 610, 18, 1), ('2', NAVY, None, sh, 0, 0, 1), ('7', NAVY, None, sh, 0, 0, 1)], CY)
    puff(fr, 330, 1560, 1.1)
    text(fr, 'انسَ الـ«20»…', 330, 100)
    return fr
def f4_price():
    fr = background(seed=6)
    row(fr, [('$', WH, None, 0, 0, 0, 1), '2', '7'], CY - 40, w=260, h=380, size=330,) if False else None
    items = [('$', OR, None, 0, 0, 0, 1), ('2', NAVY, None, 0, 0, 0, 1), ('7', NAVY, None, 0, 0, 0, 1)]
    row(fr, items, CY - 20, w=260, h=380, size=340)
    put(fr, chip('لليوم', 64), W / 2, CY + 300)
    sparkle(fr, 160, CY - 240, 40); sparkle(fr, 930, CY + 210, 30, (120, 180, 230))
    text(fr, 'هذا هو سعر 2027', 330, 92)
    return fr
def f5_clio():
    fr = background(seed=7)
    c = clio(1000)
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).ellipse((110, 1470, 990, 1600), fill=(60, 90, 120, 120))
    fr.alpha_composite(sh.filter(ImageFilter.GaussianBlur(26))); put(fr, c, W / 2 + 10, 1290)
    text(fr, 'رينو كليو', 300, 108)
    put(fr, chip('$27 / day', 70, OR, WH, font=B.LT_BOLD, rtl=False), W / 2, 450)
    return fr
def f6_days():
    fr = background(seed=8)
    text(fr, 'لعقود', 300, 92)
    row(fr, ['1', '0', ('+', OR, None, 0, 0, 0, 1)], 640, w=200, h=290, size=250)
    text(fr, 'أيام أو أكثر', 920, 96, OR)
    put(fr, chip('باقي السيارات بأسعار حسب الفئة', 44, NAVY, WH), W / 2, 1180)
    return fr
def f7_office():
    fr = Image.open(OFFICE).convert('RGBA').resize((W, H), Image.LANCZOS)
    fr.alpha_composite(snowflakes(0.4, 9, 120))
    text(fr, 'كليو جاهزة عند مكتبنا', 230, 70)
    put(fr, chip('من $27 لليوم', 62), W / 2, 380)
    return fr
def f8_end():
    fr = background(seed=10)
    text(fr, 'عرض 2027 الحصري', 260, 92)
    put(fr, chip('رينو كليو من $27 لليوم', 56), W / 2, 420)
    text(fr, 'لعقود 10 أيام أو أكثر', 570, 58, WH)
    text(fr, 'باقي السيارات بأسعار حسب الفئة', 670, 44, OR)
    put(fr, chip('من 1 يناير حتى 1 فبراير 2027', 42, NAVY, WH), W / 2, 800)
    lg = logo_navy(520); fr.alpha_composite(lg, ((W - lg.width) // 2, 930))
    contacts_navy(fr, 930 + lg.height + 90)
    d = ImageDraw.Draw(fr)
    d.text((W / 2, 1820), 'الأسعار حسب التوفّر · وفق الشروط والأحكام', font=F('NotoKufiArabic-Medium.ttf', 30), fill=NAVY + (255,), anchor='mm', **AR)
    return fr
