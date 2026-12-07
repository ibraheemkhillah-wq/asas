"""CALL & RENT urgent rain / flood alert — status / story version (1080x1920) of the post flood_alert.py
(branch claude/upbeat-heisenberg-9scc37, marketing/posts/out/flood-alert.png). Same design and wording, laid out for 9:16.
usage: python3 flood_alert_story.py [flood|snow] [story|post]   (post = 1080x1350 feed post)"""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'brand-kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import brand as B
W, H = 1080, 1920; M = 64; R_ = W - M
ALERT, ALERT_HI, BLOOD, DEEP = (214, 40, 40), (255, 72, 60), (38, 6, 10), (8, 24, 41)
Wh, SOFT = (255, 255, 255), B.SOFT
F = B.F; AR = dict(direction='rtl', language='ar')
def w_ar(t, f): return B.w_ar(t, f)

def warn_triangle(d, cx, cy, s, fill, mark):
    d.polygon([(cx, cy - s * 0.52), (cx - s * 0.58, cy + s * 0.46), (cx + s * 0.58, cy + s * 0.46)], fill=fill)
    d.rounded_rectangle((cx - s * 0.06, cy - s * 0.20, cx + s * 0.06, cy + s * 0.17), radius=3, fill=mark)
    d.ellipse((cx - s * 0.07, cy + s * 0.24, cx + s * 0.07, cy + s * 0.38), fill=mark)
def icon_no_entry(d, cx, cy, s, col):
    r = s / 2; d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=col + (255,))
    d.rounded_rectangle((cx - r * 0.62, cy - r * 0.16, cx + r * 0.62, cy + r * 0.16), radius=4, fill=Wh + (255,))
def icon_waves(d, cx, cy, s, col):
    r = s / 2; d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=col + (255,))
    for k in (-1, 0, 1):
        y = cy + k * s * 0.19; xs = np.linspace(-r * 0.58, r * 0.58, 40)
        d.line([(cx + x, y + s * 0.045 * np.sin(x / (r * 0.58) * 2 * np.pi)) for x in xs], fill=Wh + (255,), width=max(3, round(s * 0.065)), joint='curve')

def icon_snow(d, cx, cy, s, col):
    r = s / 2; d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=col + (255,))
    import math
    for k in range(3):
        a = k * math.pi / 3; dx, dy = math.cos(a) * r * 0.6, math.sin(a) * r * 0.6
        d.line([(cx - dx, cy - dy), (cx + dx, cy + dy)], fill=Wh + (255,), width=max(3, round(s * 0.07)))
