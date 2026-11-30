"""Builds hw1.html from template.html using the results of ga.py.
Run:  python build_report.py"""
import html, os
from ga import *


# ---------- SVG helpers ----------
COLORS = ['#e4572e', '#17bebb', '#d9a400', '#4c5c68', '#76b041', '#a23b72', '#2e86ab']


def line_chart(series, xlabel, ylabel, w=720, h=380):
    ml, mr, mt, mb = 60, 20, 20, 50
    n = max(len(v) for _, v in series)
    lo = min(min(v) for _, v in series)
    hi = max(max(v) for _, v in series)
    if hi == lo:
        hi = lo + 1
    X = lambda i: ml + (w - ml - mr) * i / (n - 1)
    Y = lambda v: h - mb - (h - mt - mb) * (v - lo) / (hi - lo)
    s = [f'<svg viewBox="0 0 {w} {h}" xmlns="http://www.w3.org/2000/svg" class="chart">']
    for k in range(6):
        v = lo + (hi - lo) * k / 5
        s.append(f'<line x1="{ml}" x2="{w-mr}" y1="{Y(v):.1f}" y2="{Y(v):.1f}" stroke="#e5e5e5"/>'
                 f'<text x="{ml-6}" y="{Y(v)+4:.1f}" text-anchor="end" font-size="11">{v:.0f}</text>')
    for k in range(6):
        i = (n - 1) * k / 5
        s.append(f'<text x="{X(i):.1f}" y="{h-mb+16}" text-anchor="middle" font-size="11">{i:.0f}</text>')
    s.append(f'<line x1="{ml}" x2="{w-mr}" y1="{h-mb}" y2="{h-mb}" stroke="#333"/>'
             f'<line x1="{ml}" x2="{ml}" y1="{mt}" y2="{h-mb}" stroke="#333"/>')
    s.append(f'<text x="{(ml+w-mr)/2}" y="{h-10}" text-anchor="middle" font-size="12">{xlabel}</text>')
    s.append(f'<text transform="translate(14,{(mt+h-mb)/2}) rotate(-90)" text-anchor="middle" font-size="12">{ylabel}</text>')
    for k, (name, v) in enumerate(series):
        pts = ' '.join(f'{X(i):.1f},{Y(y):.1f}' for i, y in enumerate(v))
        s.append(f'<polyline fill="none" stroke="{COLORS[k%7]}" stroke-width="2" points="{pts}"/>')
    for k, (name, _) in enumerate(series):
        y = h - mb - 14 - 16 * (len(series) - 1 - k)
        s.append(f'<rect x="{ml+10}" y="{y-9}" width="12" height="12" fill="{COLORS[k%7]}"/>'
                 f'<text x="{ml+28}" y="{y+2}" font-size="12">{html.escape(name)}</text>')
    s.append('</svg>')
    return '\n'.join(s)


def grid_svg(path=None, cell=36):
    w, h = C * cell, R * cell
    s = [f'<svg viewBox="0 0 {w} {h}" width="{w}" class="grid" xmlns="http://www.w3.org/2000/svg">']
    for r in range(R):
        for c in range(C):
            fill = '#333' if (r, c) in WALL else '#fff'
            s.append(f'<rect x="{c*cell}" y="{r*cell}" width="{cell}" height="{cell}" fill="{fill}" stroke="#bbb"/>')
    if path:
        pts = ' '.join(f'{c*cell+cell/2},{r*cell+cell/2}' for r, c in path)
        s.append(f'<polyline fill="none" stroke="#e4572e" stroke-width="4" stroke-linejoin="round" points="{pts}"/>')
    for (r, c), t, col in ((START, 'S', '#17bebb'), (GOAL, 'G', '#76b041')):
        s.append(f'<circle cx="{c*cell+cell/2}" cy="{r*cell+cell/2}" r="{cell/2-4}" fill="{col}"/>'
                 f'<text x="{c*cell+cell/2}" y="{r*cell+cell/2+5}" text-anchor="middle" font-size="16" font-weight="bold" fill="#fff">{t}</text>')
    s.append('</svg>')
    return '\n'.join(s)


def fa(x):
    return str(x).translate(str.maketrans('0123456789', '۰۱۲۳۴۵۶۷۸۹'))


