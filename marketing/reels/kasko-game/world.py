"""«درع اسطنبول» (kasko reel 2): top-down Istanbul street strip + sprites, original flat game look.
The strip is one tall image; the camera scrolls up it.  World rows: 0 = far end (top), HW-1 = start."""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'brand-kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import brand as B

W, H = 1080, 1920
V = 640.0                       # scroll speed px/s
GAME = 16.4                     # seconds of gameplay
HW = int(H + V * GAME + 400)    # strip height
RL, RR = 300, 780               # road edges
LANE_L, LANE_R, MID = 420, 660, 540
SWL, SWR = 196, 884             # outer edge of the sidewalks
NAVY = (16, 38, 66)

def d2row(d): return HW - d     # distance from the start (bottom) -> strip row

# ---------- helpers ----------
def rgba(c, a=255): return tuple(c) + (a,)
def shadow_of(sprite, blur=10, alpha=0.45):
    a = sprite.split()[3].filter(ImageFilter.GaussianBlur(blur)).point(lambda v: int(v * alpha))
    s = Image.new('RGBA', sprite.size, (10, 14, 22, 0)); s.putalpha(a); return s
def pad(im, p):
    o = Image.new('RGBA', (im.width + 2 * p, im.height + 2 * p), (0, 0, 0, 0)); o.alpha_composite(im, (p, p)); return o

