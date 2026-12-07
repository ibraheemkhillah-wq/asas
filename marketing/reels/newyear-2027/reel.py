"""New Year 2027 offer reel «الرقم المخبّى بـ2027» — full edit (9:16, 24 fps, ~20.7 s), three music versions.
  A  0.00– 2.40  clip 0  hook: ice digits 2·0·2·6 burst out of the pavement (boom on every digit, punch zooms)
  B  2.40– 4.40  clip 1  the 6 cracks into a 7  -> «أهلاً 2027»
  C  4.40– 7.76  clip 2  the 20 shatters, the $ freezes and glows, PER DAY grows
  D  7.76–12.47  clip 3  the grey Clio smashes the price (slow motion) -> «حطّمنا الأسعار!», headlights flash twice + lock chirp
  E 12.47–16.47  clip 4  the Clio at the office (Kling push-in) + offer lines
  F 16.47–20.67  light end card: $27 per day · 10+ days · dates · logo · contacts
Flag ripple + ferry drift on clips 0–3 come from ambient.py on one global clock. Hard cuts, nearest-frame retiming,
light unsharp mask (the user wants zero blur). Quiet mix.
usage: python3 reel.py [A|B|C] [--audio-only]"""
import os, sys, subprocess, wave, math
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE)
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import frames as Fm, ambient, smash_text
B = Fm.B
W, H, FPS, SR = 1080, 1920, 24, 48000
OR, WH, NAVY = Fm.OR, Fm.WH, Fm.NAVY
USD = '⁦$27⁩'

# ---------------- timeline ----------------
CLIPF = ['clips/0-hook-2026.mp4', 'clips/1-2026-to-2027.mp4', 'clips/2-20-to-usd27.mp4', 'clips/3-clio-smash.mp4', 'clips/4-clio-parked.mp4']
SEGS = [(0, [(0.55, 2.95, 1.0)]),
        (1, [(0.50, 3.30, 1.4)]),
        (2, [(0.30, 5.00, 1.4)]),
        (3, [(0.00, 0.40, 1.0), (0.40, 1.60, 0.6), (1.60, 3.20, 3.2), (3.20, 4.40, 1.0)]),   # in, slow-mo smash, quick crumble (hides the leftover Y), stopped
        (4, [(0.20, 4.20, 1.0)])]
STARTS = []; t = 0.0
for _, pcs in SEGS:
    STARTS.append(t); t += sum((b - a) / s for a, b, s in pcs)
END0 = t; DUR = END0 + 4.2

def edit_t(k, src):                                   # edit time of a source time inside segment k
    t = STARTS[k]
    for a, b, s in SEGS[k][1]:
        if src <= b: return t + (max(src, a) - a) / s
        t += (b - a) / s
    return t
def src_t(k, u):                                      # source time for edit offset u inside segment k
    for a, b, s in SEGS[k][1]:
        d = (b - a) / s
        if u < d: return a + u * s, (a, b, s)
        u -= d
    a, b, s = SEGS[k][1][-1]; return b, (a, b, s)

LANDS = [edit_t(0, s) for s in (1.26, 1.62, 2.04, 2.46)]      # each ice digit lands
CRACK, SEVEN = edit_t(1, 1.10), edit_t(1, 2.60)
SHATTER, GLOW, PERDAY = edit_t(2, 0.42), edit_t(2, 2.30), edit_t(2, 3.20)
IMPACT = edit_t(3, 0.42)
FLASH = [edit_t(3, 3.38), edit_t(3, 3.88)]                    # car stopped: headlights flash with the lock chirp

class Reader:                                         # sequential frame reader (no big buffers)
    def __init__(self, path):
        self.p = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', path, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
        self.i = -1; self.f = None; self.first = None
    def get(self, i):
        while self.i < i:
            buf = self.p.stdout.read(W * H * 3)
            if len(buf) < W * H * 3: break
            self.f = np.frombuffer(buf, np.uint8).reshape(H, W, 3).copy(); self.i += 1
            if self.first is None: self.first = self.f.copy()
        return self.f.copy()

def ease(x): x = min(max(x, 0.0), 1.0); return x * x * (3 - 2 * x)
def back(x, k=1.7): x = min(max(x, 0.0), 1.0) - 1; return x * x * ((k + 1) * x + k) + 1

