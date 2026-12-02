"""«درع اسطنبول»: kasko reel 2, ~21 s, 1080x1920, 30 fps. Original top-down game look, built frame by frame.
  0.0– 2.7  hook «القيادة في اسطنبول؟ / لعبة صعبة!», driving through Galata
  3.25      hit 1: a delivery scooter scrapes the front corner      -> heart lost «خدش!»
  5.30      hit 2: a parked car's door opens into us                 -> heart lost «صدمة!», last heart blinks
  8.00      shield power-up «التأمين الشامل» collected              -> «تم تفعيل الدرع!», hearts refill, scratches cleared
 10.80      hit 3: a taxi cuts in, bounces off the shield            -> «محمي!»
 12.60      hit 4: pothole, the shield absorbs it                    -> «محمي!»; «العب براحتك / الدرع معك»
 15.0–16.4  «المرحلة مكتملة!» + stars, iris wipe on the car
 16.5–21.0  end card on the brand navy field
usage: python3 game.py [--preview] [--audio-only]"""
import os, sys, math, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); os.chdir(HERE)
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import world as Wd
from world import B, W, H, V, HW, NAVY
FPS = 30; END0 = 16.5; DUR = 21.0
CAR_Y = 1290
OR = B.ORANGE; BRIGHT_OR = (255, 150, 82); CYAN = (90, 210, 255); RED = (255, 84, 84)
SCR = '/tmp/claude-0/-home-user-asas/d21a85a7-6665-5900-89b1-ab98434bf7ea/scratchpad/'

def ease(x): x = min(max(x, 0.0), 1.0); return x * x * (3 - 2 * x)
def back(x, k=1.7): x = min(max(x, 0.0), 1.0) - 1; return x * x * ((k + 1) * x + k) + 1
def lerp(a, b, u): return a + (b - a) * u

# ---------------- motion ----------------
_ts = np.arange(0, DUR + 1, 1 / 600)
_v = np.where(_ts < 14.6, V, V * (1 - 0.55 * np.clip((_ts - 14.6) / 1.6, 0, 1) ** 1.5))
_p = np.concatenate([[0], np.cumsum(_v[:-1]) / 600])
def p(t): return float(np.interp(t, _ts, _p))
def y0(t): return HW - H - p(t)                      # strip row at the top of the screen
def scr(R, t): return R - y0(t)                      # strip row -> screen y

def keys(t, K):
    """smooth interpolation through (time, value) keys"""
    if t <= K[0][0]: return K[0][1]
    for (t0, v0), (t1, v1) in zip(K, K[1:]):
        if t < t1: return lerp(v0, v1, ease((t - t0) / (t1 - t0)))
    return K[-1][1]
CARX = [(0, 660), (2.95, 660), (3.25, 652), (3.45, 600), (4.15, 420), (5.28, 420), (5.42, 398), (5.95, 420), (6.7, 420), (7.6, 540),
        (8.7, 540), (9.7, 660), (10.78, 660), (10.92, 676), (11.3, 660), (14.4, 660), (15.6, 540)]
def carx(t): return keys(t, CARX)
def carv(t, dt=1 / 60): return (carx(t + dt) - carx(t - dt)) / (2 * dt)

HIT1, HIT2, PICK, HIT3, HIT4 = 3.25, 5.30, 8.00, 10.80, 12.60
R_DOOR = y0(HIT2) + CAR_Y - 30
PARKED = [(R_DOOR - 660, (230, 232, 236)), (R_DOOR - 330, (70, 110, 170)), (R_DOOR, (240, 240, 244)), (R_DOOR + 330, (120, 124, 132))]
R_PU = y0(PICK) + CAR_Y - 130
R_PH = y0(HIT4) + CAR_Y - 110

def scooter_pos(t):
    if t < 2.3 or t > 4.8: return None
    if t <= HIT1:
        u = (t - 2.3) / (HIT1 - 2.3); return lerp(975, 772, ease(u) * 0.6 + u * 0.4), lerp(820, 1118, u)
    u = (t - HIT1) / (4.8 - HIT1)
    return 772 + 70 * ease(u * 2) + 6 * math.sin((t - HIT1) * 30) * math.exp(-(t - HIT1) * 6), lerp(1118, -220, u ** 1.3)
