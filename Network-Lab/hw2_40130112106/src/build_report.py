"""Builds the Word report for the three-router static-routing lab (python-docx, RTL)."""
from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt

ROOT = Path(__file__).resolve().parent.parent
IMG = ROOT / "img"
OUT = ROOT / "routing-lab-report.docx"
FONT = "Vazirmatn"
MONO = "Consolas"
FA = "۰۱۲۳۴۵۶۷۸۹"


def fa(n):
    return str(n).translate(str.maketrans("0123456789", FA))


doc = Document()
sec = doc.sections[0]
sec.page_width, sec.page_height = Cm(21), Cm(29.7)
for side in ("left_margin", "right_margin"):
    setattr(sec, side, Cm(2.3))
sec.top_margin = sec.bottom_margin = Cm(2.2)
# section-level bidi must be the first child of sectPr
sec._sectPr.insert(0, OxmlElement("w:bidi"))

normal = doc.styles["Normal"]
normal.font.name = FONT
normal.font.size = Pt(11)
rpr = normal.element.get_or_add_rPr()
rfonts = rpr.find(qn("w:rFonts"))
if rfonts is None:
    rfonts = OxmlElement("w:rFonts")
    rpr.append(rfonts)
for a in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
    rfonts.set(qn(a), FONT)
rtl_el = OxmlElement("w:rtl")
rpr.append(rtl_el)
normal.paragraph_format.line_spacing = 1.45
normal.paragraph_format.space_after = Pt(6)


def style_run(run, size=None, bold=False, mono=False):
    name = MONO if mono else FONT
    run.font.name = name
    rp = run._r.get_or_add_rPr()
    rf = rp.find(qn("w:rFonts"))
    for a in ("w:ascii", "w:hAnsi", "w:cs"):
        rf.set(qn(a), name)
    if not mono:
        rp.append(OxmlElement("w:rtl"))
        if bold:
            rp.append(OxmlElement("w:bCs"))
    if size:
        run.font.size = Pt(size)
        if not mono:
            sz = OxmlElement("w:szCs")
            sz.set(qn("w:val"), str(int(size * 2)))
            rp.append(sz)
    run.bold = bold


def rtl_par(p):
    ppr = p._p.get_or_add_pPr()
    bidi = OxmlElement("w:bidi")
    ppr.insert(0, bidi)
    return p


def para(text, size=None, bold=False, align=None, keep_next=False, after=None):
    p = rtl_par(doc.add_paragraph())
    style_run(p.add_run(text), size, bold)
    if align is not None:
        p.alignment = align
    p.paragraph_format.keep_with_next = keep_next
    if after is not None:
        p.paragraph_format.space_after = Pt(after)
    return p


def heading(text, level=1):
    size = {1: 15, 2: 12.5}[level]
    p = para(text, size, True, keep_next=True)
    p.paragraph_format.space_before = Pt(14 if level == 1 else 8)
    p.paragraph_format.keep_together = True
    return p


def code(lines):
    """LTR monospace block, one paragraph per line, light grey fill."""
    for i, line in enumerate(lines):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        pf = p.paragraph_format
        pf.space_after = Pt(0)
        pf.line_spacing = 1.15
        pf.keep_together = True
        if i < len(lines) - 1:
            pf.keep_with_next = True
        ppr = p._p.get_or_add_pPr()
        shd = OxmlElement("w:shd")
        shd.set(qn("w:val"), "clear")
        shd.set(qn("w:fill"), "F2F2F2")
        ppr.append(shd)
        style_run(p.add_run(line or " "), 9.5, mono=True)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)


def figure(name, width_cm, caption):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.keep_with_next = True
    p.add_run().add_picture(str(IMG / name), width=Cm(width_cm))
    c = para(caption, 9.5, align=WD_ALIGN_PARAGRAPH.CENTER)
    c.paragraph_format.space_after = Pt(10)


def table(header, rows, widths):
    t = doc.add_table(rows=1, cols=len(header))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    tblpr = t._tbl.tblPr
    tblpr.append(OxmlElement("w:bidiVisual"))
    for ci, h in enumerate(header):
        cell = t.rows[0].cells[ci]
        cell.text = ""
        style_run(rtl_par(cell.paragraphs[0]).add_run(h), 10, True)
    for r in rows:
        cells = t.add_row().cells
        for ci, v in enumerate(r):
            cells[ci].text = ""
            p = rtl_par(cells[ci].paragraphs[0])
            p.paragraph_format.space_after = Pt(0)
            style_run(p.add_run(v), 10)
    for row in t.rows:
        trpr = row._tr.get_or_add_trPr()
        trpr.append(OxmlElement("w:cantSplit"))
        for ci, w in enumerate(widths):
            row.cells[ci].width = Cm(w)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)


# ---------------------------------------------------------------- title
para("گزارش کار آزمایشگاه شبکه", 20, True, WD_ALIGN_PARAGRAPH.CENTER, after=2)
para("مسیریابی ایستا در شبکه‌ای با سه روتر (فاصله‌ی دو گام)", 13, False,
     WD_ALIGN_PARAGRAPH.CENTER, after=2)
