"""3D-модель компоновки (CadQuery) -> STEP для КОМПАС-3D.

Оси: X — вдоль оси червяка, Y — вдоль оси колеса, Z — вверх. Начало — середина червяка.
Размеры те же, что в layout.py (берутся из geom.py).
"""
from math import sin, cos, radians, asin, sqrt, degrees
import cadquery as cq
from geom import G, R

OUT = '/home/horkihorki/власов/'
aw = G['aw']
Bb, Bt = R['B7307'], R['B7212']
Xi, Xo, Xf = G['X_in'], G['X_out'], G['Xface']
Zi, Zo, Zf = G['Z_in'], G['Z_out'], G['Zface']
Yb, Ybi = G['Y_bot'], G['Y_bot_in']
Ytop, Ytop_in = G['Y_top'], G['Y_top_in']
tf, tf1, Kk, ck = G['t_fl'], G['t_fl1'], G['K_k'], G['c_k']
g_, Kf, cf = G['g'], G['K_f'], G['c_f']
BIG = 2000


def box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane('XY').box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))


def cyl_x(r, x0, x1, z=0.0, y=0.0):
    return cq.Workplane('YZ').circle(r).extrude(x1 - x0).translate((x0, y, z))


def cyl_y(r, y0, y1, z=aw, x=0.0):
    # плоскость XZ смотрит в −Y, поэтому выдавливаем и сдвигаем
    return cq.Workplane('XZ').circle(r).extrude(-(y1 - y0)).translate((x, y0, z))


def cyl_z(r, z0, z1, x=0.0, y=0.0):
    return cq.Workplane('XY').circle(r).extrude(z1 - z0).translate((x, y, z0))


def tube_x(r_in, r_out, x0, x1, z=0.0):
    return cyl_x(r_out, x0, x1, z).cut(cyl_x(r_in, x0 - 1, x1 + 1, z))


def tube_y(r_in, r_out, y0, y1, z=aw):
    return cyl_y(r_out, y0, y1, z).cut(cyl_y(r_in, y0 - 1, y1 + 1, z))


def revolve_x(profile):
    """profile: [(x, r), ...] замкнутый контур в полуплоскости r >= 0, вращение вокруг оси X."""
    return cq.Workplane('XY').polyline(profile).close().revolve(360, (0, 0, 0), (1, 0, 0))


def revolve_y(profile, z=aw):
    """profile: [(y, r)] — вращение вокруг оси, параллельной Y, на высоте z."""
    return (cq.Workplane('YZ').polyline(profile).close().revolve(360, (0, 0, 0), (1, 0, 0))
            .translate((0, 0, z)))


def stepped(steps):
    pts = [(steps[0][0], 0)]
    for a, b, d in steps:
        pts += [(a, d / 2), (b, d / 2)]
    pts.append((steps[-1][1], 0))
    return pts


# ------------------------------------------------------------------ корпус (нижняя часть)
body = box(-Xo, Xo, -Zo, Zo, Yb, aw)
body = body.union(box(-Xo - Kk, Xo + Kk, -Zo - Kk, Zo + Kk, aw - tf, aw))            # фланец разъёма
body = body.union(box(-Xo - Kf, Xo + Kf, -Zo - Kf, Zo + Kf, Yb, Yb + g_))           # лапы
body = body.union(cyl_x(G['Dp_b'] / 2, -Xf, Xf))                                     # приливы червяка
body = body.union(cyl_y(G['Dp_t'] / 2, -Zf, Zf))                                     # приливы колеса
body = body.cut(box(-Xi, Xi, -Zi, Zi, Ybi, aw + 1))                                  # полость
cup = Bb['D'] / 2 + G['delta']
for s in (1, -1):                                                                    # стаканы
    x0, x1 = sorted((s * G['LBV'] / 2, s * Xi))
    body = body.union(cyl_x(cup, x0, x1))
