"""Эскиз червячного редуктора А1 (М 1:1) по образцу листа Коробова + лист для построения + лист деталей.

out/Эскиз_А1_чистовой.pdf/.png   — итоговый лист: рамка, основная надпись, два разреза (по оси червяка и по оси
                                   колеса), основные размеры, штриховки по ГОСТ 2.306
out/Эскиз_А1_с_размерами.pdf     — те же разрезы на миллиметровке с полным набором размеров и названиями элементов
out/Эскиз_А1_элементы.pdf        — отдельные элементы с размерами: валы, крышки, маслоотражатель, втулка,
                                   подшипники, колесо, проушина, фундаментный болт, сливная пробка, манжеты
Все размеры передачи, валов, подшипников и крышек берутся из calc.py (G, R); размеры корпуса — по Дунаеву
(δ = 8, зазор до колеса a = 10, фундаментные болты dф ≈ 0,036aw + 12 → М16, стяжные М12); крышки — по п. 8.2
(D = 90: δ = 6, винты М8 × 4, Dф = 124, окружность винтов 106).
"""
import os
from math import sqrt, sin, cos, radians, degrees, atan2, asin
from matplotlib.backends.backend_pdf import PdfPages
from sheet import Sheet
from calc import G, R

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'out')
os.makedirs(OUT, exist_ok=True)

PENCIL = '#4a4a4a'
DIMC = '#1f4fbf'

# ------------------------------------------------------------------ исходная геометрия
AW = G['aw']
RAM = G['dam2'] / 2
RA1, RF1, RP1 = G['da1'] / 2, G['df1'] / 2, G['d1'] / 2
B1 = G['b1']
BF, BS = G['brg_fast'], G['brg_slow']
SF, SS = G['seal_fast'], G['seal_slow']
N_, H_, DL = R['n_'], 10, R['delta_']       # зазор до манжеты, ширина манжеты, толщина фланца крышки
CAP = G['cap']
FLANGE_R = CAP['Df'] / 2                    # 62 — наружный радиус фланца крышки (Dф = 124)
SCREW_R = CAP['D0'] / 2                     # 53 — радиус винтов М8 крышки
SCREW_L = 16                                # глубина резьбы под винт в корпусе
SHIM = G['s_pr']                            # прокладки под крышками вала колеса
GAP = G['a']                                # зазор колесо – стенка, 10 мм
WALL = 8                                    # толщина стенки корпуса δ
RIN = RAM + GAP                             # внутренний контур корпуса вокруг колеса
ROUT = RIN + WALL
K8 = sqrt(2) - 1                            # восьмиугольник: срез под 45°

# быстроходный вал: участки от торца хвостовика (x < 0) до глухой крышки
BD, BL = G['b_d'], G['b_l']
XF0 = -(B1 / 2 + BL[3] + BL[2] + BL[1] + BL[0])
XF = [XF0]
for L in BL:
    XF.append(XF[-1] + L)
# опоры червяка (Дунаев, п. 7.7, рис. 7.44, б; 7.46; п. 8.1): слева (x < 0, со стороны муфты) — фиксирующая
# опора A: два 1027308А в стакане; справа — плавающая опора B: 308 с зазором до глухой крышки.
# u — расстояние от середины червяка вдоль оси (наружу)
BFL, STK, NUT, LW, RING = G['brg_float'], G['stk'], R['nut'], R['lockw'], R['ring']
uA1, uA2, uA, uA_sh = R['uA1'], R['uA2'], R['uA'], R['uA_sh']
uA_n0, uA_thr, uS, uC, CAPA = R['uA_nut0'], R['uA_thr'], R['uS'], R['uC'], R['cap_A']
XH_L = R['uH_A']                            # привалочная плоскость под фланец стакана, 150
RA_S, RB_S, RF_S, RSC8 = STK['Da'] / 2, STK['d_burt'] / 2, STK['Df'] / 2, STK['Dscr'] / 2
DLA = 6                                     # фланец крышки на стакане (Дунаев, табл. к рис. 8.2: D = 90 → δ = 6, М8)
APEX_A2 = uA2 - R['a_r_fast']               # вершина конуса давления наружного подшипника
APEX_A1 = 2 * uA - APEX_A2                  # и внутреннего (схема «X» внутри стакана)
uB = R['uB']
XI_F = R['uB1']                             # внутренний торец подшипника 308, 98,5
XO_F = XI_F + BFL['B'] + R['b_gap']         # торец пояска глухой крышки, 124
XH_F = XO_F + N_ + H_                       # привалочная плоскость корпуса справа, 140
XB_IN = XI_F - 6                            # внутренняя стенка (торец бобышки), 92,5
# тихоходный вал: ось колеса x = 0, хвостовик слева
TD, TL = G['t_d'], G['t_l']
LH = G['l_hub']
XI_S = LH / 2 + TL[4] + TL[5]               # 45
XO_S = XI_S + BS['B']                       # 65
XH_S = XO_S + N_ + H_                       # 81
XS0 = -(XO_S + TL[1] + TL[0])               # -148
APEX_S = XO_S - R['a_r_slow']               # ≈ 47,56
# корпус, вид по оси червяка (начало — середина червяка, колесо выше на aw)
Y_BOT_IN, Y_BOT = -80, -90                  # дно масляной ванны и низ корпуса
Y_BOSS = -65                                # низ бобышек подшипников червяка
FL_X, FL_T = 165, 12                        # фланец разъёма: до x = ±165, толщина 12 + 12
BOLT_X = 152.5                              # стяжные болты М12
FOOT_X, FOOT_T = 195, 15                    # лапы
FBOLT_X1, FBOLT_X2 = 172, 85                # фундаментные болты М16 на виде 1 и виде 2
OIL_Y = -(BD[2] + BF['D']) / 4              # уровень масла: центр нижнего ролика подшипника червяка
SIDE2 = XI_S + WALL                         # наружная стенка на виде 2 (поперёк оси колеса), 53
BOSS2 = 72                                  # бобышки подшипников колеса на виде 2 (|y| ≤ 72)


def fmt(v):
    v = round(v, 2)
    return (str(int(v)) if abs(v - round(v)) < 1e-9 else f'{v:g}').replace('.', ',')


def arcpts(c, r, a0, a1, n=24):
    return [(c[0] + r * cos(radians(a0 + (a1 - a0) * i / n)), c[1] + r * sin(radians(a0 + (a1 - a0) * i / n)))
            for i in range(n + 1)]


def unit(v):
    L = sqrt(v[0] ** 2 + v[1] ** 2)
    return (v[0] / L, v[1] / L)


class V:
    """Вид: локальные координаты (x вправо, y вверх) от точки (ox, oy) листа, отражения mx/my."""

    def __init__(self, s, ox, oy, k=1.0):
        self.s, self.ox, self.oy, self.k = s, ox, oy, k

    def P(self, p, mx=1, my=1):
        return (self.ox + self.k * mx * p[0], self.oy + self.k * my * p[1])

    def L(self, pts, mx=1, my=1):
        return [self.P(p, mx, my) for p in pts]

    def rect_ex(self, r, mx=1, my=1):
        a, b = self.P((r[0], r[1]), mx, my), self.P((r[2], r[3]), mx, my)
        return (min(a[0], b[0]), min(a[1], b[1]), max(a[0], b[0]), max(a[1], b[1]))

    def circ_ex(self, c, mx=1, my=1):
        p = self.P((c[0], c[1]), mx, my)
        return (p[0], p[1], self.k * c[2])

    def line(self, p, q, kind='main', mx=1, my=1, ex_rects=(), ex_circles=()):
        self.s.line_cut(self.P(p, mx, my), self.P(q, mx, my), kind,
                        [self.rect_ex(r, mx, my) for r in ex_rects], [self.circ_ex(c, mx, my) for c in ex_circles])

    def poly(self, pts, kind='main', mx=1, my=1, closed=True, ex_circles=()):
        n = len(pts)
        for i in range(n if closed else n - 1):
            self.line(pts[i], pts[(i + 1) % n], kind, mx, my, ex_circles=ex_circles)

    def rect(self, x0, y0, x1, y1, kind='main', mx=1, my=1):
        self.poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], kind, mx, my)

    def hatch(self, rings, angle, step, mx=1, my=1, ex_rects=(), ex_circles=(), outline=True, outline_ex=()):
        rr = [self.L(r, mx, my) for r in rings]
        self.s.hatch_rings(rr, step, angle, ex_rects=[self.rect_ex(r, mx, my) for r in ex_rects],
                           ex_circles=[self.circ_ex(c, mx, my) for c in ex_circles], outline=False)
        if outline:
            for r in rings:
                self.poly(r, 'main', mx, my, ex_circles=outline_ex)

    def circle(self, c, r, kind='main', mx=1, my=1):
        self.s.circle(self.P(c, mx, my), self.k * r, kind)

    def arc(self, c, r, a0, a1, kind='main'):
        self.s.arc(self.P(c), self.k * r, a0, a1, kind)

    def dot(self, p, mx=1, my=1, r=0.7):
        x, y = self.P(p, mx, my)
        self.s.solid([(x - r, y - r), (x + r, y - r), (x + r, y + r), (x - r, y + r)])

    # размеры в локальных координатах
    def hdim(self, x0, x1, y, t, r0=None, r1=None, above=True, size=3.5):
        k = self.k
        self.s.hdim(self.ox + k * x0, self.ox + k * x1, self.oy + k * y, t, None if r0 is None else self.oy + k * r0,
                    None if r1 is None else self.oy + k * r1, above, size)

    def vdim(self, y0, y1, x, t, r0=None, r1=None, left=True, size=3.5):
        k = self.k
        self.s.vdim(self.oy + k * y0, self.oy + k * y1, self.ox + k * x, t, None if r0 is None else self.ox + k * r0,
                    None if r1 is None else self.ox + k * r1, left, size)

    def adim(self, p, q, t, off=0.0, size=3.5):
        self.s.adim(self.P(p), self.P(q), t, off, size)

    def angdim(self, c, r, a0, a1, t, size=3.5):
        self.s.angdim(self.P(c), self.k * r, a0, a1, t, size)

    def text(self, p, t, size=3.5, rot=0, ha='left', va='bottom'):
        self.s.text(self.P(p), t, size, rot, ha, va, 'text')

    def leader(self, p, q, t, size=3.5):
        self.s.leader(self.P(p), self.P(q), t, size)


# ------------------------------------------------------------------ элементы (положительная ориентация: наружу +x)
def shaft(v, xs, ds):
    for i, d in enumerate(ds):
        v.rect(xs[i], -d / 2, xs[i + 1], d / 2)


def tapered_bearing(v, xi, mx, b, apex):
    """Роликовый конический подшипник: наружное кольцо у наружного торца, линия давления к точке apex."""
    T, Bw, c = b['T'], b['B'], b['c']
    xo = xi + T
    rm = (b['d'] + b['D']) / 4
    cen = (xi + T / 2, rm)
    p = unit((apex - cen[0], -rm))                         # к вершине конуса давления
    u = (-p[1], p[0]) if -p[1] > 0 else (p[1], -p[0])      # ось ролика, наружу (+x)
    Dr, Lr = 9.0, 13.0
    qo = (cen[0] - p[0] * Dr / 2, cen[1] - p[1] * Dr / 2)
    qi = (cen[0] + p[0] * Dr / 2, cen[1] + p[1] * Dr / 2)
    so = u[1] / u[0]
    beta = atan2(u[1], u[0]) + radians(10)
    si = sin(beta) / cos(beta)
    ro = lambda x: qo[1] + (x - qo[0]) * so
    ri = lambda x: qi[1] + (x - qi[0]) * si
    for my in (1, -1):
        cup = [(xo - c, ro(xo - c)), (xo, ro(xo)), (xo, b['D'] / 2), (xo - c, b['D'] / 2)]
        cone = [(xi, b['d'] / 2), (xi + Bw, b['d'] / 2), (xi + Bw, ri(xi + Bw)), (xi, ri(xi))]
        v.hatch([cup], 45, 1.4, mx, my)
        v.hatch([cone], 135, 1.4, mx, my)
        # ролик: торцы перпендикулярны оси u, образующие — по дорожкам
        pts = []
        for sgn in (-1, 1):
            e = (cen[0] + sgn * u[0] * Lr / 2, cen[1] + sgn * u[1] * Lr / 2)
            # прямая через e по направлению p пересекает дорожки
            for f, q, s_ in ((ro, qo, so), (ri, qi, si)):
                # e + t p лежит на r = f(x): e_y + t p_y = q_y + (e_x + t p_x - q_x) s
                t = (q[1] + (e[0] - q[0]) * s_ - e[1]) / (p[1] - p[0] * s_)
                pts.append((e[0] + t * p[0], e[1] + t * p[1]))
        v.poly([pts[0], pts[2], pts[3], pts[1]], 'main', mx, my)
        v.line((cen[0] + u[0] * 4, cen[1] + u[1] * 4), (cen[0] - u[0] * 4, cen[1] - u[1] * 4), 'thin', mx, my)
        # линия давления до оси
        t_ax = rm / -p[1]
        v.line((cen[0] - p[0] * 9, cen[1] - p[1] * 9), (cen[0] + p[0] * t_ax, 0), 'thin', mx, my)
    v.dot((apex, 0), mx)
    return degrees(atan2(cen[0] - apex, rm))


