"""Чертежи валов и эпюры для записки (matplotlib, единицы — мм)."""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Rectangle, FancyArrowPatch
import numpy as np
from calc import R

plt.rcParams['font.family'] = 'DejaVu Sans'
LW = 1.4      # основная линия
TH = 0.6      # тонкая линия
FS = 8        # размерный шрифт
OUT = '/home/horkihorki/власов/_валы/fig/'


def new(w, h, xlim, ylim):
    fig = plt.figure(figsize=(w, h))
    ax = fig.add_axes([0.01, 0.01, 0.98, 0.98])
    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)
    ax.set_aspect('equal')
    ax.axis('off')
    return fig, ax


def axis_line(ax, x0, x1, y=0):
    ax.plot([x0, x1], [y, y], color='k', lw=TH, ls=(0, (12, 3, 2, 3)))


def arrow(ax, p0, p1, lw=TH, ms=7):
    ax.add_patch(FancyArrowPatch(p0, p1, arrowstyle='-|>', mutation_scale=ms, lw=lw, color='k',
                                 shrinkA=0, shrinkB=0))


def hdim(ax, x0, x1, y, text, yref0=None, yref1=None, fs=FS, above=True):
    """Горизонтальный размер с выносными линиями от yref до y."""
    if yref0 is not None:
        ax.plot([x0, x0], [yref0, y + (1.5 if y > yref0 else -1.5)], color='k', lw=TH)
    if yref1 is not None:
        ax.plot([x1, x1], [yref1, y + (1.5 if y > yref1 else -1.5)], color='k', lw=TH)
    arrow(ax, ((x0 + x1) / 2, y), (x0, y))
    arrow(ax, ((x0 + x1) / 2, y), (x1, y))
    ax.text((x0 + x1) / 2, y + (0.8 if above else -0.8), text.replace('.', ','), ha='center',
            va='bottom' if above else 'top', fontsize=fs)


def vdim(ax, x, d, text=None, fs=FS, y0=0):
    """Диаметральный размер: стрелки от оси на +-d/2 вдоль x, подпись повернута."""
    arrow(ax, (x, y0), (x, y0 + d / 2))
    arrow(ax, (x, y0), (x, y0 - d / 2))
    ax.text(x - 0.8, y0 + d / 4, text or f'Ø{d:g}', rotation=90, ha='right', va='center',
            fontsize=fs, bbox=dict(fc='white', ec='none', pad=0.3))


def shaft(ax, steps, y0=0, chamfer_ends=(1.6, 1.6)):
    """steps: [(x0, x1, d), ...] — ступени вала; рисует контур и линии уступов."""
    top, bot = [], []
    for i, (x0, x1, d) in enumerate(steps):
        c0 = chamfer_ends[0] if i == 0 else 0
        c1 = chamfer_ends[1] if i == len(steps) - 1 else 0
        top += [(x0, y0 + d / 2 - c0), (x0 + c0, y0 + d / 2), (x1 - c1, y0 + d / 2), (x1, y0 + d / 2 - c1)]
        bot += [(x0, y0 - d / 2 + c0), (x0 + c0, y0 - d / 2), (x1 - c1, y0 - d / 2), (x1, y0 - d / 2 + c1)]
    poly = top + bot[::-1]
    ax.add_patch(Polygon(poly, closed=True, fill=False, lw=LW, ec='k'))
    for (x0, x1, d), (_, _, dn) in zip(steps[:-1], steps[1:]):
        m = min(d, dn)
        ax.plot([x1, x1], [y0 - m / 2, y0 + m / 2], color='k', lw=LW)
    # торцевые линии фасок
    x0, _, d = steps[0]
    c = chamfer_ends[0]
    ax.plot([x0 + c, x0 + c], [y0 - d / 2, y0 + d / 2], color='k', lw=TH)
    _, x1, d = steps[-1]
    c = chamfer_ends[1]
    ax.plot([x1 - c, x1 - c], [y0 - d / 2, y0 + d / 2], color='k', lw=TH)


def keyway(ax, x0, l, b, y0=0, d=None):
    """Шпоночный паз в плане (вид сверху на паз)."""
    r = b / 2
    t = np.linspace(-np.pi / 2, np.pi / 2, 20)
    right = [(x0 + l - r + r * np.cos(a), y0 + r * np.sin(a)) for a in t]
    left = [(x0 + r - r * np.cos(a), y0 - r * np.sin(a)) for a in t]
    ax.add_patch(Polygon(right + left, closed=True, fill=False, lw=LW, ec='k'))


