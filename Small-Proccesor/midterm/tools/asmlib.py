# -*- coding: utf-8 -*-
"""Helpers for the 8086 midterm notes artifact (RTL page, Vazirmatn, LTR code tables)."""
import base64
import html
import os

FONT_DIR = os.path.expanduser("~/.claude/skills/persian-writing/assets/fonts")
FONTS = [(400, "Vazirmatn-Regular.ttf"), (500, "Vazirmatn-Medium.ttf"),
         (700, "Vazirmatn-Bold.ttf"), (900, "Vazirmatn-Black.ttf")]


def font_faces():
    out = []
    for w, name in FONTS:
        with open(os.path.join(FONT_DIR, name), "rb") as f:
            b = base64.b64encode(f.read()).decode()
        out.append('@font-face{font-family:"Vazirmatn";font-weight:%d;font-display:swap;'
                   'src:url(data:font/ttf;base64,%s) format("truetype");}' % (w, b))
    return "\n".join(out)


CSS = """
:root{--ink:#1d2433;--mute:#5b6577;--line:#d9dfea;--paper:#f6f8fc;--card:#fff;
--brand:#2563a8;--brand2:#e0ecfa;--ok:#157347;--okbg:#e6f4ec;--warn:#9a5b00;--warnbg:#fff3dc;
--bad:#a12d2d;--badbg:#fbe9e9;--code:#0f1b2d;--codefg:#e8eefc;}
*{box-sizing:border-box}
html{scroll-behavior:smooth}
body{margin:0;background:var(--paper);color:var(--ink);font-family:"Vazirmatn",Tahoma,sans-serif;
font-size:16px;line-height:2;}
.wrap{max-width:1020px;margin:0 auto;padding:28px 18px 80px}
header.hero{background:linear-gradient(135deg,#1f4f86,#2f7bc4);color:#fff;border-radius:18px;
padding:30px 30px 26px;margin-bottom:22px}
header.hero h1{margin:0 0 6px;font-weight:900;font-size:30px;line-height:1.6}
header.hero p{margin:0;opacity:.92;font-size:15px}
.chips{display:flex;flex-wrap:wrap;gap:8px;margin-top:14px}
.chips span{background:rgba(255,255,255,.17);border-radius:999px;padding:1px 12px;font-size:13px}
nav.toc{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:16px 22px;margin-bottom:26px}
nav.toc h2{margin:0 0 6px;font-size:17px}
nav.toc ol{margin:0;padding-inline-start:22px;columns:2;column-gap:30px}
nav.toc a{color:var(--brand);text-decoration:none}
nav.toc a:hover{text-decoration:underline}
section.sec{background:var(--card);border:1px solid var(--line);border-radius:16px;padding:22px 26px;margin-bottom:24px}
section.sec>h2{margin:0 0 4px;font-size:23px;font-weight:900;color:#17406f;border-bottom:3px solid var(--brand2);
padding-bottom:6px}
h3{font-size:18px;font-weight:700;margin:26px 0 4px;color:#1b4f8a}
h3::before{content:"";display:inline-block;width:9px;height:9px;background:var(--brand);border-radius:2px;
margin-inline-start:8px}
h4{font-size:16px;font-weight:700;margin:18px 0 2px;color:#34415a}
p{margin:6px 0}
ul,ol{margin:6px 0;padding-inline-start:24px}
li{margin:2px 0}
code,.ltr{direction:ltr;unicode-bidi:isolate;font-family:Consolas,"Cascadia Mono","Courier New",monospace}
code{background:#eef2fa;border:1px solid #dbe3f2;border-radius:5px;padding:0 5px;font-size:.88em;color:#12306a}
table{border-collapse:collapse;width:100%;margin:10px 0;font-size:14.5px}
th,td{border:1px solid var(--line);padding:5px 10px;vertical-align:top}
th{background:#eaf1fb;font-weight:700;text-align:center}
tbody tr:nth-child(even){background:#fafbfe}
td.c{text-align:center}
.tw{overflow-x:auto}
.codebox{margin:14px 0 4px;border:1px solid #c9d4e8;border-radius:12px;overflow:hidden}
.codebox .cap{background:#e9f0fb;padding:5px 14px;font-weight:700;font-size:14.5px;color:#17406f;
border-bottom:1px solid #c9d4e8}
.codebox table{margin:0;border:0;font-size:14px}
.codebox th{background:#f1f5fc}
.codebox td{border-inline:0;border-top:1px solid #e3e9f5;border-bottom:0}
.codebox td.n{width:34px;text-align:center;color:var(--mute);font-size:12.5px}
.codebox td.i{direction:ltr;text-align:left;white-space:pre;background:var(--code);color:var(--codefg);
font-family:Consolas,"Cascadia Mono","Courier New",monospace;font-size:13.5px;width:34%;unicode-bidi:isolate}
.codebox td.i.lab{color:#ffd479}
.codebox td.s{unicode-bidi:plaintext;text-align:start;font-family:Consolas,monospace;font-size:13px;color:#14507a;
width:22%}
.codebox tr.lab td{background-image:none}
.purpose{border-radius:10px;padding:10px 16px;margin:4px 0 20px;background:var(--okbg);border:1px solid #b9dfc9}
.purpose b.t{color:var(--ok)}
.purpose .pc{direction:ltr;text-align:left;background:#fff;border:1px dashed #9ccbb0;border-radius:8px;
padding:4px 12px;margin:6px 0;font-family:Consolas,monospace;font-size:13.5px;white-space:pre;unicode-bidi:isolate}
.note,.warn,.tip{border-radius:10px;padding:8px 16px;margin:10px 0}
.note{background:var(--brand2);border:1px solid #bcd3ef}
.warn{background:var(--warnbg);border:1px solid #f0d3a0}
.tip{background:#efe9fb;border:1px solid #d3c6f0}
.calc{direction:ltr;background:#101a2c;color:#dfe8fa;border-radius:10px;padding:10px 16px;
margin:8px 0;font-family:Consolas,"Cascadia Mono",monospace;font-size:13.5px;line-height:1.75;overflow-x:auto;unicode-bidi:isolate}
.calc .ln{white-space:pre}
.calc .ln.rt{direction:rtl;text-align:right}
.calc .h{color:#ffd479}.calc .g{color:#86efac}.calc .r{color:#fca5a5}.calc .m{color:#8aa0c4}
.formula{direction:rtl;text-align:center;background:#f3f6fc;border:1px solid var(--line);
border-radius:10px;padding:6px 10px;margin:8px 0;font-size:15px;}
footer{color:var(--mute);font-size:13px;text-align:center;margin-top:30px}
@media(max-width:700px){nav.toc ol{columns:1}.codebox td.i{width:auto}.wrap{padding:12px 8px 60px}
section.sec{padding:16px 12px}}
@media print{body{background:#fff}.wrap{max-width:none;padding:0}section.sec{break-inside:auto;border:0;padding:0}
.codebox,.purpose,.calc{break-inside:avoid}}
"""


