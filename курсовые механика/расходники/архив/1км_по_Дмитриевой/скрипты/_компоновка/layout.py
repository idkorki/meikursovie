"""Эскизная компоновка червячного редуктора, масштаб 1:1, лист А1.

Запуск: python3 layout.py  ->  ../Компоновка_редуктора.pdf/.png/.dxf
Вид спереди — разрез по оси червяка; вид слева — разрез по оси колеса (как на рис. 3 «компоновка ЧР»).
"""
from math import sqrt, asin, degrees, cos, sin, radians
from geom import G, R
from sheet import Sheet

OUT = '/home/horkihorki/власов/'
W, H = 841, 594
S = Sheet(W, H)

aw = G['aw']
Bb, Bt = R['B7307'], R['B7212']


class View:
    def __init__(self, ox, oy):
        self.ox, self.oy = ox, oy

    def P(self, x, y):
        return (self.ox + x, self.oy + y)

    def Ps(self, pts):
        return [self.P(*p) for p in pts]

    def line(self, p, q, kind='main'):
        S.line(self.P(*p), self.P(*q), kind)

    def poly(self, pts, kind='main', closed=True):
        S.poly(self.Ps(pts), kind, closed)

    def rect(self, x0, y0, x1, y1, kind='main'):
        S.rect(*self.P(x0, y0), *self.P(x1, y1), kind)

    def hatch(self, pts, step=3.0, angle=45, outline=True):
        S.hatch(self.Ps(pts), step, angle, outline=outline)

    def circle(self, c, r, kind='main'):
        S.circle(self.P(*c), r, kind)

    def arc(self, c, r, a0, a1, kind='main'):
        S.arc(self.P(*c), r, a0, a1, kind)

    def text(self, p, s, size=3.5, rot=0, ha='left', va='bottom'):
        S.text(self.P(*p), s, size, rot, ha, va)

    def hdim(self, x0, x1, y, text, ref0=None, ref1=None, above=True):
        S.hdim(self.ox + x0, self.ox + x1, self.oy + y, text,
               None if ref0 is None else self.oy + ref0, None if ref1 is None else self.oy + ref1, above)

    def vdim(self, y0, y1, x, text, ref0=None, ref1=None, left=True):
        S.vdim(self.oy + y0, self.oy + y1, self.ox + x, text,
               None if ref0 is None else self.ox + ref0, None if ref1 is None else self.ox + ref1, left)

    def dia(self, x, d, text, yc=0, vertical=True):
        """Размер диаметра поперёк оси: на линии x (если ось горизонтальна)."""
        if vertical:
            S.line(self.P(x, yc - d / 2), self.P(x, yc + d / 2), 'dim')
            S.arrow(self.P(x, yc - d / 2), self.P(x, yc))
            S.arrow(self.P(x, yc + d / 2), self.P(x, yc))
            S.text(self.P(x - 0.8, yc + d / 4), text, 3.5, 90, 'center', 'bottom', 'dim')

    def leader(self, p, q, text):
        S.leader(self.P(*p), self.P(*q), text)


def fmt(v):
    return f'{v:g}'.replace('.', ',')


# ---------------------------------------------------------------- общие элементы
def shaft(v, steps, yc=0, ch=(1.6, 1.6)):
    """Контур ступенчатого вала (ось горизонтальна, y = yc)."""
    top, bot = [], []
    for i, (a, b, d) in enumerate(steps):
        c0 = ch[0] if i == 0 else 0
        c1 = ch[1] if i == len(steps) - 1 else 0
        top += [(a, yc + d / 2 - c0), (a + c0, yc + d / 2), (b - c1, yc + d / 2), (b, yc + d / 2 - c1)]
        bot += [(a, yc - d / 2 + c0), (a + c0, yc - d / 2), (b - c1, yc - d / 2), (b, yc - d / 2 + c1)]
    v.poly(top + bot[::-1])
    for (a, b, d), (_, _, dn) in zip(steps[:-1], steps[1:]):
        m = min(d, dn)
        v.line((b, yc - m / 2), (b, yc + m / 2))
    a, _, d = steps[0]
    v.line((a + ch[0], yc - d / 2), (a + ch[0], yc + d / 2), 'thin')
    _, b, d = steps[-1]
    v.line((b - ch[1], yc - d / 2), (b - ch[1], yc + d / 2), 'thin')


