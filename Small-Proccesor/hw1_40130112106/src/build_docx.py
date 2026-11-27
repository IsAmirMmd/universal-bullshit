# -*- coding: utf-8 -*-
"""Build one RTL Word file per snippet from content.py.

Usage: python build_docx.py [output_dir]   (default: parent folder of src/)
"""
import os
import re
import sys

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from content import DOCS  # noqa: E402

FA_FONT = "Vazirmatn"
CODE_FONT = "Consolas"
ZWNJ = "‌"
HEADER = "تمرین ۱ ریزپردازنده، شماره دانشجویی ۴۰۱۳۰۱۱۲۱۰۶"

# A Latin chunk: starts with a letter/digit (or "(" right before one), ends with a
# letter/digit or ")", and holds no Persian character in between.
LATIN = re.compile(
    r"(?:[A-Za-z0-9]|\((?=[A-Za-z0-9]))(?:[^؀-ۿ‌«»\n]*[A-Za-z0-9)\]])?"
)
FLAGS_ONLY = re.compile(r"^[A-Z]{2}(, [A-Z]{2})+$")
PERSIAN = re.compile(r"[؀-ۿ]")


NBSP_AROUND_OP = re.compile(r"(?<=[۰-۹)]) (?=[×=])|(?<=[×=]) (?=[۰-۹(])")


def fa(s):
    # keep short equations such as «۳ × ۲ = ۶» on one line
    return NBSP_AROUND_OP.sub(" ", s.replace("~", ZWNJ))


# OOXML child order (schema sequences) for the containers we touch.
ORDER = {
    "w:pPr": "pStyle keepNext keepLines pageBreakBefore framePr widowControl numPr "
             "suppressLineNumbers pBdr shd tabs suppressAutoHyphens kinsoku wordWrap "
             "overflowPunct topLinePunct autoSpaceDE autoSpaceDN bidi adjustRightInd "
             "snapToGrid spacing ind contextualSpacing mirrorIndents suppressOverlap jc "
             "textDirection textAlignment textboxTightWrap outlineLvl divId cnfStyle rPr "
             "sectPr pPrChange",
    "w:rPr": "rStyle rFonts b bCs i iCs caps smallCaps strike dstrike outline shadow "
             "emboss imprint noProof snapToGrid vanish webHidden color spacing w kern "
             "position sz szCs highlight u effect bdr shd fitText vertAlign rtl cs em "
             "lang eastAsianLayout specVanish oMath",
    "w:tblPr": "tblStyle tblpPr tblOverlap bidiVisual tblStyleRowBandSize "
               "tblStyleColBandSize tblW jc tblCellSpacing tblInd tblBorders shd "
               "tblLayout tblCellMar tblLook",
    "w:sectPr": "headerReference footerReference footnotePr endnotePr type pgSz pgMar "
                "paperSrc pgBorders lnNumType pgNumType cols formProt vAlign noEndnote "
                "titlePg textDirection bidi rtlGutter docGrid printerSettings sectPrChange",
}
ORDER = {k: ["w:" + t for t in v.split()] for k, v in ORDER.items()}


def _el(parent, tag, **attrs):
    """Add (or reuse) child `tag`, placed where the schema sequence wants it."""
    e = parent.find(qn(tag))
    if e is None:
        e = OxmlElement(tag)
        seq = ORDER.get(parent.tag.replace(
            "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}", "w:"))
        if seq and tag in seq:
            idx = seq.index(tag)
            later = {qn(t) for t in seq[idx + 1:]}
            for i, child in enumerate(parent):
                if child.tag in later:
                    parent.insert(i, e)
                    break
            else:
                parent.append(e)
        else:
            parent.append(e)
    for k, v in attrs.items():
        e.set(qn(k), v)
    return e


def _set_fonts(rPr, font):
    rf = _el(rPr, "w:rFonts")
    for a in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        rf.set(qn(a), font)


def persianize_styles(doc, size=11):
    st = doc.styles["Normal"]
    st.font.name = FA_FONT
    st.font.size = Pt(size)
    rPr = st.element.get_or_add_rPr()
    _set_fonts(rPr, FA_FONT)
    _el(rPr, "w:rtl")
    _el(rPr, "w:szCs", **{"w:val": str(size * 2)})
    _el(st.element.get_or_add_pPr(), "w:bidi")
    for i in (1, 2):
        h = doc.styles[f"Heading {i}"]
        h.font.name = FA_FONT
        h.font.color.rgb = RGBColor(0, 0, 0)
        hr = h.element.get_or_add_rPr()
        _set_fonts(hr, FA_FONT)
        rf = hr.find(qn("w:rFonts"))
        for a in ("w:asciiTheme", "w:hAnsiTheme", "w:eastAsiaTheme", "w:cstheme"):
            rf.attrib.pop(qn(a), None)
        _el(hr, "w:rtl")
        _el(h.element.get_or_add_pPr(), "w:bidi")


