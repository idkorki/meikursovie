"""Конструирование валов и эскизная компоновка червячного редуктора по Дунаеву П.Ф., Леликову О.П.
«Конструирование узлов и деталей машин» (13-е изд.), проверочные расчеты валов — по Дмитриевой Л.А.

Исходные данные передачи — из PREKMEX.docx (решение студента, ТЗ-2 вар. 3): aw = 140, m = 6,3, q = 10,
z1 = 2, z2 = 36, x = -0,78, двигатель АИР112МА6 (3 кВт, 950 мин^-1, вал 32 мм).
Диаметры ступеней валов — по эскизам студента (быстроходный d1 = 32, d2 = 36; тихоходный 40/44/45/48/53/50/45).
Все величины считаются здесь; draw.py, layout.py и report.py берут их отсюда (словари R и G).
"""
from math import pi, sqrt, atan, tan, degrees, radians, ceil

R = {}   # все результаты для записки
G = {}   # геометрия для чертежей (мм)


def r(x, n=2):
    return round(x, n)


# =====================================================================
# 0. Исходные данные
# =====================================================================
aw, m, q, z1, z2, xs = 140, 6.3, 10, 2, 36, -0.78
d1, da1, df1, dw1, b1 = 63.0, 75.6, 47.88, 53.20, 95
d2, da2, df2, dam2, b2 = 226.8, 229.6, 201.88, 239.05, 55
n1, n2 = 950, 52.78
T1, T2 = 32.66, 475.87
Ft2 = Fa1 = 4196.0
Ft1 = Fa2 = 1228.0
Fr = 1527.0
Lh = 16000
Kp = 2.2
d_mot = 32                      # вал АИР112МА6
mu3 = 1 * 0.5 + 0.7**3 * 0.4 + 0.5**3 * 0.1
kH = mu3 ** (1 / 3)
R.update(aw=aw, m=m, q=q, z1=z1, z2=z2, xs=xs, d1=d1, da1=da1, df1=df1, dw1=dw1, b1=b1, d2=d2,
         da2=da2, df2=df2, dam2=dam2, b2=b2, n1=n1, n2=n2, T1=T1, T2=T2, Ft1=Ft1, Ft2=Ft2, Fa1=Fa1,
         Fa2=Fa2, Fr=Fr, Lh=Lh, Kp=Kp, d_mot=d_mot, mu3=r(mu3, 3), kH=r(kH, 3))

# =====================================================================
# 1. Диаметры валов (Дунаев, п. 3.1; табл. к рис. 3.1 — t, r, f)
# =====================================================================
cbT1, cbT2 = T1 ** (1 / 3), T2 ** (1 / 3)
# быстроходный вал-червяк
db_lo, db_hi = 7 * cbT1, 8 * cbT1
dm_lo, dm_hi = 0.8 * d_mot, 1.2 * d_mot
d_b1 = 32                       # конец вала, принят равным валу двигателя (эскиз студента)
f_b = 1.2                       # фаска ступицы для d = 32...38
d_b2_calc = d_b1 + 3 * f_b
d_b2 = 36                       # под манжету 36x58x10 (табл. 24.26)
t_b = 3.5                       # tцил для d = 32...38
d_b3_calc = d_b1 + 2 * t_b
d_b3 = 40                       # под подшипник
r_308 = 2.5                     # фаска 308 (табл. 24.10)
d_b4_calc = d_b3 + 3 * r_308
d_b4 = 48                       # заплечик (Ra40), ~ df1 = 47,88 — свободный выход фрезы
R.update(cbT1=r(cbT1, 3), db_lo=r(db_lo, 1), db_hi=r(db_hi, 1), dm_lo=r(dm_lo, 1), dm_hi=r(dm_hi, 1),
         d_b1=d_b1, f_b=f_b, d_b2_calc=r(d_b2_calc, 1), d_b2=d_b2, t_b=t_b, d_b3_calc=d_b3_calc,
         d_b3=d_b3, r_308=r_308, d_b4_calc=r(d_b4_calc, 1), d_b4=d_b4)

# тихоходный вал
dt_lo, dt_hi = 5 * cbT2, 6 * cbT2
d_t1 = 40                       # конец вала (муфта, строка d 25...40 / d1 17...58 табл. 8.5)
d_t2 = 44                       # под манжету 44x65x10 (табл. 24.26)
d_t3 = 45                       # под подшипник 7209А
t_t = 3.5                       # tцил для d = 40...44
d_t3_dun = d_t1 + 2 * t_t       # формула Дунаева (для сравнения)
d_t4 = 48                       # под ступицу колеса
f_t = 1.6                       # фаска ступицы для d = 45...50
d_t5_calc = d_t4 + 3 * f_t
d_t5 = 53                       # буртик под ступицу
r_7209 = 1.5                    # r1 подшипника 7209А (табл. 24.16)
d_t6_calc = d_t3 + 3 * r_7209
d_t6 = 50                       # заплечик подшипника
R.update(cbT2=r(cbT2, 3), dt_lo=r(dt_lo, 1), dt_hi=r(dt_hi, 1), d_t1=d_t1, d_t2=d_t2, d_t3=d_t3,
         t_t=t_t, d_t3_dun=d_t3_dun, d_t4=d_t4, f_t=f_t, d_t5_calc=r(d_t5_calc, 1), d_t5=d_t5,
         r_7209=r_7209, d_t6_calc=r(d_t6_calc, 1), d_t6=d_t6)

