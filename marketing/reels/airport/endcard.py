"""Airport reel 2, shot 8 — end card (3.5 s): the three questions reveal one by one, the promise pops in,
then the logo, contacts and the fee note. Soft taps on each question and a low hit on the logo.
usage: python3 endcard.py [out.mp4]"""
import os, sys, subprocess, wave
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import sb as S, sb2 as Q
B = S.B; W, H = S.W, S.H; OR = B.ORANGE; NAVY = Q.NAVY
FPS = 30; DUR = 3.5; SR = 48000

def ease(x): x = min(max(x, 0.0), 1.0); return x * x * (3 - 2 * x)
def back(x, k=1.6):                                   # ease-out with a small overshoot
    x = min(max(x, 0.0), 1.0); x -= 1; return x * x * ((k + 1) * x + k) + 1

BG = Q.bright_bg(Q.img('drive'), 150)
def layer(fn):
    L = Image.new('RGBA', (W, H), (0, 0, 0, 0)); fn(L); return L

Q_Y = 470; QTXT = 'المطار؟ الفندق؟ باب بيتك؟'
import board_anim as BA
def _text_only(lines):
    T = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(T)
    for t, cy, sz, col in lines: d.text((W / 2, cy), t, font=S.F(B.AR_BLACK, sz), fill=col + (255,), anchor='mm', direction='rtl', language='ar')
    return T
PANEL_BOX = BA.panel_text([(QTXT, Q_Y, 62, None), ('سيارتك جاهزة…', 590, 64, None), ('على الوقت تماماً', 690, 64, None)])   # navy panel behind the three lines
QUEST = _text_only([(QTXT, Q_Y, 62, (255, 255, 255))])
# word boundaries (RTL: the first word sits at the right edge)
f = S.F(B.AR_BLACK, 62); d0 = ImageDraw.Draw(Image.new('L', (4, 4)))
def tw(s): bb = d0.textbbox((0, 0), s, font=f, direction='rtl', language='ar'); return bb[2] - bb[0]
full = tw(QTXT); right = W / 2 + full / 2
CUTS = [right - tw('المطار؟') - 14, right - tw('المطار؟ الفندق؟') - 14, 0]
L1 = _text_only([('سيارتك جاهزة…', 590, 64, BA.BRIGHT_OR)])
L2 = _text_only([('على الوقت تماماً', 690, 64, BA.BRIGHT_OR)])
def _logo(L):
    lg = Image.open(B.LOGO_NAVY).convert('RGBA'); w = 600; lg = lg.resize((w, int(w * lg.height / lg.width)), Image.LANCZOS)
    L.alpha_composite(lg, ((W - w) // 2, 880)); _logo.h = lg.height
LOGO = layer(_logo)
CONT = layer(lambda L: S.contacts(L, 880 + _logo.h + 110, NAVY))
NOTE = layer(lambda L: Q.ink(L, 'خدمة الاستلام والتسليم برسوم إضافية · وفق الشروط والأحكام', 1800, 28, (40, 52, 70), S.F('NotoKufiArabic-Medium.ttf', 30)))

def put(fr, L, a, scale=1.0, dy=0):
    if a <= 0: return
    bb = L.getbbox(); c = L.crop(bb)
    if abs(scale - 1) > 1e-3: c = c.resize((max(1, int(c.width * scale)), max(1, int(c.height * scale))), Image.LANCZOS)
    arr = np.asarray(c).astype(np.float32); arr[..., 3] *= a; c = Image.fromarray(arr.astype('uint8'), 'RGBA')
    cx = (bb[0] + bb[2]) / 2; cy = (bb[1] + bb[3]) / 2
    fr.alpha_composite(c, (int(cx - c.width / 2), int(cy - c.height / 2 + dy)))

Q_T = [0.10, 0.42, 0.74]                               # when each question appears
def frame(t):
    z = 1.0 + 0.04 * ease(t / DUR); w, h = int(W / z), int(H / z)
    fr = BG.crop(((W - w) // 2, (H - h) // 2, (W - w) // 2 + w, (H - h) // 2 + h)).resize((W, H), Image.LANCZOS)
    # questions: right-to-left wipe, one word at a time
    edge = right + 20
    for qt, cut in zip(Q_T, CUTS):
        p = ease((t - qt) / 0.22)
        if p > 0: edge = edge + (cut - edge) * p if p < 1 else cut
        if p < 1: break
    put(fr, PANEL_BOX, ease(t / 0.25), 0.96 + 0.04 * ease(t / 0.35))
    if t >= Q_T[0]:
        m = np.zeros(W, np.float32); x = np.arange(W); m = np.clip((x - edge) / 24 + 1, 0, 1)
        arr = np.asarray(QUEST).astype(np.float32); arr[..., 3] *= m[None, :]
        fr.alpha_composite(Image.fromarray(arr.astype('uint8'), 'RGBA'))
    put(fr, L1, ease((t - 1.05) / 0.2), 0.88 + 0.12 * back((t - 1.05) / 0.3))
    put(fr, L2, ease((t - 1.25) / 0.2), 0.88 + 0.12 * back((t - 1.25) / 0.3))
    put(fr, LOGO, ease((t - 1.6) / 0.3), 0.92 + 0.08 * back((t - 1.6) / 0.45))
    put(fr, CONT, ease((t - 1.95) / 0.3), 1.0, int(24 * (1 - ease((t - 1.95) / 0.35))))
    put(fr, NOTE, ease((t - 2.15) / 0.3))
    return fr.convert('RGB')

def soundtrack():
    n = int(DUR * SR); a = np.zeros(n, np.float32); tt = np.arange(n) / SR
    def add(t, sig):
        i = int(t * SR); L = min(len(sig), n - i); a[i:i + L] += sig[:L]
    for k, qt in enumerate(Q_T + [1.05, 1.25]):           # soft wooden taps on each line
        L = int(0.09 * SR); x = np.arange(L) / SR; fq = 900 + 120 * k
        add(qt + 0.03, (np.sin(2 * np.pi * fq * x) * np.exp(-x * 55) * 0.35).astype(np.float32))
    L = int(1.8 * SR); x = np.arange(L) / SR                # low closing hit under the logo
    hit = np.sin(2 * np.pi * (52 + 30 * np.exp(-x * 9)) * x) * np.exp(-x * 2.4) * 0.8
    hit += np.random.default_rng(3).normal(0, 1, L) * np.exp(-x * 30) * 0.08
    add(1.6, hit.astype(np.float32))
    for fq, d in ((1568, 0), (2093, 0.07)):                 # tiny bright shimmer on the logo
        L = int(1.4 * SR); x = np.arange(L) / SR
        add(1.62 + d, (np.sin(2 * np.pi * fq * x) * np.exp(-x * 3.5) * 0.08).astype(np.float32))
    a *= 0.85 / max(1e-6, np.abs(a).max())
    return np.stack([a, a], 1)

def render(out):
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-profile:v', 'high', '-level:v', '4.1', '-pix_fmt', 'yuv420p', '-crf', '15', '-preset', 'slow', out],
                         stdin=subprocess.PIPE)
    for i in range(int(DUR * FPS)): p.stdin.write(frame(i / FPS).tobytes())
    p.stdin.close(); p.wait()
    wav = out[:-4] + '.wav'
    with wave.open(wav, 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((soundtrack() * 32767).astype('<i2').tobytes())
    tmp = out[:-4] + '-av.mp4'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', out, '-i', wav, '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', tmp], check=True)
    os.replace(tmp, out); return out

if __name__ == '__main__':
    print(render(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'final', 'endcard-shot-8.mp4')))