def bearing(v, x_out, x_in, d, D, yc=0):
    """Конический роликоподшипник упрощённо (ГОСТ 2.420): кольца + наклонный ролик."""
    xl, xr = min(x_out, x_in), max(x_out, x_in)
    w = xr - xl
    for s in (1, -1):
        y0, y1 = yc + s * d / 2, yc + s * D / 2
        h = abs(y1 - y0)
        v.poly([(xl, y0), (xr, y0), (xr, y1), (xl, y1)])
        if x_out < x_in:
            pts = [(xl + 0.2 * w, y0 + s * 0.25 * h), (xl + 0.75 * w, y0 + s * 0.15 * h),
                   (xl + 0.85 * w, y0 + s * 0.6 * h), (xl + 0.3 * w, y0 + s * 0.8 * h)]
        else:
            pts = [(xr - 0.2 * w, y0 + s * 0.25 * h), (xr - 0.75 * w, y0 + s * 0.15 * h),
                   (xr - 0.85 * w, y0 + s * 0.6 * h), (xr - 0.3 * w, y0 + s * 0.8 * h)]
        v.poly(pts, 'thin')
        v.line((xl, y0 + s * 0.12 * h), (xr, y0 + s * 0.12 * h), 'thin')
        v.line((xl, y1 - s * 0.12 * h), (xr, y1 - s * 0.12 * h), 'thin')


def cap_through(v, face, bear, t, Rb, Rf, Rp, Rh, yc=0, pocket=12, bolt_r=None, bolt_d=8):
    """Накладная сквозная крышка с манжетой. face — торец прилива, bear — наружный торец
    подшипника, наружу в сторону знака (face - bear)."""
    s = 1 if face > bear else -1
    outer = face + s * t
    pin = outer - s * pocket
    for k in (1, -1):
        pts = [(outer, Rf), (face, Rf), (face, Rb), (bear, Rb), (bear, Rh), (pin, Rh), (pin, Rp), (outer, Rp)]
        v.hatch([(x, yc + k * y) for x, y in pts], step=2.0, angle=-45)
        # манжета
        x0, x1 = sorted((outer - s * 1, outer - s * 11))
        ylo, yhi = sorted((yc + k * (Rh - 2.5), yc + k * Rp))
        v.rect(x0, ylo, x1, yhi, 'main')
        v.line((x0, ylo), (x1, yhi), 'thin')
        v.line((x0, yhi), (x1, ylo), 'thin')
        if bolt_r:
            bolt(v, outer, face, yc + k * bolt_r, bolt_d, s)


def cap_blind(v, face, bear, t, Rb, Rf, Rin, yc=0, bolt_r=None, bolt_d=8):
    s = 1 if face > bear else -1
    outer = face + s * t
    inner = face - s * 2
    pts = [(bear, Rb), (face, Rb), (face, Rf), (outer, Rf), (outer, -Rf), (face, -Rf), (face, -Rb),
           (bear, -Rb), (bear, -Rin), (inner, -Rin), (inner, Rin), (bear, Rin)]
    v.hatch([(x, yc + y) for x, y in pts], step=2.0, angle=-45)
    if bolt_r:
        for k in (1, -1):
            bolt(v, outer, face, yc + k * bolt_r, bolt_d, s)


def bolt(v, outer, face, y, d, s, depth=None):
    """Винт крепления крышки: головка снаружи, ось внутрь прилива."""
    depth = depth or 2 * d
    hk = 0.7 * d
    Sd = 1.6 * d
    xo, xi = outer + s * hk, face - s * depth
    v.rect(min(outer, xo), y - Sd / 2, max(outer, xo), y + Sd / 2, 'main')
    v.line((xo + s * 3, y), (xi - s * 3, y), 'axis')
    v.line((outer, y - d / 2), (xi, y - d / 2), 'thin')
    v.line((outer, y + d / 2), (xi, y + d / 2), 'thin')