def ball_bearing(v, xi, mx, b, apex):
    """Радиально-упорный шарикоподшипник 36210: кольца, шарик, линия давления под углом α."""
    xo = xi + b['B']
    rb = b['Dw'] / 2
    rm = (b['d'] + b['D']) / 4
    xm = xi + b['B'] / 2
    ro_in, ri_out = rm + rb - 0.85, rm - rb + 0.85
    dxo = sqrt(rb ** 2 - (ro_in - rm) ** 2)
    a_o = degrees(atan2(ro_in - rm, dxo))
    for my in (1, -1):
        outer = [(xi, b['D'] / 2), (xo, b['D'] / 2), (xo, ro_in), (xm + dxo, ro_in)] + \
            arcpts((xm, rm), rb, a_o, 180 - a_o, 10)[1:-1] + [(xm - dxo, ro_in), (xi, ro_in)]
        inner = [(xi, b['d'] / 2), (xo, b['d'] / 2), (xo, ri_out), (xm + dxo, ri_out)] + \
            arcpts((xm, rm), rb, -a_o, -180 + a_o, 10)[1:-1] + [(xm - dxo, ri_out), (xi, ri_out)]
        v.hatch([outer], 45, 1.4, mx, my)
        v.hatch([inner], 135, 1.4, mx, my)
        v.circle((xm, rm), rb, 'main', mx, my)
        p = unit((apex - xm, -rm))
        t_ax = rm / -p[1]
        v.line((xm - p[0] * 10, rm - p[1] * 10), (xm + p[0] * t_ax, 0), 'thin', mx, my)
    v.dot((apex, 0), mx)
    return degrees(atan2(xm - apex, rm))


def screw_holes(xh):
    """Зоны винтов М8 крышки в корпусе (не штрихуются), обе стороны вала."""
    return [(xh - SCREW_L, y - 4, xh, y + 4) for y in (SCREW_R, -SCREW_R)]


def cap_shims(v, xh, sh, mx):
    if sh <= 0:
        return
    for my in (1, -1):
        v.hatch([[(xh, BF['D'] / 2 - 0.5), (xh + sh, BF['D'] / 2 - 0.5), (xh + sh, FLANGE_R), (xh, FLANGE_R)]], 45,
                0.35, mx, my, ex_rects=[(xh, SCREW_R - 4.5, xh + sh, SCREW_R + 4.5)])


def cap_through(v, xb, xh, mx, seal, r_hole, sh=0.0, screws=True):
    """Привертная сквозная крышка (Дунаев, рис. 8.2, в): δ = 6, поясок с канавкой 5×0,5 перед фланцем,
    фланец δ₂ = 6, Dф = 124, 4 винта М8; sh — прокладки под фланцем."""
    rs = seal['D'] / 2
    D2 = BF['D'] / 2
    xf = xh + sh
    pts = [(xb, 39), (xb, D2), (xf - 5, D2), (xf - 5, D2 - 0.5), (xf, D2 - 0.5), (xf, FLANGE_R), (xf + DL, FLANGE_R),
           (xf + DL, r_hole), (xf, r_hole), (xf, rs), (xb + N_, rs), (xb + N_, 39)]
    sl = [(xb + N_, seal['d'] / 2), (xb + N_ + H_, seal['d'] / 2), (xb + N_ + H_, rs), (xb + N_, rs)]
    cap_shims(v, xh, sh, mx)
    for my in (1, -1):
        v.hatch([pts], 135, 2.5, mx, my, ex_rects=[(xf, SCREW_R - 4.5, xf + DL, SCREW_R + 4.5)])
        v.hatch([sl], 45, 1.2, mx, my)
        v.s.hatch_rings([v.L(sl, mx, my)], 1.2, 135, outline=False)                    # манжета (резина) — сетка
        if screws:
            screw8(v, xh, xf + DL, mx, my * SCREW_R)


def cap_blind(v, xb, xh, mx, sh=0.0, screws=True):
    """Привертная глухая крышка (рис. 8.2, а): δ = 6, торцевая стенка δ₁ = 7, фланец 6, 4 винта М8."""
    D2 = BF['D'] / 2
    xf = xh + sh
    pts = [(xb, 39), (xb, D2), (xf - 5, D2), (xf - 5, D2 - 0.5), (xf, D2 - 0.5), (xf, FLANGE_R), (xf + DL, FLANGE_R),
           (xf + DL, -FLANGE_R), (xf, -FLANGE_R), (xf, -D2 + 0.5), (xf - 5, -D2 + 0.5), (xf - 5, -D2), (xb, -D2),
           (xb, -39), (xf + DL - CAP['delta1'], -39), (xf + DL - CAP['delta1'], 39)]
    cap_shims(v, xh, sh, mx)
    v.hatch([pts], 135, 2.5, mx, 1, ex_rects=[(xf, SCREW_R - 4.5, xf + DL, SCREW_R + 4.5),
                                               (xf, -SCREW_R - 4.5, xf + DL, -SCREW_R + 4.5)])
    if screws:
        for my in (1, -1):
            screw8(v, xh, xf + DL, mx, my * SCREW_R)


def stakan_pts():
    go, gi = STK['groove_out'], STK['groove_in']
    D2 = BF['D'] / 2
    return [(XB_IN, RB_S), (XB_IN, RA_S), (XH_L - go['b'], RA_S), (XH_L - go['b'], RA_S - go['h']),
            (XH_L, RA_S - go['h']), (XH_L, RF_S), (uS, RF_S), (uS, D2), (uA1 + gi['b'], D2),
            (uA1 + gi['b'], D2 + gi['h']), (uA1, D2 + gi['h']), (uA1, RB_S)]


def stakan(v, mx):
    """Стакан фиксирующей опоры (рис. 8.1, а): бурт δ₁ у внутреннего торца, фланец δ₂, канавки по табл. 7.10."""
    for my in (1, -1):
        v.hatch([stakan_pts()], 135, 2.0, mx, my, ex_rects=[(XH_L, RSC8 - 4.5, uS, RSC8 + 4.5)])


def shims(v, mx):
    """Набор регулировочных прокладок под фланцем крышки (толщина < 2 мм — зачернить)."""
    for my in (1, -1):
        v.hatch([[(uS, BF['D'] / 2 - 0.5), (uC, BF['D'] / 2 - 0.5), (uC, RF_S), (uS, RF_S)]], 45, 0.35, mx, my,
                ex_rects=[(uS, RSC8 - 4.5, uC, RSC8 + 4.5)])


def cap_A_pts():
    c = CAPA
    sp, pl, s0, s1 = c['spig'], c['plate'], c['seal0'], c['seal1']
    rh, rsp, rs, rhole = c['hub_D'] / 2, c['spig_d'] / 2, SF['D'] / 2, BD[1] / 2 + 2
    return [(sp, rsp), (sp, BF['D'] / 2), (sp + 3, BF['D'] / 2), (sp + 3, BF['D'] / 2 - 0.5), (uC, BF['D'] / 2 - 0.5),
            (uC, RF_S), (uC + DLA, RF_S), (uC + DLA, rh), (s1, rh), (s1, rs), (s0, rs), (s0, rhole), (pl, rhole),
            (pl, rsp)]


def cap_A(v, mx, screws=True):
    """Сквозная крышка фиксирующей опоры: поясок поджимает наружное кольцо, манжета в ступице."""
    c = CAPA
    seal = [(c['seal0'], SF['d'] / 2), (c['seal1'], SF['d'] / 2), (c['seal1'], SF['D'] / 2), (c['seal0'], SF['D'] / 2)]
    for my in (1, -1):
        v.hatch([cap_A_pts()], 45, 2.0, mx, my, ex_rects=[(uC, RSC8 - 4.5, uC + DLA, RSC8 + 4.5)])
        v.hatch([seal], 45, 1.2, mx, my)
        v.s.hatch_rings([v.L(seal, mx, my)], 1.2, 135, outline=False)
        if screws:
            screw8(v, XH_L, uC + DLA, mx, my * RSC8)


def screw8(v, xh, xhead, mx, y):
    """Винт М8 (ГОСТ 7796-70) с пружинной шайбой 8 (ГОСТ 6402-70): крышка + прокладки + фланец стакана → корпус."""
    v.rect(xhead, y - 7, xhead + 2, y + 7, 'main', mx)
    v.rect(xhead + 2, y - 6.5, xhead + 7.5, y + 6.5, 'main', mx)
    v.line((xhead + 2, y - 3.2), (xhead + 7.5, y - 3.2), 'thin', mx)
    v.line((xhead + 2, y + 3.2), (xhead + 7.5, y + 3.2), 'thin', mx)
    for sg in (-1, 1):
        v.line((xh - 16, y + sg * 4), (xhead, y + sg * 4), 'main', mx)
        v.line((xh - 15, y + sg * 3.3), (xh - 2, y + sg * 3.3), 'thin', mx)
    v.line((xh - 16, y - 4), (xh - 16, y + 4), 'main', mx)
    v.line((xh - 19, y), (xhead + 11, y), 'axis', mx)


def nut_A(v, mx):
    """Шайба стопорная Н.39 (ГОСТ 11872-89) и гайка шлицевая М39×1,5 (ГОСТ 11871-88) — без штриховки."""
    x0 = uA_n0
    for my in (1, -1):
        v.rect(x0, LW['d1'] / 2, x0 + LW['s'], LW['D'] / 2, 'main', mx, my)
        v.rect(x0 + LW['s'], 19.5, x0 + LW['s'] + NUT['H'], NUT['D'] / 2, 'main', mx, my)
        v.line((x0 + LW['s'], NUT['D1'] / 2), (x0 + LW['s'] + NUT['H'], NUT['D1'] / 2), 'thin', mx, my)
    v.rect(x0 + 0.2, LW['l'] / 2, x0 + LW['s'] - 0.2, LW['d1'] / 2, 'main', mx)      # внутренний ус в пазу вала
    v.line((x0 + LW['s'], NUT['D'] / 2 - NUT['h']), (x0 + LW['s'] + NUT['H'], NUT['D'] / 2 - NUT['h']), 'thin', mx)


def snap_ring(v, mx=1):
    """Кольцо 40 ГОСТ 13942-86 в канавке за подшипником 308."""
    x0 = XI_F + BFL['B']
    for my in (1, -1):
        v.line((x0, RING['d1'] / 2), (x0 + RING['b'], RING['d1'] / 2), 'main', mx, my)
        v.line((x0 + RING['b'], RING['d1'] / 2), (x0 + RING['b'], BD[6] / 2), 'main', mx, my)
        v.hatch([[(x0, RING['d1'] / 2), (x0 + RING['s'], RING['d1'] / 2), (x0 + RING['s'], RING['d1'] / 2 + 4.4),
                  (x0, RING['d1'] / 2 + 4.4)]], 45, 0.35, mx, my)


def worm_shaft(v):
    """Вал-червяк без нарезки: I, II, резьба М39×1,5, III (2 подшипника), IV | VI, VII."""
    shaft(v, XF[:3], BD[:2])
    v.rect(-uA_thr, -19.5, -uA_n0, 19.5)
    for sg in (-1, 1):
        v.line((-uA_thr + 1, sg * 18.7), (-uA_n0, sg * 18.7), 'thin')
    v.rect(-uA_n0, -BD[2] / 2, XF[3], BD[2] / 2)
    v.rect(XF[3], -BD[3] / 2, XF[4], BD[3] / 2)
    shaft(v, XF[5:], BD[5:])


def unit_A(v):
    """Фиксирующая опора A (слева): стакан, 2×1027308А по схеме «X», гайка, прокладки, сквозная крышка."""
    alpha = tapered_bearing(v, uA, -1, BF, APEX_A2)
    tapered_bearing(V(v.s, v.ox - 2 * uA * v.k, v.oy, v.k), uA, 1, BF, APEX_A2)
    stakan(v, -1)
    shims(v, -1)
    nut_A(v, -1)
    cap_A(v, -1)
    return alpha