VARIANTS = {
  'flood': ('flood-scene.jpg', [[('نرجو منكم أخذ الحيطة والحذر جراء', Wh)], [('الأمطار الغزيرة والسيول', ALERT_HI)], [('وإغلاقات بعض الشوارع.', Wh)]],
            [(icon_no_entry, 'تجنّبوا جميع الطرق المغلقة'), (icon_waves, 'لا تدخلوا مناطق تجمّع المياه مهما كانت')]),
  'snow': ('snow-scene.jpg', [[('نرجو منكم أخذ الحيطة والحذر جراء', Wh)], [('الثلوج وتجمّد الطرق والانزلاق', ALERT_HI)]],
           [(icon_no_entry, 'تجنّبوا جميع الطرق المغلقة'), (icon_snow, 'خفّفوا السرعة وزيدوا مسافة الأمان')]),
}
MSG, RULES, SCENE = None, None, None
def main(out):
    # background: the photo fills the top, the rest falls into red-black
    ph = Image.open(os.path.join(HERE, SCENE)).convert('RGBA')
    s = 1180 / ph.width; ph = ph.resize((1180, round(ph.height * s)), Image.LANCZOS)
    cv = Image.new('RGBA', (W, H), BLOOD + (255,))
    cv.alpha_composite(ph.crop((50, 0, 50 + W, ph.height)), (0, 0))
    ys = np.arange(H, dtype=np.float32)
    for a, tone in ((np.clip(1 - ys / 330, 0, 1) ** 1.3 * 0.7, DEEP), (np.clip((ys - 700) / 330, 0, 1) ** 1.1 * 0.96, BLOOD)):
        lay = Image.new('RGBA', (W, H), tone + (0,)); lay.putalpha(Image.fromarray((np.repeat(a[:, None], W, 1) * 255).astype(np.uint8))); cv.alpha_composite(lay)
    cv.alpha_composite(Image.new('RGBA', (W, H), ALERT + (34,)))
    d = ImageDraw.Draw(cv)
    lg = Image.open(B.LOGO_WHITE).convert('RGBA'); LW = 300
    cv.alpha_composite(lg.resize((LW, round(LW * lg.height / lg.width)), Image.LANCZOS), (M - 6, 120))
    # «عاجل» hazard banner
    by, bh = 860, 128
    glow = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(glow).rectangle((M - 10, by - 10, R_ + 10, by + bh + 10), fill=ALERT_HI + (200,))
    cv.alpha_composite(glow.filter(ImageFilter.GaussianBlur(34)))
    stripe = Image.new('RGBA', (W, H), (0, 0, 0, 0)); sd = ImageDraw.Draw(stripe)
    for x in range(M - bh, R_ + bh, 46): sd.polygon([(x, by + bh), (x + 23, by + bh), (x + 23 + bh, by), (x + bh, by)], fill=(20, 20, 24, 255))
    tape = Image.new('L', (W, H), 0); td = ImageDraw.Draw(tape); td.rectangle((M, by, M + 140, by + bh), fill=255); td.rectangle((R_ - 140, by, R_, by + bh), fill=255)
    base = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(base).rectangle((M, by, R_, by + bh), fill=ALERT + (255,))
    so = Image.new('RGBA', (W, H), (0, 0, 0, 0)); so.paste(stripe, (0, 0), tape); cv.alpha_composite(base); cv.alpha_composite(so)
    d = ImageDraw.Draw(cv)
    fa = F(B.AR_BLACK, 92); label = 'عاجل'; lw = w_ar(label, fa); gap, ts = 30, 78; total = lw + 2 * (ts + gap); cx0 = W / 2 - total / 2
    warn_triangle(d, cx0 + ts / 2, by + bh / 2 + 2, ts, Wh + (255,), ALERT + (255,))
    d.text((W / 2, by + bh / 2 + 7), label, font=fa, fill=Wh + (255,), anchor='mm', **AR)
    warn_triangle(d, cx0 + total - ts / 2, by + bh / 2 + 2, ts, Wh + (255,), ALERT + (255,))
    # headline
    fh1, fh2 = F(B.AR_BLACK, 64), F(B.AR_BLACK, 84); t1, t2 = 'عملاءنا الكرام..', 'لسلامتكم'
    d.text((R_, 1100), t1, font=fh1, fill=Wh + (255,), anchor='rs', **AR)
    d.text((R_ - w_ar(t1, fh1) - 20, 1100), t2, font=fh2, fill=ALERT_HI + (255,), anchor='rs', **AR)
    # message (3 lines, key phrase in red)
    fb = F(B.CT_FONT, 40); y = 1140; lh = 64
    msg = MSG
    d.rectangle((R_ - 8, y, R_, y + len(msg) * lh + 16), fill=ALERT_HI + (255,))
    for i, ln in enumerate(msg):
        x = R_ - 32
        for t, c in ln: d.text((x, y + 50 + i * lh), t, font=fb, fill=c + (255,), anchor='rs', **AR); x -= w_ar(t, fb) + 12
    # two do-not rules
    y = 1140 + len(msg) * lh + 44; rh, gp = 112, 16
    rules = RULES
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    for i in range(2): ld.rectangle((M, y + i * (rh + gp), R_, y + i * (rh + gp) + rh), fill=BLOOD + (232,), outline=ALERT + (255,), width=2)
    cv.alpha_composite(lay); d = ImageDraw.Draw(cv)
    for i, (ic, txt) in enumerate(rules):
        ry = y + i * (rh + gp); ic(d, R_ - 70, ry + rh / 2, 66, ALERT)
        size = 42
        while w_ar(txt, F(B.AR_BLACK, size)) > R_ - M - 160: size -= 2
        d.text((R_ - 124, ry + rh / 2 + 7), txt, font=F(B.AR_BLACK, size), fill=Wh + (255,), anchor='rm', **AR)
    # help line + contacts
    y = y + 2 * (rh + gp) + 24
    d.text((W / 2, y + 30), 'للمساعدة أو الاستفسار تواصلوا معنا', font=F(B.AR_BOLD, 34), fill=SOFT + (255,), anchor='ms', **AR)
    B.draw_contacts(d, cv, y + 96, F(B.CT_FONT, 44), B.load_icons(48), 72, 48)
    # red frame
    d.rectangle((0, 0, W - 1, H - 1), outline=ALERT + (255,), width=14)
    d.rectangle((22, 22, W - 23, H - 23), outline=ALERT_HI + (140,), width=2)
    cv.convert('RGB').save(out, quality=95); print(out)