# ================================================================= ВИД СПЕРЕДИ
F = View(250, 175)
Xi, Xo, Xf = G['X_in'], G['X_out'], G['Xface']
Yb, Ybi = G['Y_bot'], G['Y_bot_in']
Ri = Xi              # радиус внутренней поверхности крышки (от оси колеса)
Ro = Xo
tf, tf1 = G['t_fl'], G['t_fl1']
Kk, ck = G['K_k'], G['c_k']
g_, Kf, cf = G['g'], G['K_f'], G['c_f']
Rb_w = Bb['D'] / 2
Rboss_w = G['Dp_b'] / 2
cup = Rb_w + G['delta']               # стенка стакана вокруг гнезда подшипника
LBV2 = G['LBV'] / 2
LBN2 = G['LBN'] / 2

# оси
F.line((G['worm_x_end_left'] - 12, 0), (Xf + 30, 0), 'axis')
F.line((0, Yb - 10), (0, G['Y_top'] + 10), 'axis')
F.line((-Ri - 8, aw), (Ri + 8, aw), 'axis')

# --- корпус (нижняя часть) — разрез
yb_fl = aw - tf
left_upper = [(-Xf, Rb_w), (-LBV2, Rb_w), (-LBV2, cup), (-Xi, cup), (-Xi, aw), (-Xo - Kk, aw),
              (-Xo - Kk, yb_fl), (-Xo, yb_fl), (-Xo, Rboss_w), (-Xf, Rboss_w)]
F.hatch(left_upper)
F.hatch([(-x, y) for x, y in left_upper][::-1])
bottom = [(-Xi, Ybi), (Xi, Ybi), (Xi, -cup), (LBV2, -cup), (LBV2, -Rb_w), (Xf, -Rb_w), (Xf, -Rboss_w),
          (Xo, -Rboss_w), (Xo, Yb + g_), (Xo + Kf, Yb + g_), (Xo + Kf, Yb), (-Xo - Kf, Yb),
          (-Xo - Kf, Yb + g_), (-Xo, Yb + g_), (-Xo, -Rboss_w), (-Xf, -Rboss_w), (-Xf, -Rb_w),
          (-LBV2, -Rb_w), (-LBV2, -cup), (-Xi, -cup)]
F.hatch(bottom)

# --- крышка корпуса — разрез (полукольцо вокруг колеса + фланец)
a0 = degrees(asin(tf1 / Ro))
arc_out = [(Ro * cos(radians(t)), aw + Ro * sin(radians(t))) for t in [a0 + (180 - 2 * a0) * i / 60 for i in range(61)]]
arc_in = [(Ri * cos(radians(t)), aw + Ri * sin(radians(t))) for t in [180 - 180 * i / 60 for i in range(61)]]
lid = [(Xo + Kk, aw), (Xo + Kk, aw + tf1)] + arc_out + [(-Xo - Kk, aw + tf1), (-Xo - Kk, aw)] + arc_in
F.hatch(lid, angle=-45)
# смотровой люк сверху: платик и крышка (A×B = 100×75, болты M8)
F.rect(-37.5, G['Y_top'], 37.5, G['Y_top'] + 4)
F.text((40, G['Y_top'] + 1), 'крышка люка', 3)

# --- болты фланца разъёма у подшипников (M12), ось на расстоянии c от края
for sgn in (1, -1):
    xb = sgn * (Xo + Kk - ck)
    F.line((xb, yb_fl - 22), (xb, aw + tf1 + 10), 'axis')
    F.rect(xb - 9.5, aw + tf1, xb + 9.5, aw + tf1 + 8)            # головка/гайка M12
    F.rect(xb - 9.5, yb_fl - 10, xb + 9.5, yb_fl)                 # гайка снизу
    F.line((xb - 6, yb_fl - 10), (xb - 6, aw + tf1), 'thin')
    F.line((xb + 6, yb_fl - 10), (xb + 6, aw + tf1), 'thin')
