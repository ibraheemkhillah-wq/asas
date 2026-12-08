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
BASE = S
if os.environ.get('STORY_BASE'): S.convert('RGB').save(os.environ['STORY_BASE'])

# ---------- three bottom designs for the dates, terms and contacts ----------
from PIL import ImageDraw
B, WH, NAVY, OR = Fm.B, Fm.WH, Fm.NAVY, Fm.OR
F = lambda f, s: B.F(f, s)
MED = 'NotoKufiArabic-Medium.ttf'

def text_plain(t, size, col, font=B.AR_BLACK):
    """Text with no outline (for text sitting on a solid panel)."""
    f = Fm.F(font, size); d = ImageDraw.Draw(Image.new('L', (4, 4)))
    bb = d.textbbox((0, 0), t, font=f, anchor='mm', **Fm.AR); w, h = bb[2] - bb[0] + 20, bb[3] - bb[1] + 30
    L = Image.new('RGBA', (w, h), (0, 0, 0, 0)); ImageDraw.Draw(L).text((w / 2, h / 2), t, font=f, fill=col + (255,), anchor='mm', **Fm.AR)
    return L

def contacts_plain(size, col=WH, recolor=None):
    icons = B.load_icons(size + 4)
    if recolor:                                        # the white WhatsApp/phone icons get a flat colour on a white panel
        for k in ('ig', 'wa', 'ph'):
            flat = Image.new('RGBA', icons[k].size, recolor + (255,)); flat.putalpha(icons[k].split()[3]); icons[k] = flat
        a = np.asarray(icons['fb']).copy(); dark = (a[..., :3].mean(-1) < 128) & (a[..., 3] > 0)   # white disc + dark f
        a[..., :3] = recolor; a[dark, :3] = 255; icons['fb'] = Image.fromarray(a)               # -> navy disc + white f
    lay = Image.new('RGBA', (W, 260), (0, 0, 0, 0))
    B.draw_contacts(ImageDraw.Draw(lay), lay, 60, F(B.CT_FONT, size), icons, int(size * 1.75), size + 4, fill=col + (255,))
    return lay.crop(lay.getbbox())

def fit_plain(t, size, col, maxw, font=B.AR_BLACK):
    while True:
        L = text_plain(t, size, col, font)
        if L.width - 20 <= maxw or size <= 20: return L
        size -= 1

def rounded(S, box, r, fill, outline=None, width=0):
    L = Image.new('RGBA', S.size, (0, 0, 0, 0)); ImageDraw.Draw(L).rounded_rectangle(box, r, fill=fill, outline=outline, width=width); S.alpha_composite(L)

def design_A(S):
    """Navy card: offer dates + terms on the left, contacts on the right, orange accent on top."""
    x0, y0, x1, y1 = 44, 1420, 1036, 1752
    sh = Image.new('RGBA', S.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((x0, y0 + 16, x1, y1 + 16), 42, fill=(8, 22, 40, 130))
    S.alpha_composite(sh.filter(ImageFilter.GaussianBlur(18)))
    rounded(S, (x0, y0, x1, y1), 42, (16, 42, 74, 236), outline=(255, 255, 255, 70), width=2)
    rounded(S, (x0 + 70, y0 - 4, x1 - 70, y0 + 6), 5, OR + (255,))
    ImageDraw.Draw(S).line((548, y0 + 60, 548, y1 - 60), fill=(255, 255, 255, 90), width=2)
    cy = (y0 + y1) / 2; lx = (x0 + 548) / 2
    Fm.put(S, text_plain('مدة العرض', 30, OR), lx, cy - 82)
    Fm.put(S, fit_plain('من 1 يناير حتى 1 فبراير 2027', 34, WH, 440), lx, cy - 22)
    Fm.put(S, fit_plain('الأسعار وفق الشروط والأحكام', 28, (190, 205, 225), 440, MED), lx, cy + 60)
    Fm.put(S, contacts_plain(40), (548 + x1) / 2, cy)
    return S

def design_B(S):
    """Like the reel's end card, centred: navy date pill, our logo, contacts, terms."""
    Fm.put(S, Fm.chip('من 1 يناير حتى 1 فبراير 2027', 40, NAVY, WH), W / 2, 1420)
    Fm.put(S, post.styled(B.load_logo(400), 4), W / 2, 1548)
    Fm.put(S, post.contacts(40), W / 2, 1680)
    Fm.put(S, Fm.outline_text('الأسعار وفق الشروط والأحكام', 30, WH, 4, MED), W / 2, 1782)
    return S

def design_C(S):
    """White snow panel along the bottom with a soft curved top and an orange line: orange date pill, contacts, terms."""
    top = 1440
    pts = [(x, top + 24 * np.cos((x / W) * 2 * np.pi) ** 2 - 12) for x in range(0, W + 1, 8)]
    sh = Image.new('RGBA', S.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).polygon([(x, y - 8) for x, y in pts] + [(W, H), (0, H)], fill=(10, 30, 60, 90))
    S.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14)))
    L = Image.new('RGBA', S.size, (0, 0, 0, 0)); ImageDraw.Draw(L).polygon(pts + [(W, H), (0, H)], fill=(247, 250, 255, 240)); S.alpha_composite(L)
    ImageDraw.Draw(S).line(pts, fill=OR + (255,), width=6)
    Fm.put(S, Fm.chip('من 1 يناير حتى 1 فبراير 2027', 40, OR, WH), W / 2, top + 95)
    Fm.put(S, contacts_plain(42, NAVY, NAVY), W / 2, top + 235)
    Fm.put(S, text_plain('الأسعار وفق الشروط والأحكام', 30, (90, 110, 135), MED), W / 2, top + 345)
    return S

