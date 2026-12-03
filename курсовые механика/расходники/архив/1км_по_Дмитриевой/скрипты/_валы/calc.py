"""Расчет валов червячного редуктора (Власов, ТЗ-2 вар. 3) по Дмитриевой, гл. 12-14.

Исходные данные взяты из PREKMEX.docx (решение студента): aw = 140 мм, m = 6,3, q = 10,
z1 = 2, z2 = 36, x = -0,78, двигатель АИР112МА6 (3 кВт, 950 мин^-1).
Все величины считаются здесь; report.py и draw.py берут их отсюда.
"""
from math import pi, sqrt, sin, cos, tan, atan, radians, degrees, log, ceil

R = {}  # все результаты


def r(x, n=2):
    return round(x, n)


# ---------------- исходные данные из расчета передачи ----------------
aw, m, q, z1, z2, x = 140, 6.3, 10, 2, 36, -0.78
d1, da1, df1, dw1 = 63.0, 75.6, 47.88, 53.20
b1 = 95                       # с учетом C1 = 9,4 по табл. 9.8 (интерполяция для x = -0,78)
d2, da2, df2, dam2 = 226.8, 229.60, 201.88, 239.05
b2 = 55
gw = 13.32          # начальный угол подъема, град
n1, n2 = 950, 52.78
T1 = 32.66          # Н*м, уточненный момент на червяке (п. 8 PREKMEX)
T2 = 475.87         # Н*м, момент на колесе
Ft2 = 4196.0        # = Fa1
Ft1 = 1228.0        # = Fa2
Fr = 1527.0
Lh = 16000          # ч, ТЗ-2 вариант 3
Tmot_nom = 9550 * 3.0 / 950       # номинальный момент двигателя 3 кВт
Kp = 2.2            # Tmax/Tном для АИР112МА6 (табл. А1 Дмитриевой)
mu3 = 1 * 0.5 + 0.7**3 * 0.4 + 0.5**3 * 0.1
R.update(dict(aw=aw, m=m, q=q, z1=z1, z2=z2, x=x, d1=d1, da1=da1, df1=df1, dw1=dw1,
              b1=b1, d2=d2, da2=da2, df2=df2, dam2=dam2, b2=b2, n1=n1, n2=n2, T1=T1,
              T2=T2, Ft2=Ft2, Ft1=Ft1, Fr=Fr, Lh=Lh, Tmot=r(Tmot_nom), Kp=Kp, mu3=r(mu3, 3)))

# ---------------- муфты ----------------
K_m = 1.5  # Поляков, с. 78: k = k1*k2*k3 = 1,25*1,2*1,0 = 1,5
Tm1 = K_m * T1
Tm2 = K_m * T2
R.update(K_m=K_m, Tm1=r(Tm1), Tm1_kgs=r(Tm1 / 9.81), Tm2=r(Tm2),
         Tmax_mot=r(Kp * Tmot_nom), Tmax_mot_kgs=r(Kp * Tmot_nom / 9.81))

# ---------------- эскизная компоновка (Дмитриева, п. 12.2, червячный редуктор) ----------------
L = aw + da1 / 2 + dam2 / 2
a_gap = L ** (1 / 3) + 4
a = ceil(a_gap)               # 11 мм
R.update(L=r(L), a_calc=r(a_gap), a=a, b0=4 * a)

# быстроходный вал (вал-червяк)
tau_b, tau_t = 10, 20         # [tau]к, МПа
d_b_calc = (16e3 * T1 / (pi * tau_b)) ** (1 / 3)
d_b = 28                      # Б2/Б3: >= 0,8*dэ = 25,6 мм и в диапазоне полумуфты 20...35
l_b = 42                      # Б2, исполнение 2 (короткий конец) для d = 28
t_cyl_b = 3.5                 # Б4, d = 24...30
dp_b = 35                     # >= d + 2t = 35
r_b = 2.5                     # Б4, d = 32...38
dbp_b = 45                    # >= dп + 3r = 42,5 -> 45 (Б3)
# Подшипник 7307А (Б11) по ресурсу не проходит из-за большой осевой силы Fa1 = Ft2 (см. расчет
# подшипников), поэтому по рекомендации табл. Б5 для вала-червяка принят конический
# роликоподшипник с большим углом конуса 1027307А (Б12, α = 29°).
B7307_light = dict(name='7307А', d=35, D=80, T=23, B=21, C=18, r1=2.0, r2=1.5, Cr=68.2e3,
                   C0r=50.0e3, e=0.31, Y=1.9, Y0=1.1)
