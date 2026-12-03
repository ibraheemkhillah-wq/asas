"""Car seat reel «وصلتم متأخرين؟» (dark / night) — storyboard v2 (shot 3 from inside the car, same mother and child as shot 1, no buckling).
Frames: Canva AI images in src/ (our red i20 with the real CALL RENT plate in frames 2 and 4) + a built end card.
usage: python3 sb.py  ->  storyboard-v4.jpg"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'airport'))
import sb as S                                   # shared storyboard helpers (sheet, text, logo, contacts)
from PIL import Image, ImageFilter
os.chdir(HERE)
B = S.B; W, H = S.W, S.H; OR = S.OR

def src(n): return Image.open(f'src/{n}.png').convert('RGBA').resize((W, H), Image.LANCZOS)

def endcard():
    e = src('4-drive-away-i20').filter(ImageFilter.GaussianBlur(16))
    e.alpha_composite(Image.new('RGBA', (W, H), (6, 10, 18, 190)))
    S.text(e, 'وصلتم متأخرين؟', 520, 92)
    S.text(e, 'كرسي طفلك جاهز قبلكم', 650, 84, OR)
    h = S.logo(e, 860); S.contacts(e, 860 + h + 110)
    S.text(e, 'كرسي الأطفال خدمة إضافية برسوم إضافية · وفق الشروط والأحكام', 1500, 28, (205, 212, 224), S.F('NotoKufiArabic-Medium.ttf', 30))
    return e

if __name__ == '__main__':
    end = endcard(); end.convert('RGB').save('src/5-endcard.jpg', quality=92)
    fr = [(src('1-arrive-happy'), '0:00 – 0:05', 'الوصول بعد نص الليل', 'الأم والطفل مبسوطين · لبس مرتّب', 'صوت: مطر خفيف وعجلات الشنطة'),
          (src('2-seat-ready-green'), '0:05 – 0:09', 'سيارتنا جاهزة عالرصيف', 'الكرسي الأخضر تبعنا جاهز', 'صوت: فتحة القفل والمطر'),
          (src('3-place-rear-facing'), '0:09 – 0:14', 'بالكرسي ومبسوط', 'الكرسي ظهره للأمام · الأم بتنزّله فيه', 'صوت: المطر برّا وضحكة الطفل'),
          (src('4-drive-away-i20'), '0:14 – 0:17', 'عالطريق بأمان', 'السيارة طالعة من المطار', 'صوت: المحرّك والمطر'),
          (end, '0:17 – 0:20', 'الختام', 'العبارة واللوغو والأرقام', 'صوت: الموسيقى بتهدى وبتخلص')]
    S.sheet(fr, 'كرسي الأطفال · «وصلتم متأخرين؟»', 'ريل ٩:١٦ · ٢٠ ثانية · جو ليلي غامق · بدون حكي', os.path.join(HERE, 'storyboard-v4.jpg'), cols=5)
    print('storyboard-v4.jpg')