para("امیرمحمد لطفی‌پور - 40130112106", 11, False, WD_ALIGN_PARAGRAPH.CENTER, after=14)

# ---------------------------------------------------------------- 1
heading("۱. هدف آزمایش")
para("هدف این آزمایش، برقراری ارتباط میان دو شبکه‌ی محلی است که با دو روتر "
     "(دو گام) از هم جدا شده‌اند. روترها به‌طور پیش‌فرض فقط شبکه‌های متصل به "
     "خودشان را می‌شناسند، پس برای رسیدن بسته به شبکه‌های دورتر باید در جدول "
     "مسیریابی هر روتر مدخل جدید ثبت کرد. در این آزمایش این مدخل‌ها را به روش "
     "ایستا (static) وارد می‌کنیم و با دستورهای ping و tracert درستی آن‌ها را "
     "می‌سنجیم. شبیه‌سازی در نرم‌افزار Cisco Packet Tracer انجام شد.")

# ---------------------------------------------------------------- 2
heading("۲. طرح شبکه و آدرس‌دهی")
para("شبکه از دو سوییچ، سه روتر Cisco 1841، دو رایانه (PC0 و PC1) و دو لپ‌تاپ "
     "(Laptop0 و Laptop1) ساخته شد. Router0 و Router2 هر کدام یک شبکه‌ی محلی "
     "را نگه می‌دارند و Router1 در وسط است. بسته‌ای که از PC0 به لپ‌تاپ‌ها می‌رود "
     "از هر سه روتر عبور می‌کند. چهار زیرشبکه وجود دارد:", keep_next=True)
table(["شبکه", "آدرس", "دستگاه‌ها"],
      [["net1", "192.168.1.64/26",
        "Router0 Fa0/0 = 192.168.1.65، PC0 = 192.168.1.66، PC1 = 192.168.1.67"],
       ["net3", "10.10.10.0/30",
        "Router0 Fa0/1 = 10.10.10.1، Router1 Fa0/0 = 10.10.10.2"],
       ["net4", "10.10.20.0/30",
        "Router1 Fa0/1 = 10.10.20.1، Router2 Fa0/1 = 10.10.20.2"],
       ["net2", "172.16.1.0/24",
        "Router2 Fa0/0 = 172.16.1.1، Laptop0 = 172.16.1.2، Laptop1 = 172.16.1.3"]],
      [2.2, 3.6, 10.4])
para("گیت‌وی رایانه‌های net1 برابر 192.168.1.65 با ماسک 255.255.255.192 و گیت‌وی "
     "لپ‌تاپ‌های net2 برابر 172.16.1.1 با ماسک 255.255.255.0 است. برای لینک بین "
     "روترها زیرشبکه‌ی /30 انتخاب شد، چون هر لینک فقط دو آدرس قابل استفاده "
     "لازم دارد.")

# ---------------------------------------------------------------- 3
heading("۳. چیدمان و کابل‌کشی")
para("سوییچ‌ها با کابل straight-through به روتر و دستگاه‌های انتهایی وصل شدند. "
     "برای اتصال روتر به روتر از کابل cross-over استفاده شد، چون دو دستگاه "
     "هم‌نوع‌اند. شکل ۱ چیدمان نهایی را همراه با نام پورت‌ها نشان می‌دهد.")
figure("topology.png", 14.5, "شکل ۱: چیدمان شبکه در Packet Tracer")
para("هنگام تنظیم، آدرس‌های Router2 اول روی پورت اشتباه ثبت شد: کابلی که "
     "Router1 را به Router2 وصل می‌کند به پورت Fa0/1 رسیده بود و کابل سوییچ به "
     "Fa0/0. به‌جای تغییر کابل‌ها، آدرس دو پورت را عوض کردیم. چون آدرس قبلی "
     "هنوز روی هر پورت بود، دستور جدید پیام overlaps داد. با دستور "
     "no ip address آدرس‌ها پاک شدند و بعد آدرس درست ثبت شد.")

# ---------------------------------------------------------------- 4
heading("۴. تنظیم روترها")
para("روی هر اینترفیس، اول دستور no shutdown را می‌زنیم، چون اینترفیس روتر "
     "به‌طور پیش‌فرض خاموش است و بدون آن لینک بالا نمی‌آید. سپس آدرس و ماسک را "
     "می‌دهیم. دستور ip route سه ورودی دارد: آدرس شبکه‌ی مقصد، ماسک آن و آدرس "
     "next hop. next hop باید آدرس اینترفیس روتر همسایه باشد، یعنی نزدیک‌ترین "
     "روتر به سمت مقصد.")