# фундаментные болты (отверстия Ø18)
for sgn in (1, -1):
    xf = sgn * (Xo + Kf - cf)
    F.line((xf, Yb - 8), (xf, Yb + g_ + 8), 'axis')
    F.line((xf - 9, Yb), (xf - 9, Yb + g_), 'hidden')
    F.line((xf + 9, Yb), (xf + 9, Yb + g_), 'hidden')

# --- колесо (вид по оси колеса)
F.circle((0, aw), G['dam2'] / 2)
F.circle((0, aw), G['d2'] / 2, 'axis')
F.circle((0, aw), G['df2'] / 2, 'hidden')
F.circle((0, aw), R['D0'] / 2 - R['S0'], 'thin')
F.circle((0, aw), R['dst'] / 2)
F.circle((0, aw), R['dk_t'] / 2)
F.line((-9, aw + R['dk_t'] / 2 - 0.5), (-9, aw + R['dk_t'] / 2 + 4.4))
F.line((9, aw + R['dk_t'] / 2 - 0.5), (9, aw + R['dk_t'] / 2 + 4.4))
F.line((-9, aw + R['dk_t'] / 2 + 4.4), (9, aw + R['dk_t'] / 2 + 4.4))
for k in range(4):           # винты крепления венца
    ang = radians(45 + 90 * k)
    F.circle((R['D0'] / 2 * cos(ang), aw + R['D0'] / 2 * sin(ang)), 4, 'thin')

# --- червяк, подшипники, крышки
shaft(F, G['worm'], ch=(1.0, 1.0))
for yy, kind in ((G['df1'] / 2, 'hidden'), (G['d1'] / 2, 'axis')):
    F.line((-G['b1'] / 2, yy), (G['b1'] / 2, yy), kind)
    F.line((-G['b1'] / 2, -yy), (G['b1'] / 2, -yy), kind)
# шпоночный паз на конце червяка
xk = G['worm_x_end_left'] + (R['l_b'] - R['l_kb']) / 2
F.poly([(xk + 4, 4), (xk + R['l_kb'] - 4, 4), (xk + R['l_kb'], 0), (xk + R['l_kb'] - 4, -4),
        (xk + 4, -4), (xk, 0)])
bearing(F, -LBN2, -LBV2, R['dp_b'], Bb['D'])
bearing(F, LBN2, LBV2, R['dp_b'], Bb['D'])
cap_through(F, -Xf, -LBN2, G['cap_b_e'], Rb_w, G['cap_b_d4'] / 2, 29, 20, bolt_r=G['cap_b_d3'] / 2, bolt_d=8)
cap_blind(F, Xf, LBN2, G['cap_b_e'], Rb_w, G['cap_b_d4'] / 2, 31, bolt_r=G['cap_b_d3'] / 2, bolt_d=8)
# уровень масла
oil = G['oil']
F.line((-Xi + 2, oil), (-LBV2 - 0.5, oil), 'thin')
F.line((LBV2 + 0.5, oil), (Xi - 2, oil), 'thin')
F.text((-Xi + 4, oil + 1), 'уровень масла', 3)
# пробка сливная (на передней стенке, видна по оси)
F.poly([(11 * cos(radians(30 + 60 * k)), Ybi + 9 + 11 * sin(radians(30 + 60 * k))) for k in range(6)], 'thin')
F.text((14, Ybi + 2), 'пробка M16×1,5', 3)