# =====================================================================
# 2. Зазоры (Дунаев, п. 3.2)
# =====================================================================
Lg = aw + da1 / 2 + dam2 / 2
a_calc = Lg ** (1 / 3) + 3
a = ceil(a_calc)               # 10
b0 = 3 * a
R1 = 0.5 * dam2 + a            # радиус внутренней стенки над колесом
R.update(Lg=r(Lg, 1), a_calc=r(a_calc, 2), a=a, b0=b0, R1=r(R1, 1))

# =====================================================================
# 3. Подшипники (Дунаев, п. 3.3, 3.4, 7.7; табл. 24.10, 24.16, 24.17)
# =====================================================================
B308 = dict(name='308', d=40, D=90, B=23, r=2.5, Cr=41.0e3, C0r=22.4e3)
B1027 = dict(name='1027308А', d=40, D=90, T=25.5, B=23, C=17, r1=2.0, r2=1.5, Cr=69.3e3, C0r=54.0e3,
             e=0.83, Y=0.72, Y0=0.4)
B7209 = dict(name='7209А', d=45, D=85, T=21, B=19, C=16, r1=1.5, r2=1.5, Cr=62.7e3, C0r=50.0e3,
             e=0.40, Y=1.5, Y0=0.8)
B7308 = dict(name='7308А', d=40, D=90, T=25.5, B=23, C=20, Cr=80.9e3, e=0.35, Y=1.7)
R.update(B308=B308, B1027=B1027, B7209=B7209, B7308=B7308)

# =====================================================================
# 4. Муфты
# =====================================================================
K_m = 1.5
Tm1, Tm2 = K_m * T1, K_m * T2
# быстроходная: «Гурифлекс» (табл. III.18 Полякова), строка 5/10 кгс·м: d 20...35, D 90, L 100, l 35
cpl_b = dict(d='20...35', D=90, D1=52, L=100, l=35)
# тихоходная: комбинированная фрикционно-цепная (рис. 8.6, табл. 8.5), строка d 25...40 / d1 17...58,
# РАЗВЕРНУТА: к валу редуктора — полумуфта 7 (звездочка, ступица M = 30), к валу конвейера —
# фрикционная полумуфта 1 (ступица L = 90, регулировочная гайка 2 и пружины со стороны конвейера)
cpl_t = dict(d='25...40', d1='17...58', D=100, F=25, G=38, H=80, K=137, L=90, M=30, P=123,
             T_range='20...200 / 40...375')
R.update(K_m=K_m, Tm1=r(Tm1), Tm1_kgs=r(Tm1 / 9.81), Tm2=r(Tm2), cpl_b=cpl_b, cpl_t=cpl_t)

# =====================================================================
# 5. Корпус и крышки (Дунаев, гл. 8, 17)
# =====================================================================
delta_calc = 1.3 * cbT2
delta = 10                      # толщина стенки корпуса (>= 6)
delta1 = 9                      # стенка крышки корпуса ~0,9δ
d_bolt_calc = 1.25 * cbT2
d_bolt = 10                     # винты крепления крышки корпуса (>= 10)
K_fl = r(2.35 * d_bolt, 1)      # ширина фланца под винт с шестигранной головкой
C_fl = r(1.1 * d_bolt, 1)
K1_fl = r(2.1 * d_bolt, 1)      # под винт с цилиндрической головкой (принято, рис. 17.13, б)
C1_fl = r(1.05 * d_bolt, 1)     # от стенки до оси винта
b_fl = 1.5 * delta              # толщина фланца корпуса
b1_fl = 1.5 * delta1            # толщина фланца крышки
d_f_calc = 1.25 * d_bolt
d_f = 12                        # фундаментные винты
z_f = 4                         # aw <= 315
h0_niche = 2.5 * (d_f + delta)
d_pin_lo, d_pin_hi = 0.6 * d_bolt, 0.7 * d_bolt
d_pin = 8
r_wall, R_wall = 0.5 * delta, 1.5 * delta
R.update(delta_calc=r(delta_calc, 2), delta=delta, delta1=delta1, d_bolt_calc=r(d_bolt_calc, 2),
         d_bolt=d_bolt, K_fl=K_fl, C_fl=C_fl, K1_fl=K1_fl, C1_fl=C1_fl, b_fl=b_fl, b1_fl=b1_fl, d_f_calc=r(d_f_calc, 1), d_f=d_f,
         z_f=z_f, h0_niche=h0_niche, d_pin_lo=d_pin_lo, d_pin_hi=d_pin_hi, d_pin=d_pin,
         r_wall=r_wall, R_wall=R_wall)


def cover(D):
    """Привертная крышка по п. 8.2: толщина стенки, винты, фланец."""
    if 63 <= D <= 95:
        dl, d, z = 6, 8, 4
    else:
        raise ValueError(D)
    return dict(D=D, delta=dl, d=d, z=z, delta1=r(1.2 * dl, 1), delta2=r(0.95 * dl, 1),
                Df_lo=D + 4 * d, Df_hi=r(D + 4.4 * d, 1), Df=D + 4 * d + 2, C=d,
                Db=D + 2 * d + 4,     # окружность винтов
                Dp=r(1.25 * D + 10, 1))


