"""Generate static vector figures directly from the checked component tables."""
import csv
from html import escape
import math
from statistics import median

COLORS = ['#2455a6', '#008678', '#a45302', '#a3396b', '#663db0']


class Plot:
    def __init__(self, width, height, title, subtitle):
        self.svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
                    f'viewBox="0 0 {width} {height}" font-family="Arial,sans-serif" fill="#14293c">',
                    '<rect width="100%" height="100%" fill="#fafbf9"/>']
        self.text(32, 38, title, 24, bold=True)
        self.text(32, 65, subtitle, 15)

    def text(self, x, y, text, size=14, align='start', bold=False, color='#14293c'):
        weight = 'bold' if bold else 'normal'
        self.svg.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" '
                        f'text-anchor="{align}" font-weight="{weight}">{escape(str(text))}</text>')

    def line(self, x, y, x2, y2, color='#dae0e4', width=1):
        self.svg.append(f'<line x1="{x}" y1="{y}" x2="{x2}" y2="{y2}" '
                        f'stroke="{color}" stroke-width="{width}"/>')

    def dot(self, x, y, color, title, r=4):
        self.svg.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{r}" fill="{color}" '
                        f'opacity=".8"><title>{escape(title)}</title></circle>')

    def save(self, path):
        path.write_text('\n'.join(self.svg + ['</svg>'])+'\n')


def scale(lo, hi, top, bottom, ticks):
    # Smooth compression in the tails, with 50 pp as the linear scale.
    f = lambda v: math.asinh(v / 50)
    def y(v):
        return bottom - (bottom-top) * (f(v)-f(lo)) / (f(hi)-f(lo))
    return y, [i for i in ticks if lo <= i <= hi]


TICKS = [-100000, -10000, -1000, -500, -200, -100, -50, 0, 50, 100, 200, 500, 1000, 10000]


def complexity(folder, sizes):
    points = []
    modes = [('strict', 'Full write', [1, 2, 3]), ('route', 'Routing only', [0, 1]),
             ('gray', 'Write + gray offsets', [9, 10, 11])]
    for i, size in enumerate(sizes):
        with (folder/str(size)/'components.csv').open() as f:
            for row in csv.DictReader(f):
                if row['site'] == 'joint' or row['weak'] == 'True' or not row['strict']:
                    continue
                for arm, _, _ in modes:
                    if row[arm]:
                        points.append((arm, int(row[arm+'_constants']), i, row['site'],
                                       100*float(row[arm+'_recovery'])))
    fig = Plot(1060, 640, 'Recovery by fitted numeric constant count',
               'Individual development-mean lesions of at least 0.01 nat. Dots show tested rules and black bars show medians.')
    for i, size in enumerate(sizes):
        fig.dot(42+i*90, 94, COLORS[i], str(size), 5)
        fig.text(54+i*90, 99, f'{size}M')
    fig.text(1025, 99, 'Percent of ablation loss recovered', align='end', bold=True)
    scores = [p[-1] for p in points]
    y, ticks = scale(min([-60]+scores)-5, max([110]+scores)+5, 156, 522, TICKS)
    for t in ticks:
        fig.text(70, y(t)+5, str(t), align='end')
    for panel, (arm, label, counts) in enumerate(modes):
        left = 85+panel*321
        fig.text(left+146, 136, label, 17, 'middle', True)
        for t in ticks:
            fig.line(left, y(t), left+292, y(t), '#748799' if t==0 else '#d7dfe2')
        for j, n in enumerate(counts):
            x = left+(j+.5)*292/len(counts)
            group = [p for p in points if p[:2]==(arm, n)]
            fig.text(x, 548, n, 16, 'middle', True)
            fig.text(x, 568, f'n = {len(group)}', 12, 'middle')
            if group:
                mid = y(median(p[-1] for p in group))
                for k, (_, _, i, site, score) in enumerate(group):
                    jitter = ((k*37)%71-35)*.88
                    fig.dot(x+jitter, y(score), COLORS[i], f'{sizes[i]}M {site} · {score:.2f}%')
                fig.line(x-32, mid, x+32, mid, '#0d1b27', 3)
    fig.text(535, 596, 'Fitted numeric constants per rule', 16, 'middle', True)
    fig.text(32, 623, 'Vertical axis uses asinh(percent / 50). Horizontal jitter separates points. Choices of rule type are counted separately.', 13)
    fig.save(folder/'complexity.svg')