B7307 = dict(name='1027307А', d=35, D=80, T=23, B=21, C=15, r1=2.0, r2=1.5, Cr=57.2e3, C0r=39.0e3,
             e=0.83, Y=0.72, Y0=0.4)
hB = 0.5 * B7307['T'] + 0.167 * (B7307['D'] + B7307['d']) * B7307['e']
hB_r = 27
lB = 200                      # (0,8...1,0)*d2 = 181...227 мм
LBN = lB + 2 * hB_r           # между клеймеными торцами наружных колец
LBV = LBN - 2 * B7307['T']    # между внутренними торцами
lp_b = 52                     # 1,5*dп = 52,5
lm_b = l_b + (lp_b - (B7307['T'] - hB_r))
# проверка, что подшипник не врезается в колесо: внутренний торец гнезда должен быть дальше
# точки пересечения окружности R = 0,5daм2 + a с образующей гнезда (радиус D/2 от оси червяка)
Rarc = 0.5 * dam2 + a
x_min = sqrt(Rarc**2 - (aw - B7307['D'] / 2) ** 2)
R.update(d_b_calc=r(d_b_calc), d_b=d_b, l_b=l_b, t_cyl_b=t_cyl_b, dp_b=dp_b, r_b=r_b,
         dbp_b_calc=r(dp_b + 3 * r_b), dbp_b=dbp_b, hB=r(hB), hB_r=hB_r, lB=lB,
         lB_min=r(0.8 * d2), lB_max=r(d2), LBN=LBN, LBV=LBV, lp_b=lp_b, lm_b=lm_b,
         Rarc=r(Rarc), x_min=r(x_min), B7307=B7307)

# тихоходный вал
d_t_calc = (16e3 * T2 / (pi * tau_t)) ** (1 / 3)
d_t = 50
l_t = 110                     # Б2, исполнение 1 (полумуфта L = 105 мм)
t_cyl_t = 4.0                 # Б4, d = 45...50
dp_t = 60                     # >= 50 + 2*4 = 58
dk_t = 63                     # Б3
f_k = 2.0                     # Б4 (d = 60...65), фаска отверстия ступицы
r_t = 3.5                     # Б4, d = 60...65
dbp_t = 71                    # >= max(dк + 3f = 69; dп + 3r = 70,5) -> 71 (Б3)
B7212 = dict(name='7212А', d=60, D=110, T=24, B=22, C=19, r1=2.0, r2=1.5, Cr=91.3e3, C0r=70.0e3,
             e=0.40, Y=1.5, Y0=0.8)
hT = 0.5 * B7212['T'] + 0.167 * (B7212['D'] + B7212['d']) * B7212['e']
hT_r = 23
R.update(d_t_calc=r(d_t_calc), d_t=d_t, l_t=l_t, t_cyl_t=t_cyl_t, dp_t=dp_t, dk_t=dk_t,
         f_k=f_k, r_t=r_t, dbp_t1=r(dk_t + 3 * f_k), dbp_t2=r(dp_t + 3 * r_t), dbp_t=dbp_t,
         B7212=B7212, hT=r(hT), hT_r=hT_r)

# шпонка под колесом (Б14: d = 58...65 -> 18x11, t1 = 7, t2 = 4,4)
sig_cm = 150  # [σ]см, МПа
key_k = dict(b=18, h=11, t1=7.0, t2=4.4)
lp_k = 2 * T2 * 1e3 / (dk_t * (key_k['h'] - key_k['t1']) * sig_cm)
l_k_min = lp_k + key_k['b']
l_k = 56
lst2 = 63                     # (1,0...1,8)dк = 63...113, и >= l + (6...10) = 62...66
dst = 105                     # (1,6...1,8)dк = 101...113
R.update(key_k=key_k, lp_k=r(lp_k), l_k_min=r(l_k_min), l_k=l_k, lst2=lst2, dst=dst,
         lst2_lo=r(1.0 * dk_t), lst2_hi=r(1.8 * dk_t), dst_lo=r(1.6 * dk_t), dst_hi=r(1.8 * dk_t))