def taxi_pos(t):
    """the taxi overtakes from behind in the left lane, cuts in and hits the shield while coming alongside, then speeds away"""
    if t < 9.6 or t > 12.4: return None
    if t <= 10.6: u = (t - 9.6) / 1.0; return 420, lerp(2150, 1335, 1 - (1 - u) ** 2)
    if t <= HIT3: u = (t - 10.6) / (HIT3 - 10.6); return lerp(420, 466, ease(u)), lerp(1335, 1285, u)
    u = (t - HIT3) / (12.4 - HIT3)
    return lerp(466, 412, ease(min(1, (t - HIT3) / 0.35))), lerp(1285, -280, u ** 1.6)
def heading(posf, t, dt=1 / 60):
    a, b = posf(t - dt), posf(t + dt)
    if a is None or b is None: return 0.0
    vx = (b[0] - a[0]) / (2 * dt); vy = (b[1] - a[1]) / (2 * dt) - V      # world velocity (camera scrolls up at V)
    return math.degrees(math.atan2(-vx, -vy))

# ---------------- assets ----------------
print('building world…'); STRIP = np.asarray(Wd.build())
CAR = Wd.car_sprite(); TAXI = Wd.car_sprite((243, 190, 30), taxi=True, roof_logo=False)
PCARS = [Wd.car_sprite(c, roof_logo=False) for _, c in PARKED]
SCOOT = Wd.scooter_sprite(); POT = Wd.pothole_sprite()
HEART = Wd.heart_icon(64); HEART_OFF = Wd.heart_icon(64, (96, 102, 116))
SH_BIG = Wd.shield_icon(190); SH_HUD = Wd.shield_icon(70); SH_HUD_OFF = Wd.shield_icon(70, glow=False, fill_top=(90, 96, 110), fill_bot=(70, 76, 90), edge=(150, 156, 168))
F = B.F

def text_layer(t, size, col, font=B.AR_BLACK, stroke=8, rtl=True):
    f = F(font, size); kw = dict(font=f, anchor='mm') ; kw.update(dict(direction='rtl', language='ar') if rtl else dict(direction='ltr', language='en'))
    d0 = ImageDraw.Draw(Image.new('L', (4, 4))); bb = d0.textbbox((0, 0), t, stroke_width=stroke, **kw)
    w, h = bb[2] - bb[0] + 80, bb[3] - bb[1] + 80
    L = Image.new('RGBA', (w, h), (0, 0, 0, 0)); sh = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(sh).text((w / 2, h / 2 + 8), t, fill=(0, 0, 0, 150), stroke_width=stroke + 6, stroke_fill=(0, 0, 0, 150), **kw)
    ImageDraw.Draw(L).text((w / 2, h / 2), t, fill=col + (255,), stroke_width=stroke, stroke_fill=NAVY + (255,), **kw)
    sh = sh.filter(ImageFilter.GaussianBlur(12)); sh.alpha_composite(L); return sh
TX = {
    'hook1': text_layer('القيادة في اسطنبول؟', 80, (255, 255, 255)),
    'hook2': text_layer('مرحلة صعبة!', 112, BRIGHT_OR),
    'scratch': text_layer('خدش!', 84, RED), 'bump': text_layer('صدمة!', 84, RED),
    'safe': text_layer('محمي!', 84, CYAN),
    'on1': text_layer('تم تفعيل درع', 92, (255, 255, 255)), 'on2': text_layer('التأمين الشامل', 104, BRIGHT_OR),
    'play1': text_layer('سوق براحتك', 92, (255, 255, 255)), 'play2': text_layer('الدرع معك', 112, BRIGHT_OR),
    'done': text_layer('المرحلة مكتملة!', 96, (255, 255, 255)),
    'minus': text_layer('-1', 54, RED, B.LT_BOLD, 6, False),
    'tag': text_layer('التأمين الشامل', 46, (255, 255, 255), stroke=6),
}

def put(fr, L, cx, cy, a=1.0, s=1.0, rot=0.0):
    if a <= 0.01 or s <= 0.01: return
    if abs(s - 1) > 1e-3: L = L.resize((max(1, int(L.width * s)), max(1, int(L.height * s))), Image.LANCZOS)
    if abs(rot) > 0.05: L = L.rotate(rot, Image.BICUBIC, expand=True)
    if a < 0.999:
        arr = np.asarray(L).copy(); arr[..., 3] = (arr[..., 3] * a).astype('uint8'); L = Image.fromarray(arr, 'RGBA')
    fr.alpha_composite(L, (int(cx - L.width / 2), int(cy - L.height / 2))) if (-L.width < cx - L.width / 2 < W and -L.height < cy - L.height / 2 < H) else None

