"""Car seat reel 2 «وصلتم متأخرين؟» — full edit (9:16, 24 fps, ~20.5 s), three music versions.
  0.00– 4.80  Kling 1: mother + toddler leave the terminal (suitcase wheels, night ambience)
  4.80– 8.30  Kling 2: our i20 waiting, door open, green seat (unlock chirp)
  8.30–13.10  Kling 3: inside the car, child in the seat (giggle)
 13.10–16.70  Kling 4: the car drives off (door close, pull-away)
 16.50–20.50  end card over the blurred last frame of Kling 4
Soft 0.25 s dissolves, gentle vignette + grain to glue the clips, quiet mix (the user prefers quiet mixes).
usage: python3 reel.py [A|B|C] [--audio-only]"""
import os, sys, subprocess, wave, math
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE)
sys.path.insert(0, os.path.join(HERE, '..', '..', 'brand-kit'))
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import brand as B
W, H, FPS, SR = 1080, 1920, 24, 48000
NAVY = (16, 38, 66); OR = (255, 150, 82); WHITE = (255, 255, 255)

# ---------------- timeline ----------------
CLIPS = [('clips/1-arrive.mp4', 0.00, 5.00, 1.25), ('clips/2-seat-ready.mp4', 0.10, 3.60, 1.0),   # (file, src in, src out, speed)
         ('clips/3-seat.mp4', 0.15, 4.95, 1.40), ('clips/4-drive.mp4', 0.00, 3.60, 1.0)]       # v2: walk 1.25x, seat 1.4x
XF = 0.0                                           # v4: hard cuts (the dissolves looked like ghosting)
STARTS = []; t = 0.0
for _, a, b, sp in CLIPS: STARTS.append(t); t += (b - a) / sp
END0 = t - 0.20                                    # end card starts (0.45 s dissolve)
DUR = END0 + 4.0

def frames(path, t0, t1):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(t0), '-t', str(t1 - t0 + XF + 0.1), '-i', path,
                          '-vf', f'fps={FPS},scale={W}:{H}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)
F = [frames(p, a, b + XF * sp) for p, a, b, sp in CLIPS]
def at(k, s):                                      # s = edit time inside the clip; played at the clip's speed, frames blended
    i = int(np.clip(round(s * CLIPS[k][3] * FPS + 1e-6), 0, len(F[k]) - 1))   # v4: nearest frame, no blending (no ghosting)
    return F[k][i].astype(np.float32)
def sharpen(f):                                    # v4: crisp detail on the AI footage
    im = Image.fromarray(np.clip(f, 0, 255).astype('uint8')).filter(ImageFilter.UnsharpMask(radius=2.2, percent=70, threshold=2))
    return np.asarray(im, np.float32)

def ease(x): x = min(max(x, 0.0), 1.0); return x * x * (3 - 2 * x)
def back(x, k=1.5): x = min(max(x, 0.0), 1.0) - 1; return x * x * ((k + 1) * x + k) + 1

yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
VIG = (1 - 0.18 * np.clip(np.sqrt(((xx - W / 2) / (W * 0.62)) ** 2 + ((yy - H / 2) / (H * 0.62)) ** 2) - 0.35, 0, 1) ** 1.6)[..., None]
RNG = np.random.default_rng(5)
GRAIN = [RNG.normal(0, 3.2, (H // 2, W // 2, 1)).astype(np.float32) for _ in range(6)]
def finish(f, i):                                  # v3: no grain (it softened the image), only a light vignette
    return np.clip(f * VIG, 0, 255)

# ---------------- end card ----------------
def outline_text(t, size, col, stroke=7, font=B.AR_BLACK):
    f = B.F(font, size); kw = dict(font=f, anchor='mm', direction='rtl', language='ar')
    bb = ImageDraw.Draw(Image.new('L', (4, 4))).textbbox((0, 0), t, stroke_width=stroke, **kw)
    w, h = bb[2] - bb[0] + 90, bb[3] - bb[1] + 90
    L = Image.new('RGBA', (w, h), (0, 0, 0, 0)); sh = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(sh).text((w / 2, h / 2 + 8), t, fill=(0, 0, 0, 160), stroke_width=stroke + 6, stroke_fill=(0, 0, 0, 160), **kw)
    ImageDraw.Draw(L).text((w / 2, h / 2), t, fill=col + (255,), stroke_width=stroke, stroke_fill=NAVY + (255,), **kw)
    sh = sh.filter(ImageFilter.GaussianBlur(12)); sh.alpha_composite(L); return sh
def put(fr, L, cx, cy, a=1.0, s=1.0):
    if a <= 0.01: return
    if abs(s - 1) > 1e-3: L = L.resize((max(1, int(L.width * s)), max(1, int(L.height * s))), Image.LANCZOS)
    if a < 0.999:
        arr = np.asarray(L).copy(); arr[..., 3] = (arr[..., 3] * a).astype('uint8'); L = Image.fromarray(arr, 'RGBA')
    fr.alpha_composite(L, (int(cx - L.width / 2), int(cy - L.height / 2)))

last = F[3][min(len(F[3]) - 1, int((CLIPS[3][2] - CLIPS[3][1] + 0.1) * FPS))]
import lamps
FLASHES = [(0.45, 0.30), (0.95, 0.30)]             # clip-2 time: key-fob unlock, lamps on twice
def lamp_on(u):
    return max([ease((u - a) / 0.05) * (1 - ease((u - a - d) / 0.12)) for a, d in FLASHES] + [0.0])
EBG = Image.fromarray(last).convert('RGBA').filter(ImageFilter.GaussianBlur(18))
EBG.alpha_composite(Image.new('RGBA', (W, H), (6, 12, 22, 165)))
def fit(t, size, col, maxw=930):
    while True:
        L = outline_text(t, size, col)
        if L.width - 90 <= maxw or size <= 40: return L
        size -= 2
T1 = fit('وصلتم متأخرين؟', 96, WHITE)
T2 = fit('كرسي طفلك جاهز قبلكم', 84, OR)
LOGO = B.load_logo(660); ICONS = B.load_icons(50)
INFO = Image.new('RGBA', (W, 520), (0, 0, 0, 0)); d = ImageDraw.Draw(INFO)
INFO.alpha_composite(LOGO, ((W - LOGO.width) // 2, 0)); y = LOGO.height + 46
d.line([(W / 2 - 160, y), (W / 2 + 160, y)], fill=B.ORANGE + (255,), width=4)
B.draw_slogan(d, y + 54, 38)
B.draw_contacts(d, INFO, y + 150, B.F(B.CT_FONT, 46), ICONS, 82, 50)
NOTE = outline_text('كرسي الأطفال خدمة إضافية برسوم إضافية · وفق الشروط والأحكام', 30, (225, 230, 238), 3, 'NotoKufiArabic-Medium.ttf')

def endcard(u):
    z = 1.0 + 0.035 * ease(u / 4.0); w, h = int(W / z), int(H / z)
    fr = EBG.crop(((W - w) // 2, (H - h) // 2, (W - w) // 2 + w, (H - h) // 2 + h)).resize((W, H), Image.LANCZOS)
    put(fr, T1, W / 2, 560, ease((u - 0.15) / 0.3), 0.9 + 0.1 * back((u - 0.15) / 0.4))
    put(fr, T2, W / 2, 690, ease((u - 0.55) / 0.3), 0.9 + 0.1 * back((u - 0.55) / 0.4))
    a = ease((u - 1.1) / 0.4)
    if a > 0: put(fr, INFO, W / 2, 870 + INFO.height / 2 + 20 * (1 - a), a)
    put(fr, NOTE, W / 2, 1440, ease((u - 1.5) / 0.4))
    return np.asarray(fr.convert('RGB'), np.float32)

def frame(t):
    if t >= END0:
        e = endcard(t - END0)
        if t < END0 + 0.45:
            k = ease((t - END0) / 0.45); c = at(3, (CLIPS[3][2] - CLIPS[3][1]) / CLIPS[3][3] - 0.2 + (t - END0)); return c * (1 - k) + e * k
        return e
    k = max(i for i in range(4) if STARTS[i] <= t)
    f = sharpen(at(k, t - STARTS[k]))
    if k == 1: f = lamps.flash(f, lamp_on(t - STARTS[k]))
    if k > 0 and t - STARTS[k] < XF:                   # dissolve from the tail of the previous clip
        a = ease((t - STARTS[k]) / XF); p = at(k - 1, t - STARTS[k - 1])
        if k == 2: p = lamps.flash(p, 0.0)
        f = p * (1 - a) + f * a
    return f

# ---------------- sound ----------------
N = int(DUR * SR)
def load(f, start=0.0, dur=None):
    cmd = ['ffmpeg', '-v', 'error', '-ss', str(start)] + (['-t', str(dur)] if dur else []) + ['-i', 'snd/' + f, '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-']
    return np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).copy()
def fade(x, fi=0.01, fo=0.05):
    n = len(x); e = np.ones(n, np.float32); a, b = int(fi * SR), int(fo * SR)
    if a: e[:a] = np.linspace(0, 1, a)
    if b: e[-b:] = np.minimum(e[-b:], np.linspace(1, 0, b))
    return x * e[:, None]
def db(g): return 10 ** (np.asarray(g) / 20)
def place(bus, x, t, g=0.0):
    i = int(t * SR); L = min(len(x), N - i); bus[i:i + L] += x[:L] * db(g)

def sfx():
    b = np.zeros((N, 2), np.float32); S2, S3, S4 = STARTS[1], STARTS[2], STARTS[3]
    place(b, fade(load('s_ambience.mp3', 34.0, END0 + 1.0), 0.8, 1.2), 0.0, -12)          # quiet wet-road night air
    place(b, fade(load('s_suitcase.mp3', 1.6, 4.1), 0.3, 0.5), 0.0, -14)                  # suitcase wheels on wet tiles
    beep = fade(load('s_unlock.mp3', 2.85, 0.35), 0.005, 0.08)
    place(b, beep, S2 + FLASHES[0][0], -10); place(b, beep, S2 + FLASHES[1][0], -10)       # chirp on each lamp flash
    place(b, fade(load('s_giggle.mp3', 0.15, 2.9), 0.02, 0.4), S3 + 0.35, -7)              # the boy giggles, livelier
    place(b, fade(load('s_door_close.mp3'), 0.002, 0.1), S4 - 0.12, -8)                   # door closes on the cut
    place(b, fade(load('s_driveaway.mp3', 4.4, 4.2), 0.2, 1.4), S4 + 0.05, -15)            # calm pull-away
    return b

MUSIC = {  # file, source start, note
    'A': ('m_A_sentimental.mp3', 2.1, 'Orchestra, Piano, Choir, Sentimental'),
    'B': ('m_B_synth_mellow.mp3', 0.0, 'Synth Sequence, Soft, Mellow'),
    'C': ('m_C_bossa_piano.mp3', 0.0, 'Jazz, Bossanova, Piano'),
}
def music(key):
    fn, st, _ = MUSIC[key]; m = load(fn, st, DUR + 0.2)
    m = np.concatenate([m, np.zeros((max(0, N - len(m)), 2), np.float32)])[:N]
    t = np.arange(N) / SR; g = np.zeros(N, np.float32)
    g += np.interp(t, [0, 1.2], [-18, 0]) * (t < 1.2)                                       # fade in
    g += -2.5 * np.exp(-((t - (STARTS[2] + 1.3)) / 0.9) ** 2)                               # small dip under the giggle
    g += np.interp(t, [END0 - 0.3, END0 + 0.6], [0, 1.5]) * (t > END0 - 0.3)                # lift on the end card
    g += np.interp(t, [DUR - 1.6, DUR], [0, -30]) * (t > DUR - 1.6)                         # fade out
    return m * db(g)[:, None]

def wav(p, x):
    with wave.open(p, 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(x, -1, 1) * 32767).astype('<i2').tobytes())
def lufs(x):
    p = 'final/_l.wav'; wav(p, x)
    out = subprocess.run(['ffmpeg', '-hide_banner', '-i', p, '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr
    os.remove(p); return float([l for l in out.splitlines() if 'I:' in l][-1].split('I:')[1].split('LUFS')[0])

MUSIC_LUFS = -20.0; TARGET = -17.0               # music carries the piece; quiet overall, as the user likes
def mix(key, S):
    M = music(key); M *= db(MUSIC_LUFS - lufs(M))
    X = S + M; X *= db(TARGET - lufs(X)); X = np.tanh(X * 1.1) / 1.1; X *= db(TARGET - lufs(X))
    pk = np.abs(X).max()
    if pk > 0.89: X *= 0.89 / pk
    print(f'{key}: final {lufs(X):.1f} LUFS, peak {20 * np.log10(np.abs(X).max()):.1f} dB'); return X

def render_video(out):
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-profile:v', 'high', '-level:v', '4.1', '-pix_fmt', 'yuv420p', '-crf', '12', '-preset', 'slow', out],
                         stdin=subprocess.PIPE)
    for i in range(int(DUR * FPS)): p.stdin.write(finish(frame(i / FPS), i).astype(np.uint8).tobytes())
    p.stdin.close(); p.wait()

if __name__ == '__main__':
    os.makedirs('final', exist_ok=True); vid = 'final/_video.mp4'
    print(f'DUR {DUR:.2f}s, starts {[round(s, 2) for s in STARTS]}, end card {END0:.2f}')
    if '--audio-only' not in sys.argv: render_video(vid)
    S = sfx()
    for k in [a for a in sys.argv[1:] if a in MUSIC] or MUSIC:
        a = f'final/_audio_{k}.wav'; wav(a, mix(k, S))
        out = f'final/CALLRENT-carseat-night-{k}-v5.mp4'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', vid, '-i', a, '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k', '-ar', '48000',
                        '-shortest', '-movflags', '+faststart', out], check=True)
        print(out)