# расстояние между стенками/внутренними торцами подшипников тихоходного вала
LTV = B7307['D'] + 2 * a       # lст2 = 63 < D = 80 -> LТ = D + 2a
LTN = LTV + 2 * B7212['T']
lT = LTN - 2 * hT_r
lp_t = 75                      # 1,25*dп = 75
lm_t = l_t + (lp_t - (B7212['T'] - hT_r))
R.update(LTV=LTV, LTN=LTN, lT=lT, lp_t=lp_t, lm_t=lm_t)

# шпонки на концах валов
key_b = dict(b=8, h=7, t1=4.0, t2=3.3)       # d = 22...30
lp_kb = 2 * T1 * 1e3 / (d_b * (key_b['h'] - key_b['t1']) * sig_cm)
l_kb = 28                                     # полумуфта l = 35 мм
key_t = dict(b=14, h=9, t1=5.5, t2=3.8)      # d = 44...50
lp_kt = 2 * T2 * 1e3 / (d_t * (key_t['h'] - key_t['t1']) * sig_cm)
l_kt = 90                                     # полумуфта L = 105 мм


def sig_key(T, d, h, t1, l, b):
    return 2 * T * 1e3 / (d * (h - t1) * (l - b))


R.update(key_b=key_b, lp_kb=r(lp_kb), l_kb_min=r(lp_kb + key_b['b']), l_kb=l_kb,
         key_t=key_t, lp_kt=r(lp_kt), l_kt_min=r(lp_kt + key_t['b']), l_kt=l_kt,
         sk_b=r(sig_key(T1, d_b, 7, 4.0, l_kb, 8), 1),
         sk_t=r(sig_key(T2, d_t, 9, 5.5, l_kt, 14), 1),
         sk_k=r(sig_key(T2, dk_t, 11, 7.0, l_k, 18), 1))

# ---------------- консольные силы (ГОСТ Р 50891-96, Дмитриева с. 186) ----------------
Fm_b = 125 * sqrt(T1)
Fm_t = 125 * sqrt(T2)
R.update(Fm_b=r(Fm_b, 0), Fm_t=r(Fm_t, 0))

# ---------------- быстроходный вал: реакции ----------------
# Плоскость YOZ (вертикальная, через ось червяка и полюс зацепления): Fr1 и момент Fa1*dw1/2.
# Плоскость XOZ (горизонтальная): Ft1. Сила муфты Fм — отдельно (вращающаяся).
# Опора A — со стороны муфты, B — противоположная. Знак Fa1 выбран так, чтобы
# больше нагрузить опору A, к которой примыкает и консольная сила муфты (в запас).
l2 = lB / 2
Ma1 = Ft2 * dw1 / 2
YA_b = Fr / 2 + Ma1 / lB
YB_b = Fr / 2 - Ma1 / lB
XA_b = XB_b = Ft1 / 2
FmB_b = Fm_b * lm_b / lB
FmA_b = Fm_b + FmB_b
MY_left = YA_b * l2          # момент в середине червяка слева
MY_right = YB_b * l2
MX_c = XA_b * l2
Mm_c_b = FmB_b * l2
Mm_A_b = Fm_b * lm_b
R.update(Ma1=r(Ma1, 0), YA_b=r(YA_b, 1), YB_b=r(YB_b, 1), XA_b=r(XA_b, 1), XB_b=r(XB_b, 1),
         FmA_b=r(FmA_b, 1), FmB_b=r(FmB_b, 1), MY_left_b=r(MY_left, 0), MY_right_b=r(MY_right, 0),
         MX_c_b=r(MX_c, 0), Mm_c_b=r(Mm_c_b, 0), Mm_A_b=r(Mm_A_b, 0))
FrA_b = sqrt(XA_b**2 + YA_b**2) + FmA_b
FrB_b = sqrt(XB_b**2 + YB_b**2) + FmB_b
R.update(FrA_b=r(FrA_b, 0), FrB_b=r(FrB_b, 0))