def with_shadow(fr, L, cx, cy, rot=0.0, s=1.0, off=(10, 14), blur=9, alpha=0.45):
    if abs(s - 1) > 1e-3: L = L.resize((max(1, int(L.width * s)), max(1, int(L.height * s))), Image.LANCZOS)
    if abs(rot) > 0.05: L = L.rotate(rot, Image.BICUBIC, expand=True)
    S = Wd.shadow_of(Wd.pad(L, 20), blur, alpha)
    fr.alpha_composite(S, (int(cx - S.width / 2 + off[0]), int(cy - S.height / 2 + off[1])))
    fr.alpha_composite(L, (int(cx - L.width / 2), int(cy - L.height / 2)))

# ---------------- damage decals on the car ----------------
def damaged_car(t):
    c = CAR.copy(); d = ImageDraw.Draw(c); ox = 20; w, h = 146, 300; r = np.random.default_rng(5)
    def scratches(x0, y0, x1, y1, n, a):
        for i in range(n):
            yy = lerp(y0, y1, i / max(1, n - 1)) + r.uniform(-4, 4)
            d.line([(x0 + r.uniform(-3, 3), yy), (x1 + r.uniform(-3, 3), yy + r.uniform(-14, 14))], fill=(235, 225, 225, int(220 * a)), width=2)
    clear = 1 - ease((t - (PICK + 0.25)) / 0.5)
    if t >= HIT1 and clear > 0:
        a = min(1, (t - HIT1) / 0.08) * clear
        scratches(ox + w - 10, 22, ox + w - 34, 70, 6, a)
        d.ellipse((ox + w - 34, 18, ox + w - 4, 46), fill=(120, 14, 20, int(170 * a)))
    if t >= HIT2 and clear > 0:
        a = min(1, (t - HIT2) / 0.08) * clear
        scratches(ox + w - 6, 120, ox + w - 30, 190, 7, a)
        d.ellipse((ox + w - 40, 132, ox + w - 6, 176), fill=(110, 12, 18, int(160 * a)))
    return c

# ---------------- particles ----------------
def sparks(fr, x, y, t0, t, col, n=22, seed=0, speed=520):
    u = t - t0
    if u < 0 or u > 0.55: return
    r = np.random.default_rng(seed); d = ImageDraw.Draw(fr)
    for _ in range(n):
        a = r.uniform(0, 2 * math.pi); v = r.uniform(0.3, 1) * speed; L = r.uniform(10, 26)
        px, py = x + math.cos(a) * v * u, y + math.sin(a) * v * u; fade = max(0, 1 - u / 0.55)
        d.line([(px, py), (px - math.cos(a) * L, py - math.sin(a) * L)], fill=col + (int(255 * fade),), width=4)
def ring(fr, x, y, t0, t, col, rmax=260, dur=0.45, width=10):
    u = (t - t0) / dur
    if u < 0 or u > 1: return
    L = Image.new('RGBA', (W, H), (0, 0, 0, 0)); rr = rmax * ease(u) + 10
    ImageDraw.Draw(L).ellipse((x - rr, y - rr, x + rr, y + rr), outline=col + (int(230 * (1 - u)),), width=max(2, int(width * (1 - u) + 2)))
    fr.alpha_composite(L.filter(ImageFilter.GaussianBlur(1.5)))
def twinkles(fr, pts, t0, t, col=(255, 255, 255)):
    d = ImageDraw.Draw(fr)
    for i, (x, y) in enumerate(pts):
        u = (t - t0 - i * 0.05) / 0.45
        if 0 <= u <= 1:
            s = 26 * math.sin(math.pi * u); a = int(255 * math.sin(math.pi * u))
            d.line([(x - s, y), (x + s, y)], fill=col + (a,), width=4); d.line([(x, y - s), (x, y + s)], fill=col + (a,), width=4)

