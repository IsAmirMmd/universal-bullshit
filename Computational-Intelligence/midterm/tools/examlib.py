# -*- coding: utf-8 -*-
"""Shared helpers: build exam-answer artifacts in the same template as the main notes."""
import re, os
import latex2mathml.converter as _L

HERE = os.path.dirname(os.path.abspath(__file__))
NOTES = os.path.join(HERE, '..', 'computational-intelligence-notes.html')


# ---------- math ----------
def M(tex):
    return _L.convert(tex, display='inline')


def tx(s):
    """Replace $...$ with MathML in a Persian text snippet."""
    return re.sub(r'\$([^$]+)\$', lambda m: M(m.group(1)), s)


def fb(rows):
    """Blue formula box. rows: list of tex or (tex, persian_caption)."""
    out = ['<div class="fb mm">']
    for r in rows:
        if isinstance(r, tuple):
            t, pt = r
            out.append('<div class="row"><span class="pt">%s</span>%s</div>' % (pt, M(t)))
        else:
            out.append('<div class="row">%s</div>' % M(r))
    out.append('</div>')
    return ''.join(out)


def sym(items, title='در این رابطه، هر نماد یعنی:'):
    """Yellow symbol box. items: list of (tex, persian description)."""
    li = ''.join('<li>%s<span class="pt2"> : %s</span></li>' % (M(t), tx(d)) for t, d in items)
    return '<div class="sym"><div class="sh">%s</div><ul>%s</ul></div>' % (title, li)


def cow(text):
    return ('<div class="cow"><div class="ch">پی‌نوشت: توضیح برای گاو (خیلی ساده)</div><p>%s</p></div>' % text)


def note(t):
    return '<div class="note">%s</div>' % tx(t)


def trap(t):
    return '<div class="trap">%s</div>' % tx(t)


def exam(t):
    return '<div class="exam">%s</div>' % tx(t)


def ul(items):
    return '<ul>' + ''.join('<li>%s</li>' % tx(i) for i in items) + '</ul>'


def ol(items):
    return '<ol style="padding-inline-start:24px;margin:4px 0">' + ''.join('<li>%s</li>' % tx(i) for i in items) + '</ol>'


def p(t):
    return '<p style="margin:6px 0">%s</p>' % tx(t)


def table(head, rows, first_right=False):
    h = '<tr>' + ''.join('<th>%s</th>' % tx(c) for c in head) + '</tr>'
    b = ''
    for r in rows:
        cells = []
        for i, c in enumerate(r):
            cls = ' class="r"' if (first_right and i == 0) else ''
            cells.append('<td%s>%s</td>' % (cls, tx(c)))
        b += '<tr>' + ''.join(cells) + '</tr>'
    return '<table>%s%s</table>' % (h, b)


def question(text):
    return '<div class="q"><div class="qt">%s</div></div>' % tx(text)


STAR = {3: '★★★', 2: '★★', 0: ''}


def topic(title, stars, body, cow_text, data_t=None):
    cls = {3: ' s3', 2: ' s2', 0: ''}[stars]
    st = (' ' + STAR[stars]) if stars else ''
    dt = re.sub(r'<[^>]+>', '', data_t or re.sub(r'\$[^$]+\$', '', title))
    body = re.sub(r'(<h4>)(.*?)(</h4>)', lambda m: m.group(1) + tx(m.group(2)) + m.group(3), body)
    return ('<div class="topic%s" data-t="%s">\n<h3>%s%s</h3>\n%s\n%s\n</div>\n'
            % (cls, dt, tx(title), st, body, cow(cow_text)))


def section(sid, title, data_title, topics):
    return ('<section class="session" id="%s" data-title="%s">\n<h2>%s</h2>\n%s</section>\n'
            % (sid, data_title, title, ''.join(topics)))