# --- размеры вида спереди
F.vdim(0, aw, -Xo - Kk - 14, f'aw = {fmt(aw)}', ref0=-Xf - 12, ref1=-Xo - Kk)
F.vdim(Yb, 0, -Xo - Kf - 12, f'{fmt(-Yb)}', ref0=-Xo - Kf, ref1=-Xf - 12)
F.vdim(aw, G['Y_top'], -Xo - Kk - 14, f'{fmt(G["Y_top"] - aw)}', ref1=-6)
F.vdim(Yb, G['Y_top'], Xo + Kf + 14, f'H = {fmt(G["H"])}', ref0=Xo + Kf, ref1=6, left=False)
F.vdim(Ybi, -G['da1'] / 2, 30, f'b0={fmt(-G["da1"]/2 - Ybi)}', ref0=G['b1'] / 2 - 4, ref1=G['b1'] / 2 - 4, left=False)
F.vdim(Yb, Ybi, 55, f'{fmt(G["delta"])}', ref0=Xi, left=False)
F.vdim(aw + R['dam2'] / 2, aw + Ri, 12, f'a={fmt(G["a"])}', ref0=0, ref1=0, left=False)
# горизонтальные (снизу)
F.hdim(-Xi, Xi, Yb - 14, f'{fmt(2 * Xi)} (внутр.)', ref0=Ybi, ref1=Ybi, above=True)
F.hdim(-Xo, Xo, Yb - 26, f'{fmt(2 * Xo)}', ref0=Yb, ref1=Yb)
F.hdim(-Xo - Kf, Xo + Kf, Yb - 38, f'{fmt(G["Lx_base"])}', ref0=Yb, ref1=Yb)
F.hdim(-(Xo + Kf - cf), Xo + Kf - cf, Yb - 50, f'{fmt(2 * (Xo + Kf - cf))} (фунд. болты)',
       ref0=Yb - 8, ref1=Yb - 8)
# вдоль червяка (сверху над осью червяка, внутри корпуса не помещается — вниз под червяком)
yd = -Rboss_w
F.hdim(-LBV2, LBV2, yd, f'LБВ = {fmt(G["LBV"])}', ref0=-Rb_w, ref1=-Rb_w, above=False)
F.hdim(-G['b1'] / 2, G['b1'] / 2, -G['da1'] / 2 - 4, f'b1 = {fmt(G["b1"])}', ref0=-G['da1'] / 2, ref1=-G['da1'] / 2, above=False)
F.hdim(-Xf, Xf, Yb - 62, f'{fmt(2 * Xf)} (торцы приливов)', ref0=-Rboss_w, ref1=-Rboss_w)
F.hdim(G['worm_x_end_left'], -Xf - G['cap_b_e'], 22, f'{fmt(-G["worm_x_end_left"] - Xf - G["cap_b_e"])}',
       ref0=R['d_b'] / 2, ref1=G['cap_b_d4'] / 2)
F.hdim(G['worm_x_end_left'], 0, R['d_b'] / 2 + 52, f'{fmt(-G["worm_x_end_left"])}',
       ref0=R['d_b'] / 2, ref1=aw - 4)
F.hdim(G['worm_x_end_left'], G['worm_x_end_left'] + R['l_b'], -R['d_b'] / 2 - 6, f'{fmt(R["l_b"])}',
       ref0=-R['d_b'] / 2, ref1=-R['dp_b'] / 2, above=False)
F.hdim(-Xo - Kk, -Xo, aw + tf1 + 14, f'K={fmt(Kk)}', ref0=aw + tf1, ref1=aw + tf1)
# диаметры
F.dia(G['worm_x_end_left'] + 10, R['d_b'], 'Ø28')
F.dia(-128 - 18, R['dp_b'], 'Ø35')
F.dia(-75, R['dbp_b'], 'Ø45')
F.dia(-20, G['da1'], 'Ø75,6')
F.dia(-Xf + 6, Bb['D'], 'Ø80')
F.dia(-Xf - G['cap_b_e'] - 5, G['cap_b_d4'], 'Ø116')
F.dia(LBN2 + 6, G['Dp_b'], 'Ø110')
# размеры колеса (радиальные — выноски)
F.leader((G['dam2'] / 2 * cos(radians(60)), aw + G['dam2'] / 2 * sin(radians(60))), (70, aw + 150),
         f'Ø{fmt(round(G["dam2"], 1))} (daм2)')
F.leader((G['d2'] / 2 * cos(radians(70)), aw + G['d2'] / 2 * sin(radians(70))), (45, aw + 160),
         f'Ø{fmt(G["d2"])} (d2)')
F.leader((R['dst'] / 2 * cos(radians(120)), aw + R['dst'] / 2 * sin(radians(120))), (-95, aw + 60),
         f'Ø{R["dst"]} ступица')
F.leader((Ri * cos(radians(135)), aw + Ri * sin(radians(135))), (-150, aw + 150),
         f'R{fmt(Ri)} внутр. крышки')
