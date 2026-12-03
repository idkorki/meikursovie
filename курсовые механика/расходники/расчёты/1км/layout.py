"""Эскизная компоновка червячного редуктора по Дунаеву (рис. 3.6, 17.31), масштаб 1:1, лист А1.

Запуск: python3 layout.py -> out/Компоновка_редуктора.pdf, .png, .dxf
Вид спереди — разрез А-А по оси червяка; вид слева — разрез Б-Б по оси колеса.
Все размеры берутся из calc.py.
"""
import os
from math import sqrt, asin, degrees, cos, sin, radians
import calc as C
from calc import R, G
from sheet import Sheet

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'out')
os.makedirs(OUT, exist_ok=True)
W, H = 841, 594
S = Sheet(W, H)


def fmt(v):
    return f'{v:g}'.replace('.', ',')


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

    def dia(self, x, d, text, yc=0):
        """Диаметральный размер поперек горизонтальной оси (на линии x)."""
        S.line(self.P(x, yc - d / 2), self.P(x, yc + d / 2), 'dim')
        S.arrow(self.P(x, yc - d / 2), self.P(x, yc))
        S.arrow(self.P(x, yc + d / 2), self.P(x, yc))
        S.text(self.P(x - 0.8, yc + d / 4), text, 3.5, 90, 'center', 'bottom', 'dim')

    def leader(self, p, q, text):
        S.leader(self.P(*p), self.P(*q), text)

    def pos(self, p, q, n):
        """Номер позиции на полке выноски."""
        S.leader(self.P(*p), self.P(*q), str(n), size=5)


# ------------------------------------------------------------------ элементы
def shaft(v, steps, yc=0, ch=(1.0, 1.0)):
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


def key_slot(v, x0, l, b, yc=0):
    """Шпоночный паз в плане (скругленные концы)."""
    rr = b / 2
    n = 10
    right = [(x0 + l - rr + rr * cos(radians(-90 + 180 * i / n)), yc + rr * sin(radians(-90 + 180 * i / n)))
             for i in range(n + 1)]
    left = [(x0 + rr - rr * cos(radians(-90 + 180 * i / n)), yc - rr * sin(radians(-90 + 180 * i / n)))
            for i in range(n + 1)]
    v.poly(right + left)


def ball_bearing(v, x0, x1, d, D, yc=0):
    xl, xr = min(x0, x1), max(x0, x1)
    w = xr - xl
    rb = (D - d) / 4 * 0.62
    rc = (D + d) / 4
    for s in (1, -1):
        v.rect(xl, yc + s * d / 2, xr, yc + s * D / 2)
        v.circle(((xl + xr) / 2, yc + s * rc), rb)
        v.line((xl, yc + s * (rc - rb * 0.75)), ((xl + xr) / 2 - rb * 0.66, yc + s * (rc - rb * 0.75)), 'thin')
        v.line(((xl + xr) / 2 + rb * 0.66, yc + s * (rc - rb * 0.75)), (xr, yc + s * (rc - rb * 0.75)), 'thin')
        v.line((xl, yc + s * (rc + rb * 0.75)), ((xl + xr) / 2 - rb * 0.66, yc + s * (rc + rb * 0.75)), 'thin')
        v.line(((xl + xr) / 2 + rb * 0.66, yc + s * (rc + rb * 0.75)), (xr, yc + s * (rc + rb * 0.75)), 'thin')


def tapered(v, x_cup, x_cone, d, D, yc=0):
    """Конический роликоподшипник: x_cup — широкий торец наружного кольца, x_cone — торец
    внутреннего кольца (широкий торец конуса) с другой стороны. Ролик наклонен к оси."""
    s_ax = 1 if x_cone > x_cup else -1
    xl, xr = min(x_cup, x_cone), max(x_cup, x_cone)
    w = xr - xl
    for s in (1, -1):
        y0, y1 = yc + s * d / 2, yc + s * D / 2
        h = abs(y1 - y0)
        v.rect(xl, min(y0, y1), xr, max(y0, y1))
        # ролик: большой торец у x_cone, ближе к наружному кольцу у x_cup
        xa = x_cup + s_ax * 0.18 * w
        xb = x_cone - s_ax * 0.12 * w
        pts = [(xa, y0 + s * 0.42 * h), (xb, y0 + s * 0.22 * h), (xb, y0 + s * 0.62 * h), (xa, y0 + s * 0.78 * h)]
        v.poly(pts, 'thin')
        v.line((xl, y0 + s * 0.15 * h), (xr, y0 + s * 0.15 * h), 'thin')
        v.line((xl, y1 - s * 0.12 * h), (xr, y1 - s * 0.12 * h), 'thin')


def screw_axial(v, face, sgn, y, d, head_out, depth, kind='main'):
    """Винт с шестигранной головкой, ось параллельна оси вала; face — торец, на который
    опирается головка; sgn — направление наружу; depth — заход в прилив."""
    k = 0.65 * d
    s_ = 1.6 * d
    xo = face + sgn * k
    v.rect(min(face, xo), y - s_ / 2, max(face, xo), y + s_ / 2, kind)
    v.line((face + sgn * k / 2, y - s_ / 2), (face + sgn * k / 2, y + s_ / 2), 'thin')
    xi = face - sgn * depth
    v.line((xo + sgn * 2, y), (xi - sgn * 2, y), 'axis')
    v.line((face, y - d / 2), (xi, y - d / 2), 'thin' if kind == 'main' else 'hidden')
    v.line((face, y + d / 2), (xi, y + d / 2), 'thin' if kind == 'main' else 'hidden')
    v.line((xi, y - d / 2), (xi, y + d / 2), 'thin' if kind == 'main' else 'hidden')