def esc(s):
    return html.escape(s, quote=False)


import re
_PAREN = re.compile(r"\(([^()]*[؀-ۿ][^()]*)\)")


def fix_bidi(s):
    """Wrap '(...)' groups that contain Persian in an RTL isolate so the parentheses sit on the right sides."""
    return _PAREN.sub(lambda m: '<bdi dir="rtl">(%s)</bdi>' % m.group(1), s)


def code_table(rows, caption=None, head=("#", "دستور", "کار دستور", "اثر / وضعیت پس از اجرا")):
    """rows: (code, what[, state]) ; code starting with ';' or ending with ':' is shown as a label/comment line."""
    h = ['<div class="codebox">']
    if caption:
        h.append('<div class="cap">%s</div>' % caption)
    h.append('<div class="tw"><table><thead><tr>%s</tr></thead><tbody>' %
             "".join("<th>%s</th>" % x for x in head))
    n = 0
    for r in rows:
        c, what = r[0], r[1]
        st = r[2] if len(r) > 2 else ""
        n += 1
        lab = " lab" if c.rstrip().endswith(":") else ""
        h.append('<tr class="%s"><td class="n">%d</td><td class="i%s">%s</td><td>%s</td><td class="s">%s</td></tr>'
                 % (lab.strip(), n, lab, esc(c), what, fix_bidi(esc(st))))
    h.append("</tbody></table></div></div>")
    return "\n".join(h)