def hatch_rect(ax, x0, y0, w, h, angle=45, step=2.5, lw=0.4):
    ax.add_patch(Rectangle((x0, y0), w, h, fill=False, lw=LW, ec='k'))
    # штриховка
    xs = np.arange(-h - w, w + h, step)
    for s in xs:
        p0 = np.array([x0 + s, y0])
        p1 = np.array([x0 + s + h, y0 + h])
        # обрезка по прямоугольнику
        pts = []
        for tt in np.linspace(0, 1, 200):
            p = p0 + (p1 - p0) * tt
            if x0 <= p[0] <= x0 + w:
                pts.append(p)
        if len(pts) > 1:
            ax.plot([pts[0][0], pts[-1][0]], [pts[0][1], pts[-1][1]], color='k', lw=lw)


def hatch_poly(ax, pts, step=2.5, lw=0.4, angle=1):
    from matplotlib.path import Path
    poly = Polygon(pts, closed=True, fill=False, lw=LW, ec='k')
    ax.add_patch(poly)
    path = Path(pts + [pts[0]])
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    xmin, xmax, ymin, ymax = min(xs), max(xs), min(ys), max(ys)
    H = ymax - ymin
    for s in np.arange(xmin - H, xmax + H, step):
        line = []
        seg = []
        for tt in np.linspace(0, 1, 400):
            x = s + angle * H * tt
            y = ymin + H * tt
            inside = path.contains_point((x, y), radius=-1e-6)
            if inside:
                seg.append((x, y))
            elif seg:
                line.append(seg)
                seg = []
        if seg:
            line.append(seg)
        for sg in line:
            if len(sg) > 1:
                ax.plot([sg[0][0], sg[-1][0]], [sg[0][1], sg[-1][1]], color='k', lw=lw)


def tapered_bearing(ax, x_outer, x_inner, d, D, y_sign=1, mirror=False):
    """Схематичный конический роликоподшипник (по одной стороне оси)."""
    xl, xr = min(x_outer, x_inner), max(x_outer, x_inner)
    for s in (1, -1):
        y0, y1 = s * d / 2, s * D / 2
        ax.add_patch(Rectangle((xl, min(y0, y1)), xr - xl, abs(y1 - y0), fill=False, lw=LW, ec='k'))
        # наклонный ролик
        h = abs(y1 - y0)
        w = xr - xl
        if (x_outer < x_inner):
            pts = [(xl + 0.2 * w, y0 + s * 0.25 * h), (xl + 0.75 * w, y0 + s * 0.15 * h),
                   (xl + 0.85 * w, y0 + s * 0.6 * h), (xl + 0.3 * w, y0 + s * 0.8 * h)]
        else:
            pts = [(xr - 0.2 * w, y0 + s * 0.25 * h), (xr - 0.75 * w, y0 + s * 0.15 * h),
                   (xr - 0.85 * w, y0 + s * 0.6 * h), (xr - 0.3 * w, y0 + s * 0.8 * h)]
        ax.add_patch(Polygon(pts, closed=True, fill=False, lw=TH, ec='k'))
        ax.plot([xl, xr], [y0 + s * 0.12 * h, y0 + s * 0.12 * h], color='k', lw=TH)
        ax.plot([xl, xr], [y1 - s * 0.12 * h, y1 - s * 0.12 * h], color='k', lw=TH)


def save(fig, name):
    fig.savefig(OUT + name + '.png', dpi=220, bbox_inches='tight', pad_inches=0.15)
    fig.savefig(OUT + name + '.pdf', bbox_inches='tight', pad_inches=0.15)
    plt.close(fig)


