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
OUT = ROOT / "static-routing-report.docx"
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
        hp = rtl_par(cell.paragraphs[0])
        hp.paragraph_format.keep_with_next = True
        style_run(hp.add_run(h), 10, True)
    for ri, r in enumerate(rows):
        cells = t.add_row().cells
        for ci, v in enumerate(r):
            cells[ci].text = ""
            p = rtl_par(cells[ci].paragraphs[0])
            p.paragraph_format.space_after = Pt(0)
            run = p.add_run(v)
            style_run(run, 10)
            if v.isascii():  # Latin/number cells: drop the rtl run flag so 192.168.20.0/24 keeps its order
                for el in run._r.rPr.findall(qn("w:rtl")):
                    run._r.rPr.remove(el)
                off = OxmlElement("w:rtl")
                off.set(qn("w:val"), "0")  # Normal style sets rtl; switch it off explicitly
                run._r.rPr.append(off)
                for el in p._p.pPr.findall(qn("w:bidi")):
                    p._p.pPr.remove(el)
                p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
            if ri < len(rows) - 1:
                p.paragraph_format.keep_with_next = True
    for row in t.rows:
        trpr = row._tr.get_or_add_trPr()
        trpr.append(OxmlElement("w:cantSplit"))
        for ci, w in enumerate(widths):
            row.cells[ci].width = Cm(w)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)


LTR = WD_ALIGN_PARAGRAPH.LEFT


# ---------------------------------------------------------------- title
para("گزارش کار آزمایشگاه شبکه", 20, True, WD_ALIGN_PARAGRAPH.CENTER, after=2)
para("امیرمحمد لطفی‌پور - 40130112106", 11, False, WD_ALIGN_PARAGRAPH.CENTER, after=14)

# ---------------------------------------------------------------- 1
heading("۱. هدف و تجهیزات")
para("هدف آزمایش این است که سه شبکه‌ی محلی، که با یک روتر مرکزی و حداکثر دو گام "
     "از هم جدا شده‌اند، با مسیریابی ایستا به هم برسند. لینک‌های بین روترها "
     "با ماسک /30 آدرس‌دهی می‌شوند تا آدرسی هدر نرود. شبیه‌سازی در Cisco Packet "
     "Tracer انجام شد.")
para("تجهیزات: چهار روتر 1841 (Router0 با ماژول اضافه‌ی WIC-1ENET)، سه سوییچ 2960، "
     "سه PC و سه لپ‌تاپ. بین روترها کابل cross-over و بین روتر و سوییچ و "
     "دستگاه‌های انتهایی کابل straight-through به کار رفت.")

# ---------------------------------------------------------------- 2
heading("۲. طراحی شبکه")
para("روتر 1841 به‌طور پیش‌فرض دو پورت FastEthernet دارد، ولی Router0 باید به سه "
     "روتر دیگر وصل شود. برای پورت سوم این مراحل را رفتیم: Router0 را در تب "
     "Physical خاموش کردیم (بدون خاموشی ماژول جا نمی‌رود)، ماژول WIC-1ENET را "
     "در یک اسلات خالی گذاشتیم و روتر را دوباره روشن کردیم. پورت جدید با نام "
     "Ethernet0/1/0 ظاهر شد (شکل ۱).", keep_next=True)
figure("router0-module.png", 12.5, "شکل ۱: افزودن ماژول WIC-1ENET به Router0")
para("Router0 با Fa0/0 به Router2، با Fa0/1 به Router1 و با Eth0/1/0 به Router3 "
     "وصل شد. هر روتر کناری با پورت دیگرش به سوییچ شبکه‌ی خود رفت. شکل ۲ "
     "طرح کلی را با نام پورت‌ها و آدرس‌ها نشان می‌دهد و شکل ۳ همان شبکه را "
     "در Packet Tracer.", keep_next=True)
figure("topology-diagram.png", 14.5, "شکل ۲: طرح شبکه با آدرس‌دهی انتخاب‌شده")
figure("topology-pt.png", 14.5, "شکل ۳: توپولوژی در Packet Tracer")

# ---------------------------------------------------------------- 3
heading("۳. آدرس‌دهی")
para("همه‌ی آدرس‌ها از بازه‌های خصوصی‌اند. هر لینک بین دو روتر فقط دو آدرس قابل "
     "استفاده لازم دارد و ماسک 255.255.255.252 (همان /30) دقیقاً همین‌قدر می‌دهد.",
     keep_next=True)
