# -*- coding: utf-8 -*-
"""SVG figures shared by both exam-answer artifacts."""
import math
from examlib import Svg, COL


def fig_perceptron_geo():
    s = Svg(520, 300, 560)
    ox, oy, k = 200, 150, 80
    s.line(40, oy, 380, oy, '#bbb', 1)
    s.line(ox, 270, ox, 20, '#bbb', 1)
    s.text(386, oy + 4, 'x₁', 13, 'start', '#777')
    s.text(ox + 6, 18, 'x₂', 13, 'start', '#777')
    # old boundary (perp to w=(1,0)) = vertical axis ; new boundary perp to w'=(0,-1) = horizontal axis
    s.line(ox, 270, ox, 20, 'orange', 2, dash='7 5')
    s.text(ox - 6, 38, 'مرز قبل', 12, 'end', COL['orange'])
    s.line(40, oy, 380, oy, 'green', 2, dash='7 5')
    s.text(60, oy - 8, 'مرز بعد', 12, 'start', COL['green'])
    # vectors
    s.line(ox, oy, ox + k, oy, 'blue', 2.4, arrow=True)
    s.text(ox + k - 4, oy + 18, 'w(n)', 13, 'middle', COL['blue'])
    s.line(ox, oy, ox + k, oy - k, 'red', 2.4, arrow=True)
    s.circle(ox + k, oy - k, 4, COL['red'], COL['red'])
    s.text(ox + k + 8, oy - k - 6, 'x (کلاس دوم؛ اشتباهاً مثبت)', 12, 'start', COL['red'])
    s.line(ox, oy, ox, oy + k, 'green', 2.4, arrow=True)
    s.text(ox + 8, oy + k + 14, 'w(n+1) = w(n) − η x', 13, 'start', COL['green'])
    s.line(ox + k, oy - k + 4, ox + 4, oy + k - 6, '#999', 1.2, dash='3 3', arrow=True)
    s.text(430, 280, 'η = 1', 12, 'middle', '#555')
    return s.render()


def fig_rnn_fold_unfold(steps=3):
    s = Svg(660, 330, 700)
    # folded
    fx = 80
    s.circle(fx, 270, 20, '#eef0ff'); s.sub(fx, 275, 'x', '', 15)
    s.circle(fx, 160, 22, '#fff8e1', COL['orange']); s.sub(fx, 165, 'h', '', 15)
    s.circle(fx, 50, 20, '#effaf3', COL['green']); s.sub(fx, 55, 'o', '', 15)
    s.line(fx, 250, fx, 182, 'blue', 2, arrow=True); s.text(fx - 14, 220, 'U', 14, 'end', COL['blue'])
    s.line(fx, 138, fx, 70, 'blue', 2, arrow=True); s.text(fx - 14, 108, 'V', 14, 'end', COL['blue'])
    s.path('M %d,150 C %d,100 %d,100 %d,140' % (fx + 20, fx + 70, fx + 70, fx + 18), 'red', 2, arrow=True)
    s.text(fx + 82, 106, 'W', 14, 'start', COL['red'])
    s.text(fx, 312, 'شبکه‌ی بازگشتی (جمع‌شده)', 12, 'middle', '#555')
    # arrow =
    s.text(190, 168, '=', 26, 'middle', '#777')
    s.text(190, 195, 'باز کردن', 11, 'middle', '#777')
    s.text(190, 210, 'در زمان', 11, 'middle', '#777')
    xs = [290, 430, 570][:steps]
    s.circle(220, 160, 14, '#fafafa', '#999'); s.sub(220, 165, 'h', '0', 13)
    prev = 234
    for n, x in enumerate(xs):
        t = str(n + 1)
        s.circle(x, 270, 18, '#eef0ff'); s.sub(x, 275, 'x', t, 14)
        s.circle(x, 160, 20, '#fff8e1', COL['orange']); s.sub(x, 165, 'h', t, 14)
        s.circle(x, 50, 18, '#effaf3', COL['green']); s.sub(x, 55, 'o', t, 14)
        s.sub(x, 12, 'L', t, 14, fill=COL['gray'])
        s.line(x, 252, x, 182, 'blue', 2, arrow=True)
        s.line(x, 140, x, 69, 'blue', 2, arrow=True)
        s.line(x, 40, x, 20, '#999', 1)
        s.line(prev, 160, x - 22, 160, 'blue', 2, arrow=True)
        s.line(x - 22, 175, prev + 2, 175, 'red', 1.8, dash='5 4', arrow=True)
        s.text(x - 62, 150, 'W', 13, 'middle', COL['blue'])
        s.text(x - 10, 215, 'U', 13, 'end', COL['blue'])
        s.text(x - 10, 104, 'V', 13, 'end', COL['blue'])
        prev = x + 22
    s.text(430, 312, 'همان U و V و W در هر سه گام تکرار می‌شوند (اشتراک پارامتر)', 12, 'middle', '#555')
    s.line(250, 322, 290, 322, 'blue', 2, arrow=True); s.text(296, 326, 'رو به جلو', 11, 'start', COL['blue'])
    s.line(430, 322, 390, 322, 'red', 2, dash='5 4', arrow=True); s.text(384, 326, 'BPTT', 11, 'end', COL['red'])
    return s.render()


