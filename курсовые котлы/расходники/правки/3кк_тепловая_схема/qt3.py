"""3кк (ТГМП-314А, вар. 2): тепловая схема котлоагрегата (Q–t), как на слайде 24 консультации № 5 (КР_5-7 ЭКиСТ).
Числа – таблица 8 записки."""
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
plt.rcParams.update({'font.family': 'Liberation Serif', 'font.size': 12})
names = ['Топочная\nкамера', 'ШПП', 'ПК', 'КПВД', 'КПНД', 'ЭК', 'РВП']
Q = [14262, 5500, 1057, 4040, 6065, 3045, 3825]
tg = [2020, 1358, 1103, 1053, 832, 496, 334, 120]
x = [0]
for q in Q: x.append(x[-1] + q)
fig, ax = plt.subplots(figsize=(10, 6.2))
fig.subplots_adjust(left=0.085, right=0.975, top=0.97, bottom=0.17)
for xi in x[1:-1]: ax.axvline(xi, color='#999', lw=0.7)
ax.plot(x, tg, '-o', color='k', lw=2, ms=4, label='газы, ϑг')
off = {0: (250, 15), 2: (-1300, 40), 7: (-950, 40)}
for i, (xi, t) in enumerate(zip(x, tg)):
    dx, dy = off.get(i, (150, 40)); ax.text(xi + dx, t + dy, f'{t}', fontsize=11)
ax.text(x[0] + 250, 2020 - 120, 'ϑа', fontsize=12, style='italic')
W = dict(color='#1f4e9c', lw=2)
# первичный тракт: экраны топки, впрыск 1, ШПП, ПК, впрыск 2, КПВД
ax.plot([x[0], x[1]], [315, 418], **W, label='рабочая среда, tр.с')
ax.plot([x[1], x[1]], [418, 410], **W); ax.plot([x[1], x[2]], [410, 477], **W)
ax.plot([x[2], x[3]], [477, 477], **W)
ax.plot([x[3], x[3]], [477, 465], **W); ax.plot([x[3], x[4]], [465, 545], **W)
# КПНД (противоток: горячий конец у входа газов), ЭК
ax.plot([x[4], x[5]], [545, 310], **W, ls='--')
ax.plot([x[5], x[6]], [316, 265], **W)
A = dict(color='#2e7d32', lw=2)
ax.plot([x[6], x[7]], [303, 30], **A, label='воздух, tв')
fs = 10
for xx, yy, s in [(x[0] + 150, 315 - 75, '315'), (x[1] - 1500, 418 + 25, '418'), (x[1] + 150, 410 - 75, '410'),
                  (x[2] - 900, 477 + 25, '477'), (x[3] + 150, 465 - 75, '465'), (x[4] - 1000, 545 + 25, '545'),
                  (x[5] - 900, 310 - 80, '310'), (x[5] + 150, 316 + 25, '316'), (x[6] - 900, 265 - 80, '265'),
                  (x[6] + 650, 175, '303'), (x[7] - 1500, 20, '30')]:
    ax.text(xx, yy, s, fontsize=fs, color='#1f4e9c' if float(s) > 100 and xx < x[6] else '#2e7d32' if xx >= x[6] else '#1f4e9c')
ax.annotate('впр 1', xy=(x[1], 414), xytext=(x[1] - 2600, 620), fontsize=11, arrowprops=dict(arrowstyle='->', lw=0.8))
ax.annotate('впр 2', xy=(x[3], 471), xytext=(x[3] - 2400, 690), fontsize=11, arrowprops=dict(arrowstyle='->', lw=0.8))
ax.text((x[4] + x[5]) / 2 - 400, 250, 'пар\nпромперегрева', fontsize=9.5, color='#1f4e9c', ha='center')
ax.set_xlim(0, x[-1] + 300); ax.set_ylim(0, 2200)
ax.set_xticks(range(0, 40001, 5000)); ax.set_yticks(range(0, 2201, 200))
ax.grid(axis='y', color='#ddd', lw=0.6)
ax.set_ylabel('ϑг, tр.с, °С', fontsize=13)
ax.set_xlabel('Q, кДж/м³', fontsize=13, labelpad=28)
for i, n in enumerate(names):
    ax.text((x[i] + x[i + 1]) / 2, -150, n, ha='center', va='top', fontsize=10.5, linespacing=1.0)
ax.legend(loc='upper right', fontsize=11, framealpha=1)
fig.savefig('qt3.png', dpi=200, facecolor='white')