def curve(folder, summaries, section):
    if not summaries:
        return
    sampled = section == 'matched'
    fig = Plot(1000, 548, 'Fraction of development-mean ablation loss recovered',
               ('Matched samples of 12 heads.' if sampled else 'All heads together.') +
               ' Common 2,048 targets. Paired 95% window intervals.')
    modes = [('strict', 'Full write', '#174884'), ('route', 'Routing only', '#008678'),
             ('uniform_recovery', 'Uniform routing', '#a45302')]
    nums = [x*100 for s in summaries for k, _, _ in modes for x in s[section][k] if x is not None]
    y, ticks = scale(min([-30]+nums)-5, max([100]+nums)+10, 128, 446, TICKS)
    for t in ticks:
        fig.text(82, y(t)+5, f'{t}%', align='end')
        fig.line(95, y(t), 957, y(t), '#748799' if t==0 else '#d7dfe2')
    for j, (mode, name, color) in enumerate(modes):
        fig.dot(42+j*210, 97, color, name, 6)
        fig.text(56+j*210, 102, name, 15, bold=True)
        last = None
        for i, s in enumerate(summaries):
            x = 159+i*736/max(len(summaries)-1, 1)+(j-1)*17
            point, lo, hi = s[section][mode]
            if j == 1:
                fig.text(x, 479, f"{s['size']}M", 17, 'middle', True)
                fig.text(x, 500, f"{12 if sampled else s['heads']} heads", 13, 'middle')
            if point is None:
                last = None
                continue
            if last:
                fig.line(*last, x, y(100*point), color, 2)
            if lo is not None:
                fig.line(x, y(100*lo), x, y(100*hi), color, 2)
                for bound in (lo, hi):
                    fig.line(x-5, y(100*bound), x+5, y(100*bound), color, 2)
            fig.dot(x, y(100*point), color, f'{name} {point*100:.1f}%', 5)
            last = x, y(100*point)
    fig.text(32, 531, 'Vertical axis uses asinh(percent / 50). Missing interval means an unstable denominator. No head-sampling uncertainty included.', 13)
    fig.save(folder/('curve.svg' if sampled else 'all_heads.svg'))


def composition_curve(folder, summaries):
    """Scale percentages by the same all-head loss gap on the same text."""
    fig = Plot(1000, 640, 'Cumulative replacement in development order',
               'Share of all-head mean-ablation loss restored before the first miss. Same 12-head design and 2,048 targets.')
    modes = [('strict', 'Full write', '#174884'), ('route', 'Routing only', '#008678')]
    values = [v*100 for s in summaries for m,_,_ in modes
              for v in s['composition'][m]['fraction'] if v is not None]
    top = max([1]+values)*1.08
    def y(v):
        return 423-302*v/top
    for j in range(6):
        v = j*top/5
        fig.text(90, y(v)+4, f'{v:.2g}%', align='end')
        fig.line(100, y(v), 959, y(v))
    for j, (mode, label, color) in enumerate(modes):
        fig.dot(42+j*210, 95, color, label, 6)
        fig.text(56+j*210, 100, label, 15, bold=True)
        fig.text(28, 512+j*28, label, 14, bold=True, color=color)
        last = None
        for i, s in enumerate(summaries):
            center = 195+i*690/max(len(summaries)-1, 1)
            x = center+12*(2*j-1)
            info = s['composition'][mode]
            point, lo, hi = info['fraction']
            if j == 0:
                fig.text(center, 454, f"{s['size']}M", 17, 'middle', True)
            percent = '—' if point is None else f'{100*point:.2f}%'
            fig.text(center, 512+j*28, f"{percent} ({info['count']}/12)", 15, 'middle', True, color)
            if point is None:
                last = None
                continue
            if last:
                fig.line(*last, x, y(100*point), color, 2)
            if lo is not None:
                fig.line(x, y(100*lo), x, y(100*hi), color, 2)
                for bound in (lo, hi):
                    fig.line(x-5, y(100*bound), x+5, y(100*bound), color, 2)
            fig.dot(x, y(100*point), color, f'{label} {point*100:.2f}%', 6)
            last = x, y(100*point)
    fig.text(28, 482, 'Restored share (consecutive winning prefixes)', bold=True)
    fig.text(28, 584, 'Descriptive stopping on test. Whiskers repeat the stopping rule in each window bootstrap sample.', 14)
    fig.text(28, 607, 'The fixed development cutoff and its test result are reported alongside this curve. Routing must also beat uniform.', 14)
    fig.save(folder/'composition.svg')