def seal(v, x0, x1, r_in, r_out, yc=0):
    for s in (1, -1):
        a, b = sorted((yc + s * r_in, yc + s * r_out))
        v.rect(min(x0, x1), a, max(x0, x1), b)
        v.line((min(x0, x1), a), (max(x0, x1), b), 'thin')
        v.line((min(x0, x1), b), (max(x0, x1), a), 'thin')


def cover_through(v, face, sgn, spig, Rb, Rf, Rseal, rs, seal_w, Db, d_scr, yc=0, n_hatch=-45):
    """Привертная сквозная крышка с манжетой (Дунаев, рис. 8.2, в)."""
    x_in = face - sgn * spig
    x_fl = face + sgn * 8
    x_out = x_fl + sgn * 5
    xp = x_out - sgn * (seal_w + 1)
    for s in (1, -1):
        prof = [(x_in, rs + 1.5), (x_in, Rb), (face, Rb), (face, Rf), (x_fl, Rf), (x_fl, Rseal + 4),
                (x_out, Rseal + 4), (x_out, Rseal), (xp, Rseal), (xp, rs + 1.5)]
        v.hatch([(x, yc + s * y) for x, y in prof], step=2.0, angle=n_hatch * s)
        screw_axial(v, x_fl, sgn, yc + s * Db / 2, d_scr, True, 2 * d_scr)
        # прокладка под фланцем
        v.line((face + sgn * 0.6, yc + s * Rb), (face + sgn * 0.6, yc + s * (Rf - 2)), 'thin')
    seal(v, x_out - sgn * 1, x_out - sgn * (seal_w + 1), rs, Rseal, yc)
    return x_out


def cover_blind(v, face, sgn, spig, Rb, Rf, Db, d_scr, rec_r, rec_depth, dome, yc=0):
    """Привертная глухая крышка (рис. 8.2, а, г) с выточкой под концевую шайбу."""
    x_in = face - sgn * spig
    x_fl = face + sgn * 8
    x_rec = x_in + sgn * rec_depth
    x_dome = x_fl + sgn * dome
    pts = [(x_in, rec_r), (x_in, Rb), (face, Rb), (face, Rf), (x_fl, Rf), (x_fl, rec_r + 4),
           (x_dome, rec_r + 4), (x_dome, -rec_r - 4), (x_fl, -rec_r - 4), (x_fl, -Rf), (face, -Rf),
           (face, -Rb), (x_in, -Rb), (x_in, -rec_r), (x_rec, -rec_r), (x_rec, rec_r)]
    v.hatch([(x, yc + y) for x, y in pts], step=2.0, angle=-45)
    for s in (1, -1):
        screw_axial(v, x_fl, sgn, yc + s * Db / 2, d_scr, True, 2 * d_scr)
        v.line((face + sgn * 0.6, yc + s * Rb), (face + sgn * 0.6, yc + s * (Rf - 2)), 'thin')
    return x_dome


def socket_screw(v, x, y_top, length, d, hole_to):
    """Винт с цилиндрической головкой (ГОСТ 11738) сверху вниз; y_top — опорный торец головки."""
    D = 1.6 * d
    v.rect(x - D / 2, y_top, x + D / 2, y_top + d)
    v.line((x - 0.4 * d, y_top + d), (x - 0.4 * d, y_top + 0.5 * d), 'thin')
    v.line((x + 0.4 * d, y_top + d), (x + 0.4 * d, y_top + 0.5 * d), 'thin')
    v.line((x, y_top + d + 3), (x, hole_to - 3), 'axis')
    v.line((x - d / 2, y_top), (x - d / 2, y_top - length))
    v.line((x + d / 2, y_top), (x + d / 2, y_top - length))
    v.line((x - d / 2, y_top - length), (x + d / 2, y_top - length))
    v.line((x - 0.42 * d, y_top - length), (x - 0.42 * d, y_top - length + 1.5 * d), 'thin')
    v.line((x + 0.42 * d, y_top - length), (x + 0.42 * d, y_top - length + 1.5 * d), 'thin')


aw = C.aw
R1 = C.R1
dl = C.delta
yF, yB, yS = C.y_floor, C.y_bot, C.y_split
bfl, b1fl = C.b_fl, 14.0
K1 = C.K1_fl
xin = C.xin
xL, xR = C.x_face_L, C.x_face_R
Xi, Xo = R1, R1 + dl                 # стенки поперек оси червяка (по x)
Xf = Xo + K1                         # край фланца разъема
Rcov = R1 + C.delta1                 # наружный радиус крышки корпуса
y_top = aw + Rcov
lug = 30                             # вылет фундаментных лап
x_fb = Xo + 18                       # ось фундаментного винта
Rb_w, Rpad_w = C.B308['D'] / 2, C.cov_b['Df'] / 2
Rblk = Rb_w + dl                      # радиус прилива внутри корпуса

# =========================================================== ВИД СПЕРЕДИ (разрез А-А)
F = View(285, 168)
F.line((-228, 0), (Xf + 25, 0), 'axis')
F.line((0, yB - 10), (0, y_top + 30), 'axis')
F.line((-Xi - 8, aw), (Xi + 8, aw), 'axis')

left_up = [(-xL, Rb_w), (-xin, Rb_w), (-xin, Rblk), (-Xi, Rblk), (-Xi, yS), (-Xf, yS), (-Xf, yS - bfl),
           (-Xo, yS - bfl), (-Xo, Rpad_w), (-xL, Rpad_w)]
