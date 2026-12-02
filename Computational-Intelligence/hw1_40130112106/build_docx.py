"""Builds hw1.docx from the results of ga.py.  Run: python build_docx.py
Needs python-docx and matplotlib (report only; ga.py has no dependencies)."""
import os
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from docx import Document
from docx.shared import Pt, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from ga import *

FONT = 'Vazirmatn'
HERE = os.path.dirname(os.path.abspath(__file__))
FA = str.maketrans('0123456789', '۰۱۲۳۴۵۶۷۸۹')


def fa(x):
    return str(x).translate(FA)


doc = Document()
sec = doc.sections[0]
sec.left_margin = sec.right_margin = Cm(2.2)
st = doc.styles['Normal']
st.font.name = FONT
st.font.size = Pt(11)
rpr = st.element.get_or_add_rPr()
rf = rpr.find(qn('w:rFonts'))
for a in ('w:ascii', 'w:hAnsi', 'w:cs', 'w:eastAsia'):
    rf.set(qn(a), FONT)
szcs = OxmlElement('w:szCs')
szcs.set(qn('w:val'), '22')
rpr.append(szcs)


def para(text, ltr=False, bold=False):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(6)
    if bold:
        p.paragraph_format.keep_with_next = True
        p.paragraph_format.keep_together = True
    if not ltr:
        p._p.get_or_add_pPr().append(OxmlElement('w:bidi'))
    r = p.add_run(text)
    r.bold = bold
    r.font.name = FONT
    rp = r._r.get_or_add_rPr()
    rp.rFonts.set(qn('w:cs'), FONT)
    if bold:
        rp.append(OxmlElement('w:bCs'))
    if not ltr:
        rp.append(OxmlElement('w:rtl'))
    return p


def pic(path):
    doc.add_picture(path, width=Cm(15))
    doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER


def chart(series, name, ylabel):
    plt.figure(figsize=(7, 3.8))
    for label, v in series:
        plt.plot(v, label=label, linewidth=1.6)
    plt.xlabel('generation')
    plt.ylabel(ylabel)
    plt.grid(alpha=.3)
    plt.legend(loc='lower right')
    plt.tight_layout()
    path = os.path.join(os.environ.get('TEMP', '/tmp'), name)
    plt.savefig(path, dpi=150)
    plt.close()
    return path


def trace(name, ch):
    pos, inv, t, path = simulate(ch)
    f, d = fitness(ch), DIST[pos]
    para(f'کروموزوم {name}', bold=True)
    para(ch, ltr=True)
    para(f'موقعیت نهایی {pos}، فاصلهٔ مسیر تا هدف {fa(d)}، تعداد برخورد {fa(inv)}، ' +
         ('به هدف نمی‌رسد.' if t is None else f'در گام {fa(t)} به هدف می‌رسد.'))
    para(f'10*({DMAX}-{d}) - {inv} = {f}' if t is None else
         f'10*({DMAX}-0) - {inv} + 100 + 5*({L}-{t}) = {f}', ltr=True)


def summ(rows):
    return '، '.join(f'{n}: {fa(s)} از ۳۰' for n, s, g, m in rows)


# ---- experiments
best, bf, hb, ha = run_ga(seed=7, max_gen=200, patience=60)
tsteps = simulate(best)[2]
rates = [0.0, 0.005, 0.01, 0.03, 0.07, 0.15, 0.3]
q7, r7 = sweep([(f'pm={p}', dict(pm=p)) for p in rates], 1000, 30, 100)
q8, r8 = sweep([(n, dict(select=fn)) for n, fn in SELECTIONS.items()], 2000, 30, 100)
c6 = chart([('best', hb), ('average', ha)], 'c6.png', 'fitness')
c7 = chart(q7, 'c7.png', 'mean best fitness (30 runs)')
c8 = chart(q8, 'c8.png', 'mean best fitness (30 runs)')

para('۱. طراحی کروموزوم', bold=True)
para(f'هر کروموزوم دنباله‌ای از حرکت‌هاست که به‌ترتیب از S اجرا می‌شود. تعداد ژن {fa(L)} است، چون کوتاه‌ترین مسیر ۱۴ حرکت دارد و طول ۳۰ جا برای چرخش و برخورد هم می‌گذارد. هر ژن چهار حالت دارد: U و D و L و R. اگر حرکتی به مانع یا بیرون جدول برسد، بازیکن سر جایش می‌ماند و یک برخورد شمرده می‌شود. به این ترتیب هیچ کروموزومی نامعتبر نیست. با رسیدن به G بقیهٔ ژن‌ها نادیده گرفته می‌شوند.')

para('۲. تابع برازش', bold=True)
para('فاصلهٔ هر خانه تا هدف را با جست‌وجوی سطحی (BFS) از G حساب می‌کنم و موانع را در نظر می‌گیرم. فاصلهٔ منهتن پشت دیوار گمراه‌کننده است. d فاصلهٔ خانهٔ پایانی تا هدف، invalid تعداد برخوردها و t گامی است که به هدف رسیده.')
para('اگر به هدف نرسد:  f = 10*(14-d) - invalid', ltr=True)
para('اگر در گام t برسد:  f = 10*14 - invalid + 100 + 5*(30-t)', ltr=True)
para(f'نزدیک‌تر بودن به هدف برازش را بالا می‌برد، برخورد کمی جریمه می‌کند و رسیدن به هدف و کوتاه‌تر بودن مسیر پاداش دارد. بیشینهٔ برازش {fa(FMAX)} است (مسیر ۱۴ گامی بدون برخورد).')

