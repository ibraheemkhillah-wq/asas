"""Ferrari's 80th-anniversary emblem and trademark filing (global news, light theme, 4 slides).
Logo images: cropped from screenshots the user supplied (ferrari_bgs.py). Car photos: Canva AI.
Facts: Motor1 (trademark IT502026000216793 filed 14 Dec, 11 classes; anniversary 12 March 2027)."""
# O, Wh, LOGONAVY are provided by news_carousel when the story is loaded.

NAME = "ferrari-80"
THEME = "light"
SOURCE = "المصدر: موتور1"
SLIDES = [
    dict(kind='cover', bg='fer-1-cover.jpg', grade_from=800, stack=[
        ('فيراري تكشف عن', LOGONAVY, Wh, 60),
        ('شعار احتفالي جديد', Wh, LOGONAVY, 80),
        ('بمناسبة مرور 80 عاماً', O, LOGONAVY, 68)]),
    dict(kind='inner', bg='fer-2-compare.jpg', grade_from=760, chip='قبل وبعد', source='',
         title=[('من الأصفر', Wh), ('إلى الأبيض والأسود', O)],
         body=[('يجمع الشعار الجديد بين', Wh), ('الحصان الجامح', O), ('والرقم', Wh), ('80', O),
               ('وعبارة', Wh), ('منذ 1947', O), ('في تصميم يرافق فيراري طوال عام', Wh), ('2027', O)]),
    dict(kind='inner', bg='fer-3-ferrari.jpg', grade_from=720, chip='تسجيل الشعار', source='',
         title=[('11 فئة', O), ('من السيارات إلى قطع الغيار', Wh)],
         body=[('قدّمت فيراري طلب تسجيل الشعار في إيطاليا يوم', Wh), ('14 ديسمبر،', O),
               ('قبل الكشف عنه بأربعة أيام، ما يفتح الباب أمام', Wh), ('إصدارات خاصة،', O),
               ('رغم أن الشركة لم تعلن أي طراز احتفالي حتى الآن.', Wh)]),
    dict(kind='ask', bg='fer-4-ask.jpg', chip='شاركنا رأيك', source='', top=360, lines=[
        ('برأيك.. هل تكشف فيراري', LOGONAVY, 64),
        ('عن سيارة خاصة', LOGONAVY, 64),
        ('بعيدها الثمانين؟', O, 92)]),
]