def trace_block(name, ch):
    pos, invalid, t, path = simulate(ch)
    f, d = fitness(ch), DIST[pos]
    rows = []
    for i in range(len(path) - 1):
        a, b = path[i], path[i + 1]
        res = 'حرکت' if a != b else 'برخورد، می‌ماند'
        rows.append(f'<tr><td>{i+1}</td><td>{ch[i]}</td><td>{a}</td><td>{b}</td><td>{res}</td></tr>')
    if t is None:
        calc = f'10×({DMAX}−{d}) − {invalid} = {f}'
        reach = 'خیر'
    else:
        calc = f'10×({DMAX}−0) − {invalid} + 100 + 5×({L}−{t}) = {f}'
        reach = f'بله، در گام {fa(t)}'
    return (f'<h4>کروموزوم {name}</h4><p class="ltr"><code>{ch}</code></p>'
            f'<div class="two">{grid_svg(path)}<div>'
            f'<p>موقعیت نهایی: <b class="ltr">{pos}</b><br>فاصلهٔ مسیر تا هدف: <b>{fa(d)}</b><br>'
            f'برخورد با مانع یا دیوار: <b>{fa(invalid)}</b><br>رسیدن به هدف: <b>{reach}</b></p>'
            f'<p>برازش: <b class="ltr">{calc}</b></p></div></div>'
            f'<details><summary>جدول گام‌به‌گام</summary><table class="ltr"><tr><th>گام</th><th>ژن</th><th>از</th><th>به</th><th>نتیجه</th></tr>'
            + ''.join(rows) + '</table></details>')


def table(rows, runs):
    return ''.join(f'<tr><td class="ltr">{n}</td><td>{fa(s)} از {fa(runs)}</td>'
                   f'<td>{"—" if g is None else fa(f"{g:.1f}")}</td><td>{fa(f"{m:.1f}")}</td></tr>'
                   for n, s, g, m in rows)


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    G, RUNS = 100, 30

    best, bf, hb, ha = run_ga(seed=7, max_gen=200, patience=60)
    _, _, tsteps, bpath = simulate(best)
    main_chart = line_chart([('بهترین', hb), ('میانگین', ha)], 'generation', 'fitness')

    rates = [0.0, 0.005, 0.01, 0.03, 0.07, 0.15, 0.3]
    q7, r7 = sweep([(f'pm={p}', dict(pm=p)) for p in rates], 1000, RUNS, G)
    q8, r8 = sweep([(n, dict(select=fn)) for n, fn in SELECTIONS.items()], 2000, RUNS, G)

    hand = [('A', 'RRRRRRRDDDDDDD' + 'LURDLURDLURDLURD'),
            ('B', 'DDDRRRDDRRRRLLUURRDDLLRRDDRLUR'),
            ('C', 'UULLUULLUULLUULLUULLUULLUULLUU')]

    rep = {
        'GRID': grid_svg(), 'BEST': ''.join(best), 'BF': fa(bf), 'FMAX': fa(FMAX), 'DMAX': fa(DMAX),
        'BEST_GRID': grid_svg(bpath), 'NGEN': fa(len(hb) - 1), 'TSTEPS': fa(tsteps),
        'MAIN_CHART': main_chart, 'HAND': ''.join(trace_block(n, c) for n, c in hand),
        'Q7_CHART': line_chart(q7, 'generation', 'mean best fitness (30 runs)'), 'Q7_TAB': table(r7, RUNS),
        'Q8_CHART': line_chart(q8, 'generation', 'mean best fitness (30 runs)'), 'Q8_TAB': table(r8, RUNS),
        'CODE': html.escape(open(os.path.join(here, 'ga.py'), encoding='utf-8').read()),
        'L': fa(L), 'RUNS': fa(RUNS), 'G': fa(G),
    }
    page = open(os.path.join(here, 'template.html'), encoding='utf-8').read()
    for k, v in rep.items():
        page = page.replace(f'@@{k}@@', v)
    with open(os.path.join(here, 'hw1.html'), 'w', encoding='utf-8') as fh:
        fh.write(page)
    print('main run: gens', len(hb) - 1, 'best', bf, '/', FMAX, 'steps', tsteps)
    print(r7)
    print(r8)


if __name__ == '__main__':
    main()
