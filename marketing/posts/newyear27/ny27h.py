"""New Year 2027 - «drift»: bright top-down snowfield (Canva, drift.jpg); the car's drift tracks write 2027 in the snow.
Tracks are rendered as a height field (two tyre grooves with tread, pushed-up berms) and lit by the photo's sun
(upper left), so they sit in the snow. Light theme. 2160x2700.  usage: python3 ny27h.py <brand-kit dir> <out dir>"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from ny27 import sv, F, D, ar, ink, footer, K, W, H, O, N, AR_BLACK, AR_BOLD, logo, wash
from PIL import Image, ImageDraw, ImageFilter
from scipy.ndimage import gaussian_filter
from scipy.interpolate import splprep, splev
import numpy as np

SEP, TW = 22, 15            # half distance between the two wheels, tyre width (units)


def smooth(pts, n=500, s=0.0):
    P = np.array(pts, float); tck, _ = splprep([P[:, 0], P[:, 1]], s=s or len(P)*1.5, k=3)
    return np.array(splev(np.linspace(0, 1, n), tck)).T


def digit(ch, x0, y0, w, h):
    if ch == '2':
        loc = [(0.06, 0.26), (0.22, 0.04), (0.55, -0.01), (0.88, 0.14), (0.90, 0.38), (0.60, 0.66), (0.26, 0.88), (0.08, 0.99), (0.45, 1.0), (1.0, 1.0)]
    elif ch == '0':
        t = np.linspace(0, 2*math.pi, 40); loc = [(0.5 + 0.47*math.sin(a), 0.5 - 0.5*math.cos(a)) for a in t]
    elif ch == '7':
        loc = [(0.0, 0.0), (0.5, 0.0), (0.98, 0.0), (0.72, 0.45), (0.46, 1.0)]
    return [(x0 + u*w, y0 + v*h) for u, v in loc]


def tracks(cv, paths):
    S = K; Wp, Hp = W*S, H*S
    m = Image.new('L', (Wp, Hp), 0); md = ImageDraw.Draw(m); tr = Image.new('L', (Wp, Hp), 0); td = ImageDraw.Draw(tr)
    for P, depth in paths:
        d = np.gradient(P, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True) + 1e-9; nrm = np.stack([-d[:, 1], d[:, 0]], 1)
        rng = np.random.default_rng(len(P))
        wob = gaussian_filter(rng.normal(0, 1, len(P)), 12)*10
        for sgn, off, dep in ((-1, 0, 1.0), (1, 0, 1.0), (-1, 7, 0.45), (1, 7, 0.45)):   # rear pair + the front pair sliding wide
            Q = (P + (sgn*(SEP + off) + wob[:, None]*0.4)*nrm)*S
            md.line([tuple(q) for q in Q], fill=int(255*depth*dep), width=round(TW*S*(1 if dep == 1.0 else 0.8)), joint='curve')
            acc = 0                                                  # tread: short bars across the tyre every 5 units
            for i in range(1, len(Q)):
                acc += np.linalg.norm(Q[i] - Q[i - 1])/S
                if acc >= 5 and dep == 1.0:
                    acc = 0; c = Q[i]; nn = nrm[i]*TW*0.5*S
                    td.line([tuple(c - nn), tuple(c + nn)], fill=int(255*depth), width=round(1.8*S))
    G = gaussian_filter(np.asarray(m).astype(np.float32)/255, 1.8*S)
    T = gaussian_filter(np.asarray(tr).astype(np.float32)/255, 0.5*S)
    berm = np.clip(gaussian_filter(G, 7*S)*2.0 - G, 0, 1)
    grain = gaussian_filter(np.random.default_rng(9).normal(0, 1, G.shape), 1.5*S)*0.06*np.clip(G + berm, 0, 1)
    Hh = 0.22*berm - G*(0.85 + 0.12*T) + grain
    gy, gx = np.gradient(gaussian_filter(Hh, 1.6*S))
    shade = 1 + 6.0*(gx + gy)*0.7                                    # sun from the upper left
    img = np.asarray(cv.convert('RGB')).astype(np.float32)
    lum = img.mean(-1); onsnow = np.clip((lum - 120)/60, 0, 1)        # never paint over the car
    tint = np.array([0.74, 0.82, 0.94])                              # compacted snow in the grooves: cool, a touch darker
    out = img*(1 + (shade[..., None] - 1)*onsnow[..., None])
    out = out*(1 - G[..., None]*onsnow[..., None]*(1 - tint))
    return Image.fromarray(out.clip(0, 255).astype(np.uint8)).convert('RGBA'), G, onsnow


def design():
    src = Image.open(os.path.join(HERE, 'drift.jpg')).convert('RGBA').resize((W*K, H*K), Image.LANCZOS)
    DY = 110                                                         # the whole scene sits lower: car and 2027 move down
    cv = Image.new('RGBA', src.size); cv.paste(src, (0, DY*K))
    cv.paste(src.crop((0, 0, W*K, DY*K)).transpose(Image.FLIP_TOP_BOTTOM), (0, 0))
    y0, h, w, gap = 360 + DY, 290, 186, 40; x = (W - (4*w + 3*gap))/2
    paths = []
    for i, ch in enumerate('2027'):
        pts = digit(ch, x + i*(w + gap), y0, w, h)
        if ch == '7':                                                # the 7 runs on, drifts round and ends at the car's rear
            pts += [(868, y0 + h + 60), (874, 784 + DY)]
        paths.append((smooth(pts, 900 if ch == '7' else 500), 1.0))
    cv, G, onsnow = tracks(cv, paths)
    # golden glow in the tracks: a warm core in the grooves and a soft bloom around them
    S = K; g1 = np.clip(G*1.15, 0, 1)*onsnow; b1 = gaussian_filter(G, 7*S); b2 = gaussian_filter(G, 26*S)
    core = g1[..., None]; bloom = (0.30*b1/b1.max() + 0.16*b2/b2.max())[..., None]
    img = np.asarray(cv.convert('RGB')).astype(np.float32)
    warm = np.array([1.0, 0.80, 0.52], np.float32)                   # light tints the snow; its texture stays
    img = img*(1 - (core*0.55 + bloom)*(1 - warm))
    img = img + np.array([255, 205, 120], np.float32)*core*0.16      # a hot line of light deep in the grooves
    cv = Image.fromarray(img.clip(0, 255).astype(np.uint8)).convert('RGBA')
    wash(cv, [(lambda y: np.clip(1 - y/300, 0, 1)**1.2*0.55, (250, 252, 255))])
    logo(cv)
    d = D(cv); f = F(AR_BLACK, 56); t = 'نهنئكم بحلول عام'; u, dn, wt = ink(t, f); yb = 196 + u
    ar(d, (W/2, yb), t, f, N, 'ms')
    for s in (-1, 1):
        xa = W/2 + s*(wt/2 + 24); d.line([(xa, yb - u*0.42), (xa + s*70, yb - u*0.42)], fill=O + (255,), width=3)
    footer(cv, False)
    print('headline', 196, '-', round(yb + dn), '| digits', y0, '-', y0 + h, 'x', round(x), '-', round(x + 4*w + 3*gap))
    return cv


if __name__ == '__main__':
    out = sys.argv[2]; os.makedirs(out, exist_ok=True)
    design().convert('RGB').save(os.path.join(out, 'ny27-drift.png'), optimize=True)
