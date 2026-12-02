"""Sound for «درع اسطنبول»: Epidemic retro music (Level 01 before the shield, Level 02 after it), Epidemic hurt/scrape/power-up/
level-complete effects, plus small synthesized game blips (horns, shield pings, heart refills, iris whoosh).
End card stays silent apart from the jingle tail (brand rule). Output: final -14 LUFS, peak <= -1 dB."""
import os, sys, subprocess, wave
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np
SR = 48000; DUR = 21.0; N = int(DUR * SR)
HIT1, HIT2, PICK, HIT3, HIT4 = 3.25, 5.30, 8.00, 10.80, 12.60
DONE = 15.0; IRIS = 15.95

def load(f, start=0.0, dur=None):
    cmd = ['ffmpeg', '-v', 'error', '-ss', str(start)] + (['-t', str(dur)] if dur else []) + ['-i', os.path.join(HERE, 'snd', f), '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-']
    return np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).copy()
def fade(x, fi=0.005, fo=0.05):
    n = len(x); e = np.ones(n, np.float32); a, b = int(fi * SR), int(fo * SR)
    if a: e[:a] = np.linspace(0, 1, a)
    if b: e[-b:] = np.minimum(e[-b:], np.linspace(1, 0, b))
    return x * e[:, None]
def db(g): return 10 ** (g / 20)
def place(bus, x, t, g=0.0):
    i = int(t * SR); L = min(len(x), N - i); bus[i:i + L] += x[:L] * db(g)
def st(m): return np.stack([m, m], 1).astype(np.float32)
def sq(f, dur, duty=0.5): x = np.arange(int(dur * SR)) / SR; return np.where((x * f) % 1 < duty, 1.0, -1.0)

def blip(f0, f1, dur, amp=0.25):
    x = np.arange(int(dur * SR)) / SR; f = np.linspace(f0, f1, len(x)); ph = np.cumsum(f) / SR
    return st(np.where(ph % 1 < 0.5, 1.0, -1.0) * np.exp(-x * 6) * amp * np.minimum(1, x / 0.003))
def horn(f, dur, amp=0.22):
    x = np.arange(int(dur * SR)) / SR; s = (2 * ((x * f) % 1) - 1) + 0.6 * (2 * ((x * f * 1.26) % 1) - 1)
    return st(s * amp * np.minimum(1, x / 0.01) * np.minimum(1, (dur - x) / 0.03))
def ping(amp=0.5, seed=0):
    x = np.arange(int(0.9 * SR)) / SR; r = np.random.default_rng(seed)
    s = sum(np.sin(2 * np.pi * f * x) * g for f, g in ((1760, 1), (2637, 0.6), (3520, 0.3))) * np.exp(-x * 7)
    s += r.normal(0, 1, len(x)) * np.exp(-x * 60) * 0.5
    sw = np.sin(2 * np.pi * np.cumsum(np.linspace(300, 1400, len(x))) / SR) * np.exp(-x * 10) * 0.4   # "bwong" of the bubble
    return st((s + sw) * amp)
def whoosh(dur=0.6, amp=0.5, rising=False):
    x = np.arange(int(dur * SR)) / SR; n = np.random.default_rng(2).normal(0, 1, len(x))
    k = np.exp(-np.linspace(0, 1, 64) ** 2 * 6); n = np.convolve(n, k / k.sum(), 'same')
    env = np.sin(np.pi * x / dur) ** 2
    return st(n * env * amp * 3)
def thud(amp=0.8):
    x = np.arange(int(0.35 * SR)) / SR
    return st(np.sin(2 * np.pi * (60 + 80 * np.exp(-x * 20)) * x) * np.exp(-x * 12) * amp)

