"""2км: продолжение расчёта Власова (PREKMEX.docx) по схеме работы Коробова Д.Ф. (ТФ-02-24).

Передача и всё, что уже есть в PREKMEX, не меняется. Здесь: муфты, диаметры и длины участков валов,
манжеты, подшипники, шпонка, реакции опор, проверка тихоходного вала, проверка подшипников.
Справочные данные — Дунаев П.Ф., Леликов О.П. (13-е изд.), муфты — Поляков (табл. III.18) и Ряховский
(табл. 8.5), характеристики сталей и коэффициенты концентрации — Дмитриева Л.А. (табл. 13.1, 13.6–13.9).
Все величины считаются здесь; report.py и drawing.py берут их из R (записка) и G (геометрия, мм).
"""
from math import sqrt, tan, radians

R = {}
G = {}

# ---------------------------------------------------------------- исходные (PREKMEX, не меняются)
T_mot, T_w_tab, T3, T4 = 29.75, 29.45, 475.87, 466.82   # Н·м, таблица кинематического расчёта
T1 = 32.66                      # момент на червяке после уточнения КПД (п. 8 PREKMEX)
n1, n3 = 950.0, 52.78
aw, m, q, z1, z2 = 140, 6.3, 10, 2, 36
d1, da1, df1, dw1, b1 = 63.0, 75.6, 47.88, 53.20, 90
d2, da2, df2, dam2, b2 = 226.8, 229.6, 201.88, 239.05, 55
Ft2 = Fx1 = 4196.0
Ft1 = Fx2 = 1228.0
Fr = 1527.0
Lh = 16000
Kp = 2.5                        # Tmax/Tном, как в п. 10 PREKMEX
mu3 = 1 ** 3 * 0.5 + 0.7 ** 3 * 0.4 + 0.5 ** 3 * 0.1     # блок нагружения ТЗ: 0,5 / 0,4 / 0,1
mu9 = 1 ** 9 * 0.5 + 0.7 ** 9 * 0.4 + 0.5 ** 9 * 0.1
kH = mu3 ** (1 / 3)
R.update(T_mot=T_mot, T_w_tab=T_w_tab, T1=T1, T3=T3, T4=T4, n1=n1, n3=n3, Ft2=Ft2, Ft1=Ft1, Fr=Fr,
         Lh=Lh, Kp=Kp, mu3=mu3, mu9=mu9, kH=kH, dw1=dw1, d2=d2, da1=da1, dam2=dam2, b1=b1, b2=b2)

# ---------------------------------------------------------------- муфты
K_cpl = 1.2
Tm_slow = K_cpl * T3
# быстроходная: «Гурифлекс» (Поляков, табл. III.18), строка Mном = 5 кгс·м — выбрана в PREKMEX
cpl_fast = dict(Mnom=5.0, Mmax=10, n=6000, D=90, D1=52, d='20—35', L=100, l=35, l1=26.5)
# тихоходная: комбинированная (Ряховский, рис. 8.6, табл. 8.5), строка T = 75—750 Н·м
cpl_slow = dict(T='75—750', n=2120, d='30—55', d1='26—75', D=125, F=25, G=75, H=100, K=180, L=105,
                M=46.5, P=154.5)
R.update(K_cpl=K_cpl, Tm_slow=Tm_slow, cpl_fast=cpl_fast, cpl_slow=cpl_slow)

# ---------------------------------------------------------------- диаметры (Дунаев, рис. 3.1: t, r, f)
f_tab = {32: 1.2, 40: 1.2, 45: 1.6, 53: 2.0}     # размер фаски f по диаметру
# тихоходный вал
t_d1 = 40
t_d2c = t_d1 + 3 * 1.2
t_d2 = 45                       # ГОСТ 6636-69, манжета 45×65×10
t_d3 = 50                       # > d2, кратен 5 — подшипник 36210
t_d4 = 53                       # ближайшее большее из ряда Ra40
t_d5c = t_d4 + 3 * 2.0
t_d5 = 60
t_d6c = t_d3 + 3 * 1.6
t_d6 = 55
t_d7 = t_d3
# быстроходный вал (вал-червяк)
b_d1 = 32                       # равен валу двигателя, полумуфта «Гурифлекс» d = 20…35
b_d2c = b_d1 + 3 * 1.2
b_d2 = 36                       # манжета 36×58×10
b_d3 = 40                       # подшипник 1027308А
b_d4c = b_d3 + 3 * 1.2
b_d4 = 45
b_d5 = da1
b_d6 = b_d4
b_d7 = b_d3
R.update(t_d=[t_d1, t_d2, t_d3, t_d4, t_d5, t_d6, t_d7], t_d2c=t_d2c, t_d5c=t_d5c, t_d6c=t_d6c,
         b_d=[b_d1, b_d2, b_d3, b_d4, b_d5, b_d6, b_d7], b_d2c=b_d2c, b_d4c=b_d4c)