right_up = [(xR, Rb_w), (xin, Rb_w), (xin, 40), (xin - 4, 40), (xin - 4, Rblk), (Xi, Rblk), (Xi, yS),
            (Xf, yS), (Xf, yS - bfl), (Xo, yS - bfl), (Xo, Rpad_w), (xR, Rpad_w)]
low = [(-xL, -Rb_w), (-xin, -Rb_w), (-xin, yF), (xin - 4, yF), (xin - 4, -40), (xin, -40), (xin, -Rb_w),
       (xR, -Rb_w), (xR, -Rpad_w), (Xo, -Rpad_w), (Xo, yB), (-Xo, yB), (-Xo, -Rpad_w), (-xL, -Rpad_w)]
F.hatch(left_up)
F.hatch(right_up)
F.hatch(low)
# фундаментные лапы (по углам корпуса, за плоскостью разреза)
for s in (1, -1):
    F.poly([(s * Xo, yB), (s * (Xo + lug), yB), (s * (Xo + lug), yB + C.h_base), (s * Xo, yB + C.h_base)], 'main',
           closed=False)
    F.line((s * x_fb, yB - 6), (s * x_fb, yB + C.h_base + 6), 'axis')
    for dx in (-7, 7):
        F.line((s * x_fb + dx, yB), (s * x_fb + dx, yB + C.h_base), 'hidden')
# крышка корпуса (разрез)
a0 = degrees(asin(b1fl / Rcov))
arc_out = [(Rcov * cos(radians(t)), aw + Rcov * sin(radians(t))) for t in
           [a0 + (180 - 2 * a0) * i / 72 for i in range(73)]]
arc_in = [(R1 * cos(radians(t)), aw + R1 * sin(radians(t))) for t in [180 - 180 * i / 72 for i in range(73)]]
lid = [(Xf, yS), (Xf, yS + b1fl)] + arc_out + [(-Xf, yS + b1fl), (-Xf, yS)] + arc_in
F.hatch(lid, angle=-45)
F.line((-Xf, yS), (Xf, yS), 'main')
# смотровой люк, крышка люка, отдушина
F.rect(-45, y_top - 3, 45, y_top + 2)
F.rect(-50, y_top + 2, 50, y_top + 6)
F.rect(-7, y_top + 6, 7, y_top + 16)
F.rect(-4, y_top + 16, 4, y_top + 19)
for xs_ in (-40, 40):
    F.rect(xs_ - 5, y_top + 6, xs_ + 5, y_top + 10)
# проушины на крышке (разрез)
for s in (1, -1):
    t1, t2, tm = (35, 55, 45) if s > 0 else (125, 145, 135)
    p1 = (Rcov * cos(radians(t1)), aw + Rcov * sin(radians(t1)))
    p2 = (Rcov * cos(radians(t2)), aw + Rcov * sin(radians(t2)))
    p3 = ((Rcov + 26) * cos(radians(tm)), aw + (Rcov + 26) * sin(radians(tm)))
    F.hatch([p1, p3, p2], step=2.5, angle=-45)
    F.circle(((Rcov + 13) * cos(radians(tm)), aw + (Rcov + 13) * sin(radians(tm))), 7)
# винт и штифт на коротких сторонах фланца разъема
xs_scr = Xo + C.C1_fl
socket_screw(F, xs_scr, yS + b1fl, 30, 10, yS - bfl)
F.poly([(-xs_scr - 4, yS + b1fl + 4), (-xs_scr + 4, yS + b1fl + 4), (-xs_scr + 3.2, yS - bfl),
        (-xs_scr - 3.2, yS - bfl)])

# --- колесо (вид, без разреза, как на образце)
F.circle((0, aw), C.dam2 / 2)
F.circle((0, aw), C.d2 / 2, 'axis')
F.circle((0, aw), C.df2 / 2, 'hidden')
F.circle((0, aw), C.D0 / 2, 'thin')
F.circle((0, aw), C.D_rim_in / 2, 'thin')
F.circle((0, aw), C.dst / 2)
F.circle((0, aw), C.d_t4 / 2)
kb = C.key_k
F.hatch([(-kb['b'] / 2, aw + C.d_t4 / 2 - kb['t1']), (kb['b'] / 2, aw + C.d_t4 / 2 - kb['t1']),
         (kb['b'] / 2, aw + C.d_t4 / 2 - kb['t1'] + kb['h']), (-kb['b'] / 2, aw + C.d_t4 / 2 - kb['t1'] + kb['h'])],
        step=1.5)
for k in range(3):
    ang = radians(90 + 120 * k)
    F.circle((C.D0 / 2 * cos(ang), aw + C.D0 / 2 * sin(ang)), C.d_scr / 2, 'thin')

# --- червяк, подшипники, крышки
sb = G['steps_b']
shaft(F, sb)
for yy, kind in ((C.df1 / 2, 'hidden'), (C.d1 / 2, 'axis')):
    F.line((-C.b1 / 2, yy), (C.b1 / 2, yy), kind)
    F.line((-C.b1 / 2, -yy), (C.b1 / 2, -yy), kind)
xe0 = sb[0][0]
key_slot(F, xe0 + 3.5, C.key_b['l'], C.key_b['b'])
# плавающая опора 308 + упорное кольцо
fA0, fA1 = G['fA']
ball_bearing(F, fA0, fA1, 40, 90)
for s in (1, -1):
    F.rect(G['x_ring'] - 0.9, s * 19.0, G['x_ring'] + 0.9, s * 24.5)