F.leader((-LBV2 + 2, cup - 1), (-95, 95), 'стакан, стенка 8')
F.leader((-Xo - Kk + 4, aw + 4), (-150, aw + 45), 'фланец разъёма 12+11')
F.leader((-Xo - 20, Yb + 6), (-165, Yb + 45), f'лапа g={fmt(g_)}')
F.text((-Xo - Kf, G['Y_top'] + 22), 'ВИД СПЕРЕДИ — разрез по оси червяка', 5)

# ================================================================= ВИД СЛЕВА
L = View(700, 175)
Zi, Zo, Zf = G['Z_in'], G['Z_out'], G['Zface']
Rb_t = Bt['D'] / 2
Rboss_t = G['Dp_t'] / 2
LTV2, LTN2 = G['LTV'] / 2, G['LTN'] / 2
Ytop, Ytop_in = G['Y_top'], G['Y_top_in']

L.line((G['slow_z_end_left'] - 12, aw), (Zf + 30, aw), 'axis')
L.line((0, Yb - 10), (0, Ytop + 10), 'axis')
L.line((-Zi - 6, 0), (Zi + 6, 0), 'axis')

body = [(-Zi, Ybi), (Zi, Ybi), (Zi, aw - Rb_t), (Zf, aw - Rb_t), (Zf, aw - Rboss_t), (Zo, aw - Rboss_t),
        (Zo, Yb + g_), (Zo + Kf, Yb + g_), (Zo + Kf, Yb), (-Zo - Kf, Yb), (-Zo - Kf, Yb + g_),
        (-Zo, Yb + g_), (-Zo, aw - Rboss_t), (-Zf, aw - Rboss_t), (-Zf, aw - Rb_t), (-Zi, aw - Rb_t)]
L.hatch(body)
lid2 = [(-Zi, aw + Rb_t), (-Zi, Ytop_in), (Zi, Ytop_in), (Zi, aw + Rb_t), (Zf, aw + Rb_t), (Zf, aw + Rboss_t),
        (Zo, aw + Rboss_t), (Zo, Ytop), (-Zo, Ytop), (-Zo, aw + Rboss_t), (-Zf, aw + Rboss_t), (-Zf, aw + Rb_t)]
L.hatch(lid2, angle=-45)
# видимые контуры фланцев разъёма за плоскостью разреза
for sgn in (1, -1):
    L.line((sgn * Zf, aw - tf), (sgn * (Zo + 4), aw - tf), 'main')
    L.line((sgn * Zf, aw + tf1), (sgn * (Zo + 4), aw + tf1), 'main')
L.line((-Zf, aw), (-Zf - 0.01, aw), 'main')
# смотровой люк
L.rect(-50, Ytop, 50, Ytop + 4)
L.rect(-12, Ytop + 4, 12, Ytop + 14)
L.text((52, Ytop + 1), 'люк 100×75, болты M8', 3)
# фундаментные отверстия
for sgn in (1, -1):
    zf = sgn * (Zo + Kf - cf)
    L.line((zf, Yb - 8), (zf, Yb + g_ + 8), 'axis')
    L.line((zf - 9, Yb), (zf - 9, Yb + g_), 'hidden')
    L.line((zf + 9, Yb), (zf + 9, Yb + g_), 'hidden')

# --- колесо в разрезе
hub0, hub1 = -R['lst2'] / 2, R['lst2'] / 2
rk, rst = R['dk_t'] / 2, R['dst'] / 2
b2 = G['b2']
D0 = R['D0'] / 2
rin_c = D0 - R['S0']
C = R['C']
hb, tb = R['hb'], R['tb']
xb0, xb1 = -b2 / 2, b2 / 2
center = [(hub0, rk), (hub1, rk), (hub1, rst), (C / 2, rst), (C / 2, rin_c), (xb1, rin_c), (xb1, D0),
          (xb0, D0), (xb0, D0 + tb), (xb0 - hb, D0 + tb), (xb0 - hb, rin_c), (-C / 2, rin_c), (-C / 2, rst),
          (hub0, rst)]