cov_b = cover(90)
cov_t = cover(85)
R.update(cov_b=cov_b, cov_t=cov_t)

# манжеты (табл. 24.26, ГОСТ 8752-79)
seal_b = dict(d=36, D=58, h=10)
seal_t = dict(d=44, D=65, h=10)
R.update(seal_b=seal_b, seal_t=seal_t)

# =====================================================================
# 6. Компоновка по длине (прочерчивание; начало — середина червяка / колеса)
# =====================================================================
l_out = 7                       # выступ вала за крышку (0,6...0,8)a = 6...8 мм (рис. 3.11)
cov_flange = 8                  # фланец сквозной/глухой крышки ~ δ1 = 7,2 -> 8
cov_hub = 5                     # прилив крышки под манжету
spig = 6                        # центрирующий поясок крышки

# ---- вал-червяк: x вдоль оси червяка, слева — муфта (плавающая опора 308),
#      справа — фиксирующая опора из двух 1027308А по схеме «X»
# внутренний торец прилива под подшипник (радиус D/2 + δ от оси червяка) не должен заходить
# внутрь окружности R1 = 0,5daм2 + a вокруг оси колеса
Rarc = R1
x_min = sqrt(Rarc**2 - (aw - B308['D'] / 2 - delta) ** 2)
xin = float(ceil(x_min))        # 98
G['worm_wall_in'] = xin
x_face_L = 145.0                # торец прилива под сквозную крышку (наружная стенка ±139,5 + 5,5)
x_face_R = xin + 2 * B1027['T'] + spig   # торец прилива под глухую крышку фиксирующей опоры
fA_in, fA_out = -xin, -(xin + B308['B'])                 # 308: [-113, -90]
fB_in, fB_out = xin, xin + 2 * B1027['T']                # пара: [90, 141]
x_ring = fA_out - 1.5                                    # канавка под упорное кольцо
cov_bA_out = -(x_face_L + cov_flange + cov_hub)            # наружный торец сквозной крышки -160
x_end_b = cov_bA_out - l_out                             # начало шейки 36 -> конец вала
l_end_b = cpl_b['l']                                     # 35
steps_b = [(x_end_b - l_end_b, x_end_b, d_b1),
           (x_end_b, fA_out - 3, d_b2),
           (fA_out - 3, fA_in, d_b3),
           (fA_in, -b1 / 2, d_b4),
           (-b1 / 2, b1 / 2, da1),
           (b1 / 2, fB_in, d_b4),
           (fB_in, fB_out - 1, d_b3)]
G['steps_b'] = steps_b
xA = (fA_in + fA_out) / 2                                # центр плавающей опоры
xB = (fB_in + fB_out) / 2                                # центр комплекта (условно)
lA, lB = -xA, xB                                         # плечи от середины червяка
l_b = lA + lB
x_Fm_b = x_end_b - l_end_b / 2
c_b = xA - x_Fm_b                                        # консоль муфты
G.update(x_face_L=x_face_L, x_face_R=x_face_R, fA=(fA_out, fA_in), fB=(fB_in, fB_out), x_ring=x_ring, xA=xA, xB=xB,
         x_Fm_b=x_Fm_b, cov_bA_out=cov_bA_out)
R.update(l_out=l_out, x_min=r(x_min, 1), xin=xin, x_face_L=x_face_L, x_face_R=x_face_R, lA_b=lA, lB_b=lB, l_b=l_b,
         c_b=c_b, len_b=[(r(s[1] - s[0], 1), s[2]) for s in steps_b],
         L_shaft_b=r(steps_b[-1][1] - steps_b[0][0], 1))

# ---- тихоходный вал: z вдоль оси колеса, слева — муфта
z_in = 55.0                     # внутренние стенки ±55: ширина полости = D_прилива_червяка (~90+2δ) + 2a
z_wall_out = z_in + delta
T7 = B7209['T']
a_7209 = 0.5 * T7 + (B7209['d'] + B7209['D']) * B7209['e'] / 6     # смещение точки приложения реакции
z_cup = z_in + T7                                                     # торец наружного кольца 76
z_face_t = z_wall_out + K1_fl + 2                                     # торец прилива выступает за фланец: 88
zR = z_cup - a_7209                                                   # точка реакции
lT = 2 * zR
cov_t_out = z_face_t + cov_flange + cov_hub                           # 96
z_t2_end = cov_t_out + l_out                                          # 103
spacer = 12
lst = 70
z_hub0 = -z_in + spacer                                               # -43
z_hub1 = z_hub0 + lst                                                 # 27
bort = 12
steps_t = [(-z_t2_end - cpl_t['M'], -z_t2_end, d_t1),
           (-z_t2_end, -(z_in + B7209['B']), d_t2),
           (-(z_in + B7209['B']), -z_in, d_t3),
           (-z_in, z_hub1, d_t4),
           (z_hub1, z_hub1 + bort, d_t5),
           (z_hub1 + bort, z_in, d_t6),
           (z_in, z_in + B7209['B'], d_t3)]