# фиксирующая опора: 2 x 1027308А по схеме «X» (широкие торцы наружных колец наружу)
fB0, fB1 = G['fB']
xm = (fB0 + fB1) / 2
tapered(F, fB0, xm, 40, 90)
tapered(F, fB1, xm, 40, 90)
# концевая шайба и винт
F.rect(fB1, -25, fB1 + 6, 25)
F.hatch([(fB1, 4), (fB1 + 6, 4), (fB1 + 6, 25), (fB1, 25)], step=1.5, outline=False)
F.hatch([(fB1, -25), (fB1 + 6, -25), (fB1 + 6, -4), (fB1, -4)], step=1.5, outline=False)
screw_axial(F, fB1 + 6, 1, 0, 8, True, 22)
# крышки
cov_l_out = cover_through(F, -xL, -1, 6, Rb_w, Rpad_w, C.seal_b['D'] / 2, C.seal_b['d'] / 2, C.seal_b['h'],
                          C.cov_b['Db'], 8)
cover_blind(F, xR, 1, 6, Rb_w, Rpad_w, C.cov_b['Db'], 8, 30, 15, 7)
# муфта «Гурифлекс» (контур тонкими линиями, обрыв)
x_c0 = xe0
F.poly([(sb[0][1], 26), (x_c0, 26), (x_c0, 45), (x_c0 - 20, 45), (x_c0 - 20, -45), (x_c0, -45), (x_c0, -26),
        (sb[0][1], -26)], 'thin', closed=False)
F.line((sb[0][1], -26), (sb[0][1], 26), 'thin')
zz = [(x_c0 - 20 + (2 if i % 2 else -2), -45 + 90 * i / 8) for i in range(9)]
F.poly(zz, 'thin', closed=False)
# уровень масла
yo = G['y_oil']
F.line((-xin + 1, yo), (xin - 5, yo), 'thin')
F.text((10, yo + 0.8), 'уровень масла', 3)
for xx in (-30, -22, -14):
    F.line((xx, yo), (xx + 4, yo - 3), 'thin')

# ребра охлаждения на дальней стенке — штриховыми (за плоскостью разреза и за стенкой)
for xr_, Lr in G['ribs']:
    for dx in (-C.s_rib / 2, C.s_rib / 2):
        F.line((xr_ + dx, G['y_rib0']), (xr_ + dx, G['y_rib0'] + Lr), 'hidden')

# --- размеры вида спереди
F.vdim(0, aw, -236, f'aw = {fmt(aw)}', ref0=-226, ref1=-Xf)
F.vdim(yB, 0, -236, fmt(round(-yB, 1)), ref0=-Xo - lug, ref1=-226)
F.vdim(yB, y_top + 6, Xf + 28, f'H = {fmt(round(y_top + 6 - yB, 1))}', ref0=Xo + lug, ref1=52, left=False)
F.vdim(aw, y_top, -236, fmt(round(y_top - aw, 1)), ref1=-48)
F.vdim(yF, -C.da1 / 2, 40, f'b0 = {fmt(C.b0)}', ref0=xin - 4, ref1=C.b1 / 2, left=False)
F.vdim(yB, yF, 70, fmt(dl), ref0=xin - 4, left=False)
F.vdim(aw + C.dam2 / 2, aw + R1, 14, f'a = {fmt(C.a)}', ref0=0, ref1=0, left=False)
F.vdim(Rb_w, Rblk, -xin + 12, fmt(dl), ref0=-xin, ref1=-xin, left=False)
F.hdim(-xin, xin, yB - 12, fmt(2 * xin), ref0=yF, ref1=yF)
F.hdim(-Xi, Xi, yB - 24, f'{fmt(2 * Xi)} = daм2 + 2a', ref0=Rblk + 2, ref1=Rblk + 2)
F.hdim(-Xo, Xo, yB - 36, fmt(2 * Xo), ref0=yB, ref1=yB)
F.hdim(-Xo - lug, Xo + lug, yB - 48, fmt(2 * (Xo + lug)), ref0=yB, ref1=yB)
F.hdim(-x_fb, x_fb, yB - 60, f'{fmt(2 * x_fb)} (фунд. винты М{C.d_f})', ref0=yB - 6, ref1=yB - 6)
F.hdim(-xL, xR, -Rpad_w - 10, fmt(xL + xR), ref0=-Rpad_w, ref1=-Rpad_w, above=False)
F.hdim(-C.b1 / 2, C.b1 / 2, -C.da1 / 2 - 5, f'b1 = {fmt(C.b1)}', ref0=-C.da1 / 2, ref1=-C.da1 / 2, above=False)
F.hdim(G['xA'], G['xB'], Rpad_w + 8, f'l = {fmt(C.l_b)}', ref0=Rb_w, ref1=Rb_w)
F.hdim(G['xA'], 0, Rpad_w + 18, fmt(C.lA), ref0=Rpad_w + 8, ref1=C.da1 / 2)
F.hdim(sb[0][0], sb[0][1], -33, fmt(sb[0][1] - sb[0][0]), ref0=-16, ref1=-18, above=False)
F.hdim(sb[1][0], sb[1][1], -33, fmt(sb[1][1] - sb[1][0]), ref0=-18, ref1=-20, above=False)
F.hdim(G['x_Fm_b'], G['xA'], -58, f'lм = {fmt(C.c_b)}', ref0=-16, ref1=-45, above=False)
F.hdim(-Xf, -Xo, yS + b1fl + 26, f'K1 = {fmt(K1)}', ref0=yS + b1fl, ref1=yS + b1fl)
F.dia(sb[0][0] + 22, 32, 'Ø32')
F.dia(sb[1][0] + 10, 36, 'Ø36')
F.dia(-110, 40, 'Ø40')
F.dia(-70, 48, 'Ø48')
F.dia(-20, C.da1, 'Ø75,6')
F.dia(-xin - 3, 90, 'Ø90')
F.dia(xR + 4, C.cov_b['Df'], f"Ø{C.cov_b['Df']}")
F.dia(fB1 + 2.5, 50, '')
# выноски
F.leader((C.dam2 / 2 * cos(radians(62)), aw + C.dam2 / 2 * sin(radians(62))), (60, aw + 160),
         f'Ø{fmt(round(C.dam2, 1))} (daм2)')
