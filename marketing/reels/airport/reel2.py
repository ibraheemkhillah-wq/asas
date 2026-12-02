"""Airport reel 2 «لوحة الوصول» — full edit (20 s, 24 fps, 1080x1920), three music versions.
  0.00– 7.50  animated ARRIVALS board (board_anim.py), dissolves into the hall
  7.25–10.00  Kling 1: traveller walks, READY board behind him
 10.00–12.00  Kling 2: doors open to the red i20 (door whoosh, unlock beep-beep)
 12.00–14.50  Kling 3: key handover, first 2 s slowed to 80 % (key jingle)
 14.50–16.85  Kling 4: the car drives away, dissolves into
 16.50–20.00  end card (endcard.py) over a blurred last frame of Kling 4
Sound: board flaps/ding/chime + Epidemic SFX + one music bed per version, ridden under the key moments,
music at -26 LUFS inside a -14 LUFS mix, soft limiter.
usage: python3 reel2.py            -> final/CALLRENT-airport-board-{A,B,C}.mp4"""
import os, sys, subprocess, wave
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); os.chdir(HERE)
import numpy as np
from PIL import Image
import board_anim as BA, endcard as EC, sb2 as Q
FPS = 24; W, H = 1080, 1920; SR = 48000
BA.FPS = FPS
BK = 1.25                                   # board played 25 % slower
BD = BA.DUR * BK                            # 9.375 s
T1 = BD - 0.25                              # clip 1 (dissolve in over 0.25 s)
T2 = T1 + 2.75                              # clip 2 doors
T3 = T2 + 2.0                               # clip 3 key, real speed
T4 = T3 + 2.0                               # clip 4 drive away
T5 = T4 + 2.0                               # end card (0.35 s dissolve)
DUR = T5 + 3.5
READY = BA.READY_T * BK
MUSIC_LUFS = -26.0                          # half the earlier level (-20)

def clip_frames(path, t0, t1):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(t0), '-t', str(t1 - t0 + 0.2), '-i', path, '-vf', f'fps={FPS},scale={W}:{H}',
                          '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)
C1 = clip_frames('clips2/1-walk.mp4', 0.0, 2.8)
import lights2
C2 = np.stack([lights2.fix(f.astype(np.float32)).astype(np.uint8) for f in clip_frames('clips2/2-doors.mp4', 0.3, 2.35)])
C3 = clip_frames('clips2/3-key.mp4', 0.0, 2.05)
C4 = clip_frames('clips2/4-drive.mp4', 2.0, 4.4)
EC.BG = Q.bright_bg(Image.fromarray(C4[min(len(C4) - 1, int(2.35 * FPS))]).convert('RGBA'), 150)

def at(F, s):                                             # frame at source time s, blended between neighbours
    x = s * FPS; i = int(np.clip(np.floor(x), 0, len(F) - 1)); j = min(i + 1, len(F) - 1); f = x - np.floor(x)
    if f < 0.02 or i == j: return F[i].astype(np.float32)
    return F[i] * (1 - f) + F[j] * f

def ease(x): x = min(max(x, 0.0), 1.0); return x * x * (3 - 2 * x)
def frame(t):
    if t < T1: return np.asarray(BA.frame(t / BK), np.float32)
    if t < BD:
        a = ease((t - T1) / 0.25); return np.asarray(BA.frame(t / BK), np.float32) * (1 - a) + at(C1, t - T1) * a
    if t < T2: return at(C1, t - T1)
    if t < T3: return at(C2, t - T2)
    if t < T4: return at(C3, t - T3)
    if t < T5: return at(C4, t - T4)
    e = np.asarray(EC.frame(t - T5), np.float32)
    if t < T5 + 0.35:
        a = ease((t - T5) / 0.35); return at(C4, t - T4) * (1 - a) + e * a
    return e

# ---------------- sound ----------------
def load(path, start=0.0, dur=None, rate=SR):
    cmd = ['ffmpeg', '-v', 'error', '-ss', str(start)] + (['-t', str(dur)] if dur else []) + ['-i', path, '-ac', '2', '-ar', str(rate), '-f', 'f32le', '-']
    return np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).copy()
def fade(x, fi=0.02, fo=0.05):
    n = len(x); e = np.ones(n, np.float32)
    a = int(fi * SR); b = int(fo * SR)
    if a: e[:a] = np.linspace(0, 1, a)
    if b: e[-b:] = np.minimum(e[-b:], np.linspace(1, 0, b))
    return x * e[:, None]
def db(g): return 10 ** (g / 20)
N = int(DUR * SR)
def place(bus, x, t, gain_db=0.0):
    i = int(t * SR); L = min(len(x), N - i); bus[i:i + L] += x[:L] * db(gain_db)

def sfx_bus(click_gain=1.0):
    b = np.zeros((N, 2), np.float32)
    bw = BA.soundtrack(BK, click_gain, BA.soundtrack_scale(BK)); place(b, bw, 0.0, 0.0)   # flaps, ding, chime (slowed board)
    place(b, fade(load('snd2/s_suitcase.mp3', 1.6, 2.9), 0.25, 0.3), T1, -9)            # wheels on the hall floor
    place(b, fade(load('snd2/s_suitcase.mp3', 4.6, 2.0), 0.1, 0.5), T2, -15)            # wheels outside, softer
    place(b, fade(load('snd2/s_door.mp3', 0.05, 1.6), 0.01, 0.4), T2 - 0.15, -7)        # glass door slides open
    beep = fade(load('snd2/s_unlock.mp3', 2.85, 0.35), 0.005, 0.08)
    place(b, beep, T2 + 0.85, -6); place(b, beep, T2 + 1.68, -6)                        # one beep per indicator flash
    place(b, fade(load('snd2/s_keys.mp3', 0.0, 1.1), 0.01, 0.2), T3 + 1.45, -2)         # key lands in his hand
    place(b, fade(load('snd2/s_driveaway.mp3', 4.4, 2.9), 0.15, 1.0), T4 - 0.15, -9)    # car pulls away
    ew = EC.soundtrack(); place(b, ew, T5, -1)                                           # end-card taps + hit
    return b

