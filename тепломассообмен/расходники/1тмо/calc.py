"""РЗ № 2 «Теплогидравлический расчёт теплообменного аппарата» (ТМО, Шацких), вариант Власова М.Г.
Свойства – таблицы П.3, П.4 задачника Цветкова (линейная интерполяция), методика – задача 12.14 и гл. 5, 7."""
import math
import numpy as np
# --- задание
G2 = 85.0; t2a = 12.0; t2b = 118.0; p1 = 20.0; y = 0.06; x = 1 - y
d2 = 0.030; dst = 0.0025; d1 = d2 - 2 * dst; sig = 1.6; s = sig * d2
z = 2  # число ходов (выбор ниже)
W = np.round(np.arange(0.5, 1.5001, 0.1), 2)
# --- таблицы Цветкова
P3 = {  # t: rho, cp, lam*100, nu*1e6, Pr
 0: (999.9, 4.212, 55.1, 1.789, 13.67), 10: (999.7, 4.191, 57.4, 1.306, 9.52), 20: (998.2, 4.183, 59.9, 1.006, 7.02),
 30: (995.7, 4.174, 61.8, 0.805, 5.42), 40: (992.2, 4.174, 63.5, 0.659, 4.31), 50: (988.1, 4.174, 64.8, 0.556, 3.54),
 60: (983.2, 4.179, 65.9, 0.478, 2.98), 70: (977.8, 4.187, 66.8, 0.415, 2.55), 80: (971.8, 4.195, 67.4, 0.365, 2.21),
 90: (965.3, 4.208, 68.0, 0.326, 1.95), 100: (958.4, 4.220, 68.3, 0.295, 1.75), 110: (951.0, 4.233, 68.5, 0.272, 1.60),
 120: (943.1, 4.250, 68.6, 0.252, 1.47), 130: (934.8, 4.266, 68.6, 0.233, 1.36), 140: (926.1, 4.287, 68.5, 0.217, 1.26),
 150: (917.0, 4.313, 68.4, 0.203, 1.17), 160: (907.4, 4.346, 68.3, 0.191, 1.10), 170: (897.3, 4.380, 67.9, 0.181, 1.05),
 180: (886.9, 4.417, 67.4, 0.173, 1.00), 190: (876.0, 4.459, 67.0, 0.165, 0.96), 200: (863.0, 4.505, 66.3, 0.158, 0.93),
 210: (852.8, 4.555, 65.5, 0.153, 0.91), 220: (840.3, 4.614, 64.5, 0.149, 0.89)}
