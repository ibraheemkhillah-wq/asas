"""CALL & RENT customer balance receipt (A4, 2480x3508 PNG + PDF) from an account statement .xlsx.
usage: python3 balance_receipt.py <brand-kit dir> <statement.xlsx> <out dir>"""
import sys, os, re, datetime
import openpyxl
from PIL import Image, ImageDraw, ImageFont
KIT, XLSX, OUT = sys.argv[1:4]
K = 2; W, H = 1240, 1754
NAVY, ORANGE, INK, GREY, LINE, PALE = (29, 69, 99), (244, 141, 87), (28, 36, 48), (110, 122, 138), (222, 228, 236), (246, 248, 251)
FK = lambda s, b=True: ImageFont.truetype(os.path.join(KIT, 'fonts', 'NotoKufiArabic-ExtraBold.ttf' if b else 'Tajawal-Bold.ttf'), round(s*K))
FN = lambda s: ImageFont.truetype(os.path.join(KIT, 'fonts', 'Oxanium-600.ttf'), round(s*K))
FN8 = lambda s: ImageFont.truetype(os.path.join(KIT, 'fonts', 'Oxanium-800.ttf'), round(s*K))

# ---- read the statement
ws = openpyxl.load_workbook(XLSX, data_only=True).active
rows = [r for r in ws.iter_rows(values_only=True) if any(c is not None for c in r)]
acct = rows[0][0]; m = re.search(r'(\d+)\s*-\s*(.+)', acct); acc_no, name = m.group(1), m.group(2).strip()
period = rows[1][0]; words = rows[-1][0]
num = lambda s: float(str(s).replace('.', '').replace(',', '.')) if re.search(r',\d\d$', str(s)) else float(str(s).replace(',', ''))
lines = []
for r in rows:
    if r[0] and re.match(r'\d{4}\.\d\d\.\d\d', str(r[0])):
        lines.append((r[0], num(r[1]), num(r[2]), num(r[3]), r[4]))
tot = [r for r in rows if r[4] and 'المجموع النهائي' in str(r[4])][0]
tdeb, tcred, bal = num(tot[1]), num(tot[2]), num(tot[3])

def ar_desc(s):
    s = str(s)
    if 'Money Transfer' in s:
        snd = re.search(r'Sender:\s*([^,]+)', s).group(1).strip()
        return 'دفعة بحوالة مالية', f'المرسل: {snd}'
    m = re.search(r'SOZLESMESI \((\d+)\)', s)
    if m: return 'إيجار سيارة', f'عقد رقم {m.group(1)}'
    if 'التأمين' in s: return 'التأمين الشامل', None
    if 'HGS' in s: return 'رسوم الطرق السريعة HGS', None
    if 'YIKAMA' in s: return 'غسيل السيارة', None
    if 'TRANSFER' in s: return 'خدمة التوصيل', None
    return s, None

im = Image.new('RGB', (W*K, H*K), (255, 255, 255)); d = ImageDraw.Draw(im)
S = lambda *v: [x*K for x in v]
def ar(xy, t, f, col, anchor='rs'): d.text(S(*xy), t, font=f, fill=col, anchor=anchor, direction='rtl', language='ar')
def lt(xy, t, f, col, anchor='ls'): d.text(S(*xy), t, font=f, fill=col, anchor=anchor)
M = 80; R = W - M

# ---- header band
d.rectangle(S(0, 0, W, 210), fill=NAVY); d.rectangle(S(0, 210, W, 218), fill=ORANGE)
lg = Image.open(os.path.join(KIT, 'logo', 'callrent-logo-white.png')).convert('RGBA'); lw = 300; lh = round(lw*lg.height/lg.width)
im.paste(lg.resize((lw*K, lh*K), Image.LANCZOS), (M*K, round((105 - lh/2)*K)), lg.resize((lw*K, lh*K), Image.LANCZOS))
ar((R, 100), 'إشعار رصيد عميل', FK(44), (255, 255, 255))
ar((R, 150), 'Customer Balance Statement', FN(22), (200, 214, 228), 'rs') if False else lt((R, 152), 'CUSTOMER BALANCE STATEMENT', FN(20), (190, 206, 222), 'rs')
today = datetime.date.today()
# ---- info grid
y = 270
def info(xr, label, val, latin=False):
    ar((xr, y), label, FK(18, False), GREY)
    (lt if latin else ar)((xr, y + 40), val, FN8(24) if latin else FK(22), INK, 'rs')
info(R, 'اسم العميل', name, True)
info(R - 470, 'رقم الحساب', acc_no, True)
info(R - 720, 'تاريخ الإصدار', today.strftime('%Y.%m.%d'), True)
y += 70; d.line(S(M, y, R, y), fill=LINE, width=2*K)
pr = re.findall(r'\d{4}\.\d{1,2}\.\d{1,2}', period)
ar((R, y + 46), 'فترة الكشف:', FK(18, False), GREY)
lt((R - 120, y + 46), f'{pr[0]}  -  {pr[1]}', FN(20), INK, 'rs')
lt((M, y + 46), f'No. CR-{acc_no}-{today:%y%m%d}', FN(18), GREY)

