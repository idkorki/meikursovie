"""Простой 2D-чертёж: примитивы копятся в списке и выводятся в PDF/PNG (matplotlib) и DXF R12.

Все координаты в мм листа; масштаб 1:1, поэтому PDF при печати «по фактическому размеру»
и DXF при импорте в КОМПАС дают натуральные размеры.
"""
from math import cos, sin, radians, atan2, degrees, hypot, pi

KINDS = {  # тип линии: (толщина в мм для PDF, штрих matplotlib, слой DXF, тип линии DXF, цвет DXF)
    'main': (0.6, '-', 'ОСНОВНАЯ', 'CONTINUOUS', 7),
    'thin': (0.25, '-', 'ТОНКАЯ', 'CONTINUOUS', 3),
    'hatch': (0.18, '-', 'ШТРИХОВКА', 'CONTINUOUS', 8),
    'axis': (0.25, (0, (12, 3, 2, 3)), 'ОСЕВАЯ', 'CENTER', 1),
    'hidden': (0.3, (0, (5, 2)), 'НЕВИДИМАЯ', 'DASHED', 4),
    'dim': (0.2, '-', 'РАЗМЕРЫ', 'CONTINUOUS', 2),
    'text': (0.2, '-', 'ТЕКСТ', 'CONTINUOUS', 7),
}


def _minus_rect(p, q, r):
    """Части отрезка p-q вне прямоугольника r = (x0, y0, x1, y1) (Лианг–Барски)."""
    x0, y0, x1, y1 = min(r[0], r[2]), min(r[1], r[3]), max(r[0], r[2]), max(r[1], r[3])
    dx, dy = q[0] - p[0], q[1] - p[1]
    t0, t1 = 0.0, 1.0
    for pp, qq in ((-dx, p[0] - x0), (dx, x1 - p[0]), (-dy, p[1] - y0), (dy, y1 - p[1])):
        if abs(pp) < 1e-12:
            if qq < 0:
                return [(p, q)]
            continue
        t = qq / pp
        if pp < 0:
            t0 = max(t0, t)
        else:
            t1 = min(t1, t)
    if t0 >= t1:
        return [(p, q)]
    return _pieces(p, q, t0, t1)


def _minus_circle(p, q, c):
    cx, cy, r = c
    dx, dy = q[0] - p[0], q[1] - p[1]
    fx, fy = p[0] - cx, p[1] - cy
    A = dx * dx + dy * dy
    B = 2 * (fx * dx + fy * dy)
    C = fx * fx + fy * fy - r * r
    D = B * B - 4 * A * C
    if A < 1e-12 or D <= 0:
        return [(p, q)]
    s = D ** 0.5
    t0, t1 = max((-B - s) / (2 * A), 0.0), min((-B + s) / (2 * A), 1.0)
    if t0 >= t1:
        return [(p, q)]
    return _pieces(p, q, t0, t1)


def _pieces(p, q, t0, t1):
    out = []
    at = lambda t: (p[0] + t * (q[0] - p[0]), p[1] + t * (q[1] - p[1]))
    if t0 > 1e-6:
        out.append((p, at(t0)))
    if t1 < 1 - 1e-6:
        out.append((at(t1), q))
    return out


def cut_segment(seg, rects=(), circles=()):
    segs = [seg]
    for r in rects:
        segs = [s for a, b in segs for s in _minus_rect(a, b, r)]
    for c in circles:
        segs = [s for a, b in segs for s in _minus_circle(a, b, c)]
    return segs