def sfx():
    b = np.zeros((N, 2), np.float32)
    place(b, horn(480, 0.12), 2.62, -10); place(b, horn(480, 0.16), 2.80, -10)              # scooter "beep-beep"
    for h, hs in ((HIT1, 0.0), (HIT2, 0.9)):
        place(b, thud(), h, -4)
        place(b, fade(load('s_scrape.mp3', 0.04, 0.55), 0.003, 0.2), h, -6)
        place(b, fade(load('s_hurt.mp3', hs, 0.32), 0.002, 0.06), h + 0.02, -3)               # 8-bit "lose a heart"
    place(b, whoosh(0.35, 0.25), 4.98, -10)                                                    # door swings open
    place(b, fade(load('s_powerup.mp3', 0.0, 0.95), 0.002, 0.15), PICK - 0.02, 0)
    place(b, whoosh(0.5, 0.35), PICK - 0.1, -8)
    for k, t in enumerate((PICK + 0.30, PICK + 0.45)): place(b, blip(880 + 220 * k, 1320 + 330 * k, 0.12), t, -6)   # hearts refill
    place(b, horn(380, 0.30), 10.15, -9)                                                       # taxi honk
    place(b, ping(0.5, 3), HIT3, -3); place(b, thud(0.4), HIT3, -10)
    place(b, ping(0.45, 4), HIT4, -4); place(b, thud(0.6), HIT4, -8)
    for t in (0.15, 0.65, PICK + 0.05, 11.35, 11.6, DONE): place(b, blip(660, 990, 0.06, 0.15), t, -12)   # text pops
    for i in range(3): place(b, blip(1046 + 260 * i, 1568 + 260 * i, 0.10, 0.2), 15.15 + 0.15 * i, -8)    # stars
    place(b, fade(load('s_complete.mp3', 0.0), 0.002, 0.3), DONE + 0.02, -2)
    place(b, whoosh(0.6, 0.4), IRIS, -6)
    return b

def music():
    m = np.zeros((N, 2), np.float32)
    a = fade(load('m_level1.mp3', 0.0, PICK + 0.12), 0.01, 0.12); place(m, a, 0.0)
    b_ = fade(load('m_level2.mp3', 0.0, 8.3), 0.01, 0.6); place(m, b_, PICK + 0.05)
    t = np.arange(N) / SR; g = np.zeros(N, np.float32)
    for c, w, d in ((HIT1, 0.25, -6), (HIT2, 0.25, -6), (HIT3, 0.2, -4), (HIT4, 0.2, -4)): g += d * np.exp(-((t - c) / w) ** 2)
    g += np.interp(t, [DONE - 0.3, DONE + 0.2], [0, -30]) * (t > DONE - 0.3)                   # duck out under the jingle
    return m * db(g)[:, None]

def lufs(x):
    p = os.path.join(HERE, 'final', '_l.wav'); wav(p, x)
    out = subprocess.run(['ffmpeg', '-hide_banner', '-i', p, '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr
    os.remove(p); return float([l for l in out.splitlines() if 'I:' in l][-1].split('I:')[1].split('LUFS')[0])
def wav(p, x):
    with wave.open(p, 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(x, -1, 1) * 32767).astype('<i2').tobytes())

def mix(music_db=-19.0, target=-16.5, music_cut=-12.0, sfx_cut=-6.0):   # v3 music: quarter of v1; v4 effects: half
    """levels are set on the reference mix (music at music_db, approved loudness), then the music bed alone is cut by
    music_cut dB with the same overall gains, so the effects stay exactly where they were (v3: game music at half)"""
    S, M = sfx(), music(); M = M * db(music_db - lufs(M))
    R = S + M; g1 = db(-14 - lufs(R)); Y = np.tanh(R * g1 * 1.1) / 1.1; g2 = db(target - lufs(Y))
    X = np.tanh((S * db(sfx_cut) + M * db(music_cut)) * g1 * 1.1) / 1.1 * g2
    pk = np.abs(X).max()
    if pk > 0.89: X *= 0.89 / pk
    print(f'final {lufs(X):.1f} LUFS, peak {20 * np.log10(np.abs(X).max()):.1f} dB'); return X

if __name__ == '__main__':
    os.makedirs(os.path.join(HERE, 'final'), exist_ok=True); wav(os.path.join(HERE, 'final', '_audio.wav'), mix())
