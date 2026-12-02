"""Clip 2 fix: the left indicator flashes in Kling's output but the right one stays dark.
Mirror the left lamp's glow onto the right headlight, frame by frame, at the same intensity."""
import numpy as np
from PIL import Image, ImageFilter
LBOX = (636, 1016, 756, 1082)          # left headlight (x0,y0,x1,y1) — the car is near-static in this clip
RBOX = (962, 1020, 1024, 1080)         # right headlight
def glow_mask(f):
    """warm 'on' pixels of the left lamp, relative to its unlit look"""
    x0, y0, x1, y1 = LBOX; h = f[y0:y1, x0:x1].astype(np.float32)
    w = np.clip((h[..., 0] - 170) / 60, 0, 1) * np.clip((h[..., 1] - 110) / 60, 0, 1) * np.clip((h[..., 0] - h[..., 2] - 45) / 40, 0, 1)
    return w
def fix(f):
    """f: HxWx3 float frame -> frame with the right lamp lit like the left one"""
    m = glow_mask(f)
    if m.sum() < 25: return f
    x0, y0, x1, y1 = RBOX
    mm = Image.fromarray((m[:, ::-1] * 255).astype('uint8')).resize((x1 - x0, y1 - y0), Image.BILINEAR)
    core = np.asarray(mm.filter(ImageFilter.GaussianBlur(1.2)), np.float32)[..., None] / 255
    halo = np.asarray(mm.filter(ImageFilter.GaussianBlur(6)), np.float32)[..., None] / 255
    out = f.copy(); reg = out[y0:y1, x0:x1]
    amber = np.array([255, 178, 70], np.float32); hot = np.array([255, 236, 190], np.float32)
    reg[:] = reg * (1 - core * 0.85) + (amber * 0.55 + hot * 0.45) * core * 0.85
    reg[:] = np.minimum(255, reg + amber * halo * 0.35)
    return out