table(["شبکه", "Network ID", "ماسک", "آدرس قابل استفاده", "Broadcast"],
      [["Net1 (چپ)", "192.168.20.0/24", "255.255.255.0", "۲۵۴", "192.168.20.255"],
       ["Net2 (پایین)", "172.16.50.0/26", "255.255.255.192", "۶۲", "172.16.50.63"],
       ["Net3 (راست)", "10.20.30.32/27", "255.255.255.224", "۳۰", "10.20.30.63"],
       ["Router0 - Router2", "10.10.10.0/30", "255.255.255.252", "۲", "10.10.10.3"],
       ["Router0 - Router1", "10.10.10.4/30", "255.255.255.252", "۲", "10.10.10.7"],
       ["Router0 - Router3", "10.10.10.8/30", "255.255.255.252", "۲", "10.10.10.11"]],
      [3.4, 3.4, 3.4, 2.8, 3.2])
para("آدرس پورت‌های روترها:", keep_next=True)
table(["روتر", "پورت", "آدرس IP", "ماسک"],
      [["Router0", "Fa0/0", "10.10.10.1", "255.255.255.252"],
       ["Router0", "Fa0/1", "10.10.10.5", "255.255.255.252"],
       ["Router0", "Eth0/1/0", "10.10.10.9", "255.255.255.252"],
       ["Router2", "Fa0/0", "10.10.10.2", "255.255.255.252"],
       ["Router2", "Fa0/1", "192.168.20.1", "255.255.255.0"],
       ["Router1", "Fa0/0", "10.10.10.6", "255.255.255.252"],
       ["Router1", "Fa0/1", "10.20.30.33", "255.255.255.224"],
       ["Router3", "Fa0/1", "10.10.10.10", "255.255.255.252"],
       ["Router3", "Fa0/0", "172.16.50.1", "255.255.255.192"]],
      [3.4, 3.4, 4.2, 4.2])
para("گیت‌وی هر دستگاه انتهایی، آدرس پورت روتر شبکه‌ی خودش است:", keep_next=True)
table(["دستگاه", "آدرس IP", "ماسک", "Default Gateway"],
      [["PC0", "192.168.20.2", "255.255.255.0", "192.168.20.1"],
       ["Laptop0", "192.168.20.3", "255.255.255.0", "192.168.20.1"],
       ["PC1", "172.16.50.2", "255.255.255.192", "172.16.50.1"],
       ["Laptop1", "172.16.50.3", "255.255.255.192", "172.16.50.1"],
       ["PC2", "10.20.30.34", "255.255.255.224", "10.20.30.33"],
       ["Laptop2", "10.20.30.35", "255.255.255.224", "10.20.30.33"]],
      [3.0, 4.0, 4.2, 4.0])
para("شکل ۴ تنظیم آدرس PC0 را نشان می‌دهد.", keep_next=True)
figure("pc0-ip.png", 7.5, "شکل ۴: تنظیم IP در PC0")

# ---------------------------------------------------------------- 4
heading("۴. تنظیم آدرس روترها")
para("در CLI هر روتر آدرس پورت‌ها را می‌دهیم و با no shutdown روشنشان می‌کنیم. "
     "بعد از روشن شدن، چراغ پورت‌ها سبز می‌شود.")
heading("Router0", 2)
code(["enable", "configure terminal",
      "interface fastEthernet 0/0", " ip address 10.10.10.1 255.255.255.252",
      " no shutdown", " exit",
      "interface fastEthernet 0/1", " ip address 10.10.10.5 255.255.255.252",
      " no shutdown", " exit",
      "interface ethernet 0/1/0", " ip address 10.10.10.9 255.255.255.252",
      " no shutdown", "end"])
heading("Router2", 2)
code(["enable", "configure terminal",
      "interface fastEthernet 0/0", " ip address 10.10.10.2 255.255.255.252",
      " no shutdown", " exit",
      "interface fastEthernet 0/1", " ip address 192.168.20.1 255.255.255.0",
      " no shutdown", "end"])
heading("Router1", 2)
code(["enable", "configure terminal",
      "interface fastEthernet 0/0", " ip address 10.10.10.6 255.255.255.252",
      " no shutdown", " exit",
      "interface fastEthernet 0/1", " ip address 10.20.30.33 255.255.255.224",
      " no shutdown", "end"])
heading("Router3", 2)
code(["enable", "configure terminal",
      "interface fastEthernet 0/1", " ip address 10.10.10.10 255.255.255.252",
      " no shutdown", " exit",
      "interface fastEthernet 0/0", " ip address 172.16.50.1 255.255.255.192",
      " no shutdown", "end"])
para("شکل ۵ نمونه‌ای از این تنظیمات را در Router3 نشان می‌دهد.", keep_next=True)
figure("router3-cli.png", 13, "شکل ۵: تنظیم پورت‌های Router3")