# ---------------- тихоходный вал: реакции ----------------
# YOZ: Fr2 и момент Fa2*d2/2; XOZ: Ft2; Fм — отдельно. A — со стороны муфты.
l2t = lT / 2
Ma2 = Ft1 * d2 / 2
YA_t = Fr / 2 + Ma2 / lT
YB_t = Fr / 2 - Ma2 / lT
XA_t = XB_t = Ft2 / 2
FmB_t = Fm_t * lm_t / lT
FmA_t = Fm_t + FmB_t
MYt_left = YA_t * l2t
MYt_right = YB_t * l2t
MXt_c = XA_t * l2t
Mm_c_t = FmB_t * l2t
Mm_A_t = Fm_t * lm_t
R.update(Ma2=r(Ma2, 0), YA_t=r(YA_t, 1), YB_t=r(YB_t, 1), XA_t=r(XA_t, 1), XB_t=r(XB_t, 1),
         FmA_t=r(FmA_t, 1), FmB_t=r(FmB_t, 1), MY_left_t=r(MYt_left, 0), MY_right_t=r(MYt_right, 0),
         MX_c_t=r(MXt_c, 0), Mm_c_t=r(Mm_c_t, 0), Mm_A_t=r(Mm_A_t, 0))
FrA_t = sqrt(XA_t**2 + YA_t**2) + FmA_t
FrB_t = sqrt(XB_t**2 + YB_t**2) + FmB_t
R.update(FrA_t=r(FrA_t, 0), FrB_t=r(FrB_t, 0))


# ---------------- сечения и напряжения ----------------
def W_round(d):
    return 0.1 * d**3, 0.2 * d**3


# табл. 13.4 (вал со шпоночным пазом)
TAB134 = {28: (1853, 4010), 50: (10650, 22900), 62: (20900, 44300), 65: (24300, 51200)}


def W_key(d):
    if d in TAB134:
        return TAB134[d]
    if d == 63:  # интерполяция между 62 и 65
        (w1, p1), (w2, p2) = TAB134[62], TAB134[65]
        k = (63 - 62) / 3
        return w1 + k * (w2 - w1), p1 + k * (p2 - p1)
    raise KeyError(d)


def section(M, T, W, Wp):
    s = M / W
    t = T * 1e3 / Wp
    return dict(M=r(M, 0), W=r(W, 0), Wp=r(Wp, 0), s=r(s, 2), t=r(t, 2), se=r(sqrt(s**2 + 3 * t**2), 2))


# быстроходный вал
# I-I: опора A (dп = 35), изгиб только от муфты
sb1 = section(Mm_A_b, T1, *W_round(35))
# II-II: середина червяка (df1), полный момент
M2b = sqrt(MY_left**2 + MX_c**2) + Mm_c_b
Wf = pi * df1**3 / 32
sb2 = section(M2b, T1, Wf, 2 * Wf)
# III-III: конец вала d = 28 со шпоночным пазом у перехода к dп (на расстоянии l_b от торца)
M3b = Fm_b * l_b
sb3 = section(M3b, T1, *W_key(28))
R.update(sb1=sb1, sb2=sb2, sb3=sb3, M2b_nonrot=r(sqrt(MY_left**2 + MX_c**2), 0))

# тихоходный вал
st1 = section(Mm_A_t, T2, *W_round(60))
M2t = sqrt(MYt_left**2 + MXt_c**2) + Mm_c_t
st2 = section(M2t, T2, *W_key(63))
M3t = Fm_t * l_t
st3 = section(M3t, T2, *W_key(50))
R.update(st1=st1, st2=st2, st3=st3, M2t_nonrot=r(sqrt(MYt_left**2 + MXt_c**2), 0))

# ---------------- материалы (табл. 13.1) ----------------
mat_b = dict(name='сталь 20 (сердцевина после цементации)', sv=400, st=240, tt=120, s1=170, t1=100,
             psi_s=0.0, psi_t=0.0)
mat_t = dict(name='сталь 45 улучшенная (заготовка до 100 мм, 210...240 НВ)', sv=700, st=500, tt=350,
             s1=320, t1=170, psi_s=0.1, psi_t=0.0)
R.update(mat_b=mat_b, mat_t=mat_t)


def static(mat, sec, Kp=Kp):
    sTs = mat['st'] / (Kp * sec['s'])
    sTt = mat['tt'] / (Kp * sec['t'])
    sT = sTs * sTt / sqrt(sTs**2 + sTt**2)
    return dict(sTs=r(sTs), sTt=r(sTt), sT=r(sT))


