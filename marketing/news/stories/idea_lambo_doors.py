"""عندك فكرة: why Lamborghini doors open upwards (light carousel, 6 slides).
Car photos: cropped from screenshots the user supplied (lambo_bgs.py). Copy written fresh in MSA."""
# O, Wh, LOGONAVY are provided by news_carousel when the story is loaded.

NAME = "idea-lambo-doors"
SECTION = "idea"
THEME = "light"
SLIDES = [
    dict(kind='cover', bg='lam-1-cover.jpg', grade_from=820, stack=[
        ('لماذا تُفتح أبواب', LOGONAVY, Wh, 62),
        ('لامبورغيني إلى الأعلى؟', Wh, LOGONAVY, 78),
        ('القصة بدأت عام 1974', O, LOGONAVY, 60)]),
    dict(kind='inner', bg='lam-2-start.jpg', grade_from=720, chip='البداية',
         title=[('كونتاش', O), ('صاحبة الفكرة', Wh)],
         body=[('دخلت كونتاش الإنتاج عام', Wh), ('1974', O), ('بجسم منخفض وعريض جداً، فلم يكن هناك مكان لباب تقليدي يُفتح إلى الجانب، فصُمّمت لها', Wh),
               ('أبواب ترتفع إلى الأعلى.', O)]),
    dict(kind='inner', bg='lam-3-reverse.jpg', grade_from=720, chip='فائدة غير متوقعة',
         title=[('الرجوع إلى الخلف', Wh), ('من فوق الباب', O)],
         body=[('كانت الرؤية الخلفية في كونتاش ضعيفة جداً، فاعتاد بعض السائقين', Wh),
               ('فتح الباب والجلوس على حافته', O), ('لرؤية ما خلف السيارة أثناء الرجوع.', Wh)]),
    dict(kind='inner', bg='lam-4-models.jpg', grade_from=700, chip='ليست في كل الطرازات',
         title=[('أبواب المقص', O), ('للطرازات الرائدة', Wh)],
         body=[('أما', Wh), ('هوراكان وتيميراريو وأوروس', O), ('فتأتي بأبواب تقليدية.', Wh)]),
    dict(kind='inner', bg='lam-5-identity.jpg', grade_from=720, chip='اليوم',
         title=[('من حل عملي', Wh), ('إلى هوية', O)],
         body=[('لم تعد التقنيات الحديثة تفرض الأبواب العمودية، لكن لامبورغيني حافظت عليها لأنها أصبحت', Wh),
               ('بصمتها', O), ('التي تُعرف بها طرازاتها الرائدة من أول نظرة.', Wh)]),
    dict(kind='ask', bg='lam-6-ask.jpg', chip='شاركنا رأيك', top=250, lines=[
        ('أي لامبورغيني', LOGONAVY, 66),
        ('بأبواب المقص', LOGONAVY, 66),
        ('تفضّل؟', O, 96)]),
]