# ---------------- headlights (clip 3, car stopped, static camera) ----------------
HL_BOXES = [(425, 1290, 630, 1410), (140, 1280, 205, 1380)]
def headlights(f, on):
    if on <= 0.01: return f
    out = f.astype(np.float32); glow = np.zeros((H, W), np.float32)
    for x0, y0, x1, y1 in HL_BOXES:
        reg = out[y0:y1, x0:x1]; lum = reg.mean(2)
        m = np.clip((lum - 120) / 90, 0, 1) * (reg[..., 2] >= reg[..., 0] - 12)      # light, slightly cool lens pixels
        glow[y0:y1, x0:x1] = np.maximum(glow[y0:y1, x0:x1], m)
    core = Image.fromarray((glow * 255).astype('uint8'))
    bloom = np.asarray(core.filter(ImageFilter.GaussianBlur(10)), np.float32) / 255
    halo = np.asarray(core.filter(ImageFilter.GaussianBlur(38)), np.float32) / 255
    col = np.array([235, 245, 255], np.float32)
    out = out + on * (glow[..., None] * 140 + bloom[..., None] * col * 0.9 + halo[..., None] * col * 0.55)
    return np.clip(out, 0, 255)
def lamp_on(t):
    return max([ease((t - a) / 0.05) * (1 - ease((t - a - 0.22) / 0.14)) for a in FLASH] + [0.0])

# ---------------- camera moves ----------------
def camera(t):
    """zoom, centre-x, centre-y, shake-x, shake-y"""
    z, cx, cy = 1.0, W / 2, 1250.0
    if t < STARTS[1]:
        z = 1.10 - 0.10 * ease(t / 0.55)                                   # punch-out reveal on the first frame
        for L in LANDS: z += 0.045 * math.exp(-max(t - L, -9) / 0.16) * (t >= L)
    elif t < STARTS[2]:
        z = 1.0 + 0.05 * ease((t - STARTS[1]) / 2.0)
    elif t < STARTS[3]:
        z = 1.02 + 0.04 * ease((t - STARTS[2]) / 3.3) + 0.05 * math.exp(-(t - GLOW) / 0.22) * (t >= GLOW)
    elif t < STARTS[4]:
        cy = 1200.0
        z = 1.0 + 0.09 * math.exp(-(t - IMPACT) / 0.35) * (t >= IMPACT) + 0.03 * ease((t - IMPACT) / 3.5) * (t >= IMPACT)
    sx = sy = 0.0
    for T0, A, D in [(L, 9, 0.18) for L in LANDS] + [(IMPACT, 26, 0.45), (GLOW, 6, 0.15)]:
        if t >= T0:
            e = A * math.exp(-(t - T0) / D)
            sx += e * math.sin((t - T0) * 71); sy += e * math.cos((t - T0) * 53)
    return z, cx, cy, sx, sy
def apply_cam(f, z, cx, cy, sx, sy):
    if z <= 1.0005 and abs(sx) < 0.3 and abs(sy) < 0.3: return f
    z = max(z, 1.0 + (abs(sx) + abs(sy)) / 400 + 0.004)                    # never show the frame edge while shaking
    w, h = W / z, H / z
    x0 = min(max(cx - w / 2 + sx, 0), W - w); y0 = min(max(cy - h / 2 + sy, 0), H - h)
    im = Image.fromarray(np.clip(f, 0, 255).astype('uint8'))
    return np.asarray(im.resize((W, H), Image.BICUBIC, box=(x0, y0, x0 + w, y0 + h)), np.float32)
def sharpen(f):
    im = Image.fromarray(np.clip(f, 0, 255).astype('uint8')).filter(ImageFilter.UnsharpMask(radius=2.0, percent=55, threshold=2))
    return np.asarray(im, np.float32)

# ---------------- text ----------------
def fit(t, size, col=WH, maxw=960, **k):
    while True:
        L = Fm.outline_text(t, size, col, **k)
        if L.width - 180 <= maxw or size <= 36: return L
        size -= 2
TX = {
    'hook1': fit('في رقمٍ مخبّأ', 108), 'hook2': fit('داخل السنة الجديدة… هل تراه؟', 64, OR),
    'hello': fit('أهلاً 2027', 120),
    'forget': fit('انسَ الـ«20»…', 100), 'price': fit('هذا هو سعر 2027', 92),
    'smash': smash_text.two_tone(150),
    'clio': fit('رينو كليو', 112), 'perday': Fm.chip(f'{USD} في اليوم', 74),
    'days': Fm.chip('لعقود 10 أيام أو أكثر', 56, NAVY, WH),
}
# (key, in, out, centre-y)
CARDS = [('hook1', 0.12, STARTS[1] + 0.35, 300), ('hook2', 0.55, STARTS[1] + 0.35, 430),
         ('hello', SEVEN - 0.05, STARTS[2] + 0.25, 330),
         ('forget', SHATTER + 0.05, GLOW - 0.1, 330), ('price', GLOW + 0.1, STARTS[3] + 0.4, 320),
         ('smash', IMPACT, IMPACT + 2.5, 360),
         ('clio', STARTS[4] + 0.15, END0 + 0.05, 240), ('perday', STARTS[4] + 0.55, END0 + 0.05, 385),
         ('days', STARTS[4] + 1.15, END0 + 0.05, 1795)]