# ---------------------------------------------------------------- манжеты (табл. 24.26), подшипники
seal_slow = dict(d=45, D=65, h=10)
seal_fast = dict(d=36, D=58, h=10)
brg_slow = dict(name='36210', d=50, D=90, B=20, r=1.1, Dw=12.7, Cr=43.2e3, C0r=27.0e3, alpha=12)
brg_fast = dict(name='1027308А', d=40, D=90, T=25.5, B=23, c=17, r1=2.0, r2=1.5, Cr=69.3e3, C0r=54.0e3,
                e=0.83, Y=0.72, Y0=0.4)
# Червяк: α = 29° > 18° — «враспор» нельзя (Дунаев, п. 7.7). Схема 1б (рис. 7.44, б): фиксирующая опора A
# (у выходного конца, Дунаев с. 34) — два 1027308А в стакане (рис. 7.46), плавающая B — радиальный 308.
brg_float = dict(name='308', d=40, D=90, B=23, r=2.5, Dw=15.081, Cr=41.0e3, C0r=22.4e3)   # табл. 24.10
# стакан (Дунаев, п. 8.1, рис. 8.1, а): СЧ15, D = 90 → δ = 7…9, винты d = 8, z = 4
stk = dict(D=90, delta=8, d=8, z=4)
stk['Da'] = stk['D'] + 2 * stk['delta']                 # 106
stk['delta2'] = 10                                       # δ₂ ≈ 1,2δ = 9,6
stk['delta1'] = 10                                       # бурт δ₁ ≈ δ₂
stk['C'] = 8                                             # C ≈ d
stk['h'] = 9                                             # h = (1…1,2)d
stk['Dscr'] = stk['Da'] + 2 * stk['C']                   # 122 — окружность винтов
stk['Df_c'] = stk['Da'] + 4.2 * stk['d']                 # 139,6
stk['Df'] = 140
stk['d_burt'] = 79                                       # отверстие бурта: da1 + 2·(1…2) (рис. 7.46)
stk['groove_out'] = dict(b=8, h=0.5)                     # табл. 7.10, d св. 100
stk['groove_in'] = dict(b=5, h=0.5)                      # табл. 7.10, d св. 50 до 100
nut = dict(name='М39×1,5', D=60, D1=48, H=10, b=8, h=3)  # ГОСТ 11871-88, табл. 24.22
lockw = dict(name='Н.39', d1=39.5, D=62, D1=48, l=36, b=5.8, h=5, s=1.6)   # ГОСТ 11872-89, табл. 24.23
ring = dict(d=40, d1=37.5, b=1.9, s=1.7, F=39e3)         # кольцо 40 ГОСТ 13942-86, табл. 24.20
shim_s = 1.5                                             # набор прокладок под фланцем крышки
R.update(seal_slow=seal_slow, seal_fast=seal_fast, brg_slow=brg_slow, brg_fast=brg_fast, brg_float=brg_float,
         stk=stk, nut=nut, lockw=lockw, ring=ring, shim_s=shim_s)

# ---------------------------------------------------------------- зазор (Дунаев, п. 3.2, как у Коробова)
Lg = aw + da1 / 2 + dam2 / 2
a_gap = Lg ** (1 / 3) + 4
a_gap_r = 10
R.update(Lg=Lg, a_gap=a_gap, a_gap_r=a_gap_r)