heading("Router0", 2)
code(["enable", "configure terminal",
      "interface fastEthernet 0/0", " no shutdown",
      " ip address 192.168.1.65 255.255.255.192", " exit",
      "interface fastEthernet 0/1", " no shutdown",
      " ip address 10.10.10.1 255.255.255.252", " exit",
      "ip route 10.10.20.0 255.255.255.252 10.10.10.2",
      "ip route 172.16.1.0 255.255.255.0 10.10.10.2",
      "end", "write memory"])
heading("Router1", 2)
code(["enable", "configure terminal",
      "interface fastEthernet 0/0", " no shutdown",
      " ip address 10.10.10.2 255.255.255.252", " exit",
      "interface fastEthernet 0/1", " no shutdown",
      " ip address 10.10.20.1 255.255.255.252", " exit",
      "ip route 192.168.1.64 255.255.255.192 10.10.10.1",
      "ip route 172.16.1.0 255.255.255.0 10.10.20.2",
      "end", "write memory"])
heading("Router2", 2)
code(["enable", "configure terminal",
      "interface fastEthernet 0/0", " no shutdown",
      " ip address 172.16.1.1 255.255.255.0", " exit",
      "interface fastEthernet 0/1", " no shutdown",
      " ip address 10.10.20.2 255.255.255.252", " exit",
      "ip route 192.168.1.64 255.255.255.192 10.10.20.1",
      "ip route 10.10.10.0 255.255.255.252 10.10.20.1",
      "end", "write memory"])
para("هر روتر دو شبکه‌ی متصل دارد و دو شبکه‌ی دیگر را باید با مدخل ایستا "
     "بشناسد. روتر وسط هر دو شبکه‌ی کناری را از دو سمت مختلف می‌شناسد و "
     "next hop مدخل‌هایش آدرس Router0 و Router2 است.")

# ---------------------------------------------------------------- 5
heading("۵. نتایج")
heading("۵.۱. جدول مسیریابی و وضعیت اینترفیس‌ها", 2)
para("شکل ۲ خروجی show ip route در Router0 را نشان می‌دهد. مدخل‌های با حرف C "
     "شبکه‌های متصل‌اند (192.168.1.64 و 10.10.10.0) و مدخل‌های با حرف S مسیرهای "
     "ایستایی‌اند که خودمان وارد کردیم (10.10.20.0 و 172.16.1.0 از طریق "
     "10.10.10.2). عدد [1/0] یعنی فاصله‌ی اداری ۱ و متریک ۰.")
figure("router0-route.png", 10.5, "شکل ۲: خروجی show ip route در Router0")
para("شکل ۳ خروجی show ip interface brief را در Router1 نشان می‌دهد. هر دو "
     "اینترفیس آدرس خود را دارند و وضعیت و پروتکل آن‌ها up است.")
figure("router1-interfaces.png", 10.5,
       "شکل ۳: خروجی show ip interface brief در Router1")

heading("۵.۲. آزمون اتصال", 2)
para("از PC0 به Laptop0 دستور ping و tracert زدیم. در شکل ۴ پاسخ‌های ping "
     "با TTL برابر ۱۲۵ برمی‌گردند. مقدار اولیه‌ی TTL در این دستگاه‌ها ۱۲۸ است و "
     "هر روتر یک واحد از آن کم می‌کند. پس بسته از سه روتر گذشته است. در هر "
     "اجرا اولین درخواست time out می‌شود، چون در آن لحظه جدول ARP خالی است و "
     "روتر باید اول آدرس سخت‌افزاری مقصد را پیدا کند. خروجی tracert هم چهار "
     "گام را نشان می‌دهد: 192.168.1.65 (Router0)، 10.10.10.2 (Router1)، "
     "10.10.20.2 (Router2) و در آخر 172.16.1.2 (Laptop0).")
figure("pc0-ping-tracert.png", 10.5, "شکل ۴: ping و tracert از PC0 به Laptop0")

# ---------------------------------------------------------------- 6
heading("۶. نتیجه‌گیری")
para("با ثبت مدخل ایستا در جدول مسیریابی سه روتر، دو شبکه‌ی با فاصله‌ی دو گام "
     "به هم رسیدند و ping از net1 به net2 جواب داد. دو نکته‌ی عملی از این "
     "آزمایش به دست آمد. نخست، مسیر باید در هر دو جهت ثبت شود: اگر روتر مقصد "
     "مسیر برگشت را نداشته باشد، بسته می‌رسد ولی جواب برنمی‌گردد و ping با "
     "time out تمام می‌شود. دوم، شماره‌ی پورتی که کابل به آن وصل شده با "
     "پورتی که آدرس روی آن ثبت می‌شود باید یکی باشد؛ اختلاف این دو در آزمایش "
     "ما باعث شد ping به شبکه‌ی راست جواب ندهد. مسیر ایستا برای شبکه‌ی کوچک "
     "کافی است، ولی با زیاد شدن روترها تعداد مدخل‌ها بالا می‌رود و روش پویا "
     "(مثل RIP) مناسب‌تر است.")

doc.save(OUT)
print("saved", OUT)