MUSIC = {  # file, source start (s), note
    'A': ('snd2/m_A_cinematic.mp3', 74.3, 'Epic Cinematic Hopeful (ending aligned to the logo)'),
    'B': ('snd2/m_B_funk.mp3', 9.0 - BA.READY_T * BK, 'Soul Funk Rock Guitar (groove kicks in on READY)'),
    'C': ('snd2/m_C_pulse.mp3', 0.0, 'Cinematic Bass Pulses, minimal (filter opens on READY)'),
}
def ride():
    """music level automation (dB): low under the flap clatter, up on READY, dipped under the key moments"""
    t = np.arange(N) / SR; g = np.full(N, 0.0, np.float32)
    g += np.where(t < READY, -5.0, 0.0)
    g += np.interp(t, [READY - 0.05, READY + 0.4], [0, 1.5]) * (t < READY + 1.6)
    for c, w, d in ((T2 + 1.25, 0.7, -3), (T3 + 1.6, 0.8, -4), (BA.LAND_T * BK, 0.6, -2)):
        g += d * np.exp(-((t - c) / w) ** 2)
    g += np.interp(t, [0, 0.6], [-14, 0]) * (t < 0.6)
    g += np.interp(t, [DUR - 0.8, DUR], [0, -18]) * (t > DUR - 0.8)
    return db(g)[:, None]

def music_bus(key):
    fn, st, _ = MUSIC[key]; m = load(fn, st, DUR + 0.1)
    if len(m) < N: m = np.concatenate([m, np.zeros((N - len(m), 2), np.float32)])
    m = m[:N]
    if key == 'C':                                          # low-pass sweep: muffled until READY, then fully open
        fn_, st_, _ = MUSIC[key]
        cmd = ['ffmpeg', '-v', 'error', '-ss', str(st_), '-t', str(DUR + 0.1), '-i', fn_, '-af', 'lowpass=f=700,lowpass=f=700', '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-']
        lp = np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).copy()
        lp = np.concatenate([lp, np.zeros((max(0, N - len(lp)), 2), np.float32)])[:N]
        k = np.clip((np.arange(N) / SR - (READY - 0.25)) / 0.3, 0, 1)[:, None]
        m = lp * (1 - k) + m * k
    return m * ride()

def lufs(x):
    p = '/tmp/claude-0/-home-user-asas/d21a85a7-6665-5900-89b1-ab98434bf7ea/scratchpad/_l.wav'; wav(p, x)
    out = subprocess.run(['ffmpeg', '-hide_banner', '-i', p, '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr
    return float([l for l in out.splitlines() if 'I:' in l][-1].split('I:')[1].split('LUFS')[0])
def wav(p, x):
    with wave.open(p, 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(x, -1, 1) * 32767).astype('<i2').tobytes())

def mix(key, S, S_ref=None):
    """levels are set on S_ref (full-level flap clicks) and then applied to S, so quieter clicks stay quieter"""
    R = S if S_ref is None else S_ref
    M = music_bus(key); Lm0 = lufs(M); gm = 1.0
    for _ in range(3):
        X = R + M * gm; Lt = lufs(X); fin = db(-14 - Lt)
        gm *= db(MUSIC_LUFS - (Lm0 + 20 * np.log10(gm * fin)))
    g1 = db(-14 - lufs(R + M * gm)); Y = np.tanh((R + M * gm) * g1 * 1.12) / 1.12; g2 = db(-14 - lufs(Y))
    X = np.tanh((S + M * gm) * g1 * 1.12) / 1.12 * g2              # soft limiter, same gains as the reference
    pk = np.abs(X).max()
    if pk > 0.89: X *= 0.89 / pk
    print(f'{key}: music {Lm0 + 20*np.log10(gm*db(-14-lufs(S+M*gm))):.1f} LUFS in mix, final {lufs(X):.1f} LUFS, peak {20*np.log10(np.abs(X).max()):.1f} dB')
    return X

def render_video(out):
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-profile:v', 'high', '-level:v', '4.1', '-pix_fmt', 'yuv420p', '-crf', '15', '-preset', 'slow', out],
                         stdin=subprocess.PIPE)
    for i in range(int(DUR * FPS)):
        p.stdin.write(np.clip(frame(i / FPS), 0, 255).astype(np.uint8).tobytes())
    p.stdin.close(); p.wait()

if __name__ == '__main__':
    os.makedirs('final', exist_ok=True)
    vid = 'final/_reel2_video.mp4'
    if '--audio-only' not in sys.argv: render_video(vid)
    S_ref = sfx_bus(1.0); S = sfx_bus(0.5)                      # flap clatter at half level (-6 dB)
    for k in (sys.argv[1:] if len(sys.argv) > 1 and sys.argv[1] in MUSIC else MUSIC):
        a = f'final/_reel2_{k}.wav'; wav(a, mix(k, S, S_ref))
        out = f'final/CALLRENT-airport-board-{k}-v3.mp4'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', vid, '-i', a, '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k', '-ar', '48000',
                        '-shortest', '-movflags', '+faststart', out], check=True)
        print(out)