def unit_B(v):
    """Плавающая опора B (справа): 308, маслоотражатель, кольцо 40, глухая крышка с зазором."""
    ball_bearing(v, XI_F, 1, BFL, XI_F + BFL['B'] / 2)
    deflector(v, 1)
    snap_ring(v, 1)
    cap_blind(v, XO_F, XH_F, 1)


def worm_units(v):
    alpha = unit_A(v)
    unit_B(v)
    return alpha


def deflector(v, mx):
    """Маслоотражательное кольцо на Ø45 между подшипником и червяком, выступает за стенку на 2 мм."""
    x0, x1 = XB_IN - 2, XI_F
    r0, r1 = BD[3] / 2, BF['D'] / 2 - 3
    pts = [(x0, r0), (x1, r0), (x1, r1), (x1 - 2, r1), (x1 - 3, r1 - 2.2), (x1 - 4, r1), (x1 - 5, r1),
           (x1 - 6, r1 - 2.2), (x1 - 7, r1), (x0, r1)]
    for my in (1, -1):
        v.hatch([pts], 45, 1.8, mx, my)


def hex_nut(v, x, y0, y1, half, kind='main'):
    """Гайка/головка, вид сбоку: прямоугольник с линиями граней (x — ось)."""
    v.rect(x - half, y0, x + half, y1, kind)
    v.line((x - half / 2, y0), (x - half / 2, y1), 'thin')
    v.line((x + half / 2, y0), (x + half / 2, y1), 'thin')


def flange_bolt(v, x, y_top, y_bot):
    """Стяжной болт М12 фланца разъёма: головка сверху, шайба и гайка снизу."""
    hex_nut(v, x, y_top, y_top + 7.5, 10)
    v.rect(x - 11, y_bot - 2.5, x + 11, y_bot)
    hex_nut(v, x, y_bot - 12.5, y_bot - 2.5, 10)
    v.line((x - 6, y_bot - 15.5), (x - 6, y_top), 'main')
    v.line((x + 6, y_bot - 15.5), (x + 6, y_top), 'main')
    v.line((x - 6, y_bot - 15.5), (x + 6, y_bot - 15.5), 'main')
    v.line((x, y_bot - 19), (x, y_top + 11), 'axis')


def foundation_bolt(v, x, y_foot_top, y_ground, cut, depth=40, hook=1):
    """Фундаментный болт М16 (изогнутый, ГОСТ 24379.1): гайка с шайбой на лапе, нижний конец в бетоне."""
    hex_nut(v, x, y_foot_top + 3, y_foot_top + 16, 12)
    v.rect(x - 15, y_foot_top, x + 15, y_foot_top + 3)
    v.line((x - 8, y_foot_top + 16), (x - 8, y_foot_top + 21), 'main')
    v.line((x + 8, y_foot_top + 16), (x + 8, y_foot_top + 21), 'main')
    v.line((x - 8, y_foot_top + 21), (x + 8, y_foot_top + 21), 'main')
    k = 'main' if cut else 'hidden'
    v.line((x - 8, y_ground), (x - 8, y_foot_top), k)
    v.line((x + 8, y_ground), (x + 8, y_foot_top), k)
    yb = y_ground - depth
    sg = 1 if hook > 0 else -1
    v.line((x - 8 * sg, y_ground), (x - 8 * sg, yb), 'main')          # дальняя от загиба сторона
    v.line((x + 8 * sg, y_ground), (x + 8 * sg, yb + 16), 'main')     # ближняя сторона до загиба
    v.line((x - 8 * sg, yb), (x + 22 * sg, yb), 'main')
    v.line((x + 8 * sg, yb + 16), (x + 22 * sg, yb + 16), 'main')
    v.line((x + 22 * sg, yb), (x + 22 * sg, yb + 16), 'main')
    v.line((x, y_foot_top + 24), (x, yb - 3), 'axis')


def ground(v, x0, x1, y):
    """Поверхность фундамента (бетон) — тонкая линия с короткими штрихами."""
    v.line((x0, y), (x1, y), 'thin')
    x = x0 + 2
    while x < x1 - 4:
        v.line((x, y), (x + 4, y - 4), 'thin')
        x += 8


def oil_level(v, segs, y, xm, label):
    for a, b in segs:
        v.line((a, y), (b, y), 'thin')
    v.s.solid([v.P((xm - 2.2, y + 3.6)), v.P((xm + 2.2, y + 3.6)), v.P((xm, y))])
    if label:
        v.text((xm + 3, y + 1), 'ур. масла', 3)


def lug_pts(p1, p2, center, half=16, ext=26, rr=16):
    """Проушина на стенке p1-p2 крышки: точки контура (вставляются между p1 и p2) и центр отверстия."""
    t = unit((p2[0] - p1[0], p2[1] - p1[1]))
    M = ((p1[0] + p2[0]) / 2, (p1[1] + p2[1]) / 2)
    n = (-t[1], t[0])
    if n[0] * (M[0] - center[0]) + n[1] * (M[1] - center[1]) < 0:
        n = (-n[0], -n[1])
    C = (M[0] + n[0] * ext, M[1] + n[1] * ext)
    a_m = degrees(atan2(-t[1], -t[0]))
    a_p = degrees(atan2(t[1], t[0]))
    a_n = degrees(atan2(n[1], n[0]))
    # дуга от -t через n к +t
    def norm(a):
        return (a - a_m) % 360
    sweep = norm(a_p)
    if not (norm(a_n) < sweep):
        sweep -= 360
    arc = arcpts(C, rr, a_m, a_m + sweep, 16)
    pts = [(M[0] - t[0] * half, M[1] - t[1] * half)] + arc + [(M[0] + t[0] * half, M[1] + t[1] * half)]
    return pts, C


# ------------------------------------------------------------------ вид 1: разрез по оси червяка
def view_fast(s, ox, oy, mode):
    v = V(s, ox, oy)
    wc = (0, AW)                                       # центр колеса
    # корпус: основание (штриховка 45°), крышка (135°)
    th0 = degrees(atan2(-sqrt(RIN ** 2 - XB_IN ** 2), XB_IN))
    arc_boss = arcpts(wc, RIN, 0, th0, 20)             # от (RIN, AW) вниз до торца бобышки
    base_up_r = [(XB_IN, BF['D'] / 2), (XH_F, BF['D'] / 2), (XH_F, AW - FL_T), (FL_X, AW - FL_T), (FL_X, AW)] + \
        arc_boss
    base_up_l = [(XB_IN, RA_S), (XH_L, RA_S), (XH_L, AW - FL_T), (FL_X, AW - FL_T), (FL_X, AW)] + arc_boss
    base_low = [(-XH_L, Y_BOT), (XH_F, Y_BOT), (XH_F, -BF['D'] / 2), (XB_IN, -BF['D'] / 2), (XB_IN, Y_BOSS),
                (RIN, Y_BOSS), (RIN, Y_BOT_IN), (-RIN, Y_BOT_IN), (-RIN, Y_BOSS), (-XB_IN, Y_BOSS),
                (-XB_IN, -RA_S), (-XH_L, -RA_S)]
    ex_bolt = [(BOLT_X - 6, AW - FL_T, BOLT_X + 6, AW + FL_T), (-BOLT_X - 6, AW - FL_T, -BOLT_X + 6, AW + FL_T)]
    ex_scr = screw_holes(XH_F)
    ex_scr8 = [(XH_L - 16, RSC8 - 4, XH_L, RSC8 + 4)]
    v.hatch([base_up_r], 45, 3, 1, ex_rects=ex_scr + ex_bolt)
    v.hatch([base_up_l], 45, 3, -1, ex_rects=ex_scr8 + ex_bolt)
    v.hatch([base_low], 45, 3, ex_rects=ex_scr + [(-XH_L, -RSC8 - 4, -XH_L + 16, -RSC8 + 4)])
    # крышка корпуса с проушинами
    p_r1, p_r2 = (ROUT, AW + ROUT * K8), (ROUT * K8, AW + ROUT)
    lug_r, c_r = lug_pts(p_r1, p_r2, wc)
    lug_l = [(-x, y) for x, y in reversed(lug_r)]
    c_l = (-c_r[0], c_r[1])
    cover = [(-FL_X, AW), (-FL_X, AW + FL_T), (-ROUT, AW + FL_T), (-ROUT, AW + ROUT * K8)] + lug_l + \
        [(-ROUT * K8, AW + ROUT), (ROUT * K8, AW + ROUT)] + list(reversed(lug_r)) + \
        [(ROUT, AW + ROUT * K8), (ROUT, AW + FL_T), (FL_X, AW + FL_T), (FL_X, AW), (RIN, AW),
         (RIN, AW + RIN * K8), (RIN * K8, AW + RIN), (-RIN * K8, AW + RIN), (-RIN, AW + RIN * K8), (-RIN, AW)]
    holes = [arcpts(c, 8, 0, 360, 24)[:-1] for c in (c_r, c_l)]
    v.hatch([cover] + holes, 135, 3, ex_rects=ex_bolt)
    for x in (BOLT_X, -BOLT_X):
        flange_bolt(v, x, AW + FL_T, AW - FL_T)
    # лапы и фундаментные болты (лапы за плоскостью разреза — видимый контур)
    for mx, xh in ((1, XH_F), (-1, XH_L)):
        v.rect(xh, Y_BOT, FOOT_X, Y_BOT + FOOT_T, 'main', mx)
    for x, hk in ((FBOLT_X1, 1), (-FBOLT_X1, -1)):
        foundation_bolt(v, x, Y_BOT + FOOT_T, Y_BOT, False, 35, hk)
    ground(v, -FOOT_X - 25, FOOT_X + 25, Y_BOT)
    # вал-червяк
    worm_shaft(v)
    h = B1 / 2
    c = RA1 - RF1
    v.poly([(-h, -RF1), (-h + c, -RA1), (h - c, -RA1), (h, -RF1), (h, RF1), (h - c, RA1), (-h + c, RA1), (-h, RF1)])
    for sg in (-1, 1):
        v.line((-h, sg * RF1), (h, sg * RF1), 'thin')
        v.line((-h - 4, sg * RP1), (h + 4, sg * RP1), 'axis')
    # опоры: A — стакан с 2×1027308А, B — плавающий 308
    alpha_f = worm_units(v)
    # колесо (вид): окружности, скрытые за червяком участки не показаны
    for r, kind in ((RAM, 'main'), (G['da2'] / 2, 'main'), (G['d2'] / 2, 'axis'), (G['d2'] / 2 - 1.2 * 6.3, 'main')):
        if AW - r < RA1:
            a = degrees(asin(min(h / r, 1)))
            v.arc(wc, r, -90 + a, 270 - a, kind)
        else:
            v.circle(wc, r, kind)
    v.circle(wc, G['d_hub'] / 2, 'main')
    rb = TD[3] / 2
    kb = G['key']['b'] / 2
    a_k = degrees(asin(kb / rb))
    v.arc(wc, rb, 90 + a_k, 450 - a_k)
    yk = AW + sqrt(rb ** 2 - kb ** 2)
    v.poly([(-kb, yk), (-kb, AW + rb + G['key']['t2']), (kb, AW + rb + G['key']['t2']), (kb, yk)], closed=False)
    # уровень масла
    xw = h - (abs(OIL_Y) - RF1)
    oil_level(v, [(-XB_IN, -xw), (xw, XB_IN)], OIL_Y, -70, True)
    # осевые
    v.line((XF0 - 10, 0), (XH_F + DL + 20, 0), 'axis')
    v.line((-RIN - 30, AW), (RIN + 30, AW), 'axis')
    v.line((0, -RIN + AW - 25), (0, AW + ROUT + 15), 'axis')
    for c_ in (c_r, c_l):
        v.line((c_[0] - 12, c_[1]), (c_[0] + 12, c_[1]), 'axis')
        v.line((c_[0], c_[1] - 12), (c_[0], c_[1] + 12), 'axis')

    # ---------------- размеры
    if mode == 'final':
        v.hdim(-RAM, RAM, AW + ROUT + 20, f'⌀{fmt(G["dam2"])}', AW, AW)
        v.vdim(AW + RAM, AW + RIN, -18, str(GAP), 0, 0, size=3)
        v.hdim(-ROUT, -RIN, AW + 45, str(WALL), AW + 45, AW + 45, size=3)
        v.adim(_on(wc, RAM, -150), _on(wc, RIN, -150), str(GAP), 0, 3)
        for i, (x0, x1, d) in enumerate(zip(XF[:-1], XF[1:], BD)):
            xm = (x0 + x1) / 2 if i != 4 else 22
            v.vdim(-d / 2, d / 2, xm, f'⌀{fmt(d)}', size=3.5)
        v.vdim(-RF1, RF1, -14, f'⌀{fmt(G["df1"])}', size=3)
        v.vdim(-RA_S, RA_S, -XB_IN + 4, f'⌀{STK["Da"]}', size=3)
        v.vdim(-BF['D'] / 2, BF['D'] / 2, XO_F - 1, '⌀90', size=3)
        xc = (XF[0] + XF[1]) / 2
        yd = Y_BOT - 60
        for x0, x1, t in ((xc, -uA, fmt(R['a_fast'])), (-uA, 0, fmt(R['lA_f'])), (0, uB, fmt(R['lB_f']))):
            v.hdim(x0, x1, yd, t, 0 if x0 != xc else -BD[0] / 2, 0)
        v.hdim(-h, h, -RA1 - 12, str(B1), -RA1, -RA1)
        v.vdim(0, AW, XH_F + DL + 30, f'aw = {AW}', 0, AW, left=False)
        v.angdim((-APEX_A2, 0), 16, 90, 90 + alpha_f, f'{alpha_f:.0f}°', 3)
    else:
        build_dims_fast(v, alpha_f, c_r, xw)
    return v


