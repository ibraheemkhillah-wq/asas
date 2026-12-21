"""عندك فكرة: Toyota's story, from a loom maker to icons (dark carousel, 7 slides).
Car photos: Wikimedia Commons (imported into Canva, background removed there), credited per slide.
Studio and loom backgrounds: Canva AI. Composites by toyota_bgs.py."""
# O, Wh, LOGONAVY are provided by news_carousel when the story is loaded.

NAME = "idea-toyota-history"
SECTION = "idea"
THEME = "dark"
SLIDES = [
    dict(kind='cover', bg='toy-cover.jpg', stack=[
        ('قصة تويوتا', LOGONAVY, Wh, 64),
        ('من آلة نسيج', Wh, LOGONAVY, 84),
        ('إلى أشهر سيارات العالم', O, LOGONAVY, 64)],
        credit='Photos: Mytho88 · Dinkun Chen (CC BY-SA)'),
    dict(kind='inner', bg='toy-loom.jpg', chip='البداية',
         title=[('بدأت', Wh), ('بآلة نسيج', O)],
         body=[('أسّس', Wh), ('ساكيتشي تويودا', O), ('شركة لصناعة آلات النسيج الأوتوماتيكية، وفي عام', Wh), ('1933', O),
               ('أطلق ابنه', Wh), ('كيئيتشيرو', O), ('قسماً لصناعة السيارات داخلها.', Wh)]),
    dict(kind='inner', bg='toy-aa.jpg', chip='1936', credit='Photo: Mytho88 · CC BY-SA 3.0',
         title=[('أول سيارة:', Wh), ('موديل AA', O)],
         body=[('أول سيارة ركاب أنتجتها الشركة. وفي العام نفسه تغيّر الاسم من', Wh), ('«تويودا» إلى «تويوتا»', O),
               ('لأنه يُكتب باليابانية بثماني ضربات، والرقم', Wh), ('8', O), ('رمز للحظ.', Wh)]),
    dict(kind='inner', bg='toy-corolla.jpg', chip='1966',
         title=[('كورولا', O), ('الأكثر مبيعاً', Wh)],
         body=[('انطلقت عام 1966، وأصبحت', Wh), ('أكثر سيارة مبيعاً في التاريخ', O),
               ('بأكثر من', Wh), ('50 مليون', O), ('سيارة حول العالم.', Wh)]),
    dict(kind='inner', bg='toy-gt.jpg', chip='1967', credit='Photo: MrWalkr · CC BY-SA 4.0',
         title=[('2000GT', O), ('الأسطورة النادرة', Wh)],
         body=[('تُعدّ أول سيارة يابانية خارقة، ولم يُصنع منها سوى', Wh), ('351 سيارة،', O),
               ('ويتجاوز سعرها اليوم', Wh), ('مليون دولار', O), ('في المزادات.', Wh)]),
    dict(kind='inner', bg='toy-supra.jpg', chip='1993', credit='Photo: Dinkun Chen · CC BY-SA 4.0',
         title=[('سوبرا MK4', O), ('أيقونة الأداء', Wh)],
         body=[('انطلقت بمحرك', Wh), ('2JZ', O), ('الشهير ذي الست أسطوانات، وصارت من أشهر السيارات في', Wh),
               ('السينما وعالم التعديل.', O)]),
    dict(kind='ask', bg='toy-ask.jpg', chip='شاركنا رأيك', top=360, lines=[
        ('أي سيارة من تاريخ', Wh, 64),
        ('تويوتا هي المفضّلة', Wh, 64),
        ('لديك؟', O, 92)],
        credit='Photos: Wikimedia Commons (CC BY-SA, CC0)'),
]
