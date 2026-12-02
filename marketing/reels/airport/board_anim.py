"""Airport reel 2, shots 1–3 (0–7.5 s): animated ARRIVALS split-flap board over the blurred bright hall.
  0.0–2.0  all flights DELAYED, the ISTANBUL row spins and lands on LANDED (orange outline at 2.0)
  2.0–4.0  hold; hook «رحلات كثيرة… مؤجّلة»
  4.0–7.5  rows 3–6 flip; CALL&RENT · READY lands under Istanbul, green band + blinking dot,
           text «إلا رحلتك معنا… تبدأ الآن»
usage: python3 board_anim.py [out.mp4]"""
import os, sys, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import sb as S, sb2 as Q
B = S.B; W, H = S.W, S.H; OR = B.ORANGE
FPS = 30; DUR = 7.5
AMBER, RED_, GREEN = S.AMBER, S.RED_, S.GREEN
TW, TH, G = S.TW_, S.TH_, S.GAPC
NC = (10, 8)
MONO = '/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf'
BW = sum(NC) * TW + (sum(NC) - 1) * 3 + G + 60; BH = 150 + 6 * (TH + 16) + 30
HX = [30, 30 + NC[0] * (TW + 3) + G]
ROWY = [142 + r * (TH + 16) for r in range(6)]
rng = np.random.default_rng(7)
ABC = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'

def ease(x): x = min(max(x, 0.0), 1.0); return x * x * (3 - 2 * x)

# ---------- cached tiles ----------
_tc = {}
def tile(ch, col, flip=0.0):
    k = (ch, col, round(flip, 1))
    if k not in _tc: _tc[k] = S.tile(ch, col, flip)
    return _tc[k]
_gc = {}
def gtile(ch, fg):
    k = (ch, fg)
    if k not in _gc: _gc[k] = Q.tile2(ch, fg, (34, 110, 66), (24, 92, 54))
    return _gc[k]

# ---------- board content ----------
A_ROWS = [('LONDON', 'DELAYED'), ('ISTANBUL', 'LANDED'), ('DUBAI', 'DELAYED'), ('PARIS', 'DELAYED'), ('BERLIN', 'DELAYED'), ('ROME', 'DELAYED')]
B_ROWS = [('LONDON', 'DELAYED'), ('ISTANBUL', 'LANDED'), ('CALL&RENT', 'READY'), ('DUBAI', 'DELAYED'), ('PARIS', 'DELAYED'), ('BERLIN', 'DELAYED')]

class Cell:
    """one flap: shows `old`, spins from t0, lands on `new` at t1"""
    def __init__(self, old, new, t0, t1):
        self.old, self.new, self.t0, self.t1 = old, new, t0, t1
        self.seq = [ABC[int(i)] for i in rng.integers(0, 26, 400)]
    def at(self, t):
        if t < self.t0: return self.old, 0.0
        if t >= self.t1: return self.new, 0.0
        i = int((t - self.t0) * FPS * 0.75); f = ((t - self.t0) * FPS * 0.75) % 1
        return self.seq[i % 400], 0.85 * (1 - f)

def pad(s, n): return s.ljust(n)[:n]
cells = []                                  # cells[r][c] = list of Cell per column group
for r in range(6):
    row = []
    for ci in range(2):
        n = NC[ci]; a = pad(A_ROWS[r][ci], n); b = pad(B_ROWS[r][ci], n); cs = []
        for k in range(n):
            # intro cascade: every tile spins briefly at the start and lands on its row A text
            t0 = 0.0; t1 = 0.12 + 0.025 * k + 0.05 * r + float(rng.random()) * 0.12
            if r == 1:                                   # ISTANBUL row: spins until it lands
                t1 = (0.85 + 0.04 * k if ci == 0 else 1.45 + 0.06 * k) + float(rng.random()) * 0.05
            c1 = Cell(' ', a[k], t0, t1)
            c2 = None
            if r >= 2:                                   # second change at 4.0 s
                t2 = 4.0 + 0.04 * (r - 2) + 0.01 * k
                t3 = (4.35 + 0.035 * k if r == 2 else 4.45 + 0.07 * (r - 2) + 0.03 * k) + float(rng.random()) * 0.06
                if a[k] != b[k] or r == 2: c2 = Cell(a[k], b[k], t2, t3)
            cs.append((c1, c2))
        row.append(cs)
    cells.append(row)
LAND_T = max(c[0].t1 for c in cells[1][1])           # the moment LANDED completes
READY_T = max(c[1].t1 for c in cells[2][0] + cells[2][1] if c[1])
print(f'LANDED at {LAND_T:.2f}s, READY at {READY_T:.2f}s')

def colour(r, ci, ch_row_b, t, landed=True):
    if ci == 0: return (255, 255, 255) if r == 1 and t >= LAND_T else AMBER
    status = (B_ROWS if ch_row_b else A_ROWS)[r][1]
    return GREEN if status in ('LANDED', 'READY') and landed else RED_

