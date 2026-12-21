"""Turkey widens where EV chargers may be installed (local news, dark theme, 3 slides)."""
# O, Wh, LOGONAVY are provided by news_carousel when the story is loaded.

NAME = "ev-charging"
THEME = "dark"
BG_DIR = "."
SOURCE = 'المصدر: الجريدة الرسمية التركية'
SLIDES = [
    dict(kind='cover', bg='evc-1-cover.jpg', stack=[
        ('تركيا توسّع مواقع', LOGONAVY, Wh, 64),
        ('شحن السيارات الكهربائية', Wh, LOGONAVY, 78),
        ('مدارس ومستشفيات وجامعات', O, LOGONAVY, 64)]),
    dict(kind='inner', bg='evc-2-campus.jpg', chip='ما الجديد؟', source='',
         title=[('محطات شحن', Wh), ('في أماكن جديدة', O)],
         body=[('أصبح تركيب محطات الشحن مسموحاً في', Wh),
               ('المؤسسات العامة والمدارس والمستشفيات والجامعات،', O),
               ('وفي المساحات المشتركة', Wh), ('للمجمعات السكنية والمباني،', O),
               ('بشرط الحصول على', Wh), ('ترخيص رسمي.', O),
               ('ونُشر القرار في الجريدة الرسمية في', Wh), ('10 ديسمبر 2026.', O)]),
    dict(kind='ask', bg='evc-3-ask.jpg', chip='شاركنا رأيك', source='', top=380, lines=[
        ('برأيك.. هل تشجّع محطات', Wh, 64),
        ('الشحن الجديدة على شراء', Wh, 64),
        ('سيارة كهربائية؟', O, 88)]),
]
