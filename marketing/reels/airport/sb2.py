"""Storyboard for airport reel 2 «لوحة الوصول» — bright/daytime, 20 s, 9:16.
Frames: src2/{hall,walk,doors,key,drive}.jpg (one consistent AI traveller, red i20).
The ARRIVALS split-flap board is drawn here and warped onto the blank screen in the hall."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import sb as S                                   # tiles, sheet(), contacts(), text(), fonts
B = S.B; W, H = S.W, S.H; F = S.F
NAVY = B.LOGONAVY; OR = B.ORANGE
MONO = '/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf'
AMBER, RED_, GREEN = S.AMBER, S.RED_, S.GREEN

def img(n): return Image.open(os.path.join(HERE, 'src2', f'{n}.jpg')).convert('RGBA').resize((W, H), Image.LANCZOS)

# ---------------- ARRIVALS board ----------------
COLS = (10, 8)                                    # FROM, STATUS
def board(rows, flip_row=None, seed=0, hi=None):
    """rows: [(from, status, status_colour)]; hi = index of the highlighted (Istanbul / READY) row"""
    rng = np.random.default_rng(seed); TW, TH, G = S.TW_, S.TH_, S.GAPC
    n = sum(COLS); bw = n * TW + (n - 1) * 3 + G + 60; bh = 150 + len(rows) * (TH + 16) + 30
    b = Image.new('RGBA', (bw, bh), (10, 11, 13, 255)); d = ImageDraw.Draw(b)
    d.rectangle((0, 0, bw - 1, bh - 1), outline=(60, 62, 68), width=4)
    d.text((30, 56), '✈ ARRIVALS', font=ImageFont.truetype(MONO, 44), fill=AMBER, anchor='lm')
    d.text((bw - 30, 58), 'الوصول', font=F(B.AR_BLACK, 46), fill=AMBER, anchor='rm', direction='rtl', language='ar')
    hx = [30, 30 + COLS[0] * (TW + 3) + G]
    for lbl, xx in zip(('FROM', 'STATUS'), hx): d.text((xx, 116), lbl, font=ImageFont.truetype(MONO, 24), fill=(150, 150, 150), anchor='lm')
    for r, (city, status, sc) in enumerate(rows):
        y = 142 + r * (TH + 16)
        if r == hi:
            d.rounded_rectangle((14, y - 10, bw - 14, y + TH + 10), radius=10, fill=(40, 30, 14), outline=OR, width=5)
        for ci, (txt, ncol, col) in enumerate(zip((city, status), COLS, (AMBER if r != hi else (255, 255, 255), sc))):
            txt = txt.ljust(ncol)[:ncol]
            for k, ch in enumerate(txt):
                fl = 0.0
                if flip_row == r:
                    ch = chr(int(rng.integers(65, 91))) if rng.random() < 0.8 else ch; fl = float(rng.random()) * 0.9
                b.alpha_composite(S.tile(ch, col, fl), (hx[ci] + k * (TW + 3), y))
    return b

OTHERS = [('LONDON', 'DELAYED', RED_), ('DUBAI', 'DELAYED', RED_), ('PARIS', 'DELAYED', RED_),
          ('BERLIN', 'DELAYED', RED_), ('ROME', 'DELAYED', RED_)]
def rows_with(row, at=2):
    r = list(OTHERS); r.insert(at, row); return r
IST_WAIT = ('ISTANBUL', 'DELAYED', RED_)
IST_LAND = ('ISTANBUL', 'LANDED', GREEN)
READY = ('CALL&RENT', 'READY', GREEN)

def solve_persp(dst, src):
    A = []; bv = []
    for (x, y), (u, v) in zip(dst, src):
        A.append([x, y, 1, 0, 0, 0, -u * x, -u * y]); bv.append(u)
        A.append([0, 0, 0, x, y, 1, -v * x, -v * y]); bv.append(v)
    return np.linalg.solve(np.array(A, float), np.array(bv, float)).tolist()

SCREEN = [(512, 590), (1050, 355), (1052, 778), (515, 872)]       # blank board in src2/hall.jpg (TL,TR,BR,BL)
def on_wall(hall, brd):
    fr = hall.copy(); bw, bh = brd.size
    c = solve_persp(SCREEN, [(0, 0), (bw, 0), (bw, bh), (0, bh)])
    w = brd.transform((W, H), Image.PERSPECTIVE, c, resample=Image.BICUBIC).filter(ImageFilter.GaussianBlur(0.8))
    fr.alpha_composite(w); return fr

def bright_bg(src, veil=110):
    fr = src.copy().filter(ImageFilter.GaussianBlur(14)); fr.alpha_composite(Image.new('RGBA', (W, H), (255, 255, 255, veil))); return fr

def ink(fr, t, cy, size, color=NAVY, font=None):
    """dark text on a bright frame, with a soft white halo for legibility"""
    f = font or F(B.AR_BLACK, size); ov = Image.new('RGBA', fr.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    d.text((W / 2, cy), t, font=f, fill=color + (255,), anchor='mm', direction='rtl', language='ar')
    halo = Image.new('RGBA', fr.size, (255, 255, 255, 0)); halo.putalpha(ov.split()[3].filter(ImageFilter.GaussianBlur(18)).point(lambda v: int(v * 0.9)))
    fr.alpha_composite(halo); fr.alpha_composite(ov)

def board_full(bg, brd, y0=640):
    fr = bright_bg(bg); s = (W - 50) / brd.width; bb = brd.resize((int(brd.width * s), int(brd.height * s)), Image.LANCZOS)
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); sh.alpha_composite(Image.new('RGBA', bb.size, (0, 0, 0, 120)), ((W - bb.width) // 2, y0 + 18))
    fr.alpha_composite(sh.filter(ImageFilter.GaussianBlur(24))); fr.alpha_composite(bb, ((W - bb.width) // 2, y0)); return fr

def tr_flag(h=60):
    G = h; im = Image.new('RGBA', (int(G * 1.5), G), (227, 10, 23, 255)); d = ImageDraw.Draw(im)
    cy = G / 2; ox = .5 * G; r1 = .25 * G; ix = ox + .0625 * G; r2 = .2 * G
    d.ellipse((ox - r1, cy - r1, ox + r1, cy + r1), fill='white'); d.ellipse((ix - r2, cy - r2, ix + r2, cy + r2), fill=(227, 10, 23))
    import math; sx = .5 * G + .0625 * G + .2 * G + G / 3 * .5; sr = .125 * G
    d.polygon([(sx + (sr if k % 2 == 0 else sr * .382) * math.cos(math.pi + k * math.pi / 5), cy + (sr if k % 2 == 0 else sr * .382) * math.sin(math.pi + k * math.pi / 5)) for k in range(10)], fill='white')
    return im

def build(out='storyboard-2b-arrivals-board.jpg'):
    hall, walk, doors, key, drive = (img(n) for n in ('hall', 'walk', 'doors', 'key', 'drive'))
    HOOK = 'رحلات كثيرة… مؤجّلة'
    f1 = board_full(hall, board(rows_with(IST_WAIT), flip_row=2, seed=3, hi=None)); ink(f1, HOOK, 360, 80)
    f2 = board_full(hall, board(rows_with(IST_LAND), hi=2)); ink(f2, HOOK, 360, 80)
    fl = tr_flag(70); f2.alpha_composite(fl, (W - fl.width - 60, 1360))
    ink(f2, 'إسطنبول… وصلت', 1470, 62, OR)
    f3 = on_wall(hall, board(rows_with(IST_LAND), hi=2))
    f4 = board_full(hall, board(rows_with(READY), hi=2)); ink(f4, 'إلا رحلتك معنا…', 330, 82); ink(f4, 'تبدأ الآن', 450, 104, OR)
    end = bright_bg(drive, 150)
    ink(end, 'المطار؟ الفندق؟ باب بيتك؟', 470, 62)
    ink(end, 'سيارتك جاهزة…', 590, 64, OR); ink(end, 'على الوقت تماماً', 690, 64, OR)
    lg = Image.open(B.LOGO_NAVY).convert('RGBA'); w = 600; lg = lg.resize((w, int(w * lg.height / lg.width)), Image.LANCZOS); end.alpha_composite(lg, ((W - w) // 2, 880))
    S.contacts(end, 880 + lg.height + 110, NAVY)
    ink(end, 'خدمة الاستلام والتسليم برسوم إضافية · وفق الشروط والأحكام', 1800, 28, (90, 100, 115), F('NotoKufiArabic-Regular.ttf', 28))
    fr = [(f1, '0:00 – 0:02', 'الهوك: لوحة الوصول', 'كل الرحلات DELAYED بالأحمر', 'صوت: طقطقة الحروف + صدى الصالة'),
          (f2, '0:02 – 0:04', 'ISTANBUL · LANDED', 'السطر يتلوّن ويُحاط بالبرتقالي + علم تركيا', 'صوت: توقّف الحروف + «دينغ» الوصول'),
          (f3, '0:04 – 0:06', 'المسافر أمام اللوحة', 'من الخلف · علم تركيا في الصالة', 'صوت: إعلان مطار خافت'),
          (f4, '0:06 – 0:08', 'ينقلب: CALL & RENT · READY', '«إلا رحلتك معنا… تبدأ الآن»', 'صوت: تكتكة سريعة + نغمة'),
          (walk, '0:08 – 0:10.5', 'نفس المسافر يمشي بثقة', 'وجهه ظاهر · نفس اللبس والشنطة', 'صوت: عجلات الحقيبة وخطوات'),
          (doors, '0:10.5 – 0:12.5', 'الأبواب تنفتح', 'الـ i20 الحمراء تنتظر بالخارج', 'صوت: انزلاق الباب الآلي'),
          (key, '0:12.5 – 0:15', 'تسليم المفتاح', 'نفس المسافر · موظّفنا من الخلف', 'صوت: رنّة المفتاح + صفّارة الفتح'),
          (drive, '0:15 – 0:16.5', 'الانطلاق من المطار', 'برج المراقبة وعلم تركيا', 'صوت: المحرك + ذروة الموسيقى'),
          (end, '0:16.5 – 0:20', 'الخاتمة', 'العبارة + الشعار + التواصل', 'صوت: نغمة ختام ناعمة')]
    S.sheet(fr, 'ستوري بورد · استلام وتسليم في المطار · «لوحة الوصول»',
            'ريل 20 ثانية · نهاري فاتح · هونداي i20 حمراء · نفس المسافر بكل اللقطات · اللوحة تُصمَّم بالمونتاج',
            os.path.join(HERE, out), cols=5)
    for i, (im, *_) in enumerate(fr, 1): im.convert('RGB').save(os.path.join(HERE, 'src2', f'frame{i}.jpg'), quality=90)
    return out

if __name__ == '__main__':
    print(build())