R['stat_b'] = static(mat_b, sb3)
R['stat_t'] = static(mat_t, st3)
R['sTlim_b'] = 2.0   # σт/σв = 0,6 -> [s]т = 2,0 (табл. 13.5)
R['sTlim_t'] = 2.5   # σт/σв = 0,71 -> [s]т = 2,5


def fatigue(mat, sec, Ks_Kd, Kt_Kd, KFs, KFt, n, Kv=1.0):
    KsD = (Ks_Kd + 1 / KFs - 1) / Kv
    KtD = (Kt_Kd + 1 / KFt - 1) / Kv
    sa = sec['s']             # в запас: весь изгиб — симметричный цикл
    ta = tm = sec['t'] / 2    # отнулевой цикл кручения
    NS = 60 * n * Lh
    # Kд по (13.18) при m = 6 и Nд = 1e7; ограничение 0,6 <= Kд <= 1 (13.21)
    mu6 = 1 * 0.5 + 0.7**6 * 0.4 + 0.5**6 * 0.1
    NE = NS * mu6
    Kd = min(1.0, max(0.6, (NE / 1e7) ** (1 / 6)))
    s_s = mat['s1'] / (KsD * sa * Kd)   # σm = 0
    s_t = mat['t1'] / (KtD * ta * Kd + mat['psi_t'] * tm)
    s = s_s * s_t / sqrt(s_s**2 + s_t**2)
    return dict(KsD=r(KsD), KtD=r(KtD), sa=r(sa), ta=r(ta), NS=NS, mu6=r(mu6, 3), NE=NE,
                Kd_calc=r((NE / 1e7) ** (1 / 6)), Kd=Kd, s_s=r(s_s), s_t=r(s_t), s=r(s))


# Быстроходный вал, сечение III-III (d = 28): шпоночный паз концевой фрезой, σв = 400 -> табл. 13.10
# при σв = 500 (ближайшая строка, в запас): Kσ = 1,8, Kτ = 1,4; Kdσ = 0,885 (углерод., d = 28),
# Kdτ = 0,782 (табл. 13.6, интерполяция 20...30 мм). Ступенчатый переход 28 -> 35: t = 3,5, r = 1,6:
# t/r = 2,2, r/d = 0,057 -> Kσ = 1,75, Kτ = 1,6 (табл. 13.9, σв = 500) — меньше, чем у паза по Kσ.
Kd_s28 = 0.92 + (0.88 - 0.92) * (28 - 20) / 10
Kd_t28 = 0.83 + (0.77 - 0.83) * (28 - 20) / 10
R['Kd_s28'], R['Kd_t28'] = r(Kd_s28, 3), r(Kd_t28, 3)
R['fat_b'] = fatigue(mat_b, sb3, 1.8 / Kd_s28, 1.4 / Kd_t28, 0.89, 0.94, n1)
R['fat_b_in'] = dict(Ks=1.8, Kt=1.4, Ks_Kd=r(1.8 / Kd_s28), Kt_Kd=r(1.4 / Kd_t28), KFs=0.89, KFt=0.94)
# Тихоходный вал, сечение III-III (d = 50): паз концевой фрезой, σв = 700: Kσ = 2,0, Kτ = 1,7;
# Kdσ = 0,81, Kdτ = 0,70 (d = 50).
R['fat_t'] = fatigue(mat_t, st3, 2.0 / 0.81, 1.7 / 0.70, 0.89, 0.94, n2)
R['fat_t_in'] = dict(Ks=2.0, Kt=1.7, Ks_Kd=r(2.0 / 0.81), Kt_Kd=r(1.7 / 0.70), KFs=0.89, KFt=0.94)
# Тихоходный вал, сечение I-I (dп = 60, посадка подшипника с натягом): табл. 13.12, σв = 700,
# d = 60: Kσ/Kdσ = 3,85, Kτ/Kdτ = 2,3; шлифование Ra 1,25 -> KFσ = 0,91, KFτ = 0,95
R['fat_t1'] = fatigue(mat_t, st1, 3.85, 2.3, 0.91, 0.95, n2)
R['fat_t1_in'] = dict(Ks_Kd=3.85, Kt_Kd=2.3, KFs=0.91, KFt=0.95)
R['slim'] = 2.0

