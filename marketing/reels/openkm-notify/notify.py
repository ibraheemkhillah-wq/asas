"""Open-km reel «الإشعار» (dark, 9:16, 30 fps, 20 s) — built fully in code, no AI video.
A phone in a car at night; generic rental warnings pile up («باقي 50 كم من الحد اليومي», «تجاوزت الحد»,
«كل كم زيادة = 20 ليرة»), a live fee counter climbs, the phone buzzes, glitches… one swipe clears it all and a single
CALL & RENT notification arrives: «عدادك مفتوح». End card with logo, contacts and the fee note.
usage: python3 notify.py [--preview] [--audio-only]"""
import os, sys, math, subprocess, wave
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE)
sys.path.insert(0, os.path.join(HERE, '..', '..', 'brand-kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops
import brand as B
W, H, FPS, SR = 1080, 1920, 30, 48000
DUR = 22.8
S0 = 3.8                                               # v4: story starts after the rental pickup intro
NAVY = (16, 38, 66); OR = (255, 150, 82); RED = (255, 69, 58); AMBER = (255, 176, 32); WHITE = (255, 255, 255)
SCR = '/tmp/claude-0/-home-user-asas/d21a85a7-6665-5900-89b1-ab98434bf7ea/scratchpad/'
FK, FKB, FKM = B.AR_BLACK, B.AR_BOLD, 'NotoKufiArabic-Medium.ttf'

def ease(x): x = min(max(x, 0.0), 1.0); return x * x * (3 - 2 * x)
def back(x, k=1.6): x = min(max(x, 0.0), 1.0) - 1; return x * x * ((k + 1) * x + k) + 1
def lerp(a, b, u): return a + (b - a) * u
def F(name, s): return B.F(name, s)
AR = dict(direction='rtl', language='ar')

# ---------------- timeline ----------------
T_N = [S0 + x for x in (1.2, 2.8, 4.0, 6.4, 7.6, 8.6, 9.2)]               # warning notifications arrive
T_LIVE = S0 + 5.0                                           # live fee counter appears
T_GLITCH, T_SWIPE, T_CR = S0 + 9.8, S0 + 10.25, S0 + 11.25            # glitch, swipe-away, CALL & RENT notification
T_PUSH, T_END = S0 + 12.0, S0 + 15.4
T_PICK, SPIN0, SPIN1 = 0.3, 2.9, 4.8                  # v5: pickup card held ~2.6 s, slower 1.9 s clock spin                # pickup notification, clock spin 09:00 → 02:14
def day(t): return 1 - ease((t - SPIN0) / (SPIN1 - SPIN0))                             # push-in on the phone, end card
def km_over(t): return int(np.interp(t, [T_LIVE, S0 + 6.4, S0 + 7.6, S0 + 9.6], [0, 10, 20, 30]))
def danger(t):                                         # 0 calm … 1 full alarm
    return ease((t - S0 - 2.6) / 1.2) * (1 - ease((t - T_SWIPE - 0.3) / 0.6))

# ---------------- background: night drive bokeh ----------------
RNG = np.random.default_rng(11)
LIGHTS = [dict(a=RNG.uniform(0, 2 * math.pi), r0=RNG.uniform(0.05, 0.3), sp=RNG.uniform(0.18, 0.5), ph=RNG.uniform(0, 1),
               size=RNG.uniform(6, 26), col=[(255, 170, 70), (255, 210, 140), (255, 60, 50), (200, 220, 255)][RNG.integers(0, 4)])
          for _ in range(70)]
def background(t):
    w, h = W // 2, H // 2; im = Image.new('RGB', (w, h), (6, 9, 16)); d = ImageDraw.Draw(im)
    dz = danger(t); calm = ease((t - T_CR) / 1.0)
    speed = 1.0 + 1.2 * ease((t - T_PUSH) / 1.5)
    cx, cy = w / 2, h * 0.42
    bt = t + 9.0 * ease((t - SPIN0) / (SPIN1 - SPIN0))  # hours pass: the road rushes by during the clock spin
    for L in LIGHTS:                                    # lights stream out of the vanishing point = forward motion
        u = (L['ph'] + bt * L['sp'] * 0.35 * speed) % 1.0
        r = (L['r0'] + u ** 2 * 1.4) * w
        x, y = cx + math.cos(L['a']) * r, cy + math.sin(L['a']) * r * 0.75
        s = L['size'] * (0.4 + 1.8 * u); a = min(1, u * 3) * (1 - max(0, u - 0.85) / 0.15)
        c = np.array(L['col'], np.float32)
        c = c * (1 - 0.6 * dz) + np.array([255, 50, 40]) * 0.6 * dz
        c = c * (1 - 0.55 * calm) + np.array([70, 220, 140]) * 0.55 * calm      # v3: soothing green after CALL & RENT
        d.ellipse((x - s, y - s, x + s, y + s), fill=tuple(int(v * a * 0.85) for v in c))
    im = im.filter(ImageFilter.GaussianBlur(9)).resize((W, H), Image.BILINEAR)
    a = np.asarray(im, np.float32)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    rr = np.sqrt(((xx - W / 2) / W) ** 2 + ((yy - H / 2) / H) ** 2)
    pulse = 0.5 + 0.5 * math.sin(t * 7.5)
    a *= (1 - 0.55 * np.clip(rr * 1.6, 0, 1) ** 2)[..., None]
    a += (np.clip(rr * 1.5, 0, 1) ** 2 * (60 + 50 * pulse) * dz)[..., None] * np.array([1, 0.08, 0.06])
    dk = day(t)
    if dk > 0.001:                                      # morning: soft daylight that fades into the night
        sky = np.stack([150 + 60 * (yy / H), 175 + 40 * (yy / H), 205 - 20 * (yy / H)], -1)
        a = a * (1 - 0.8 * dk) + sky * 0.8 * dk
    return np.clip(a, 0, 255)
_bg_cache = {}

# ---------------- phone ----------------
PW, PH = 760, 1560; PX, PY = (W - PW) // 2, 300; BEZ = 16; SW, SH = PW - 2 * BEZ, PH - 2 * BEZ
def rounded_mask(w, h, r):
    m = Image.new('L', (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), radius=r, fill=255); return m
SCREEN_MASK = rounded_mask(SW, SH, 96)
def phone_body():
    """v3: realistic titanium phone: brushed metal rim with a light falloff, thin black glass border, lit buttons"""
    PAD = 60; im = Image.new('RGBA', (PW + 2 * PAD, PH + 2 * PAD), (0, 0, 0, 0))
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((PAD + 10, PAD + 30, PAD + PW + 10, PAD + PH + 30), radius=116, fill=(0, 0, 0, 220))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(34)))
    # metal rim: horizontal + vertical light falloff (light from the upper left, like street light through the windscreen)
    gx = np.linspace(0, 1, PW)[None, :]; gy = np.linspace(0, 1, PH)[:, None]
    lum = 70 + 85 * np.exp(-((gx - 0.08) / 0.18) ** 2) + 40 * np.exp(-((gy - 0.12) / 0.25) ** 2) - 25 * gx
    rim = np.stack([lum * 0.98, lum, lum * 1.05], -1)
    rim += np.random.default_rng(2).normal(0, 2.2, (PH, 1, 1))                         # brushed texture
    rimI = Image.fromarray(np.clip(rim, 0, 255).astype('uint8')).convert('RGBA'); rimI.putalpha(rounded_mask(PW, PH, 116))
    im.alpha_composite(rimI, (PAD, PAD))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((PAD + 1, PAD + 1, PAD + PW - 2, PAD + PH - 2), radius=115, outline=(210, 214, 222, 150), width=2)   # chamfer highlight
    d.rounded_rectangle((PAD + 7, PAD + 7, PAD + PW - 8, PAD + PH - 8), radius=110, fill=(4, 4, 6, 255))                    # glass + black border
    for y0, y1 in ((330, 410), (440, 520)):                                              # volume buttons (left), power (right)
        d.rounded_rectangle((PAD - 7, y0, PAD + 2, y1), radius=4, fill=(150, 154, 162, 255)); d.line([(PAD - 6, y0 + 4), (PAD - 6, y1 - 4)], fill=(205, 208, 214, 255), width=2)
    d.rounded_rectangle((PAD - 7, 250, PAD + 2, 292), radius=4, fill=(150, 154, 162, 255))
    d.rounded_rectangle((PAD + PW - 2, 400, PAD + PW + 7, 560), radius=4, fill=(120, 124, 132, 255))
    for x in (PAD + 160, PAD + PW - 160):                                               # antenna lines
        d.line([(x, PAD), (x, PAD + 7)], fill=(60, 62, 68, 255), width=4); d.line([(x, PAD + PH - 7), (x, PAD + PH)], fill=(60, 62, 68, 255), width=4)
    return im