body = body.cut(cyl_x(Bb['D'] / 2, -BIG, BIG))                                       # гнёзда червяка
body = body.cut(cyl_y(Bt['D'] / 2, -BIG, BIG))                                       # гнёзда колеса
body = body.intersect(box(-BIG, BIG, -BIG, BIG, Yb - 1, aw))                         # только ниже разъёма
holes_fl = [(sx * (Xo + Kk - ck), sy * (Zo + Kk - ck)) for sx in (1, -1) for sy in (1, -1)]
for x, y in holes_fl:
    body = body.cut(cyl_z(6.5, aw - tf - 1, aw + 1, x, y))
for sx in (1, -1):
    for sy in (1, -1):
        body = body.cut(cyl_z(9, Yb - 1, Yb + g_ + 1, sx * (Xo + Kf - cf), sy * (Zo + Kf - cf)))
body = body.cut(cyl_y(8, -Zo - 1, -Zi + 1, z=Ybi + 8))                              # сливное отверстие

# ------------------------------------------------------------------ крышка корпуса
lid = cyl_y(Xo, -Zo, Zo)
lid = lid.union(box(-Xo - Kk, Xo + Kk, -Zo - Kk, Zo + Kk, aw, aw + tf1))
lid = lid.union(cyl_y(G['Dp_t'] / 2, -Zf, Zf))
lid = lid.union(box(-37.5, 37.5, -50, 50, Ytop - 8, Ytop))                           # платик люка
lid = lid.cut(cyl_y(Xi, -Zi, Zi))
lid = lid.cut(cyl_y(Bt['D'] / 2, -BIG, BIG))
lid = lid.cut(box(-27.5, 27.5, -40, 40, Ytop_in - 5, Ytop + 1))                      # окно люка
lid = lid.intersect(box(-BIG, BIG, -BIG, BIG, aw, BIG))
for x, y in holes_fl:
    lid = lid.cut(cyl_z(6.5, aw - 1, aw + tf1 + 1, x, y))
hatch_cover = box(-37.5, 37.5, -50, 50, Ytop, Ytop + 4).cut(cyl_z(8, Ytop - 1, Ytop + 5))
breather = cyl_z(8, Ytop + 4, Ytop + 14)

# ------------------------------------------------------------------ червяк
worm = revolve_x(stepped(G['worm']))
# витки: 2 винтовые канавки (шаг хода pz = π·m·z1), профиль впадины — трапеция
m, z1 = R['m'], R['z1']
pz = 3.141592653589793 * m * z1
r_out = G['da1'] / 2 + 1
hh = r_out - G['df1'] / 2
Lh = G['b1'] + 2 * pz
w_root = 0.5 * 3.141592653589793 * m
helix = cq.Wire.makeHelix(pz, Lh, G['df1'] / 2 + hh / 2)
groove = (cq.Workplane('XZ').center(G['df1'] / 2 + hh / 2, 0)
          .polyline([(-hh / 2, -0.35 * w_root), (hh / 2, -0.6 * w_root), (hh / 2, 0.6 * w_root),
                     (-hh / 2, 0.35 * w_root)]).close()
          .sweep(cq.Workplane().add(helix), isFrenet=True))
groove = groove.translate((0, 0, -Lh / 2)).rotate((0, 0, 0), (0, 1, 0), 90)     # ось Z -> ось X
limit = box(-G['b1'] / 2, G['b1'] / 2, -BIG, BIG, -BIG, BIG)
for k in range(z1):
    worm = worm.cut(groove.rotate((0, 0, 0), (1, 0, 0), 180 * k).intersect(limit))

# ------------------------------------------------------------------ тихоходный вал и колесо
slow = revolve_y(stepped(G['slow']))
hub0 = -R['lst2'] / 2
rk, rst = R['dk_t'] / 2, R['dst'] / 2
D0 = R['D0'] / 2
rin_c = D0 - R['S0']
C, hb, tb, b2 = R['C'], R['hb'], R['tb'], G['b2']
xb0, xb1 = -b2 / 2, b2 / 2
center = [(hub0, rk), (-hub0, rk), (-hub0, rst), (C / 2, rst), (C / 2, rin_c), (xb1, rin_c), (xb1, D0),
          (xb0, D0), (xb0, D0 + tb), (xb0 - hb, D0 + tb), (xb0 - hb, rin_c), (-C / 2, rin_c), (-C / 2, rst),
          (hub0, rst)]