# ---- balance card
y += 80; cardh = 180
d.rounded_rectangle(S(M, y, R, y + cardh), radius=18*K, fill=PALE, outline=LINE, width=2*K)
d.rounded_rectangle(S(R - 10, y, R, y + cardh), radius=0, fill=ORANGE)
credit = bal < 0
ar((R - 40, y + 62), 'الرصيد المتبقي لصالح العميل لدى الشركة' if credit else 'الرصيد المستحق على العميل', FK(24), NAVY)
w_ = words.replace('الرصيد: [ دائن ] ', '').replace('الرصيد: [ مدين ] ', '')
ar((R - 40, y + 112), w_, FK(16, False), GREY)
ar((R - 40, y + 148), 'يُخصم من قيمة الحجوزات القادمة أو يُعاد للعميل وفق سياسة الشركة' if credit else 'يُرجى سداد المبلغ', FK(15, False), GREY)
amt = f'{abs(bal):,.2f}'; fa = FN8(60); lt((M + 40, y + 118), amt, fa, NAVY)
aw = d.textlength(amt, font=fa)/K; lt((M + 40 + aw + 14, y + 118), 'USD', FN8(26), ORANGE)
lt((M + 40, y + 148), 'Credit balance in favour of the customer' if credit else 'Amount due', FN(15), GREY)

# ---- table
y += cardh + 34
cols = [('التاريخ', R, 'rs'), ('البيان', R - 150, 'rs'), ('مدين', M + 330, 'ms'), ('دائن', M + 200, 'ms'), ('الرصيد', M + 70, 'ms')]
th = 50; d.rectangle(S(M, y, R, y + th), fill=NAVY)
for t, x, a in cols:
    ar((x - (16 if a == 'rs' else 0), y + 33), t, FK(17), (255, 255, 255), a)
y += th
rh = 34
def money(v): return '-' if abs(v) < 0.005 else f'{v:,.2f}'
lines_ = [(None, 0.0, 0.0, 0.0, 'الرصيد السابق')] + lines
for i, (dt, db, cr, bl, desc) in enumerate(lines_):
    if i % 2: d.rectangle(S(M, y, R, y + rh), fill=PALE)
    by = y + 24
    if dt: lt((R - 16, by), dt, FN(16), INK, 'rs')
    t1, t2 = ar_desc(desc) if dt else ('الرصيد السابق', None)
    ar((R - 166, by), t1, FK(16, False), INK)
    if t2:
        tw = d.textlength(t1, font=FK(16, False), direction='rtl', language='ar')/K
        if t2.startswith('المرسل: '):
            ar((R - 166 - tw - 14, by), 'المرسل:', FK(13, False), GREY)
            lw_ = d.textlength('المرسل:', font=FK(13, False), direction='rtl', language='ar')/K
            lt((R - 166 - tw - 14 - lw_ - 8, by), t2[8:], FN(13), GREY, 'rs')
        else:
            ar((R - 166 - tw - 14, by), t2, FK(13, False), GREY)
    lt((M + 330, by), money(db), FN(16), INK, 'ms'); lt((M + 200, by), money(cr), FN(16), (30, 130, 90) if cr else INK, 'ms')
    lt((M + 70, by), f'{abs(bl):,.2f}', FN(16), INK, 'ms')
    y += rh
d.line(S(M, y, R, y), fill=NAVY, width=2*K)
d.rectangle(S(M, y, R, y + 54), fill=(236, 241, 247))
ar((R - 16, y + 36), 'المجموع', FK(18), NAVY)
lt((M + 330, y + 36), f'{tdeb:,.2f}', FN8(17), NAVY, 'ms'); lt((M + 200, y + 36), f'{tcred:,.2f}', FN8(17), NAVY, 'ms'); lt((M + 70, y + 36), f'{abs(bal):,.2f}', FN8(17), ORANGE, 'ms')
y += 54 + 18
ar((R, y + 22), 'جميع المبالغ بالدولار الأمريكي (USD).  مدين: مستحق على العميل  ·  دائن: دفعات العميل', FK(14, False), GREY)

# ---- signature & stamp
y = y + 80
ar((R, y), 'توقيع وختم الشركة', FK(17), NAVY); d.line(S(R - 300, y + 60, R, y + 60), fill=LINE, width=2*K)
ar((M + 320, y), 'توقيع العميل', FK(17), NAVY, 'rs'); d.line(S(M, y + 60, M + 320, y + 60), fill=LINE, width=2*K)
print('signature', y, '-', y + 60, '| footer', H - 110)

# ---- footer
d.rectangle(S(0, H - 110, W, H - 104), fill=ORANGE); d.rectangle(S(0, H - 104, W, H), fill=NAVY)
lt((M, H - 46), 'CALL & RENT  ·  CALL ARAÇ KİRALAMA İÇ VE DIŞ TİCARET LTD. ŞTİ.', FN(16), (255, 255, 255))
lt((R, H - 46), '+90 555 034 22 00   ·   callrenttr   ·   Istanbul', FN(16), (255, 255, 255), 'rs')

os.makedirs(OUT, exist_ok=True); base = os.path.join(OUT, f'balance-{acc_no}')
im.save(base + '.png', optimize=True); im.save(base + '.pdf', resolution=300)
print(base, 'rows', len(lines), 'table end', y, 'balance', bal)