G['steps_t'] = steps_t
z_Fm_t = -z_t2_end - cpl_t['M'] / 2
c_t = -zR - z_Fm_t
G.update(z_in=z_in, z_wall_out=z_wall_out, z_cup=z_cup, z_face_t=z_face_t, zR=zR, z_hub=(z_hub0, z_hub1),
         z_Fm_t=z_Fm_t, cov_t_out=cov_t_out, spacer=spacer)
R.update(z_in=z_in, a_7209=r(a_7209, 2), zR=r(zR, 2), lT=r(lT, 2), c_t=r(c_t, 2), spacer=spacer,
         lst=lst, bort=bort, len_t=[(r(s[1] - s[0], 1), s[2]) for s in steps_t],
         L_shaft_t=r(steps_t[-1][1] - steps_t[0][0], 1), z_face_t=z_face_t)

# =====================================================================
# 7. Червячное колесо (Дунаев, п. 5.6, 5.1)
# =====================================================================
S_rim_calc = 2 * m + 0.05 * b2
S_rim = 15
S0_calc = 1.25 * S_rim
S0 = 19
C_disk_lo, C_disk_hi = 1.2 * S0, 1.3 * S0
C_disk = 24
h_bort_calc = 0.15 * b2
h_bort = 8
t_bort_calc = 0.8 * h_bort
t_bort = 7
f_rim_calc = 0.5 * m
f_rim = 3
D0 = round(df2 - 2 * S_rim)                 # диаметр посадки венца на центр
D_rim_in = D0 - 2 * S0                      # внутренний диаметр обода центра
dst_lo, dst_hi = 1.5 * d_t4, 1.55 * d_t4
dst = 75
lst_lo, lst_hi = 0.8 * d_t4, 1.5 * d_t4
f_hub = 1.6
d_scr = 8                                   # винты в стык венца и центра, 3 шт.
l_scr = 20
z_scr = 3
R.update(S_rim_calc=r(S_rim_calc, 2), S_rim=S_rim, S0_calc=r(S0_calc, 2), S0=S0, C_disk_lo=r(C_disk_lo, 1),
         C_disk_hi=r(C_disk_hi, 1), C_disk=C_disk, h_bort_calc=r(h_bort_calc, 2), h_bort=h_bort,
         t_bort_calc=r(t_bort_calc, 1), t_bort=t_bort, f_rim_calc=r(f_rim_calc, 2), f_rim=f_rim, D0=D0,
         D_rim_in=D_rim_in, dst_lo=r(dst_lo, 1), dst_hi=r(dst_hi, 1), dst=dst, lst_lo=r(lst_lo, 1),
         lst_hi=r(lst_hi, 1), f_hub=f_hub, d_scr=d_scr, l_scr=l_scr, z_scr=z_scr)

# =====================================================================
# 8. Соединения вал-ступица
# =====================================================================
sig_key = 150      # [σ]см для стальной ступицы (Дмитриева)


def key(T, d, b, h, t1, t2, l_std, l_hub):
    lp_req = 2 * T * 1e3 / (d * (h - t1) * sig_key)
    lp = l_std - b
    s = 2 * T * 1e3 / (d * (h - t1) * lp)
    return dict(d=d, b=b, h=h, t1=t1, t2=t2, lp_req=r(lp_req, 2), l_min=r(lp_req + b, 2), l=l_std,
                lp=lp, l_hub=l_hub, sig=r(s, 1))


key_b = key(T1, 32, 10, 8, 5.0, 3.3, 28, cpl_b['l'])            # конец червяка, полумуфта l = 35
key_k = key(T2, 48, 14, 9, 5.5, 3.8, 56, lst)                    # под колесом
# проверка шпонки на конце тихоходного вала, если бы ступица M = 30 соединялась шпонкой (не проходит)
key_t_try = key(T2, 40, 12, 8, 5.0, 3.3, 28, 30)

# шлицевое соединение конца тихоходного вала со ступицей M = 30 (Дмитриева, (15.16), табл. В2)
spl = dict(z=8, d=36, D=40, b=7, f=0.4)
k_PH = 1.3
h_spl = (spl['D'] - spl['d']) / 2 - 2 * spl['f']
dsr_spl = (spl['D'] + spl['d']) / 2
l_spl = cpl_t['M'] - 2                 # рабочая длина за вычетом фасок
sig_spl = 2 * T2 * k_PH * 1e3 / (dsr_spl * spl['z'] * h_spl * l_spl)
R.update(sig_key=sig_key, key_b=key_b, key_k=key_k, key_t_try=key_t_try, spl=spl, k_PH=k_PH,
         h_spl=r(h_spl, 2), dsr_spl=dsr_spl, l_spl=l_spl, sig_spl=r(sig_spl, 1), sig_spl_lim='100...140')

# =====================================================================
# 9. Нагрузки на валы
# =====================================================================
Fm_b = 125 * sqrt(T1)
Fm_t = 125 * sqrt(T2)
R.update(Fm_b=r(Fm_b, 0), Fm_t=r(Fm_t, 0))

