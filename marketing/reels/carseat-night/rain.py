"""Light night rain added in the edit (Kling left the scene wet but without falling rain).
Three depth layers of thin slanted streaks; each streak is brighter where the frame behind it is bright,
so drops catch the street lights like real rain. usage: python3 rain.py in.mp4 out.mp4 [density]"""
import sys, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
W, H, FPS = 1080, 1920, 24

class Rain:
    def __init__(self, density=1.0, seed=7, angle=0.12):
        r = np.random.default_rng(seed); self.angle = angle
        # (count, length px, speed px/s, width, opacity, blur)
        self.layers = []
        for n, L, v, w, a, b in ((int(170 * density), 34, 1700, 1, 0.22, 0.6),     # far: small, faint
                                 (int(90 * density), 70, 2600, 2, 0.30, 1.0),       # mid
                                 (int(22 * density), 150, 3800, 3, 0.34, 2.2)):     # near: long, soft
            self.layers.append(dict(x=r.uniform(-200, W + 200, n), y=r.uniform(0, H, n), ph=r.uniform(0, 1, n),
                                    L=L, v=v, w=w, a=a, b=b))

    def mask(self, t):
        out = np.zeros((H, W), np.float32)
        for ly in self.layers:
            m = Image.new('L', (W, H), 0); d = ImageDraw.Draw(m)
            y = (ly['y'] + ly['v'] * t) % (H + ly['L']) - ly['L']
            x = ly['x'] + y * self.angle
            for xi, yi, p in zip(x, y, ly['ph']):
                k = 0.6 + 0.4 * np.sin(p * 6.28 + t * 9)             # gentle shimmer per drop
                d.line([(xi, yi), (xi - ly['L'] * self.angle, yi - ly['L'])], fill=int(255 * ly['a'] * k), width=ly['w'])
            if ly['b']: m = m.filter(ImageFilter.GaussianBlur(ly['b']))
            out = np.maximum(out, np.asarray(m, np.float32) / 255)
        return out

    def apply(self, frame, t):
        f = frame.astype(np.float32)
        lum = f.mean(2) / 255
        glow = np.asarray(Image.fromarray((lum * 255).astype('uint8')).filter(ImageFilter.GaussianBlur(40)), np.float32) / 255
        m = self.mask(t) * (0.45 + 1.6 * glow)[..., None].squeeze(-1)        # drops show against lights, fade in the dark
        col = np.array([255, 232, 196], np.float32)                           # warm street-light tint
        return np.clip(f + m[..., None] * (col - f * 0.35), 0, 255).astype(np.uint8)

def process(src, dst, density=1.0):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', src, '-vf', f'fps={FPS},scale={W}:{H}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'],
                         capture_output=True, check=True).stdout
    F = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3); R = Rain(density)
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-profile:v', 'high', '-level:v', '4.1', '-pix_fmt', 'yuv420p', '-crf', '15', '-preset', 'slow',
                          '-movflags', '+faststart', dst], stdin=subprocess.PIPE)
    for i, fr in enumerate(F): p.stdin.write(R.apply(fr, i / FPS).tobytes())
    p.stdin.close(); p.wait()

if __name__ == '__main__':
    process(sys.argv[1], sys.argv[2], float(sys.argv[3]) if len(sys.argv) > 3 else 1.0)