# =====================================================================
# 1. Вал-червяк
# =====================================================================
def worm_shaft():
    db, dp, dbp = R['d_b'], R['dp_b'], R['dbp_b']
    lb, lp = R['l_b'], R['lp_b']
    xc = lb + lp + R['LBV'] / 2           # середина червяка
    half_in = R['LBV'] / 2                # внутренний торец подшипника
    b1 = R['b1']
    T = R['B7307']['T']
    xend = xc + half_in + T + 2
    steps = [(0, lb, db), (lb, lb + lp, dp), (lb + lp, xc - b1 / 2, dbp),
             (xc - b1 / 2, xc + b1 / 2, R['da1']), (xc + b1 / 2, xc + half_in, dbp),
             (xc + half_in, xend, dp)]
    fig, ax = new(11.7, 6.2, (-30, xend + 25), (-105, 85))
    axis_line(ax, -12, xend + 12)
    shaft(ax, steps, chamfer_ends=(1.0, 1.6))
    # витки: фаски червяка и линия впадин
    x0w, x1w = xc - b1 / 2, xc + b1 / 2
    for s in (1, -1):
        ax.plot([x0w, x1w], [s * R['df1'] / 2] * 2, color='k', lw=TH, ls='--')
        ax.plot([x0w, x1w], [s * R['d1'] / 2] * 2, color='k', lw=TH, ls=(0, (12, 3, 2, 3)))
    ax.text(xc, R['da1'] / 2 - 4, 'z₁ = 2, m = 6,3, q = 10', ha='center', fontsize=7)
    # шпоночный паз на конце
    keyway(ax, (lb - R['l_kb']) / 2, R['l_kb'], R['key_b']['b'])
    # подшипники
    tapered_bearing(ax, lb + lp - T, lb + lp, dp, R['B7307']['D'])
    tapered_bearing(ax, xc + half_in + T, xc + half_in, dp, R['B7307']['D'])
    # диаметры
    vdim(ax, lb - 4, db, 'Ø28k6')
    vdim(ax, lb + 8, dp, 'Ø35k6')
    vdim(ax, (lb + lp + x0w) / 2, dbp)
    vdim(ax, xc - 25, R['da1'], 'Ø75,6')
    vdim(ax, xc + 12, R['df1'], 'Ø47,88')
    vdim(ax, xc + 28, R['d1'], 'Ø63')
    vdim(ax, (x1w + xc + half_in) / 2, dbp)
    vdim(ax, xend - 4, dp, 'Ø35k6')
    # цепочка длин снизу
    y1 = -52
    pts = [0, lb, lb + lp, x0w, x1w, xc + half_in, xend]
    for a, b in zip(pts[:-1], pts[1:]):
        hdim(ax, a, b, y1, f'{b - a:g}', yref0=-steps[0][2] / 2 if a == 0 else -20,
             yref1=-20, above=False)
    hdim(ax, 0, xend, -66, f'{xend:g}', yref0=-52, yref1=-52, above=False)
    # точки реакций, lБ, lм
    xA = lb + lp - T + R['hB_r']
    xB = xc + half_in + T - R['hB_r']
    for xx, nm in ((xA, 'A'), (xB, 'B')):
        ax.plot([xx, xx], [-R['B7307']['D'] / 2 - 2, -78], color='k', lw=TH, ls=(0, (6, 2)))
        ax.text(xx + 1.5, -R['B7307']['D'] / 2 - 4, nm, fontsize=9, va='top')
    hdim(ax, xA, xB, -80, f"lБ = {R['lB']}", above=False)
    hdim(ax, 0, xA, -80, f"lм = {R['lm_b']}", yref0=-66, above=False)
    hdim(ax, xA - R['hB_r'], xA, 50, f"h = {R['hB_r']}", yref0=R['B7307']['D'] / 2, yref1=R['B7307']['D'] / 2)
    hdim(ax, lb + lp - T, xc + half_in + T, 64, f"LБН = {R['LBN']}", yref0=R['B7307']['D'] / 2,
         yref1=R['B7307']['D'] / 2)
    hdim(ax, (lb - R['l_kb']) / 2, (lb + R['l_kb']) / 2, 24, f"{R['l_kb']}", yref0=4, yref1=4)
    ax.text(-28, 80, 'Вал-червяк (быстроходный вал). Сталь 20, цементация, закалка 56...60 HRC',
            fontsize=9, ha='left')
    ax.text(-28, 73, f"Подшипники {R['B7307']['name']} ГОСТ 27365-87 (враспор); "
            f"шпонка {R['key_b']['b']}×{R['key_b']['h']}×{R['l_kb']} ГОСТ 23360-78",
            fontsize=8, ha='left')
    save(fig, 'worm_shaft')
    return dict(xc=xc, xend=xend, xA=xA, xB=xB)