wheel_center = revolve_y(center)
ram, fw = G['dam2'] / 2, R['fw']
Rt = aw - G['da2'] / 2
phi = degrees(asin(sqrt(1 - ((aw - ram) / Rt) ** 2)))
throat = [(Rt * sin(radians(t)), aw - Rt * cos(radians(t))) for t in [-phi + 2 * phi * i / 40 for i in range(41)]]
rim = [(xb0, D0 + tb), (xb0, ram)] + throat + [(xb1, ram), (xb1, D0), (xb0 + 0.01, D0), (xb0 + 0.01, D0 + tb)]
# в профиле вращения горло — это r = aw − √(Rt² − a²); throat уже в координатах (a, r)
wheel_rim = revolve_y(rim)
key_end_t = box(-7, 7, G['slow_z_end_left'] + 10, G['slow_z_end_left'] + 10 + R['l_kt'],
                aw + R['d_t'] / 2 - 5.5, aw + R['d_t'] / 2 + 3.5)
key_wheel = box(-9, 9, -R['l_k'] / 2, R['l_k'] / 2, aw + rk - 7, aw + rk + 4)
key_end_w = box(G['worm_x_end_left'] + 7, G['worm_x_end_left'] + 7 + R['l_kb'], -4, 4,
                R['d_b'] / 2 - 4, R['d_b'] / 2 + 3)
sleeve = tube_y(30, 36, -G['LTV'] / 2, hub0)


# ------------------------------------------------------------------ подшипники
def bearing_x(x_out, x_in, d, D):
    x0, x1 = sorted((x_out, x_in))
    t = (D - d) / 2
    return (tube_x(d / 2, d / 2 + 0.3 * t, x0, x1)
            .union(tube_x(D / 2 - 0.25 * t, D / 2, x0 + (1 if x_out < x_in else 0) * 3, x1 - (0 if x_out < x_in else 1) * 3))
            .union(tube_x(d / 2 + 0.33 * t, D / 2 - 0.28 * t, x0 + 3, x1 - 3)))


def bearing_y(y_out, y_in, d, D):
    y0, y1 = sorted((y_out, y_in))
    t = (D - d) / 2
    return (tube_y(d / 2, d / 2 + 0.3 * t, y0, y1)
            .union(tube_y(D / 2 - 0.25 * t, D / 2, y0 + 2, y1 - 2))
            .union(tube_y(d / 2 + 0.33 * t, D / 2 - 0.28 * t, y0 + 3, y1 - 3)))


LBV2, LBN2, LTV2, LTN2 = G['LBV'] / 2, G['LBN'] / 2, G['LTV'] / 2, G['LTN'] / 2
brg = [bearing_x(-LBN2, -LBV2, R['dp_b'], Bb['D']), bearing_x(LBN2, LBV2, R['dp_b'], Bb['D']),
       bearing_y(-LTN2, -LTV2, R['dp_t'], Bt['D']), bearing_y(LTN2, LTV2, R['dp_t'], Bt['D'])]


# ------------------------------------------------------------------ крышки подшипников
def cap_x(face, bear, t, Rb, Rf, through, n, rb, dv):
    s = 1 if face > bear else -1
    outer = face + s * t
    a0, a1 = sorted((face, outer))
    c = cyl_x(Rf, a0, a1).union(tube_x(Rb - 9, Rb, *sorted((face, bear))))
    if through:
        c = c.cut(cyl_x(20, -BIG, BIG)).cut(cyl_x(29, *sorted((outer, outer - s * 12))))
    for k in range(n):
        ang = radians(45 + 360 / n * k)
        c = c.cut(cyl_x(dv / 2 + 0.5, a0 - 1, a1 + 1, z=rb * sin(ang), y=rb * cos(ang)))
    return c


