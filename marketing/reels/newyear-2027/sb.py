"""Storyboard for the New Year 2027 offer reel «الرقم المخبّى بـ2027».  usage: python3 sb.py -> storyboard-v1.jpg"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE)
sys.path.insert(0, os.path.join(HERE, '..', 'airport'))
import sb as S
os.chdir(HERE)                                     # the shared helper chdirs into airport/ on import
import frames as Fm

if __name__ == '__main__':
    os.makedirs('sb', exist_ok=True)
    fr = [(Fm.f1_hook(), '0:00 – 0:02', 'الهوك: «2026» ببطاقات قلّابة', 'سؤال: في رقم مخبّى… شايفه؟', 'صوت: موسيقى شتوية + تكتكة ساعة'),
          (Fm.f2_flip(), '0:02 – 0:03.5', 'الـ6 بتنقلب لـ7', '«أهلاً 2027» + لمعة', 'صوت: «تَك» القلب + جرس صغير'),
          (Fm.f3_drop(), '0:03.5 – 0:05', 'الـ«20» بتوقع بالتلج', 'بيضل 27 لحاله بالنص', 'صوت: «ووش» + ضربة تلج ناعمة'),
          (Fm.f4_price(), '0:05 – 0:07', 'بيطلع $ قدّام الـ27', 'السعر ضخم + «لليوم»', 'صوت: «دينغ» لمّاع + ضربة الإيقاع'),
          (Fm.f5_clio(), '0:07 – 0:09', 'الكليو تبعنا بتنزلق عالتلج', '«رينو كليو» + $27 / day', 'صوت: «ووش» السيارة + «بوب»'),
          (Fm.f6_days(), '0:09 – 0:11', 'شرط العرض', '10+ أيام · باقي السيارات حسب الفئة', 'صوت: «بوب» مع كل بطاقة'),
          (Fm.f7_office(), '0:11 – 0:14', 'لقطة سينمائية عند المكتب', 'Kling: تلج نازل + اقتراب بطيء', 'صوت: الموسيقى بتكبر شوي'),
          (Fm.f8_end(), '0:14 – 0:17', 'الخاتمة الفاتحة', 'العرض + التاريخ + اللوجو + التواصل', 'صوت: جرس ختام ناعم')]
    for i, f in enumerate(fr, 1): f[0].convert('RGB').save(f'sb/{i}.jpg', quality=92)
    S.sheet(fr, 'ستوري بورد · عرض 2027 · «الرقم المخبّى»', 'ريل ٩:١٦ · ١٧ ثانية · شتوي فاتح · إسطنبول · كله بالكود + لقطة Kling وحدة', os.path.join(HERE, 'storyboard-v1.jpg'))
    print('storyboard-v1.jpg')