# =====================================================================
# 2. Тихоходный вал (деталь)
# =====================================================================
def slow_geom():
    lt, lp = R['l_t'], R['lp_t']
    xc = lt + lp + R['LTV'] / 2
    hub0, hub1 = xc - R['lst2'] / 2, xc + R['lst2'] / 2
    T = R['B7212']['T']
    xin = R['LTV'] / 2
    xk0 = hub0 + 1.5
    xend = xc + xin + T + 2
    steps = [(0, lt, R['d_t']), (lt, xk0, R['dp_t']), (xk0, hub1, R['dk_t']),
             (hub1, xc + xin, R['dbp_t']), (xc + xin, xend, R['dp_t'])]
    return dict(xc=xc, hub0=hub0, hub1=hub1, T=T, xin=xin, xk0=xk0, xend=xend, steps=steps)


def slow_shaft():
    g = slow_geom()
    steps, xend, xc = g['steps'], g['xend'], g['xc']
    fig, ax = new(11.7, 5.6, (-30, xend + 25), (-92, 75))
    axis_line(ax, -12, xend + 12)
    shaft(ax, steps, chamfer_ends=(2.0, 2.0))
    keyway(ax, (R['l_t'] - R['l_kt']) / 2, R['l_kt'], R['key_t']['b'])
    keyway(ax, xc - R['l_k'] / 2 + 0.75, R['l_k'], R['key_k']['b'])
    vdim(ax, R['l_t'] - 3, R['d_t'], 'Ø50k6')
    vdim(ax, R['l_t'] + 20, R['dp_t'], 'Ø60k6')
    vdim(ax, g['xk0'] + 1.2, R['dk_t'], 'Ø63s6')
    vdim(ax, (g['hub1'] + xc + g['xin']) / 2 + 2, R['dbp_t'])
    vdim(ax, xend - 4, R['dp_t'], 'Ø60k6')
    pts = [0, R['l_t'], g['xk0'], g['hub1'], xc + g['xin'], xend]
    for a, b in zip(pts[:-1], pts[1:]):
        hdim(ax, a, b, -46, f'{b - a:g}', yref0=-25 if a == 0 else -30, yref1=-30, above=False)
    hdim(ax, 0, xend, -60, f'{xend:g}', yref0=-46, yref1=-46, above=False)
    hdim(ax, (R['l_t'] - R['l_kt']) / 2, (R['l_t'] + R['l_kt']) / 2, 34, f"{R['l_kt']}", yref0=7, yref1=7)
    hdim(ax, xc - R['l_k'] / 2 + 0.75, xc + R['l_k'] / 2 + 0.75, 40, f"{R['l_k']}", yref0=9, yref1=9)
    ax.text(-28, 70, 'Тихоходный вал (вал червячного колеса). Сталь 45, улучшение 210...240 HB',
            fontsize=9, ha='left')
    ax.text(-28, 63, f"Шпонки {R['key_t']['b']}×{R['key_t']['h']}×{R['l_kt']} и "
            f"{R['key_k']['b']}×{R['key_k']['h']}×{R['l_k']} ГОСТ 23360-78; "
            f"неуказанные фаски 1,6×45°, галтели R1", fontsize=8, ha='left')
    # сечения шпоночных пазов (справа внизу не рисуем — размеры пазов в тексте)
    ax.text(xend - 2, -80, f"Глубина паза вала: t₁ = {R['key_t']['t1']:g} (Ø50), "
            f"t₁ = {R['key_k']['t1']:g} (Ø63)".replace('.', ','), fontsize=8, ha='right')
    save(fig, 'slow_shaft')
    return g