ram, f = G['dam2'] / 2, R['fw']
rim = [(xb0, D0 + tb), (xb0, ram - f), (xb0 + f, ram), (xb1 - f, ram), (xb1, ram - f), (xb1, D0), (xb0 + 0.01, D0),
       (xb0 + 0.01, D0 + tb)]
# нижняя половина венца: вершины зубьев в среднем сечении — дуга радиуса aw − da2/2 вокруг оси червяка,
# ограниченная цилиндром daм2
Rt = aw - G['da2'] / 2
phi = degrees(asin(sqrt(1 - ((aw - ram) / Rt) ** 2)))
throat = [(Rt * sin(radians(t)), aw - Rt * cos(radians(t))) for t in [-phi + 2 * phi * i / 30 for i in range(31)]]
rim_low = ([(xb0, D0 + tb), (xb0, ram)] + throat +
           [(xb1, ram), (xb1, D0), (xb0 + 0.01, D0), (xb0 + 0.01, D0 + tb)])
for k in (1, -1):
    L.hatch([(z, aw + k * r) for z, r in center], step=3.0, angle=45 * k)
    L.hatch([(z, aw + k * r) for z, r in (rim if k == 1 else rim_low)], step=1.6, angle=-45 * k)
    L.line((xb0, aw + k * G['df2'] / 2), (xb1, aw + k * G['df2'] / 2), 'hidden')
    L.line((xb0, aw + k * G['d2'] / 2), (xb1, aw + k * G['d2'] / 2), 'axis')
# --- червяк в сечении
L.circle((0, 0), G['da1'] / 2)
L.circle((0, 0), G['d1'] / 2, 'axis')
L.circle((0, 0), G['df1'] / 2, 'hidden')
L.circle((0, 0), R['dbp_b'] / 2 + 0.01, 'thin')
# --- тихоходный вал, подшипники, втулка, крышки
shaft(L, G['slow'], yc=aw, ch=(2.0, 2.0))
zk = G['slow_z_end_left'] + (R['l_t'] - R['l_kt']) / 2
L.poly([(zk + 7, aw + 7), (zk + R['l_kt'] - 7, aw + 7), (zk + R['l_kt'], aw), (zk + R['l_kt'] - 7, aw - 7),
        (zk + 7, aw - 7), (zk, aw)])
bearing(L, -LTN2, -LTV2, R['dp_t'], Bt['D'], yc=aw)
bearing(L, LTN2, LTV2, R['dp_t'], Bt['D'], yc=aw)
for k in (1, -1):   # распорная втулка
    L.hatch([(-LTV2, aw + k * 30), (hub0, aw + k * 30), (hub0, aw + k * 36), (-LTV2, aw + k * 36)], step=2.0)
cap_through(L, -Zf, -LTN2, G['cap_t_e'], Rb_t, G['cap_t_d4'] / 2, 42.5, 31, yc=aw,
            bolt_r=G['cap_t_d3'] / 2, bolt_d=10)
cap_blind(L, Zf, LTN2, G['cap_t_e'], Rb_t, G['cap_t_d4'] / 2, 42, yc=aw, bolt_r=G['cap_t_d3'] / 2, bolt_d=10)
# масло
L.line((-Zi + 2, oil), (-G['da1'] / 2 - 1, oil), 'thin')
L.line((G['da1'] / 2 + 1, oil), (Zi - 2, oil), 'thin')
# маслоуказатель жезловый (наклонный, справа)
p0, p1 = (Zo + 2, Yb + g_ + 40), (Zo + 32, Yb + g_ + 80)
L.line(p0, p1, 'main')
L.line((Zi, oil - 18), p0, 'thin')
L.text((p1[0] + 2, p1[1]), 'маслоуказатель', 3)

