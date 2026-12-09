"""Adds the «وفّر معنا» section badge (crimson #C81E2D plate, white type, navy corner) to the January 2027 offer
post and story, at 2x the supplied size (post 2160x2700, story 2160x3840).  usage: python3 badge.py <brand-kit> <out>"""
import sys, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); KIT = sys.argv[1]
RED, NAVY, WH = (200, 30, 45), (29, 69, 99), (255, 255, 255)
f = ImageFont.truetype(os.path.join(KIT, 'fonts', 'NotoKufiArabic-ExtraBold.ttf'), 52)
for src, name in (('src-post.webp', 'offer-jan27-post.png'), ('src-story.webp', 'offer-jan27-story.png')):
    im = Image.open(os.path.join(HERE, src)).convert('RGB')
    im = im.resize((im.width*2, im.height*2), Image.LANCZOS).filter(ImageFilter.UnsharpMask(2, 60, 2)).convert('RGBA')
    label = 'وفّر معنا'; d = ImageDraw.Draw(im)
    l, t, r, b = d.textbbox((0, 0), label, font=f, anchor='mm', direction='rtl', language='ar')
    bw, bh = (r - l) + 128, 116; R = im.width - 128; by = 100 if 'post' in name else 250
    bx = R - bw
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((bx, by + 8, R, by + bh + 8), 12, fill=(0, 0, 0, 70))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)))
    d = ImageDraw.Draw(im); d.rounded_rectangle((bx, by, R, by + bh), 12, fill=RED + (255,))
    d.polygon([(bx, by + bh - 44), (bx, by + bh), (bx + 44, by + bh)], fill=NAVY + (255,))
    d.text((bx + bw/2, by + bh/2 + 4), label, font=f, fill=WH, anchor='mm', direction='rtl', language='ar')
    im.convert('RGB').save(os.path.join(sys.argv[2], name), optimize=True); print(name, im.size)
