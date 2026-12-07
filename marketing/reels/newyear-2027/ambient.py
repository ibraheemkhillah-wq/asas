"""Ambient life added in code to the locked-off office clips (0–3): the Turkish flag on the facade ripples,
the ferry on the Bosphorus drifts slowly left. Uses one global clock so the motion carries on across cuts.
usage: python3 ambient.py in.mp4 out.mp4 [t0]   (t0 = reel time at the clip's first frame)"""
import sys, subprocess, numpy as np

# measured on the 1080x1920 office frames
FLAG = (684, 712, 846, 948)          # x0, y0, x1, y1 (bottom stops above the railing and the tree)
FERRY = (842, 608, 990, 662)         # box around the ferry
FERRY_SPEED = 3.0
MARGIN = 90                          # room to the left of the box for the drift (~30 s at 3 px/s)                    # px / s toward the left
SRC_WATER_DX = -170                  # water used to fill behind the ferry is taken this far to the left

def bilinear(img, xs, ys):
    h, w = img.shape[:2]
    xs = np.clip(xs, 0, w - 1.001); ys = np.clip(ys, 0, h - 1.001)
    x0 = xs.astype(int); y0 = ys.astype(int); fx = (xs - x0)[..., None]; fy = (ys - y0)[..., None]
    a = img[y0, x0]; b = img[y0, x0 + 1]; c = img[y0 + 1, x0]; d = img[y0 + 1, x0 + 1]
    return (a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy

def flag(fr, t):
    x0, y0, x1, y1 = FLAG; pad = 8
    X0, X1 = x0 - pad, x1 + pad
    reg = fr[y0:y1, X0:X1].astype(np.float32)
    H, Wd = reg.shape[:2]
    yy, xx = np.mgrid[0:H, 0:Wd].astype(np.float32)
    s = (yy / H) ** 1.3                                    # top edge is fixed to the wall, the bottom moves most
    ph = 2 * np.pi * (xx / 95.0 - 0.55 * t) + 0.9 * np.sin(2 * np.pi * (yy / 260.0 - 0.21 * t))
    dx = 3.2 * s * np.sin(ph); dy = 1.2 * s * np.cos(ph)
    warped = bilinear(reg, xx + dx, yy + dy)
    shade = 1.0 + 0.075 * s * np.cos(ph)                   # soft light on the folds
    warped = np.clip(warped * shade[..., None], 0, 255)
    m = np.ones((H, Wd), np.float32)                         # feathered mask so the edit never shows a seam
    ramp = np.clip(np.minimum(np.minimum(xx, Wd - 1 - xx), pad) / pad, 0, 1)
    m *= ramp; m *= np.clip((H - 1 - yy) / 14.0, 0, 1)
    fr[y0:y1, X0:X1] = (warped * m[..., None] + reg * (1 - m[..., None])).astype(np.uint8)

def ferry(fr, t, ref):
    x0, y0, x1, y1 = FERRY; off = FERRY_SPEED * t
    w, h = x1 - x0, y1 - y0
    # clean water plate: the water band to the left, copied over the ferry box (from the first frame of the clip)
    water = ref[y0:y1, x0 + SRC_WATER_DX:x1 + SRC_WATER_DX].astype(np.float32)
    boat = ref[y0:y1, x0:x1].astype(np.float32)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    feather = np.clip(np.minimum(np.minimum(xx, w - 1 - xx), np.minimum(yy, h - 1 - yy)) / 6.0, 0, 1)[..., None]
    plate = fr[y0:y1, x0 - MARGIN:x1 + 4].astype(np.float32)
    bg = plate.copy(); bg[:, MARGIN:MARGIN + w] = water * feather + plate[:, MARGIN:MARGIN + w] * (1 - feather)
    # boat shifted left by off (sub-pixel), pasted with its own soft edge
    sh = bilinear(np.pad(boat, ((0, 0), (0, 2), (0, 0)), mode='edge'), xx + (off % 1), yy)
    ix = MARGIN - min(int(off), MARGIN)
    out = bg.copy(); seg = out[:, ix:ix + w]
    out[:, ix:ix + w] = sh * feather + seg * (1 - feather)
    fr[y0:y1, x0 - MARGIN:x1 + 4] = np.clip(out, 0, 255).astype(np.uint8)

def run(src, dst, t0=0.0, fps=24):
    W, H = 1080, 1920
    dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', src, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(fps), '-i', '-',
                            '-i', src, '-map', '0:v', '-map', '1:a?', '-c:a', 'copy', '-c:v', 'libx264', '-crf', '12', '-preset', 'slow',
                            '-pix_fmt', 'yuv420p', '-movflags', '+faststart', dst], stdin=subprocess.PIPE)
    n = 0; ref = None
    while True:
        buf = dec.stdout.read(W * H * 3)
        if len(buf) < W * H * 3: break
        fr = np.frombuffer(buf, np.uint8).reshape(H, W, 3).copy()
        if ref is None: ref = fr.copy()
        t = t0 + n / fps
        ferry(fr, t, ref); flag(fr, t)
        enc.stdin.write(fr.tobytes()); n += 1
    enc.stdin.close(); enc.wait(); print(dst, n, 'frames')

if __name__ == '__main__':
    run(sys.argv[1], sys.argv[2], float(sys.argv[3]) if len(sys.argv) > 3 else 0.0)