# ---------------------------------------------------------------- 5
heading("۵. مسیریابی ایستا")
para("با show ip route دیدیم که هر روتر فقط شبکه‌های متصل به خودش را می‌شناسد "
     "(علامت C). Router0 سه شبکه‌ی ناشناس دارد و هر روتر کناری چهار شبکه. برای "
     "هر کدام یک مدخل ایستا اضافه می‌کنیم:")
code(["ip route <Network ID> <Subnet Mask> <Next Hop>"])
para("Next Hop آدرس پورت روتر همسایه است که بسته باید به آن تحویل شود. مسیر "
     "همه‌ی روترهای کناری از Router0 می‌گذرد، پس next hop آن‌ها پورت متصل "
     "Router0 است.")
heading("Router0", 2)
code(["ip route 192.168.20.0 255.255.255.0 10.10.10.2",
      "ip route 10.20.30.32 255.255.255.224 10.10.10.6",
      "ip route 172.16.50.0 255.255.255.192 10.10.10.10"])
heading("Router2", 2)
code(["ip route 10.10.10.4 255.255.255.252 10.10.10.1",
      "ip route 10.10.10.8 255.255.255.252 10.10.10.1",
      "ip route 10.20.30.32 255.255.255.224 10.10.10.1",
      "ip route 172.16.50.0 255.255.255.192 10.10.10.1"])
heading("Router1", 2)
code(["ip route 10.10.10.0 255.255.255.252 10.10.10.5",
      "ip route 10.10.10.8 255.255.255.252 10.10.10.5",
      "ip route 192.168.20.0 255.255.255.0 10.10.10.5",
      "ip route 172.16.50.0 255.255.255.192 10.10.10.5"])
heading("Router3", 2)
code(["ip route 10.10.10.0 255.255.255.252 10.10.10.9",
      "ip route 10.10.10.4 255.255.255.252 10.10.10.9",
      "ip route 192.168.20.0 255.255.255.0 10.10.10.9",
      "ip route 10.20.30.32 255.255.255.224 10.10.10.9"])
para("پس از ثبت مسیرها، هر روتر هر شش شبکه را می‌شناسد. در Router0 سه شبکه با "
     "علامت C و سه شبکه با علامت S دیده می‌شود و در هر روتر کناری دو شبکه "
     "با C و چهار شبکه با S. در مجموع ۱۵ مسیر ایستا تعریف شد. شکل‌های ۶ تا ۹ "
     "خروجی show ip route را نشان می‌دهند.", keep_next=True)
figure("router0-route.png", 13.5, "شکل ۶: جدول مسیریابی Router0")
figure("router2-route.png", 13.5, "شکل ۷: جدول مسیریابی Router2")
figure("router1-route.png", 13.5, "شکل ۸: جدول مسیریابی Router1")
figure("router3-route.png", 13.5, "شکل ۹: جدول مسیریابی Router3")
para("برای ذخیره‌ی تنظیمات، در حالت privileged یکی از این دو دستور کافی است:",
     keep_next=True)
code(["copy running-config startup-config", "write memory"])

# ---------------------------------------------------------------- 6
heading("۶. بررسی ارتباط")
para("از Command Prompt رایانه‌ی PC0 این دستورها را اجرا کردیم:", keep_next=True)
code(["ping 172.16.50.2", "ping 10.20.30.34", "tracert 10.20.30.34"])
para("دریافت Reply یعنی ارتباط برقرار است (شکل ۱۰). ممکن است بسته‌ی اول به "
     "خاطر یادگیری آدرس MAC با ARP، Request timed out بگیرد که طبیعی است. "
     "tracert (شکل ۱۱) مسیر را نشان می‌دهد: 192.168.20.1 (Router2)، "
     "10.10.10.1 (Router0)، 10.10.10.6 (Router1) و در آخر مقصد.", keep_next=True)
figure("pc0-ping.png", 11.5, "شکل ۱۰: ping از PC0 به PC1 و PC2")
figure("pc0-tracert.png", 11.5, "شکل ۱۱: tracert از PC0")

# ---------------------------------------------------------------- 7
heading("۷. نتیجه‌گیری")
para("شبکه‌ای با چهار روتر و سه شبکه‌ی محلی ساخته شد. با افزودن ماژول "
     "WIC-1ENET به روتر مرکزی پورت لازم فراهم شد، لینک‌های بین روترها با ماسک "
     "/30 بهینه آدرس‌دهی شدند و با ۱۵ مسیر ایستا همه‌ی دستگاه‌ها به هم رسیدند.")

doc.save(OUT)
print("saved", OUT)
