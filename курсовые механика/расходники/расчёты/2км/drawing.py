"""Эскиз червячного редуктора А1 (М 1:1) по образцу листа Коробова + лист для построения + лист деталей.

out/Эскиз_А1_чистовой.pdf/.png   — итоговый лист: рамка, основная надпись, два разреза (по оси червяка и по оси
                                   колеса), основные размеры, штриховки по ГОСТ 2.306
out/Эскиз_А1_с_размерами.pdf     — те же разрезы на миллиметровке с полным набором размеров и названиями элементов
out/Эскиз_А1_элементы.pdf        — отдельные элементы с размерами: валы, крышки, маслоотражатель, втулка,
                                   подшипники, колесо, проушина, фундаментный болт, сливная пробка, манжеты
Все размеры передачи, валов, подшипников и крышек берутся из calc.py (G, R); размеры корпуса — по Дунаеву
(δ = 8, зазор до колеса a = 10, фундаментные болты dф ≈ 0,036aw + 12 → М16, стяжные М12, винты крышек М10).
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
FLANGE_R = 67                               # наружный радиус фланца крышки подшипника
SCREW_R = 56                                # радиус расположения винтов М10 крышки
SCREW_L = 20                                # глубина резьбы под винт в корпусе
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
XI_F = B1 / 2 + BL[3]                       # внутренний торец подшипника червяка, 98,5
XO_F = XI_F + BF['T']                       # наружный торец, 124
XH_F = XO_F + N_ + H_                       # привалочная плоскость корпуса, 140
XB_IN = XI_F - 6                            # внутренняя стенка (торец бобышки), 92,5
APEX_F = XO_F - R['a_r_fast']               # точка приложения реакции, ≈ 93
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

    def __init__(self, s, ox, oy):
        self.s, self.ox, self.oy = s, ox, oy

    def P(self, p, mx=1, my=1):
        return (self.ox + mx * p[0], self.oy + my * p[1])

    def L(self, pts, mx=1, my=1):
        return [self.P(p, mx, my) for p in pts]

    def rect_ex(self, r, mx=1, my=1):
        a, b = self.P((r[0], r[1]), mx, my), self.P((r[2], r[3]), mx, my)
        return (min(a[0], b[0]), min(a[1], b[1]), max(a[0], b[0]), max(a[1], b[1]))

    def circ_ex(self, c, mx=1, my=1):
        p = self.P((c[0], c[1]), mx, my)
        return (p[0], p[1], c[2])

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
        self.s.circle(self.P(c, mx, my), r, kind)

    def arc(self, c, r, a0, a1, kind='main'):
        self.s.arc(self.P(c), r, a0, a1, kind)

    def dot(self, p, mx=1, my=1, r=0.7):
        x, y = self.P(p, mx, my)
        self.s.solid([(x - r, y - r), (x + r, y - r), (x + r, y + r), (x - r, y + r)])

    # размеры в локальных координатах
    def hdim(self, x0, x1, y, t, r0=None, r1=None, above=True, size=3.5):
        self.s.hdim(self.ox + x0, self.ox + x1, self.oy + y, t, None if r0 is None else self.oy + r0,
                    None if r1 is None else self.oy + r1, above, size)

    def vdim(self, y0, y1, x, t, r0=None, r1=None, left=True, size=3.5):
        self.s.vdim(self.oy + y0, self.oy + y1, self.ox + x, t, None if r0 is None else self.ox + r0,
                    None if r1 is None else self.ox + r1, left, size)

    def adim(self, p, q, t, off=0.0, size=3.5):
        self.s.adim(self.P(p), self.P(q), t, off, size)

    def angdim(self, c, r, a0, a1, t, size=3.5):
        self.s.angdim(self.P(c), r, a0, a1, t, size)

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


def screw(v, xh, mx, y):
    """Винт М10 крепления крышки (головка снаружи, резьба в бобышке корпуса)."""
    b = G['bolt']
    x_fl = xh + DL
    v.rect(x_fl, y - 9, x_fl + 2.5, y + 9, 'main', mx)                     # пружинная шайба
    v.rect(x_fl + 2.5, y - b['S1'] / 2, x_fl + 2.5 + b['k1'], y + b['S1'] / 2, 'main', mx)
    v.line((x_fl + 2.5, y - 3.5), (x_fl + 2.5 + b['k1'], y - 3.5), 'thin', mx)
    v.line((x_fl + 2.5, y + 3.5), (x_fl + 2.5 + b['k1'], y + 3.5), 'thin', mx)
    v.line((xh - SCREW_L, y - 5), (x_fl, y - 5), 'main', mx)
    v.line((xh - SCREW_L, y + 5), (x_fl, y + 5), 'main', mx)
    v.line((xh - SCREW_L, y - 5), (xh - SCREW_L, y + 5), 'main', mx)
    v.line((xh - SCREW_L + 1, y - 4.2), (xh - 2, y - 4.2), 'thin', mx)
    v.line((xh - SCREW_L + 1, y + 4.2), (xh - 2, y + 4.2), 'thin', mx)
    v.line((xh - SCREW_L - 3, y), (x_fl + 12, y), 'axis', mx)


def screw_holes(xh):
    """Зоны винтов М10 в корпусе и во фланце крышки (не штрихуются), обе стороны вала."""
    out = []
    for y in (SCREW_R, -SCREW_R):
        out.append((xh - SCREW_L, y - 5, xh, y + 5))
    return out


def cap_through(v, xb, xh, mx, seal, r_hole):
    rs = seal['D'] / 2
    pts = [(xb, 39), (xb, BF['D'] / 2), (xh, BF['D'] / 2), (xh, FLANGE_R), (xh + DL, FLANGE_R), (xh + DL, r_hole),
           (xh, r_hole), (xh, rs), (xb + N_, rs), (xb + N_, 39)]
    for my in (1, -1):
        v.hatch([pts], 135, 2.5, mx, my, ex_rects=[(xh, SCREW_R - 5, xh + DL, SCREW_R + 5)])
        v.hatch([[(xb + N_, seal['d'] / 2), (xh, seal['d'] / 2), (xh, rs), (xb + N_, rs)]], 45, 1.2, mx, my)
        v.s.hatch_rings([v.L([(xb + N_, seal['d'] / 2), (xh, seal['d'] / 2), (xh, rs), (xb + N_, rs)], mx, my)],
                        1.2, 135, outline=False)                    # манжета (резина) — сетка
        screw(v, xh, mx, my * SCREW_R)


def cap_blind(v, xb, xh, mx):
    D2 = BF['D'] / 2
    pts = [(xb, 39), (xb, D2), (xh, D2), (xh, FLANGE_R), (xh + DL, FLANGE_R), (xh + DL, -FLANGE_R), (xh, -FLANGE_R),
           (xh, -D2), (xb, -D2), (xb, -39), (xh - 4, -39), (xh - 4, 39)]
    v.hatch([pts], 135, 2.5, mx, 1, ex_rects=[(xh, SCREW_R - 5, xh + DL, SCREW_R + 5),
                                               (xh, -SCREW_R - 5, xh + DL, -SCREW_R + 5)])
    for my in (1, -1):
        screw(v, xh, mx, my * SCREW_R)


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
    base_up = [(XB_IN, BF['D'] / 2), (XH_F, BF['D'] / 2), (XH_F, AW - FL_T), (FL_X, AW - FL_T), (FL_X, AW)] + arc_boss
    base_low = [(-XH_F, Y_BOT), (XH_F, Y_BOT), (XH_F, -BF['D'] / 2), (XB_IN, -BF['D'] / 2), (XB_IN, Y_BOSS),
                (RIN, Y_BOSS), (RIN, Y_BOT_IN), (-RIN, Y_BOT_IN), (-RIN, Y_BOSS), (-XB_IN, Y_BOSS),
                (-XB_IN, -BF['D'] / 2), (-XH_F, -BF['D'] / 2)]
    ex_bolt = [(BOLT_X - 6, AW - FL_T, BOLT_X + 6, AW + FL_T), (-BOLT_X - 6, AW - FL_T, -BOLT_X + 6, AW + FL_T)]
    ex_scr = screw_holes(XH_F)
    for mx in (1, -1):
        v.hatch([base_up], 45, 3, mx, ex_rects=ex_scr + ex_bolt)
    v.hatch([base_low], 45, 3, ex_rects=ex_scr + [(-r[2], r[1], -r[0], r[3]) for r in ex_scr])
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
    for mx in (1, -1):
        v.rect(XH_F, Y_BOT, FOOT_X, Y_BOT + FOOT_T, 'main', mx)
    for x, hk in ((FBOLT_X1, 1), (-FBOLT_X1, -1)):
        foundation_bolt(v, x, Y_BOT + FOOT_T, Y_BOT, False, 35, hk)
    ground(v, -FOOT_X - 25, FOOT_X + 25, Y_BOT)
    # вал-червяк
    shaft(v, XF[:5], BD[:4])
    shaft(v, XF[5:], BD[5:])
    h = B1 / 2
    c = RA1 - RF1
    v.poly([(-h, -RF1), (-h + c, -RA1), (h - c, -RA1), (h, -RF1), (h, RF1), (h - c, RA1), (-h + c, RA1), (-h, RF1)])
    for sg in (-1, 1):
        v.line((-h, sg * RF1), (h, sg * RF1), 'thin')
        v.line((-h - 4, sg * RP1), (h + 4, sg * RP1), 'axis')
    # подшипники, маслоотражатели, крышки
    alpha_f = 0
    for mx in (1, -1):
        alpha_f = tapered_bearing(v, XI_F, mx, BF, APEX_F)
        deflector(v, mx)
    cap_through(v, XO_F, XH_F, -1, SF, BD[1] / 2 + 1)
    cap_blind(v, XO_F, XH_F, 1)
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
        v.vdim(-BF['D'] / 2, BF['D'] / 2, -XI_F - 4, '⌀90', size=3)
        xc = (XF[0] + XF[1]) / 2
        yd = Y_BOT - 60
        for x0, x1, t in ((xc, -APEX_F, fmt(R['a_fast'])), (-APEX_F, 0, fmt(R['b_fast'])), (0, APEX_F, fmt(R['b_fast']))):
            v.hdim(x0, x1, yd, t, 0 if x0 != xc else -BD[0] / 2, 0)
        v.hdim(-h, h, -RA1 - 12, str(B1), -RA1, -RA1)
        v.vdim(0, AW, XH_F + DL + 30, f'aw = {AW}', 0, AW, left=False)
        v.angdim((APEX_F, 0), 16, 90 - alpha_f, 90, f'{alpha_f:.0f}°', 3)
    else:
        build_dims_fast(v, alpha_f, c_r, xw)
    return v


def _on(c, r, ang):
    return (c[0] + r * cos(radians(ang)), c[1] + r * sin(radians(ang)))


def build_dims_fast(v, alpha_f, c_r, xw):
    h = B1 / 2
    # корпус по ширине
    for k, (x, t) in enumerate(((RIN, fmt(2 * RIN)), (XB_IN, fmt(2 * XB_IN)), (XH_F, fmt(2 * XH_F)),
                                (FOOT_X, fmt(2 * FOOT_X)))):
        v.hdim(-x, x, Y_BOT - 14 - 9 * k, t, Y_BOT_IN if k == 0 else (Y_BOSS if k == 1 else Y_BOT),
               Y_BOT_IN if k == 0 else (Y_BOSS if k == 1 else Y_BOT), size=3)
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
    v.vdim(-FLANGE_R, FLANGE_R, XH_F + DL + 12, f'⌀{2 * FLANGE_R}', XH_F + DL, XH_F + DL, left=False, size=3)
    v.vdim(-SCREW_R, SCREW_R, XH_F + DL + 22, f'⌀{2 * SCREW_R} (винты М10)', None, None, left=False, size=3)
    v.angdim((APEX_F, 0), 24, 90 - alpha_f, 90, f'{alpha_f:.0f}°', 3)
    v.leader((APEX_F, 0), (-20, -60), f'реакция опоры: {fmt(R["a_r_fast"])} от наружного торца', 3)
    v.leader((XB_IN + 2, 40), (150, 99), 'маслоотражатель', 3)
    v.leader((115, 42), (150, 112), f'подшипник {BF["name"]}', 3)
    v.leader((-XH_F - 3, 25), (-215, 110), f'манжета {SF["d"]}×{SF["D"]}×{SF["h"]}', 3)
    v.leader((-XH_F - DL - 5, SCREW_R + 4), (-230, 125), 'винт М10 с пружинной шайбой', 3)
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
    cap_through(v, XO_S, XH_S, -1, SS, TD[1] / 2 + 1)
    cap_blind(v, XO_S, XH_S, 1)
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
               ['I — полумуфта «Гурифлекс»; II — манжета 36×58×10; III, VII — 1027308А;',
                'IV, VI — Ø45 (маслоотражатели у подшипников); V — червяк da1 = 75,6, df1 = 47,88, m = 6,3, z1 = 2'],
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
        v.vdim(-FLANGE_R, FLANGE_R, xh + DL + 28, f'⌀{2 * FLANGE_R}', xh + DL, xh + DL, left=False, size=3)
        v.vdim(-45, 45, -8, '⌀90 (в отв. корпуса)', 0, 0, size=3)
        v.vdim(-39, 39, 6, '⌀78', size=3)
        v.vdim(-SCREW_R, SCREW_R, xh + DL + 18, f'⌀{2 * SCREW_R}', None, None, left=False, size=3)
        v.hdim(xb, xh, FLANGE_R + 8, str(xh), 45, FLANGE_R, size=3)
        v.hdim(xh, xh + DL, FLANGE_R + 14, str(DL), FLANGE_R, FLANGE_R, size=3)
        v.hdim(xb, xb + N_, -FLANGE_R - 8, str(N_), -39, -39, above=False, size=3)
        if not blind:
            v.vdim(-seal['D'] / 2, seal['D'] / 2, xb + N_ + 2, f'⌀{seal["D"]}', size=3)
            v.vdim(-r_hole, r_hole, xh + DL + 6, f'⌀{fmt(2 * r_hole)}', size=3)
        else:
            v.hdim(xh - 4, xh + DL, -FLANGE_R - 8, '10', -39, -FLANGE_R, above=False, size=3)
        v.text((-10, -FLANGE_R - 16), '4 отв. ⌀11 под М10', 3)

    cap_view(440, 470, SF, BD[1] / 2 + 1, '3. Крышка сквозная (червяк)')
    cap_view(560, 470, SS, TD[1] / 2 + 1, '4. Крышка сквозная (колесо)')
    cap_view(680, 470, None, 0, '5. Крышка глухая (обе)', blind=True)

    # 6. маслоотражатель
    v = V(s, 380, 290)
    v.text((XB_IN - 14, 58), '6. Маслоотражатель', 4)
    deflector(v, 1)
    v.line((XB_IN - 8, 0), (XI_F + 6, 0), 'axis')
    v.vdim(-BD[3] / 2, BD[3] / 2, XB_IN - 6, '⌀45', XB_IN - 2, XB_IN - 2, size=3)
    v.vdim(-(BF['D'] / 2 - 3), BF['D'] / 2 - 3, XI_F + 6, '⌀84', XI_F, XI_F, left=False, size=3)
    v.hdim(XB_IN - 2, XI_F, 50, '8', 42, 42, size=3)
    v.text((XB_IN - 14, -58), '2 шт.; канавки 2×1×2,2;', 3)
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
    v.text((-6, 58), f'8. Подш. {BF["name"]}', 4)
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


if __name__ == '__main__':
    fin = a1_sheet('final')
    fin.to_matplotlib(os.path.join(OUT, 'Эскиз_А1_чистовой.pdf'), os.path.join(OUT, 'Эскиз_А1_чистовой.png'), dpi=60)
    with PdfPages(os.path.join(OUT, 'Эскиз_А1_с_размерами.pdf')) as pdf:
        for k, pg in enumerate(build_pages(), 1):
            pg.to_matplotlib(pdf, os.path.join(OUT, f'Эскиз_А1_с_размерами_{k}.png'), dpi=60)
    elements_sheet().to_matplotlib(os.path.join(OUT, 'Эскиз_А1_элементы.pdf'),
                                   os.path.join(OUT, 'Эскиз_А1_элементы.png'), dpi=60)
    print('drawing ok')