# ---------- sprites (drawn at 2x, downsampled) ----------
def car_sprite(body=(206, 26, 38), w=146, h=300, roof_logo=True, taxi=False, seed=0):
    k = 2; Wk, Hk = w * k, h * k
    im = Image.new('RGBA', (Wk + 40 * k, Hk + 20 * k), (0, 0, 0, 0)); ox, oy = 20 * k, 10 * k
    d = ImageDraw.Draw(im)
    dark = tuple(int(c * 0.62) for c in body); lite = tuple(min(255, int(c * 1.18 + 30)) for c in body)
    # wheels peeking out
    for wy in (0.2, 0.78):
        for wx in (-6, Wk - 22 * k + 6 * k):
            d.rounded_rectangle((ox + wx, oy + Hk * wy - 22 * k, ox + wx + 22 * k, oy + Hk * wy + 22 * k), radius=6 * k, fill=(28, 28, 32, 255))
    # mirrors
    for mx in (ox - 14 * k, ox + Wk - 4 * k):
        d.rounded_rectangle((mx, oy + Hk * 0.3, mx + 18 * k, oy + Hk * 0.3 + 14 * k), radius=5 * k, fill=rgba(dark))
    d.rounded_rectangle((ox, oy, ox + Wk, oy + Hk), radius=46 * k, fill=rgba(body))
    # body gradient: lighter spine, darker sides
    g = np.zeros((Hk, Wk), np.float32); x = np.linspace(-1, 1, Wk)[None, :]
    g += (1 - np.abs(x) ** 1.6) * 0.5
    gl = Image.fromarray((np.clip(g, 0, 1) * 110).astype('uint8'))
    hl = Image.new('RGBA', (Wk, Hk), rgba(lite)); hl.putalpha(gl)
    mask = Image.new('L', (Wk, Hk), 0); ImageDraw.Draw(mask).rounded_rectangle((0, 0, Wk - 1, Hk - 1), radius=46 * k, fill=255)
    tmp = Image.new('RGBA', (Wk, Hk), (0, 0, 0, 0)); tmp.paste(hl, (0, 0), Image.fromarray(np.minimum(np.asarray(gl), np.asarray(mask)).astype('uint8')))
    im.alpha_composite(tmp, (ox, oy))
    glass = (34, 48, 66, 255); refl = (120, 150, 180, 160)
    # windshield (front = top)
    ws = [(ox + 16 * k, oy + Hk * 0.25), (ox + Wk - 16 * k, oy + Hk * 0.25), (ox + Wk - 26 * k, oy + Hk * 0.37), (ox + 26 * k, oy + Hk * 0.37)]
    d.polygon(ws, fill=glass)
    d.line([(ox + 30 * k, oy + Hk * 0.35), (ox + Wk * 0.55, oy + Hk * 0.265)], fill=refl, width=5 * k)
    # roof
    d.rounded_rectangle((ox + 24 * k, oy + Hk * 0.37, ox + Wk - 24 * k, oy + Hk * 0.80), radius=22 * k, fill=rgba(tuple(min(255, int(c * 1.05)) for c in body)))
    # side windows
    for sx in (ox + 12 * k, ox + Wk - 22 * k):
        d.rounded_rectangle((sx, oy + Hk * 0.39, sx + 10 * k, oy + Hk * 0.76), radius=4 * k, fill=glass)
    # rear window
    d.polygon([(ox + 26 * k, oy + Hk * 0.80), (ox + Wk - 26 * k, oy + Hk * 0.80), (ox + Wk - 20 * k, oy + Hk * 0.88), (ox + 20 * k, oy + Hk * 0.88)], fill=glass)
    # lights
    for lx in (ox + 14 * k, ox + Wk - 50 * k):
        d.rounded_rectangle((lx, oy + 6 * k, lx + 36 * k, oy + 20 * k), radius=6 * k, fill=(255, 246, 214, 255))
        d.rounded_rectangle((lx, oy + Hk - 18 * k, lx + 36 * k, oy + Hk - 6 * k), radius=5 * k, fill=(200, 16, 26, 255))
    # hood lines
    d.line([(ox + Wk * 0.3, oy + 26 * k), (ox + Wk * 0.33, oy + Hk * 0.24)], fill=rgba(dark, 120), width=2 * k)
    d.line([(ox + Wk * 0.7, oy + 26 * k), (ox + Wk * 0.67, oy + Hk * 0.24)], fill=rgba(dark, 120), width=2 * k)
    if roof_logo:
        lg = Image.open(B.LOGO_WHITE).convert('RGBA'); lw = int(Hk * 0.36)
        lg = lg.resize((lw, int(lw * lg.height / lg.width)), Image.LANCZOS).rotate(90, expand=True)
        im.alpha_composite(lg, (ox + (Wk - lg.width) // 2, int(oy + Hk * 0.585 - lg.height / 2)))
    if taxi:
        d.rounded_rectangle((ox + Wk * 0.3, oy + Hk * 0.55, ox + Wk * 0.7, oy + Hk * 0.62), radius=4 * k, fill=(30, 30, 30, 255))
        f = B.F(B.LT_BOLD, 15 * k); d.text((ox + Wk / 2, oy + Hk * 0.585), 'TAXI', font=f, fill=(255, 214, 40, 255), anchor='mm')
        # checker band
        for i in range(8):
            c = (20, 20, 20, 255) if i % 2 == 0 else (255, 255, 255, 255)
            d.rectangle((ox + 2 * k, oy + Hk * 0.45 + i * 8 * k, ox + 8 * k, oy + Hk * 0.45 + (i + 1) * 8 * k), fill=c)
            d.rectangle((ox + Wk - 8 * k, oy + Hk * 0.45 + i * 8 * k, ox + Wk - 2 * k, oy + Hk * 0.45 + (i + 1) * 8 * k), fill=c)
    return im.resize((im.width // k, im.height // k), Image.LANCZOS)

def scooter_sprite(col=(40, 140, 220)):
    k = 2; im = Image.new('RGBA', (70 * k, 150 * k), (0, 0, 0, 0)); d = ImageDraw.Draw(im); cx = 35 * k
    d.rounded_rectangle((cx - 9 * k, 8 * k, cx + 9 * k, 142 * k), radius=8 * k, fill=(30, 30, 34, 255))          # tyres line
    d.rounded_rectangle((cx - 17 * k, 40 * k, cx + 17 * k, 122 * k), radius=14 * k, fill=rgba(col))               # body
    d.rounded_rectangle((cx - 28 * k, 30 * k, cx + 28 * k, 38 * k), radius=4 * k, fill=(40, 40, 44, 255))       # handlebar
    d.ellipse((cx - 25 * k, 52 * k, cx + 25 * k, 92 * k), fill=(60, 64, 76, 255))                              # shoulders
    d.ellipse((cx - 16 * k, 44 * k, cx + 16 * k, 76 * k), fill=(250, 250, 250, 255))                          # helmet
    d.ellipse((cx - 10 * k, 46 * k, cx + 10 * k, 58 * k), fill=(30, 36, 50, 255))                             # visor
    d.rounded_rectangle((cx - 20 * k, 96 * k, cx + 20 * k, 128 * k), radius=6 * k, fill=(220, 60, 50, 255))   # delivery box
    return im.resize((70, 150), Image.LANCZOS)

def pothole_sprite(seed=3):
    k = 2; im = Image.new('RGBA', (170 * k, 110 * k), (0, 0, 0, 0)); d = ImageDraw.Draw(im); r = np.random.default_rng(seed)
    pts = [(85 * k + math.cos(a) * (70 + r.uniform(-12, 8)) * k, 55 * k + math.sin(a) * (42 + r.uniform(-8, 6)) * k) for a in np.linspace(0, 2 * math.pi, 22, endpoint=False)]
    d.polygon(pts, fill=(44, 44, 48, 255))
    pts2 = [(85 * k + (x - 85 * k) * 0.72, 58 * k + (y - 55 * k) * 0.66) for x, y in pts]
    d.polygon(pts2, fill=(26, 26, 30, 255))
    for _ in range(7):
        a = r.uniform(0, 2 * math.pi); x0, y0 = 85 * k + math.cos(a) * 66 * k, 55 * k + math.sin(a) * 40 * k
        d.line([(x0, y0), (x0 + math.cos(a) * r.uniform(14, 30) * k, y0 + math.sin(a) * r.uniform(10, 22) * k)], fill=(40, 40, 44, 255), width=3 * k)
    return im.resize((170, 110), Image.LANCZOS)

def shield_icon(size, glow=True, fill_top=(255, 214, 102), fill_bot=(244, 141, 87), edge=(255, 255, 255)):
    k = 2; S = size * k; im = Image.new('RGBA', (S, S), (0, 0, 0, 0))
    def shape(scale):
        c = S / 2; w = S * 0.40 * scale; t = S * 0.10 + (1 - scale) * S * 0.4; b = S * 0.92 - (1 - scale) * S * 0.4
        pts = [(c - w, t + S * 0.06)]
        pts += [(c - w * math.cos(a), t + S * 0.06 - w * 0.22 * math.sin(a)) for a in np.linspace(0, math.pi, 12)][1:]
        for u in np.linspace(0, 1, 14):
            pts.append((c + w * (1 - u ** 1.6), t + S * 0.06 + (b - t - S * 0.06) * (0.45 + 0.55 * u) * (u > 0) + 0))
        for u in np.linspace(1, 0, 14):
            pts.append((c - w * (1 - u ** 1.6), t + S * 0.06 + (b - t - S * 0.06) * (0.45 + 0.55 * u) * (u > 0)))
        return pts
    m = Image.new('L', (S, S), 0); ImageDraw.Draw(m).polygon(shape(1.0), fill=255)
    grad = np.linspace(0, 1, S)[:, None, None]; col = np.array(fill_top)[None, None, :] * (1 - grad) + np.array(fill_bot)[None, None, :] * grad
    body = Image.fromarray(np.repeat(col, S, 1).astype('uint8'), 'RGB').convert('RGBA'); body.putalpha(m)
    if glow:
        g = Image.new('RGBA', (S, S), (255, 200, 90, 0)); g.putalpha(m.filter(ImageFilter.GaussianBlur(S * 0.08)).point(lambda v: int(v * 0.9)))
        im.alpha_composite(g)
    em = m.filter(ImageFilter.MaxFilter(5)); ed = Image.new('RGBA', (S, S), rgba(edge)); ed.putalpha(em); im.alpha_composite(ed); im.alpha_composite(body)
    d = ImageDraw.Draw(im); c = S / 2                       # check mark
    d.line([(c - S * 0.15, S * 0.48), (c - S * 0.03, S * 0.60), (c + S * 0.17, S * 0.36)], fill=(255, 255, 255, 255), width=int(S * 0.07), joint='curve')
    return im.resize((size, size), Image.LANCZOS)

def heart_icon(size, col=(236, 46, 66)):
    k = 4; S = size * k; im = Image.new('RGBA', (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    pts = []
    for a in np.linspace(0, 2 * math.pi, 120):
        x = 16 * math.sin(a) ** 3; y = 13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a)
        pts.append((S / 2 + x * S / 36, S / 2 - y * S / 36 + S * 0.03))
    d.polygon(pts, fill=rgba(col)); d.line(pts + [pts[0]], fill=(255, 255, 255, 255), width=int(S * 0.05))
    d.ellipse((S * 0.25, S * 0.28, S * 0.40, S * 0.40), fill=(255, 255, 255, 150))
    return im.resize((size, size), Image.LANCZOS)

def cat_sprite(col=(232, 150, 70), seed=0):
    k = 2; im = Image.new('RGBA', (60 * k, 70 * k), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse((14 * k, 22 * k, 46 * k, 62 * k), fill=rgba(col))
    d.ellipse((18 * k, 6 * k, 42 * k, 30 * k), fill=rgba(col))
    d.polygon([(19 * k, 12 * k), (22 * k, 0), (28 * k, 9 * k)], fill=rgba(col)); d.polygon([(41 * k, 12 * k), (38 * k, 0), (32 * k, 9 * k)], fill=rgba(col))
    d.arc((30 * k, 40 * k, 60 * k, 70 * k), 180, 300, fill=rgba(col), width=6 * k)
    for x in (20, 30, 40): d.line([(x * k, 30 * k), (x * k, 56 * k)], fill=rgba(tuple(int(c * 0.75) for c in col), 140), width=2 * k)
    return im.resize((60, 70), Image.LANCZOS)

def gull_sprite(t):
    k = 2; im = Image.new('RGBA', (90 * k, 50 * k), (0, 0, 0, 0)); d = ImageDraw.Draw(im); flap = math.sin(t * 9) * 12
    for s in (-1, 1):
        d.line([(45 * k, 26 * k), (45 * k + s * 22 * k, (20 + flap * 0.5) * k), (45 * k + s * 42 * k, (24 + flap) * k)], fill=(250, 250, 250, 255), width=7 * k, joint='curve')
    d.ellipse((38 * k, 16 * k, 52 * k, 40 * k), fill=(250, 250, 250, 255)); d.polygon([(43 * k, 16 * k), (47 * k, 16 * k), (45 * k, 9 * k)], fill=(250, 190, 40, 255))
    return im.resize((90, 50), Image.LANCZOS)

# ---------- the strip ----------
TERRA = [(196, 96, 64), (184, 86, 58), (206, 112, 74), (176, 80, 56)]
FLAT = [(228, 220, 206), (214, 206, 192), (236, 230, 218)]
def hip_roof(d, x0, y0, x1, y1, base, r):
    dark = tuple(int(c * 0.80) for c in base); lite = tuple(min(255, int(c * 1.10)) for c in base)
    w, h = x1 - x0, y1 - y0; ins = min(w, h) * 0.45
    if h >= w:
        a, b = (x0 + w / 2, y0 + ins), (x0 + w / 2, y1 - ins)
    else:
        a, b = (x0 + ins, y0 + h / 2), (x1 - ins, y0 + h / 2)
    d.polygon([(x0, y0), (x1, y0), b if h < w else a, a if h < w else a], fill=base)
    d.polygon([(x0, y0), (x1, y0), (b if h < w else a)], fill=base)
    d.polygon([(x0, y0), a, (a if h >= w else a), (x0, y1)], fill=dark) if h >= w else d.polygon([(x0, y0), a, b, (x1, y0)], fill=lite)
    if h >= w:
        d.polygon([(x0, y0), a, b, (x0, y1)], fill=dark); d.polygon([(x1, y0), a, b, (x1, y1)], fill=lite)
        d.polygon([(x0, y0), (x1, y0), a], fill=base); d.polygon([(x0, y1), (x1, y1), b], fill=tuple(int(c * 0.9) for c in base))
    else:
        d.polygon([(x0, y0), (x1, y0), b, a], fill=lite); d.polygon([(x0, y1), (x1, y1), b, a], fill=dark)
        d.polygon([(x0, y0), (x0, y1), a], fill=base); d.polygon([(x1, y0), (x1, y1), b], fill=tuple(int(c * 0.9) for c in base))
    for yy in range(int(y0) + 6, int(y1), 9):                        # tile rows
        d.line([(x0 + 2, yy), (x1 - 2, yy)], fill=tuple(int(c * 0.86) for c in base) + (90,), width=1)
    d.line([a, b], fill=tuple(min(255, int(c * 1.25)) for c in base), width=4)

def flat_roof(d, x0, y0, x1, y1, base, r):
    d.rectangle((x0, y0, x1, y1), fill=base); d.rectangle((x0, y0, x1, y1), outline=tuple(int(c * 0.82) for c in base), width=6)
    for _ in range(r.integers(1, 3)):                                  # water tanks
        cx = r.uniform(x0 + 28, x1 - 28); cy = r.uniform(y0 + 30, y1 - 30)
        d.rounded_rectangle((cx - 16, cy - 26, cx + 16, cy + 26), radius=14, fill=(248, 248, 250), outline=(190, 192, 198), width=2)
    if r.random() < 0.6:                                               # solar heater
        cx = r.uniform(x0 + 40, x1 - 40); cy = r.uniform(y0 + 40, y1 - 40)
        d.rectangle((cx - 34, cy - 22, cx + 34, cy + 22), fill=(40, 62, 104));
        for gx in range(-34, 35, 17): d.line([(cx + gx, cy - 22), (cx + gx, cy + 22)], fill=(80, 110, 160), width=1)
    if r.random() < 0.5:
        cx = r.uniform(x0 + 20, x1 - 20); cy = r.uniform(y0 + 20, y1 - 20); d.ellipse((cx - 12, cy - 12, cx + 12, cy + 12), fill=(238, 238, 240), outline=(170, 170, 176), width=2)

def tree(d, cx, cy, rad, r):
    for i in range(5):
        a = r.uniform(0, 2 * math.pi); o = r.uniform(0, rad * 0.35)
        c = (60 + r.integers(0, 30), 130 + r.integers(0, 40), 60 + r.integers(0, 25))
        rr = rad * r.uniform(0.55, 0.8); x, y = cx + math.cos(a) * o, cy + math.sin(a) * o
        d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=c)
    d.ellipse((cx - rad * 0.3, cy - rad * 0.45, cx + rad * 0.15, cy - rad * 0.05), fill=(140, 196, 110, 150))

def flag(im, cx, cy, w=90):
    h = int(w * 2 / 3); f = Image.new('RGBA', (w * 2, h * 2), (227, 10, 23, 255)); d = ImageDraw.Draw(f)
    c = (w * 2 * 0.36, h); R = h * 0.5; d.ellipse((c[0] - R, c[1] - R, c[0] + R, c[1] + R), fill=(255, 255, 255, 255))
    r2 = R * 0.8; c2 = (c[0] + R * 0.25, c[1]); d.ellipse((c2[0] - r2, c2[1] - r2, c2[0] + r2, c2[1] + r2), fill=(227, 10, 23, 255))
    sx, sy, sr = c[0] + R * 0.95, c[1], h * 0.25
    pts = [(sx + math.cos(math.pi * (0.5 + 0.4 * i)) * (sr if i % 2 == 0 else sr * 0.4) * 1, sy - math.sin(math.pi * (0.5 + 0.4 * i)) * 0 + math.sin(math.pi * (0.5 + 0.4 * i) - math.pi / 2) * 0) for i in range(10)]
    pts = []
    for i in range(10):
        ang = -math.pi / 2 + i * math.pi / 5 + math.pi / 2  # point toward the crescent opening (right)
        rr = sr if i % 2 == 0 else sr * 0.42
        pts.append((sx + math.cos(ang - math.pi / 2 + math.pi / 2) * rr * 0 + math.cos(ang) * rr, sy + math.sin(ang) * rr))
    d.polygon(pts, fill=(255, 255, 255, 255))
    f = f.resize((w, h), Image.LANCZOS)
    im.alpha_composite(shadow_of(pad(f, 12), 6, 0.4), (int(cx - w / 2 - 12 + 8), int(cy - h / 2 - 12 + 10)))
    im.alpha_composite(f, (int(cx - w / 2), int(cy - h / 2)))
    ImageDraw.Draw(im).ellipse((cx - w / 2 - 7, cy - h / 2 - 7, cx - w / 2 + 5, cy - h / 2 + 5), fill=(200, 200, 206, 255))

def mosque(im, cx, cy, R=120):
    d = ImageDraw.Draw(im)
    d.rectangle((cx - R * 1.45, cy - R * 1.75, cx + R * 1.45, cy + R * 1.75), fill=(226, 218, 200))            # courtyard
    for gx in np.arange(cx - R * 1.45, cx + R * 1.45, 26): d.line([(gx, cy - R * 1.75), (gx, cy + R * 1.75)], fill=(214, 205, 186), width=1)
    def dome(x, y, r):
        sh = Image.new('RGBA', im.size, (0, 0, 0, 0))
        g = np.zeros((int(2 * r), int(2 * r)), np.float32); yy, xx = np.mgrid[-1:1:complex(0, int(2 * r)), -1:1:complex(0, int(2 * r))]
        rr = np.sqrt(xx ** 2 + yy ** 2); m = rr <= 1
        light = np.clip(0.55 + 0.45 * (-(xx * 0.6 + yy * 0.8) * np.sqrt(np.clip(1 - rr ** 2, 0, 1)) + np.sqrt(np.clip(1 - rr ** 2, 0, 1)) * 0.6), 0, 1)
        col = np.stack([110 + 90 * light, 128 + 92 * light, 150 + 90 * light, m * 255], -1).astype('uint8')
        D = Image.fromarray(col, 'RGBA'); im.alpha_composite(shadow_of(pad(D, 16), 8, 0.45), (int(x - r - 16 + 10), int(y - r - 16 + 14)))
        im.alpha_composite(D, (int(x - r), int(y - r)))
        ImageDraw.Draw(im).ellipse((x - 5, y - 5, x + 5, y + 5), fill=(236, 196, 90))
        for a in np.linspace(0, 2 * math.pi, 16, endpoint=False):
            ImageDraw.Draw(im).line([(x + math.cos(a) * r * 0.3, y + math.sin(a) * r * 0.3), (x + math.cos(a) * r * 0.95, y + math.sin(a) * r * 0.95)], fill=(96, 112, 134, 70), width=2)
    for dx, dy in ((-R, 0), (R, 0), (0, -R), (0, R)): dome(cx + dx * 0.95, cy + dy * 0.95, R * 0.48)
    for dx, dy in ((-1, -1), (1, -1), (-1, 1), (1, 1)): dome(cx + dx * R * 0.82, cy + dy * R * 0.82, R * 0.26)
    dome(cx, cy, R * 0.78)
    for dx, dy in ((-1.0, -1.65), (1.0, -1.65), (-1.0, 1.65), (1.0, 1.65)):                                     # minarets
        x, y = cx + dx * R, cy + dy * R
        sh = Image.new('RGBA', im.size, (0, 0, 0, 0))
        d.polygon([(x, y), (x + 70, y + 110), (x + 82, y + 100)], fill=(150, 146, 136))
        d.ellipse((x - 17, y - 17, x + 17, y + 17), fill=(236, 232, 224), outline=(160, 160, 170), width=3)
        d.ellipse((x - 9, y - 9, x + 9, y + 9), fill=(120, 136, 160))

def build(seed=4):
    r = np.random.default_rng(seed)
    im = Image.new('RGBA', (W, HW), (205, 198, 186, 255)); d = ImageDraw.Draw(im)
    # asphalt with grain
    n = r.normal(0, 1, (HW // 4 + 1, (RR - RL) // 4 + 1)).astype(np.float32)
    a = Image.fromarray(np.clip(80 + n * 5, 0, 255).astype('uint8')).resize((RR - RL, HW), Image.BILINEAR)
    asp = Image.merge('RGB', (a.point(lambda v: v - 2), a, a.point(lambda v: v + 8))).convert('RGBA'); im.paste(asp, (RL, 0))
    # sidewalk tiles + curbs
    for x0, x1 in ((SWL, RL), (RR, SWR)):
        for yy in range(0, HW, 46): d.line([(x0, yy), (x1, yy)], fill=(190, 183, 170), width=2)
        d.line([((x0 + x1) // 2, 0), ((x0 + x1) // 2, HW)], fill=(190, 183, 170), width=2)
    d.rectangle((RL - 8, 0, RL, HW), fill=(170, 165, 156)); d.rectangle((RR, 0, RR + 8, HW), fill=(170, 165, 156))
    # lane markings
    for x in (RL + 18, RR - 22): d.rectangle((x, 0, x + 4, HW), fill=(236, 236, 230))
    for yy in range(0, HW, 120): d.rectangle((MID - 5, yy, MID + 5, yy + 64), fill=(244, 244, 238))
    # zebra crossings + painted words (distance d from the start)
    def zebra(dd):
        y = d2row(dd)
        d.rectangle((RL, y - 70, RR, y + 70), fill=(78, 80, 88))
        for x in range(RL + 20, RR - 20, 52): d.rectangle((x, y - 64, x + 30, y + 64), fill=(242, 242, 236))
    def word(dd, t, size=118):
        y = d2row(dd); f = B.F(B.LT_BOLD, size)
        L = Image.new('RGBA', (W, 260), (0, 0, 0, 0)); ImageDraw.Draw(L).text((MID, 130), t, font=f, fill=(246, 246, 240, 150), anchor='mm')
        L = L.resize((W, int(260 * 1.35)), Image.LANCZOS); im.alpha_composite(L, (0, int(y - L.height / 2)))
    for dd in (2350, 6700, 10300): zebra(dd)
    word(1150, 'GALATA'); word(4300, 'KARAKÖY'); word(7700, 'ORTAKÖY'); word(9900, 'BEBEK')
    # ---- left side: rooftops, then the Bosphorus (water) 7900..11600 ----
    WATER = (7600, HW)
    def blocks(x0, x1, d0, d1, side):
        y = d2row(d1)
        while y < d2row(d0):
            h = int(r.uniform(150, 300)); y1 = min(y + h, d2row(d0))
            if r.random() < 0.13:
                tree(d, (x0 + x1) / 2, (y + y1) / 2, min(x1 - x0, y1 - y) * 0.45, r)
            elif r.random() < 0.62:
                hip_roof(d, x0, y, x1, y1, TERRA[r.integers(0, 4)], r)
            else:
                flat_roof(d, x0, y, x1, y1, FLAT[r.integers(0, 3)], r)
            # building shadow on the sidewalk
            sh = Image.new('RGBA', (26, max(1, y1 - y)), (20, 24, 34, 70))
            im.alpha_composite(sh, (x1 if side == 'L' else x0 - 26, y))
            y = y1 + 10
    d.rectangle((0, 0, SWL, HW), fill=(150, 146, 140)); d.rectangle((SWR, 0, W, HW), fill=(150, 146, 140))
    blocks(0, SWL - 8, 0, WATER[0], 'L')
    blocks(SWR + 8, W, 0, 4440, 'R'); blocks(SWR + 8, W, 4960, HW, 'R')
    # Bosphorus on the left
    y0, y1 = d2row(WATER[1]), d2row(WATER[0])
    wn = r.normal(0, 1, ((y1 - y0) // 6 + 1, SWL // 6 + 1)).astype(np.float32)
    wy = np.linspace(0, 1, SWL)[None, :]
    wa = Image.fromarray(np.clip(wn * 6, -20, 20).astype(np.float32) + 0).resize((SWL, y1 - y0), Image.BILINEAR)
    wv = np.asarray(wa, np.float32)
    water = np.stack([38 + 14 * wy + wv * 0 + 0 * wv, 120 + 30 * wy + wv, 168 + 30 * wy + wv], -1)
    water = np.broadcast_to(water, (y1 - y0, SWL, 3)).copy()
    im.paste(Image.fromarray(np.clip(water, 0, 255).astype('uint8')).convert('RGBA'), (0, y0))
    for _ in range(int((y1 - y0) / 18)):
        x = r.uniform(0, SWL - 30); y = r.uniform(y0, y1); L = r.uniform(18, 40)
        d.arc((x, y, x + L, y + 10), 200, 340, fill=(200, 230, 245), width=2)
    d.rectangle((SWL - 12, y0, SWL - 4, y1), fill=(120, 120, 126))                   # railing
    for yy in range(y0, y1, 34): d.rectangle((SWL - 14, yy, SWL - 2, yy + 8), fill=(90, 90, 96))
    # mosque on the right (in view around t ~ 5-7 s)
    M = Image.new('RGBA', im.size, (0, 0, 0, 0)); mosque(M, 1000, d2row(4700), 104)
    M.paste((0, 0, 0, 0), (0, 0, SWR + 8, HW)); im.alpha_composite(M)
    # Turkish flags on roofs
    for dd, x in ((1700, 96), (3100, 990), (6200, 990), (9200, 1000)): flag(im, x, d2row(dd), 96)
    # rooftop billboards with the logo (left side only until the Bosphorus starts)
    lgw = Image.open(B.LOGO_WHITE).convert('RGBA'); bw_ = 168; lgw = lgw.resize((bw_ - 30, int((bw_ - 30) * lgw.height / lgw.width)), Image.LANCZOS)
    bb_ = Image.new('RGBA', (bw_, lgw.height + 34), (0, 0, 0, 0)); ImageDraw.Draw(bb_).rounded_rectangle((0, 0, bw_ - 1, lgw.height + 33), radius=12, fill=NAVY + (255,), outline=(244, 141, 87, 255), width=4)
    bb_.alpha_composite(lgw, (15, 17))
    for k, dd in enumerate(range(1250, int(HW), 1150)):
        left = k % 2 == 1 and dd < WATER[0] - 200
        if not left and 4300 < dd < 5100: continue                                     # keep the mosque clear
        x = SWL / 2 - 2 if left else (SWR + W) / 2 + 2; yy = d2row(dd)
        im.alpha_composite(shadow_of(pad(bb_, 14), 6, 0.5), (int(x - bb_.width / 2 - 14 + 8), int(yy - bb_.height / 2 - 14 + 10)))
        im.alpha_composite(bb_, (int(x - bb_.width / 2), int(yy - bb_.height / 2)))
    # CALL RENT branding along the whole road: logo stencils on the sidewalks
    lgn = Image.open(B.LOGO_NAVY).convert('RGBA'); lw = 210
    st_ = lgn.resize((lw, int(lw * lgn.height / lgn.width)), Image.LANCZOS).rotate(90, expand=True)
    arr = np.asarray(st_).copy(); arr[..., 3] = (arr[..., 3] * 0.78).astype('uint8'); st_ = Image.fromarray(arr)
    for k, dd in enumerate(range(700, int(HW), 1250)):
        x = (SWL + RL) / 2 if k % 2 == 0 else (RR + SWR) / 2; yy = d2row(dd)
        d.rectangle((x - 50, yy - lw / 2 - 30, x + 50, yy + lw / 2 + 30), fill=(205, 198, 186))
        im.alpha_composite(st_, (int(x - st_.width / 2), int(yy - st_.height / 2)))
    # street trees and lamp posts on the sidewalks
    for dd in range(300, int(HW), 520):
        for x in ((SWL + RL) / 2, (RR + SWR) / 2):
            if r.random() < 0.55:
                tree(d, x, d2row(dd + r.uniform(-60, 60)), 44, r)
            else:
                yy = d2row(dd + r.uniform(-60, 60)); d.ellipse((x - 9, yy - 9, x + 9, yy + 9), fill=(52, 56, 64))
    # cats and a simit cart
    for dd, x, c in ((900, 230, (232, 150, 70)), (3600, 850, (120, 120, 126)), (8300, 860, (40, 40, 44)), (10900, 240, (232, 150, 70))):
        cs = cat_sprite(c); yy = d2row(dd); im.alpha_composite(shadow_of(pad(cs, 8), 4, 0.35), (int(x - 38 + 4), int(yy - 43 + 5))); im.alpha_composite(cs, (int(x - 30), int(yy - 35)))
    for dd, x in ((2000, 845), (8800, 248)):
        yy = d2row(dd); d.rounded_rectangle((x - 32, yy - 52, x + 32, yy + 52), radius=8, fill=(200, 40, 40), outline=(120, 20, 20), width=3)
        for i in range(3):
            for j in range(2): d.ellipse((x - 24 + j * 26, yy - 40 + i * 28, x - 2 + j * 26, yy - 18 + i * 28), outline=(214, 150, 70), width=6)
    return im.convert('RGB')

if __name__ == '__main__':
    st = build(); st.save(os.path.join(HERE, '_strip.jpg'), quality=88)
    print(st.size)