# ---------------------------------------------------------------- длины участков
# крышки подшипников (Дунаев, п. 8.2): D = 90 (63…95) → δ = 6, винты d = 8, z = 4; δ₁ = 1,2δ; δ₂ = (0,9…1)δ;
# Dф = D + (4…4,4)d; C ≈ d
cap = dict(D=90, delta=6, d=8, z=4, delta1=7, delta2=6, C=8)
cap['D0'] = cap['D'] + 2 * cap['C']           # 106 — окружность винтов
cap['Df_c'] = cap['D'] + 4.2 * cap['d']       # 123,6
cap['Df'] = 124
s_pr = 1.5                                    # набор прокладок под фланцем крышки (вал колеса, «враспор»)
# участок II тихоходного вала: K + B + δ + s + h + n, винт М8 с пружинной шайбой
bolt = dict(d=8, S1=12, k1=5.5)               # ГОСТ 7796-70
washer = dict(d=8.2, s=2.0)                   # ГОСТ 6402-70
l_b = washer['s'] + bolt['k1']             # выступающая часть винта с шайбой, B = 7,5
K_, delta_, h_, n_ = 5.5, 6, 10, 6
l2 = K_ + l_b + delta_ + s_pr + h_ + n_     # 36,5
# тихоходный
t_l1 = cpl_slow['M']
t_l3 = brg_slow['B'] + a_gap_r
key = dict(b=16, h=10, t1=6.0, t2=4.3)       # табл. 24.29 для d = 50…58
sig_cm = 100.0
l_work = 2 * T3 * 1000 / (t_d4 * (key['h'] - key['t1']) * sig_cm)
l_work_r = 45
l_key_c = l_work_r + key['b']
l_key = 63                                   # ближайшая стандартная длина
l_hub_c = l_key + 5
l_hub = 70
t_l4 = l_hub
t_l5, t_l6, t_l7 = 5, 5, brg_slow['B']
t_l = [t_l1, l2, t_l3, t_l4, t_l5, t_l6, t_l7]
d_hub = 82                                   # наружный диаметр ступицы ≈ 1,55·d4
# быстроходный — от середины червяка (u) наружу; стенка корпуса у бобышки u = lk − 6 = 92,5
b_l1 = cpl_fast['l1']
lB = 0.82 * d2                                # Дмитриева: lБ = (0,8…1,0)·d2 (для схемы «враспор»)
b_fast = 93
a_r_fast = 0.5 * (brg_fast['T'] + (brg_fast['d'] + brg_fast['D']) * brg_fast['e'] / 3)
lk_c = b_fast + (a_r_fast - brg_fast['T'])
lk = 98.5                                     # середина червяка — торец подшипника (стенка + 6)
u_wall = lk - 6                               # 92,5 — внутренняя стенка корпуса (бобышка)
# фиксирующая опора A (слева, со стороны муфты)
uA1 = u_wall + stk['delta1']                  # 102,5 — торец наружного кольца на бурте стакана
uA2 = uA1 + 2 * brg_fast['T']                 # 153,5 — наружный торец второго подшипника
uA = uA1 + brg_fast['T']                      # 128 — середина комплекта = точка реакции A
uA_sh = uA1 + brg_fast['T'] - brg_fast['B']   # 105 — заплечик (торец внутр. кольца)
uA_nut0 = uA2 - (brg_fast['T'] - brg_fast['B'])   # 151 — торец внутр. кольца наружного подшипника
l_thr = 13                                    # резьба М39×1,5: шайба 1,6 + гайка 10 + сбег
uA_thr = uA_nut0 + l_thr                      # 164
uH_A = 150                                    # привалочная плоскость корпуса под фланец стакана
uS = uH_A + stk['delta2']                     # 160 — наружный торец фланца стакана
uC = uS + shim_s                              # 161,5 — фланец крышки
cap_A = dict(spig=uA2, plate=uA_thr - 0.5, seal0=166, seal1=176, hub_D=70, spig_d=66)
uK = cap_A['seal1'] + 6                       # 182 — торец полумуфты
b_l2 = uK - uA_thr                            # 18
b_l3 = uA_thr - uA_sh                         # 59 = 46 (2 подшипника) + 13 (резьба)
b_l4 = uA_sh - b1 / 2                         # 60
b_l5 = b1
# плавающая опора B (справа): 308 у маслоотражателя, кольцо 40 ГОСТ 13942-86, зазор до крышки
uB1 = lk                                      # 98,5
uB = uB1 + brg_float['B'] / 2                 # 110 — точка реакции B
b_l6 = lk - b1 / 2                            # 53,5
b_l7 = brg_float['B'] + ring['b'] + 2.6       # 27,5 (подшипник + канавка + 2,6 до торца)
b_gap = 2.5                                   # зазор торец наружного кольца — крышка (≈ 0,01·l)
b_l = [b_l1, b_l2, b_l3, b_l4, b_l5, b_l6, b_l7]
R.update(cap=cap, s_pr=s_pr, bolt=bolt, washer=washer, l_b=l_b, K_=K_, delta_=delta_, h_=h_, n_=n_, l2=l2, t_l=t_l, b_l=b_l,
         key=key, sig_cm=sig_cm, l_work=l_work, l_work_r=l_work_r, l_key_c=l_key_c, l_key=l_key,
         l_hub_c=l_hub_c, l_hub=l_hub, d_hub=d_hub, a_r_fast=a_r_fast, lB=lB, b_fast=b_fast, lk_c=lk_c,
         lk=lk, u_wall=u_wall, uA1=uA1, uA2=uA2, uA=uA, uA_sh=uA_sh, uA_nut0=uA_nut0, l_thr=l_thr, uA_thr=uA_thr,
         uH_A=uH_A, uS=uS, uC=uC, cap_A=cap_A, uK=uK, uB1=uB1, uB=uB, b_gap=b_gap)