def _on(c, r, ang):
    return (c[0] + r * cos(radians(ang)), c[1] + r * sin(radians(ang)))


def build_dims_fast(v, alpha_f, c_r, xw):
    h = B1 / 2
    # корпус по ширине
    for k, (x0, x1, ref) in enumerate(((-RIN, RIN, Y_BOT_IN), (-XB_IN, XB_IN, Y_BOSS), (-XH_L, XH_F, Y_BOT),
                                       (-FOOT_X, FOOT_X, Y_BOT))):
        v.hdim(x0, x1, Y_BOT - 14 - 9 * k, fmt(x1 - x0), ref, ref, size=3)
    v.hdim(-XH_L, 0, Y_BOT - 70, fmt(XH_L) + ' (под стакан)', None, 0, size=3)
    v.hdim(0, XH_F, Y_BOT - 70, fmt(XH_F), None, None, size=3)
    v.hdim(-FBOLT_X1, FBOLT_X1, Y_BOT - 50, fmt(2 * FBOLT_X1) + ' (фунд. болты)', Y_BOT - 35, Y_BOT - 35, size=3)
    v.hdim(-BOLT_X, BOLT_X, AW + FL_T + 22, fmt(2 * BOLT_X) + ' (болты М12)', AW + FL_T + 7.5, AW + FL_T + 7.5, size=3)
    v.hdim(-FL_X, FL_X, AW + FL_T + 34, fmt(2 * FL_X) + ' фланец', AW + FL_T, AW + FL_T, size=3)
    v.hdim(-RIN * K8, RIN * K8, AW + RIN - 10, fmt(2 * RIN * K8), AW + RIN, AW + RIN, above=False, size=3)
    v.hdim(-ROUT * K8, ROUT * K8, AW + ROUT + 12, fmt(2 * ROUT * K8), AW + ROUT, AW + ROUT, size=3)
    # высоты от оси червяка (справа)
    xr = FOOT_X + 60
    ys = [(Y_BOT, 'низ корпуса'), (Y_BOT_IN, 'дно ванны'), (Y_BOSS, 'низ бобышек'), (OIL_Y, 'уровень масла'),
          (AW - FL_T, 'низ фланца'), (AW, 'разъём = ось колеса'), (AW + FL_T, 'верх фланца'),
          (AW + RIN * K8, 'начало среза 45° (внутр.)'), (AW + RIN, 'потолок'), (AW + ROUT, 'верх крышки')]
    for k, (y, t) in enumerate(ys):
        v.vdim(0, y, xr + 8 * k, fmt(y), None, FOOT_X if abs(y) < 100 else ROUT, left=False, size=2.8)
    for k, (y, t) in enumerate(ys):
        v.text((xr + 88, AW + ROUT - 6 * k), f'{fmt(y)} — {t}', 3)
    v.text((xr + 88, AW + ROUT + 8), 'Высоты от оси червяка:', 3)
    # бобышка над подшипником: дуга R от центра колеса, зазор 10
    v.adim(_on((0, AW), RAM, -145), _on((0, AW), RIN, -145), str(GAP), 0, 3)
    v.leader(_on((0, AW), RIN, -160), (-RIN - 40, 70), f'дуга R{fmt(RIN)} от центра колеса (зазор {GAP})', 3)
    v.leader((XB_IN, 47), (150, 86), f'торец бобышки ±{fmt(XB_IN)}', 3)
    # колесо
    v.hdim(-RAM, RAM, AW + ROUT + 26, f'⌀{fmt(G["dam2"])}', AW, AW, size=3)
    v.vdim(0, AW, -RIN - 45, f'aw = {AW}', 0, AW, size=3.5)
    # вал и подшипники
    xs = XF
    for i in range(7):
        v.hdim(xs[i], xs[i + 1], -RA1 - 18 - (8 if i % 2 else 0), fmt(BL[i]), -BD[i] / 2, -BD[i] / 2, size=3)
    for i, (x0, x1, d) in enumerate(zip(XF[:-1], XF[1:], BD)):
        if i == 4:
            continue
        v.vdim(-d / 2, d / 2, (x0 + x1) / 2, f'⌀{fmt(d)}', size=3)
    v.vdim(-RA1, RA1, 0, f'⌀{fmt(G["da1"])}', size=3)
    v.hdim(XO_F, XH_F, 72, f'{N_ + H_}', 45, None, size=3)
    v.hdim(XH_F, XH_F + DL, 80, f'{DL}', FLANGE_R, FLANGE_R, size=3)
    v.vdim(-FLANGE_R, FLANGE_R, XH_F + DL + 12, f'⌀{fmt(2 * FLANGE_R)}', XH_F + DL, XH_F + DL, left=False, size=3)
    v.vdim(-SCREW_R, SCREW_R, XH_F + DL + 22, f'⌀{fmt(2 * SCREW_R)} (винты М8)', None, None, left=False, size=3)
    v.angdim((-APEX_A2, 0), 24, 90, 90 + alpha_f, f'{alpha_f:.0f}°', 3)
    v.leader((-uA, 0), (-215, 40), f'реакция A: середина комплекта, {fmt(uA)} от середины червяка', 3)
    v.leader((uB, 0), (150, 73), f'реакция B: середина 308, {fmt(uB)} от середины червяка', 3)
    v.leader((XB_IN + 2, 40), (150, 99), 'маслоотражатель', 3)
    v.leader((115, 42), (150, 112), f'подшипник {BFL["name"]} — плавающая опора B', 3)
    v.leader((-(uA + 12), 42), (-215, 95), f'2 × {BF["name"]} — фиксирующая опора A', 3)
    v.leader((-(XB_IN + 5), 50), (-235, 150), 'стакан СЧ15 (⌀106 H7/k6), лист «Опоры червяка»', 3)
    v.leader((-(uS + 0.7), 60), (-235, 165), f'прокладки {fmt(R["shim_s"])} мм', 3)
    v.leader((-(CAPA['seal0'] + 5), 25), (-215, 110), f'манжета {SF["d"]}×{SF["D"]}×{SF["h"]}', 3)
    v.leader((-(uA_n0 + 7), 25), (-230, 80), f'гайка {NUT["name"]} + шайба стопорная', 3)
    v.leader((-(uC + DLA + 5), RSC8 + 4), (-230, 125), 'винт М8 (4 шт.) через крышку и стакан', 3)
    v.leader((XH_F + DL + 5, SCREW_R + 4), (150, 125), 'винт М8 с пружинной шайбой (4 шт.)', 3)
    v.leader((BOLT_X, AW + FL_T + 4), (BOLT_X + 25, AW + 60), 'болт М12 + гайка + шайба', 3)
    v.leader((c_r[0], c_r[1] + 8), (c_r[0] + 25, c_r[1] + 30), 'проушина, отв. ⌀16', 3)
    v.leader((FBOLT_X1, Y_BOT - 20), (FOOT_X + 10, Y_BOT - 45), 'фундаментный болт М16', 3)
    v.text((-RIN, Y_BOT_IN + 3), 'Корпус: δ = 8, зазор до колеса 10, основание — штриховка 45°, крышка — 135°', 3)


