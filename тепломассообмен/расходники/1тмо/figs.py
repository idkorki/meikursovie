"""Графики и схематический чертёж подогревателя."""
import math, numpy as np
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyArrowPatch, Polygon
from calc import *
plt.rcParams.update({'font.family': 'Liberation Serif', 'font.size': 12, 'mathtext.fontset': 'custom',
                     'mathtext.rm': 'Liberation Serif', 'mathtext.it': 'Liberation Serif:italic'})
w = np.array([o['w'] for o in PTS]); g = lambda k: np.array([o[k] for o in PTS])
def wopt():
    F = g('F2'); N = g('N'); f = F / F.max(); m = N / N.max(); d = f - m; i = np.where(np.diff(np.sign(d)))[0][0]
    return w[i] + (w[i + 1] - w[i]) * d[i] / (d[i] - d[i + 1]), f, m
def ax_(xl='$w_2$, м/с', yl=''):
    fig, ax = plt.subplots(figsize=(6.4, 3.6)); fig.subplots_adjust(left=0.14, right=0.97, top=0.95, bottom=0.17)
    ax.grid(color='#ccc', lw=0.6); ax.set_xlabel(xl); ax.set_ylabel(yl)
    from matplotlib.ticker import FuncFormatter
    fm = FuncFormatter(lambda v, p: ('%g' % round(v, 6)).replace('.', ','))
    ax.xaxis.set_major_formatter(fm); ax.yaxis.set_major_formatter(fm); return fig, ax
def save(fig, n): fig.savefig(f'img/{n}.png', dpi=200, facecolor='white'); plt.close(fig)
def make():
    import os; os.makedirs('img', exist_ok=True)
    # t–F
    fig, ax = ax_('$F/F_{\\mathrm{полн}}$', '$t$, °С')
    fr = np.linspace(0, 1, 50); ts_ = R['ts']; t2 = ts_ - R['dtb'] * np.exp(-np.log(R['dtb'] / R['dtm']) * fr)
    ax.plot([0, 1], [ts_, ts_], 'r', lw=2, label='пар, $t_s$ = %.2f °С' % ts_ if False else 'конденсирующийся пар')
    ax.plot(fr, t2, 'b', lw=2, label='вода')
    ax.annotate("$t_2'$ = 12 °С", (0, 12), (0.03, 30)); ax.annotate("$t_2''$ = 118 °С", (1, 118), (0.75, 135))
    ax.text(0.35, ts_ + 6, '$t_s$ = %s °С' % f'{ts_:.2f}'.replace('.', ','))
    ax.annotate('', (0.02, ts_), (0.02, 12), arrowprops=dict(arrowstyle='<->', lw=0.8)); ax.text(0.04, 100, 'Δ$t_б$')
    ax.annotate('', (0.98, ts_), (0.98, 118), arrowprops=dict(arrowstyle='<->', lw=0.8)); ax.text(0.9, 160, 'Δ$t_м$')
    ax.set_ylim(0, 240); ax.set_xlim(0, 1); ax.legend(loc='lower right'); save(fig, 'tF')
    fig, ax = ax_(yl='α, Вт/(м²·К)')
    ax.plot(w, g('al1'), 'o-', c='r', label='$α_1$ – конденсация пара'); ax.plot(w, g('al2'), 's-', c='b', label='$α_2$ – вода в трубах')
    ax.legend(); save(fig, 'alpha')
    fig, ax = ax_(yl='$k_l$, Вт/(м·К)'); ax.plot(w, g('kl'), 'o-', c='k'); save(fig, 'kl')
    fig, ax = ax_(yl='$F_2$, м²'); ax.plot(w, g('F2'), 'o-', c='g'); save(fig, 'F')
    fig, ax = ax_(yl='Δ$p$, кПа'); ax.plot(w, g('dp') / 1e3, 'o-', c='m', label='Δ$p$, кПа')
    ax2 = ax.twinx(); ax2.yaxis.set_major_formatter(ax.yaxis.get_major_formatter()); ax2.plot(w, g('N'), 's--', c='k', label='$N$, Вт'); ax2.set_ylabel('$N$, Вт')
    fig.legend(loc='upper left', bbox_to_anchor=(0.16, 0.93)); fig.subplots_adjust(right=0.87); save(fig, 'dpN')
    wo, f, m = wopt()
    fig, ax = ax_(yl='относительная величина')
    ax.plot(w, f, 'o-', c='g', label='$F_2/F_{2,\\max}$ (капитальные затраты)')
    ax.plot(w, m, 's-', c='m', label='$N/N_{\\max}$ (затраты энергии)')
    y0 = np.interp(wo, w, f); ax.plot([wo, wo], [0, y0], 'k--', lw=1); ax.plot(wo, y0, 'ko')
    ax.text(wo + 0.02, 0.03, '$w_{2,\\mathrm{опт}}$ = %s м/с' % f'{wo:.2f}'.replace('.', ','))
    ax.set_ylim(0, 1.05); ax.legend(loc='center left'); save(fig, 'opt')
    return wo
