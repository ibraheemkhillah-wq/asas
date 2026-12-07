"""Storyboard v3 (everything at our office, sunny winter, frosted blue ice) for the New Year 2027 offer reel «الرقم المخبّى بـ2027» — ice-sculpture style.
Frames: Canva AI photos in src/ (one snowy Galata terrace, the ice numbers change) + our winter Clio at the office.
usage: python3 sb.py -> storyboard-v3.jpg (+ single frames in sb/)"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE)
sys.path.insert(0, os.path.join(HERE, '..', 'airport'))
import sb as S
os.chdir(HERE)                                     # the shared helper chdirs into airport/ on import
import frames as Fm
from PIL import Image, ImageDraw, ImageFilter
W, H, NAVY, OR, WH = Fm.W, Fm.H, Fm.NAVY, Fm.OR, Fm.WH

def src(n): return Image.open(f'src/{n}.png').convert('RGBA').resize((W, H), Image.LANCZOS)

def endcard():
    e = src('clio-office-winter').filter(ImageFilter.GaussianBlur(18))
    e.alpha_composite(Image.new('RGBA', (W, H), (246, 250, 255, 205)))      # light frosted veil
    Fm.text(e, 'عرض 2027 الحصري', 250, 96)
    Fm.put(e, Fm.chip('رينو كليو من \u2066$27\u2069 لليوم', 58), W / 2, 420)
    Fm.text(e, 'لعقود 10 أيام أو أكثر', 570, 62)
    Fm.text(e, 'باقي السيارات بأسعار حسب الفئة', 675, 46, OR)
    Fm.put(e, Fm.chip('من 1 يناير حتى 1 فبراير 2027', 44, NAVY, WH), W / 2, 810)
    lg = Fm.logo_navy(560); e.alpha_composite(lg, ((W - lg.width) // 2, 960))
    Fm.contacts_navy(e, 960 + lg.height + 100)
    ImageDraw.Draw(e).text((W / 2, 1800), 'الأسعار حسب التوفّر · وفق الشروط والأحكام', font=Fm.F('NotoKufiArabic-Medium.ttf', 30), fill=NAVY + (255,), anchor='mm', **Fm.AR)
    return e

def frames():
    f1 = src('office-2026'); Fm.text(f1, 'في رقمٍ مخبّأ', 260, 104); Fm.text(f1, 'داخل السنة الجديدة… هل تراه؟', 390, 60, OR)
    f2 = src('office-2027'); Fm.text(f2, 'أهلاً 2027', 300, 116)
    f3 = src('office-27'); Fm.text(f3, 'انسَ الـ«20»…', 260, 100); Fm.text(f3, 'وركّز على الـ27', 390, 72, OR)
    f4 = src('office-usd27'); Fm.text(f4, 'هذا هو سعر 2027', 280, 96); Fm.put(f4, Fm.chip('لليوم الواحد', 60), W / 2, 420)
    f5 = src('office-clio-usd27'); Fm.text(f5, 'رينو كليو', 230, 112); Fm.put(f5, Fm.chip('\u2066$27\u2069 لليوم', 66), W / 2, 380)
    f6 = src('office-10plus'); Fm.text(f6, 'لعقود 10 أيام أو أكثر', 270, 82); Fm.put(f6, Fm.chip('باقي السيارات بأسعار حسب الفئة', 44, NAVY, WH), W / 2, 410)
    f7 = src('clio-office-winter'); Fm.text(f7, 'كليو جاهزة عند مكتبنا', 230, 74); Fm.put(f7, Fm.chip('من \u2066$27\u2069 لليوم', 62), W / 2, 380)
    return [(f1, '0:00 – 0:02', 'الهوك: «2026» من جليد', 'قدّام مكتبنا · شمس شتوية', 'صوت: موسيقى شتوية + رنّة جليد'),
            (f2, '0:02 – 0:03.5', 'الـ6 بتتحوّل 7', 'لمعة ضوء بتمسح الرقم', 'صوت: «تشِنغ» زجاجي + جرس'),
            (f3, '0:03.5 – 0:05', 'الـ«20» بتنكسر بالتلج', 'بيضل الـ27 واقف بالنص', 'صوت: كسرة جليد + ضربة تلج'),
            (f4, '0:05 – 0:07', '$27 · الدولار مضوّي', 'السعر ضخم + «لليوم الواحد»', 'صوت: «دينغ» لمّاع + ضربة إيقاع'),
            (f5, '0:07 – 0:09.5', 'الكليو تبعنا جنب الـ$27', 'لوحة CALL RENT · «$27 لليوم»', 'صوت: «ووش» + «بوب» البطاقة'),
            (f6, '0:09.5 – 0:11.5', 'شرط العرض بالجليد: 10+', 'باقي السيارات حسب الفئة', 'صوت: «بوب» مع كل سطر'),
            (f7, '0:11.5 – 0:14.5', 'الكليو عند مكتبنا بالتلج', 'Kling: تلج نازل + اقتراب بطيء', 'صوت: الموسيقى بتكبر'),
            (endcard(), '0:14.5 – 0:18', 'الخاتمة الفاتحة', 'العرض + التاريخ + اللوجو + التواصل', 'صوت: جرس ختام ناعم')]

if __name__ == '__main__':
    os.makedirs('sb', exist_ok=True)
    fr = frames()
    for i, f in enumerate(fr, 1): f[0].convert('RGB').save(f'sb/{i}.jpg', quality=92)
    S.sheet(fr, 'ستوري بورد · عرض 2027 · «الرقم المخبّى» · جليد عند مكتبنا', 'ريل ٩:١٦ · ١٨ ثانية · شتوي فاتح · كله عند مكتبنا مع شمس شتوية · الأسعار والنصوص بالكود', os.path.join(HERE, 'storyboard-v3.jpg'))
    print('storyboard-v3.jpg')