# --- размеры вида слева
L.hdim(-Zi, Zi, Ybi + 8, f'LТВ={fmt(G["LTV"])}', above=True)
L.hdim(-Zo, Zo, Yb - 14, f'{fmt(2 * Zo)}', ref0=Yb, ref1=Yb)
L.hdim(-Zo - Kf, Zo + Kf, Yb - 26, f'{fmt(G["Lz_base"])}', ref0=Yb, ref1=Yb)
L.hdim(-(Zo + Kf - cf), Zo + Kf - cf, Yb - 38, f'{fmt(2 * (Zo + Kf - cf))} (фунд. болты)', ref0=Yb - 8, ref1=Yb - 8)
L.hdim(-LTN2, LTN2, Ytop + 18, f'LТН={fmt(G["LTN"])}', ref0=aw + Rb_t, ref1=aw + Rb_t)
L.hdim(-Zf, Zf, Ytop + 30, f'{fmt(2 * Zf)} (торцы приливов)', ref0=aw + Rboss_t, ref1=aw + Rboss_t)
L.hdim(hub0, hub1, aw - rst - 6, f'lст={fmt(R["lst2"])}', ref0=aw - rst, ref1=aw - rst, above=False)
L.hdim(xb0, xb1, aw + ram + 5, f'b2={fmt(b2)}', ref0=aw + ram - f, ref1=aw + ram - f)
L.hdim(G['slow_z_end_left'], G['slow_z_end_left'] + R['l_t'], aw - 40, f'{fmt(R["l_t"])}',
       ref0=aw - R['d_t'] / 2, ref1=aw - R['dp_t'] / 2, above=False)
L.hdim(G['slow_z_end_left'], 0, aw + 95, f'{fmt(-G["slow_z_end_left"])}', ref0=aw + R['d_t'] / 2, ref1=Ytop - 20)
L.dia(G['slow_z_end_left'] + 14, R['d_t'], 'Ø50', yc=aw)
L.dia(-115, R['dp_t'], 'Ø60', yc=aw)
L.dia(-12, R['dk_t'], 'Ø63', yc=aw)
L.dia(41, R['dbp_t'], 'Ø71', yc=aw)
L.dia(-Zf + 6, Bt['D'], 'Ø110', yc=aw)
L.dia(-Zf - G['cap_t_e'] - 5, G['cap_t_d4'], 'Ø155', yc=aw)
L.dia(Zf - 6, G['Dp_t'], 'Ø148', yc=aw)
L.dia(xb1 - 4, G['dam2'], 'Ø239', yc=aw)
L.vdim(Ytop_in, Ytop, Zo + 10, f'{fmt(G["delta1"])}', ref0=Zo, ref1=Zo, left=False)
L.vdim(Ybi, Yb + g_, -Zo - Kf - 8, f'g={fmt(g_)}', ref1=-Zo - Kf)
L.text((-Zo - Kf, Ytop + 22), 'ВИД СЛЕВА — разрез по оси колеса', 5)

# ================================================================= рамка и надписи
S.rect(20, 5, W - 5, H - 5, 'main')
S.text((30, H - 18), 'Эскизная компоновка червячного редуктора (Власов М.Г., ТФ-07-24) — М 1:1', 6)
S.text((30, H - 27), f"u = 18; aw = {aw} мм; m = 6,3; q = 10; z1 = 2; z2 = 36; T2 = {R['T2']} Н·м; "
       f"подшипники: червяк {Bb['name']} (35×80×23), колесо {Bt['name']} (60×110×24); "
       f"корпус СЧ15, стенка {G['delta']} мм, зазор a = {G['a']} мм", 3.5)
notes = ['Все размеры в мм. Начало отсчёта — середина червяка на его оси; ось колеса выше на aw = 140.',
         'Крышки подшипников накладные (червяк: M8×4, Ø116; колесо: M10×6, Ø155). Регулировка — набор прокладок под фланцем крышки.',
         'Подшипники обеих опор установлены враспор. Манжеты: 35×58×10 (червяк), 60×85×10 (тихоходный вал).',
         f'Масло — до центра нижнего тела качения подшипника червяка (≈{fmt(-oil)} мм ниже оси червяка).']
for i, n in enumerate(notes):
    S.text((30, H - 40 - 5.5 * i), n, 3.2)

S.to_matplotlib(OUT + 'Компоновка_редуктора.pdf', OUT + '_компоновка/Компоновка_редуктора.png', dpi=150)
S.to_dxf(OUT + 'Компоновка_редуктора.dxf')
print('ok', len(S.items))