def fig_rnn_arch(kind):
    """kind: hh (hidden->hidden, output each step), oh (output->hidden), last (hidden->hidden, one output at end)."""
    s = Svg(600, 250, 640)
    xs = [130, 300, 470]
    for n, x in enumerate(xs):
        t = str(n + 1)
        s.circle(x, 215, 17, '#eef0ff'); s.sub(x, 220, 'x', t, 14)
        s.circle(x, 125, 19, '#fff8e1', COL['orange']); s.sub(x, 130, 'h', t, 14)
        s.line(x, 198, x, 145, 'blue', 2, arrow=True)
        has_out = (kind != 'last') or (n == 2)
        if has_out:
            s.circle(x, 40, 17, '#effaf3', COL['green']); s.sub(x, 45, 'o', t, 14)
            s.line(x, 106, x, 58, 'blue', 2, arrow=True)
            s.sub(x + 38, 45, 'L', t, 13, fill=COL['gray'])
    for n in range(1, 3):
        a, b = xs[n - 1], xs[n]
        if kind in ('hh', 'last'):
            s.line(a + 21, 125, b - 21, 125, 'red', 2.2, arrow=True)
        else:
            s.line(a + 14, 52, b - 14, 108, 'red', 2.2, arrow=True)
    if kind == 'oh':
        s.text(300, 14, 'هنگام آموزش (teacher forcing) به‌جای o_{t−1} مقدار درست y_{t−1} داده می‌شود', 12, 'middle', COL['red'])
    return s.render()


def fig_lstm():
    s = Svg(640, 340, 700)
    s.rect(20, 52, 560, 250, '#fcfcff', '#bbb', 1.2, 14)
    # top cell line
    s.line(8, 90, 86, 90, 'ink', 2.6)
    s.line(114, 90, 256, 90, 'ink', 2.6)
    s.line(284, 90, 628, 90, 'ink', 2.6, arrow=True)
    s.sub(14, 76, 'C', 't−1', 15, 'start', COL['ink'])
    s.sub(606, 76, 'C', 't', 15, 'end', COL['ink'])
    # forget mult, add
    s.circle(100, 90, 14, '#fff', COL['ink'], 1.8); s.text(100, 96, '×', 18, 'middle', COL['ink'])
    s.circle(270, 90, 14, '#fff', COL['ink'], 1.8); s.text(270, 96, '+', 18, 'middle', COL['ink'])
    s.circle(270, 130, 14, '#fff', COL['ink'], 1.8); s.text(270, 136, '×', 18, 'middle', COL['ink'])
    s.line(270, 116, 270, 104, 'ink', 1.8, arrow=True)
    s.line(100, 178, 100, 104, 'ink', 1.8, arrow=True)
    s.line(200, 178, 200, 130, 'ink', 1.8); s.line(200, 130, 256, 130, 'ink', 1.8, arrow=True)
    s.line(300, 178, 300, 130, 'ink', 1.8); s.line(300, 130, 284, 130, 'ink', 1.8, arrow=True)
    # output branch
    s.line(410, 90, 410, 103, 'ink', 1.8)
    s.rect(386, 103, 48, 28, '#fff8e1', COL['orange'], 1.6, 6); s.text(410, 123, 'tanh', 12, 'middle')
    s.line(410, 131, 410, 146, 'ink', 1.8, arrow=True)
    s.circle(410, 160, 14, '#fff', COL['ink'], 1.8); s.text(410, 166, '×', 18, 'middle', COL['ink'])
    s.line(424, 160, 618, 160, 'ink', 2, arrow=True)
    s.sub(606, 146, 'h', 't', 15, 'end', COL['ink'])
    s.line(410, 178, 410, 174, 'ink', 1.8)
    # gates
    for x, lab, col, fill, nm in [(100, 'σ', COL['blue'], '#eef0ff', 'f'), (200, 'σ', COL['blue'], '#eef0ff', 'i'),
                                  (300, 'tanh', COL['orange'], '#fff8e1', 'C̃'), (410, 'σ', COL['blue'], '#eef0ff', 'o')]:
        s.rect(x - 28, 178, 56, 44, fill, col, 1.8, 8)
        s.text(x, 206, lab, 14, 'middle', col, 'bold')
        s.sub(x + 10, 240, nm, 't', 13, 'start', '#555')
        s.line(x, 270, x, 222, 'ink', 1.8, arrow=True)
        s.circle(x, 270, 3.5, COL['ink'], COL['ink'])
    s.line(30, 270, 410, 270, 'ink', 2)
    s.line(8, 270, 30, 270, 'ink', 2)
    s.sub(8, 290, 'h', 't−1', 14, 'start', COL['ink'])
    s.line(46, 322, 46, 270, 'ink', 1.8, arrow=True)
    s.circle(46, 270, 3.5, COL['ink'], COL['ink'])
    s.sub(46, 336, 'x', 't', 14, 'middle', COL['ink'])
    s.text(500, 262, 'ورودی گیت‌ها: الحاق h(t−1) و x(t)', 12, 'start', '#555')
    s.text(470, 200, 'σ: خروجی ۰ تا ۱ (شیر آب)', 12, 'start', COL['blue'])
    s.text(470, 220, 'tanh: خروجی −۱ تا ۱', 12, 'start', COL['orange'])
    return s.render()