# ---- вал-червяк. YOZ: Fr1 и пара Fa1*dw1/2 (знак — догружает опору A), XOZ: Ft1, Fм отдельно
Ma1 = Fa1 * dw1 / 2
YA_b = (Fr * lB + Ma1) / l_b
YB_b = (Fr * lA - Ma1) / l_b
XA_b = Ft1 * lB / l_b
XB_b = Ft1 * lA / l_b
FmB_b = Fm_b * c_b / l_b
FmA_b = Fm_b + FmB_b
MY_l_b = YA_b * lA
MY_r_b = YB_b * lB
MX_c_b = XA_b * lA
Mm_A_b = Fm_b * c_b
Mm_c_b = FmB_b * lB
FrA_b = sqrt(XA_b**2 + YA_b**2) + FmA_b
FrB_b = sqrt(XB_b**2 + YB_b**2) + FmB_b
R.update(Ma1=r(Ma1, 0), YA_b=r(YA_b, 1), YB_b=r(YB_b, 1), XA_b=r(XA_b, 1), XB_b=r(XB_b, 1),
         FmA_b=r(FmA_b, 1), FmB_b=r(FmB_b, 1), MY_l_b=r(MY_l_b, 0), MY_r_b=r(MY_r_b, 0),
         MX_c_b=r(MX_c_b, 0), Mm_A_b=r(Mm_A_b, 0), Mm_c_b=r(Mm_c_b, 0), FrA_b=r(FrA_b, 0),
         FrB_b=r(FrB_b, 0))

# ---- тихоходный вал (симметрично). YOZ: Fr2 и пара Fa2*d2/2, XOZ: Ft2
l2t = lT / 2
Ma2 = Fa2 * d2 / 2
YA_t = Fr / 2 + Ma2 / lT
YB_t = Fr / 2 - Ma2 / lT
XA_t = XB_t = Ft2 / 2
FmB_t = Fm_t * c_t / lT
FmA_t = Fm_t + FmB_t
MY_l_t = YA_t * l2t
MY_r_t = YB_t * l2t
MX_c_t = XA_t * l2t
Mm_A_t = Fm_t * c_t
Mm_c_t = FmB_t * l2t
FrA_t = sqrt(XA_t**2 + YA_t**2) + FmA_t
FrB_t = sqrt(XB_t**2 + YB_t**2) + FmB_t
R.update(Ma2=r(Ma2, 0), YA_t=r(YA_t, 1), YB_t=r(YB_t, 1), XA_t=r(XA_t, 1), XB_t=r(XB_t, 1),
         FmA_t=r(FmA_t, 1), FmB_t=r(FmB_t, 1), MY_l_t=r(MY_l_t, 0), MY_r_t=r(MY_r_t, 0),
         MX_c_t=r(MX_c_t, 0), Mm_A_t=r(Mm_A_t, 0), Mm_c_t=r(Mm_c_t, 0), FrA_t=r(FrA_t, 0),
         FrB_t=r(FrB_t, 0))

# =====================================================================
# 10. Прочность валов (Дмитриева, гл. 13)
# =====================================================================
mat_b = dict(name='сталь 20, цементация и закалка витков 56...60 HRC (сердцевина)', sv=400, st=240,
             tt=120, s1=170, t1=100, psi_s=0.0, psi_t=0.0)
mat_t = dict(name='сталь 45 улучшенная, 210...240 НВ; шлицевой конец — закалка ТВЧ 45...50 HRC',
             sv=700, st=500, tt=350, s1=320, t1=170, psi_s=0.1, psi_t=0.0)
R.update(mat_b=mat_b, mat_t=mat_t, sTlim_b=2.0, sTlim_t=2.5, slim=2.0)


def W_key_sec(d, b, t1):
    w = pi * d**3 / 32 - b * t1 * (d - t1) ** 2 / (2 * d)
    wp = pi * d**3 / 16 - b * t1 * (d - t1) ** 2 / (2 * d)
    return w, wp


def W_round(d):
    return pi * d**3 / 32, pi * d**3 / 16


def section(name, M, T, W, Wp, d, desc):
    s = M / W
    t = T * 1e3 / Wp
    return dict(name=name, desc=desc, d=d, M=r(M, 0), W=r(W, 0), Wp=r(Wp, 0), s=r(s, 2), t=r(t, 2),
                se=r(sqrt(s**2 + 3 * t**2), 2))


def static(mat, sec):
    sTs = mat['st'] / (Kp * sec['s']) if sec['s'] > 0 else 999
    sTt = mat['tt'] / (Kp * sec['t'])
    sT = sTs * sTt / sqrt(sTs**2 + sTt**2)
    return dict(sTs=r(sTs), sTt=r(sTt), sT=r(sT))


mu6 = 1 * 0.5 + 0.7**6 * 0.4 + 0.5**6 * 0.1


def fatigue(mat, sec, KsKd, KtKd, KFs, KFt, n, Kv=1.0):
    KsD = (KsKd + 1 / KFs - 1) / Kv
    KtD = (KtKd + 1 / KFt - 1) / Kv
    sa = sec['s']
    ta = tm = sec['t'] / 2
    NS = 60 * n * Lh
    NE = NS * mu6
    Kd_calc = (NE / 1e7) ** (1 / 6)
    Kd = min(1.0, max(0.6, Kd_calc))
    s_s = mat['s1'] / (KsD * sa * Kd) if sa > 0 else 999
    s_t = mat['t1'] / (KtD * ta * Kd + mat['psi_t'] * tm)
    s = s_s * s_t / sqrt(s_s**2 + s_t**2)
    return dict(KsKd=r(KsKd, 3), KtKd=r(KtKd, 3), KFs=KFs, KFt=KFt, KsD=r(KsD), KtD=r(KtD), sa=r(sa),
                ta=r(ta), NS=NS, NE=NE, Kd_calc=r(Kd_calc, 2), Kd=Kd, s_s=r(s_s), s_t=r(s_t), s=r(s))