# ------------------------------------------------------------------ вид 2: разрез по оси колеса
def view_slow(s, ox, oy, mode):
    v = V(s, ox, oy)
    yw = -AW                                           # ось червяка
    worm = (0, yw, RA1)
    # корпус
    base = [(-105, yw + Y_BOT), (105, yw + Y_BOT), (105, yw + Y_BOT + FOOT_T), (SIDE2, yw + Y_BOT + FOOT_T),
            (SIDE2, -BOSS2), (XH_S, -BOSS2), (XH_S, -BS['D'] / 2), (XI_S, -BS['D'] / 2), (XI_S, yw + Y_BOT_IN),
            (-XI_S, yw + Y_BOT_IN), (-XI_S, -BS['D'] / 2), (-XH_S, -BS['D'] / 2), (-XH_S, -BOSS2),
            (-SIDE2, -BOSS2), (-SIDE2, yw + Y_BOT + FOOT_T), (-105, yw + Y_BOT + FOOT_T)]
    lid = [(-XH_S, BS['D'] / 2), (-XI_S, BS['D'] / 2), (-XI_S, RIN), (XI_S, RIN), (XI_S, BS['D'] / 2),
           (XH_S, BS['D'] / 2), (XH_S, BOSS2), (SIDE2, BOSS2), (SIDE2, ROUT), (-SIDE2, ROUT), (-SIDE2, BOSS2),
           (-XH_S, BOSS2)]
    scr = screw_holes(XH_S)
    scr += [(-r[2], r[1], -r[0], r[3]) for r in scr]
    y_plug = yw + Y_BOT_IN + 15
    ex_f = [(x - 8.5, yw + Y_BOT, x + 8.5, yw + Y_BOT + FOOT_T) for x in (FBOLT_X2, -FBOLT_X2)]
    ex_plug = [(XI_S, y_plug - 8, SIDE2, y_plug + 8)]
    v.hatch([base], 45, 3, ex_rects=[r for r in scr if r[1] < 0] + ex_f + ex_plug)
    v.hatch([lid], 135, 3, ex_rects=[r for r in scr if r[1] > 0])
    # сливная пробка М16×1,5
    v.rect(XI_S, y_plug - 8, SIDE2, y_plug + 8)
    v.line((XI_S + 1, y_plug - 7), (SIDE2, y_plug - 7), 'thin')
    v.line((XI_S + 1, y_plug + 7), (SIDE2, y_plug + 7), 'thin')
    v.rect(SIDE2, y_plug - 11, SIDE2 + 2, y_plug + 11)
    hex_v = [(SIDE2 + 2, y_plug - 9.5), (SIDE2 + 12, y_plug - 9.5), (SIDE2 + 12, y_plug + 9.5), (SIDE2 + 2, y_plug + 9.5)]
    v.poly(hex_v)
    v.line((SIDE2 + 2, y_plug - 4.75), (SIDE2 + 12, y_plug - 4.75), 'thin')
    v.line((SIDE2 + 2, y_plug + 4.75), (SIDE2 + 12, y_plug + 4.75), 'thin')
    v.line((XI_S - 4, y_plug), (SIDE2 + 16, y_plug), 'axis')
    for x, hk in ((FBOLT_X2, 1), (-FBOLT_X2, -1)):
        foundation_bolt(v, x, yw + Y_BOT + FOOT_T, yw + Y_BOT, True, 35, hk)
    ground(v, -130, 130, yw + Y_BOT)
    # вал
    xs = [XS0]
    for L in TL:
        xs.append(xs[-1] + L)
    shaft(v, xs, TD)
    # колесо: стальной центр (45°) и бронзовый венец (135°)
    kb = G['key']
    rh, rb = G['d_hub'] / 2, TD[3] / 2
    hb = G['b2'] / 2
    rim_in, crown_in = 80, 92
    center = [(-LH / 2, rb), (LH / 2, rb), (LH / 2, rh), (7, rh), (7, rim_in), (hb, rim_in), (hb, crown_in),
              (-hb, crown_in), (-hb, rim_in), (-7, rim_in), (-7, rh), (-LH / 2, rh)]
    key_ex = [(-G['l_key'] / 2, rb - 0.1, G['l_key'] / 2, rb + kb['t2'])]
    r_thr = AW - G['da2'] / 2
    xa = sqrt(r_thr ** 2 - (AW - RAM) ** 2)
    a0 = degrees(atan2(RAM - AW, -xa))
    a1 = degrees(atan2(RAM - AW, xa))
    thr = arcpts((0, AW), r_thr, a0, a1, 16)
    crown = [(-hb, crown_in), (hb, crown_in), (hb, RAM - 3), (hb - 3, RAM)] + list(reversed(thr)) + \
        [(-hb + 3, RAM), (-hb, RAM - 3)]
    for my in (1, -1):
        v.hatch([center], 45, 2.5, 1, my, ex_rects=key_ex if my == 1 else ())
        v.hatch([crown], 135, 1.6, 1, my, ex_circles=[worm] if my == -1 else (),
                outline_ex=[worm] if my == -1 else ())
    # шпонка (в продольном разрезе не штрихуется)
    v.rect(-G['l_key'] / 2, rb - kb['t1'] + 0.0, G['l_key'] / 2, rb - kb['t1'] + kb['h'])
    v.line((0, -RAM - 4), (0, RAM + 4), 'axis')
    v.line((-hb - 4, G['d2'] / 2), (hb + 4, G['d2'] / 2), 'axis')
    v.line((-hb - 4, -G['d2'] / 2), (hb + 4, -G['d2'] / 2), 'axis')
    # червяк в сечении
    v.hatch([arcpts((0, yw), RA1, 0, 360, 48)[:-1]], 45, 2.0)
    v.circle((0, yw), RF1, 'thin')
    v.circle((0, yw), RP1, 'axis')
    v.line((-RA1 - 12, yw), (RA1 + 12, yw), 'axis')
    v.line((0, yw - RA1 - 12), (0, yw + RA1 + 12), 'axis')
    # подшипники, втулка, крышки
    alpha_s = 0
    for mx in (1, -1):
        alpha_s = ball_bearing(v, XI_S, mx, BS, APEX_S)
    for my in (1, -1):
        v.hatch([[(-XI_S, rb), (-LH / 2, rb), (-LH / 2, rb + 4.5), (-XI_S, rb + 4.5)]], 45, 1.2, 1, my)
    cap_through(v, XO_S, XH_S, -1, SS, TD[1] / 2 + 1, SHIM)
    cap_blind(v, XO_S, XH_S, 1, SHIM)
    # уровень масла
    xo = sqrt(RA1 ** 2 - (OIL_Y) ** 2)
    oil_level(v, [(-XI_S, -xo), (xo, XI_S)], yw + OIL_Y, -32, True)
    v.line((XS0 - 10, 0), (XH_S + DL + 20, 0), 'axis')

    if mode == 'final':
        xc = (xs[0] + xs[1]) / 2
        yd = ROUT + 30
        for x0, x1, t in ((xc, -APEX_S, fmt(R['a_slow'])), (-APEX_S, 0, fmt(R['b_slow'])), (0, APEX_S, fmt(R['b_slow']))):
            v.hdim(x0, x1, yd, t, 0 if x0 != xc else TD[0] / 2, 0)
        for i, (x0, x1, d) in enumerate(zip(xs[:-1], xs[1:], TD)):
            if i in (4, 5):
                continue
            xm = {3: 14, 2: -40}.get(i, (x0 + x1) / 2)
            v.vdim(-d / 2, d / 2, xm, f'⌀{fmt(d)}', size=3.5)
        v.vdim(-rh, rh, -LH / 2 + 4, f'⌀{G["d_hub"]}', size=3)
        v.vdim(-BS['D'] / 2, BS['D'] / 2, -XO_S + 4, '⌀90', size=3)
        v.hdim(-hb, hb, RAM + 22, str(G['b2']), RAM, RAM)
        v.hdim(-LH / 2, LH / 2, rh + 8, str(LH), rh, rh, size=3)
        v.hdim(-XI_S, -LH / 2, -rb - 14, str(GAP), -rb, -rb, size=3)
        v.hdim(LH / 2, XI_S, -rb - 14, str(GAP), -rb, -rb, size=3)
        v.vdim(RAM, RIN, hb + 8, str(GAP), hb, hb, left=False, size=3)
        v.hdim(XI_S, SIDE2, ROUT + 12, str(WALL), ROUT, ROUT, size=3)
        v.vdim(yw, 0, -SIDE2 - 70, str(AW), yw, 0)
        v.angdim((APEX_S, 0), 18, 90 - alpha_s, 90, f'{alpha_s:.0f}°', 3)
    else:
        build_dims_slow(v, xs, alpha_s, y_plug)
    return v


def build_dims_slow(v, xs, alpha_s, y_plug):
    yw = -AW
    rh, rb = G['d_hub'] / 2, TD[3] / 2
    for i in range(7):
        v.hdim(xs[i], xs[i + 1], -BS['D'] / 2 - 30 - (8 if i % 2 else 0), fmt(TL[i]), -TD[i] / 2, -TD[i] / 2, size=3)
    for i, (x0, x1, d) in enumerate(zip(xs[:-1], xs[1:], TD)):
        if i in (4, 5):
            continue
        v.vdim(-d / 2, d / 2, (x0 + x1) / 2 if i != 3 else 14, f'⌀{fmt(d)}', size=3)
    v.leader((xs[4] + 2, TD[4] / 2), (xs[4] + 30, 60), f'бурт ⌀{TD[4]} и заплечик ⌀{TD[5]}, по 5', 3)
    v.hdim(-XI_S, XI_S, RIN - 10, fmt(2 * XI_S), RIN, RIN, above=False, size=3)
    v.hdim(-SIDE2, SIDE2, ROUT + 10, fmt(2 * SIDE2), ROUT, ROUT, size=3)
    v.hdim(-XH_S, XH_S, BOSS2 + 30, fmt(2 * XH_S), BOSS2, BOSS2, size=3)
    v.hdim(-105, 105, yw + Y_BOT - 50, '210 (лапы)', yw + Y_BOT, yw + Y_BOT, size=3)
    v.hdim(-FBOLT_X2, FBOLT_X2, yw + Y_BOT - 62, fmt(2 * FBOLT_X2) + ' (фунд. болты)', yw + Y_BOT - 35,
           yw + Y_BOT - 35, size=3)
    xr = 130
    lv = ((yw + Y_BOT, 'низ корпуса'), (yw + Y_BOT_IN, 'дно ванны'), (y_plug, 'ось сливной пробки'),
          (yw + OIL_Y, 'уровень масла'), (yw, 'ось червяка'), (-BOSS2, 'низ бобышек'), (BOSS2, 'верх бобышек'),
          (RIN, 'потолок'), (ROUT, 'верх крышки'))
    for k, (y, t) in enumerate(lv):
        v.vdim(0, y, xr + 8 * k, fmt(y), None, 105 if y < -BOSS2 else XH_S, left=False, size=2.8)
    v.text((xr + 80, ROUT + 8), 'Высоты от оси колеса:', 3)
    for k, (y, t) in enumerate(lv):
        v.text((xr + 80, ROUT - 6 * k), f'{fmt(y)} — {t}', 3)
    v.vdim(-G['dam2'] / 2, G['dam2'] / 2, -40, f'⌀{fmt(G["dam2"])}', size=3)
    v.vdim(-G['da2'] / 2, G['da2'] / 2, -33, f'⌀{fmt(G["da2"])}', size=3)
    v.vdim(-92, 92, -18, '⌀184 венец', size=3)
    v.vdim(-80, 80, 22, '⌀160', size=3)
    v.vdim(-rh, rh, LH / 2 - 4, f'⌀{G["d_hub"]}', size=3)
    v.hdim(-7, 7, 70, '14', None, None, size=3)
    v.hdim(-G['b2'] / 2, G['b2'] / 2, RAM + 18, str(G['b2']), RAM, RAM, size=3)
    v.hdim(-LH / 2, LH / 2, rh + 8, str(LH), rh, rh, size=3)
    v.hdim(-XI_S, -LH / 2, -rb - 14, str(GAP), -rb, -rb, size=3)
    v.vdim(RAM, RIN, 34, str(GAP), G['b2'] / 2, G['b2'] / 2, left=False, size=3)
    v.angdim((APEX_S, 0), 26, 90 - alpha_s, 90, f'{alpha_s:.0f}°', 3)
    v.hdim(XO_S, XH_S, 60, f'{N_ + H_}', BS['D'] / 2, None, size=3)
    v.leader((-40, rb + 3), (-120, 95), 'втулка 10 мм (⌀50/⌀59)', 3)
    v.leader((55, 41), (90, 115), f'подшипник {BS["name"]}', 3)
    v.leader((-XH_S - 3, 25), (-150, 115), f'манжета {SS["d"]}×{SS["D"]}×{SS["h"]}', 3)
    v.leader((XH_S + SHIM / 2, 58), (95, 100), f'прокладки {fmt(SHIM)} — регулировка зазора 36210', 3)
    v.leader((-XH_S - SHIM / 2, 58), (-150, 100), f'прокладки {fmt(SHIM)}', 3)
    v.vdim(-FLANGE_R, FLANGE_R, XH_S + SHIM + DL + 14, f'⌀{fmt(2 * FLANGE_R)}', XH_S + SHIM + DL, XH_S + SHIM + DL,
           left=False, size=3)
    v.vdim(-SCREW_R, SCREW_R, XH_S + SHIM + DL + 24, f'⌀{fmt(2 * SCREW_R)} (4 винта М8)', None, None, left=False,
           size=3)
    v.leader((0, rb + 2), (-90, 135), f'шпонка {G["key"]["b"]}×{G["key"]["h"]}×{G["l_key"]}', 3)
    v.leader((SIDE2 + 8, y_plug + 9), (80, y_plug + 40), 'пробка сливная М16×1,5', 3)
    v.leader((0, yw - RA1 + 3), (-100, yw - 60), 'червяк в сечении', 3)


# ------------------------------------------------------------------ рамка и основная надпись
def frame(s, title, scale='1:1'):
    W, H = s.w, s.h
    s.rect(20, 5, W - 5, H - 5)
    # графа 26 (повёрнутая) — левый верхний угол
    s.rect(20, H - 19, 90, H - 5)
    # дополнительные графы слева
    s.rect(8, 5, 20, 292, 'main')
    for y in (35, 60, 95, 120, 145, 180, 205, 237, 262, 292):
        s.line((8, y), (20, y), 'main')
    s.line((13, 5), (13, 292), 'main')
    for y, t in ((20, 'Инв. № подл.'), (47.5, 'Подп. и дата'), (77.5, 'Взам. инв. №'), (107.5, 'Инв. № дубл.'),
                 (132.5, 'Подп. и дата'), (220, 'Справ. №'), (249.5, 'Перв. примен.')):
        s.text((10.5, y), t, 2.5, 90, 'center', 'center')
    # основная надпись 185 × 55 (ГОСТ 2.104, форма 1)
    x0, y0 = W - 5 - 185, 5
    s.rect(x0, y0, W - 5, y0 + 55)
    xs = [x0 + 7, x0 + 17, x0 + 40, x0 + 55, x0 + 65]
    for x in xs:
        s.line((x, y0 + 30), (x, y0 + 55) if x not in (x0 + 17,) else (x, y0 + 55), 'main')
    for x in (x0 + 17, x0 + 40, x0 + 55, x0 + 65):
        s.line((x, y0), (x, y0 + 30), 'main')
    s.line((x0 + 65, y0), (x0 + 65, y0 + 55), 'main')
    for k in range(1, 11):
        y = y0 + 5 * k
        s.line((x0, y), (x0 + 65, y), 'main' if k in (6, 7) else 'thin')
    s.line((x0 + 65, y0 + 40), (W - 5, y0 + 40), 'main')
    s.line((x0 + 65, y0 + 15), (W - 5, y0 + 15), 'main')
    s.line((x0 + 135, y0 + 15), (x0 + 135, y0 + 40), 'main')
    s.line((x0 + 135, y0 + 35), (W - 5, y0 + 35), 'main')
    s.line((x0 + 135, y0 + 20), (W - 5, y0 + 20), 'main')
    for x in (x0 + 140, x0 + 145, x0 + 150, x0 + 167):
        s.line((x, y0 + 20), (x, y0 + 35) if x != x0 + 150 else (x, y0 + 40), 'thin' if x in (x0 + 140, x0 + 145) else 'main')
    s.line((x0 + 150, y0 + 15), (x0 + 150, y0 + 20), 'main')
    s.line((x0 + 155, y0 + 15), (x0 + 155, y0 + 20), 'main')
    for t, x in (('Изм.', x0 + 3.5), ('Лист', x0 + 12), ('№ докум.', x0 + 28.5), ('Подп.', x0 + 47.5), ('Дата', x0 + 60)):
        s.text((x, y0 + 31), t, 2.5, 0, 'center', 'bottom')
    for k, t in enumerate(('Разраб.', 'Пров.', 'Т. контр.', '', 'Н. контр.', 'Утв.')):
        s.text((x0 + 1, y0 + 26 - 5 * k), t, 2.5, 0, 'left', 'bottom')
    s.text((x0 + 18, y0 + 26), 'Власов М.Г.', 2.5)
    s.text((x0 + 100, y0 + 47.5), 'ПМ.2км.00.00.000 Э', 5, 0, 'center', 'center')
    s.text((x0 + 100, y0 + 27.5), title, 4.5, 0, 'center', 'center')
    for t, x in (('Лит.', x0 + 142.5), ('Масса', x0 + 158.5), ('Масштаб', x0 + 175)):
        s.text((x, y0 + 36), t, 2.5, 0, 'center', 'bottom')
    s.text((x0 + 175, y0 + 26), scale, 3.5, 0, 'center', 'center')
    s.text((x0 + 137, y0 + 16), 'Лист 1', 2.5)
    s.text((x0 + 157, y0 + 16), 'Листов 1', 2.5)
    s.text((x0 + 150, y0 + 7.5), 'НИУ «МЭИ», гр. ТФ-07-24', 3, 0, 'center', 'center')
    s.text((W - 60, 1.5), 'Копировал', 2.5)
    s.text((W - 30, 1.5), 'Формат А1', 2.5)