BEZ = 18; SW, SH = PW - 2 * BEZ, PH - 2 * BEZ
SCREEN_MASK = rounded_mask(SW, SH, 98)
PHONE = phone_body()
# wallpaper: deep navy with a warm road-light glow
yy, xx = np.mgrid[0:SH, 0:SW].astype(np.float32)
WALL = np.stack([8 + 10 * (yy / SH), 14 + 16 * (yy / SH), 28 + 30 * (yy / SH)], -1)
WALL += np.exp(-(((xx - SW * 0.5) / (SW * 0.6)) ** 2 + ((yy - SH * 0.95) / (SH * 0.35)) ** 2))[..., None] * np.array([90, 46, 20])
WALL_IM = Image.fromarray(np.clip(WALL, 0, 255).astype('uint8')).convert('RGBA')
GLASS = WALL_IM.filter(ImageFilter.GaussianBlur(24))
WALLD = np.stack([120 + 60 * (yy / SH), 160 + 40 * (yy / SH), 210 - 10 * (yy / SH)], -1) + np.exp(-(((xx - SW * 0.5) / (SW * 0.6)) ** 2 + ((yy - SH * 0.9) / (SH * 0.4)) ** 2))[..., None] * np.array([90, 60, 10])
WALL_DAY = Image.fromarray(np.clip(WALLD, 0, 255).astype('uint8')).convert('RGBA')

# ---------------- icons ----------------
def icon_bg(size, c1, c2):
    g = np.linspace(0, 1, size)[:, None, None]; a = np.array(c1)[None, None] * (1 - g) + np.array(c2)[None, None] * g
    im = Image.fromarray(np.repeat(a, size, 1).astype('uint8')).convert('RGBA'); im.putalpha(rounded_mask(size, size, int(size * 0.24))); return im
def icon_warn(size, c1, c2):
    im = icon_bg(size, c1, c2); d = ImageDraw.Draw(im); s = size
    d.polygon([(s * 0.5, s * 0.2), (s * 0.84, s * 0.78), (s * 0.16, s * 0.78)], fill=(255, 255, 255, 255))
    d.rounded_rectangle((s * 0.465, s * 0.38, s * 0.535, s * 0.6), radius=3, fill=c2 + (255,)); d.ellipse((s * 0.465, s * 0.645, s * 0.535, s * 0.715), fill=c2 + (255,))
    return im