def overlay(fr, t):
    for key, a, b, y in CARDS:
        if not (a <= t < b): continue
        L = TX[key]; u = t - a
        if key == 'smash':                                                   # slams in from big, then shatters out
            s = 1.0 + 0.9 * (1 - ease(u / 0.16)); al = ease(u / 0.08) * (1 - ease((t - b + 0.22) / 0.22))
            if t > b - 0.22: L = smash_text.cracked(L, gap=int(10 + 120 * ease((t - b + 0.22) / 0.22)))
            Fm.put(fr, L, W / 2, y, al, s)
        else:
            s = 0.82 + 0.18 * back(u / 0.32); al = ease(u / 0.14) * (1 - ease((t - b + 0.16) / 0.16))
            Fm.put(fr, L, W / 2, y + 30 * (1 - ease(u / 0.25)), al, s)

# ---------------- end card ----------------
def end_bg():
    r = Reader(CLIPF[4]); f = r.get(int(4.2 * FPS)); r.p.kill()
    bg = Image.fromarray(f).convert('RGBA').filter(ImageFilter.GaussianBlur(16))
    bg.alpha_composite(Image.new('RGBA', (W, H), (246, 250, 255, 185))); return bg
EBG = None
E = {'title': fit('عرض 2027 الحصري', 96), 'clio': fit('رينو كليو', 70),
     'price': Fm.chip(f'{USD} في اليوم', 96), 'days': fit('لعقود 10 أيام أو أكثر', 78, OR),
     'others': fit('باقي السيارات بأسعار حسب الفئة', 46), 'date': Fm.chip('من 1 يناير حتى 1 فبراير 2027', 46, NAVY, WH)}