def main_post(out):
    """Square-ish feed post (1080x1350), same layout as the original flood_alert.py post."""
    W, H = 1080, 1350
    ph = Image.open(os.path.join(HERE, SCENE)).convert('RGBA')
    sc = max(W / ph.width, H / ph.height); ph = ph.resize((round(ph.width * sc), round(ph.height * sc)), Image.LANCZOS)
    cv = ph.crop(((ph.width - W) // 2, (ph.height - H) // 2, (ph.width - W) // 2 + W, (ph.height - H) // 2 + H))
    ys = np.arange(H, dtype=np.float32)
    for a, tone in ((np.clip(1 - ys / 260, 0, 1) ** 1.3 * 0.65, DEEP), (np.clip((ys - 560) / 280, 0, 1) ** 1.1 * 0.95, BLOOD)):
        lay = Image.new('RGBA', (W, H), tone + (0,)); lay.putalpha(Image.fromarray((np.repeat(a[:, None], W, 1) * 255).astype(np.uint8))); cv.alpha_composite(lay)
    cv.alpha_composite(Image.new('RGBA', (W, H), ALERT + (34,)))
    lg = Image.open(B.LOGO_WHITE).convert('RGBA'); LW = 270
    cv.alpha_composite(lg.resize((LW, round(LW * lg.height / lg.width)), Image.LANCZOS), (M - 6, 46))
    by, bh = 626, 112
    glow = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(glow).rectangle((M - 10, by - 10, R_ + 10, by + bh + 10), fill=ALERT_HI + (200,))
    cv.alpha_composite(glow.filter(ImageFilter.GaussianBlur(34)))
    stripe = Image.new('RGBA', (W, H), (0, 0, 0, 0)); sd = ImageDraw.Draw(stripe)
    for x in range(M - bh, R_ + bh, 44): sd.polygon([(x, by + bh), (x + 22, by + bh), (x + 22 + bh, by), (x + bh, by)], fill=(20, 20, 24, 255))
    tape = Image.new('L', (W, H), 0); td = ImageDraw.Draw(tape); td.rectangle((M, by, M + 130, by + bh), fill=255); td.rectangle((R_ - 130, by, R_, by + bh), fill=255)
    base = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(base).rectangle((M, by, R_, by + bh), fill=ALERT + (255,))
    so = Image.new('RGBA', (W, H), (0, 0, 0, 0)); so.paste(stripe, (0, 0), tape); cv.alpha_composite(base); cv.alpha_composite(so)
    d = ImageDraw.Draw(cv)
    fa = F(B.AR_BLACK, 82); label = 'عاجل'; lw = w_ar(label, fa); gap, ts = 28, 70; total = lw + 2 * (ts + gap); cx0 = W / 2 - total / 2
    warn_triangle(d, cx0 + ts / 2, by + bh / 2 + 2, ts, Wh + (255,), ALERT + (255,))
    d.text((W / 2, by + bh / 2 + 6), label, font=fa, fill=Wh + (255,), anchor='mm', **AR)
    warn_triangle(d, cx0 + total - ts / 2, by + bh / 2 + 2, ts, Wh + (255,), ALERT + (255,))
    fh1, fh2 = F(B.AR_BLACK, 58), F(B.AR_BLACK, 74); t1, t2 = 'عملاءنا الكرام..', 'لسلامتكم'
    d.text((R_, 826), t1, font=fh1, fill=Wh + (255,), anchor='rs', **AR)
    d.text((R_ - w_ar(t1, fh1) - 18, 826), t2, font=fh2, fill=ALERT_HI + (255,), anchor='rs', **AR)
    fb = F(B.CT_FONT, 36); y = 856; lh = 56
    d.rectangle((R_ - 8, y, R_, y + len(MSG) * lh + 14), fill=ALERT_HI + (255,))
    for i, ln in enumerate(MSG):
        x = R_ - 30
        for t, c in ln: d.text((x, y + 44 + i * lh), t, font=fb, fill=c + (255,), anchor='rs', **AR); x -= w_ar(t, fb) + 12
    y = 856 + len(MSG) * lh + 34; rh, gp = 92, 12
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    for i in range(2): ld.rectangle((M, y + i * (rh + gp), R_, y + i * (rh + gp) + rh), fill=BLOOD + (232,), outline=ALERT + (255,), width=2)
    cv.alpha_composite(lay); d = ImageDraw.Draw(cv)
    for i, (ic, txt) in enumerate(RULES):
        ry = y + i * (rh + gp); ic(d, R_ - 64, ry + rh / 2, 58, ALERT)
        size = 38
        while w_ar(txt, F(B.AR_BLACK, size)) > R_ - M - 150: size -= 2
        d.text((R_ - 112, ry + rh / 2 + 6), txt, font=F(B.AR_BLACK, size), fill=Wh + (255,), anchor='rm', **AR)
    y = y + 2 * (rh + gp) + 18
    d.text((R_, y + 26), 'للمساعدة أو الاستفسار تواصلوا معنا', font=F(B.AR_BOLD, 29), fill=SOFT + (255,), anchor='rs', **AR)
    ic = B.load_icons(34); fy = 1292; x = M
    for k in ('ig', 'fb'): cv.alpha_composite(ic[k], (x, fy - 17)); x += 44
    d.text((x + 6, fy + 2), 'callrenttr', font=F(B.CT_FONT, 29), fill=Wh + (255,), anchor='lm', direction='ltr', language='en')
    d.text((R_, fy + 2), '+90 555 034 22 00', font=F(B.CT_FONT, 34), fill=Wh + (255,), anchor='rm', direction='ltr', language='en')
    d.rectangle((0, 0, W - 1, H - 1), outline=ALERT + (255,), width=14)
    d.rectangle((22, 22, W - 23, H - 23), outline=ALERT_HI + (140,), width=2)
    cv.convert('RGB').save(out, quality=95); print(out)

if __name__ == '__main__':
    os.makedirs(os.path.join(HERE, 'out'), exist_ok=True)
    v = sys.argv[1] if len(sys.argv) > 1 else 'flood'          # flood | snow
    SCENE, MSG, RULES = VARIANTS[v]
    if len(sys.argv) > 2 and sys.argv[2] == 'post': main_post(os.path.join(HERE, 'out', f'{v}-alert-post.png'))
    else: main(os.path.join(HERE, 'out', f'{v}-alert-story.png'))