class Sheet:
    def __init__(self, w, h, grid=False, color='k'):
        self.w, self.h = w, h
        self.items = []
        self.grid = grid          # миллиметровая сетка (1 / 5 / 10 мм)
        self.color = color        # цвет линий (серый — «карандаш»)
        self.dimcolor = None      # цвет размеров и надписей (None — как линии)
        self.italic = False       # наклонный шрифт, как чертёжный тип Б

    # ---------- примитивы ----------
    def line(self, p, q, kind='main'):
        self.items.append(('line', kind, (tuple(p), tuple(q))))

    def poly(self, pts, kind='main', closed=True):
        pts = [tuple(p) for p in pts]
        n = len(pts)
        for i in range(n if closed else n - 1):
            self.line(pts[i], pts[(i + 1) % n], kind)

    def rect(self, x0, y0, x1, y1, kind='main'):
        self.poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], kind)

    def circle(self, c, r, kind='main'):
        self.items.append(('circle', kind, (tuple(c), r)))

    def arc(self, c, r, a0, a1, kind='main'):
        """Дуга против часовой стрелки от a0 до a1 (градусы)."""
        self.items.append(('arc', kind, (tuple(c), r, a0, a1)))

    def solid(self, pts, kind='dim'):
        self.items.append(('solid', kind, tuple(tuple(p) for p in pts)))

    def text(self, p, s, size=3.5, rot=0, ha='left', va='bottom', kind='text'):
        self.items.append(('text', kind, (tuple(p), s, size, rot, ha, va)))

    # ---------- штриховка многоугольника (точное отсечение) ----------
    def hatch(self, pts, step=3.0, angle=45, kind='hatch', outline=True):
        if outline:
            self.poly(pts, 'main')
        a = radians(angle)
        d = (cos(a), sin(a))          # направление штрихов
        nrm = (-d[1], d[0])           # нормаль
        proj = [p[0] * nrm[0] + p[1] * nrm[1] for p in pts]
        lo, hi = min(proj), max(proj)
        k = int(lo // step) + 1
        n = len(pts)
        while k * step < hi:
            c = k * step
            ts = []
            for i in range(n):
                p, q = pts[i], pts[(i + 1) % n]
                sp = p[0] * nrm[0] + p[1] * nrm[1] - c
                sq = q[0] * nrm[0] + q[1] * nrm[1] - c
                if (sp < 0) != (sq < 0):
                    t = sp / (sp - sq)
                    x = p[0] + t * (q[0] - p[0])
                    y = p[1] + t * (q[1] - p[1])
                    ts.append((x * d[0] + y * d[1], x, y))
            ts.sort()
            for j in range(0, len(ts) - 1, 2):
                self.line(ts[j][1:], ts[j + 1][1:], kind)
            k += 1

    def hatch_rings(self, rings, step=3.0, angle=45, kind='hatch', ex_rects=(), ex_circles=(), outline=True):
        """Штриховка области из нескольких контуров (чёт-нечёт: внутренние контуры — отверстия).

        ex_rects (x0, y0, x1, y1) и ex_circles (cx, cy, r) — зоны без штриховки (крепёж, тела качения):
        стандартные изделия и тела вращения в продольном разрезе по ГОСТ 2.305 не штрихуются.
        """
        if outline:
            for r in rings:
                self.poly(r, 'main')
        a = radians(angle)
        d = (cos(a), sin(a))
        nrm = (-d[1], d[0])
        edges = [(r[i], r[(i + 1) % len(r)]) for r in rings for i in range(len(r))]
        proj = [p[0] * nrm[0] + p[1] * nrm[1] for r in rings for p in r]
        lo, hi = min(proj), max(proj)
        k = int(lo // step) + 1
        while k * step < hi:
            c = k * step
            ts = []
            for p, q in edges:
                sp = p[0] * nrm[0] + p[1] * nrm[1] - c
                sq = q[0] * nrm[0] + q[1] * nrm[1] - c
                if (sp < 0) != (sq < 0):
                    t = sp / (sp - sq)
                    x, y = p[0] + t * (q[0] - p[0]), p[1] + t * (q[1] - p[1])
                    ts.append((x * d[0] + y * d[1], x, y))
            ts.sort()
            for j in range(0, len(ts) - 1, 2):
                for seg in cut_segment((ts[j][1:], ts[j + 1][1:]), ex_rects, ex_circles):
                    self.line(seg[0], seg[1], kind)
            k += 1

    def line_cut(self, p, q, kind='main', ex_rects=(), ex_circles=()):
        for seg in cut_segment((tuple(p), tuple(q)), ex_rects, ex_circles):
            self.line(seg[0], seg[1], kind)

    # ---------- размеры ----------
    def adim(self, p, q, text, off=0.0, size=3.5):
        """Выровненный размер между точками p и q, размерная линия смещена на off влево от p->q."""
        L = hypot(q[0] - p[0], q[1] - p[1])
        ux, uy = (q[0] - p[0]) / L, (q[1] - p[1]) / L
        nx, ny = -uy, ux
        a = (p[0] + nx * off, p[1] + ny * off)
        b = (q[0] + nx * off, q[1] + ny * off)
        if off:
            self.line(p, (a[0] + nx * 2 * (1 if off > 0 else -1), a[1] + ny * 2 * (1 if off > 0 else -1)), 'dim')
            self.line(q, (b[0] + nx * 2 * (1 if off > 0 else -1), b[1] + ny * 2 * (1 if off > 0 else -1)), 'dim')
        if L > 9:
            self.line(a, b, 'dim')
            self.arrow(a, b)
            self.arrow(b, a)
        else:
            a2 = (a[0] - ux * 6, a[1] - uy * 6)
            b2 = (b[0] + ux * 6, b[1] + uy * 6)
            self.line(a2, b2, 'dim')
            self.arrow(a, a2)
            self.arrow(b, b2)
        ang = degrees(atan2(uy, ux))
        if ang > 90 or ang <= -90:
            ang += 180
        m = ((a[0] + b[0]) / 2 + nx * 0.8, (a[1] + b[1]) / 2 + ny * 0.8)
        self.text(m, text, size, ang, 'center', 'bottom', 'dim')

    def angdim(self, c, r, a0, a1, text, size=3.5):
        """Угловой размер: дуга радиуса r с центром c от a0 до a1 (градусы, против часовой)."""
        self.arc(c, r, a0, a1, 'dim')
        for a, b in ((a0, a0 + 8), (a1, a1 - 8)):
            tip = (c[0] + r * cos(radians(a)), c[1] + r * sin(radians(a)))
            frm = (c[0] + r * cos(radians(b)), c[1] + r * sin(radians(b)))
            self.arrow(tip, frm, 3, 0.9)
        m = radians((a0 + a1) / 2)
        self.text((c[0] + (r + 1.5) * cos(m), c[1] + (r + 1.5) * sin(m)), text, size, 0, 'center', 'center', 'dim')

    def arrow(self, tip, frm, L=3.5, W=1.0):
        ang = atan2(frm[1] - tip[1], frm[0] - tip[0])
        bx, by = tip[0] + L * cos(ang), tip[1] + L * sin(ang)
        nx, ny = -sin(ang) * W / 2, cos(ang) * W / 2
        self.solid([tip, (bx + nx, by + ny), (bx - nx, by - ny)])

    def hdim(self, x0, x1, y, text, ref0=None, ref1=None, above=True, size=3.5):
        for x, ref in ((x0, ref0), (x1, ref1)):
            if ref is not None:
                self.line((x, ref), (x, y + (2 if y > ref else -2)), 'dim')
        self.line((x0, y), (x1, y), 'dim')
        if abs(x1 - x0) > 9:
            self.arrow((x0, y), (x1, y))
            self.arrow((x1, y), (x0, y))
        else:  # стрелки снаружи
            self.line((x0 - 6, y), (x1 + 6, y), 'dim')
            self.arrow((x0, y), (x0 - 5, y))
            self.arrow((x1, y), (x1 + 5, y))
        self.text(((x0 + x1) / 2, y + (0.8 if above else -0.8)), text, size, 0, 'center',
                  'bottom' if above else 'top', 'dim')

    def vdim(self, y0, y1, x, text, ref0=None, ref1=None, left=True, size=3.5):
        for y, ref in ((y0, ref0), (y1, ref1)):
            if ref is not None:
                self.line((ref, y), (x + (2 if x > ref else -2), y), 'dim')
        self.line((x, y0), (x, y1), 'dim')
        if abs(y1 - y0) > 9:
            self.arrow((x, y0), (x, y1))
            self.arrow((x, y1), (x, y0))
        else:
            self.line((x, y0 - 6), (x, y1 + 6), 'dim')
            self.arrow((x, y0), (x, y0 - 5))
            self.arrow((x, y1), (x, y1 + 5))
        self.text((x + (-0.8 if left else 0.8), (y0 + y1) / 2), text, size, 90, 'center',
                  'bottom' if left else 'top', 'dim')

    def leader(self, p, q, text, size=3.5):
        """Выноска: точка p на детали, полка от q."""
        self.line(p, q, 'dim')
        w = 0.62 * size * len(text)
        right = q[0] >= p[0]
        q2 = (q[0] + (w if right else -w), q[1])
        self.line(q, q2, 'dim')
        self.solid([(p[0] - 0.6, p[1] - 0.6), (p[0] + 0.6, p[1] - 0.6), (p[0] + 0.6, p[1] + 0.6)])
        self.text((min(q[0], q2[0]) + 0.5, q[1] + 0.6), text, size, 0, 'left', 'bottom', 'dim')

    # ---------- вывод ----------
    def to_matplotlib(self, path_pdf, path_png=None, dpi=200):
        import matplotlib
        matplotlib.use('Agg')
        import matplotlib.pyplot as plt
        from matplotlib.patches import Arc, Circle, Polygon
        from matplotlib.collections import LineCollection
        plt.rcParams['font.family'] = 'DejaVu Sans'
        fig = plt.figure(figsize=(self.w / 25.4, self.h / 25.4))
        ax = fig.add_axes([0, 0, 1, 1])
        ax.set_xlim(0, self.w)
        ax.set_ylim(0, self.h)
        ax.set_aspect('equal')
        ax.axis('off')
        mm2pt = 72 / 25.4
        col = self.color
        if self.grid:
            for step, lw, c in ((1, 0.05, '#fbeadf'), (5, 0.1, '#f5d3bb'), (10, 0.25, '#eab08a')):
                segs = [((x, 0), (x, self.h)) for x in range(0, int(self.w) + 1, step)]
                segs += [((0, self.h - y), (self.w, self.h - y)) for y in range(0, int(self.h) + 1, step)]
                ax.add_collection(LineCollection(segs, lw=lw * mm2pt, colors=c, zorder=0))
        groups = {}

        def cc(kind):
            return self.dimcolor if (self.dimcolor and kind in ('dim', 'text')) else col

        for typ, kind, data in self.items:
            lw, ls = KINDS[kind][0] * mm2pt, KINDS[kind][1]
            if typ == 'line':
                groups.setdefault(kind, []).append(data)
            elif typ == 'circle':
                ax.add_patch(Circle(data[0], data[1], fill=False, lw=lw, ls=ls, ec=cc(kind)))
            elif typ == 'arc':
                c, r, a0, a1 = data
                ax.add_patch(Arc(c, 2 * r, 2 * r, theta1=a0, theta2=a1, lw=lw, ls=ls, ec=cc(kind)))
            elif typ == 'solid':
                ax.add_patch(Polygon(data, closed=True, fc=cc(kind), ec=cc(kind), lw=0.1))
            elif typ == 'text':
                p, s, size, rot, ha, va = data
                ax.text(p[0], p[1], s, fontsize=size * mm2pt / 0.72, rotation=rot, ha=ha, va=va,
                        rotation_mode='anchor', color=cc(kind), style='italic' if self.italic else 'normal')
        for kind, segs in groups.items():
            lw, ls = KINDS[kind][0] * mm2pt, KINDS[kind][1]
            ax.add_collection(LineCollection(segs, lw=lw, linestyles=ls, colors=cc(kind)))
        if hasattr(path_pdf, 'savefig'):
            path_pdf.savefig(fig)
        else:
            fig.savefig(path_pdf)
        if path_png:
            fig.savefig(path_png, dpi=dpi)
        plt.close(fig)

    def to_dxf(self, path):
        """DXF R12 (AC1009), кодировка ANSI_1251 — открывается КОМПАС-График, AutoCAD, nanoCAD."""
        out = []

        def g(code, val):
            out.append(f'{code}\n{val}')

        def enc(s):
            rep = {'Ø': '%%c', '°': '%%d', '±': '%%p', '₀': '0', '₁': '1', '₂': '2', '₃': '3',
                   '×': 'x', '·': '*', '−': '-', '–': '-', '≥': '>=', '≤': '<=', '…': '...',
                   '√': 'кор.', '∛': 'куб.кор.', '⁴': '4', 'δ': 'дельта', 'τ': 'тау', 'α': 'альфа'}
            return ''.join(rep.get(ch, ch) for ch in s)

        g(0, 'SECTION'); g(2, 'HEADER')
        g(9, '$ACADVER'); g(1, 'AC1009')
        g(9, '$DWGCODEPAGE'); g(3, 'ANSI_1251')
        g(9, '$INSBASE'); g(10, 0.0); g(20, 0.0); g(30, 0.0)
        g(9, '$EXTMIN'); g(10, 0.0); g(20, 0.0); g(30, 0.0)
        g(9, '$EXTMAX'); g(10, float(self.w)); g(20, float(self.h)); g(30, 0.0)
        g(9, '$LTSCALE'); g(40, 1.0)
        g(0, 'ENDSEC')
        g(0, 'SECTION'); g(2, 'TABLES')
        ltypes = [('CONTINUOUS', 'Solid line', []), ('CENTER', 'Center ____ _ ____', [12.0, -3.0, 2.0, -3.0]),
                  ('DASHED', 'Dashed __ __', [5.0, -2.0])]
        g(0, 'TABLE'); g(2, 'LTYPE'); g(70, len(ltypes))
        for name, desc, pat in ltypes:
            g(0, 'LTYPE'); g(2, name); g(70, 0); g(3, desc); g(72, 65); g(73, len(pat))
            g(40, float(sum(abs(v) for v in pat)))
            for v in pat:
                g(49, v)
        g(0, 'ENDTAB')
        layers = {v[2]: (v[3], v[4]) for v in KINDS.values()}
        g(0, 'TABLE'); g(2, 'LAYER'); g(70, len(layers))
        for name, (lt, col) in layers.items():
            g(0, 'LAYER'); g(2, name); g(70, 0); g(62, col); g(6, lt)
        g(0, 'ENDTAB')
        g(0, 'TABLE'); g(2, 'STYLE'); g(70, 1)
        g(0, 'STYLE'); g(2, 'STANDARD'); g(70, 0); g(40, 0.0); g(41, 1.0); g(50, 0.0); g(71, 0)
        g(42, 3.5); g(3, 'txt'); g(4, '')
        g(0, 'ENDTAB')
        g(0, 'ENDSEC')
        g(0, 'SECTION'); g(2, 'ENTITIES')
        for typ, kind, data in self.items:
            layer = KINDS[kind][2]
            if typ == 'line':
                (x0, y0), (x1, y1) = data
                g(0, 'LINE'); g(8, layer); g(10, x0); g(20, y0); g(30, 0.0); g(11, x1); g(21, y1); g(31, 0.0)
            elif typ == 'circle':
                (cx, cy), r = data
                g(0, 'CIRCLE'); g(8, layer); g(10, cx); g(20, cy); g(30, 0.0); g(40, r)
            elif typ == 'arc':
                (cx, cy), r, a0, a1 = data
                g(0, 'ARC'); g(8, layer); g(10, cx); g(20, cy); g(30, 0.0); g(40, r); g(50, a0); g(51, a1)
            elif typ == 'solid':
                p = list(data) + [data[-1]]
                g(0, 'SOLID'); g(8, layer)
                for i, (x, y) in enumerate(p[:4]):
                    g(10 + i, x); g(20 + i, y); g(30 + i, 0.0)
            elif typ == 'text':
                (x, y), s, size, rot, ha, va = data
                hj = {'left': 0, 'center': 1, 'right': 2}[ha]
                vj = {'bottom': 1, 'center': 2, 'top': 3}.get(va, 0)
                g(0, 'TEXT'); g(8, layer); g(10, x); g(20, y); g(30, 0.0); g(40, size); g(1, enc(s))
                g(50, rot); g(7, 'STANDARD')
                if hj or vj:
                    g(72, hj); g(73, vj); g(11, x); g(21, y); g(31, 0.0)
        g(0, 'ENDSEC'); g(0, 'EOF')
        with open(path, 'w', encoding='cp1251', errors='replace', newline='\r\n') as f:
            f.write('\n'.join(out) + '\n')