LOGO = Fm.logo_navy(560)
NOTE = Fm.outline_text('الأسعار حسب التوفّر · وفق الشروط والأحكام', 30, (225, 230, 238), 3, 'NotoKufiArabic-Medium.ttf')
CONT = Image.new('RGBA', (W, 220), (0, 0, 0, 0)); Fm.contacts_navy(CONT, 50)
def endcard(u):
    z = 1.0 + 0.03 * ease(u / 4.2); w, h = int(W / z), int(H / z)
    fr = EBG.crop(((W - w) // 2, (H - h) // 2, (W - w) // 2 + w, (H - h) // 2 + h)).resize((W, H), Image.LANCZOS)
    def pop(L, y, d):
        v = u - d
        if v > 0: Fm.put(fr, L, W / 2, y + 26 * (1 - ease(v / 0.25)), ease(v / 0.16), 0.84 + 0.16 * back(v / 0.32))
    pop(E['title'], 250, 0.05); pop(E['clio'], 395, 0.30); pop(E['price'], 560, 0.45); pop(E['days'], 735, 0.75)
    pop(E['others'], 860, 1.0); pop(E['date'], 1000, 1.2)
    a = ease((u - 1.45) / 0.35)
    if a > 0:
        fr.alpha_composite(Image.blend(Image.new('RGBA', LOGO.size, (0, 0, 0, 0)), LOGO, a), ((W - LOGO.width) // 2, 1140 + int(20 * (1 - a))))
        c = CONT.copy(); c.putalpha(Image.fromarray((np.asarray(c.split()[3]) * a).astype('uint8'))); fr.alpha_composite(c, (0, 1140 + LOGO.height + 50))
    Fm.put(fr, NOTE, W / 2, 1790, ease((u - 1.7) / 0.35))
    return np.asarray(fr.convert('RGB'), np.float32)

# ---------------- render ----------------
def frame(t, readers):
    if t >= END0: return endcard(t - END0)
    k = max(i for i in range(5) if STARTS[i] <= t)
    if k not in readers:
        for r in list(readers.values()): r.p.kill()
        readers.clear(); readers[k] = Reader(CLIPF[k])
    r = readers[k]; s, _ = src_t(k, t - STARTS[k])
    f = r.get(int(round(s * FPS)))
    if k <= 3:
        ambient.ferry(f, t, r.first); ambient.flag(f, t)
    f = f.astype(np.float32)
    if k == 3: f = headlights(f, lamp_on(t))
    f = sharpen(f)
    f = apply_cam(f, *camera(t))
    if k == 3 and IMPACT <= t < IMPACT + 2 / FPS: f = f * 0.45 + 255 * 0.55           # 2-frame white hit on impact
    im = Image.fromarray(np.clip(f, 0, 255).astype('uint8')).convert('RGBA'); overlay(im, t)
    return np.asarray(im.convert('RGB'), np.float32)

def render_video(out):
    global EBG
    EBG = end_bg()
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                            '-c:v', 'libx264', '-profile:v', 'high', '-level:v', '4.1', '-pix_fmt', 'yuv420p', '-crf', '12', '-preset', 'slow', out],
                           stdin=subprocess.PIPE)
    readers = {}
    for n in range(int(round(DUR * FPS))):
        enc.stdin.write(np.clip(frame(n / FPS, readers), 0, 255).astype(np.uint8).tobytes())
    for r in readers.values(): r.p.kill()
    enc.stdin.close(); enc.wait()

# ---------------- sound ----------------
N = int(DUR * SR)
def load(f, start=0.0, dur=None):
    cmd = ['ffmpeg', '-v', 'error', '-ss', str(max(start, 0))] + (['-t', str(dur)] if dur else []) + ['-i', 'snd/' + f, '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-']
    return np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).copy()
def fade(x, fi=0.005, fo=0.05):
    n = len(x); e = np.ones(n, np.float32); a, b = int(fi * SR), int(fo * SR)
    if a: e[:a] = np.linspace(0, 1, a)
    if b: e[-b:] = np.minimum(e[-b:], np.linspace(1, 0, b))
    return x * e[:, None]
def db(g): return 10 ** (np.asarray(g) / 20)
def place(bus, x, t, g=0.0):
    i = int(t * SR)
    if i < 0: x = x[-i:]; i = 0
    L = min(len(x), N - i)
    if L > 0: bus[i:i + L] += x[:L] * db(g)

def sfx():
    b = np.zeros((N, 2), np.float32)
    place(b, fade(load('s_whoosh.mp3', 0.25, 1.6), 0.002, 0.4), -0.0, -4)                        # hook: gust as the frost spikes rise
    place(b, fade(load('s_ice_snow.mp3', 1.4, 0.9), 0.003, 0.2), 0.20, -6)
    for i, L in enumerate(LANDS):                                                               # a boom on every digit
        place(b, fade(load('s_impacts.mp3', 0.22 if i % 2 == 0 else 6.02, 1.3), 0.002, 0.6), L - 0.06, -6 + 1.5 * i)
        place(b, fade(load('s_ice_crack.mp3', [0.55, 1.15, 2.75, 3.15][i], 0.45), 0.003, 0.15), L - 0.03, -12)
    place(b, fade(load('s_ice_crack.mp3', 1.1, 1.2), 0.01, 0.3), CRACK, -9)                     # the 6 cracks
    place(b, fade(load('s_shimmer.mp3', 10.05, 1.8), 0.002, 0.8), SEVEN - 0.08, -10)            # «أهلاً 2027» glint
    place(b, fade(load('s_smash.mp3', 6.15, 1.1), 0.003, 0.4), SHATTER - 0.03, -12)             # the 20 shatters
    place(b, fade(load('s_whoosh.mp3', 0.3, 1.2), 0.05, 0.4), SHATTER + 0.2, -12)
    place(b, fade(load('s_impacts.mp3', 6.02, 1.2), 0.002, 0.6), GLOW - 0.04, -9)               # the $ lights up
    place(b, fade(load('s_shimmer.mp3', 10.05, 2.0), 0.002, 0.8), GLOW - 0.06, -7)
    place(b, fade(load('s_ice_crack.mp3', 2.7, 1.0), 0.01, 0.3), PERDAY, -13)                   # PER DAY grows with frost
    place(b, fade(load('s_trailer_rise.mp3', 2.45, 2.0), 0.3, 0.05), IMPACT - 1.95, -8)         # tension rise into the hit
    place(b, fade(load('s_car_arrive.mp3', 8.9, 2.3), 0.4, 0.05), IMPACT - 2.25, -6)            # engine coming in fast
    place(b, fade(load('s_smash.mp3', 0.0, 2.1), 0.001, 0.6), IMPACT - 0.02, -2)                # THE smash
    place(b, fade(load('s_impacts.mp3', 0.22, 2.5), 0.001, 1.2), IMPACT - 0.06, -3)
    place(b, fade(load('s_smash.mp3', 3.1, 1.8), 0.02, 0.8), IMPACT + 0.55, -14)                # debris settling (slow-mo tail)
    place(b, fade(load('s_snow_brake.mp3', 19.55, 1.3), 0.05, 0.5), IMPACT + 0.9, -9)           # tyres crunch to a stop on snow
    place(b, fade(load('s_lock_beep.mp3', 2.82, 0.95), 0.003, 0.08), FLASH[0] - 0.1, -6)        # chirp-chirp with the two flashes
    for k, tt in enumerate([STARTS[4] + 0.15, STARTS[4] + 0.55, STARTS[4] + 1.15]):
        place(b, fade(load('s_whoosh.mp3', 0.55, 0.6), 0.01, 0.2), tt - 0.12, -17)              # soft swish on each offer line
    place(b, fade(load('s_shimmer.mp3', 10.05, 2.2), 0.002, 0.9), END0 + 0.4, -11)              # end card sparkle
    place(b, fade(load('s_impacts.mp3', 6.02, 2.0), 0.002, 1.0), END0 + 0.42, -14)
    return b

MUSIC = {  # file, source start, loop?, note
    'A': ('m_A_epic_brass.mp3', 13.0, False, 'Epic, Exciting, Thriller, Brass, Strings'),
    'B': ('m_B_funk_rock.mp3', 9.0, False, 'Soul, Funk, Rock, Guitar'),
    'C': ('m_C_tech_pulse.mp3', 0.0, True, 'Cinematic Bass Pulses, 120 BPM, Tech Synth'),
}
def music(key):
    fn, st, loop, _ = MUSIC[key]
    m = load(fn, st)
    while loop and len(m) < N + SR: m = np.concatenate([m, load(fn, 0.0)])
    m = np.concatenate([m, np.zeros((max(0, N - len(m)), 2), np.float32)])[:N]
    t = np.arange(N) / SR; g = np.zeros(N, np.float32)
    g += np.interp(t, [0, 0.35], [-10, 0]) * (t < 0.35)
    g += -9 * np.clip((t - (IMPACT - 0.6)) / 0.6, 0, 1) * (t < IMPACT)                         # duck into the hit
    g += -9 * np.exp(-np.clip(t - IMPACT, 0, None) / 1.4) * (t >= IMPACT)                       # come back under the debris
    g += np.interp(t, [DUR - 1.4, DUR], [0, -32]) * (t > DUR - 1.4)
    return m * db(g)[:, None]

def wav(p, x):
    with wave.open(p, 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(x, -1, 1) * 32767).astype('<i2').tobytes())
