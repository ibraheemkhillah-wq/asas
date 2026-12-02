"""Story (2160x3840) of the approved New Year 2027 drift post: the clean scene (no type) extended with its own snow
above and below, then logo, greeting and contacts placed in story-safe positions with the same navy + orange glow.
usage: python3 ny27_story.py <brand-kit dir> <out dir>"""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import ny27h
from ny27 import sv, F, ink, K, N, AR_BLACK
from services_nov import CT_FONT
from PIL import Image, ImageDraw, ImageFilter
from scipy.ndimage import gaussian_filter
import numpy as np
SW, SH = 1080, 1920; OY = 450                                     # scene offset in the story (units)

ny27h.CLEAN = True; ny27h.GLOW = (255, 118, 28); ny27h.STYLE = 'navy'
scene = ny27h.design().convert('RGB')
# extend the snow from snow-only rows: a left-right flipped copy of the scene's top/bottom snow, blended near each
# seam into a mirror of the rows touching the seam, so the join is continuous and no copy of 2027 or the car appears
S = np.asarray(scene).astype(np.float32); Hs = S.shape[0]; y0 = OY*K; FB = 100*K
arr = np.zeros((SH*K, SW*K, 3), np.float32); arr[y0:y0 + Hs] = S
A = S[:y0][:, ::-1]                                                  # scene rows 0..OY are plain snow
B = S[:FB][::-1]                                                     # mirror of the rows at the seam
arr[:y0] = A
w = (np.arange(FB)/FB)[:, None, None]
arr[y0 - FB:y0] = A[y0 - FB:]*(1 - w) + B*w
rest = SH*K - y0 - Hs
A2 = S[Hs - rest:][::-1] if rest <= 130*K else np.resize(S[Hs - 100*K:][:, ::-1], (rest, SW*K, 3))
B2 = S[Hs - FB:][::-1]
arr[y0 + Hs:] = A2[:rest]
w = (1 - np.arange(min(FB, rest))/FB)[:, None, None]
arr[y0 + Hs:y0 + Hs + len(w)] = A2[:len(w)]*(1 - w) + B2[:len(w)]*w
cv = Image.fromarray(arr.clip(0, 255).astype(np.uint8)).convert('RGBA')


def glow(mask, halo, k2=0.42, k3=0.2):
    global cv
    M = np.asarray(mask).astype(np.float32)/255
    h2 = gaussian_filter(M, 9*K); h3 = gaussian_filter(M, 26*K); h2 /= h2.max(); h3 /= h3.max()
    img = np.asarray(cv.convert('RGB')).astype(np.float32); a = np.clip(k2*h2 + k3*h3, 0, 1)[..., None]
    img = img*(1 - a) + np.array(halo, np.float32)*a; cv = Image.fromarray(img.clip(0, 255).astype(np.uint8)).convert('RGBA')

HALO = (255, 150, 70)
# logo
lg = Image.open(sv.LOGO_NAVY).convert('RGBA'); LW = 420; LH = round(LW*lg.height/lg.width); lg = lg.resize((LW*K, LH*K), Image.LANCZOS)
lx, ly = (SW - LW)//2, 300; m = Image.new('L', cv.size, 0); m.paste(lg.split()[3], (lx*K, ly*K)); glow(m, HALO, 0.40, 0.20)
cv.alpha_composite(lg, (lx*K, ly*K))
# greeting
f = F(AR_BLACK, 60); t = 'نهنئكم بحلول عام'; u, dn, w = ink(t, f); yb = 640 + u
m = Image.new('L', cv.size, 0); ImageDraw.Draw(m).text((SW/2*K, yb*K), t, font=f.real, fill=255, anchor='ms', direction='rtl', language='ar'); glow(m, HALO, 0.45, 0.22)
ImageDraw.Draw(cv).text((SW/2*K, yb*K), t, font=f.real, fill=N + (255,), anchor='ms', direction='rtl', language='ar')
# contacts at the bottom (navy, light theme)
ic = sv.load_icons(40*K)
for k_, im in ic.items():
    a = np.array(im).astype(np.float32); L = a[..., :3].mean(2, keepdims=True)/255
    a[..., :3] = np.array(N, np.float32)*L + 255*(1 - L); ic[k_] = Image.fromarray(a.astype(np.uint8), 'RGBA')
d = ImageDraw.Draw(cv); fc = F(CT_FONT, 34).real; y = 1772; x = 90
for k_ in ('ig', 'fb'):
    cv.alpha_composite(ic[k_], (x*K, (y - 20)*K)); x += 52
d.text(((x + 8)*K, (y + 2)*K), 'callrenttr', font=fc, fill=N + (255,), anchor='lm')
t2 = '+90 555 034 22 00'; d.text(((SW - 90)*K, (y + 2)*K), t2, font=fc, fill=N + (255,), anchor='rm')
tw = d.textlength(t2, font=fc)/K; x = SW - 90 - tw - 22 - 40
for k_ in ('ph', 'wa'):
    cv.alpha_composite(ic[k_], (round(x*K), (y - 20)*K)); x -= 52
print('logo', ly, '-', ly + LH, '| greeting', 640, '-', round(yb + dn), '| 2027', 530 + OY, '-', 820 + OY, '| car to', 1218 + OY, '| contacts', y)
out = sys.argv[2]; os.makedirs(out, exist_ok=True)
cv.convert('RGB').save(os.path.join(out, 'ny27-story.png'), optimize=True)