F.leader((C.d2 / 2 * cos(radians(75)), aw + C.d2 / 2 * sin(radians(75))), (40, aw + 170), f'Ø{fmt(C.d2)} (d2)')
F.leader((C.dst / 2 * cos(radians(125)), aw + C.dst / 2 * sin(radians(125))), (-105, aw + 70),
         f'Ø{C.dst} ступица')
F.leader((C.D0 / 2 * cos(radians(-25)), aw + C.D0 / 2 * sin(radians(-25))), (95, aw - 35),
         f'Ø{C.D0} посадка венца')
F.leader((R1 * cos(radians(150)), aw + R1 * sin(radians(150))), (-175, aw + 150), f'R{fmt(round(R1, 1))}')
F.leader((-xin - 15, Rblk - 3), (-118, 92), 'прилив')
F.text((-Xf - 60, y_top + 46), 'А-А (разрез по оси червяка)', 5)

# позиции (вид спереди)
posF = [((30, -C.da1 / 2 + 3), (55, -60), 3), ((-110, 0), (-120, -112), 20), ((112, 30), (185, 112), 21),
        ((-152, 22), (-185, 70), 6), ((161, 20), (170, 58), 7), ((151, 15), (175, 30), 15),
        ((-60, y_top - 30), (-70, y_top + 22), 2), ((-60, yF - 5), (-65, yB - 4), 1), ((0, y_top + 4), (25, y_top + 28), 11),
        ((0, y_top + 17), (-30, y_top + 30), 12), ((-210, 30), (-220, 60), 18), ((-153, 26), (-200, 47), 23),
        ((-185, 0), (-215, 22), 25), ((G['x_ring'], 22), (-135, 72), 27), ((xs_scr, yS + b1fl + 6), (180, yS + 40), 28),
        ((-xL - 11, C.cov_b['Db'] / 2), (-190, 85), 29), ((-xs_scr, yS + b1fl), (-200, yS + 35), 31),
        ((-x_fb, yB + 10), (-205, yB + 22), 32), ((0, aw + C.D0 / 2), (30, aw + 125), 30), ((xR + 0.5, 55), (184, 76), 17)]
for p, q, n in posF:
    F.pos(p, q, n)

# =========================================================== ВИД СЛЕВА (разрез Б-Б)
L = View(658, 168)
Zi, Zo = C.z_in, C.z_wall_out
Zf = C.z_face_t
Rb_t, Rpad_t = C.B7209['D'] / 2, C.cov_t['Df'] / 2
st_ = G['steps_t']
L.line((st_[0][0] - 40, aw), (Zf + 25, aw), 'axis')
L.line((0, yB - 10), (0, y_top + 30), 'axis')
L.line((-Zi - 6, 0), (Zi + 6, 0), 'axis')

body = [(-Zi, yF), (Zi, yF), (Zi, aw - Rb_t), (Zf, aw - Rb_t), (Zf, aw - Rpad_t), (Zo, aw - Rpad_t), (Zo, yB),
        (-Zo, yB), (-Zo, aw - Rpad_t), (-Zf, aw - Rpad_t), (-Zf, aw - Rb_t), (-Zi, aw - Rb_t)]
L.hatch(body)
lid2 = [(-Zi, aw + Rb_t), (-Zi, y_top - C.delta1), (Zi, y_top - C.delta1), (Zi, aw + Rb_t), (Zf, aw + Rb_t),
        (Zf, aw + Rpad_t), (Zo, aw + Rpad_t), (Zo, y_top), (-Zo, y_top), (-Zo, aw + Rpad_t), (-Zf, aw + Rpad_t),
        (-Zf, aw + Rb_t)]
L.hatch(lid2, angle=-45)
for s in (1, -1):
    L.line((s * Zo, yS), (s * Zf, yS), 'main')          # стык фланцев на приливе
# люк, отдушина
L.rect(-45, y_top - 3, 45, y_top + 2)
L.rect(-50, y_top + 2, 50, y_top + 6)
L.rect(-7, y_top + 6, 7, y_top + 16)
L.rect(-4, y_top + 16, 4, y_top + 19)
# ребра (видимые за плоскостью разреза): ближнее x = ±35 ниже, дальние до фланца
r_near = min(Lr for _, Lr in G['ribs'])
r_far = max(Lr for _, Lr in G['ribs'])
for s in (1, -1):
    z0, z1 = s * Zo, s * (Zo + C.h_rib)
    L.poly([(z0, G['y_rib0']), (z1, G['y_rib0'] + 6), (z1, G['y_rib0'] + r_far), (z0, G['y_rib0'] + r_far)], 'main',
           closed=False)
    L.line((z0, G['y_rib0'] + r_near), (z1, G['y_rib0'] + r_near), 'main')
# лапы — штриховыми (за стенкой)
for s in (1, -1):
    for zz_ in (25, 65):
        L.line((s * zz_, yB), (s * zz_, yB + C.h_base), 'hidden')
    L.line((s * 25, yB + C.h_base), (s * 65, yB + C.h_base), 'hidden')
    L.line((s * 45, yB - 5), (s * 45, yB + C.h_base + 5), 'axis')