# ---------------- shield bubble ----------------
def bubble(fr, x, y, t, sc=1.0):
    if t < PICK: return
    grow = max(0.02, back((t - PICK) / 0.35)); pulse = 0.5 + 0.5 * math.sin(t * 6)
    hitk = max([math.exp(-max(0, t - h) * 7) if t >= h else 0 for h in (HIT3, HIT4)] + [0])
    rx, ry = 118 * sc * grow * (1 + 0.06 * hitk * math.sin((t - HIT3) * 40)), 196 * sc * grow
    L = Image.new('RGBA', (int(rx * 2 + 80), int(ry * 2 + 80)), (0, 0, 0, 0)); d = ImageDraw.Draw(L); cx, cy = L.width / 2, L.height / 2
    d.ellipse((cx - rx, cy - ry, cx + rx, cy + ry), fill=CYAN + (int(28 + 30 * hitk),))
    edge = Image.new('RGBA', L.size, (0, 0, 0, 0)); ImageDraw.Draw(edge).ellipse((cx - rx, cy - ry, cx + rx, cy + ry), outline=CYAN + (int(150 + 60 * pulse + 45 * hitk),), width=7)
    L.alpha_composite(edge.filter(ImageFilter.GaussianBlur(6))); L.alpha_composite(edge)
    for k in range(6):                                                             # hex shimmer
        a = t * 0.8 + k * math.pi / 3; hx, hy = cx + math.cos(a) * rx * 0.86, cy + math.sin(a) * ry * 0.86
        d.regular_polygon((hx, hy, 14 * sc), 6, fill=(220, 245, 255, int(90 + 80 * pulse)))
    fr.alpha_composite(L, (int(x - cx), int(y - cy)))

# ---------------- HUD ----------------
HUD_Y = 190
def star(d, cx, cy, r, col):
    pts = [(cx + math.cos(-math.pi / 2 + i * math.pi / 5) * (r if i % 2 == 0 else r * 0.45), cy + math.sin(-math.pi / 2 + i * math.pi / 5) * (r if i % 2 == 0 else r * 0.45)) for i in range(10)]
    d.polygon(pts, fill=col + (255,), outline=(255, 255, 255, 255), width=4)
