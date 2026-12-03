"""Расчётные схемы и эпюры валов: fig/epure_slow.png, fig/epure_fast.png.

Направления сил — как в уравнениях равновесия записки и в примере Дмитриевой (рис. 13.2):
Fк вниз (консоль), Fr — к оси колеса/червяка (вниз), осевая Fx приложена на делительной окружности
(плечо d/2) и направлена к опоре A, Ft — в вертикальной плоскости вниз. Реакции: XA вверх, XB вниз, YA и YB вверх.
"""
import os
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Ellipse
from calc import R

HERE = os.path.dirname(os.path.abspath(__file__))
FIG = os.path.join(HERE, 'fig')
os.makedirs(FIG, exist_ok=True)
plt.rcParams['font.family'] = 'DejaVu Sans'
BLUE = '#3050c0'
ASPECT = 0.68          # окружность на неравномасштабных осях


def fmt(v):
    return f'{v:.2f}'.replace('.', ',').replace('-', '−')


def arrow(ax, x, y, dx, dy, label, ha='left', dl=(0, 0)):
    """Стрелка из (x, y) в (x + dx, y + dy), подпись у острия."""
    ax.annotate('', xy=(x + dx, y + dy), xytext=(x, y), arrowprops=dict(arrowstyle='-|>', color=BLUE, lw=1.1))
    ax.text(x + dx + (2 if ha == 'left' else -2) + dl[0], y + dy + dl[1], label, fontsize=8, ha=ha,
            va='center', color=BLUE)


def support(ax, x, y):
    ax.plot([x, x - 4, x + 4, x], [y, y - 6, y - 6, y], color=BLUE, lw=0.8)


def epure(ax, xs, ys, y0, scale, label, show=None):
    pts = [(x, y0 + v * scale) for x, v in zip(xs, ys)]
    ax.plot([p[0] for p in pts], [p[1] for p in pts], 'k', lw=0.9)
    ax.plot([xs[0], xs[-1]], [y0, y0], 'k', lw=0.9)
    for i in range(len(xs) - 1):
        x0, x1 = xs[i], xs[i + 1]
        n = max(int((x1 - x0) / 3), 1)
        for k in range(n + 1):
            x = x0 + (x1 - x0) * k / n
            v = ys[i] + (ys[i + 1] - ys[i]) * (x - x0) / (x1 - x0) if x1 > x0 else ys[i]
            ax.plot([x, x], [y0, y0 + v * scale], 'k', lw=0.35)
    for x, v in zip(xs, ys):
        if show is None or x in show:
            ax.text(x + 1.5, y0 + v * scale + (3 if v >= 0 else -3), fmt(v) if v else '0', fontsize=7,
                    va='bottom' if v >= 0 else 'top')
    ax.text(xs[-1] + 4, y0, label, fontsize=8, va='center')


def gear_scheme(ax, xC, y, r, Fx, Ft, d_name):
    """Колесо (червяк) в пространственной схеме: Fr к центру, Fx на плече d/2 к опоре A, Ft — ⊗ (от нас)."""
    ax.add_patch(Ellipse((xC, y), 2 * r * ASPECT, 2 * r, fill=False, ec='k', lw=0.8, ls=(0, (6, 2, 1, 2))))
    top = y + r
    arrow(ax, xC, top + 13, 0, -13 + 0.5, 'Fr', dl=(1, 6))
    arrow(ax, xC, top, -16, 0, Fx, ha='right')
    cx = xC + 14
    ax.add_patch(Ellipse((cx, top + 3), 4.6 * ASPECT, 4.6, fill=False, ec=BLUE, lw=0.9))
    ax.plot([cx - 1.6 * ASPECT, cx + 1.6 * ASPECT], [top + 1.4, top + 4.6], color=BLUE, lw=0.9)
    ax.plot([cx - 1.6 * ASPECT, cx + 1.6 * ASPECT], [top + 4.6, top + 1.4], color=BLUE, lw=0.9)
    ax.text(cx + 3, top + 3, Ft, fontsize=8, color=BLUE, va='center')
    ax.plot([xC + r + 2, xC + r + 8], [y, y], 'k', lw=0.4)
    ax.plot([xC + 2, xC + r + 8], [top, top], 'k', lw=0.4)
    ax.annotate('', xy=(xC + r + 6, top), xytext=(xC + r + 6, y), arrowprops=dict(arrowstyle='<|-|>', lw=0.6))
    ax.text(xC + r + 8, y + r / 2, d_name, fontsize=7, va='center')


def lever_force(ax, xC, y, h, Fx):
    """Осевая сила на плече: короткая жёсткая связь от оси и горизонтальная стрелка к опоре A."""
    ax.plot([xC, xC], [y, y + h], 'k', lw=1.2)
    arrow(ax, xC, y + h, -16, 0, Fx, ha='right')