# ---------------------------------------------------------------- расчётные плечи
a_r_slow = 0.5 * (brg_slow['B'] + 0.5 * (brg_slow['d'] + brg_slow['D']) * tan(radians(brg_slow['alpha'])))
a_slow_c = t_l1 / 2 + l2 + a_r_slow
span_slow = (t_l3 - brg_slow['B']) + t_l4 + t_l5 + t_l6 + 2 * (brg_slow['B'] - a_r_slow)
a_slow, b_slow = 77, 48
c_slow = 23                                   # от Fк до сечения III–III (≈ l1/2)
a_fast_c = b_l1 / 2 + b_l2 + b_l3 + b_l4 + b1 / 2 - uA   # от середины полумуфты до середины комплекта A
a_fast = 67
lA_f, lB_f = uA, uB                           # пролёты: A — середина червяка 128, середина червяка — B 110
R.update(a_r_slow=a_r_slow, a_slow_c=a_slow_c, span_slow=span_slow, a_slow=a_slow, b_slow=b_slow,
         c_slow=c_slow, a_fast_c=a_fast_c, a_fast=a_fast, lA_f=lA_f, lB_f=lB_f, L_f=lA_f + lB_f)

# ---------------------------------------------------------------- тихоходный вал: реакции
Fk3 = 125 * T3 ** (1 / 3)
a, b = a_slow, b_slow
XB = (Fk3 * a - Fr * b + Fx2 * d2 / 2) / (2 * b)
XA = (Fk3 * (a + 2 * b) + Fr * b + Fx2 * d2 / 2) / (2 * b)
chkX = XA - Fr - XB - Fk3
MX1 = -XB * b
MX2 = -Fk3 * a
MX3 = -Fk3 * (a + b) + XA * b
YA = YB = Ft2 * b / (2 * b)
MY = YA * b
FrA3 = sqrt(XA ** 2 + YA ** 2)
FrB3 = sqrt(XB ** 2 + YB ** 2)
R.update(Fk3=Fk3, XA3=XA, XB3=XB, chkX3=chkX, MX1=MX1, MX2=MX2, MX3=MX3, YA3=YA, YB3=YB, MY3=MY,
         FrA3=FrA3, FrB3=FrB3)

# ---------------------------------------------------------------- статическая прочность (Дмитриева, табл. 13.1)
st5 = dict(name='Ст5', sb=520, st=280, tt=150, s1=220, t1=130)
st45 = dict(name='сталь 45', sb=700, st=500, tt=350, s1=320, t1=170, psi_s=0.1, psi_t=0.0)
secs = []
for name, Mx, My, d in (('I–I', MX2, 0.0, t_d3), ('II–II', MX1, MY, t_d4), ('III–III', -Fk3 * c_slow, 0.0, t_d1)):
    Mu = sqrt(Mx ** 2 + My ** 2)
    W = 0.1 * d ** 3
    Wp = 0.2 * d ** 3
    su = Mu / W
    tk = T3 * 1000 / Wp
    se = sqrt(su ** 2 + 3 * tk ** 2)
    secs.append(dict(name=name, Mx=Mx, My=My, d=d, Mu=Mu, W=W, Wp=Wp, su=su, tk=tk, se=se))
crit = max(secs, key=lambda s: s['se'])
assert crit['name'] == 'III–III'
static = []
for mat, s_allow in ((st5, 2.0), (st45, 2.5)):
    sts = mat['st'] / (Kp * crit['su'])
    stt = mat['tt'] / (Kp * crit['tk'])
    sT = sts * stt / sqrt(sts ** 2 + stt ** 2)
    static.append(dict(mat=mat, sts=sts, stt=stt, sT=sT, ratio=mat['st'] / mat['sb'], allow=s_allow,
                       ok=sT >= s_allow))