# ---------- SVG toolkit ----------
FONT = 'Vazirmatn,Tahoma,Cambria Math,Times New Roman,serif'
COL = {'blue': '#3b4cca', 'red': '#d23c3c', 'gray': '#666', 'green': '#2f7d4f', 'ink': '#222a73', 'orange': '#c77700'}


class Svg:
    def __init__(self, w, h, maxw=640):
        self.w, self.h, self.maxw = w, h, maxw
        self.parts = []

    def add(self, s):
        self.parts.append(s)

    def text(self, x, y, s, size=13, anchor='middle', fill='#222', weight=None, italic=False):
        extra = (' font-weight="%s"' % weight if weight else '') + (' font-style="italic"' if italic else '')
        self.add('<text x="%s" y="%s" text-anchor="%s" font-size="%s" fill="%s"%s>%s</text>' % (x, y, anchor, size, fill, extra, s))

    def sub(self, x, y, base, sb, size=14, anchor='middle', fill='#222', sup=None):
        t = '%s<tspan dy="4" font-size="%d">%s</tspan>' % (base, size - 4, sb)
        if sup:
            t += '<tspan dy="-9" dx="-%d" font-size="%d">%s</tspan>' % (size - 4, size - 4, sup)
        self.add('<text x="%s" y="%s" text-anchor="%s" font-size="%s" fill="%s" font-style="italic">%s</text>' % (x, y, anchor, size, fill, t))

    def line(self, x1, y1, x2, y2, color='gray', w=1.4, dash=None, arrow=False):
        d = ' stroke-dasharray="%s"' % dash if dash else ''
        m = ' marker-end="url(#ar_%s)"' % color if arrow else ''
        self.add('<line x1="%s" y1="%s" x2="%s" y2="%s" stroke="%s" stroke-width="%s"%s%s/>' % (x1, y1, x2, y2, COL.get(color, color), w, d, m))

    def path(self, d, color='gray', w=1.4, dash=None, arrow=False, fill='none'):
        da = ' stroke-dasharray="%s"' % dash if dash else ''
        m = ' marker-end="url(#ar_%s)"' % color if arrow else ''
        self.add('<path d="%s" fill="%s" stroke="%s" stroke-width="%s"%s%s/>' % (d, fill, COL.get(color, color), w, da, m))

    def circle(self, x, y, r, fill='#fff', stroke='#3b4cca', w=1.6):
        self.add('<circle cx="%s" cy="%s" r="%s" fill="%s" stroke="%s" stroke-width="%s"/>' % (x, y, r, fill, stroke, w))

    def rect(self, x, y, w, h, fill='#fff', stroke='#3b4cca', sw=1.6, rx=8):
        self.add('<rect x="%s" y="%s" width="%s" height="%s" rx="%s" fill="%s" stroke="%s" stroke-width="%s"/>' % (x, y, w, h, rx, fill, stroke, sw))

    def render(self):
        defs = '<defs>' + ''.join(
            '<marker id="ar_%s" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
            '<path d="M0,0 L10,5 L0,10 z" fill="%s"/></marker>' % (k, v) for k, v in COL.items()) + '</defs>'
        return ('<svg viewBox="0 0 %s %s" width="100%%" style="max-width:%spx;direction:ltr;display:block;margin:8px auto;'
                'background:#fff;border:1px solid #d9ddff;border-radius:10px" font-family="%s" font-size="14">%s%s</svg>'
                % (self.w, self.h, self.maxw, FONT, defs, ''.join(self.parts)))


# ---------- page shell ----------
def read_head(title):
    with open(NOTES, encoding='utf-8') as f:
        lines = f.read().split('\n')
    end = next(i for i, l in enumerate(lines) if l.strip() == '</head>')
    head = '\n'.join(lines[:end + 1])
    head = re.sub(r'<title>.*?</title>', '<title>%s</title>' % title, head, count=1)
    return head