def a1_sheet(mode):
    s = Sheet(841, 594, color='k')
    s.italic = True
    view_fast(s, 245, 205, mode)
    view_slow(s, 640, 205 + AW, mode)
    frame(s, 'Редуктор червячный\nЭскиз')
    return s


def build_pages():
    """Лист для построения: два А1 (М 1:1) — разрез по оси червяка и разрез по оси колеса."""
    pages = []
    for k, (fn, ox, oy, t) in enumerate(((view_fast, 330, 205, 'Лист 1 из 2 — разрез по оси червяка (вид слева на эскизе)'),
                                         (view_slow, 420, 330, 'Лист 2 из 2 — разрез по оси колеса (вид справа на эскизе)'))):
        s = Sheet(841, 594, grid=True, color=PENCIL)
        s.italic = True
        s.dimcolor = DIMC
        fn(s, ox, oy, 'build')
        s.text((12, 8), 'Эскиз червячного редуктора для построения, М 1:1, размеры в мм. ' + t, 4, kind='text')
        pages.append(s)
    return pages


# ------------------------------------------------------------------ лист отдельных элементов
def elements_sheet():
    s = Sheet(841, 594, grid=True, color=PENCIL)
    s.italic = True
    s.dimcolor = DIMC
    names = ['I', 'II', 'III', 'IV', 'V', 'VI', 'VII']
    s.text((25, 578), 'Отдельные элементы редуктора с размерами, М 1:1 (мм)', 6)

    # 1–2. валы
    def shaft_draw(x0, yc, d, l, title, notes, worm=False):
        xs = [x0]
        for L in l:
            xs.append(xs[-1] + L)
        for i in range(7):
            r = d[i] / 2
            if worm and i == 4:
                rf = G['df1'] / 2
                c = r - rf
                s.poly([(xs[4], yc - rf), (xs[4] + c, yc - r), (xs[5] - c, yc - r), (xs[5], yc - rf),
                        (xs[5], yc + rf), (xs[5] - c, yc + r), (xs[4] + c, yc + r), (xs[4], yc + rf)])
                s.line((xs[4], yc + rf), (xs[5], yc + rf), 'thin')
                s.line((xs[4], yc - rf), (xs[5], yc - rf), 'thin')
            else:
                s.rect(xs[i], yc - r, xs[i + 1], yc + r)
            s.text(((xs[i] + xs[i + 1]) / 2, yc + d[i] / 2 + 1), names[i], 3, 0, 'center', 'bottom')
        s.line((x0 - 8, yc), (xs[-1] + 8, yc), 'axis')
        ybot = yc - max(d) / 2 - 10
        for i in range(7):
            s.hdim(xs[i], xs[i + 1], ybot, fmt(l[i]), ref0=yc - d[i] / 2, ref1=yc - d[i] / 2, size=3)
        s.hdim(xs[0], xs[-1], ybot - 10, f'L = {fmt(sum(l))}', ref0=yc - d[0] / 2, ref1=yc - d[-1] / 2, size=3)
        for i in range(7):
            xm = (xs[i] + xs[i + 1]) / 2
            if l[i] >= 12:
                s.vdim(yc - d[i] / 2, yc + d[i] / 2, xm, f'⌀{fmt(d[i])}', size=3)
            else:
                s.leader((xm, yc + d[i] / 2), (xm + 8, yc + max(d) / 2 + 5 + (6 if i == 5 else 0)), f'⌀{fmt(d[i])}', 3)
        s.text((x0, yc + max(d) / 2 + 22), title, 4.5)
        for k, t in enumerate(notes):
            s.text((x0, yc + max(d) / 2 + 16 - 4.5 * k), t, 2.8)
        return xs

    shaft_draw(35, 470, BD, BL, '1. Вал-червяк',
               ['I — полумуфта «Гурифлекс»; II — манжета 36×58×10; III — 2×1027308А (46) + резьба М39×1,5 (13);',
                'IV, VI — ⌀45; V — червяк da1 = 75,6, df1 = 47,88; VII — 308 + канавка кольца 40 (⌀37,5×1,9)'],
               worm=True)
    xs = shaft_draw(35, 330, TD, TL, '2. Тихоходный вал',
                    ['I — полумуфта (M = 46,5); II — манжета 45×65×10; III — 36210 + втулка 10;',
                     'IV — ступица колеса, шпонка 16×10×63; V — бурт ⌀60; VI — заплечик ⌀55; VII — 36210'])
    kx0 = xs[3] + (TL[3] - G['l_key']) / 2
    kb = G['key']['b']
    s.rect(kx0 + kb / 2, 330 - kb / 2, kx0 + G['l_key'] - kb / 2, 330 + kb / 2, 'thin')
    s.arc((kx0 + kb / 2, 330), kb / 2, 90, 270, 'thin')
    s.arc((kx0 + G['l_key'] - kb / 2, 330), kb / 2, -90, 90, 'thin')
    s.hdim(kx0, kx0 + G['l_key'], 345, f'паз {G["l_key"]}', 330 + kb / 2, 330 + kb / 2, size=3)

    # 3. крышки (сквозная и глухая), разрез, ось вала горизонтальна
    def cap_view(cx, cy, seal, r_hole, title, blind=False):
        v = V(s, cx, cy)
        xb, xh = 0, N_ + H_
        if blind:
            cap_blind(v, xb, xh, 1)
        else:
            cap_through(v, xb, xh, 1, seal, r_hole)
        v.line((-8, 0), (xh + DL + 20, 0), 'axis')
        v.text((-10, FLANGE_R + 22), title, 4)
        v.vdim(-FLANGE_R, FLANGE_R, xh + DL + 28, f'⌀{fmt(2 * FLANGE_R)}', xh + DL, xh + DL, left=False, size=3)
        v.vdim(-45, 45, -8, '⌀90 (в отв. корпуса)', 0, 0, size=3)
        v.vdim(-39, 39, 6, '⌀78', size=3)
        v.vdim(-SCREW_R, SCREW_R, xh + DL + 18, f'⌀{fmt(2 * SCREW_R)}', None, None, left=False, size=3)
        v.hdim(xb, xh, FLANGE_R + 8, str(xh), 45, FLANGE_R, size=3)
        v.hdim(xh, xh + DL, FLANGE_R + 14, str(DL), FLANGE_R, FLANGE_R, size=3)
        v.hdim(xb, xb + N_, -FLANGE_R - 8, str(N_), -39, -39, above=False, size=3)
        if not blind:
            v.vdim(-seal['D'] / 2, seal['D'] / 2, xb + N_ + 2, f'⌀{seal["D"]}', size=3)
            v.vdim(-r_hole, r_hole, xh + DL + 6, f'⌀{fmt(2 * r_hole)}', size=3)
        else:
            v.hdim(xh + DL - CAP['delta1'], xh + DL, -FLANGE_R - 8, str(CAP['delta1']), -39, -FLANGE_R, above=False,
                   size=3)
        v.text((-10, -FLANGE_R - 16), '4 отв. ⌀9 под М8; канавка 5×0,5', 3)
        v.text((-10, -FLANGE_R - 21), 'у колеса под фланец — прокладки 1,5', 3)

    v = V(s, 440 - CAPA['spig'], 470)
    cap_A(v, 1, screws=False)
    v.line((CAPA['spig'] - 8, 0), (CAPA['seal1'] + 12, 0), 'axis')
    v.text((CAPA['spig'] - 10, RF_S + 22), '3. Крышка сквозная (червяк)', 4)
    v.vdim(-RF_S, RF_S, CAPA['seal1'] + 22, f'⌀{STK["Df"]}', uC + DLA, uC + DLA, left=False, size=3)
    v.vdim(-RSC8, RSC8, CAPA['seal1'] + 14, f'⌀{STK["Dscr"]}', None, None, left=False, size=3)
    v.vdim(-CAPA['hub_D'] / 2, CAPA['hub_D'] / 2, CAPA['seal1'] + 6, '⌀70', CAPA['seal1'], CAPA['seal1'], left=False, size=3)
    v.vdim(-45, 45, CAPA['spig'] - 4, '⌀90 (в стакан)', CAPA['spig'], CAPA['spig'], size=3)
    v.vdim(-CAPA['spig_d'] / 2, CAPA['spig_d'] / 2, CAPA['spig'] + 3, '⌀66', size=3)
    v.vdim(-SF['D'] / 2, SF['D'] / 2, CAPA['seal0'] + 2, '⌀58', size=3)
    v.hdim(CAPA['spig'], uC, RF_S + 8, fmt(uC - CAPA['spig']), 45, RF_S, size=3)
    v.hdim(uC, uC + DLA, RF_S + 8, str(DLA), RF_S, RF_S, size=3)
    v.hdim(uC + DLA, CAPA['seal1'], RF_S + 14, fmt(CAPA['seal1'] - uC - DLA), RF_S, CAPA['hub_D'] / 2, size=3)
    v.text((CAPA['spig'] - 10, -RF_S - 16), '4 отв. ⌀9 под М8; стакан, гайка — лист «Опоры червяка»', 3)
    cap_view(560, 470, SS, TD[1] / 2 + 1, '4. Крышка сквозная (колесо)')
    cap_view(680, 470, None, 0, '5. Крышка глухая (колесо, червяк B)', blind=True)

    # 6. маслоотражатель
    v = V(s, 380, 290)
    v.text((XB_IN - 14, 58), '6. Маслоотражатель', 4)
    deflector(v, 1)
    v.line((XB_IN - 8, 0), (XI_F + 6, 0), 'axis')
    v.vdim(-BD[3] / 2, BD[3] / 2, XB_IN - 6, '⌀45', XB_IN - 2, XB_IN - 2, size=3)
    v.vdim(-(BF['D'] / 2 - 3), BF['D'] / 2 - 3, XI_F + 6, '⌀84', XI_F, XI_F, left=False, size=3)
    v.hdim(XB_IN - 2, XI_F, 50, '8', 42, 42, size=3)
    v.text((XB_IN - 14, -58), '1 шт. (опора B); канавки 2×1×2,2;', 3)
    v.text((XB_IN - 14, -63), 'выступ за стенку 2', 3)

    # 7. втулка
    v = V(s, 530, 290)
    v.text((-12, 58), '7. Втулка', 4)
    for my in (1, -1):
        v.hatch([[(0, 25), (10, 25), (10, 29.5), (0, 29.5)]], 45, 1.2, 1, my)
    v.line((-8, 0), (18, 0), 'axis')
    v.hdim(0, 10, 40, '10', 29.5, 29.5, size=3)
    v.vdim(-25, 25, 14, '⌀50', 10, 10, left=False, size=3)
    v.vdim(-29.5, 29.5, 24, '⌀59', 10, 10, left=False, size=3)

    # 8–9. подшипники
    v = V(s, 600, 290)
    v.text((-6, 58), f'8. Подш. {BF["name"]} (2 шт.)', 4)
    a = tapered_bearing(v, 0, 1, BF, BF['T'] - R['a_r_fast'])
    v.line((-10, 0), (BF['T'] + 8, 0), 'axis')
    v.hdim(0, BF['T'], 52, f'T = {BF["T"]}', 45, 45, size=3)
    v.hdim(BF['T'] - BF['c'], BF['T'], -52, f'c = {BF["c"]}', -45, -45, above=False, size=3)
    v.vdim(-BF['D'] / 2, BF['D'] / 2, BF['T'] + 6, '⌀90', BF['T'], BF['T'], left=False, size=3)
    v.vdim(-BF['d'] / 2, BF['d'] / 2, -6, '⌀40', 0, 0, size=3)
    v.angdim((BF['T'] - R['a_r_fast'], 0), 22, 90 - a, 90, f'{a:.0f}°', 3)
    v.text((-6, -62), f'a = {fmt(R["a_r_fast"])} от наружного торца', 3)
    v = V(s, 715, 290)
    v.text((-6, 58), f'9. Подш. {BS["name"]}', 4)
    a = ball_bearing(v, 0, 1, BS, BS['B'] - R['a_r_slow'])
    v.line((-10, 0), (BS['B'] + 8, 0), 'axis')
    v.hdim(0, BS['B'], 52, f'B = {BS["B"]}', 45, 45, size=3)
    v.vdim(-BS['D'] / 2, BS['D'] / 2, BS['B'] + 6, '⌀90', BS['B'], BS['B'], left=False, size=3)
    v.vdim(-BS['d'] / 2, BS['d'] / 2, -6, '⌀50', 0, 0, size=3)
    v.angdim((BS['B'] - R['a_r_slow'], 0), 26, 90 - a, 90, f'α = {a:.0f}°', 3)
    v.text((-6, -62), f'шарик ⌀{BS["Dw"]}; a = {fmt(R["a_r_slow"])}', 3)

    # 10. колесо (разрез)
    v = V(s, 110, 140)
    v.text((-60, 127), '10. Колесо червячное (разрез)', 4)
    rh, rb = G['d_hub'] / 2, TD[3] / 2
    hb = G['b2'] / 2
    r_thr = AW - G['da2'] / 2
    xa = sqrt(r_thr ** 2 - (AW - RAM) ** 2)
    thr = arcpts((0, AW), r_thr, degrees(atan2(RAM - AW, -xa)), degrees(atan2(RAM - AW, xa)), 16)
    center = [(-LH / 2, rb), (LH / 2, rb), (LH / 2, rh), (7, rh), (7, 80), (hb, 80), (hb, 92), (-hb, 92), (-hb, 80),
              (-7, 80), (-7, rh), (-LH / 2, rh)]
    crown = [(-hb, 92), (hb, 92), (hb, RAM - 3), (hb - 3, RAM)] + list(reversed(thr)) + [(-hb + 3, RAM), (-hb, RAM - 3)]
    for my in (1, -1):
        v.hatch([center], 45, 2.5, 1, my)
        v.hatch([crown], 135, 1.6, 1, my)
    v.line((-LH / 2 - 10, 0), (LH / 2 + 10, 0), 'axis')
    v.vdim(-RAM, RAM, -LH / 2 - 30, f'⌀{fmt(G["dam2"])}', -hb, -hb, size=3)
    v.vdim(-G['da2'] / 2, G['da2'] / 2, -LH / 2 - 20, f'⌀{fmt(G["da2"])}', None, None, size=3)
    v.vdim(-92, 92, -LH / 2 - 10, '⌀184', -hb, -hb, size=3)
    v.vdim(-80, 80, LH / 2 + 10, '⌀160', hb, hb, left=False, size=3)
    v.vdim(-rh, rh, LH / 2 + 20, f'⌀{G["d_hub"]}', LH / 2, LH / 2, left=False, size=3)
    v.vdim(-rb, rb, LH / 2 + 30, f'⌀{TD[3]}', LH / 2, LH / 2, left=False, size=3)
    v.hdim(-hb, hb, RAM + 8, f'b2 = {G["b2"]}', RAM, RAM, size=3)
    v.hdim(-LH / 2, LH / 2, -RAM - 8, f'lст = {LH}', -rh, -rh, above=False, size=3)
    v.hdim(-7, 7, 60, '14', None, None, size=3)
    v.text((-60, -RAM - 22), f'венец — бронза (135°), центр — сталь (45°); R впадины {fmt(r_thr)} от оси червяка', 3)

    # 11. проушина
    v = V(s, 300, 160)
    v.text((-30, 60), '11. Проушина крышки (2 шт.)', 4)
    pts, C = lug_pts((-30, 0), (30, 0), (0, -100))
    v.hatch([[(-30, 0)] + pts + [(30, 0), (30, -8), (-30, -8)], arcpts(C, 8, 0, 360, 24)[:-1]], 135, 3)
    v.circle(C, 8)
    v.hdim(-16, 16, -18, '32', -8, -8, above=False, size=3)
    v.vdim(0, C[1], 24, '26', 0, C[1], left=False, size=3)
    v.text((C[0] + 10, C[1] + 18), 'R16, отв. ⌀16, толщина 16', 3)
    v.text((-30, -30), 'на срезах крышки 45°, посередине', 3)

    # 12. фундаментный болт
    v = V(s, 420, 150)
    v.text((-30, 60), '12. Болт фундаментный М16 (4 шт.)', 4)
    foundation_bolt(v, 0, 0, 0, True, 60, 1)
    v.vdim(-60, 0, -14, '60 в бетоне', -8, -8, size=3)
    v.hdim(-8, 8, 30, '⌀16', 21, 21, size=3)
    v.hdim(-8, 22, -70, '30', -60, -60, above=False, size=3)
    v.text((-30, -85), 'гайка М16 (S = 24, H = 13), шайба 30×3; лапа толщиной 15', 3)

    # 13. сливная пробка
    v = V(s, 545, 150)
    v.text((-20, 60), '13. Пробка сливная М16×1,5', 4)
    v.rect(0, -8, 12, 8)
    v.line((1, -7), (12, -7), 'thin')
    v.line((1, 7), (12, 7), 'thin')
    v.rect(12, -11, 14, 11)
    v.rect(14, -9.5, 24, 9.5)
    v.line((14, -4.75), (24, -4.75), 'thin')
    v.line((14, 4.75), (24, 4.75), 'thin')
    v.line((-5, 0), (30, 0), 'axis')
    v.hdim(0, 12, 22, '12', 8, 11, size=3)
    v.hdim(14, 24, 22, '10', 9.5, 9.5, size=3)
    v.vdim(-9.5, 9.5, 30, 'S19', 24, 24, left=False, size=3)
    v.vdim(-11, 11, 38, '⌀22 прокл.', 14, 14, left=False, size=3)
    v.text((-20, -25), 'в нижней части боковой стенки, ось на 15 выше дна', 3)

    # 14. манжеты
    v = V(s, 660, 150)
    v.text((-20, 60), '14. Манжеты ГОСТ 8752', 4)
    for k, (sl, t) in enumerate(((SF, 'червяк'), (SS, 'колесо'))):
        x = k * 50
        for my in (1, -1):
            v.hatch([[(x, sl['d'] / 2 * my), (x + 10, sl['d'] / 2 * my), (x + 10, sl['D'] / 2 * my),
                      (x, sl['D'] / 2 * my)]], 45, 1.2)
            v.s.hatch_rings([v.L([(x, sl['d'] / 2 * my), (x + 10, sl['d'] / 2 * my), (x + 10, sl['D'] / 2 * my),
                                  (x, sl['D'] / 2 * my)])], 1.2, 135, outline=False)
        v.line((x - 5, 0), (x + 15, 0), 'axis')
        v.vdim(-sl['D'] / 2, sl['D'] / 2, x + 14, f'⌀{sl["D"]}', x + 10, x + 10, left=False, size=3)
        v.vdim(-sl['d'] / 2, sl['d'] / 2, x - 4, f'⌀{sl["d"]}', x, x, size=3)
        v.text((x - 4, -42), f'{sl["d"]}×{sl["D"]}×10 ({t})', 3)

    # 15. болт стяжной
    v = V(s, 790, 150)
    v.text((-25, 60), '15. Болт стяжной М12', 4)
    flange_bolt(v, 0, 12, -12)
    v.rect(-20, -12, 20, 12, 'thin')
    v.line((-20, 0), (20, 0), 'thin')
    v.vdim(-12, 12, -26, '24 (фланцы 12+12)', -20, -20, size=3)
    v.text((-25, -45), 'головка S18, гайка М12, шайба 12', 3)
    return s