assert not static[0]['ok'] and static[1]['ok']
R.update(st5=st5, st45=st45, secs=secs, static=static)

# ---------------------------------------------------------------- усталость, сечение III–III
s = crit
sa, sm = s['su'], 0.0
ta = tm = s['tk'] / 2
NS = 60 * n3 * Lh
NE = NS * mu9
Kd_c = (NE / 1e7) ** (1 / 9)
Kd = min(max(Kd_c, 0.6), 1.0)
saE, taE = sa * Kd, ta * Kd
t_step = (t_d2 - t_d1) / 2
r_fil = 1.0
Ks, Kt = 2.01, 1.66            # табл. 13.9, σв = 700: интерполяция t/r = 2,5 между 2 и 3, r/d = 0,025
Kds, Kdt = 0.85, 0.73          # табл. 13.6, d = 40
KFs, KFt = 0.89, 0.94          # табл. 13.7, обтачивание чистовое Ra 1,6…3,2
Kv = 1.0
KsD = (Ks / Kds + 1 / KFs - 1) / Kv
KtD = (Kt / Kdt + 1 / KFt - 1) / Kv
ss = st45['s1'] / (KsD * saE + st45['psi_s'] * sm)
stau = st45['t1'] / (KtD * taE + st45['psi_t'] * tm)
s_f = ss * stau / sqrt(ss ** 2 + stau ** 2)
assert s_f >= 2
R.update(fat=dict(sa=sa, sm=sm, ta=ta, tm=tm, NS=NS, NE=NE, Kd_c=Kd_c, Kd=Kd, saE=saE, taE=taE,
                  t=t_step, r=r_fil, Ks=Ks, Kt=Kt, Kds=Kds, Kdt=Kdt, KFs=KFs, KFt=KFt, Kv=Kv, KsD=KsD,
                  KtD=KtD, ss=ss, stau=stau, s=s_f))

# ---------------------------------------------------------------- быстроходный вал: реакции
Fk2 = 125 * T1 ** (1 / 3)
a, l1_, l2_ = a_fast, lA_f, lB_f
L_ = l1_ + l2_
XBf = (Fk2 * a - Fr * l1_ + Fx1 * dw1 / 2) / L_
XAf = (Fk2 * (a + L_) + Fr * l2_ + Fx1 * dw1 / 2) / L_
chkXf = XAf - Fr - XBf - Fk2
YAf = Ft1 * l2_ / L_
YBf = Ft1 * l1_ / L_
FrA1 = sqrt(XAf ** 2 + YAf ** 2)
FrB1 = sqrt(XBf ** 2 + YBf ** 2)
R.update(Fk2=Fk2, XA1=XAf, XB1=XBf, chkX1=chkXf, YA1=YAf, YB1=YBf, FrA1=FrA1, FrB1=FrB1,
         MX1f=-XBf * l2_, MX2f=-Fk2 * a, MX3f=-Fk2 * (a + l1_) + XAf * l1_, MYf=YAf * l1_)

# ---------------------------------------------------------------- подшипники
kB, kT, a1, a23 = 1.5, 1.0, 0.44, 0.7


def life(Cr, P, n, p):
    return a1 * a23 * (Cr / P) ** p * 1e6 / (60 * n)


def crtr(P, n, p):
    return P * (60 * n * Lh / (1e6 * a1 * a23)) ** (1 / p)


# тихоходный, 36210 «враспор»
FrA, FrB, Fx = kH * FrA3, kH * FrB3, kH * Fx2
eA = 0.57 * (FrA / brg_slow['C0r']) ** 0.22
eB = 0.57 * (FrB / brg_slow['C0r']) ** 0.22
FeA, FeB = eA * FrA, eB * FrB
SA = FeB + Fx - FeA
assert SA > 0
FaA, FaB = Fx + FeB, FeB
SB = FeA - Fx - FeB


def XY_ball(Fa, Fr_, e):
    return (0.45, 1.45) if Fa / Fr_ > e else (1.0, 0.0)