def rtl_par(p, space_after=4, line=1.3):
    pPr = p._p.get_or_add_pPr()
    _el(pPr, "w:bidi")
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.line_spacing = line
    _el(pPr, "w:jc", **{"w:val": "start"})
    return p


def ltr_par(p, space_after=0, align="left"):
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.line_spacing = 1.1
    pPr = p._p.get_or_add_pPr()
    _el(pPr, "w:bidi", **{"w:val": "0"})   # Normal style is RTL; switch it off here
    _el(pPr, "w:jc", **{"w:val": align})
    return p


def run(p, text, size=11, bold=False, rtl=True, font=FA_FONT):
    r = p.add_run(text)
    r.bold = bold
    r.font.size = Pt(size)
    rPr = r._r.get_or_add_rPr()
    _set_fonts(rPr, font)
    if bold:
        _el(rPr, "w:bCs")
    _el(rPr, "w:rtl", **({} if rtl else {"w:val": "0"}))
    _el(rPr, "w:szCs", **{"w:val": str(int(size * 2))})
    return r


def _balance(chunk):
    while chunk.endswith(")") and chunk.count(")") > chunk.count("("):
        chunk = chunk[:-1]
    while chunk.startswith("(") and chunk.count("(") > chunk.count(")"):
        chunk = chunk[1:]
    return chunk


def mixed(p, text, size=11, bold=False):
    """Persian text with embedded Latin: Persian parts as RTL runs, Latin as LTR runs."""
    text = fa(text)
    pos = 0
    for m in LATIN.finditer(text):
        chunk = _balance(m.group())
        start = m.start() + m.group().index(chunk)
        end = start + len(chunk)
        if start < pos:
            continue
        if start > pos:
            run(p, text[pos:start], size, bold)
        # a wrapped LTR chunk inside an RTL line reads scrambled; keep short ones whole
        shown = chunk.replace(" ", " ") if len(chunk) <= 30 else chunk
        run(p, shown, size, bold, rtl=False)
        pos = end
    if pos < len(text):
        run(p, text[pos:], size, bold)
    return p


def keep_next(p):
    pPr = p._p.get_or_add_pPr()
    _el(pPr, "w:keepNext")
    _el(pPr, "w:keepLines")


def heading(doc, text, level):
    p = doc.add_heading("", level=level)
    rtl_par(p, space_after=6)
    p.paragraph_format.space_before = Pt(14 if level == 2 else 0)
    mixed(p, text, size=16 if level == 1 else 13, bold=True)
    keep_next(p)
    return p


def body(doc, text, bold=False, size=11):
    p = rtl_par(doc.add_paragraph())
    mixed(p, text, size=size, bold=bold)
    return p


def _cell_width(cell, cm):
    tcPr = cell._tc.get_or_add_tcPr()
    w = tcPr.find(qn("w:tcW"))
    if w is None:
        w = _el(tcPr, "w:tcW")
    w.set(qn("w:w"), str(int(cm * 567)))
    w.set(qn("w:type"), "dxa")


def _table(doc, rows, cols, widths, rtl=True):
    t = doc.add_table(rows=rows, cols=cols)
    t.style = doc.styles["Table Grid"]
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    tblPr = t._tbl.tblPr
    if rtl:
        _el(tblPr, "w:bidiVisual")
    for col, cm in zip(t.columns, widths):
        col.width = Cm(cm)
    for row in t.rows:
        for c, cm in zip(row.cells, widths):
            _cell_width(c, cm)
    for row in t.rows:
        _el(row._tr.get_or_add_trPr(), "w:cantSplit")
    return t


def _repeat_header(row):
    _el(row._tr.get_or_add_trPr(), "w:tblHeader", **{"w:val": "true"})


def fill_cell(cell, text, kind, bold=False, size=10, center=False):
    """kind: 'fa' (Persian/mixed, RTL) or 'code' (LTR monospace)."""
    lines = text.split("\n")
    first = cell.paragraphs[0]
    for i, line in enumerate(lines):
        p = first if i == 0 else cell.add_paragraph()
        if kind == "code":
            ltr_par(p, align="center" if center else "left")
            run(p, line, size=size, bold=bold, rtl=False, font=CODE_FONT)
        else:
            rtl_par(p, space_after=0, line=1.15)
            if center:
                _el(p._p.get_or_add_pPr(), "w:jc", **{"w:val": "center"})
            mixed(p, line, size=size, bold=bold)


