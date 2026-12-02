"""New Year 2027 - approved concept, cinematic pass: golden-hour top-down snowy forest road (Canva, golden.jpg).
2027 is painted ahead of the car and 2026 lies worn behind it; the paint takes the scene's light, so the long tree
shadows and warm sun bands cross the numerals. White logo and type over a soft cinematic grade. 2160x2700.
usage: python3 ny27g.py <brand-kit dir> <out dir>"""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from ny27 import sv, F, D, ar, ink, K, W, H, O, N, AR_BLACK, AR_BOLD, wash
from ny27f import marking
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from scipy.ndimage import gaussian_filter, map_coordinates
import numpy as np
WH = (255, 255, 255)


def paint(cv, rgb, a, cx, cy, worn=0.0, wheel_x=(), seed=1):
    w, h = rgb.size; x0, y0 = round(cx - w/2), round(cy - h/2)
    base = np.asarray(cv.crop((x0, y0, x0 + w, y0 + h)).convert('RGB')).astype(np.float32)
    light = np.dstack([gaussian_filter(base[..., c], 3*K) for c in range(3)])
    ref = np.percentile(light.reshape(-1, 3), 92, axis=0)                 # sunlit asphalt
    lit = np.clip(light/ref, 0.30, 1.15)**0.75*1.06
    lit = lit*np.array([1.0, 0.97, 0.90]) + (1 - lit.mean(-1, keepdims=True))*np.array([-0.02, 0.0, 0.10])  # warm sun, blue shade
    L = base.mean(-1); tex = (L - gaussian_filter(L, 5))/255
    rng = np.random.default_rng(seed); A = np.asarray(a).astype(np.float32)/255
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    jx = gaussian_filter(rng.normal(0, 1, (h, w)), 2)*2.6; jy = gaussian_filter(rng.normal(0, 1, (h, w)), 2)*2.6
    A = map_coordinates(A, [yy + jy, xx + jx], order=1)
    P = np.asarray(rgb).astype(np.float32)/255
    P = np.clip(P*lit + tex[..., None]*0.8, 0, 1)*255
    orange = (np.asarray(rgb)[..., 2] < 140)[..., None]                   # the orange 7 keeps its colour in shade
    P = np.where(orange, np.clip(np.asarray(rgb).astype(np.float32)*np.clip(lit, 0.62, 1.1), 0, 255), P)
    keep = 0.95 - np.clip(-tex*4, 0, 0.3)
    if worn:
        blot = gaussian_filter(rng.random((h, w)), 12); blot = (blot - blot.min())/(blot.max() - blot.min())
        keep = keep*np.clip(1 - worn*(0.3 + 0.9*blot), 0, 1)
        for wx in wheel_x:
            keep *= 1 - 0.85*np.exp(-0.5*((xx - (wx*K - x0))/(16*K))**2)
        keep *= 0.70
    out = np.dstack([P, np.clip(A*keep, 0, 1)*255]).clip(0, 255).astype(np.uint8)
    cv.alpha_composite(Image.fromarray(out, 'RGBA').filter(ImageFilter.GaussianBlur(0.5*K)), (x0, y0))
    return y0/K, (y0 + h)/K


def design():
    cv = Image.open(os.path.join(HERE, 'golden.jpg')).convert('RGBA').resize((W*K, H*K), Image.LANCZOS)
    rx0, rx1 = 362, 707; inner = (rx1 - rx0) - 40; cx = (rx0 + rx1)/2*K
    rgb, a = marking('2027', [(250, 250, 248)]*3 + [(246, 132, 62)], inner*K, stretch=3.0)
    t27, b27 = paint(cv, rgb, a, cx, (300 + 688)/2*K, seed=3)
    rgb, a = marking('2026', [(246, 246, 244)]*4, inner*K, stretch=2.75)
    t26, b26 = paint(cv, rgb, a, cx, (950 + 1215)/2*K, worn=0.5, wheel_x=(566, 612), seed=7)
    # cinematic grade: soft dark top and bottom for the white type
    DK = (8, 16, 28)
    wash(cv, [(lambda y: np.clip(1 - y/330, 0, 1)**1.4*0.78, DK), (lambda y: np.clip((y - 1150)/200, 0, 1)**1.3*0.85, DK)])
    lg = Image.open(sv.LOGO_WHITE).convert('RGBA'); lw = 250; lh = round(lw*lg.height/lg.width)
    cv.alpha_composite(lg.resize((lw*K, lh*K), Image.LANCZOS), (round((W - lw)/2*K), 52*K))
    d = D(cv); f = F(AR_BLACK, 54); t = 'نهنئكم بحلول عام'; u, dn, w = ink(t, f); yb = 52 + lh + 52 + u
    sh, sd = sv.layer(); sv.ar(sd, (W/2, yb + 4), t, f, (0, 0, 0)); cv.alpha_composite(sh.filter(ImageFilter.GaussianBlur(8*K)))
    d = D(cv); ar(d, (W/2, yb), t, f, WH, 'ms')
    for s in (-1, 1):                                                   # thin orange rules either side
        xa = W/2 + s*(w/2 + 24); d.line([(xa, yb - u*0.42), (xa + s*70, yb - u*0.42)], fill=O + (255,), width=3)
    head_bot = yb + dn
    sv.footer(cv, True)
    print('logo 52-', 52 + lh, '| headline', round(yb - u), '-', round(head_bot), '| 2027', round(t27), '-', round(b27), '| 2026', round(t26), '-', round(b26))
    return cv


if __name__ == '__main__':
    out = sys.argv[2]; os.makedirs(out, exist_ok=True)
    design().convert('RGB').save(os.path.join(out, 'ny27-golden.png'), optimize=True)