def interp(x, x0, x1, y0, y1):
    return y0 + (y1 - y0) * (x - x0) / (x1 - x0)


R['mu6'] = r(mu6, 3)

# ---- вал-червяк
x_sec1 = x_end_b                                     # конец d = 32 у уступа 32/36, шпоночный паз
M_b1 = Fm_b * (x_sec1 - x_Fm_b)
sb1 = section('I-I', M_b1, T1, *W_key_sec(32, 10, 5.0), 32,
              'конец вала d = 32 у перехода к d = 36 (шпоночный паз)')
sb2 = section('II-II', Mm_A_b, T1, *W_round(40), 40, 'опора A, d = 40 (посадка подшипника с натягом)')
M_b3 = sqrt(MY_l_b**2 + MX_c_b**2) + Mm_c_b
Wf = pi * df1**3 / 32
sb3 = section('III-III', M_b3, T1, Wf, 2 * Wf, df1, 'середина червяка, df1 = 47,88')
R.update(sb=[sb1, sb2, sb3], M_b3_nonrot=r(sqrt(MY_l_b**2 + MX_c_b**2), 0))
R['stat_b'] = [static(mat_b, s) for s in (sb1, sb2, sb3)]
# коэффициенты (σв = 400 -> строки таблиц для 500 МПа, в запас)
Kds32 = interp(32, 30, 40, 0.88, 0.85)
Kdt32 = interp(32, 30, 40, 0.77, 0.73)
fb1 = fatigue(mat_b, sb1, 1.8 / Kds32, 1.4 / Kdt32, 0.89, 0.94, n1)
fb2 = fatigue(mat_b, sb2, 2.75, 1.65, 0.89, 0.94, n1)
R.update(Kds32=r(Kds32, 3), Kdt32=r(Kdt32, 3), fat_b=[fb1, fb2])

# ---- тихоходный вал
z_sec1 = -z_t2_end                                   # конец шлицевого участка у ступени 44
M_t1 = Fm_t * (z_sec1 - z_Fm_t)
W_spl = pi * spl['d']**3 / 32
st1 = section('I-I', M_t1, T2, W_spl, 2 * W_spl, 36,
              'шлицевой конец 8×36×40 у перехода к d = 44 (расчет по внутреннему d = 36)')
st2 = section('II-II', Mm_A_t, T2, *W_round(45), 45, 'опора A, d = 45 (посадка подшипника с натягом)')
M_t3 = sqrt(MY_l_t**2 + MX_c_t**2) + Mm_c_t
st3 = section('III-III', M_t3, T2, *W_key_sec(48, 14, 5.5), 48,
              'под колесом d = 48 (шпоночный паз и посадка ступицы с натягом)')
R.update(st=[st1, st2, st3], M_t3_nonrot=r(sqrt(MY_l_t**2 + MX_c_t**2), 0))
R['stat_t'] = [static(mat_t, s) for s in (st1, st2, st3)]
Kds40, Kdt40 = 0.85, 0.73
Kv_spl = 1.6                     # закалка ТВЧ шлицев, Kσ = 1,6 (табл. 13.8)
ft1 = fatigue(mat_t, st1, 1.6 / Kds40, 2.5 / Kdt40, 0.91, 0.95, n2, Kv=Kv_spl)
R['Kv_spl'] = Kv_spl
KsKd45 = interp(45, 40, 50, 3.5, 3.7)
KtKd45 = interp(45, 40, 50, 2.1, 2.2)
ft2 = fatigue(mat_t, st2, KsKd45, KtKd45, 0.91, 0.95, n2)
KsKd48 = interp(48, 40, 50, 3.5, 3.7)
KtKd48 = interp(48, 40, 50, 2.1, 2.2)
Kds48 = interp(48, 40, 50, 0.85, 0.81)
Kdt48 = interp(48, 40, 50, 0.73, 0.70)
key48 = (2.0 / Kds48, 1.7 / Kdt48)
ft3 = fatigue(mat_t, st3, max(KsKd48, key48[0]), max(KtKd48, key48[1]), 0.91, 0.95, n2)
R.update(KsKd45=r(KsKd45, 2), KtKd45=r(KtKd45, 2), KsKd48=r(KsKd48, 2), KtKd48=r(KtKd48, 2),
         Kds48=r(Kds48, 3), Kdt48=r(Kdt48, 3), key48=(r(key48[0], 2), r(key48[1], 2)), fat_t=[ft1, ft2, ft3])

# жесткость червяка
E = 2.1e5
J = pi * df1**4 / 64 * (0.375 + 0.625 * da1 / df1)
Fsum = sqrt(Ft1**2 + Fr**2)
f_w = l_b**3 * Fsum / (48 * E * J)
R.update(J=r(J, 0), Fsum=r(Fsum, 0), f_w=r(f_w, 4), f_lim=r(0.01 * m, 3))

# =====================================================================
# 11. Подшипники (Дунаев, п. 7.2; пример 4)
# =====================================================================
kB, kT = 1.3, 1.0
a1 = 1.0
R.update(kB=kB, kT=kT, a1=a1)

