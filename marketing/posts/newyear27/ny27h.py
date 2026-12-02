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
        loc = [(0.06, 0.26), (0.22, 0.04), (0.55, -0.01), (0.88, 0.14), (0.90, 0.38), (0.58, 0.68), (0.30, 0.88), (0.16, 0.98), (0.34, 1.0), (0.70, 1.0), (1.0, 1.0)]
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


GLOW = (255, 120, 30)
STYLE = 'neon'
CLEAN = False


def design():
    src = Image.open(os.path.join(HERE, 'drift.jpg')).convert('RGBA').resize((W*K, H*K), Image.LANCZOS)
    DY = 170                                                         # the whole scene sits lower: car and 2027 move down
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
    # LED neon in the tracks: white-hot core, saturated tube, layered halo; the snow around dims a touch so it reads
    S = K; Gs = gaussian_filter(G, 1.6*K)*onsnow; Gs = Gs/Gs.max()
    tube = np.clip((Gs - 0.35)*2.6, 0, 1); hot = gaussian_filter(np.clip((Gs - 0.72)*5, 0, 1), 0.8*K)
    h1 = gaussian_filter(tube, 3*S); h2 = gaussian_filter(tube, 12*S); h3 = gaussian_filter(tube, 40*S)
    h1, h2, h3 = h1/h1.max(), h2/h2.max(), h3/h3.max()
    img = np.asarray(cv.convert('RGB')).astype(np.float32)
    img *= (1 - 0.22*h3[..., None]*np.array([1.0, 0.95, 0.85]))
    col = np.array(GLOW, np.float32)
    a = np.clip(0.95*tube + 0.75*h1 + 0.45*h2 + 0.18*h3, 0, 1)[..., None]
    img = img*(1 - a) + col*a
    img = img*(1 - hot[..., None]*0.9) + np.array([255, 252, 245], np.float32)*hot[..., None]*0.9
    cv = Image.fromarray(img.clip(0, 255).astype(np.uint8)).convert('RGBA')
    if CLEAN: return cv
    wash(cv, [(lambda y: np.clip(1 - y/420, 0, 1)**1.3*0.45, (250, 252, 255))])
    def glow(mask, core, halo, kc=1.0, k1=0.7, k2=0.4, k3=0.0, white_core=0.0):
        nonlocal cv
        M = np.asarray(mask).astype(np.float32)/255
        h1 = gaussian_filter(M, 2.5*K); h2 = gaussian_filter(M, 9*K); h3 = gaussian_filter(M, 26*K)
        h1, h2, h3 = h1/max(h1.max(), 1e-6), h2/max(h2.max(), 1e-6), h3/max(h3.max(), 1e-6)
        img = np.asarray(cv.convert('RGB')).astype(np.float32)
        ah = np.clip(k1*h1 + k2*h2 + k3*h3, 0, 1)[..., None]; img = img*(1 - ah) + np.array(halo, np.float32)*ah
        ac = (M*kc)[..., None]; img = img*(1 - ac) + np.array(core, np.float32)*ac
        if white_core:
            wc = np.clip((np.asarray(Image.fromarray((M*255).astype(np.uint8)).filter(ImageFilter.MinFilter(2*K + 1))).astype(np.float32)/255)*1.2 - 0.2, 0, 1)[..., None]*white_core
            img = img*(1 - wc) + np.array([255, 252, 246], np.float32)*wc
        cv = Image.fromarray(img.clip(0, 255).astype(np.uint8)).convert('RGBA')
    def text_mask(t, f, xy):
        m = Image.new('L', cv.size, 0); ImageDraw.Draw(m).text((xy[0]*K, xy[1]*K), t, font=f.real, fill=255, anchor='ms', direction='rtl', language='ar'); return m
    def logo_mask(path, x, y, lw):
        lg = Image.open(path).convert('RGBA'); lh = round(lw*lg.height/lg.width); lg = lg.resize((lw*K, lh*K), Image.LANCZOS)
        m = Image.new('L', cv.size, 0); m.paste(lg.split()[3], (x*K, y*K)); return lg, m, lh
    OR = (255, 118, 28)
    f = F(AR_BLACK, 50); t = 'نهنئكم بحلول عام'; u, dn, wt = ink(t, f); yb = 330 + u
    LW = 380; LX = round((W - LW)/2)
    tm = text_mask(t, f, (W/2, yb)); lg, lm, lh = logo_mask(sv.LOGO_NAVY, LX, 60, LW)
    if STYLE == 'neon':
        glow(tm, OR, OR, kc=1.0, k1=0.55, k2=0.30, k3=0.10)
        glow(lm, N, (255, 160, 90), kc=0.0, k1=0.0, k2=0.30, k3=0.12); cv.alpha_composite(lg, (LX*K, 60*K))
    elif STYLE == 'navy':
        glow(tm, N, (255, 150, 70), kc=1.0, k1=0.0, k2=0.45, k3=0.22)
        glow(lm, N, (255, 150, 70), kc=0.0, k1=0.0, k2=0.40, k3=0.20); cv.alpha_composite(lg, (LX*K, 60*K))
    else:                                                            # white-hot LED, same as the 2027 tube
        glow(tm, OR, OR, kc=1.0, k1=0.85, k2=0.45, k3=0.15, white_core=0.85)
        glow(lm, OR, OR, kc=1.0, k1=0.85, k2=0.45, k3=0.15, white_core=0.85)
    head_b = yb + dn
    footer(cv, False)
    print(STYLE, 'headline', 330, '-', round(head_b), '| logo', 60, '-', 60 + lh, '| digits', y0, '-', y0 + h, 'x', round(x), '-', round(x + 4*w + 3*gap))
    return cv


if __name__ == '__main__':
    out = sys.argv[2]; os.makedirs(out, exist_ok=True)
    GLOW = (255, 118, 28)
    for name in ('navy',):
        STYLE = name; design().convert('RGB').save(os.path.join(out, f'ny27-drift-{name}.png'), optimize=True)
