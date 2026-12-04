"""Key-fob unlock flash for clip 2: the tail lights start OFF (dimmed), flash ON twice in sync with the unlock
chirp, then go off again. Lamp = very bright warm-red pixels on the car's rear (cores) plus their halo; off = dimmed
to a dark red lens, on = the original lit lamp plus a red bloom and a soft red spill on the wet ground."""
import numpy as np
from PIL import Image, ImageFilter
def _img(a): return Image.fromarray(np.clip(a * 255, 0, 255).astype('uint8'))
def _arr(im): return np.asarray(im, np.float32) / 255
def masks(f):
    r, g, b = f[..., 0], f[..., 1], f[..., 2]
    core = ((r > 225) & (g > 70) & (g < 0.78 * r) & (b < 0.75 * g + 40)).astype(np.float32)
    band = np.zeros_like(core); band[950:1250, :760] = 1          # tail lights only; the terminal lights above stay untouched
    core *= band
    lens = _arr(_img(core).filter(ImageFilter.MaxFilter(7)).filter(ImageFilter.GaussianBlur(2)))   # whole lit lens area
    bloom = _arr(_img(core).filter(ImageFilter.GaussianBlur(14)))
    return core, np.clip(lens * 1.6, 0, 1), bloom
def flash(f, on):
    """on: 0 = lamps off, 1 = lamps fully on (original + glow)"""
    core, lens, bloom = masks(f)
    off = f * (1 - lens[..., None]) + lens[..., None] * f * np.array([0.30, 0.10, 0.10], np.float32)  # dark red lens, texture kept
    out = off * (1 - on) + f * on
    red = np.array([255, 45, 30], np.float32)
    H, W = core.shape; ys, xs = np.nonzero(core)
    if len(ys) and on > 0.01:
        yy, xx = np.mgrid[0:H, 0:W]
        spill = np.exp(-(((xx - xs.mean()) / 420) ** 2 + ((yy - (ys.max() + 280)) / 240) ** 2)).astype(np.float32) * (yy > ys.max() + 80)
        out = out + on * (bloom[..., None] * red * 0.9 + spill[..., None] * red * 0.10)   # tight glow, little haze
    return np.clip(out, 0, 255)