XA_, YA_ = XY_ball(FaA, FrA, eA)
XB_, YB_ = XY_ball(FaB, FrB, eB)
PA = (XA_ * FrA + YA_ * FaA) * kB * kT
PB = (XB_ * FrB + YB_ * FaB) * kB * kT
P = max(PA, PB)
Ctr = crtr(P, n3, 3)
Lh_ = life(brg_slow['Cr'], P, n3, 3)
assert Ctr < brg_slow['Cr'] and Lh / 2 < Lh_ < 2 * Lh and P <= 0.5 * brg_slow['Cr']
R.update(bs=dict(FrA=FrA, FrB=FrB, Fx=Fx, eA=eA, eB=eB, FeA=FeA, FeB=FeB, SA=SA, SB=SB, FaA=FaA, FaB=FaB,
                 XA=XA_, YA=YA_, XB=XB_, YB=YB_, PA=PA, PB=PB, P=P, Ctr=Ctr, L=Lh_))

# быстроходный: фиксирующая опора A — комплект 2×1027308А (как один двухрядный, Дунаев п. 7.1),
# воспринимает FrA и всю осевую Fx; плавающая B — 308, только FrB
e = brg_fast['e']
FrA, FrB, Fx = kH * FrA1, kH * FrB1, kH * Fx1
Cs = 2 ** (7 / 9) * brg_fast['Cr']
C0s = 2 * brg_fast['C0r']
ctg = 1.5 / e                                 # e = 1,5·tgα
if Fx / FrA > e:
    XA_, YA_ = 0.67, 0.67 * ctg
else:
    XA_, YA_ = 1.0, 0.45 * ctg
PA = (XA_ * FrA + YA_ * Fx) * kB * kT
CtrA = crtr(PA, n1, 10 / 3)
LA = life(Cs, PA, n1, 10 / 3)
assert CtrA < Cs and LA > Lh and PA <= 0.5 * Cs
PB = FrB * kB * kT
CtrB = crtr(PB, n1, 3)
LB = life(brg_float['Cr'], PB, n1, 3)
assert CtrB < brg_float['Cr'] and LB > Lh
R.update(bf=dict(FrA=FrA, FrB=FrB, Fx=Fx, Cs=Cs, C0s=C0s, ctg=ctg, XA=XA_, YA=YA_, PA=PA, CtrA=CtrA, LA=LA,
                 PB=PB, CtrB=CtrB, LB=LB, P=PA, L=LA),
         kB=kB, kT=kT, a1=a1, a23=a23)

# ---------------------------------------------------------------- геометрия для чертежа
G.update(aw=aw, da1=da1, d1=d1, df1=df1, b1=b1, d2=d2, da2=da2, dam2=dam2, b2=b2,
         t_d=R['t_d'], t_l=t_l, b_d=R['b_d'], b_l=b_l, brg_slow=brg_slow, brg_fast=brg_fast,
         seal_slow=seal_slow, seal_fast=seal_fast, a=a_gap_r, l_hub=l_hub, d_hub=d_hub, key=key,
         l_key=l_key, bolt=bolt, cap=cap, s_pr=s_pr, brg_float=brg_float, stk=stk, nut=nut, lockw=lockw, ring=ring, shim_s=shim_s,
         l_thr=l_thr)

if __name__ == '__main__':
    def p(k, v):
        print(f'{k:>10} = {v:.2f}' if isinstance(v, float) else f'{k:>10} = {v}')
    for k in ('mu3', 'mu9', 'kH', 'Tm_slow', 'a_gap', 'l2', 'l_work', 'a_r_fast', 'lB', 'lk_c',
              'a_r_slow', 'a_slow_c', 'span_slow', 'a_fast_c', 'uA', 'uB', 'uK', 'Fk3', 'XA3', 'XB3', 'chkX3', 'MX1', 'MX2',
              'MX3', 'MY3', 'FrA3', 'FrB3', 'Fk2', 'XA1', 'XB1', 'chkX1', 'FrA1', 'FrB1'):
        p(k, R[k])
    for s_ in secs:
        print(s_['name'], {k: round(v, 2) for k, v in s_.items() if isinstance(v, float)})
    for s_ in static:
        print(s_['mat']['name'], round(s_['sts'], 2), round(s_['stt'], 2), round(s_['sT'], 2), s_['ok'])
    print('fat', {k: round(v, 3) for k, v in R['fat'].items()})
    print('bs', {k: round(v, 2) for k, v in R['bs'].items()})
    print('bf', {k: round(v, 2) for k, v in R['bf'].items()})
    print('b_l', b_l)