P4 = {200: (15.55, 7.862, 1940.7), 210: (19.08, 9.588, 1900.5), 220: (23.20, 11.62, 1857.8)}  # p бар, rho'', r
def w3(t):
    a = int(t // 10 * 10); b = a + 10; f = (t - a) / 10
    return a, b, f, [P3[a][i] + f * (P3[b][i] - P3[a][i]) for i in range(5)]
def lin(a, b, f): return a + f * (b - a)
R = {}
# пар
fp = (p1 - P4[210][0]) / (P4[220][0] - P4[210][0]); ts = 210 + 10 * fp
r = lin(P4[210][2], P4[220][2], fp) * 1e3; rho_p = lin(P4[210][1], P4[220][1], fp); r_ef = x * r
R.update(fp=fp, ts=ts, r=r, rho_p=rho_p, r_ef=r_ef)
# напор
dtb = ts - t2a; dtm = ts - t2b; dt = (dtb - dtm) / math.log(dtb / dtm)
R.update(dtb=dtb, dtm=dtm, dt=dt)
# вода
t2 = (t2a + t2b) / 2; a2, b2, f2, (rho2, cp2, lam2, nu2, Pr2) = w3(t2); lam2 /= 100; nu2 *= 1e-6; mu2 = rho2 * nu2
Q = G2 * cp2 * 1e3 * (t2b - t2a)
R.update(t2=t2, rho2=rho2, cp2=cp2, lam2=lam2, nu2=nu2, Pr2=Pr2, mu2=mu2, Q=Q)
# конденсат при ts
_, _, fs, (rho1, cp1, lam1, nu1, Pr1) = w3(ts); lam1 /= 100; nu1 *= 1e-6; mu1 = rho1 * nu1
lg = (nu1 ** 2 / 9.81 * rho1 / (rho1 - rho_p)) ** (1 / 3); B = 4 / (r_ef * mu1)
R.update(rho1=rho1, lam1=lam1, nu1=nu1, Pr1=Pr1, mu1=mu1, lg=lg, B=B)
f1 = math.pi * d1 ** 2 / 4
def point(w, n=None, tc_iter=True):
    """Расчёт для скорости w (n – число труб в ходе; если None, округляется)."""
    o = {'w0': w}
    n_r = G2 / (rho2 * f1 * w); n = n or round(n_r); w = G2 / (rho2 * f1 * n)
    Re2 = w * d1 / nu2; xi = (0.79 * math.log(Re2 / 8)) ** -2
    qh = Q / (math.pi * d2 * n * z); Re1 = B * qh
    al1 = lam1 / lg * Re1 / (9150 + 58 * Pr1 ** -0.5 * (Re1 ** 0.75 - 253))
    tc = (t2 + ts) / 2; hist = []
    for _ in range(20):
        _, _, _, pc = w3(tc); muc = pc[0] * pc[3] * 1e-6; et = (muc / mu2) ** -0.11
        Nu2 = xi / 8 * Re2 * Pr2 / (1 + 900 / Re2 + 12.7 * math.sqrt(xi / 8) * (Pr2 ** (2 / 3) - 1)) * et
        al2 = Nu2 * lam2 / d1
        lst = 101 + 0.165 * tc
        kL = math.pi / (1 / (al1 * d2) + 1 / (2 * lst) * math.log(d2 / d1) + 1 / (al2 * d1))  # Вт/(м·К) с π
        ql = kL * dt
        tc_new = t2 + ql / (math.pi * d1 * al2)   # температура внутренней поверхности
        hist.append((tc, et, al2, kL, tc_new))
        if abs(tc_new - tc) < 0.05 or not tc_iter: break
        tc = tc_new
    kl = kL / math.pi   # «линейный коэффициент» как в образце (без π)
    L = Q / (kL * dt); F2 = math.pi * d2 * L; h = L / (z * n)
    D = s * math.sqrt(4 * z * n / math.pi)
    # гидравлика
    dptr = xi * z * h / d1 * rho2 * w ** 2 / 2
    zm = z * 0.5 + z * 1.0 + (z - 1) * 1.0
    dpm = zm * rho2 * w ** 2 / 2
    rin = w3(t2a)[3][0]; rout = w3(t2b)[3][0]; win = G2 / (rin * f1 * n); wout = G2 / (rout * f1 * n)
    dpu = rout * wout ** 2 - rin * win ** 2
    dp = dptr + dpm + dpu; N = G2 * dp / rho2
    o.update(n_r=n_r, n=n, w=w, Re2=Re2, xi=xi, qh=qh, Re1=Re1, al1=al1, tc=tc, et=et, Nu2=Nu2, al2=al2, lst=lst,
             kL=kL, kl=kl, k=kL / (math.pi * d2), L=L, F2=F2, h=h, D=D, dptr=dptr, zm=zm, dpm=dpm, rin=rin, rout=rout,
             win=win, wout=wout, dpu=dpu, dp=dp, N=N, hist=hist)
    return o
PTS = [point(w) for w in W]
if __name__ == '__main__':
    for k in ('ts', 'r', 'rho_p', 'r_ef', 'dtb', 'dtm', 'dt', 't2', 'rho2', 'cp2', 'lam2', 'nu2', 'Pr2', 'Q', 'rho1', 'lam1', 'nu1', 'Pr1', 'lg', 'B'):
        print(k, R[k])
    for o in PTS:
        print(' '.join(f'{k}={o[k]:.4g}' for k in ('w', 'n', 'Re2', 'Re1', 'al1', 'al2', 'tc', 'kl', 'F2', 'h', 'D', 'dp', 'N')), len(o['hist']))