def render_board(t):
    b = Image.new('RGBA', (BW, BH), (10, 11, 13, 255)); d = ImageDraw.Draw(b)
    d.rectangle((0, 0, BW - 1, BH - 1), outline=(60, 62, 68), width=4)
    d.text((30, 56), '✈ ARRIVALS', font=ImageFont.truetype(MONO, 44), fill=AMBER, anchor='lm')
    d.text((BW - 30, 58), 'الوصول', font=S.F(B.AR_BLACK, 46), fill=AMBER, anchor='rm', direction='rtl', language='ar')
    for lbl, xx in zip(('FROM', 'STATUS'), HX): d.text((xx, 116), lbl, font=ImageFont.truetype(MONO, 24), fill=(150, 150, 150), anchor='lm')
    # Istanbul outline (pops in when LANDED completes)
    oa = ease((t - LAND_T) / 0.12)
    if oa > 0:
        y = ROWY[1]; ov = Image.new('RGBA', b.size, (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
        od.rounded_rectangle((14, y - 10, BW - 14, y + TH + 10), radius=10, fill=(40, 30, 14, int(255 * oa)), outline=OR + (int(255 * oa),), width=5)
        b.alpha_composite(ov)
    band = ease((t - READY_T - 0.05) / 0.15)
    if band > 0:
        y = ROWY[2]; ov = Image.new('RGBA', b.size, (0, 0, 0, 0))
        ImageDraw.Draw(ov).rounded_rectangle((8, y - 10, BW - 8, y + TH + 10), radius=8, fill=(16, 70, 40, int(255 * band)))
        b.alpha_composite(ov)
    for r in range(6):
        for ci in range(2):
            for k, (c1, c2) in enumerate(cells[r][ci]):
                if c2 and t >= c2.t0: ch, fl = c2.at(t); rb = True
                else: ch, fl = c1.at(t); rb = False
                x = HX[ci] + k * (TW + 3); y = ROWY[r]
                if r == 2 and band > 0 and fl == 0:
                    gt = gtile(ch, (255, 255, 255) if ci == 0 else (120, 255, 170))
                    if band < 1:
                        nt = tile(ch, colour(r, ci, rb, t)); b.alpha_composite(Image.blend(nt, gt, band), (x, y))
                    else: b.alpha_composite(gt, (x, y))
                else:
                    b.alpha_composite(tile(ch, colour(r, ci, rb, t, fl == 0 and t >= (c2.t1 if rb else c1.t1)), fl), (x, y))
    if band >= 1:                                         # blinking dot
        ph = (t - READY_T) % 0.6
        if ph < 0.38:
            y = ROWY[2]; cx = BW - 34; cy = y + TH // 2; gl = Image.new('RGBA', b.size, (0, 0, 0, 0))
            ImageDraw.Draw(gl).ellipse((cx - 22, cy - 22, cx + 22, cy + 22), fill=(90, 255, 150, 220)); b.alpha_composite(gl.filter(ImageFilter.GaussianBlur(8)))
            ImageDraw.Draw(b).ellipse((cx - 11, cy - 11, cx + 11, cy + 11), fill=(170, 255, 200))
    return b

# ---------- static layers ----------
hall = Q.img('hall')
BG = Q.bright_bg(hall)
SC = (W - 50) / BW; BOX = (int(BW * SC), int(BH * SC)); BX = (W - BOX[0]) // 2; BY = 640
shadow = Image.new('RGBA', (W, H), (0, 0, 0, 0)); shadow.alpha_composite(Image.new('RGBA', BOX, (0, 0, 0, 120)), (BX, BY + 18))
BG.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(24)))

PANEL = (16, 38, 66)
def panel_text(lines, pad_x=56, pad_y=34, alpha=228):
    """lines: (text, cy, size, colour) — drawn on a rounded navy panel for contrast on any background"""
    L = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L); boxes = []
    for t, cy, sz, col in lines:
        f = S.F(B.AR_BLACK, sz); bb = d.textbbox((W / 2, cy), t, font=f, anchor='mm', direction='rtl', language='ar'); boxes.append(bb)
    x0 = min(b[0] for b in boxes) - pad_x; x1 = max(b[2] for b in boxes) + pad_x
    y0 = min(b[1] for b in boxes) - pad_y; y1 = max(b[3] for b in boxes) + pad_y
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((x0, y0 + 12, x1, y1 + 12), radius=34, fill=(0, 0, 0, 90))
    L.alpha_composite(sh.filter(ImageFilter.GaussianBlur(18)))
    ImageDraw.Draw(L).rounded_rectangle((x0, y0, x1, y1), radius=34, fill=PANEL + (alpha,))
    d = ImageDraw.Draw(L)
    for t, cy, sz, col in lines:
        if col is not None: d.text((W / 2, cy), t, font=S.F(B.AR_BLACK, sz), fill=col + (255,), anchor='mm', direction='rtl', language='ar')
    return L
