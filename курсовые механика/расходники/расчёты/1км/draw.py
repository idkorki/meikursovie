"""Рисунки для записки: эскизы валов с размерами (через Sheet) и эпюры моментов (matplotlib)."""
import os
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon
import numpy as np
import calc as C
from calc import R, G
from sheet import Sheet

HERE = os.path.dirname(os.path.abspath(__file__))
FIG = os.path.join(HERE, 'fig')
os.makedirs(FIG, exist_ok=True)
plt.rcParams['font.family'] = 'DejaVu Sans'


def fmt(v):
    return f'{v:g}'.replace('.', ',')


def shaft_sketch(name, steps, labels, extra, w=None, h=120, xo=None):
    """Эскиз ступенчатого вала: steps [(x0, x1, d)], labels — подписи участков."""
    x_min, x_max = steps[0][0], steps[-1][1]
    w = w or (x_max - x_min + 60)
    S = Sheet(w, h)
    ox = xo if xo is not None else 30 - x_min
    oy = h / 2 + 5

    def P(x, y):
        return (ox + x, oy + y)

    top, bot = [], []
    for i, (a, b, d) in enumerate(steps):
        c0 = 1.0 if i == 0 else 0
        c1 = 1.0 if i == len(steps) - 1 else 0
        top += [P(a, d / 2 - c0), P(a + c0, d / 2), P(b - c1, d / 2), P(b, d / 2 - c1)]
        bot += [P(a, -d / 2 + c0), P(a + c0, -d / 2), P(b - c1, -d / 2), P(b, -d / 2 + c1)]
    S.poly(top + bot[::-1])
    for (a, b, d), (_, _, dn) in zip(steps[:-1], steps[1:]):
        m = min(d, dn)
        S.line(P(b, -m / 2), P(b, m / 2))
    S.line(P(x_min - 8, 0), P(x_max + 8, 0), 'axis')
    dmax = max(d for _, _, d in steps)
    for i, (a, b, d) in enumerate(steps):
        S.hdim(ox + a, ox + b, oy - dmax / 2 - 10 - (6 if i % 2 else 0), fmt(round(b - a, 1)),
               oy - d / 2, oy - d / 2, above=True, size=3.2)
        xm = (a + b) / 2
        S.line(P(xm, -d / 2), P(xm, d / 2), 'dim')
        S.arrow(P(xm, -d / 2), P(xm, 0))
        S.arrow(P(xm, d / 2), P(xm, 0))
        S.text(P(xm - 0.8, 4), labels[i][0], 3.2, 90, 'left', 'bottom', 'dim')
        S.text(P(xm, dmax / 2 + 4), labels[i][1], 3.2, 0, 'center', 'bottom', 'text')
    S.hdim(ox + x_min, ox + x_max, oy - dmax / 2 - 26, fmt(round(x_max - x_min, 1)), oy - steps[0][2] / 2,
           oy - steps[-1][2] / 2, size=3.2)
    for fn in extra:
        fn(S, P)
    S.to_matplotlib(os.path.join(FIG, name + '.pdf'), os.path.join(FIG, name + '.png'), dpi=250)


def worm_extra(S, P):
    a, b = G['fA']
    S.text(P((a + b) / 2, -34), 'опора A (308)', 3, 0, 'center', 'top')
    a, b = G['fB']
    S.text(P((a + b) / 2, -34), 'опора B (2×1027308А)', 3, 0, 'center', 'top')


def slow_extra(S, P):
    S.text(P(-64.5, 38), '7209А', 3, 0, 'center', 'bottom')
    S.text(P(64.5, 38), '7209А', 3, 0, 'center', 'bottom')
    h0, h1 = G['z_hub']
    S.text(P((h0 + h1) / 2, 38), f'ступица колеса lст = {C.lst}', 3, 0, 'center', 'bottom')


def epures(name, title, c, lA, lB, Fm, MY, MX, Mm, T, labels):
    """x: 0 — точка Fм, c — опора A, c + lA — середина передачи, c + lA + lB — опора B."""
    xA, xC, xB = c, c + lA, c + lA + lB
    fig, axs = plt.subplots(5, 1, figsize=(8.3, 10.5), gridspec_kw=dict(hspace=0.35))
    fig.suptitle(title, fontsize=11)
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
    for a_, b_, t in ((0, xA, f'lм = {fmt(round(c, 2))}'), (xA, xC, fmt(round(lA, 2))), (xC, xB, fmt(round(lB, 2)))):
        ax.annotate('', xy=(a_, -36), xytext=(b_, -36), arrowprops=dict(arrowstyle='<|-|>', lw=0.6))
        ax.text((a_ + b_) / 2, -34, t, ha='center', fontsize=8)
    ax.set_xlim(-15, xB + 15)
    ax.set_ylim(-42, 40)

    def diag(ax, xs, ys, label):
        for i in range(len(xs) - 1):
            x0, x1 = xs[i], xs[i + 1]
            if x1 <= x0:
                continue
            for xx in np.arange(x0, x1, 4.0):
                yy = ys[i] + (ys[i + 1] - ys[i]) * (xx - x0) / (x1 - x0)
                ax.plot([xx, xx], [0, yy], color='k', lw=0.35)
        ax.plot(xs, ys, color='k', lw=1)
        ax.axhline(0, color='k', lw=0.8)
        for xx, yy in zip(xs, ys):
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
    fig.savefig(os.path.join(FIG, name + '.png'), dpi=200, bbox_inches='tight')
    plt.close(fig)


if __name__ == '__main__':
    shaft_sketch('worm_shaft', G['steps_b'],
                 [('Ø32', '1'), ('Ø36', '2'), ('Ø40', '3'), ('Ø48', '4'), ('Ø75,6', '5'), ('Ø48', '6'), ('Ø40', '7')],
                 [worm_extra], h=130)
    shaft_sketch('slow_shaft', G['steps_t'],
                 [('Ø40', 'шлицы'), ('Ø44', 'манж.'), ('Ø45', 'подш.'), ('Ø48', 'колесо'), ('Ø53', 'бурт'),
                  ('Ø50', ''), ('Ø45', 'подш.')], [slow_extra], h=120)
    epures('epure_fast', 'Расчетная схема и эпюры моментов вала-червяка', C.c_b, C.lA, C.lB, C.Fm_b,
           (C.MY_l_b, C.MY_r_b), C.MX_c_b, (C.Mm_A_b, C.Mm_c_b), C.T1, dict(Fr='Fr1', Fa='Fa1', Ft='Ft1'))
    epures('epure_slow', 'Расчетная схема и эпюры моментов тихоходного вала', C.c_t, C.lT / 2, C.lT / 2, C.Fm_t,
           (C.MY_l_t, C.MY_r_t), C.MX_c_t, (C.Mm_A_t, C.Mm_c_t), C.T2, dict(Fr='Fr2', Fa='Fa2', Ft='Ft2'))
    print('ok')