def code_block(doc, lines, numbered=True):
    t = _table(doc, 1, 1, [17.0], rtl=False)
    cell = t.rows[0].cells[0]
    width = len(str(len(lines)))
    text = "\n".join(
        (f"{i:>{width}}  {l}" if numbered else l) for i, l in enumerate(lines, 1)
    )
    fill_cell(cell, text, "code", size=10.5)
    doc.add_paragraph().paragraph_format.space_after = Pt(0)


def analysis_table(doc, rows):
    widths = [1.3, 4.0, 7.3, 4.4]
    t = _table(doc, len(rows) + 1, 4, widths)
    hdr = t.rows[0]
    _repeat_header(hdr)
    for c, h in zip(hdr.cells, ["ردیف", "دستور", "کاری که انجام می~دهد", "داده~هایی که تغییر می~کند"]):
        fill_cell(c, h, "fa", bold=True)
    to_fa = str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")
    for i, (ins, desc, chg) in enumerate(rows, 1):
        cells = t.rows[i].cells
        fill_cell(cells[0], str(i).translate(to_fa), "fa")
        fill_cell(cells[1], ins, "code")
        fill_cell(cells[2], desc, "fa")
        chg = chg.replace("  (if", "\n(if")
        chg = "\n".join(
            l.replace(", ", ",") if FLAGS_ONLY.match(l)
            else l.replace(", ", "\n") if len(l) > 22 and not l.startswith("(if")
            else l
            for l in chg.split("\n"))
        fill_cell(cells[3], chg,
                  "code" if chg != "—" else "fa", size=9.5)


def trace_table(doc, tr):
    p = body(doc, tr["caption"], bold=True)
    keep_next(p)
    n = len(tr["headers"])
    widths = [17.0 / n] * n
    t = _table(doc, len(tr["rows"]) + 1, n, widths)
    _repeat_header(t.rows[0])
    for c, h in zip(t.rows[0].cells, tr["headers"]):
        fill_cell(c, h, "fa", bold=True, center=True)
    for r, vals in enumerate(tr["rows"], 1):
        for c, v in zip(t.rows[r].cells, vals):
            fill_cell(c, v, "fa" if PERSIAN.search(v) else "code", center=True)
    doc.add_paragraph().paragraph_format.space_after = Pt(0)


def build(d, out_dir):
    doc = Document()
    persianize_styles(doc)
    sec = doc.sections[0]
    sec.page_width, sec.page_height = Cm(21.0), Cm(29.7)
    sec.left_margin = sec.right_margin = Cm(2.0)
    sec.top_margin = sec.bottom_margin = Cm(2.0)
    _el(sec._sectPr, "w:bidi")

    hp = sec.header.paragraphs[0]
    rtl_par(hp, space_after=0)
    mixed(hp, HEADER, size=9)

    heading(doc, d["title"], 1)
    body(doc, "منبع: " + d["source"], size=10)

    if d["statement"]:
        heading(doc, "صورت مسئله", 2)
        body(doc, d["statement"])

    heading(doc, "کد", 2)
    code_block(doc, d["code"])

    heading(doc, "تحلیل خط به خط", 2)
    body(doc, "شماره~ی ردیف~ها با شماره~ی خطوط کد بالا یکی است. در ستون آخر، فهرست پرچم~ها یعنی این دستور آن پرچم~ها را به~روز می~کند.", size=10)
    analysis_table(doc, d["rows"])
    doc.add_paragraph().paragraph_format.space_after = Pt(0)

    heading(doc, "ردیابی اجرا", 2)
    for tr in d["traces"]:
        trace_table(doc, tr)
    if d["final_state"]:
        p = body(doc, "وضعیت نهایی ثبات~ها:", bold=True)
        keep_next(p)
        code_block(doc, [d["final_state"]], numbered=False)

    heading(doc, "عملکرد کد", 2)
    for para in d["result"]:
        body(doc, para)
    if d["hl_code"]:
        code_block(doc, d["hl_code"], numbered=False)
    p = rtl_par(doc.add_paragraph(), space_after=6)
    mixed(p, "جمع~بندی: ", bold=True)
    mixed(p, d["verdict"], bold=True)

    if d["notes"]:
        heading(doc, "نکته~ها", 2)
        for n in d["notes"]:
            p = rtl_par(doc.add_paragraph())
            # in a bidi paragraph w:left is the start (visual right) edge
            p.paragraph_format.left_indent = Cm(0.5)
            p.paragraph_format.first_line_indent = Cm(-0.5)
            run(p, "•  ")
            mixed(p, n)

    path = os.path.join(out_dir, d["file"])
    doc.save(path)
    return path


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(
        os.path.dirname(os.path.abspath(__file__)))
    for d in DOCS:
        print(build(d, out))


if __name__ == "__main__":
    main()