BRIGHT_OR = (255, 150, 82)

def text_layer(lines):
    L = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    for t, cy, sz, col in lines: Q.ink(L, t, cy, sz, col)
    return L
HOOK = panel_text([('رحلات كثيرة… مؤجّلة', 360, 80, (255, 255, 255))])
CLOSE = panel_text([('إلا رحلتك معنا', 330, 82, (255, 255, 255)), ('تبدأ الآن', 452, 104, BRIGHT_OR)])

def frame(t):
    fr = BG.copy()
    fr.alpha_composite(render_board(t).resize(BOX, Image.LANCZOS), (BX, BY))
    z = 1.0 + 0.06 * ease(t / DUR) + 0.015 * ease((t - READY_T) / 0.35) * (1 - ease((t - READY_T - 0.35) / 1.2))
    if z > 1.0001:                                        # slow push-in + a small punch on READY
        w, h = int(W / z), int(H / z); x0 = (W - w) // 2; y0 = int((BY + BOX[1] / 2) * (1 - 1 / z))
        fr = fr.crop((x0, y0, x0 + w, y0 + h)).resize((W, H), Image.LANCZOS)
    ha = ease(t / 0.25) * (1 - ease((t - 4.0) / 0.25))
    if ha > 0: fr.alpha_composite(Image.fromarray((np.asarray(HOOK) * np.array([1, 1, 1, ha])).astype('uint8'), 'RGBA'))
    ca = ease((t - READY_T - 0.05) / 0.3)
    if ca > 0:
        L = Image.fromarray((np.asarray(CLOSE) * np.array([1, 1, 1, ca])).astype('uint8'), 'RGBA')
        dy = int(30 * (1 - ca)); fr.alpha_composite(L, (0, dy)) if dy == 0 else fr.alpha_composite(L.crop((0, 0, W, H - dy)), (0, dy))
    return fr.convert('RGB')

SR = 48000
def soundtrack(K=1.0, click_gain=1.0, scale=None):
    """split-flap clatter from the real flip events, a 'ding' on LANDED and a rising chime on READY.
    click_gain scales only the flap clatter; scale fixes the output gain (default: peak-normalised)"""
    n = int(DUR * K * SR); a = np.zeros(n, np.float32); r = np.random.default_rng(11)
    def click(t, amp, low=False):
        i = int(t * K * SR); L = int(SR * (0.012 if low else 0.006))
        if i + L >= n: return
        env = np.exp(-np.linspace(0, 7 if low else 9, L)); nz = r.normal(0, 1, L)
        if low: nz = np.convolve(nz, np.ones(6) / 6, 'same')
        a[i:i + L] += (nz * env * amp * click_gain).astype(np.float32)
    for row in cells:
        for grp in row:
            for c1, c2 in grp:
                for c in (c1, c2):
                    if c is None: continue
                    k = c.t0
                    while k < c.t1: click(k + r.random() * 0.01, 0.05); k += 1 / (FPS * 0.75)
                    click(c.t1, 0.16, low=True)                       # the flap lands
    def tone(t, freqs, dur, amp):
        i = int(t * K * SR); L = int(dur * SR); tt = np.arange(L) / SR
        w = sum(np.sin(2 * np.pi * f * tt) * g for f, g in freqs) * np.exp(-tt * 3.2) * np.minimum(1, tt / 0.004)
        a[i:i + L] += (w * amp)[:max(0, min(L, n - i))].astype(np.float32)
    tone(LAND_T + 0.02, [(1318.5, 1), (2637, .25), (3955, .08)], 1.6, 0.22)          # ding
    tone(READY_T + 0.02, [(784, 1), (1568, .2)], 1.2, 0.2)                            # chime: two rising notes
    tone(READY_T + 0.16, [(1174.7, 1), (2349, .2)], 1.8, 0.2)
    a = np.tanh(a * 1.4) / np.tanh(1.4); a *= scale if scale else 0.9 / max(1e-6, np.abs(a).max())
    return np.stack([a, a], 1)

def soundtrack_scale(K=1.0):
    a = soundtrack(K, 1.0, 1.0); return 0.9 / max(1e-6, np.abs(a).max())

def render(out):
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-profile:v', 'high', '-level:v', '4.1', '-pix_fmt', 'yuv420p', '-crf', '15', '-preset', 'slow',
                          '-movflags', '+faststart', out], stdin=subprocess.PIPE)
    for i in range(int(DUR * FPS)):
        p.stdin.write(frame(i / FPS).tobytes())
    p.stdin.close(); p.wait()
    wav = out[:-4] + '.wav'; import wave
    au = (soundtrack() * 32767).astype('<i2')
    with wave.open(wav, 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(au.tobytes())
    tmp = out[:-4] + '-av.mp4'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', out, '-i', wav, '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', tmp], check=True)
    os.replace(tmp, out); return out

if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'final', 'board-shots-1-3.mp4')
    os.makedirs(os.path.dirname(out), exist_ok=True)
    print(render(out))