# винты у приливов (за плоскостью разреза) — штриховыми
for s in (1, -1):
    zs = s * (Zo + C.C1_fl)
    L.line((zs - 5, yS - bfl), (zs - 5, yS + b1fl + 10), 'hidden')
    L.line((zs + 5, yS - bfl), (zs + 5, yS + b1fl + 10), 'hidden')

# --- колесо в разрезе
rk = C.d_t4 / 2
rst = C.dst / 2
D0 = C.D0 / 2
rin_c = C.D_rim_in / 2
Cd = C.C_disk
hb, tb = C.h_bort, C.t_bort
h0, h1 = G['z_hub']
zb0, zb1 = -C.b2 / 2, C.b2 / 2
t2k = C.key_k['t2']
lk = C.key_k['l']
zk0 = h0 + (C.lst - lk) / 2
center_top = [(h0, rk), (zk0, rk), (zk0, rk + t2k), (zk0 + lk, rk + t2k), (zk0 + lk, rk), (h1, rk), (h1, rst),
              (Cd / 2, rst), (Cd / 2, rin_c), (zb1 + hb, rin_c), (zb1 + hb, D0 + tb), (zb1, D0 + tb), (zb1, D0),
              (zb0, D0), (zb0, rin_c), (-Cd / 2, rin_c), (-Cd / 2, rst), (h0, rst)]
center_bot = [(h0, rk), (h1, rk), (h1, rst), (Cd / 2, rst), (Cd / 2, rin_c), (zb1 + hb, rin_c), (zb1 + hb, D0 + tb),
              (zb1, D0 + tb), (zb1, D0), (zb0, D0), (zb0, rin_c), (-Cd / 2, rin_c), (-Cd / 2, rst), (h0, rst)]
L.hatch([(z, aw + r) for z, r in center_top], step=3.0, angle=45)
L.hatch([(z, aw - r) for z, r in center_bot], step=3.0, angle=-45)
ram = C.dam2 / 2
f = C.f_rim
Rt = aw - C.da2 / 2                  # радиус впадины горла (вокруг оси червяка)
phi = degrees(asin(sqrt(1 - ((aw - ram) / Rt) ** 2)))
throat = [(Rt * sin(radians(t)), Rt * cos(radians(t))) for t in [-phi + 2 * phi * i / 30 for i in range(31)]]
for s in (1, -1):
    prof = [(zb0, D0), (zb0, ram - f), (zb0 + f, ram)]
    prof += [(z, aw - y) for z, y in throat if zb0 + f < z < zb1 - f]
    prof += [(zb1 - f, ram), (zb1, ram - f), (zb1, D0)]
    L.hatch([(z, aw + s * y) for z, y in prof], step=1.6, angle=-45 * s)
    L.line((zb0, aw + s * C.df2 / 2), (zb1, aw + s * C.df2 / 2), 'hidden')
    L.line((zb0, aw + s * C.d2 / 2), (zb1, aw + s * C.d2 / 2), 'axis')
# винт в стыке венца и центра (вверху)
L.rect(zb0, aw + D0 - 4, zb0 + C.l_scr, aw + D0 + 4)
L.line((zb0, aw + D0), (zb0 + C.l_scr + 3, aw + D0), 'axis')
# шпонка под колесом (продольный разрез — не штрихуется)
L.rect(zk0, aw + rk - C.key_k['t1'], zk0 + lk, aw + rk - C.key_k['t1'] + C.key_k['h'])
# --- червяк в сечении
L.circle((0, 0), C.da1 / 2)
L.circle((0, 0), C.d1 / 2, 'axis')
L.circle((0, 0), C.df1 / 2, 'hidden')
L.circle((0, 0), Rb_w)
L.line((-Zi, Rblk), (Zi, Rblk), 'main')      # верх приливов под подшипники червяка (x = ±98)
# --- тихоходный вал
shaft(L, st_, yc=aw, ch=(1.5, 1.5))
for s in (1, -1):
    L.line((st_[0][0], aw + s * C.spl['d'] / 2), (st_[0][1] - 2, aw + s * C.spl['d'] / 2), 'thin')
L.line((zk0, aw + rk - C.key_k['t1']), (zk0 + lk, aw + rk - C.key_k['t1']), 'thin')
# подшипники 7209А «враспор» (X): широкие торцы наружных колец наружу
tapered(L, -G['z_cup'], -Zi, C.d_t3, C.B7209['D'], yc=aw)
tapered(L, G['z_cup'], Zi, C.d_t3, C.B7209['D'], yc=aw)
# распорная втулка
for s in (1, -1):
    L.hatch([(-Zi, aw + s * rk), (h0, aw + s * rk), (h0, aw + s * 28.5), (-Zi, aw + s * 28.5)], step=1.6, angle=45 * s)
# крышки
cover_through(L, -Zf, -1, Zf - G['z_cup'], Rb_t, Rpad_t, C.seal_t['D'] / 2, C.seal_t['d'] / 2, C.seal_t['h'],
              C.cov_t['Db'], 8, yc=aw)
cover_blind(L, Zf, 1, Zf - G['z_cup'], Rb_t, Rpad_t, C.cov_t['Db'], 8, 34, 14, 0, yc=aw)
# концевая шайба на шлицевом конце
ze = st_[0][0]
L.rect(ze - 6, aw - 25, ze, aw + 25)
screw_axial(L, ze - 6, -1, aw, 8, True, 16)
# комбинированная муфта (контур, развернута: к редуктору — полумуфта 7 со ступицей M = 30)
cp = C.cpl_t
L.poly([(st_[0][1], aw + cp['H'] / 2), (ze, aw + cp['H'] / 2), (ze, aw + cp['K'] / 2), (ze - 16, aw + cp['K'] / 2),
        (ze - 16, aw + cp['D'] / 2), (ze - 40, aw + cp['D'] / 2)], 'thin', closed=False)