# опора A червяка — плавающая, 308 (только радиальная сила)
PA = kH * FrA_b * kB * kT
a23_ball = 0.7
L10_A = a1 * a23_ball * (B308['Cr'] / PA) ** 3 * 1e6 / (60 * n1)
Ctr_A = PA * (60 * n1 * Lh / 1e6 / (a1 * a23_ball)) ** (1 / 3)
PA_max = FrA_b * kB * kT
R['brgA_b'] = dict(Fr=r(kH * FrA_b, 1), P=r(PA, 0), a23=a23_ball, Ctr=r(Ctr_A, 0), L10=r(L10_A, 0),
                   Pmax=r(PA_max, 0), halfC=0.5 * B308['Cr'])

# опора B червяка — фиксирующая, комплект 2 x 1027308А = один двухрядный подшипник
alpha_1027 = degrees(atan(B1027['e'] / 1.5))
Cr_sum = 1.714 * B1027['Cr']
FrB_e, FA_e = kH * FrB_b, kH * Fa1
ratioB = FA_e / FrB_e
if ratioB > B1027['e']:
    XB, YB = 0.67, 0.67 / tan(radians(alpha_1027))
else:
    XB, YB = 1.0, 0.45 / tan(radians(alpha_1027))
PB = (XB * FrB_e + YB * FA_e) * kB * kT
a23_rol = 0.6
L10_B = a1 * a23_rol * (Cr_sum / PB) ** (10 / 3) * 1e6 / (60 * n1)
Ctr_B = PB * (60 * n1 * Lh / 1e6 / (a1 * a23_rol)) ** (3 / 10)
PB_max = (XB * FrB_b + YB * Fa1) * kB * kT
R['brgB_b'] = dict(alpha=r(alpha_1027, 2), Cr_sum=r(Cr_sum, 0), Fr=r(FrB_e, 1), FA=r(FA_e, 1),
                   ratio=r(ratioB, 3), X=XB, Y=r(YB, 2), P=r(PB, 0), a23=a23_rol, Ctr=r(Ctr_B, 0),
                   L10=r(L10_B, 0), Pmax=r(PB_max, 0), halfC=r(0.5 * Cr_sum, 0))

# для сравнения: одиночный 7308А в фиксирующей опоре (вся осевая сила на один подшипник)
P7308 = (0.4 * FrB_e + B7308['Y'] * (FA_e + 0.83 * B7308['e'] * FrB_e)) * kB * kT
L10_7308 = a1 * a23_rol * (B7308['Cr'] / P7308) ** (10 / 3) * 1e6 / (60 * n1)
R['brg7308_cmp'] = dict(P=r(P7308, 0), L10=r(L10_7308, 0))


def tapered_pair(FrA_max, FrB_max, FA_max, brg, n):
    """Два однорядных конических подшипника «враспор», осевая сила направлена к опоре A."""
    e, Y = brg['e'], brg['Y']
    FrA, FrB, FA = kH * FrA_max, kH * FrB_max, kH * FA_max
    FeA, FeB = 0.83 * e * FrA, 0.83 * e * FrB
    sA = FeB + FA - FeA
    if sA > 0:
        FaA, FaB = FA + FeB, FeB
    else:
        FaA, FaB = FeA, FeA - FA
    out = dict(FrA=FrA, FrB=FrB, FA=FA, FeA=FeA, FeB=FeB, sumA=sA, FaA=FaA, FaB=FaB)
    P = {}
    for k, Fr_, Fa_ in (('A', FrA, FaA), ('B', FrB, FaB)):
        ratio = Fa_ / Fr_
        X_, Y_ = (0.4, Y) if ratio > e else (1.0, 0.0)
        P[k] = (X_ * Fr_ + Y_ * Fa_) * kB * kT
        out['ratio' + k], out['X' + k], out['Y' + k], out['P' + k] = ratio, X_, Y_, P[k]
    k = 'A' if P['A'] >= P['B'] else 'B'
    Pm = P[k]
    out['Ctr'] = Pm * (60 * n * Lh / 1e6 / (a1 * a23_rol)) ** (3 / 10)
    out['L10'] = a1 * a23_rol * (brg['Cr'] / Pm) ** (10 / 3) * 1e6 / (60 * n)
    Frm = FrA_max if k == 'A' else FrB_max
    out['Pmax'] = (out['X' + k] * Frm + out['Y' + k] * out['Fa' + k] / kH) * kB * kT
    out.update(more=k, Pm=Pm, halfC=0.5 * brg['Cr'], a23=a23_rol)
    return {kk: (r(v, 3) if isinstance(v, float) else v) for kk, v in out.items()}


R['brg_t'] = tapered_pair(FrA_t, FrB_t, Fa2, B7209, n2)