def lufs(x):
    p = 'final/_l.wav'; wav(p, x)
    out = subprocess.run(['ffmpeg', '-hide_banner', '-i', p, '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr
    os.remove(p); return float([l for l in out.splitlines() if 'I:' in l][-1].split('I:')[1].split('LUFS')[0])

MUSIC_LUFS = -18.5; TARGET = -16.0                 # energetic but still a calm overall level
def mix(key, S):
    M = music(key); M *= db(MUSIC_LUFS - lufs(M))
    X = S + M; X *= db(TARGET - lufs(X)); X = np.tanh(X * 1.1) / 1.1; X *= db(TARGET - lufs(X))
    pk = np.abs(X).max()
    if pk > 0.89: X *= 0.89 / pk
    print(f'{key}: final {lufs(X):.1f} LUFS, peak {20 * np.log10(np.abs(X).max()):.1f} dB'); return X

if __name__ == '__main__':
    os.makedirs('final', exist_ok=True); vid = 'final/_video.mp4'
    print(f'DUR {DUR:.2f}s starts {[round(s, 2) for s in STARTS]} end {END0:.2f} lands {[round(x, 2) for x in LANDS]} impact {IMPACT:.2f} flash {[round(x, 2) for x in FLASH]}')
    if '--stills' in sys.argv:
        EBG = end_bg(); os.makedirs('test/stills', exist_ok=True)
        for tt in [float(x) for x in sys.argv[sys.argv.index('--stills') + 1].split(',')]:
            Image.fromarray(np.clip(frame(tt, {}), 0, 255).astype('uint8')).save(f'test/stills/{tt:05.2f}.jpg', quality=88)
        sys.exit()
    if '--audio-only' not in sys.argv: render_video(vid)
    S = sfx()
    for k in [a for a in sys.argv[1:] if a in MUSIC] or MUSIC:
        a = f'final/_audio_{k}.wav'; wav(a, mix(k, S))
        out = f'final/CALLRENT-newyear-2027-{k}.mp4'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', vid, '-i', a, '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k', '-ar', '48000',
                        '-shortest', '-movflags', '+faststart', out], check=True)
        print(out)