L.poly([(st_[0][1], aw - cp['H'] / 2), (ze, aw - cp['H'] / 2), (ze, aw - cp['K'] / 2), (ze - 16, aw - cp['K'] / 2),
        (ze - 16, aw - cp['D'] / 2), (ze - 40, aw - cp['D'] / 2)], 'thin', closed=False)
L.line((st_[0][1], aw - cp['H'] / 2), (st_[0][1], aw + cp['H'] / 2), 'thin')
zz = [(ze - 40 + (2 if i % 2 else -2), aw - cp['D'] / 2 + cp['D'] * i / 8) for i in range(9)]
L.poly(zz, 'thin', closed=False)
# масло, пробка, маслоуказатель
L.line((-Zi + 1, yo), (-C.da1 / 2 - 1, yo), 'thin')
L.line((C.da1 / 2 + 1, yo), (Zi - 1, yo), 'thin')
yp = yF + 6.5
L.rect(Zo, yp - 11, Zo + 10, yp + 11)
L.line((Zo + 5, yp - 11), (Zo + 5, yp + 11), 'thin')
for s in (1, -1):
    L.line((Zi, yp + s * 8), (Zo, yp + s * 8), 'hidden')
p_in, p_out = (Zi - 18, yo - 22), (Zo + 30, 20)
L.line(p_in, p_out, 'main')
L.line((p_out[0] - 3, p_out[1] - 3), (p_out[0] + 6, p_out[1] + 6), 'main')
L.circle((p_out[0] + 9, p_out[1] + 9), 4)

# --- размеры вида слева
L.hdim(-Zi, Zi, yB - 12, f'{fmt(2 * Zi)} = D + 2a', ref0=yF, ref1=yF)
L.hdim(-Zo, Zo, yB - 24, fmt(2 * Zo), ref0=yB, ref1=yB)
L.hdim(-Zo - C.h_rib, Zo + C.h_rib, yB - 36, f'{fmt(2 * (Zo + C.h_rib))} (по ребрам, hр = {fmt(C.h_rib)})',
       ref0=G['y_rib0'], ref1=G['y_rib0'] + 6)
L.hdim(-Zf, Zf, y_top + 12, fmt(2 * Zf), ref0=aw + Rpad_t, ref1=aw + Rpad_t)
L.hdim(-G['zR'], G['zR'], y_top + 24, f'lТ = {fmt(round(C.lT, 1))} (между точками приложения реакций)', ref0=aw + Rb_t, ref1=aw + Rb_t)
L.hdim(h0, h1, aw + 46, f'lст = {fmt(C.lst)}', ref0=aw + rst, ref1=aw + rst)
L.hdim(zb0, zb1, y_top - 20, f'b2 = {fmt(C.b2)}', ref0=aw + ram - f, ref1=aw + ram - f)
L.hdim(-Zi, h0, aw + 34, fmt(C.spacer), ref0=aw + 28.5, ref1=aw + rst)
L.hdim(st_[4][0], st_[4][1], aw + 34, fmt(C.bort), ref0=aw + C.d_t5 / 2, ref1=aw + C.d_t5 / 2)
for i, yy in ((0, -32), (1, -32), (2, -38)):
    a_, b_, d_ = st_[i]
    L.hdim(a_, b_, aw + yy, fmt(b_ - a_), ref0=aw - d_ / 2, ref1=aw - d_ / 2, above=False)
L.hdim(st_[6][0], st_[6][1], aw - 38, fmt(st_[6][1] - st_[6][0]), ref0=aw - 22.5, ref1=aw - 22.5, above=False)
L.hdim(st_[0][0], st_[-1][1], y_top + 36, fmt(st_[-1][1] - st_[0][0]), ref0=aw + 22, ref1=aw + 24)
L.dia(st_[0][0] + 12, 40, 'Ø40 (8×36×40)', yc=aw)
L.dia(-95, 44, 'Ø44', yc=aw)
L.dia(-64, 45, 'Ø45', yc=aw)
L.dia(-30, 48, 'Ø48', yc=aw)
L.dia(33, 53, 'Ø53', yc=aw)
L.dia(47, 50, 'Ø50', yc=aw)
L.dia(Zf - 5, 85, 'Ø85', yc=aw)
L.dia(Zf + 4, C.cov_t['Df'], f"Ø{C.cov_t['Df']}", yc=aw)
L.dia(zb1 - 6, C.dam2, 'Ø239', yc=aw)
L.dia(-18, C.dst, 'Ø75', yc=aw)
L.vdim(y_top - C.delta1, y_top, Zo + 8, fmt(C.delta1), ref0=Zo, ref1=Zo, left=False)
L.vdim(yB, aw, -Zo - C.h_rib - 10, fmt(round(aw - yB, 1)), ref0=-Zo - C.h_rib, ref1=st_[0][0] - 40)
L.leader((Zo + C.h_rib, G['y_rib0'] + 60), (105, -32), 'ребра')
L.leader((Zo + 10, yp), (122, yp - 22), 'М16×1,5')
L.text((-Zo - 110, y_top + 46), 'Б-Б (разрез по оси колеса)', 5)