# =====================================================================
# 3. Тихоходный вал в сборе с червячным колесом
# =====================================================================
def slow_assembly():
    g = slow_geom()
    steps, xend, xc = g['steps'], g['xend'], g['xc']
    fig, ax = new(11.7, 12.2, (-30, xend + 40), (-160, 150))
    axis_line(ax, -12, xend + 12)
    shaft(ax, steps, chamfer_ends=(2.0, 2.0))
    T = g['T']
    xin = g['xin']
    D = R['B7212']['D']
    tapered_bearing(ax, xc - xin - T, xc - xin, R['dp_t'], D)
    tapered_bearing(ax, xc + xin + T, xc + xin, R['dp_t'], D)
    # распорная втулка
    for s in (1, -1):
        y0 = s * R['dp_t'] / 2
        y1 = s * 36
        hatch_poly(ax, [(xc - xin, y0), (g['hub0'], y0), (g['hub0'], y1), (xc - xin, y1)], step=2.2)
    # колесо — только верхняя половина в разрезе
    hub0, hub1 = g['hub0'], g['hub1']
    rk, rst = R['dk_t'] / 2, R['dst'] / 2
    b2 = R['b2']
    D0 = R['D0'] / 2
    rin_c = D0 - R['S0']
    C = R['C']
    hb, tb = R['hb'], R['tb']
    xb0, xb1 = xc - b2 / 2, xc + b2 / 2
    # центр (сталь/чугун): ступица + диск + обод центра с буртиком
    center = [(hub0, rk), (hub1, rk), (hub1, rst), (xc + C / 2, rst), (xc + C / 2, rin_c),
              (xb1, rin_c), (xb1, D0), (xb0, D0), (xb0, D0 + tb), (xb0 - hb, D0 + tb),
              (xb0 - hb, rin_c), (xc - C / 2, rin_c), (xc - C / 2, rst), (hub0, rst)]
    hatch_poly(ax, center, step=3.0)
    hatch_poly(ax, [(px, -py) for px, py in center], step=3.0, angle=-1)
    # венец (бронза) — штриховка с другим наклоном
    rf2, ra2, ram = R['df2'] / 2, R['da2'] / 2, R['dam2'] / 2
    f = R['fw']
    rim = [(xb0, D0 + tb), (xb0, ram - f), (xb0 + f, ram), (xb1 - f, ram), (xb1, ram - f),
           (xb1, D0), (xb0 + 0.0, D0)]
    rim = [(xb0, D0 + tb), (xb0, ram - f), (xb0 + f, ram), (xb1 - f, ram), (xb1, ram - f), (xb1, D0),
           (xb0 + 0.01, D0), (xb0 + 0.01, D0 + tb)]
    hatch_poly(ax, rim, step=1.6, angle=-1)
    hatch_poly(ax, [(px, -py) for px, py in rim], step=1.6, angle=1)
    for yy in (-rf2, -R['d2'] / 2):
        ax.plot([xb0, xb1], [yy, yy], color='k', lw=TH, ls='--' if yy == -rf2 else (0, (12, 3, 2, 3)))
    # дуга впадин/вершин (вырез под червяк) — показываем линиями
    ax.plot([xb0, xb1], [rf2, rf2], color='k', lw=TH, ls='--')
    ax.plot([xb0, xb1], [R['d2'] / 2] * 2, color='k', lw=TH, ls=(0, (12, 3, 2, 3)))
    ax.plot([xb0 + f, xb1 - f], [ra2, ra2], color='k', lw=TH)
    # винт крепления венца
    ax.add_patch(Rectangle((xb0 - hb, D0 - R['db'] / 2), 24, R['db'], fill=True, fc='white', ec='k', lw=TH))
    ax.plot([xb0 - hb, xb0 - hb + 24], [D0, D0], color='k', lw=TH, ls=(0, (6, 2, 1, 2)))
    # шпонка в ступице (проекция)
    ax.add_patch(Rectangle((xc - R['l_k'] / 2 + 0.75, rk - R['key_k']['t1']), R['l_k'],
                           R['key_k']['h'], fill=False, ec='k', lw=TH))
    # размеры колеса
    xr = xb1 + 18
    for val, txt, xx in ((R['dam2'], 'Ø239', xr + 26), (R['da2'], 'Ø229,6', xr + 18),
                         (R['d2'], 'Ø226,8', xr + 10), (R['df2'], 'Ø201,88', xr + 2)):
        ax.plot([xb1, xx + 1], [val / 2, val / 2], color='k', lw=TH * 0.7)
        arrow(ax, (xx, 0), (xx, val / 2))
        ax.text(xx - 0.8, val / 4 + 8, txt, rotation=90, ha='right', va='center', fontsize=FS,
                bbox=dict(fc='white', ec='none', pad=0.3))
    xl = 128
    for val, txt, xx in ((R['D0'], 'Ø170H7/s6', xl), (rin_c * 2, 'Ø130', xl + 9),
                         (R['dst'], 'Ø105', xl + 18)):
        ax.plot([xx - 1, xb0 - hb if val > 120 else hub0], [val / 2, val / 2], color='k', lw=TH * 0.7)
        arrow(ax, (xx, 0), (xx, val / 2))
        ax.text(xx - 0.8, val / 4 + 6, txt, rotation=90, ha='right', va='center', fontsize=FS,
                bbox=dict(fc='white', ec='none', pad=0.3))
    hdim(ax, xb0, xb1, ram + 8, f'b₂ = {b2}', yref0=ram - f, yref1=ram - f)
    hdim(ax, hub0, hub1, -136, f"lст = {R['lst2']}", yref0=-R['dst'] / 2, yref1=-R['dst'] / 2, above=False)
    hdim(ax, xc - C / 2, xc + C / 2, rst + 22, f'C = {C}', yref0=rst, yref1=rst)
    ax.text(xb1 + 2, (D0 + rf2) / 2, f"S = {R['S']}", fontsize=7, va='center')
    ax.text(xb1 + 2, D0 - R['S0'] / 2, f"S₀ = {R['S0']}", fontsize=7, va='center')
    ax.text(xb0 - hb - 2, D0 + tb + 9, f"буртик h = {hb}, t = {tb}", fontsize=7, ha='right')
    ax.text(xb0 - hb - 2, D0 - 1, 'винт M8×24 (4 шт.)', fontsize=7, ha='right', va='center')
    ax.text(xc + 4, (ram + rf2) / 2, 'БрА9Ж3Л', fontsize=7, va='center')
    ax.text(xc + C / 2 + 3, (rst + rin_c) / 2, 'СЧ20', fontsize=7, va='center')
    # диаметры вала
    vdim(ax, 30, R['d_t'], 'Ø50')
    vdim(ax, R['l_t'] + 8, R['dp_t'], 'Ø60')
    # точки реакций, lТ, lм
    hT = R['hT_r']
    xA = xc - xin - T + hT
    xB = xc + xin + T - hT
    for xx, nm in ((xA, 'A'), (xB, 'B')):
        ax.plot([xx, xx], [-D / 2 - 2, -152], color='k', lw=TH, ls=(0, (6, 2)))
        ax.text(xx + 1.5, -D / 2 - 3, nm, fontsize=9, va='top')
    hdim(ax, xA, xB, -150, f"lТ = {R['lT']}", above=False)
    hdim(ax, 0, xA, -150, f"lм = {R['lm_t']}", yref0=-25, above=False)
    hdim(ax, xc - xin, xc + xin, -126, f"LТВ = {R['LTV']}", yref0=-R['dp_t'] / 2,
         yref1=-R['dp_t'] / 2, above=False)
    ax.text(-28, 145, 'Тихоходный вал с червячным колесом (сборка, разрез по оси)', fontsize=9, ha='left')
    ax.text(-28, 138, f"Подшипники {R['B7212']['name']} ГОСТ 27365-87 (враспор); "
            f"колесо составное: венец БрА9Ж3Л на центре СЧ20, посадка Ø170 H7/s6 + 4 винта M8",
            fontsize=8, ha='left')
    save(fig, 'slow_assembly')