def hud(fr, t):
    L = Image.new('RGBA', (W, 320), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    d.rounded_rectangle((36, HUD_Y - 52, W - 36, HUD_Y + 52), radius=52, fill=(10, 24, 44, 175), outline=(255, 255, 255, 70), width=3)
    lost = [HIT1, HIT2]; refill = [PICK + 0.30, PICK + 0.45]
    for i in range(3):                                   # hearts, right to left
        x = W - 100 - i * 78; gone = i < 2 and t >= lost[1 - i] and t < refill[1 - i] if False else None
        idx_lost_t = {2: HIT1, 1: HIT2}.get(i); idx_ref_t = {2: refill[1], 1: refill[0]}.get(i)
        off = idx_lost_t is not None and idx_lost_t <= t < idx_ref_t
        s = 1.0
        if idx_lost_t is not None and 0 <= t - idx_lost_t < 0.35: s = 1 + 0.45 * math.sin(math.pi * (t - idx_lost_t) / 0.35)
        if idx_ref_t is not None and 0 <= t - idx_ref_t < 0.3: s = 1 + 0.5 * math.sin(math.pi * (t - idx_ref_t) / 0.3)
        im = HEART_OFF if off else HEART
        a = 1.0
        if i == 0 and HIT2 + 0.3 < t < PICK: a = 0.35 + 0.65 * (0.5 + 0.5 * math.cos((t - HIT2) * 14))
        put(L, im, x, HUD_Y, a, s)
    act = t >= PICK + 0.1
    s = 1 + (0.6 * math.sin(math.pi * min(1, (t - PICK - 0.1) / 0.35)) if 0 <= t - PICK - 0.1 < 0.35 else 0)
    put(L, SH_HUD if act else SH_HUD_OFF, W - 100 - 3 * 78 - 14, HUD_Y, 1.0 if act else 0.55, s)
    f = F(B.AR_BOLD, 36); d.text((84, HUD_Y + 2), 'المرحلة: اسطنبول', font=f, fill=(255, 255, 255, 235), anchor='lm', direction='rtl', language='ar')
    fr.alpha_composite(L, (0, 0))
    for tl in (HIT1, HIT2):                               # "-1" floats up from the HUD
        u = (t - tl) / 0.8
        if 0 <= u <= 1:
            i = 2 if tl == HIT1 else 1; put(fr, TX['minus'], W - 100 - i * 78, HUD_Y + 70 - 40 * u, 1 - u ** 2)

# ---------------- end card ----------------
_eb = Image.fromarray(STRIP[0:H + 900]).filter(ImageFilter.GaussianBlur(7))
_eb = np.asarray(_eb, np.float32) * 0.42 + np.array([8, 24, 41], np.float32) * 0.58          # blurred game street under a navy tint
_ys, _xs = np.mgrid[0:H + 900, 0:W].astype(np.float32)
_eb *= (1 - 0.45 * np.clip(np.sqrt(((_xs - W / 2) / W) ** 2 + ((_ys - H / 2 - 450) / H) ** 2) * 1.4, 0, 1) ** 2)[..., None]
ENDBG = _eb.astype('uint8')
def end_bg(t):
    u = t - END0; off = int(900 - 90 * u)                                                  # keeps scrolling slowly, like the game
    fr = Image.fromarray(ENDBG[off:off + H]).convert('RGBA'); d = ImageDraw.Draw(fr); r = np.random.default_rng(9)
    for i in range(46):                                                                    # twinkling sparkles
        x, y, ph = r.uniform(40, W - 40), r.uniform(60, H - 60), r.uniform(0, 6.3); a = max(0, math.sin(t * 2.6 + ph)) ** 3
        if 130 < x < W - 130 and 140 < y < 1440: continue                                  # keep the text area clean
        if a > 0.05:
            s_ = 5 + 9 * a; c = (255, 214, 102, int(220 * a)) if i % 3 else CYAN + (int(200 * a),)
            d.line([(x - s_, y), (x + s_, y)], fill=c, width=3); d.line([(x, y - s_), (x, y + s_)], fill=c, width=3)
    for k in range(3):                                                                     # soft neon game border
        ImageDraw.Draw(fr).rounded_rectangle((26 + k * 3, 26 + k * 3, W - 26 - k * 3, H - 26 - k * 3), radius=44, outline=CYAN + (90 - k * 28,), width=3)
    return fr
LOGO = B.load_logo(700); ICONS = B.load_icons(50)
def endcard(t):
    fr = end_bg(t); u = t - END0
    cy_ = 1665 - 5 * math.sin(t * 3); with_shadow(fr, CAR, W / 2, cy_, s=0.88); bubble(fr, W / 2, cy_, t, 0.88)
    put(fr, Wd.shield_icon(230), W / 2, 290, ease(u / 0.25), back(u / 0.45))
    put(fr, text_layer('التأمين الشامل', 100, (255, 255, 255), stroke=7), W / 2, 505, ease((u - 0.35) / 0.25), 0.9 + 0.1 * back((u - 0.35) / 0.35))
    put(fr, text_layer('درعك في كل طريق', 72, BRIGHT_OR, stroke=6), W / 2, 628, ease((u - 0.6) / 0.25), 0.9 + 0.1 * back((u - 0.6) / 0.35))
    a = ease((u - 1.0) / 0.35)
    if a > 0:
        L = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
        L.alpha_composite(LOGO, ((W - LOGO.width) // 2, 745))
        y = 745 + LOGO.height + 50; d.line([(W / 2 - 170, y), (W / 2 + 170, y)], fill=OR + (255,), width=4)
        B.draw_slogan(d, y + 58, 40)
        B.draw_contacts(d, L, y + 170, F(B.CT_FONT, 48), ICONS, 86, 50)
        d.text((W / 2, y + 370), 'خدمة اختيارية برسوم إضافية · وفق الشروط والأحكام', font=F(B.AR_BOLD, 30), fill=B.SOFT + (255,), anchor='mm', direction='rtl', language='ar')
        arr = np.asarray(L).copy(); arr[..., 3] = (arr[..., 3] * a).astype('uint8'); fr.alpha_composite(Image.fromarray(arr), (0, int(30 * (1 - a))))
    return fr

# ---------------- frame ----------------
def frame(t):
    if t >= END0:
        fr = endcard(t)
        if t < END0 + 0.45:                                 # iris opens onto the card
            R_ = lerp(0, 1250, ease((t - END0) / 0.45)); m = Image.new('L', (W, H), 255)
            ImageDraw.Draw(m).ellipse((W / 2 - R_, 1000 - R_, W / 2 + R_, 1000 + R_), fill=0); fr.paste((8, 24, 41, 255), (0, 0), m)
        return fr.convert('RGB')
    # camera shake
    sh = 0.0
    for h_, amp in ((HIT1, 16), (HIT2, 16), (HIT3, 7), (HIT4, 8)):
        if t >= h_: sh += amp * math.exp(-(t - h_) * 9)
    dx, dy = int(sh * math.sin(t * 83)), int(sh * math.cos(t * 71))
    top = int(round(y0(t))) - dy
    fr = Image.fromarray(STRIP[max(0, top):max(0, top) + H]).convert('RGBA')
    if dx: fr = fr.transform(fr.size, Image.AFFINE, (1, 0, -dx, 0, 1, 0), fillcolor=(150, 146, 140))
    def S(R): return R - top
    # static road objects
    put(fr, POT, 660 + dx, S(R_PH), 1.0)
    for (R, c), im in zip(PARKED, PCARS):
        if -200 < S(R) < H + 200:
            if R == R_DOOR:                                  # driver's door swings into our lane
                ang = 72 * ease((t - 4.95) / 0.32) if t < HIT2 else 72 - 30 * ease((t - HIT2) / 0.25)
                hx, hy = 668 - 73 + 2 + dx, S(R) - 52
                Ld = Image.new('RGBA', (260, 260), (0, 0, 0, 0)); ImageDraw.Draw(Ld).rounded_rectangle((126, 130, 140, 236), radius=6, fill=(214, 216, 222, 255), outline=(150, 150, 158, 255), width=2)
                Ld = Ld.rotate(-ang, Image.BICUBIC, center=(133, 130))
                fr.alpha_composite(Wd.shadow_of(Ld, 5, 0.4), (int(hx - 133 + 6), int(hy - 130 + 8)))
            with_shadow(fr, im, 668 + dx, S(R))
            if R == R_DOOR: fr.alpha_composite(Ld, (int(hx - 133), int(hy - 130)))
    # power-up
    if t < PICK:
        y = S(R_PU) + 10 * math.sin(t * 5); g = 1 + 0.06 * math.sin(t * 7)
        glow = Image.new('RGBA', (420, 420), (0, 0, 0, 0)); ImageDraw.Draw(glow).ellipse((60, 60, 360, 360), fill=(255, 200, 90, 110))
        put(fr, glow.filter(ImageFilter.GaussianBlur(40)), 540 + dx, y, 1, g)
        rays = Image.new('RGBA', (520, 520), (0, 0, 0, 0)); dr = ImageDraw.Draw(rays)
        for k in range(12):
            a = t * 1.2 + k * math.pi / 6; dr.polygon([(260, 260), (260 + math.cos(a - 0.08) * 250, 260 + math.sin(a - 0.08) * 250), (260 + math.cos(a + 0.08) * 250, 260 + math.sin(a + 0.08) * 250)], fill=(255, 226, 140, 60))
        put(fr, rays.filter(ImageFilter.GaussianBlur(3)), 540 + dx, y)
        put(fr, SH_BIG, 540 + dx, y, 1, g)
        put(fr, TX['tag'], 540 + dx, y + 128)
    # other traffic
    sp = scooter_pos(t)
    if sp: with_shadow(fr, SCOOT, sp[0] + dx, sp[1], heading(scooter_pos, t), off=(8, 10), blur=6)
    tp = taxi_pos(t)
    if tp: with_shadow(fr, TAXI, tp[0] + dx, tp[1], heading(taxi_pos, t))
    # our car
    x = carx(t) + dx; rot = max(-12, min(12, -carv(t) * 0.022))
    for h_, k in ((HIT1, 9), (HIT2, 9), (HIT3, 4)):
        if t >= h_: rot += k * math.exp(-(t - h_) * 8) * math.sin((t - h_) * 38)
    hop = 1 + (0.07 * math.sin(math.pi * min(1, (t - HIT4) / 0.32)) if 0 <= t - HIT4 < 0.32 else 0)
    with_shadow(fr, damaged_car(t), x, CAR_Y, rot, hop, off=(int(12 * hop), int(16 * hop)), blur=int(10 * hop))
    bubble(fr, x, CAR_Y, t)
    # pickup flash + burst
    if PICK <= t < PICK + 0.9:
        u = (t - PICK) / 0.9; rays = Image.new('RGBA', (1400, 1400), (0, 0, 0, 0)); dr = ImageDraw.Draw(rays)
        for k in range(16):
            a = k * math.pi / 8 + u; R_ = 700 * ease(u * 1.5)
            dr.polygon([(700, 700), (700 + math.cos(a - 0.07) * R_, 700 + math.sin(a - 0.07) * R_), (700 + math.cos(a + 0.07) * R_, 700 + math.sin(a + 0.07) * R_)], fill=(255, 220, 120, int(120 * (1 - u))))
        put(fr, rays, x, CAR_Y)
        ring(fr, x, CAR_Y, PICK, t, (255, 214, 102), 420, 0.5, 14)
    if PICK <= t < PICK + 0.25:
        fl = Image.new('RGBA', (W, H), (255, 255, 255, int(170 * (1 - (t - PICK) / 0.25)))); fr.alpha_composite(fl)
    twinkles(fr, [(x + 60, CAR_Y - 120), (x + 66, CAR_Y - 30), (x + 50, CAR_Y - 140), (x + 70, CAR_Y - 10)], PICK + 0.25, t)
    # hits
    sparks(fr, 742 + dx, 1150, HIT1, t, (255, 190, 80), seed=1)
    sparks(fr, 496 + dx, CAR_Y - 40, HIT2, t, (255, 190, 80), seed=2)
    sparks(fr, 545 + dx, CAR_Y, HIT3, t, CYAN, seed=3); ring(fr, 545 + dx, CAR_Y, HIT3, t, CYAN, 200)
    sparks(fr, 660 + dx, CAR_Y - 150, HIT4, t, CYAN, 16, 4, 380); ring(fr, 660 + dx, CAR_Y - 120, HIT4, t, CYAN, 220)
    # pop words near the car
    for tl, key, px in ((HIT1, 'scratch', 820), (HIT2, 'bump', 300), (HIT3, 'safe', 870), (HIT4, 'safe', 860)):
        u = (t - tl) / 0.95
        if 0 <= u <= 1: put(fr, TX[key], min(max(px, 190), 890), 1020 - 70 * u, 1 - max(0, (u - 0.7) / 0.3), back(u / 0.25) * 1.0)
    # texts
    def show(key, y, t0, t1, d0=0.25):
        a = ease((t - t0) / d0) * (1 - ease((t - t1) / 0.25))
        if a > 0: put(fr, TX[key], W / 2, y, a, 0.85 + 0.15 * back((t - t0) / 0.35))
    show('hook1', 330, 0.15, 2.55); show('hook2', 455, 0.65, 2.55)
    show('on1', 330, PICK + 0.05, 9.85); show('on2', 455, PICK + 0.25, 9.85)
    show('play1', 330, 11.35, 14.85); show('play2', 455, 11.6, 14.85)
    show('done', 330, 15.0, 16.6)
    if t >= 15.15:
        L = Image.new('RGBA', (520, 200), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
        for i in range(3):
            s = back((t - 15.15 - i * 0.15) / 0.3)
            if s > 0: star(d, 260 + (i - 1) * 150, 100 - (18 if i == 1 else 0), 62 * s, (255, 200, 60))
        put(fr, L, W / 2, 480)
    hud(fr, t)
    # iris wipe onto the car
    if t >= 15.95:
        u = ease((t - 15.95) / 0.55); R_ = lerp(1500, 0, u)
        m = Image.new('L', (W, H), 255); ImageDraw.Draw(m).ellipse((x - R_, CAR_Y - R_, x + R_, CAR_Y + R_), fill=0)
        fr.paste((8, 24, 41, 255), (0, 0), m)
    return fr.convert('RGB')

def render_video(out):
    p_ = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                           '-c:v', 'libx264', '-profile:v', 'high', '-level:v', '4.1', '-pix_fmt', 'yuv420p', '-crf', '14', '-preset', 'slow', out], stdin=subprocess.PIPE)
    for i in range(int(DUR * FPS)): p_.stdin.write(frame(i / FPS).tobytes())
    p_.stdin.close(); p_.wait()

if __name__ == '__main__':
    if '--preview' in sys.argv:
        ts = [1.2, 3.3, 5.35, 6.8, 8.15, 9.0, 10.85, 12.65, 13.5, 15.6, 16.2, 19.0]
        ims = [frame(t).resize((270, 480)) for t in ts]
        s = Image.new('RGB', (6 * 274, 2 * 484), 'white')
        for i, im in enumerate(ims): s.paste(im, ((i % 6) * 274, (i // 6) * 484))
        s.save(SCR + 'game_preview.jpg', quality=90); print('ok')
    else:
        os.makedirs('final', exist_ok=True); render_video('final/_video.mp4'); print('video done')
