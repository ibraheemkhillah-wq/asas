"""Ferrari's 80th-anniversary emblem and trademark filing (global news, light theme, 4 slides).
Images: Canva AI (generic red supercar, no badges). The emblem itself is described, not redrawn.
Facts: Motor1 (trademark IT502026000216793 filed 14 Dec, 11 classes; anniversary 12 March 2027)."""
# O, Wh, LOGONAVY are provided by news_carousel when the story is loaded.

NAME = "ferrari-80"
THEME = "light"
SOURCE = "المصدر: موتور1"
SLIDES = [
    dict(kind='cover', bg='fer-1-cover.jpg', stack=[
        ('فيراري تكشف عن', LOGONAVY, Wh, 60),
        ('شعار احتفالي جديد', Wh, LOGONAVY, 80),
        ('بمناسبة مرور 80 عاماً', O, LOGONAVY, 68)]),
    dict(kind='inner', bg='fer-2-detail.jpg', chip='الشعار', source='',
         title=[('بالأبيض والأسود', O), ('لأول مرة', Wh)],
         body=[('يجمع الشعار بين', Wh), ('الحصان الجامح', O), ('والرقم', Wh), ('80', O),
               ('وعبارة', Wh), ('منذ 1947،', O), ('وسيرافق سيارات فيراري وفرق السباق ومنتجاتها طوال عام', Wh),
               ('2027،', O), ('مع بقاء الشعار الأصفر الكلاسيكي.', Wh)]),
    dict(kind='inner', bg='fer-3-rear.jpg', chip='تسجيل الشعار', source='',
         title=[('11 فئة', O), ('من السيارات إلى قطع الغيار', Wh)],
         body=[('قدّمت فيراري طلب تسجيل الشعار في إيطاليا يوم', Wh), ('14 ديسمبر،', O),
               ('قبل الكشف عنه بأربعة أيام، ما يفتح الباب أمام', Wh), ('إصدارات خاصة،', O),
               ('رغم أن الشركة لم تعلن أي طراز احتفالي حتى الآن.', Wh)]),
    dict(kind='ask', bg='fer-4-ask.jpg', chip='شاركنا رأيك', source='', top=360, lines=[
        ('برأيك.. هل تكشف فيراري', LOGONAVY, 64),
        ('عن سيارة خاصة', LOGONAVY, 64),
        ('بعيدها الثمانين؟', O, 92)]),
]