TOC_JS = r"""
<script>
(function(){
  var main=document.getElementById('main'), body=document.getElementById('tocBody');
  var html='', n=0;
  var pct=new Map(), tot=0, acc=0;
  var lec=Array.prototype.slice.call(document.querySelectorAll('section.session'));
  lec.forEach(function(sec){sec.querySelectorAll('.topic').forEach(function(t){tot+=t.textContent.length})});
  lec.forEach(function(sec){sec.querySelectorAll('.topic').forEach(function(t){acc+=t.textContent.length;pct.set(t,Math.round(acc/tot*100))})});
  document.querySelectorAll('section.session').forEach(function(sec){
    var h=sec.querySelector('h2'); var sid=sec.id||('ses'+(++n)); sec.id=sid;
    var hp=h.textContent.split('–');var lab=hp.length>1?hp[0].trim()+' – '+(sec.dataset.title.split('–')[1]||sec.dataset.title).trim():sec.dataset.title;
    html+='<div class="ses"><a href="#'+sid+'" class="s3 s2">'+lab+'</a></div>';
    sec.querySelectorAll('.topic').forEach(function(t,i){
      var id=sid+'-t'+i; t.id=id;
      var cls=t.classList.contains('s3')?'s3':(t.classList.contains('s2')?'s2':'');
      var stars=cls==='s3'?'★★★':(cls==='s2'?'★★':'');
      var pc=pct.has(t)?'<span class="pg">('+pct.get(t)+'%)</span>':'';
      html+='<a href="#'+id+'" class="'+cls+'">'+t.dataset.t+(stars?'<span class="bs">'+stars+'</span>':'')+pc+'</a>';
      var h3=t.querySelector('h3'); if(h3&&pc&&!h3.querySelector('.pg')){h3.insertAdjacentHTML('beforeend',' '+pc)}
    });
  });
  body.innerHTML=html;
  function setMode(m){document.body.classList.remove('hide-ns','only3');if(m)document.body.classList.add(m);
    ['b0','b1','b2'].forEach(function(i){document.getElementById(i).classList.remove('on')});
    document.getElementById(m==='hide-ns'?'b1':m==='only3'?'b2':'b0').classList.add('on');}
  document.getElementById('b1').onclick=function(){setMode('hide-ns')};
  document.getElementById('b2').onclick=function(){setMode('only3')};
  document.getElementById('b0').onclick=function(){setMode('')};
  setMode('');
})();
</script>
"""

LEGEND = ('<div class="legend"><b>راهنمای ستاره‌ها:</b> <span class="bs">★★★</span> بسیار محتمل برای امتحان '
          '|  <span class="bs">★★</span> محتمل  |  بدون ستاره: زمینه‌ای/کم‌احتمال. نوار زرد کنار هر کارت هم همین درجه را نشان می‌دهد.</div>')


def page(title, h1, sub, sections, out_name, footer):
    html = read_head(title)
    html += '\n<body>\n<div class="layout">\n<nav id="toc"><h2>فهرست پاسخ‌ها</h2><div id="tocBody"></div></nav>\n<main id="main">\n'
    html += ('<header class="top">\n<h1>%s</h1>\n<p>%s</p>\n<div class="tools">\n'
             '<button id="b1">فقط سرفصل‌های ستاره‌دار (★★ و ★★★)</button>\n'
             '<button id="b2">فقط ★★★ (بسیار محتمل)</button>\n'
             '<button id="b0">نمایش همه</button>\n</div>\n</header>\n' % (h1, sub))
    html += LEGEND + '\n' + ''.join(sections)
    html += '<p style="text-align:center;color:var(--mut);font-size:13px">%s</p>\n</main>\n</div>\n' % footer
    html += TOC_JS + '</body>\n</html>\n'
    out = os.path.join(HERE, '..', out_name)
    with open(out, 'w', encoding='utf-8') as f:
        f.write(html)
    print('wrote', os.path.abspath(out), len(html))