# ---------------- жесткость червяка ----------------
E = 2.1e5
J = pi * df1**4 / 64 * (0.375 + 0.625 * da1 / df1)
Fsum = sqrt(Ft1**2 + Fr**2)
f = lB**3 * Fsum / (48 * E * J)
R.update(J=r(J, 0), Fsum=r(Fsum, 0), f=r(f, 4), f_lim=r(0.01 * m, 3))

# ---------------- подшипники ----------------
kH = mu3 ** (1 / 3)
kB, kT, a1, a23 = 1.3, 1.0, 1.0, 0.6
p = 10 / 3
R.update(kH=r(kH, 3), kB=kB, kT_b=kT, a1=a1, a23=a23)


def bearings(FrA_max, FrB_max, FA_max, brg, n, A_takes_FA=True):
    e, Y = brg['e'], brg['Y']
    FrA, FrB, FA = kH * FrA_max, kH * FrB_max, kH * FA_max
    FeA, FeB = 0.83 * e * FrA, 0.83 * e * FrB
    if A_takes_FA:
        sA = FeB + FA - FeA
        if sA > 0:
            FaA, FaB = FA + FeB, FeB
        else:
            FaA, FaB = FeA, FeA - FA
    out = dict(FrA=FrA, FrB=FrB, FA=FA, FeA=FeA, FeB=FeB, sumA=sA, FaA=FaA, FaB=FaB)
    P = {}
    for k, Fr_, Fa_ in (('A', FrA, FaA), ('B', FrB, FaB)):
        ratio = Fa_ / Fr_
        if ratio > e:
            X_, Y_ = 0.4, Y
        else:
            X_, Y_ = 1.0, 0.0
        P[k] = (X_ * Fr_ + Y_ * Fa_) * kB * kT
        out['ratio' + k], out['X' + k], out['Y' + k], out['P' + k] = ratio, X_, Y_, P[k]
    k = 'A' if P['A'] >= P['B'] else 'B'
    Pmax = P[k]
    Ctr = Pmax * (60 * n * Lh / 1e6 / (a1 * a23)) ** (1 / p)
    L10 = a1 * a23 * (brg['Cr'] / Pmax) ** p * 1e6 / (60 * n)
    # максимальная нагрузка (без kH) на более нагруженную опору
    Frm = FrA_max if k == 'A' else FrB_max
    Fam = (out['Fa' + k] / kH)
    Pm = (out['X' + k] * Frm + out['Y' + k] * Fam) * kB * kT
    out.update(more=k, Pmax=Pmax, Ctr=Ctr, L10=L10, Prmax=Pm, halfC=0.5 * brg['Cr'])
    return {kk: (r(v, 3) if isinstance(v, float) else v) for kk, v in out.items()}


R['brg_b'] = bearings(FrA_b, FrB_b, Ft2, B7307, n1)
R['brg_b_light'] = bearings(FrA_b, FrB_b, Ft2, B7307_light, n1)
R['brg_t'] = bearings(FrA_t, FrB_t, Ft1, B7212, n2)

# ---------------- червячное колесо (табл. 12.2, рис. 12.6, а) ----------------
S = round(2.5 * m)                 # толщина обода венца
D0 = round(df2 - 2 * S)            # диаметр посадки венца на центр
hb = round(0.15 * b2)              # толщина буртика
tb = round(0.8 * hb)               # высота буртика
S0 = 20                            # (1,2...1,3)S = 19,2...20,8
C = 14                             # (0,2...0,3)b2 = 11...16,5
fw = round(0.5 * m)                # фаска
db = m + 2                         # диаметр винта
z_scr = 4 * T2 * 1e3 / (8 * 24 * D0 * 0.3 * 270)
R.update(S=S, D0=D0, hb=hb, tb=tb, S0=S0, C=C, fw=fw, db=r(db, 1), z_scr=r(z_scr, 2),
         sig_scr=r(0.3 * 270, 0), S0_lo=r(1.2 * S, 1), S0_hi=r(1.3 * S, 1), C_lo=r(0.2 * b2, 1),
         C_hi=r(0.3 * b2, 1))

if __name__ == '__main__':
    import json
    print(json.dumps(R, ensure_ascii=False, indent=1, default=str))