def drawing(o, fn='img/draw.png'):
    """Схематический чертёж вертикального двухходового пароводяного подогревателя (размеры в мм)."""
    D = o['D'] * 1000; h = o['h'] * 1000; Hk = 450  # высота водяных камер
    sc = 1 / 1000
    fig = plt.figure(figsize=(8.2, 10.5)); ax = fig.add_axes([0, 0, 1, 1]); ax.set_aspect('equal'); ax.axis('off')
    x0 = 0; xr = D
    ytop = h; yb = 0
    k = dict(color='k', lw=1.6)
    # корпус
    ax.add_patch(Rectangle((0, 0), D, h, fill=False, lw=2))
    # трубные доски
    for yy in (0, h): ax.add_patch(Rectangle((-60, yy - 40), D + 120, 80, fc='#bbb', ec='k', lw=1.2))
    # верхняя водяная камера с крышкой (с перегородкой – два хода)
    ax.add_patch(Polygon([(0, h + 40), (0, h + Hk), (D * 0.15, h + Hk + 180), (D * 0.85, h + Hk + 180), (D, h + Hk), (D, h + 40)], closed=False, fill=False, lw=2))
    ax.plot([D / 2, D / 2], [h + 40, h + Hk + 180], 'k', lw=1.6)
    # нижняя камера (поворотная)
    ax.add_patch(Polygon([(0, -40), (0, -Hk), (D * 0.15, -Hk - 180), (D * 0.85, -Hk - 180), (D, -Hk), (D, -40)], closed=False, fill=False, lw=2))
    # трубы (условно)
    for i in range(1, 12):
        xx = D * i / 12; ax.plot([xx, xx], [40, h - 40], color='#555', lw=0.8)
    # перегородки межтрубного пространства
    for j, yy in enumerate(np.linspace(h * 0.2, h * 0.8, 4)):
        if j % 2 == 0: ax.plot([0, D * 0.75], [yy, yy], 'k', lw=1.2)
        else: ax.plot([D * 0.25, D], [yy, yy], 'k', lw=1.2)
    # патрубки
    def pipe(x, y, dx, dy, txt, ha):
        ax.add_patch(FancyArrowPatch((x + dx, y + dy), (x, y), arrowstyle='-|>', mutation_scale=18, lw=1.8, color='k'))
        ax.text(x + dx * 1.05, y + dy * 1.05, txt, ha=ha, va='center', fontsize=11)
    pipe(0, h + Hk - 150, -700, 0, 'вход воды\n$G_2$ = 85 кг/с,\n$t_2\'$ = 12 °С', 'right')
    ax.add_patch(FancyArrowPatch((D, h + Hk - 150), (D + 700, h + Hk - 150), arrowstyle='-|>', mutation_scale=18, lw=1.8, color='k'))
    ax.text(D + 735, h + Hk - 150, "выход воды\n$t_2''$ = 118 °С", ha='left', va='center', fontsize=11)
    pipe(D, h - 300, 700, 0, 'вход пара\n$p_1$ = 20 бар,\n$x$ = 0,94', 'left')
    ax.add_patch(FancyArrowPatch((D * 0.8, 0), (D * 0.8 + 0, -0.0), arrowstyle='-'))
    ax.add_patch(FancyArrowPatch((0, 250), (-700, 250), arrowstyle='-|>', mutation_scale=18, lw=1.8, color='k'))
    ax.text(-735, 250, 'отвод\nконденсата', ha='right', va='center', fontsize=11)
    ax.add_patch(FancyArrowPatch((D, h * 0.55), (D + 450, h * 0.55), arrowstyle='-|>', mutation_scale=14, lw=1.2, color='k'))
    ax.text(D + 480, h * 0.55, 'отсос\nвоздуха', ha='left', va='center', fontsize=10)
    # размеры
    def vd(x, a, b, t):
        ax.annotate('', (x, a), (x, b), arrowprops=dict(arrowstyle='<|-|>', lw=0.9, shrinkA=0, shrinkB=0, color='k'))
        ax.text(x - 60, (a + b) / 2, t, rotation=90, ha='right', va='center', fontsize=11)
    def hd(y, a, b, t):
        ax.annotate('', (a, y), (b, y), arrowprops=dict(arrowstyle='<|-|>', lw=0.9, shrinkA=0, shrinkB=0, color='k'))
        ax.text((a + b) / 2, y - 70, t, ha='center', va='top', fontsize=11)
    ax.plot([-1550, -60], [0, 0], 'k', lw=0.5); ax.plot([-1550, -60], [h, h], 'k', lw=0.5)
    vd(-1500, 0, h, 'h = %d' % round(h))
    hd(-Hk - 450, 0, D, 'D = %d' % round(D)); ax.plot([0, 0], [-Hk - 520, -Hk], 'k', lw=0.5); ax.plot([D, D], [-Hk - 520, -Hk], 'k', lw=0.5)
    ax.text(D / 2, h + Hk + 300, 'перегородка\nводяной камеры', ha='center', va='bottom', fontsize=10)
    ax.text(D / 2, -Hk - 900, 'Трубы латунные 30×2,5 мм, s = 48 мм; число ходов z = 2;\nчисло труб в ходе n = %d, всего %d; F = %s м²' %
            (o['n'], 2 * o['n'], f"{o['F2']:.1f}".replace('.', ',')), ha='center', va='top', fontsize=11)
    ax.set_xlim(-2300, D + 2100); ax.set_ylim(-Hk - 1500, h + Hk + 900)
    fig.savefig(fn, dpi=200, facecolor='white'); plt.close(fig)
if __name__ == '__main__':
    wo = make(); print(wo); drawing(point(wo))