def purpose(text, pseudo=None, result=None, title="این قطعه کد برای چه کاری است؟"):
    h = ['<div class="purpose"><b class="t">%s</b><p>%s</p>' % (title, text)]
    if pseudo:
        h.append('<div class="pc">%s</div>' % esc(pseudo))
    if result:
        h.append("<p><b>نتیجه‌ی نهایی:</b> %s</p>" % result)
    h.append("</div>")
    return "\n".join(h)


def calc(text):
    """Pre-formatted LTR block. Markup allowed: <span class=h|g|r|m>."""
    def ln(l):
        if not l.strip():
            return '<div class="ln">&nbsp;</div>'
        plain = re.sub(r"<[^>]+>", "", l).lstrip()
        cls = "ln rt" if plain and "؀" <= plain[0] <= "ۿ" else "ln"
        return '<div class="%s">%s</div>' % (cls, fix_bidi(l))
    lines = "".join(ln(l) for l in text.split(chr(10)))
    return '<div class="calc">%s</div>' % lines


def table(head, rows, cls=""):
    h = ['<div class="tw"><table class="%s"><thead><tr>%s</tr></thead><tbody>' %
         (cls, "".join("<th>%s</th>" % x for x in head))]
    for r in rows:
        h.append("<tr>%s</tr>" % "".join("<td>%s</td>" % x for x in r))
    h.append("</tbody></table></div>")
    return "\n".join(h)


def box(kind, text):
    return '<div class="%s">%s</div>' % (kind, text)


_PROT_CLS = ("calc", "pc", "formula", "ln", " i", " s", '"i', '"s', "codebox")
_NEG = re.compile(r"(?<![\w؀-ۿ.])([−+]\d+(?:\.\d+)?)")


def isolate_signed(h):
    """Wrap signed numbers (e.g. −5, +127) in RTL prose in an LTR isolate so the sign stays on the left."""
    out, stack = [], []
    for part in re.split(r"(<[^>]+>)", h):
        if part.startswith("<"):
            m = re.match(r"<(/?)([a-zA-Z0-9]+)([^>]*)>", part)
            if m:
                close, name, attrs = m.groups()
                void = name.lower() in ("meta", "br", "hr", "img", "input") or attrs.endswith("/")
                if not close and not void:
                    prot = name in ("code", "bdi", "style", "pre", "title") or any(
                        k in attrs for k in ('class="calc', 'class="pc', 'class="formula', 'class="ln',
                                             'class="i', 'class="s"', 'class="s '))
                    stack.append(prot)
                elif close and stack:
                    stack.pop()
            out.append(part)
        else:
            out.append(part if any(stack) else _NEG.sub(lambda m: '<bdi dir="ltr">%s</bdi>' % m.group(1), part))
    return "".join(out)


def page(title, sections, toc):
    """sections: list of (id, title, body_html)."""
    lis = "".join('<li><a href="#%s">%s</a></li>' % (i, t) for i, t, _ in sections)
    body = "".join('<section class="sec" id="%s"><h2>%d. %s</h2>%s</section>' % (i, k + 1, t, b)
                   for k, (i, t, b) in enumerate(sections))
    doc = ('<!DOCTYPE html>\n<html dir="rtl" lang="fa"><head><meta charset="utf-8"/>'
            '<meta name="viewport" content="width=device-width, initial-scale=1"/>'
            '<title>%s</title><style>%s\n%s</style></head><body><div class="wrap">%s'
            '<nav class="toc"><h2>فهرست مطالب</h2><ol>%s</ol></nav>%s'
            '<footer>برگرفته از جزوه‌ها و PDFهای میان‌ترم ریزپردازنده و فایل 8086_basics.asm</footer>'
            '</div></body></html>') % (title, font_faces(), CSS, toc, lis, body)
    return isolate_signed(doc)