def design_ice(S, slab=True):
    """Design B on an ice slab: the bottom of src/story-ice-slab.png (Canva MAHdLNwqBdY, a blank frosted ice block on
    the snow) blended in under the photo, then date pill, logo, contacts and terms written on the slab's face."""
    if slab: S = add_slab(S)
    return slab_texts(S)

# the ice piece: (image, blend start y, blend length, centre x of its face, y of logo|contacts row, y of the bottom line)
SLAB = dict(rock=('src/story-ice-rock.png', 1322, 48, 548, 1562, 1682),     # soft free-form ice rock (Canva MAHdLH45sVQ)
            block=('src/story-ice-slab.png', 1330, 90, 538, 1580, 1718))    # first version: rectangular block (MAHdLNwqBdY)
KIND = os.environ.get('SLAB', 'rock')

def add_slab(S):
    src, y0, fe = SLAB[KIND][:3]
    G = Image.open(src).convert('RGBA').resize((W, H))
    a = np.zeros((H, W), np.uint8); a[y0 + fe:] = 255; a[y0:y0 + fe] = (255 * np.linspace(0, 1, fe) ** 1.2)[:, None].astype(np.uint8)
    G.putalpha(Image.fromarray(a)); S.alpha_composite(G); return S

def slab_texts(S):
    CX, RY, LY = SLAB[KIND][3:]; G = 34                                                  # face centre, rows; gap each side of CX
    def put_side(L, cy, side):
        """Place L so its visible ink starts G px right of CX (side=+1) or ends G px left of CX (side=-1)."""
        bb = L.getbbox(); top = int(cy - (bb[1] + bb[3]) / 2)
        x = CX + G - bb[0] if side > 0 else CX - G - bb[2]
        S.alpha_composite(L, (int(x), top))
    put_side(post.styled(B.load_logo(320), 4), RY, +1)                                  # right: logo
    if KIND == 'rock':                                                                    # smaller, closer to the divider,
        G0 = G; G = 24; put_side(post.contacts(28), RY + 2, -1); G = G0                   #   clear of the rock's left edge
    else:
        put_side(post.contacts(34), RY + 2, -1)                                           # left: contacts
    ImageDraw.Draw(S).line((CX, RY - 55, CX, RY + 55), fill=(29, 69, 99, 150), width=3)         # divider exactly on the centre
    L = Fm.outline_text('من 1 يناير حتى 1 فبراير 2027   •   الأسعار وفق الشروط والأحكام', 26, WH, 4, MED)
    bb = L.getbbox(); S.alpha_composite(L, (int(CX - (bb[0] + bb[2]) / 2), int(LY - (bb[1] + bb[3]) / 2)))   # one line, ink centred on CX
    return S

if os.environ.get('ICE_ONLY'):
    out = 'final/story-2027-ice.png' if KIND == 'block' else 'final/story-2027-icerock.png'
    design_ice(BASE.copy()).convert('RGB').save(out); print(out)
    if KIND == 'block': design_ice(BASE.copy(), slab=False).convert('RGB').save('final/story-2027-noslab.png')
    raise SystemExit

outs = []
for k, fn in (('A', design_A), ('B', design_B), ('C', design_C)):
    im = fn(BASE.copy()).convert('RGB'); im.save(f'final/story-2027-{k}.png'); outs.append(im); print(f'final/story-2027-{k}.png')
sheet = Image.new('RGB', (3 * 540 + 80, 960 + 90), (18, 22, 30)); d = ImageDraw.Draw(sheet)
for i, (k, im) in enumerate(zip('ABC', outs)):
    sheet.paste(im.resize((540, 960), Image.LANCZOS), (20 + i * 560, 20))
    d.text((20 + i * 560 + 270, 1015), k, font=F(B.AR_BLACK, 44), fill=(255, 255, 255), anchor='mm')
sheet.save('story-options.jpg', quality=90); print('story-options.jpg')