# =====================================================================
# 12. Тепловой режим и оребрение (расчет PREKMEX: tуст = 89,2 °C > 85 °C)
# =====================================================================
Q = 617.5                        # 1000*P1*(1-η), Вт (PREKMEX п. 12)
kt, psi_heat, t0, t_lim = 17.5, 0.3, 20, 85
A0 = 0.392
t_no = t0 + Q / (kt * A0 * (1 + psi_heat))
A_need85 = Q / (kt * (1 + psi_heat) * (t_lim - t0))
A_need35 = 1.35 * A0
# ребра: на двух боковых стенках (параллельных плоскости колеса), вертикальные
h_rib = 5 * delta                # Дунаев: hр ~ 5δ
s_rib = delta                    # толщина у основания 0,9...1,0δ
s_rib_top = 0.8 * delta
h_base = 20                      # толщина фундаментных лап
y_bot = -da1 / 2 - b0 - delta    # низ корпуса
y_rib0 = y_bot                   # ребра от подошвы корпуса (лапы только по углам)
y_split = aw                     # плоскость разъема по оси колеса
Rc = max(cpl_t['K'] / 2, cov_t['Df'] / 2) + 3      # обход полумуфты/крышки вокруг оси колеса


def rib_top(x):
    top = y_split - b_fl
    if abs(x) < Rc:
        top = min(top, y_split - sqrt(Rc**2 - x**2))
    return top


ribs = [(x, r(rib_top(x) - y_rib0, 1)) for x in (-125, -80, -35, 35, 80, 125)]   # (x, длина) на одной стенке
G.update(h_base=h_base, y_bot=y_bot, y_rib0=y_rib0, y_split=y_split)
L_ribs = 2 * sum(L for _, L in ribs)                         # обе стенки, мм
A_side = 2 * h_rib * L_ribs * 1e-6                           # две боковые грани ребер
A_top = (s_rib_top) * L_ribs * 1e-6                          # торцы
A_ends = 2 * len(ribs) * 2 * h_rib * (s_rib + s_rib_top) / 2 * 1e-6
A_lost = s_rib * L_ribs * 1e-6                               # закрытая основанием ребра стенка
dA = A_side + A_top + A_ends - A_lost
A_new = A0 + dA
t_new = t0 + Q / (kt * A_new * (1 + psi_heat))
G['ribs'] = ribs
R.update(Q=Q, kt=kt, psi_heat=psi_heat, A0=A0, t_no=r(t_no, 1), A_need85=r(A_need85, 3),
         A_need35=r(A_need35, 3), h_rib=h_rib, s_rib=s_rib, s_rib_top=s_rib_top, n_ribs=2 * len(ribs),
         L_ribs=L_ribs, A_side=r(A_side, 4), A_top=r(A_top, 4), A_ends=r(A_ends, 4), A_lost=r(A_lost, 4),
         dA=r(dA, 3), dA_pct=r(dA / A0 * 100, 1), A_new=r(A_new, 3), t_new=r(t_new, 1))

# =====================================================================
# 13. Смазывание (Дунаев, п. 11.1)
# =====================================================================
hm_lo, hm_hi = 0.1 * da1, 0.5 * da1
y_oil = -da1 / 2 + hm_lo                       # уровень при hм = 0,1da1
y_ball = -(B308['d'] + B308['D']) / 4          # центр нижнего тела качения 308
y_floor = -da1 / 2 - b0
P1_kW = 3.25
V_oil_lo, V_oil_hi = 0.35 * P1_kW, 0.7 * P1_kW
G.update(y_oil=y_oil, y_floor=y_floor, y_ball=y_ball)
R.update(hm_lo=r(hm_lo, 1), hm_hi=r(hm_hi, 1), y_oil=r(y_oil, 1), y_ball=r(y_ball, 1), y_floor=r(y_floor, 1),
         V_oil_lo=r(V_oil_lo, 2), V_oil_hi=r(V_oil_hi, 2), sigH=221.8, v1=2.65, nu_oil=25,
         oil='цилиндровое 52 (ν100 = 52 мм²/с) или И-Т-С-320 (ν100 = 20 мм²/с)')

# =====================================================================
# 14. Крепеж (сводка)
# =====================================================================
R['fasteners'] = [
    ('Винт крепления крышки корпуса у подшипниковых приливов (цил. головка)', f'М{d_bolt}×30 кл. 8.8 ГОСТ 11738-84', 4),
    ('Винт крепления крышки корпуса по фланцу (цил. головка)', f'М{d_bolt}×30 кл. 8.8 ГОСТ 11738-84', 6),
    ('Винт фундаментный (крепление к раме)', f'М{d_f}×45 кл. 8.8 ГОСТ 7798-70', z_f),
    ('Винт крепления крышек подшипников', f'М{cov_b["d"]}×20 ГОСТ 7798-70', 16),
    ('Штифт конический фиксирующий', f'{d_pin}×30 ГОСТ 3129-70', 2),
    ('Винт в стыке венца и центра колеса', f'М{d_scr}×{l_scr} ГОСТ 1477-93', z_scr),
    ('Шайба концевая червяка + винт (табл. 24.31)', 'шайба D50×6, винт М8×20', 1),
    ('Шайба концевая тихоходного вала + винт (табл. 24.31)', 'шайба D50×6, винт М8×16', 1),
    ('Кольцо упорное пружинное на вал 40', 'ГОСТ 13942-86', 1),
    ('Пробка сливная с прокладкой', 'М16×1,5', 1),
    ('Маслоуказатель жезловый', 'М12', 1),
    ('Отдушина в крышке люка', 'М12×1,25', 1),
    ('Винт крышки смотрового люка', 'М6×16', 4),
]

if __name__ == '__main__':
    import json
    print(json.dumps(R, ensure_ascii=False, indent=1, default=str))