posL = [((15, aw + rst + 10), (38, aw + 108), 4), ((-60, aw), (-75, y_top + 22), 5), ((-67, aw + 40), (-112, y_top + 8), 22),
        ((-49, aw + 26), (-112, aw + 70), 10), ((-98, aw + 40), (-160, aw + 95), 8), ((92, aw + 50), (110, aw + 90), 9),
        ((-96, aw + 28), (-165, aw + 50), 24), ((-150, aw + 60), (-178, aw + 120), 19), ((-141, aw + 10), (-178, aw + 25), 16),
        ((0, aw + rk + 1), (40, aw + 75), 26), ((zb0 + 10, aw + D0), (-40, y_top + 8), 30),
        ((Zo + 5, yp + 9), (110, yp + 8), 14), ((p_out[0] + 9, p_out[1] + 13), (118, 52), 13),
        ((Zf + 0.5, aw - 55), (112, aw - 70), 17), ((-120, aw + 18), (-175, aw - 10), 33)]
for p, q, n in posL:
    L.pos(p, q, n)

# =========================================================== надписи, ТТ, спецификация
S.rect(20, 5, W - 5, H - 5, 'main')
S.text((28, H - 15), 'Эскизная компоновка червячного редуктора (по Дунаеву П.Ф., Леликову О.П.) — М 1:1', 5.5)
S.text((28, H - 23), f"Власов М.Г., ТФ-07-24, ТЗ-2 вар. 3.  u = 18; aw = 140; m = 6,3; q = 10; z1 = 2; z2 = 36; "
       f"T2 = {fmt(C.T2)} Н·м; n1 = 950 мин⁻¹; корпус СЧ15, δ = {C.delta}, a = {C.a}, b0 = {C.b0}", 3.2)
tt = ['Технические требования',
      '1. Корпус оребрен: 12 вертикальных ребер на боковых стенках, hр = 50, s = 10…8; площадь охлаждения',
      f'    увеличена на {fmt(R['dA_pct'])} % (A = {fmt(R['A_new'])} м²), tмасла = {fmt(R['t_new'])} °C < 85 °C.',
      '2. Подшипники тихоходного вала 7209А — «враспор», осевой люфт 0,05…0,1 мм регулировать прокладками поз. 17.',
      '3. Червяк: плавающая опора 308, фиксирующая — комплект 2×1027308А («X»), зазор — прокладками поз. 17.',
      '4. Муфта поз. 19 развернута: к валу редуктора — полумуфта-звездочка (ступица M = 30, шлицы',
      '    D-8×36×40, закалка ТВЧ 45…50 HRC), фрикционная полумуфта — на валу конвейера.',
      f'5. Масло {C.R["oil"].split(" (")[0]}, уровень hм = 0,1da1 ≈ 8 мм над впадинами витков червяка.',
      '6. Плоскость разъема покрыть герметиком; винты разъема М10 (кл. 8.8) затягивать крест-накрест.']
for i, t in enumerate(tt):
    S.text((28, H - 33 - 4.6 * i), t, 3.0 if i else 3.5)

spec = [(1, 'Корпус (СЧ15)'), (2, 'Крышка корпуса'), (3, 'Вал-червяк'), (4, 'Колесо червячное (центр+венец)'),
        (5, 'Вал тихоходный'), (6, 'Крышка подш. сквозная Ø90'), (7, 'Крышка подш. глухая Ø90'),
        (8, 'Крышка подш. сквозная Ø85'), (9, 'Крышка подш. глухая Ø85'), (10, 'Втулка распорная 48×57×12'),
        (11, 'Крышка люка'), (12, 'Отдушина М12×1,25'), (13, 'Маслоуказатель жезловый'), (14, 'Пробка М16×1,5'),
        (15, 'Шайба концевая 50×6 (табл. 24.31)'), (16, 'Шайба концевая 50×6 (табл. 24.31)'), (17, 'Прокладки регулировочные'),
        (18, 'Муфта «Гурифлекс» (d 20…35)'), (19, 'Муфта комбинир. (табл. 8.5, рис. 8.6)'),
        (20, 'Подшипник 308 ГОСТ 8338-75'), (21, 'Подшипник 1027308А, 2 шт.'), (22, 'Подшипник 7209А, 2 шт.'),
        (23, 'Манжета 1.1-36×58-1 ГОСТ 8752'), (24, 'Манжета 1.1-44×65-1 ГОСТ 8752'),
        (25, 'Шпонка 10×8×28 ГОСТ 23360'), (26, 'Шпонка 14×9×56 ГОСТ 23360'), (27, 'Кольцо 40 ГОСТ 13942'),
        (28, 'Винт М10×30 ГОСТ 11738, 10 шт.'), (29, 'Винт М8×20 ГОСТ 7798, 16 шт.'),
        (30, 'Винт М8×20 ГОСТ 1477, 3 шт.'), (31, 'Штифт 8×30 ГОСТ 3129, 2 шт.'), (32, 'Винт фунд. М12, 4 шт.'),
        (33, 'Винт М8 концевых шайб, 2 шт.')]
x0s, y0s = 470, H - 12
S.text((x0s, y0s), 'Поз. / наименование', 3.5)
per = 17
for i, (n, name) in enumerate(spec):
    col, row = divmod(i, per)
    S.text((x0s + col * 185, y0s - 5.6 - 4.3 * row), f'{n:>2}  {name}', 2.9)

S.to_matplotlib(os.path.join(OUT, 'Компоновка_редуктора.pdf'), os.path.join(OUT, 'Компоновка_редуктора.png'), dpi=150)
S.to_dxf(os.path.join(OUT, 'Компоновка_редуктора.dxf'))
print('ok', len(S.items))