# ---------- shared figure: MLP with forward/backward phases ----------
def mlp_figure(idx_in='i', idx_h='j', idx_o='k', w_h='w_ji', w_o='w_kj'):
    """3 inputs -> 3 hidden -> 2 outputs; highlight one path; blue forward, red dashed backward."""
    s = Svg(620, 330, 640)
    xs = [70, 250, 430]
    ys_in = [80, 160, 240]
    ys_h = [60, 160, 260]
    ys_o = [100, 220]
    # all weights (light)
    for a in ys_in:
        for b in ys_h:
            s.line(xs[0] + 20, a, xs[1] - 20, b, '#c9cde6', 1)
    for a in ys_h:
        for b in ys_o:
            s.line(xs[1] + 20, a, xs[2] - 20, b, '#c9cde6', 1)
    # highlighted path: in 2 -> hidden 2 -> out 1
    s.line(xs[0] + 20, ys_in[1], xs[1] - 20, ys_h[1], 'blue', 2.2, arrow=True)
    s.line(xs[1] + 20, ys_h[1], xs[2] - 20, ys_o[0], 'blue', 2.2, arrow=True)
    s.line(xs[2] - 20, ys_o[0] + 8, xs[1] + 20, ys_h[1] + 8, 'red', 2.2, dash='6 4', arrow=True)
    s.line(xs[1] - 20, ys_h[1] + 8, xs[0] + 20, ys_in[1] + 8, 'red', 2.2, dash='6 4', arrow=True)
    for n, y in enumerate(ys_in):
        s.circle(xs[0], y, 20, '#eef0ff')
        s.sub(xs[0], y + 5, 'x', str(n + 1), 15)
    for n, y in enumerate(ys_h):
        s.circle(xs[1], y, 20, '#fff8e1', COL['orange'])
        s.sub(xs[1], y + 5, 'y', idx_h if n == 1 else str(n + 1), 15)
    for n, y in enumerate(ys_o):
        s.circle(xs[2], y, 20, '#effaf3', COL['green'])
        s.sub(xs[2], y + 5, 'y', idx_o if n == 0 else '2', 15)
    # error and targets
    s.line(xs[2] + 20, ys_o[0], 520, ys_o[0], 'green', 1.4, arrow=True)
    s.sub(555, ys_o[0] + 5, 'd', idx_o, 15, fill=COL['green'])
    s.text(545, ys_o[0] - 14, 'e = d − y', 12, fill=COL['green'])
    s.line(xs[2] + 20, ys_o[1], 520, ys_o[1], 'green', 1.4, arrow=True)
    s.sub(555, ys_o[1] + 5, 'd', '2', 15, fill=COL['green'])
    # weight labels
    hi, hj, hk = idx_in, idx_h, idx_o
    s.sub((xs[0] + xs[1]) / 2 - 6, 118, w_h.split('_')[0], w_h.split('_')[1], 14, fill=COL['blue'])
    s.sub((xs[1] + xs[2]) / 2 + 4, 125, w_o.split('_')[0], w_o.split('_')[1], 14, fill=COL['blue'])
    s.sub((xs[1] + xs[2]) / 2 + 4, 178, 'δ', hk, 14, fill=COL['red'])
    s.sub((xs[0] + xs[1]) / 2 - 6, 205, 'δ', hj, 14, fill=COL['red'])
    # layer captions
    s.text(xs[0], 306, 'لایه‌ی ' + idx_in + ' (ورودی)', 13, fill='#555')
    s.text(xs[1], 306, 'لایه‌ی ' + idx_h + ' (پنهان)', 13, fill='#555')
    s.text(xs[2], 306, 'لایه‌ی ' + idx_o + ' (خروجی)', 13, fill='#555')
    s.line(30, 322, 70, 322, 'blue', 2, arrow=True)
    s.text(104, 326, 'فاز رو به جلو', 12, 'start', COL['blue'])
    s.line(250, 322, 210, 322, 'red', 2, dash='6 4', arrow=True)
    s.text(206, 326, 'فاز رو به عقب (δ)', 12, 'end', COL['red'])
    return s.render()