def icon_coin(size):
    im = icon_bg(size, (255, 95, 80), (200, 30, 30)); d = ImageDraw.Draw(im); s = size
    d.ellipse((s * 0.22, s * 0.22, s * 0.78, s * 0.78), fill=(255, 214, 90, 255), outline=(255, 255, 255, 255), width=max(2, s // 26))
    d.text((s * 0.5, s * 0.47), 'ل', font=F(FK, int(s * 0.36)), fill=(170, 30, 30, 255), anchor='mm', **AR)
    return im
def icon_cr(size):
    im = icon_bg(size, (34, 72, 112), (12, 30, 54)); lg = B.load_logo(int(size * 0.78))
    im.alpha_composite(lg, ((size - lg.width) // 2, (size - lg.height) // 2)); return im
def check_icon(size, col):
    im = Image.new('RGBA', (size, size), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse((0, 0, size - 1, size - 1), fill=col + (255,))
    d.line([(size * 0.27, size * 0.52), (size * 0.44, size * 0.68), (size * 0.74, size * 0.34)], fill=(255, 255, 255, 255), width=max(3, size // 9), joint='curve')
    return im

# ---------------- notification cards ----------------
CW = SW - 44
def card(icon, app, title, body, accent=None, glow=None, h=168):
    im = Image.new('RGBA', (CW, h), (0, 0, 0, 0))
    m = rounded_mask(CW, h, 38)
    im.paste((40, 46, 60, 205), (0, 0), m)
    if accent: im.alpha_composite(Image.new('RGBA', (CW, h), accent + (34,)), (0, 0)); im.putalpha(ImageChops.multiply(im.split()[3], m))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, CW - 1, h - 1), radius=38, outline=(255, 255, 255, 40), width=2)
    ic = icon.resize((84, 84), Image.LANCZOS); im.alpha_composite(ic, (CW - 84 - 22, (h - 84) // 2))
    x = CW - 84 - 22 - 20
    d.text((x, 34), app, font=F(FKM, 24), fill=(200, 205, 215, 255), anchor='rm', **AR)
    d.text((26, 34), 'now', font=F(B.LT_TEXT, 24), fill=(170, 176, 188, 255), anchor='lm')
    d.text((x, 82), title, font=F(FK, 32), fill=WHITE + (255,), anchor='rm', **AR)
    d.text((x, 128), body, font=F(FKM, 26), fill=(215, 220, 230, 255), anchor='rm', **AR)
    return im
WARN_A = icon_warn(120, (255, 205, 80), (230, 140, 10)); WARN_R = icon_warn(120, (255, 110, 90), (200, 32, 32))
COIN = icon_coin(120); CRI = icon_cr(120)
def icon_key(size):
    im = icon_bg(size, (90, 170, 255), (30, 90, 200)); d = ImageDraw.Draw(im); s = size
    d.ellipse((s * 0.2, s * 0.28, s * 0.5, s * 0.58), outline=(255, 255, 255, 255), width=max(3, s // 14))
    d.line([(s * 0.47, s * 0.47), (s * 0.82, s * 0.47)], fill=(255, 255, 255, 255), width=max(3, s // 12))
    for x in (0.68, 0.78): d.line([(s * x, s * 0.47), (s * x, s * 0.62)], fill=(255, 255, 255, 255), width=max(3, s // 14))
    return im
APP = 'تنبيه العدّاد'
PICK_CARD = None
PICK_CARD = card(icon_key(120), 'تطبيق التأجير', 'تم استلام سيارتك المستأجرة', 'رحلة سعيدة! الحد اليومي: 200 كم', (80, 160, 255))
NOTES = [card(WARN_A, APP, 'بقي 50 كم على الحد اليومي', 'اقتربت من الحد المسموح', AMBER),
         card(WARN_R, APP, 'تجاوزت الحد اليومي للكيلومترات', 'ستُحتسب رسوم إضافية', RED),
         card(COIN, APP, 'كل كيلومتر إضافي = 20 ليرة', 'تُضاف إلى فاتورتك', RED),
         card(WARN_R, APP, 'تجاوزت الحد بـ 10 كم', 'الرسوم المتراكمة: 200 ليرة', RED),
         card(WARN_R, APP, 'تجاوزت الحد بـ 20 كم', 'الرسوم المتراكمة: 400 ليرة', RED),
         card(WARN_A, APP, 'انتبه للعدّاد!', 'كل كيلومتر يُحتسب عليك', AMBER),
         card(WARN_R, APP, 'تجاوزت الحد بـ 28 كم', 'الرسوم المتراكمة: 560 ليرة', RED)]
def live_card(n, t):
    h = 250; im = Image.new('RGBA', (CW, h), (0, 0, 0, 0)); m = rounded_mask(CW, h, 44)
    im.paste((52, 18, 22, 225), (0, 0), m); d = ImageDraw.Draw(im)
    pulse = 0.5 + 0.5 * math.sin(t * 9)
    d.rounded_rectangle((0, 0, CW - 1, h - 1), radius=44, outline=(255, 80, 70, int(120 + 100 * pulse)), width=3)
    ic = COIN.resize((70, 70), Image.LANCZOS); im.alpha_composite(ic, (CW - 70 - 24, 24))
    d.text((CW - 70 - 24 - 18, 46), 'رسوم الكيلومترات الإضافية', font=F(FKB, 26), fill=(255, 200, 196, 255), anchor='rm', **AR)
    d.text((CW - 24, 120), f'{n} كم إضافية', font=F(FK, 40), fill=WHITE + (255,), anchor='rm', **AR)
    fee = f'{20 * n} ليرة'
    sc = 1 + 0.10 * max(0, 1 - ((t * 7) % 1) * 3) if n > 0 else 1        # tiny bump on each tick
    d.text((30, 122), fee, font=F(FK, int(64 * sc)), fill=(255, 92, 80, 255), anchor='lm', **AR)
    # progress bar: how far past the limit
    d.rounded_rectangle((26, 196, CW - 26, 214), radius=9, fill=(90, 40, 44, 255))
    fx = lerp(CW - 26, 26, min(1, n / 30))
    d.rounded_rectangle((fx, 196, CW - 26, 214), radius=9, fill=(255, 70, 58, 255))
    d.text((CW - 26, 234), 'الحد اليومي', font=F(FKM, 20), fill=(220, 180, 180, 255), anchor='rm', **AR)
    return im
CR_CARD = None
def cr_card(t):
    h = 196; im = Image.new('RGBA', (CW, h), (0, 0, 0, 0)); m = rounded_mask(CW, h, 42)
    im.paste((26, 32, 46, 235), (0, 0), m); d = ImageDraw.Draw(im)
    g = 0.6 + 0.4 * math.sin(t * 3.2)
    d.rounded_rectangle((0, 0, CW - 1, h - 1), radius=42, outline=(70, 220, 140, int(150 + 100 * g)), width=4)
    im.alpha_composite(CRI.resize((92, 92), Image.LANCZOS), (CW - 92 - 22, (h - 92) // 2))
    x = CW - 92 - 22 - 20
    d.text((x, 40), 'CALL & RENT', font=F(B.LT_BOLD, 26), fill=(230, 232, 238, 255), anchor='rm')
    d.text((26, 40), 'now', font=F(B.LT_TEXT, 24), fill=(170, 176, 188, 255), anchor='lm')
    tw = d.textbbox((0, 0), 'عدّادك مفتوح', font=F(FK, 40), **AR)[2]
    d.text((x, 96), 'عدّادك مفتوح', font=F(FK, 40), fill=OR + (255,), anchor='rm', **AR)
    im.alpha_composite(check_icon(40, (52, 199, 89)), (int(x - tw - 54), 76))
    d.text((x, 150), 'أكمل طريقك… بلا حدود للكيلومترات', font=F(FKM, 28), fill=WHITE + (255,), anchor='rm', **AR)
    return im

# ---------------- screen ----------------
CLOCK_F = F(B.LT_TEXT, 176); DATE_F = F(B.LT_TEXT, 34)
def lock_ui():
    L = Image.new('RGBA', (SW, SH), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    d.rounded_rectangle((SW / 2 - 118, 22, SW / 2 + 118, 86), radius=32, fill=(0, 0, 0, 255))                # dynamic island
    d.ellipse((SW / 2 + 70, 42, SW / 2 + 94, 66), fill=(14, 16, 26, 255)); d.ellipse((SW / 2 + 77, 49, SW / 2 + 85, 57), fill=(40, 50, 80, 255))
    # status bar: signal, wi-fi, battery (right); carrier (left)
    d.text((70, 54), 'TR', font=F(B.LT_TEXT, 28), fill=(235, 238, 245, 255), anchor='lm')
    x = SW - 66
    d.rounded_rectangle((x - 46, 42, x, 66), radius=7, outline=(235, 238, 245, 255), width=2); d.rounded_rectangle((x - 42, 46, x - 14, 62), radius=4, fill=(235, 238, 245, 255))
    d.rounded_rectangle((x + 2, 49, x + 6, 59), radius=2, fill=(235, 238, 245, 200))
    cx, cy = x - 74, 64
    for r in (24, 16, 8): d.arc((cx - r, cy - r, cx + r, cy + r), 225, 315, fill=(235, 238, 245, 255), width=4)
    for i in range(4): d.rounded_rectangle((x - 140 + i * 10, 64 - 6 - i * 5, x - 134 + i * 10, 66), radius=2, fill=(235, 238, 245, 255))
    # lock icon, date (2027), clock
    lx, ly = SW / 2, 150
    d.arc((lx - 13, ly - 30, lx + 13, ly - 4), 180, 360, fill=(235, 238, 245, 255), width=5); d.line([(lx - 13, ly - 17), (lx - 13, ly - 6)], fill=(235, 238, 245, 255), width=5); d.line([(lx + 13, ly - 17), (lx + 13, ly - 6)], fill=(235, 238, 245, 255), width=5)
    d.rounded_rectangle((lx - 20, ly - 8, lx + 20, ly + 22), radius=6, fill=(235, 238, 245, 255))
    # bottom: flashlight + camera buttons and the home indicator
    for bx, kind in ((110, 'torch'), (SW - 110, 'cam')):
        d.ellipse((bx - 50, SH - 170, bx + 50, SH - 70), fill=(255, 255, 255, 40))
        if kind == 'torch':
            d.rounded_rectangle((bx - 10, SH - 140, bx + 10, SH - 96), radius=5, outline=(240, 242, 248, 255), width=3); d.line([(bx - 14, SH - 140), (bx + 14, SH - 140)], fill=(240, 242, 248, 255), width=4)
        else:
            d.rounded_rectangle((bx - 24, SH - 136, bx + 24, SH - 102), radius=7, outline=(240, 242, 248, 255), width=3); d.ellipse((bx - 9, SH - 128, bx + 9, SH - 110), outline=(240, 242, 248, 255), width=3)
    d.rounded_rectangle((SW / 2 - 120, SH - 26, SW / 2 + 120, SH - 16), radius=5, fill=(240, 242, 248, 220))
    return L
LOCK_UI = lock_ui()
def glass_glare(t):
    g = np.zeros((SH, SW), np.float32); yy2, xx2 = np.mgrid[0:SH, 0:SW].astype(np.float32)
    band = (xx2 + yy2 * 0.55) / (SW + SH * 0.55)
    g += 0.07 * np.exp(-((band - 0.18) / 0.10) ** 2)                                          # static diagonal reflection
    p = (t * 0.07) % 1.4 - 0.2
    g += 0.05 * np.exp(-((band - p) / 0.05) ** 2)                                             # a street light sliding over the glass
    G = Image.new('RGBA', (SW, SH), (255, 255, 255, 0)); G.putalpha(Image.fromarray((g * 255).astype('uint8'))); return G
def screen(t):
    s = WALL_IM.copy(); d = ImageDraw.Draw(s)
    dk = day(t)
    if dk > 0.001:                                      # morning wallpaper
        s = Image.blend(s, WALL_DAY, dk)
    s.alpha_composite(LOCK_UI); d = ImageDraw.Draw(s)
    mins = 9 * 60 + (17 * 60 + 14) * ease((t - SPIN0) / (SPIN1 - SPIN0))   # 09:00 → 02:14 next day
    hh, mm = int(mins // 60) % 24, int(mins % 60)
    date = 'Friday, December 3, 2027' if mins < 24 * 60 else 'Saturday, December 4, 2027'
    spin = SPIN0 < t < SPIN1
    d.text((SW / 2, 218), date, font=DATE_F, fill=(225, 230, 240, 255), anchor='mm')
    d.text((SW / 2, 330), f'{hh:02d}:{mm:02d}', font=CLOCK_F, fill=(238, 242, 250, 255) if not spin else (255, 220, 170, 255), anchor='mm')
    if T_PICK <= t < SPIN0 + 0.6:                       # rental pickup notification
        u = (t - T_PICK) / 0.4; out = ease((t - SPIN0 - 0.15) / 0.6)
        c = PICK_CARD; ar = np.asarray(c).copy(); ar[..., 3] = (ar[..., 3] * ease(u) * (1 - out)).astype('uint8')
        s.alpha_composite(Image.fromarray(ar), (22, int(460 - 70 * (1 - back(u)) - 120 * out)))
    y0 = 460
    # swipe-away progress for every pre-CR card
    sw = (t - T_SWIPE) / 0.55
    def place(card_im, x_off, y, a, sc=1.0, rot=0.0):
        if a <= 0.01: return
        c = card_im
        if abs(sc - 1) > 1e-3: c = c.resize((int(c.width * sc), int(c.height * sc)), Image.LANCZOS)
        if abs(rot) > 0.1: c = c.rotate(rot, Image.BICUBIC, expand=True)
        if a < 0.999:
            arr = np.asarray(c).copy(); arr[..., 3] = (arr[..., 3] * a).astype('uint8'); c = Image.fromarray(arr)
        g = GLASS.crop((int(22 + x_off), int(y), int(22 + x_off) + c.width, int(y) + c.height)) if 0 <= y < SH and c.width <= SW else None
        if g is not None and g.size == c.size:
            g2 = g.copy(); g2.putalpha(c.split()[3]); s.alpha_composite(g2, (int(22 + x_off), int(y)))
        s.alpha_composite(c, (int(22 + x_off + (CW - c.width) / 2 if abs(rot) > 0.1 else 22 + x_off), int(y)))
    if t < T_SWIPE + 0.8:
        items = []                                       # (card, arrival time)
        if t >= T_LIVE: items.append(('live', T_LIVE))
        arrived = [(i, ta) for i, ta in enumerate(T_N) if t >= ta]
        stack = [('n', i, ta) for i, ta in reversed(arrived)]        # newest on top
        y = y0; k = 0
        if t >= T_LIVE:
            u = (t - T_LIVE) / 0.45
            L = live_card(km_over(t), t)
            off = (0 if sw <= 0 else -lerp(0, 900, ease(sw)))
            place(L, off, y - 60 * (1 - back(u)), ease(u) * (1 - ease(sw * 1.2)), 0.9 + 0.1 * back(u))
            y += L.height + 18
        for j, (_, i, ta) in enumerate(stack):
            u = (t - ta) / 0.4; c = NOTES[i]
            if j >= 4:                                   # older ones tuck behind
                sc = 0.94 ** (j - 3); a = max(0, 1 - 0.35 * (j - 3))
            else: sc, a = 1.0, 1.0
            dsw = max(0, sw - 0.08 * j)
            off = -lerp(0, 900, ease(dsw)); rot = 12 * ease(dsw)
            ycur = y - 70 * (1 - back(u))
            place(c, off, ycur, a * ease(u) * (1 - ease(dsw * 1.3)), sc * (0.92 + 0.08 * back(u)), rot)
            y += int((c.height + 16) * (sc if j >= 4 else 1)) if j < 4 else 26
    if t >= T_CR:
        u = (t - T_CR) / 0.5; c = cr_card(t)
        glow = Image.new('RGBA', (CW + 120, c.height + 120), (0, 0, 0, 0))
        ImageDraw.Draw(glow).rounded_rectangle((60, 60, 60 + CW, 60 + c.height), radius=46, fill=(60, 220, 130, int(150 * (0.6 + 0.4 * math.sin(t * 3.2)))))
        glow = glow.filter(ImageFilter.GaussianBlur(30))
        yc = y0 + 120 - 90 * (1 - back(u))
        ga = np.asarray(glow).copy(); ga[..., 3] = (ga[..., 3] * ease(u)).astype('uint8')
        s.alpha_composite(Image.fromarray(ga), (22 - 60, int(yc - 60)))
        place(c, 0, yc, ease(u), 0.9 + 0.1 * back(u))
    # touch dot for the swipe
    if T_SWIPE - 0.15 <= t <= T_SWIPE + 0.55:
        u = ease((t - T_SWIPE + 0.15) / 0.65); x = lerp(SW - 90, 60, u); yd = 760
        dot = Image.new('RGBA', (160, 160), (0, 0, 0, 0)); ImageDraw.Draw(dot).ellipse((40, 40, 120, 120), fill=(255, 255, 255, 150))
        s.alpha_composite(dot.filter(ImageFilter.GaussianBlur(6)), (int(x - 80), yd - 80))
    # calm: a soft green light washes over the screen when CALL & RENT arrives
    if t >= T_CR:
        u = ease((t - T_CR) / 0.8); wave_ = math.exp(-((t - T_CR - 0.35) / 0.35) ** 2)
        gl = Image.new('RGBA', (SW, SH), (0, 0, 0, 0)); ImageDraw.Draw(gl).ellipse((-SW * 0.3, SH * 0.1, SW * 1.3, SH * 0.75), fill=(60, 210, 130, int(55 * u + 70 * wave_)))
        s.alpha_composite(gl.filter(ImageFilter.GaussianBlur(120)))
    # danger tint on the glass
    dz = danger(t)
    if dz > 0.01:
        pulse = 0.5 + 0.5 * math.sin(t * 7.5)
        s.alpha_composite(Image.new('RGBA', (SW, SH), (255, 30, 20, int(26 * dz * pulse))))
    s.alpha_composite(glass_glare(t))
    s.putalpha(SCREEN_MASK); return s

def glitch(fr, k, t):
    if k <= 0: return fr
    a = fr.copy(); r = np.random.default_rng(int(t * 1000))
    for _ in range(int(10 * k)):
        y = r.integers(0, H - 80); h = r.integers(8, 70); dx = int(r.integers(-60, 60) * k)
        a[y:y + h] = np.roll(a[y:y + h], dx, axis=1)
    sh = int(14 * k); a[..., 0] = np.roll(a[..., 0], sh, axis=1); a[..., 2] = np.roll(a[..., 2], -sh, axis=1)
    return a

# ---------------- top texts + end card ----------------
def outline_text(t, size, col, stroke=7, font=FK):
    f = F(font, size); kw = dict(font=f, anchor='mm', **AR)
    bb = ImageDraw.Draw(Image.new('L', (4, 4))).textbbox((0, 0), t, stroke_width=stroke, **kw)
    w, h = bb[2] - bb[0] + 90, bb[3] - bb[1] + 90
    L = Image.new('RGBA', (w, h), (0, 0, 0, 0)); sh = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(sh).text((w / 2, h / 2 + 8), t, fill=(0, 0, 0, 170), stroke_width=stroke + 6, stroke_fill=(0, 0, 0, 170), **kw)
    ImageDraw.Draw(L).text((w / 2, h / 2), t, fill=col + (255,), stroke_width=stroke, stroke_fill=NAVY + (255,), **kw)
    sh = sh.filter(ImageFilter.GaussianBlur(12)); sh.alpha_composite(L); return sh
def fit(t, size, col, maxw=980):
    while True:
        L = outline_text(t, size, col)
        if L.width - 90 <= maxw or size <= 36: return L
        size -= 2
TOP = [(SPIN0 + 0.2, S0 + 4.6, fit('الطريق طويل… والحساب أطول', 64, WHITE)),
       (S0 + 4.8, S0 + 9.75, fit('كل كيلومتر… له ثمن', 76, (255, 110, 96))),
       (S0 + 11.9, T_END, fit('انطلق… فعدّادك مفتوح', 72, OR))]
def put(fr, L, cx, cy, a=1.0, s=1.0):
    if a <= 0.01: return
    if abs(s - 1) > 1e-3: L = L.resize((max(1, int(L.width * s)), max(1, int(L.height * s))), Image.LANCZOS)
    if a < 0.999:
        arr = np.asarray(L).copy(); arr[..., 3] = (arr[..., 3] * a).astype('uint8'); L = Image.fromarray(arr)
    fr.alpha_composite(L, (int(cx - L.width / 2), int(cy - L.height / 2)))

def infinity(size, col, w=14):
    im = Image.new('RGBA', (size * 2, size), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    pts = [(size + math.sin(a) * size * 0.9, size / 2 + math.sin(a) * math.cos(a) * size * 0.8) for a in np.linspace(0, 2 * math.pi, 240)]
    d.line(pts + [pts[0]], fill=col + (255,), width=w, joint='curve'); return im
NAVYBG = Image.fromarray(B.navy_field(900).astype('uint8')).convert('RGBA')
INF = infinity(150, OR, 16); INF_G = INF.filter(ImageFilter.GaussianBlur(14))
E1 = fit('العدّاد المفتوح', 96, WHITE); E2 = fit('الطريق لك… مهما طال', 72, OR)
LOGO = B.load_logo(640); ICONS = B.load_icons(50)
INFO = Image.new('RGBA', (W, 520), (0, 0, 0, 0)); d0 = ImageDraw.Draw(INFO)
INFO.alpha_composite(LOGO, ((W - LOGO.width) // 2, 0)); yI = LOGO.height + 44
d0.line([(W / 2 - 160, yI), (W / 2 + 160, yI)], fill=B.ORANGE + (255,), width=4); B.draw_slogan(d0, yI + 52, 38)
B.draw_contacts(d0, INFO, yI + 148, F(B.CT_FONT, 46), ICONS, 82, 50)
def styled(L, stroke=3, alpha=170):                    # v6: same look as the titles: thin navy outline + soft drop shadow
    A = L.split()[3]
    ol = Image.new('RGBA', L.size, NAVY + (255,)); ol.putalpha(A.filter(ImageFilter.MaxFilter(2 * stroke + 1)))
    sh = Image.new('RGBA', L.size, (0, 0, 0, 255)); sh.putalpha(A.filter(ImageFilter.MaxFilter(2 * stroke + 13)).filter(ImageFilter.GaussianBlur(12)).point(lambda v: int(v * alpha / 255)))
    out = Image.new('RGBA', (L.width, L.height + 40), (0, 0, 0, 0))
    out.alpha_composite(sh, (0, 8)); out.alpha_composite(ol); out.alpha_composite(L); return out
INFO = styled(INFO)
NOTE = outline_text('العدّاد المفتوح خدمة إضافية برسوم إضافية · وفق الشروط والأحكام', 30, (225, 230, 238), 3, FKM)
def endcard(u, t):
    fr = NAVYBG.copy()
    bg = background(t + 3).astype('uint8'); bgi = Image.fromarray(bg).convert('RGBA'); bgi.putalpha(70); fr.alpha_composite(bgi)
    put(fr, INF_G, W / 2, 360, ease(u / 0.4) * 0.9, 0.85 + 0.15 * back(u / 0.5))
    put(fr, INF, W / 2, 360, ease(u / 0.4), 0.85 + 0.15 * back(u / 0.5))
    put(fr, E1, W / 2, 560, ease((u - 0.3) / 0.3), 0.9 + 0.1 * back((u - 0.3) / 0.4))
    put(fr, E2, W / 2, 680, ease((u - 0.55) / 0.3), 0.9 + 0.1 * back((u - 0.55) / 0.4))
    a = ease((u - 1.0) / 0.4)
    if a > 0: put(fr, INFO, W / 2, 860 + INFO.height / 2 + 20 * (1 - a), a)
    put(fr, NOTE, W / 2, 1440, ease((u - 1.4) / 0.4))
    return np.asarray(fr.convert('RGB'), np.float32)

# ---------------- frame ----------------
def frame(t):
    if t >= T_END + 0.25: return endcard(t - T_END - 0.25, t)
    fr = Image.fromarray(background(t).astype('uint8')).convert('RGBA')
    # phone shake: a buzz on every warning + continuous jitter at the peak
    shake = 0.0
    for ta in T_N[1:] + [T_LIVE]:
        if 0 <= t - ta < 0.35: shake = max(shake, 1 - (t - ta) / 0.35)
    if S0 + 8.5 <= t < T_GLITCH + 0.3: shake = max(shake, 0.7)
    r = np.random.default_rng(int(t * FPS)); dx, dy = (r.uniform(-9, 9, 2) * shake).astype(int)
    # push-in toward the CALL & RENT card
    z = 1 + 0.32 * ease((t - T_PUSH) / 2.8)             # push in, anchored on the CALL & RENT card
    ph = PHONE.copy(); ph.alpha_composite(screen(t), (60 + BEZ, 60 + BEZ))
    sway = math.sin(t * 1.3) * 4
    if abs(z - 1) > 1e-3:
        ph = ph.resize((int(ph.width * z), int(ph.height * z)), Image.LANCZOS)
    ax, ay = 60 + PW / 2, 60 + BEZ + 460 + 120 + 98      # anchor in phone coords
    fx, fy = PX - 60 + ax, PY - 60 + ay                  # where it sits unzoomed
    fr.alpha_composite(ph, (int(fx - z * ax + dx), int(fy - z * ay + dy + sway + 120 * ease((t - T_PUSH) / 2.8))))   # drift down so the top line stays clear
    for t0, t1, L in TOP:
        put(fr, L, W / 2, 200, ease((t - t0) / 0.3) * (1 - ease((t - t1) / 0.25)), 0.9 + 0.1 * back((t - t0) / 0.4))
    a = np.asarray(fr.convert('RGB'), np.float32)
    gk = ease((t - T_GLITCH) / 0.1) * (1 - ease((t - T_SWIPE + 0.05) / 0.15))
    a = glitch(a, gk, t)
    if T_END <= t < T_END + 0.25:                       # flash into the end card
        k = ease((t - T_END) / 0.25); a = a * (1 - k) + np.array([255, 190, 150]) * k * 0.9
    if T_END + 0.25 <= t < T_END + 0.5: pass
    return a

def render(out):
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-profile:v', 'high', '-level:v', '4.2', '-pix_fmt', 'yuv420p', '-crf', '15', '-preset', 'slow', '-tune', 'animation', out],
                         stdin=subprocess.PIPE)
    for i in range(int(DUR * FPS)):
        t = i / FPS; f = frame(t)
        if T_END + 0.25 <= t < T_END + 0.55:            # fade from the flash
            k = ease((t - T_END - 0.25) / 0.3); f = np.array([255, 190, 150]) * 0.9 * (1 - k) + f * k
        p.stdin.write(np.clip(f, 0, 255).astype(np.uint8).tobytes())
    p.stdin.close(); p.wait()

# ---------------- sound ----------------
N = int(DUR * SR)
def load(f, start=0.0, dur=None):
    cmd = ['ffmpeg', '-v', 'error', '-ss', str(start)] + (['-t', str(dur)] if dur else []) + ['-i', 'snd/' + f, '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-']
    return np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).copy()
def fade(x, fi=0.005, fo=0.05):
    n = len(x); e = np.ones(n, np.float32); a, b = int(fi * SR), int(fo * SR)
    if a: e[:a] = np.linspace(0, 1, a)
    if b: e[-b:] = np.minimum(e[-b:], np.linspace(1, 0, b))
    return x * e[:, None]
def db(g): return 10 ** (np.asarray(g) / 20)
def place(bus, x, t, g=0.0):
    i = int(t * SR); L = min(len(x), N - i)
    if L > 0: bus[i:i + L] += x[:L] * db(g)
def mixdown():
    b = np.zeros((N, 2), np.float32); m = np.zeros((N, 2), np.float32)
    place(b, fade(load('s_cabin.mp3', 20.0, T_END + 0.6), 0.6, 0.5), 0.0, -22)
    place(b, fade(load('s_popup.mp3', 2.8, 0.7), 0.002, 0.15), T_PICK - 0.04, -6)                       # pickup notification
    place(b, fade(load('s_swipe.mp3', 2.6, 1.2), 0.3, 0.4), SPIN0 - 0.05, -14)                           # time rushes by
    tk = np.arange(int(0.03 * SR)) / SR; tick = (np.sin(2 * np.pi * 2600 * tk) * np.exp(-tk * 260) * 0.35).astype(np.float32)
    for i in range(22):                                                                                  # clock ticks speed up then slow
        u = i / 21; place(b, np.stack([tick, tick], 1), SPIN0 + (SPIN1 - SPIN0) * (0.5 - 0.5 * math.cos(math.pi * u)), -16)                      # night drive cabin hum
    pops = [0.0, 1.4, 2.8, 4.2]                                                                      # v3: a clear pop on every notification
    for k, ta in enumerate(T_N):
        place(b, fade(load('s_popup.mp3', pops[k % 4], 0.7), 0.002, 0.15), ta - 0.04, -5)
        if k >= 1: place(b, fade(load('s_vibrate.mp3', 0.25, 0.6), 0.01, 0.15), ta + 0.02, -12)
    place(b, fade(load('s_popup.mp3', 1.4, 0.7), 0.002, 0.15), T_LIVE - 0.04, -5)
    place(b, fade(load('s_kaching.mp3'), 0.002, 0.3), T_N[2] + 0.05, -9)                             # "20 ليرة"
    last = 0
    for i in range(int((T_GLITCH - T_LIVE) * 100)):                                                     # a coin for every km
        t = T_LIVE + i / 100; n = km_over(t)
        if n > last: place(b, fade(load('s_coin.mp3'), 0.001, 0.05), t, -17 + 0.15 * n); last = n
    place(b, fade(load('s_vibrate.mp3', 0.25, 0.7), 0.01, 0.1), S0 + 8.6, -10); place(b, fade(load('s_vibrate.mp3', 0.25, 0.7), 0.01, 0.1), S0 + 9.2, -9)
    place(b, fade(load('s_glitch.mp3', 0.0, 0.45), 0.002, 0.08), T_GLITCH, -8)
    place(b, fade(load('s_swipe.mp3', 0.25, 1.0), 0.005, 0.2), T_SWIPE - 0.05, -5)
    place(b, fade(load('s_positive.mp3', 1.55, 0.95), 0.005, 0.3), T_CR, -6)                          # CALL & RENT arrives
    place(b, fade(load('s_positive.mp3', 5.05, 0.8), 0.005, 0.3), T_END + 0.25, -12)                   # sparkle on the end card
    # music: dark pulse + riser into the glitch, hard stop, then the hopeful synth
    pulse = fade(load('m_pulse_dark.mp3', 0.0, T_GLITCH + 0.05 - SPIN0), 1.4, 0.04); place(m, pulse, SPIN0, -6)
    ris = fade(load('m_riser.mp3', 21.0 - 7.5, 7.5), 0.5, 0.04); place(m, ris, T_GLITCH - 7.5, -2)
    hope = fade(load('m_hopeful.mp3', 33.0, DUR - T_SWIPE), 0.6, 1.4); place(m, hope, T_SWIPE + 0.15, 2)
    return b, m
def lufs(x):
    p = 'final/_l.wav'; wav(p, x)
    out = subprocess.run(['ffmpeg', '-hide_banner', '-i', p, '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr
    os.remove(p); return float([l for l in out.splitlines() if 'I:' in l][-1].split('I:')[1].split('LUFS')[0])
def wav(p, x):
    with wave.open(p, 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(x, -1, 1) * 32767).astype('<i2').tobytes())
def audio(out, target=-17.0, music_lufs=-21.0):
    b, m = mixdown(); m *= db(music_lufs - lufs(m)); X = b + m
    X *= db(target - lufs(X)); X = np.tanh(X * 1.1) / 1.1; X *= db(target - lufs(X))
    pk = np.abs(X).max()
    if pk > 0.89: X *= 0.89 / pk
    print(f'audio {lufs(X):.1f} LUFS, peak {20 * np.log10(np.abs(X).max()):.1f} dB'); wav(out, X)

if __name__ == '__main__':
    os.makedirs('final', exist_ok=True)
    if '--preview' in sys.argv:
        ts = [0.8, 2.4, 3.4, 4.2, 5.6, 9.8, 13.3, 13.7, 14.4, 15.4, 17.6, 21.8]
        s = Image.new('RGB', (6 * 272, 2 * 484), 'white')
        for i, t in enumerate(ts): s.paste(Image.fromarray(np.clip(frame(t), 0, 255).astype('uint8')).resize((270, 480)), ((i % 6) * 272, (i // 6) * 484))
        s.save(SCR + 'notify_prev.jpg', quality=90); print('preview'); sys.exit()
    if '--audio-only' not in sys.argv: render('final/_video.mp4')
    audio('final/_audio.wav')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', 'final/_video.mp4', '-i', 'final/_audio.wav', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k',
                    '-ar', '48000', '-shortest', '-movflags', '+faststart', 'final/CALLRENT-openkm-notify-v6.mp4'], check=True)
    print('final/CALLRENT-openkm-notify-v6.mp4')
