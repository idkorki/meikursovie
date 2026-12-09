"""3кк: тепловая схема (Q–t) только до КПВД включительно – числа из таблицы 8 записки."""
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
plt.rcParams.update({'font.family': 'Liberation Serif', 'font.size': 12})
names = ['Топочная камера', 'ШПП', 'ПК', 'КПВД']
Q = [14262, 5500, 1057, 4040]
tg = [2020, 1358, 1103, 1053, 832]
x = [0]
for q in Q: x.append(x[-1] + q)
fig, ax = plt.subplots(figsize=(10, 6.2))
fig.subplots_adjust(left=0.085, right=0.975, top=0.97, bottom=0.15)
for xi in x[1:-1]: ax.axvline(xi, color='#999', lw=0.7)
ax.plot(x, tg, '-o', color='k', lw=2, ms=4, label='газы, ϑг')
off = {0: (250, 15), 2: (-700, 45), 3: (120, 45), 4: (-550, 45)}
for i, (xi, t) in enumerate(zip(x, tg)):
    dx, dy = off.get(i, (150, 40)); ax.text(xi + dx, t + dy, f'{t}', fontsize=11)
ax.text(x[0] + 250, 2020 - 120, 'ϑа', fontsize=12, style='italic')
W = dict(color='#1f4e9c', lw=2)
ax.plot([x[0], x[1]], [315, 418], **W, label='рабочая среда, tр.с')
ax.plot([x[1], x[1]], [418, 410], **W); ax.plot([x[1], x[2]], [410, 477], **W)
ax.plot([x[2], x[3]], [477, 477], **W)
ax.plot([x[3], x[3]], [477, 465], **W); ax.plot([x[3], x[4]], [465, 545], **W)
for xx, yy, s in [(x[0] + 150, 315 - 75, '315'), (x[1] - 900, 418 + 35, '418'), (x[1] + 150, 410 - 75, '410'),
                  (x[2] - 500, 477 + 30, '477'), (x[3] + 150, 465 - 75, '465'), (x[4] - 500, 545 + 30, '545')]:
    ax.text(xx, yy, s, fontsize=10, color='#1f4e9c')
ax.annotate('впр 1', xy=(x[1], 414), xytext=(x[1] - 1800, 680), fontsize=11, arrowprops=dict(arrowstyle='->', lw=0.8))
ax.annotate('впр 2', xy=(x[3], 471), xytext=(x[3] - 1500, 760), fontsize=11, arrowprops=dict(arrowstyle='->', lw=0.8))
ax.set_xlim(0, x[-1] + 200); ax.set_ylim(0, 2200)
ax.set_xticks(range(0, 25001, 2500)); ax.set_yticks(range(0, 2201, 200))
ax.grid(axis='y', color='#ddd', lw=0.6)
ax.set_ylabel('ϑг, tр.с, °С', fontsize=13)
ax.set_xlabel('Q, кДж/м³', fontsize=13, labelpad=24)
for i, n in enumerate(names):
    ax.text((x[i] + x[i + 1]) / 2, -150, n, ha='center', va='top', fontsize=10.5)
ax.legend(loc='upper right', fontsize=11, framealpha=1)
fig.savefig('qt_kpvd.png', dpi=200, facecolor='white')