# ------------------------------------------------------------------ лист «Опоры червяка» (М 2:1)
def node_sheet():
    s = Sheet(841, 594, grid=True, color=PENCIL)
    s.italic = True
    s.dimcolor = DIMC
    k = 2.0
    s.text((20, 584), 'Опоры вала-червяка по Дунаеву (п. 7.7, рис. 7.44, б и 7.46; п. 8.1 — стаканы; п. 8.2 — крышки). '
           'М 2:1, размеры в мм (натуральные)', 5.5)
    s.text((20, 577), 'Слева — фиксирующая опора A (со стороны муфты): два 1027308А в стакане; справа — плавающая '
           'опора B: 308 с осевым зазором 2,5 до крышки. Отсчёт u — от середины червяка.', 3.5)

    # ---------- опора A
    oy = 360
    v = V(s, 560, oy, k)
    # корпус (фрагмент) и вал
    ex8 = [(XH_L - 16, RSC8 - 4, XH_L, RSC8 + 4)]
    for my in (1, -1):
        v.hatch([[(XB_IN, RA_S), (XH_L, RA_S), (XH_L, 84), (XB_IN, 84)]], 45, 3, -1, my, ex_rects=ex8, outline=False)
        v.poly([(XB_IN, 84), (XB_IN, RA_S), (XH_L, RA_S), (XH_L, 84)], 'main', -1, my, closed=False)
        v.line((XB_IN - 4, 84), (XH_L + 4, 84), 'thin', -1, my)
    for u0, u1, r in ((86, uA_sh, BD[3] / 2), (uA_sh, uA_n0, BD[2] / 2), (uA_thr, R['uK'] + 8, BD[1] / 2)):
        v.rect(-u1, -r, -u0, r)
    v.rect(-uA_thr, -19.5, -uA_n0, 19.5)
    for sg in (-1, 1):
        v.line((-uA_thr + 1, sg * 18.7), (-uA_n0, sg * 18.7), 'thin')
    v.line((-u0 if False else -86, -26), (-86, 26), 'thin')
    alpha = unit_A(v)
    v.line((-80, 0), (-(R['uK'] + 14), 0), 'axis')
    v.angdim((-APEX_A2, 0), 22, 90, 90 + alpha, f'{alpha:.0f}°', 3)
    v.dot((-uA, 0))
    # диаметры
    vd = lambda r, x, t, ref=None, left=True: v.vdim(-r, r, x, t, ref, ref, left, size=3)
    vd(RB_S, -(XB_IN + 4), f'⌀{STK["d_burt"]}')
    vd(BD[2] / 2, -(uA - 6), '⌀40 k6')
    vd(BD[3] / 2, -(XB_IN - 2), '⌀45')
    vd(BF['D'] / 2, -(uA2 - 4), '⌀90 H7')
    vd(RA_S, -(XH_L - 12), '⌀106 H7/k6')
    vd(NUT['D'] / 2, -(uA_n0 + 7), '⌀60')
    vd(CAPA['spig_d'] / 2, -(CAPA['spig'] + 1.5), '⌀66', -(CAPA['spig']))
    vd(SF['D'] / 2, -(CAPA['seal1'] - 2), '⌀58 H8')
    vd(CAPA['hub_D'] / 2, -(CAPA['seal1'] + 6), '⌀70', -CAPA['seal1'])
    vd(BD[1] / 2 + 2, -(CAPA['seal0'] - 1), '⌀40')
    vd(RSC8, -(uC + DLA + 22), f'⌀{STK["Dscr"]} (4 винта М8)', -(uC + DLA + 7.5))
    vd(RF_S, -(uC + DLA + 32), f'⌀{STK["Df"]}', -(uC + DLA))
    vd(BD[1] / 2, -(R['uK'] + 3), '⌀36')
    # длины — цепочка от внутренней стенки корпуса (сверху) и от середины червяка (снизу)
    hd = lambda u0, u1, y, t, r0=None, r1=None, above=True: v.hdim(-u1, -u0, y, t, r1, r0, above, size=3)
    ytop = RF_S + 6
    hd(XB_IN, uA1, ytop, f'δ₁ = {STK["delta1"]}', RA_S, BF['D'] / 2)
    hd(uA1, uA2, ytop, f'2T = {fmt(2 * BF["T"])}', BF['D'] / 2, BF['D'] / 2)
    hd(XH_L, uS, ytop + 9, f'δ₂ = {STK["delta2"]}', RF_S, RF_S)
    hd(uS, uC, ytop + 17, f'{fmt(R["shim_s"])}', RF_S, RF_S)
    hd(uC, uC + DLA, ytop + 9, f'{DLA}', RF_S, RF_S)
    hd(XB_IN, XH_L, ytop + 9, fmt(XH_L - XB_IN), RA_S, RF_S)
    hd(uC + DLA, CAPA['seal1'], CAPA['hub_D'] / 2 + 5, fmt(CAPA['seal1'] - uC - DLA), RF_S, CAPA['hub_D'] / 2)
    hd(CAPA['seal0'], CAPA['seal1'], SF['D'] / 2 - 4, '10', None, None, above=False)
    hd(CAPA['spig'], uC, 37, fmt(uC - CAPA['spig']), CAPA['spig_d'] / 2, CAPA['spig_d'] / 2, above=False)
    ybot = -RF_S - 10
    for j, (u, t) in enumerate(((XB_IN, 'стенка'), (uA_sh, 'заплечик'), (uA, 'реакция A'), (XH_L, 'торец корп.'),
                                (uA_thr, 'конец резьбы'), (R['uK'], 'полумуфта'))):
        v.hdim(-u, 0, ybot - 8 * j, f'{fmt(u)} — {t}', None, 0, size=2.8) if False else None
        s.hdim(v.ox - k * u, v.ox - k * 80, v.oy + k * (ybot) - 8 * j, f'{fmt(u)} ({t})', v.oy - k * 20, None, size=2.8)
    s.text((v.ox - k * 80 + 2, v.oy + k * ybot + 3), '← от середины червяка (u = 0 правее на 80)', 2.8)
    hd(uA_n0, uA_thr, -26, 'М39×1,5 — 13', -19.5, -19.5, above=False)
    # выноски
    L = lambda p, q, t: v.leader(p, q, t, 3)
    L((-(XB_IN + 20), RA_S - 3), (-(XB_IN + 10), 103), 'стакан, СЧ15 (Дунаев, рис. 8.1, а), δ = 8')
    L((-(XH_L - 4), RA_S - 0.3), (-(XH_L - 4), 99.5), 'канавка 8×0,5 (табл. 7.10)')
    L((-(uA1 + 2.5), BF['D'] / 2 + 0.3), (-(uA1 + 25), 92), 'канавка 5×0,5 перед буртом')
    L((-(uS + 0.7), 66), (-(uS + 40), 96), f'прокладки регулировочные, набор {fmt(R["shim_s"])} мм')
    L((-(uC + DLA + 5), RSC8 + 6), (-(uC + DLA + 40), 100), 'винт М8×40 ГОСТ 7796-70 + шайба 8 65Г ГОСТ 6402-70')
    L((-(uA_n0 + 7), 27), (-(uA_n0 + 40), 52), 'гайка М39×1,5 ГОСТ 11871-88')
    L((-(uA_n0 + 0.8), 30.5), (-(uA_n0 + 40), 44), 'шайба Н.39 ГОСТ 11872-89')
    L((-(CAPA['seal0'] + 5), 24), (-(CAPA['seal1'] + 22), 36), 'манжета 1.1-36×58-2 ГОСТ 8752-79')
    L((-(CAPA['spig'] + 3), 40), (-(CAPA['spig'] + 45), 64), 'крышка сквозная, СЧ15')
    L((-(uA + 10), -38), (-(uA + 70), -60), f'подшипник {BF["name"]} ГОСТ 27365-87, 2 шт., схема «X»')
    L((-(XB_IN + 3), -RB_S + 2), (-80, -50), 'бурт ⌀79: до da₁ зазор 1,7')

    # ---------- опора B
    w = V(s, 335, oy, k)
    exs = screw_holes(XH_F)
    for my in (1, -1):
        w.hatch([[(XB_IN, BF['D'] / 2), (XH_F, BF['D'] / 2), (XH_F, 84), (XB_IN, 84)]], 45, 3, 1, my, ex_rects=exs,
                outline=False)
        w.poly([(XB_IN, 84), (XB_IN, BF['D'] / 2), (XH_F, BF['D'] / 2), (XH_F, 84)], 'main', 1, my, closed=False)
        w.line((XB_IN - 4, 84), (XH_F + 4, 84), 'thin', 1, my)
    w.rect(86, -BD[5] / 2, XI_F, BD[5] / 2)
    w.rect(XI_F, -BD[6] / 2, XF[7], BD[6] / 2)
    w.line((86, -26), (86, 26), 'thin')
    unit_B(w)
    w.line((80, 0), (XH_F + DL + 14, 0), 'axis')
    w.dot((uB, 0))
    vd = lambda r, x, t, ref=None, left=True: w.vdim(-r, r, x, t, ref, ref, left, size=3)
    vd(BF['D'] / 2, XO_F - 1, '⌀90 H7')
    vd(BD[6] / 2, XI_F + 4, '⌀40 k6')
    vd(BD[5] / 2, 89, '⌀45')
    vd(BF['D'] / 2 - 3, XB_IN - 5, '⌀84', XB_IN - 2)
    vd(RING['d1'] / 2, XF[7] + 3, '⌀37,5', XF[7])
    vd(FLANGE_R, XH_F + DL + 26, f'⌀{fmt(2 * FLANGE_R)}', XH_F + DL)
    vd(SCREW_R, XH_F + DL + 18, f'⌀{fmt(2 * SCREW_R)} (4 винта М8)', XH_F + DL + 8.5)
    hd = lambda u0, u1, y, t, r0=None, r1=None, above=True: w.hdim(u0, u1, y, t, r0, r1, above, size=3)
    ytop = FLANGE_R + 6
    hd(XB_IN, XI_F, ytop, '6', 45, 45)
    hd(XI_F, XI_F + BFL['B'], ytop, f'B = {BFL["B"]}', 45, 45)
    hd(XI_F + BFL['B'], XO_F, ytop + 9, f'b = {fmt(R["b_gap"])}', 45, 45)
    hd(XO_F, XH_F, ytop, fmt(XH_F - XO_F), 45, FLANGE_R)
    hd(XH_F, XH_F + DL, ytop, f'{DL}', FLANGE_R, FLANGE_R)
    hd(XB_IN, XH_F, ytop + 18, fmt(XH_F - XB_IN), 84, FLANGE_R)
    hd(XI_F + BFL['B'], XI_F + BFL['B'] + RING['b'], -30, '1,9', -RING['d1'] / 2, -RING['d1'] / 2, above=False)
    hd(XI_F, XF[7], -38, fmt(XF[7] - XI_F), -20, -20, above=False)
    ybot = -FLANGE_R - 10
    for j, (u, t) in enumerate(((XB_IN, 'стенка'), (XI_F, 'торец 308'), (uB, 'реакция B'), (XO_F, 'крышка'),
                                (XF[7], 'торец вала'), (XH_F, 'торец корп.'))):
        s.hdim(w.ox + k * 80, w.ox + k * u, w.oy + k * ybot - 8 * j, f'{fmt(u)} ({t})', None, w.oy - k * 20, size=2.8)
    s.text((w.ox + k * 80 + 2, w.oy + k * ybot - 8 * 6 - 3), 'от середины червяка (u = 0 левее на 80) →', 2.8)
    L = lambda p, q, t: w.leader(p, q, t, 3)
    L((uB, 40), (uB + 20, 98), f'подшипник {BFL["name"]} ГОСТ 8338-75 (плавающий)')
    L((XB_IN + 2, 36), (XB_IN - 10, 102), 'маслоотражатель')
    L((XI_F + BFL['B'] + 1, 21), (XI_F + 30, 30), 'кольцо 40 ГОСТ 13942-86')
    L((XO_F + 4, -30), (XO_F + 40, -56), 'крышка глухая (как у колеса), СЧ15')

    # ---------- текст: что исправлено и характерные размеры
    lines = [
        ('Что было неверно:', 4),
        ('• 1027308А (α ≈ 29°) стояли «враспор» прямо в корпусе;', 3),
        ('  Дунаев, п. 7.7: «враспор» не ставят подшипники с α > 18°;', 3),
        ('• у вала-червяка нет фиксирующей опоры в стакане.', 3),
        ('Как исправлено (рис. 7.44, б; 7.46):', 4),
        ('• A — фиксирующая (у муфты, с. 34): 2 × 1027308А', 3),
        ('  в стакане, схема «X»; зазор — прокладками', 3),
        ('  под фланцем крышки; кольца — гайкой М39×1,5;', 3),
        ('• B — плавающая: 308, зазор b = 2,5 до крышки.', 3),
        ('Стакан (п. 8.1, рис. 8.1, а), СЧ15:', 4),
        (f'D = 90 → δ = 7…9 → δ = 8; Da = 90 + 2·8 = 106', 3),
        (f'δ₂ ≈ 1,2δ = 9,6 → 10;  δ₁ ≈ δ₂ = 10', 3),
        (f'винты d = 8, z = 4;  C ≈ d = 8; h = (1…1,2)d = 9', 3),
        (f'Dф = Da + (4…4,4)d = 106 + 4,2·8 = 139,6 → 140', 3),
        (f'окружность винтов Da + 2C = 122', 3),
        ('бурт ⌀79 = da₁ + 2·1,7 (червяк проходит)', 3),
        ('канавки по табл. 7.10: 8×0,5 (⌀106), 5×0,5 (⌀90)', 3),
        ('Посадки (п. 8.1, гл. 6):', 4),
        ('стакан в корпус ⌀106 H7/k6 (неподвижный);', 3),
        ('наружные кольца ⌀90 H7; внутренние ⌀40 k6.', 3),
        ('Крышки — СЧ15 (п. 8.2), поясок l ≈ b с канавкой.', 3),
        ('Расчёт (записка):', 4),
        (f'a = {R["a_fast"]}; пролёты {fmt(uA)} + {fmt(uB)} = {fmt(uA + uB)}', 3),
        (f'A: FrA = {fmt(round(R["bf"]["FrA"]))} Н, Fa = {fmt(round(R["bf"]["Fx"]))} Н, Pr = {fmt(round(R["bf"]["PA"]))} Н,', 3),
        (f'   Cr сум = 1,714·69,3 = {fmt(round(R["bf"]["Cs"] / 1e3, 1))} кН, L = {fmt(round(R["bf"]["LA"], -2))} ч > 16000', 3),
        (f'B: Pr = {fmt(round(R["bf"]["PB"]))} Н, L = {fmt(round(R["bf"]["LB"], -3))} ч ≫ 16000', 3),
        ('Крышки (п. 8.2), D = 90: δ = 6, δ₁ = 1,2δ ≈ 7, δ₂ = 6,', 4),
        ('винты М8 × 4 на ⌀106 (C ≈ d), Dф = 90 + 4,2·8 = 124;', 3),
        ('канавка 5×0,5 на пояске; у вала колеса — прокладки 1,5.', 3),
        ('Корпус: слева привалочная плоскость 150 (было 140),', 4),
        ('расточка ⌀106 вместо ⌀90; справа без изменений.', 3),
    ]
    heads = [i for i, (t, sz) in enumerate(lines) if sz == 4]
    cols = [lines[:heads[2]], lines[heads[2]:heads[3]], lines[heads[3]:]]
    for x0, col in zip((20, 300, 580), cols):
        y = 150
        for j, (t, sz) in enumerate(col):
            if sz == 4 and j:
                y -= 3
            s.text((x0, y), t, sz)
            y -= 7.2 if sz == 4 else 5.6
    return s

if __name__ == '__main__':
    fin = a1_sheet('final')
    fin.to_matplotlib(os.path.join(OUT, 'Эскиз_А1_чистовой.pdf'), os.path.join(OUT, 'Эскиз_А1_чистовой.png'), dpi=60)
    with PdfPages(os.path.join(OUT, 'Эскиз_А1_с_размерами.pdf')) as pdf:
        for k, pg in enumerate(build_pages(), 1):
            pg.to_matplotlib(pdf, os.path.join(OUT, f'Эскиз_А1_с_размерами_{k}.png'), dpi=60)
    node_sheet().to_matplotlib(os.path.join(OUT, 'Эскиз_А1_опоры_червяка.pdf'),
                               os.path.join(OUT, 'Эскиз_А1_опоры_червяка.png'), dpi=60)
    elements_sheet().to_matplotlib(os.path.join(OUT, 'Эскиз_А1_элементы.pdf'),
                                   os.path.join(OUT, 'Эскиз_А1_элементы.png'), dpi=60)
    print('drawing ok')