def cap_y(face, bear, t, Rb, Rf, through, n, rb, dv):
    s = 1 if face > bear else -1
    outer = face + s * t
    a0, a1 = sorted((face, outer))
    c = cyl_y(Rf, a0, a1).union(tube_y(Rb - 9, Rb, *sorted((face, bear))))
    if through:
        c = c.cut(cyl_y(31, -BIG, BIG)).cut(cyl_y(42.5, *sorted((outer, outer - s * 12))))
    for k in range(n):
        ang = radians(30 + 360 / n * k)
        c = c.cut(cyl_y(dv / 2 + 0.5, a0 - 1, a1 + 1, z=aw + rb * sin(ang), x=rb * cos(ang)))
    return c


caps = [cap_x(-Xf, -LBN2, G['cap_b_e'], Bb['D'] / 2, G['cap_b_d4'] / 2, True, 4, G['cap_b_d3'] / 2, 8),
        cap_x(Xf, LBN2, G['cap_b_e'], Bb['D'] / 2, G['cap_b_d4'] / 2, False, 4, G['cap_b_d3'] / 2, 8),
        cap_y(-Zf, -LTN2, G['cap_t_e'], Bt['D'] / 2, G['cap_t_d4'] / 2, True, 6, G['cap_t_d3'] / 2, 10),
        cap_y(Zf, LTN2, G['cap_t_e'], Bt['D'] / 2, G['cap_t_d4'] / 2, False, 6, G['cap_t_d3'] / 2, 10)]
seals = [tube_x(R['dp_b'] / 2, 29, -Xf - G['cap_b_e'] + 1, -Xf - G['cap_b_e'] + 11),
         tube_y(R['dp_t'] / 2, 42.5, -Zf - G['cap_t_e'] + 1, -Zf - G['cap_t_e'] + 11)]

# ------------------------------------------------------------------ сборка
GREY, IRON = cq.Color(0.72, 0.74, 0.78), cq.Color(0.45, 0.5, 0.58)
STEEL, BRONZE = cq.Color(0.8, 0.8, 0.82), cq.Color(0.78, 0.55, 0.25)


def assembly(section=False):
    a = cq.Assembly(name='Редуктор_червячный')
    cutter = box(-BIG, BIG, -BIG, 0, -BIG, BIG)   # убрать переднюю половину (Y < 0)

    def add(shape, name, color, cut=False):
        if section and cut:
            shape = shape.cut(cutter)
        a.add(shape, name=name, color=color)

    add(body, 'Корпус', IRON, True)
    add(lid, 'Крышка_корпуса', IRON, True)
    add(hatch_cover, 'Крышка_люка', GREY, True)
    add(breather, 'Отдушина', GREY, True)
    add(worm, 'Вал_червяк', STEEL)
    add(slow, 'Вал_тихоходный', STEEL)
    add(wheel_center, 'Центр_колеса_СЧ20', IRON, True)
    add(wheel_rim, 'Венец_БрА9Ж3Л', BRONZE, True)
    add(sleeve, 'Втулка_распорная', GREY, True)
    for i, k in enumerate((key_end_w, key_end_t, key_wheel)):
        add(k, f'Шпонка_{i + 1}', GREY)
    for i, b in enumerate(brg):
        add(b, f'Подшипник_{["1027307А_лев", "1027307А_прав", "7212А_лев", "7212А_прав"][i]}', GREY, True)
    for i, c in enumerate(caps):
        add(c, f'Крышка_подш_{i + 1}', GREY, True)
    for i, sl in enumerate(seals):
        add(sl, f'Манжета_{i + 1}', cq.Color(0.1, 0.1, 0.1), True)
    return a


assembly().save(OUT + 'Редуктор_3D.step')
assembly(section=True).save(OUT + 'Редуктор_3D_разрез.step')
for nm, sh in (('body', body), ('lid', lid), ('worm', worm), ('wheel_rim', wheel_rim)):
    bb = sh.val().BoundingBox()
    print(nm, round(bb.xmin, 1), round(bb.xmax, 1), round(bb.ymin, 1), round(bb.ymax, 1), round(bb.zmin, 1),
          round(bb.zmax, 1), 'valid' if sh.val().isValid() else 'INVALID')