def shaft(fig_name, a, b, Fk, Fr, Fx_name, Ft_name, d_name, r_draw, M, T, sections=(), show_M=True, b2=None):
    b2 = b if b2 is None else b2
    xF, xA, xC, xB = 0, a, a + b, a + b + b2
    rows = 4 if show_M else 3
    fig, ax = plt.subplots(figsize=(8.4, 11.6 if show_M else 7.4))
    ax.set_xlim(-25, xB + 55)
    ax.set_ylim(-480 if show_M else -235, 90)
    ax.axis('off')
    # --- расчётная схема
    y = 0
    ax.text(xF - 20, y + 75, 'Расчетная схема', fontsize=9)
    ax.plot([xF, xB], [y, y], 'k', lw=1.4)
    support(ax, xA, y)
    support(ax, xB, y)
    ax.text(xA - 3, y - 13, 'A', fontsize=9)
    ax.text(xB - 3, y - 13, 'B', fontsize=9)
    arrow(ax, xF, y + 14, 0, -13, 'Fк')
    gear_scheme(ax, xC, y, r_draw, Fx_name, Ft_name, d_name)
    for x0, x1, t in ((xF, xA, f'a = {a} мм'), (xA, xC, f'b = {b} мм'), (xC, xB, f'{"b" if b2 == b else "c"} = {b2} мм')):
        ax.text((x0 + x1) / 2 + (8 if x0 == xA else 0), y - 13, t, ha='center', fontsize=8)
    for x, t in sections:
        ax.plot([x, x], [y + 52, y + 62], color='#c02020', lw=2)
        ax.text(x, y + 64, t, ha='center', fontsize=8, style='italic')
    # --- горизонтальная плоскость
    y = -75
    ax.text((xF + xB) / 2, y + 30, 'Горизонтальная плоскость (ZOX)', ha='center', fontsize=9)
    ax.plot([xF, xB], [y, y], 'k', lw=1.0)
    support(ax, xA, y)
    support(ax, xB, y)
    arrow(ax, xF, y + 13, 0, -13, 'Fк')
    arrow(ax, xA, y - 14, 0, 14, 'XA')
    arrow(ax, xC, y + 13, 0, -13, 'Fr', dl=(0, 6))
    lever_force(ax, xC, y, 9, f'{Fx_name} (плечо {d_name})')
    arrow(ax, xB, y + 13, 0, -13, 'XB')
    if show_M:
        epure(ax, [xF, xA, xC, xC, xB], [0, M['MX2'], M['MX3'], M['MX1'], 0], y - 85, M['kx'], 'Mx, Н·мм')
    # --- вертикальная плоскость
    y = -268 if show_M else -160
    ax.text((xF + xB) / 2, y + 22, 'Вертикальная плоскость (YOZ)', ha='center', fontsize=9)
    ax.plot([xF, xB], [y, y], 'k', lw=1.0)
    support(ax, xA, y)
    support(ax, xB, y)
    arrow(ax, xA, y - 14, 0, 14, 'YA')
    arrow(ax, xC, y + 13, 0, -13, Ft_name)
    arrow(ax, xB, y - 14, 0, 14, 'YB')
    if show_M:
        epure(ax, [xA, xC, xB], [0, M['MY'], 0], y - 90, M['ky'], 'My, Н·мм')
        epure(ax, [xF, xC], [T, T], -465, M['kt'], '', show=[xC])
        ax.text(xB + 4, -465, 'Mкр, Н·мм', fontsize=8, va='center')
    for x in (xF, xA, xC, xB):
        ax.plot([x, x], [-470 if show_M else -200, 5], color='0.6', lw=0.4, ls=':')
    fig.savefig(os.path.join(FIG, fig_name), dpi=170, bbox_inches='tight')
    plt.close(fig)


def slow():
    M = dict(MX1=R['MX1'], MX2=R['MX2'], MX3=R['MX3'], MY=R['MY3'], kx=0.00075, ky=0.0007, kt=0.00006)
    sec = ((R['c_slow'], 'III–III'), (R['a_slow'], 'I–I'), (R['a_slow'] + R['b_slow'], 'II–II'))
    shaft('epure_slow.png', R['a_slow'], R['b_slow'], R['Fk3'], R['Fr'], 'Fx2', 'Ft2', 'd2/2', 20, M,
          R['T3'] * 1000, sec)


def fast():
    M = dict(MX1=R['MX1f'], MX2=R['MX2f'], MX3=R['MX3f'], MY=R['MYf'], kx=0.0006, ky=0.0006, kt=0.0004)
    shaft('epure_fast.png', R['a_fast'], round(R['lA_f']), R['Fk2'], R['Fr'], 'Fx1', 'Ft1', 'dw1/2', 14, M,
          R['T1'] * 1000, b2=round(R['lB_f']))


if __name__ == '__main__':
    slow()
    fast()
    print('fig ok')