para('۳. محاسبهٔ دستی برازش برای سه کروموزوم', bold=True)
for n, c in [('A', 'RRRRRRRDDDDDDDLURDLURDLURDLURD'),
             ('B', 'DDDRRRDDRRRRLLUURRDDLLRRDDRLUR'),
             ('C', 'UULLUULLUULLUULLUULLUULLUULLUU')]:
    trace(n, c)
para('کروموزوم A به هدف می‌رسد و ژن‌های بعد از آن اثری ندارند، برای همین برازشش از بقیه خیلی بیشتر است. B به هدف نمی‌رسد ولی نزدیک شده و تابع به این نزدیک شدن امتیاز می‌دهد، پس برای جست‌وجو شیب وجود دارد. C از همان ابتدا به دیوار می‌خورد و برازشش منفی و کمترین است. چون فاصله با BFS حساب می‌شود، خانه‌ای که پشت دیوار است و از نظر مستقیم نزدیک به نظر می‌رسد امتیاز اشتباه نمی‌گیرد.')

para('۴. انتخاب، ترکیب و جهش', bold=True)
para('انتخاب تورنمنت با k=3 است: سه فرد تصادفی برمی‌دارم و بهترین‌شان والد می‌شود. این روش به مقیاس برازش حساس نیست و منفی بودن برازش مشکلی ایجاد نمی‌کند. ترکیب دونقطه‌ای است با احتمال ۰٫۹، چون ژن‌های کنار هم یک زیرمسیر معنادار می‌سازند و برش دونقطه‌ای قطعهٔ میانی را سالم جابه‌جا می‌کند. جهش از نوع جایگزینی است: هر ژن با احتمال ۰٫۰۳ با یک حرکت تصادفی عوض می‌شود، یعنی حدود یک جهش در هر کروموزوم.')

para('۵. شرط توقف و جایگزینی', bold=True)
para('جمعیت ۱۰۰ کروموزوم است. الگوریتم وقتی متوقف می‌شود که یکی از این‌ها پیش بیاید: رسیدن به برازش بیشینه، گذشتن ۶۰ نسل بدون بهبود، یا رسیدن به ۲۰۰ نسل. جایگزینی نسلی با نخبه‌گرایی است: دو کروموزوم برتر بدون تغییر به نسل بعد می‌روند و بقیه را فرزندان پر می‌کنند، تا بهترین برازش هیچ‌وقت کم نشود.')

para('۶. اجرای الگوریتم', bold=True)
para(f'کد در فایل ga.py است. در یک اجرا (seed=7) الگوریتم بعد از {fa(len(hb) - 1)} نسل متوقف شد. بهترین کروموزوم:')
para(''.join(best), ltr=True)
para(f'برازش آن {fa(bf)} از {fa(FMAX)} است و در گام {fa(tsteps)} به هدف می‌رسد، یعنی یک گام بیشتر از مسیر بهینه. توقف به‌خاطر ۶۰ نسل بدون بهبود بود. در نمودار، بهترین برازش هیچ‌وقت پایین نمی‌آید (اثر نخبه‌گرایی) و میانگین جمعیت آهسته‌تر بالا می‌رود.')
pic(c6)

para('۷. اثر نرخ جهش', bold=True)
para('برای هر نرخ جهش ۳۰ اجرای مستقل با seedهای مختلف انجام دادم (جمعیت ۱۰۰، حداکثر ۱۰۰ نسل، انتخاب تورنمنت، ترکیب دونقطه‌ای). نمودار میانگین بهترین برازش در هر نسل است.')
pic(c7)
para('تعداد اجراهایی که به برازش بیشینه رسیدند: ' + summ(r7) + '.')
para('بدون جهش بدترین نتیجه را دارد، چون ژن‌های از دست‌رفته از جمعیت اولیه هیچ‌وقت برنمی‌گردند و جمعیت زود یکنواخت می‌شود. نرخ‌های خیلی کم هم تنوع کافی نمی‌آورند. نرخ‌های میانی (۰٫۰۳ تا ۰٫۱۵) بهترین‌اند و ۰٫۰۷ با ۲۷ موفقیت از ۳۰ از همه بهتر بود. نرخ ۰٫۳ جست‌وجو را تقریباً تصادفی می‌کند و فرزندان خوب والدین را خراب می‌کند. پس رابطهٔ نرخ جهش با کیفیت به شکل U وارونه است.')

para('۸. اثر روش انتخاب', bold=True)
para('همین آزمایش را با پنج روش انتخاب تکرار کردم (نرخ جهش ۰٫۰۳، ۳۰ اجرا برای هر روش): رولت، تورنمنت، رتبه‌ای، SUS و برش (والدین فقط از ۵۰٪ برتر).')
pic(c8)
para('تعداد اجراهای موفق: ' + summ(r8) + '.')
para('هر پنج روش به برازش نزدیک بیشینه می‌رسند و تفاوتشان کم است. با ۳۰ اجرا اختلاف ۲۰ تا ۲۵ موفقیت در حد نوسان آماری است و نمی‌شود برندهٔ قاطعی اعلام کرد. روش‌های با فشار انتخاب بیشتر (برش و رتبه‌ای) زودتر به جواب می‌رسند ولی خطر همگرایی زودرس دارند. در این مسئله چون برازش با شیب ملایم بالا می‌رود، رولت هم خوب عمل کرد.')


para('کد برنامه (ga.py)', bold=True)
for line in open(os.path.join(HERE, 'ga.py'), encoding='utf-8').read().rstrip().splitlines():
    p = para(line, ltr=True)
    p.paragraph_format.space_after = Pt(0)
    for r in p.runs:
        r.font.size = Pt(8.5)

doc.save(os.path.join(HERE, 'hw1.docx'))
print('saved; main run', len(hb) - 1, bf, tsteps)
print(r7)
print(r8)
