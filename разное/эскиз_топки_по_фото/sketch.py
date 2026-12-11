"""Эскиз топки по размерам из п. 1.7 (фото от заказчика, 2026-12-11): bт 8,47; aт 16,32; hпр 26,1; bвч 3,3; hвч 7,2."""
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Polygon
plt.rcParams.update({'font.family': 'Liberation Serif', 'font.size': 11})
bt, at, hpr, bvch, hvch = 8.47, 16.32, 26.1, 3.3, 7.2
fig = plt.figure(figsize=(16.54, 11.69))  # A3 альбом
ax = fig.add_axes([0.03, 0.06, 0.50, 0.88]); ax2 = fig.add_axes([0.58, 0.40, 0.39, 0.50])
for a in (ax, ax2): a.set_aspect('equal'); a.axis('off')
K = dict(color='k', lw=1.6)
def dim(a, p1, p2, txt, off, vert=False, fs=11):
    (x1, y1), (x2, y2) = p1, p2
    if vert:
        xx = x1 + off; a.plot([x1, xx + 0.3 * (1 if off > 0 else -1)], [y1, y1], 'k', lw=0.5); a.plot([x2, xx + 0.3 * (1 if off > 0 else -1)], [y2, y2], 'k', lw=0.5)
        a.annotate('', (xx, y1), (xx, y2), arrowprops=dict(arrowstyle='<|-|>', lw=0.7, color='k', mutation_scale=8))
        a.text(xx - 0.25, (y1 + y2) / 2, txt, rotation=90, ha='center', va='center', fontsize=fs, backgroundcolor='white')
    else:
        yy = y1 + off; a.plot([x1, x1], [y1, yy + 0.3 * (1 if off > 0 else -1)], 'k', lw=0.5); a.plot([x2, x2], [y2, yy + 0.3 * (1 if off > 0 else -1)], 'k', lw=0.5)
        a.annotate('', (x1, yy), (x2, yy), arrowprops=dict(arrowstyle='<|-|>', lw=0.7, color='k', mutation_scale=8))
        a.text((x1 + x2) / 2, yy + 0.25, txt, ha='center', va='bottom', fontsize=fs, backgroundcolor='white')
# ---- продольный разрез: фронт слева (x=0), задняя стена справа (x=bt)
H = hpr + hvch
ax.add_patch(Rectangle((0, 0), bt, hpr, fill=False, **K))
ax.plot([0, 0, bvch, bvch], [hpr, H, H, hpr], **K)          # верхняя часть: фронт, потолок
ax.plot([bt, bt + 3.5], [hpr, hpr], **K); ax.plot([bvch, bt + 3.5], [H, H], **K)  # горизонтальный газоход
ax.text(bt + 1.75, hpr + hvch * 0.62, 'в гориз.\nгазоход', ha='center', va='center', fontsize=10)
ax.annotate('', (bt + 3.3, hpr + 1.2), (bt + 0.6, hpr + 1.2), arrowprops=dict(arrowstyle='-|>', lw=1.2, color='k'))
# ширмы в выходной части
for x in [bvch + 0.6 + i * 0.75 for i in range(7)]:
    ax.plot([x, x], [hpr + 0.4, H - 0.3], color='#555', lw=1.2)
ax.text(bvch + (bt - bvch) / 2, H + 0.4, 'ширмы', ha='center', fontsize=10)
# плоскость Fш (штрих)
ax.plot([bvch, bt, bt], [hpr, hpr, H], 'k--', lw=0.9)
ax.text(bt - 0.2, H - 1.0, 'Fш', ha='right', fontsize=10, backgroundcolor='white')
# под и холодная воронка не задана – под плоский
ax.add_patch(Polygon([(0, 0), (bt, 0), (bt, -0.35), (0, -0.35)], closed=True, hatch='////', fill=False, lw=0.8))
ax.text(bt / 2, 0.6, 'под топки', ha='center', fontsize=10)
ax.text(bt / 2, hpr / 2, 'призматическая\nчасть топки', ha='center', va='center', fontsize=12)
ax.text(bvch / 2, hpr + hvch / 2, 'верхняя\nчасть', ha='center', va='center', fontsize=10)
ax.text(-0.3, hpr / 2 + 5, 'фронт', rotation=90, ha='right', va='center', fontsize=10)
# размеры
dim(ax, (0, 0), (bt, 0), 'bт = 8470', -2.2)
dim(ax, (0, H), (bvch, H), 'bв.ч = 3300', 1.3)
dim(ax, (bvch, hpr), (bt, hpr), 'bт − bв.ч = 5170', -1.6)
dim(ax, (0, 0), (0, hpr), 'hпр = 26 100', -2.0, vert=True)
dim(ax, (0, hpr), (0, H), 'hв.ч = 7200', -2.0, vert=True)
dim(ax, (bt, 0), (bt, H), 'H = 33 300', 5.4, vert=True)
for y, s in [(0, '±0,000'), (hpr, '+26,100'), (H, '+33,300')]:
    ax.text(bt + 5.9, y, s, va='center', fontsize=10)
ax.set_xlim(-4, bt + 8); ax.set_ylim(-4, H + 3)
ax.set_title('Продольный разрез топки', fontsize=13, pad=4)
# ---- план (сечение призматической части)
ax2.add_patch(Rectangle((0, 0), at, bt, fill=False, **K))
ax2.add_patch(Rectangle((0, bt - bvch), at, bvch, fill=False, ls='--', lw=0.9, color='k'))
ax2.text(at / 2, bt - bvch / 2, 'контур верхней части (bв.ч)', ha='center', va='center', fontsize=10)
ax2.text(at / 2, (bt - bvch) / 2, 'сечение топки  aт × bт', ha='center', va='center', fontsize=12)
ax2.text(at / 2, bt + 0.25, 'фронт', ha='center', va='bottom', fontsize=10)
dim(ax2, (0, 0), (at, 0), 'aт = 16 320', -1.8)
dim(ax2, (at, 0), (at, bt), 'bт = 8470', 1.8, vert=True)
ax2.set_xlim(-1, at + 3); ax2.set_ylim(-3, bt + 1.5)
ax2.set_title('План (сечение призматической части)', fontsize=13, pad=4)
# ---- характеристики
T = ('Геометрические характеристики топки\n'
     'Fпр = 2(bт + aт)hпр = 1294,04 м²\n'
     'Fпод = bт·aт = 138,23 м²\n'
     'Fв.ч = (2bв.ч + aт)hв.ч + aт·bв.ч = 218,88 м²\n'
     'Fт = Fпр + Fв.ч + Fпод = 1651,15 м²\n'
     'Fш = ((bт − bв.ч) + hв.ч)aт = 201,88 м²\n'
     'Vт = Fпод·hпр + bв.ч·aт·hв.ч = 3995,58 м³\n'
     's = 3,6Vт/(Fт + Fш) = 7,7625 м\n\nРазмеры в мм, отметки в м. Масштаб условный.')
fig.text(0.585, 0.08, T, fontsize=12, va='bottom', linespacing=1.6, bbox=dict(boxstyle='square', fc='white', ec='k', lw=0.8, pad=0.8))
fig.text(0.5, 0.975, 'Эскиз топочной камеры', ha='center', fontsize=16, weight='bold')
fig.savefig('Эскиз_топки.pdf'); fig.savefig('Эскиз_топки.png', dpi=110)
