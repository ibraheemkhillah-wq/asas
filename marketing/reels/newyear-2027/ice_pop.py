"""Make an ice sculpture in a still stand out (used for the post and the cover).
mask = Canva background removal of the sculpture's crop, pasted at (x0, y0)."""
from PIL import Image, ImageFilter, ImageEnhance, ImageChops
import frames as Fm

def pop(bg, mask_path, x0, y0, glints=()):
    """Navy contact shadow, thin cool-blue edge, a glow in the ice's own colours (orange round the $, blue round
    the digits), crisper/brighter ice, a bright white rim on the edges and a few white glints."""
    M = Image.new('L', bg.size, 0); M.paste(Image.open(mask_path).convert('L'), (x0, y0))
    src = bg.convert('RGB'); out = bg.copy()
    sh = Image.new('RGBA', bg.size, (12, 32, 60, 0))
    sh.putalpha(M.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(14)).point(lambda v: int(v * 0.6)))
    out.alpha_composite(sh, (0, 10))
    ol = Image.new('RGBA', bg.size, (20, 50, 90, 0))
    ol.putalpha(ImageChops.subtract(M.filter(ImageFilter.MaxFilter(7)), M).filter(ImageFilter.GaussianBlur(1.5)).point(lambda v: int(v * 0.5)))
    out.alpha_composite(ol)
    glow = ImageEnhance.Brightness(src).enhance(1.35).convert('RGBA')
    glow.putalpha(M.filter(ImageFilter.MaxFilter(15)).filter(ImageFilter.GaussianBlur(18)).point(lambda v: int(v * 0.55)))
    out.alpha_composite(glow)
    ice = ImageEnhance.Color(ImageEnhance.Contrast(src).enhance(1.18)).enhance(1.15)
    ice = ImageEnhance.Brightness(ice).enhance(1.06).filter(ImageFilter.UnsharpMask(radius=2, percent=80, threshold=2)).convert('RGBA')
    ice.putalpha(M); out.alpha_composite(ice)
    rim = ImageChops.subtract(M, M.filter(ImageFilter.MinFilter(5))).filter(ImageFilter.GaussianBlur(1.2))
    R = Image.new('RGBA', bg.size, (255, 255, 255, 0)); R.putalpha(rim); out.alpha_composite(R)
    for x, y, s in glints:
        for k, a, bl in ((s, 120, 4), (s * 0.55, 255, 1)):
            L = Image.new('RGBA', bg.size, (0, 0, 0, 0)); Fm.sparkle(L, x, y, k, (255, 255, 255))
            L.putalpha(L.split()[3].point(lambda v, a=a: v * a // 255).filter(ImageFilter.GaussianBlur(bl))); out.alpha_composite(L)
    return out