def fig_fuzzy_hedges():
    s = Svg(560, 310, 600)
    ox, oy, W, H = 60, 250, 440, 200
    lo, hi = 150, 200
    s.line(ox, oy, ox + W + 10, oy, '#999', 1.3, arrow=True)
    s.line(ox, oy, ox, oy - H - 14, '#999', 1.3, arrow=True)
    s.text(ox + W + 14, oy + 16, 'قد (cm)', 12, 'end', '#555')
    s.text(ox - 8, oy - H - 18, 'μ', 14, 'end', '#555')
    for v in (150, 160, 170, 180, 190, 200):
        x = ox + (v - lo) / (hi - lo) * W
        s.line(x, oy, x, oy + 5, '#999', 1)
        s.text(x, oy + 18, str(v), 11, 'middle', '#777')
    for v in (0, 0.5, 1):
        y = oy - v * H
        s.line(ox - 4, y, ox, y, '#999', 1)
        s.text(ox - 8, y + 4, str(v), 11, 'end', '#777')

    def mu(x):
        return max(0.0, min(1.0, (x - 160) / 30.0))

    def curve(f, color, dash=None):
        pts = []
        for i in range(0, 101):
            xv = lo + (hi - lo) * i / 100.0
            pts.append('%s%.1f,%.1f' % ('M' if i == 0 else 'L', ox + (xv - lo) / (hi - lo) * W, oy - f(mu(xv)) * H))
        s.path(' '.join(pts), color, 2.4, dash)
    curve(lambda m: m, 'blue')
    curve(lambda m: m * m, 'red')
    curve(lambda m: math.sqrt(m), 'green')
    curve(lambda m: 1 - m, 'orange', '6 4')
    s.text(ox + W - 6, oy - H - 6, 'بلند', 12, 'end', COL['blue'])
    lg = [('بلند: μ', 'blue'), ('خیلی بلند: μ²', 'red'), ('تقریباً بلند: √μ', 'green'), ('بلند نیست: 1−μ', 'orange')]
    for i, (t, c) in enumerate(lg):
        s.line(70, 30 + i * 18, 96, 30 + i * 18, c, 3)
        s.text(102, 34 + i * 18, t, 12, 'start', '#333')
    return s.render()


def fig_fis_io():
    s = Svg(600, 300, 640)
    rows = [(55, 1, 1, 'SISO'), (150, 2, 1, 'MISO'), (245, 2, 2, 'MIMO')]
    for y, ni, no, name in rows:
        s.rect(250, y - 30, 100, 60, '#fff8e1', COL['orange'], 1.8, 10)
        s.text(300, y + 5, 'FIS', 15, 'middle', COL['orange'], 'bold')
        for i in range(ni):
            yy = y if ni == 1 else y - 14 + i * 28
            s.line(150, yy, 250, yy, 'blue', 2, arrow=True)
            s.sub(140, yy + 5, 'x', str(i + 1) if ni > 1 else '', 14, 'end', COL['blue'])
        for i in range(no):
            yy = y if no == 1 else y - 14 + i * 28
            s.line(350, yy, 450, yy, 'green', 2, arrow=True)
            s.sub(462, yy + 5, 'y', str(i + 1) if no > 1 else '', 14, 'start', COL['green'])
        s.text(560, y + 5, name, 15, 'middle', COL['ink'], 'bold')
    return s.render()