# =====================================================================
# 4. Расчетные схемы и эпюры (как у Ашитко / рис. 13.2 Дмитриевой)
# =====================================================================
def epures(name, title, L1, l, xF, Fm, R_m, MY, MX, Mm, T, labels):
    """L1 — плечо муфты (lм), l — пролет; x: 0 — точка Fм, L1 — опора A, L1+l — опора B.
    MY: (M_left, M_right) в середине пролета в плоскости YOZ (скачок от осевой силы);
    MX: M в середине в XOZ; Mm: (M_A, M_c) от силы муфты; T — момент, Н*м."""
    xA, xB, xC = L1, L1 + l, L1 + l / 2
    xs = 300 / (L1 + l)   # масштаб по x
    fig, axs = plt.subplots(5, 1, figsize=(8.3, 10.5), gridspec_kw=dict(hspace=0.35))
    fig.suptitle(title, fontsize=11)
    # схема
    ax = axs[0]
    ax.axis('off')
    ax.plot([0, xB], [0, 0], color='k', lw=2.5)
    for xx, nm in ((xA, 'A'), (xB, 'B')):
        ax.add_patch(Polygon([(xx, 0), (xx - 6, -12), (xx + 6, -12)], closed=True, fill=False, lw=1))
        ax.text(xx, -24, nm, ha='center', fontsize=10)
    ax.annotate('', xy=(0, 0), xytext=(0, 30), arrowprops=dict(arrowstyle='-|>', lw=1.2))
    ax.text(3, 26, 'Fм', fontsize=9)
    ax.annotate('', xy=(xC, 0), xytext=(xC, 30), arrowprops=dict(arrowstyle='-|>', lw=1.2))
    ax.text(xC + 3, 26, labels['Fr'], fontsize=9)
    ax.annotate('', xy=(xC - 30, 6), xytext=(xC, 6), arrowprops=dict(arrowstyle='-|>', lw=1.2))
    ax.text(xC - 30, 10, labels['Fa'], fontsize=9)
    ax.plot([xC - 4, xC + 4], [-4, 4], color='k', lw=1)
    ax.text(xC - 6, -16, labels['Ft'] + ' (⊥ плоскости)', fontsize=9, ha='right')
    for a, b, t in ((0, xA, f'lм = {L1:g}'), (xA, xC, f'{l / 2:g}'), (xC, xB, f'{l / 2:g}')):
        ax.annotate('', xy=(a, -36), xytext=(b, -36), arrowprops=dict(arrowstyle='<|-|>', lw=0.6))
        ax.text((a + b) / 2, -34, t, ha='center', fontsize=8)
    ax.set_xlim(-15, xB + 15)
    ax.set_ylim(-42, 40)

    def diag(ax, xsx, ys, label, unit='Н·м'):
        for xx in np.arange(xsx[0], xsx[-1], 4.0):
            yy = np.interp(xx, xsx, ys) if len(set(xsx)) == len(xsx) else None
            if yy is None:
                # разрыв (скачок): берем значение справа от точки
                idx = [i for i in range(len(xsx) - 1) if xsx[i] <= xx < xsx[i + 1]]
                if not idx:
                    continue
                i = idx[0]
                yy = ys[i] + (ys[i + 1] - ys[i]) * (xx - xsx[i]) / (xsx[i + 1] - xsx[i])
            ax.plot([xx, xx], [0, yy], color='k', lw=0.35)
        ax.plot(xsx, ys, color='k', lw=1)
        ax.axhline(0, color='k', lw=0.8)
        for xx, yy in zip(xsx, ys):
            if abs(yy) > 1e-6:
                ax.text(xx, yy, f'{yy:.1f}'.replace('.', ',').replace('-', '−'), fontsize=8,
                        ha='center', va='bottom' if yy > 0 else 'top')
        ax.set_xlim(-15, xB + 15)
        ax.set_yticks([])
        ax.set_xticks([])
        for sp in ax.spines.values():
            sp.set_visible(False)
        ax.text(-14, 0, label, fontsize=10, ha='left', va='bottom')
        lo, hi = min(min(ys), 0), max(max(ys), 0)
        pad = 0.25 * (hi - lo + 1)
        ax.set_ylim(lo - pad, hi + pad)
        for xx in (xA, xB):
            ax.axvline(xx, color='k', lw=0.4, ls=':')

    diag(axs[1], [0, xA, xC, xC, xB], [0, 0, MY[0] / 1e3, MY[1] / 1e3, 0], 'M (YOZ), Н·м')
    diag(axs[2], [0, xA, xC, xB], [0, 0, MX / 1e3, 0], 'M (XOZ), Н·м')
    diag(axs[3], [0, xA, xC, xB], [0, Mm[0] / 1e3, Mm[1] / 1e3, 0], 'Mм (от Fм), Н·м')
    diag(axs[4], [0, 0, xC, xC], [0, T, T, 0], 'T, Н·м')
    fig.savefig(OUT + name + '.png', dpi=200, bbox_inches='tight')
    fig.savefig(OUT + name + '.pdf', bbox_inches='tight')
    plt.close(fig)


if __name__ == '__main__':
    import os
    os.makedirs(OUT, exist_ok=True)
    worm_shaft()
    slow_shaft()
    slow_assembly()
    epures('epure_fast', 'Расчетная схема и эпюры моментов быстроходного вала (вала-червяка)',
           R['lm_b'], R['lB'], 0, R['Fm_b'], None,
           (R['MY_left_b'], R['MY_right_b']), R['MX_c_b'], (R['Mm_A_b'], R['Mm_c_b']), R['T1'],
           dict(Fr='Fr1', Fa='Fa1', Ft='Ft1'))
    epures('epure_slow', 'Расчетная схема и эпюры моментов тихоходного вала',
           R['lm_t'], R['lT'], 0, R['Fm_t'], None,
           (R['MY_left_t'], R['MY_right_t']), R['MX_c_t'], (R['Mm_A_t'], R['Mm_c_t']), R['T2'],
           dict(Fr='Fr2', Fa='Fa2', Ft='Ft2'))
    print('ok')