def fig_aco_bridge():
    s = Svg(600, 300, 640)
    s.circle(60, 150, 26, '#eef0ff'); s.text(60, 155, 'لانه', 13)
    s.circle(540, 150, 26, '#effaf3', COL['green']); s.text(540, 155, 'غذا', 13)
    s.path('M 86,150 C 200,150 400,150 514,150', COL['green'], 9)
    s.path('M 84,165 C 160,290 440,290 516,165', COL['gray'], 2.4, '7 5')
    s.text(300, 138, 'مسیر کوتاه: مورچه‌ها زودتر رفت‌وبرگشت می‌کنند، فرومون غلیظ', 12, 'middle', COL['green'])
    s.text(300, 285, 'مسیر بلند: فرومون کم‌تر و زودتر تبخیر', 12, 'middle', '#666')
    for x in (150, 250, 350, 450):
        s.circle(x, 150, 4.5, '#333', '#333')
    for x in (190, 410):
        s.circle(x, 262, 4.5, '#333', '#333')
    s.text(300, 20, 'آزمایش پل دوگانه: بازخورد مثبت فرومون، مسیر کوتاه‌تر را برنده می‌کند', 13, 'middle', COL['ink'], 'bold')
    return s.render()


def fig_aco_graph():
    s = Svg(560, 270, 600)
    nodes = {'i': (90, 135), 'j': (300, 55), 'l': (300, 215), 'g': (500, 135)}
    for (a, b, w) in [('i', 'j', 8), ('i', 'l', 3), ('j', 'g', 3), ('l', 'g', 6)]:
        s.line(nodes[a][0], nodes[a][1], nodes[b][0], nodes[b][1], '#7c86e0', w)
    for k, (x, y) in nodes.items():
        s.circle(x, y, 22, '#eef0ff')
        s.text(x, y + 5, k if k != 'g' else 'n', 16, 'middle', COL['ink'], 'bold', True)
    s.text(180, 80, 'τᵢⱼ  و  ηᵢⱼ = 1/dᵢⱼ', 13, 'middle', COL['ink'])
    s.text(180, 205, 'τᵢₗ ، ηᵢₗ', 13, 'middle', '#555')
    s.text(280, 262, 'ضخامت یال = مقدار فرومون τ؛ مورچه‌ی k در گره‌ی i است و باید j یا l را برگزیند', 12, 'middle', '#555')
    return s.render()


def fig_grid_placement():
    s = Svg(470, 340, 480)
    c0, r0, cs = 30, 15, 31
    for r in range(10):
        for c in range(10):
            x, y = c0 + c * cs, r0 + r * cs
            forb = r in (4, 5) and c in (4, 5)
            s.rect(x, y, cs, cs, '#fde2e2' if forb else '#fff', '#c9cde6', 1, 0)
            if forb:
                s.text(x + cs / 2, y + cs / 2 + 5, '×', 15, 'middle', COL['red'])
    objs = [(2, 2), (2, 7), (7, 2), (7, 7), (4, 9)]
    ctr = lambda r, c: (c0 + c * cs + cs / 2, r0 + r * cs + cs / 2)
    x, y = ctr(2, 2)
    s.add('<circle cx="%s" cy="%s" r="%s" fill="rgba(59,76,202,.10)" stroke="%s" stroke-width="1.6" stroke-dasharray="6 4"/>' % (x, y, 3 * cs, COL['blue']))
    for i, (r, c) in enumerate(objs):
        x, y = ctr(r, c)
        s.circle(x, y, 7, COL['blue'], '#fff', 1.5)
    x, y = ctr(2, 2)
    s.line(x, y, x + 3 * cs, y, 'red', 1.6)
    s.text(x + 1.5 * cs, y - 5, 'R=3', 12, 'middle', COL['red'])
    s.text(c0 + 5 * cs, 338, 'ناحیه‌ی ×: مرکزیِ ممنوع ۲×۲  |  نقطه‌ها: یک کروموزوم معتبر', 12, 'middle', '#555')
    return s.render()
