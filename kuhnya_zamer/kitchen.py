#!/usr/bin/env python3
"""Кухня по замеру (стена 5580, короб 380×230 под потолком, окно, дверь справа).
Лист 1 — аксонометрия в стиле примера заказчика; лист 2 — развёртка и план с размерами. Размеры в мм.
X — вдоль стены от левого угла, Y — от стены к фасадам, Z — от пола."""
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = "DejaVu Sans, Arial, sans-serif"
# ---- помещение (замер)
WALL = 5580
BOX_D, BOX_H = 380, 230
Z_BOX = 2565                      # от пола до короба
H = Z_BOX + BOX_H                 # 2795 — потолок
WIN = (1910, 1910 + 970, 1000, 2350)          # окно: x0, x1, низ, верх (низ/верх — уточнить)
DOOR = (1910 + 970 + 1640, 1910 + 970 + 1640 + 915, 0, 2300)   # дверь 4520…5435, 145 до угла
# ---- кухня
T, F = 16, 19
PL, ZB, CT = 100, 862, 38         # цоколь, верх корпусов, столешница → 900
DC, D_TOP, D_TALL, D_UP = 660, 700, 725, 400
GAP_FR = 80                       # зазор вокруг холодильника
FRIDGE = (910, 1825, 695)         # Kuppersberg NFFD 185 DX (глубину сверить)
RECESS = 60                       # планки ниши холодильника утоплены от фасадов кухни
X_FR = F + GAP_FR + FRIDGE[0] + GAP_FR + F    # 1108 — пенал под холодильник
Z_FRT = FRIDGE[1] + GAP_FR                    # 1905 — полка над холодильником
END = DOOR[0] - 60                            # 4460 — конец кухни (60 под наличник двери)
TALL = [(600, "glass"), (300, "column")]
XT = END - sum(w for w, _ in TALL)            # 3560
BASE = [(600, "oven"), (300, "drawers"), (800, "sink"), (600, "dw"), (XT - X_FR - 2300, "bottle")]
Z_U0 = 1500
UPPER = [(X_FR, X_FR + 600, "hood"), (X_FR + 600, X_FR + 752, "open"), (WIN[1] + 50, XT, "door2")]
assert abs(sum(w for w, _ in BASE) - (XT - X_FR)) < 1


# ---------------------------------------------------------------- проекция
A1, A2 = math.cos(math.radians(14)), math.sin(math.radians(14))
B1, B2 = 0.62 * math.cos(math.radians(38)), 0.62 * math.sin(math.radians(38))
VIEW = (B1 * A2 + B2 * A1 * 0, A1, 1)


class Sheet:
    def __init__(s, title, sub, n):
        s.o = []
        s.t(14, 16, title, 5.4, "start", "bold")
        s.t(14, 22.5, sub, 2.8, "start", fill="#555")
        s.t(406, 16, f"Лист {n}/2", 3, "end")

    def e(s, x):
        s.o.append(x)

    def t(s, x, y, txt, size=2.4, anchor="middle", weight="normal", fill="#222", rot=None):
        r = f' transform="rotate({rot} {x:.2f} {y:.2f})"' if rot is not None else ""
        s.e(f'<text x="{x:.2f}" y="{y:.2f}" font-family="{FONT}" font-size="{size}" text-anchor="{anchor}" font-weight="{weight}" fill="{fill}"{r}>{txt}</text>')

    def ln(s, x1, y1, x2, y2, w=0.2, c="#333", dash=None):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        s.e(f'<line x1="{x1:.2f}" y1="{y1:.2f}" x2="{x2:.2f}" y2="{y2:.2f}" stroke="{c}" stroke-width="{w}"{d}/>')

    def poly(s, pts, fill, stroke="#444", w=0.18, dash=None):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        s.e('<path d="M' + "L".join(f"{a:.2f} {b:.2f}" for a, b in pts) + f'Z" fill="{fill}" stroke="{stroke}" stroke-width="{w}"{d}/>')

    def save(s, name):
        defs = ('<defs>'
                '<pattern id="ven" width="1.6" height="8" patternUnits="userSpaceOnUse"><rect width="1.6" height="8" fill="#cdb79c"/>'
                '<line x1="0.4" y1="0" x2="0.5" y2="8" stroke="#b49a7c" stroke-width="0.22"/><line x1="1.2" y1="0" x2="1.15" y2="8" stroke="#bea688" stroke-width="0.12"/></pattern>'
                '<pattern id="venS" width="1.6" height="8" patternUnits="userSpaceOnUse" patternTransform="skewY(-30)"><rect width="1.6" height="8" fill="#bba184"/>'
                '<line x1="0.4" y1="0" x2="0.5" y2="8" stroke="#a48a6c" stroke-width="0.22"/></pattern>'
                '<pattern id="glass" width="3" height="3" patternUnits="userSpaceOnUse" patternTransform="rotate(-45)"><rect width="3" height="3" fill="#eaf3f6"/>'
                '<line x1="0" y1="0" x2="0" y2="3" stroke="#b7d2dc" stroke-width="0.2"/></pattern>'
                '<pattern id="hatch" width="1" height="1" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="1" height="1" fill="#fff"/>'
                '<line x1="0" y1="0" x2="0" y2="1" stroke="#777" stroke-width="0.2"/></pattern></defs>')
        with open(os.path.join(HERE, name), "w") as f:
            f.write(f'<svg xmlns="http://www.w3.org/2000/svg" width="420mm" height="297mm" viewBox="0 0 420 297">{defs}'
                    f'<rect width="420" height="297" fill="#fff"/><rect x="5" y="5" width="410" height="287" fill="none" stroke="#222" stroke-width="0.4"/>'
                    f'{"".join(s.o)}</svg>')


RED = "#b03a2e"


# ---------------------------------------------------------------- модель: список граней для аксонометрии
def build():
    """Каждый элемент: (x0,x1,y0,y1,z0,z1, front, side, top, deco) — deco рисует детали фасада."""
    B = []
    VEN_F, VEN_S, VEN_T = "url(#ven)", "url(#venS)", "#c8b194"
    EN_F, EN_S, EN_T = "#fbfaf8", "#ecebe7", "#f3f2ee"

    def add(x0, x1, y0, y1, z0, z1, f, sd, tp, deco=None):
        B.append((x0, x1, y0, y1, z0, z1, f, sd, tp, deco))

    # короб под потолком — обшивка шпоном, фронт по плоскости модулей под ним
    for a, b, d in ((0, X_FR, X_FRD), (X_FR, XT, D_UP), (XT, END, D_TALL), (END, WALL, BOX_D)):
        add(a, b, 0, d, Z_BOX, H, VEN_F, VEN_S, VEN_T)
    # холодильник и ниша
    fx0 = F + GAP_FR
    add(fx0, fx0 + FRIDGE[0], 40, 40 + FRIDGE[2], 0, FRIDGE[1], "#c4c7ca", "#a9adb1", "#b9bcbf", ("fridge",))
    add(0, F, 0, X_FRD, 0, Z_BOX, VEN_F, VEN_S, VEN_T)
    add(X_FR - F, X_FR, 0, X_FRD, 0, Z_BOX, VEN_F, VEN_S, VEN_T)
    add(F, X_FR - F, 0, X_FRD, Z_FRT, Z_BOX, VEN_F, VEN_S, VEN_T, ("doors", 2, F, X_FR - F, Z_FRT + 3, Z_BOX - 3, "up"))
    # нижний ряд
    add(X_FR, XT, 0, DC + F, PL, ZB, EN_F, EN_S, EN_T, ("base",))
    add(X_FR, XT, 0, D_TOP, ZB, ZB + CT, "#f1efeb", "#e4e1db", "#f7f6f3", ("top",))
    add(X_FR, XT, DC - 70, DC - 54, 0, PL, "#d9d7d2", "#d0cec9", "#ddd")
    # верх
    for a, b, k in UPPER:
        if k == "open":
            add(a, b, 0, D_UP, Z_U0, Z_BOX, VEN_F, VEN_S, VEN_T, ("open",))
        else:
            add(a, b, 0, D_UP, Z_U0, Z_BOX, EN_F, EN_S, EN_T, ("doors", 1 if k == "hood" else 2, a, b, Z_U0 + 2, Z_BOX - 3, "side"))
    # пеналы
    xg = XT
    add(xg, xg + 600, 0, D_TALL, 0, Z_BOX, VEN_F, VEN_S, VEN_T, ("glass", xg, xg + 600))
    add(xg + 600, END, 0, D_TALL, 0, Z_BOX, VEN_F, VEN_S, VEN_T, ("column", xg + 600, END))
    return B


X_FRD = D_TALL - RECESS          # 665 — фронт ниши холодильника


def axo():
    s = Sheet("Кухня — общий вид, материалы", "Аксонометрия по замеру: стена 5580, короб 380 × 230, потолок 2795  |  Размеры в мм", 1)
    raw = lambda x, y, z: (x * A1 - y * B1, x * A2 + y * B2 - z)
    pts = [raw(x, y, z) for x in (-200, WALL + 200) for y in (0, 1300) for z in (0, H)]
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    k = min(250 / (max(xs) - min(xs)), 240 / (max(ys) - min(ys)))
    OX, OY = 84 - min(xs) * k, 40 - min(ys) * k
    P = lambda x, y, z: (OX + raw(x, y, z)[0] * k, OY + raw(x, y, z)[1] * k)

    def face_front(x0, x1, y, z0, z1):
        return [P(x0, y, z0), P(x1, y, z0), P(x1, y, z1), P(x0, y, z1)]

    # пол, стена, окно, дверь
    s.poly([P(-200, 0, 0), P(WALL + 200, 0, 0), P(WALL + 200, 1300, 0), P(-200, 1300, 0)], "#f4f2ee", "none")
    s.poly(face_front(0, WALL, 0, 0, H), "#fafaf8", "#999", 0.2)
    s.poly(face_front(WIN[0], WIN[1], 0, WIN[2], WIN[3]), "url(#glass)", "#555", 0.3)
    s.poly(face_front(WIN[0] + 50, WIN[1] - 50, 0, WIN[2] + 50, WIN[3] - 50), "none", "#888", 0.15)
    s.poly(face_front(DOOR[0], DOOR[1], 0, DOOR[2], DOOR[3]), "url(#glass)", "#555", 0.3)
    s.poly(face_front(DOOR[0] + 60, DOOR[1] - 60, 0, 60, DOOR[3] - 60), "none", "#888", 0.15)
    s.ln(*P(WALL, 0, 0), *P(WALL, 0, H), 0.3, "#999")

    items = build()
    key = lambda b: (b[3] * 1.0 - b[0] * 0.0003 * 0, b[0])
    # порядок: сначала дальние по глубине и левые, ближние и правые — позже
    order = sorted(items, key=lambda b: (b[0] + 2 * b[2], b[4], b[3]))
    for (x0, x1, y0, y1, z0, z1, fr, sd, tp, deco) in order:
        s.poly(face_front(x0, x1, y1, z0, z1), fr, "#555", 0.18)
        s.poly([P(x1, y0, z0), P(x1, y1, z0), P(x1, y1, z1), P(x1, y0, z1)], sd, "#555", 0.18)
        s.poly([P(x0, y0, z1), P(x1, y0, z1), P(x1, y1, z1), P(x0, y1, z1)], tp, "#555", 0.18)
        if deco:
            facade_deco(s, P, deco, y1)
    # размеры
    dims_axo(s, P)
    callouts(s, P)
    s.save("list1.svg")


def opening(s, P, x0, x1, z0, z1, y, hinge):
    """Пунктир открывания (как на примере): треугольник к стороне петель."""
    if hinge == "left":
        pts = [P(x1, y, z0), P(x0, y, (z0 + z1) / 2), P(x1, y, z1)]
    elif hinge == "right":
        pts = [P(x0, y, z0), P(x1, y, (z0 + z1) / 2), P(x0, y, z1)]
    else:   # подъём
        pts = [P(x0, y, z0), P((x0 + x1) / 2, y, z1), P(x1, y, z0)]
    s.e('<polyline points="' + " ".join(f"{a:.2f},{b:.2f}" for a, b in pts) + '" fill="none" stroke="#999" stroke-width="0.15" stroke-dasharray="1 0.8"/>')


def frect(s, P, x0, x1, y, z0, z1, fill="none", stroke="#555", w=0.18):
    s.poly([P(x0, y, z0), P(x1, y, z0), P(x1, y, z1), P(x0, y, z1)], fill, stroke, w)


def facade_deco(s, P, deco, y):
    kind = deco[0]
    if kind == "doors":
        n, a, b, z0, z1, mode = deco[1:]
        w = (b - a) / n
        for i in range(n):
            x0, x1 = a + i * w + 1.5, a + (i + 1) * w - 1.5
            frect(s, P, x0, x1, y, z0, z1)
            opening(s, P, x0, x1, z0, z1, y, "up" if mode == "up" else ("left" if i == 0 else "right"))
    elif kind == "fridge":
        fx0 = F + GAP_FR
        s.ln(*P(fx0 + FRIDGE[0] / 2, y, 1150), *P(fx0 + FRIDGE[0] / 2, y, FRIDGE[1]), 0.25, "#777")
        s.ln(*P(fx0, y, 1150), *P(fx0 + FRIDGE[0], y, 1150), 0.25, "#777")
        for xx in (fx0 + FRIDGE[0] / 2 - 40, fx0 + FRIDGE[0] / 2 + 40):
            s.ln(*P(xx, y + 1, 1250), *P(xx, y + 1, 1700), 0.5, "#555")
    elif kind == "base":
        x = X_FR
        yf = DC + F
        for w, kd in BASE:
            a, b = x + 1.5, x + w - 1.5
            if kd == "oven":
                frect(s, P, a, b, yf, PL + 3, 235)
                frect(s, P, a, b, yf + 1, 251, 846, "#2a2b2e", "#111")
                frect(s, P, a + 40, b - 40, yf + 2, 330, 760, "#45484c", "#222", 0.1)
            elif kd == "drawers":
                for z0, z1 in ((PL + 3, 451), (483, 656), (659, ZB - 30)):
                    frect(s, P, a, b, yf, z0, z1)
                s.ln(*P(a, yf, 467), *P(b, yf, 467), 0.6, "#666")
            elif kd == "sink":
                m = (a + b) / 2
                for x0_, x1_, hg in ((a, m - 1.5, "left"), (m + 1.5, b, "right")):
                    frect(s, P, x0_, x1_, yf, PL + 3, ZB - 30)
                    opening(s, P, x0_, x1_, PL + 3, ZB - 30, yf, hg)
            elif kd == "dw":
                frect(s, P, a, b, yf, PL + 3, ZB - 30)
            else:
                frect(s, P, a, b, yf, PL + 3, ZB - 30)
            x += w
        s.ln(*P(X_FR, yf, ZB - 15), *P(XT, yf, ZB - 15), 0.6, "#666")
    elif kind == "top":
        # варочная и мойка на столешнице
        hx = X_FR + 300
        s.poly([P(hx - 290, 50, ZB + CT), P(hx + 290, 50, ZB + CT), P(hx + 290, 570, ZB + CT), P(hx - 290, 570, ZB + CT)], "#1d1e20", "#000", 0.15)
        sx = X_FR + 900 + 400
        s.poly([P(sx - 350, 90, ZB + CT), P(sx + 350, 90, ZB + CT), P(sx + 350, 570, ZB + CT), P(sx - 350, 570, ZB + CT)], "#cfd2d4", "#666", 0.15)
        s.ln(*P(sx, 60, ZB + CT), *P(sx, 60, ZB + CT + 300), 0.5, "#444")
        s.ln(*P(sx, 60, ZB + CT + 300), *P(sx, 200, ZB + CT + 300), 0.5, "#444")
    elif kind == "open":
        for z in (1850, 2210):
            s.poly([P(X_FR + 600, 0, z), P(X_FR + 752, 0, z), P(X_FR + 752, D_UP, z), P(X_FR + 600, D_UP, z)], "#c8b194", "#555", 0.12)
    elif kind == "glass":
        a, b = deco[1] + 1.5, deco[2] - 1.5
        frect(s, P, a, b, y, PL + 3, Z_BOX - 3, "url(#ven)")
        frect(s, P, a + 60, b - 60, y + 1, PL + 63, Z_BOX - 63, "url(#glass)", "#555", 0.15)
        for z in range(500, 2400, 380):
            s.ln(*P(a + 60, y + 1, z), *P(b - 60, y + 1, z), 0.25, "#7aa7b8")
        s.ln(*P(a + 64, y + 1, PL + 70), *P(a + 64, y + 1, Z_BOX - 70), 0.5, "#e8b923")
        s.ln(*P(b - 64, y + 1, PL + 70), *P(b - 64, y + 1, Z_BOX - 70), 0.5, "#e8b923")
        opening(s, P, a, b, PL + 3, Z_BOX - 3, y + 1, "left")
    elif kind == "column":
        a, b = deco[1] + 1.5, deco[2] - 1.5
        frect(s, P, a, b, y, PL + 3, Z_BOX - 3, "url(#ven)")
        s.poly([P(a, y + 1, 1100), P(a + 14, y + 1, 1100), P(a + 14, y + 1, 1900), P(a, y + 1, 1900)], "#6e4f33", "#3d2a18", 0.1)


def dims_axo(s, P):
    def d3(p0, p1, label, off=(0, 0), size=2.2):
        a, b = P(*p0), P(*p1)
        s.ln(*a, *b, 0.15, "#333")
        for q in (a, b):
            s.ln(q[0] - 0.6, q[1] + 0.6, q[0] + 0.6, q[1] - 0.6, 0.3, "#333")
        s.t((a[0] + b[0]) / 2 + off[0], (a[1] + b[1]) / 2 + off[1], label, size)

    yy = D_TALL + 220
    xs = [0, X_FR]
    for w, _ in BASE:
        xs.append(xs[-1] + w)
    xs += [XT + 600, END, DOOR[0], DOOR[1], WALL]
    for a, b in zip(xs, xs[1:]):
        d3((a, yy, 0), (b, yy, 0), str(round(b - a)), (0, 3.2), 1.9)
    d3((0, yy + 700, 0), (WALL, yy + 700, 0), "5580 стена", (0, 3.6), 2.4)
    d3((0, yy + 380, 0), (END, yy + 380, 0), f"{END} кухня", (0, 3.4), 2.2)
    xr = WALL + 250
    lv = [0, PL, ZB + CT, Z_U0, Z_BOX, H]
    for a, b in zip(lv, lv[1:]):
        d3((xr, 0, a), (xr, 0, b), str(b - a), (3.5, 1))
    d3((xr + 350, 0, 0), (xr + 350, 0, H), str(H), (4, 1))
    d3((END, 0, -30), (END, D_TALL, -30), "725", (3, 3.5))
    d3((X_FR + 30, 0, ZB + CT + 5), (X_FR + 30, D_TOP, ZB + CT + 5), "700", (-3.5, 2.5))
    d3((WIN[1] + 80, 0, Z_U0 - 15), (WIN[1] + 80, D_UP, Z_U0 - 15), "400", (3, 3))
    d3((WALL, 0, Z_BOX - 15), (WALL, BOX_D, Z_BOX - 15), "380", (3, 3))


def callouts(s, P):
    def c(pt, tx, ty, lines):
        a = P(*pt)
        right = tx > 200
        s.ln(*a, tx, ty, 0.18, "#555")
        s.e(f'<circle cx="{a[0]:.2f}" cy="{a[1]:.2f}" r="0.55" fill="#333"/>')
        for i, l in enumerate(lines):
            s.t(tx + (1 if right else -1), ty - 1.2 + i * 3.2, l, 2.25, "start" if right else "end", "bold" if i == 0 else "normal", "#333")
        s.ln(tx, ty + 0.4, tx + (40 if right else -40), ty + 0.4, 0.18, "#555")

    L, R = 68, 352
    c((900, D_TALL, 2700), L, 40, ["Короб 380 × 230", "обшит шпоном ореха"])
    c((800, X_FRD, 2200), L, 62, ["Шкаф над холодильником", "фасады шпон ореха"])
    c((500, 700, 1300), L, 90, ["Kuppersberg NFFD 185 DX", "910 × 1825, зазоры по 80", "планки утоплены на 60"])
    c((X_FR + 150, D_UP, 2000), L, 125, ["Фасады МДФ в эмали", "верхние шкафы, глубина 400"])
    c((X_FR + 680, D_UP, 1700), L, 150, ["Открытая полка", "шпон ореха"])
    c((X_FR + 450, DC + F, ZB - 15), L, 205, ["Gola профиль", "ящики Blum MERIVOBOX"])
    c((2400, 400, ZB + CT), L, 232, ["Столешница 700", "(материал — уточнить)"])
    c((XT + 300, D_TALL, 1800), R, 60, ["Пенал 600, стеклянные полки", "фасад — стекло в рамке", "из шпона ореха, LED"])
    c((XT + 610, D_TALL, 1500), R, 92, ["Выкатная колонна 300", "торцевая ручка массив"])
    c((2400, 0, 2200), R, 40, ["Окно 970", "(высоты — уточнить)"])
    c((4900, 0, 1800), R, 120, ["Дверь 915", "отступ кухни 60 под наличник"])


# ---------------------------------------------------------------- лист 2: развёртка + план
def sheet2():
    s = Sheet("Кухня — развёртка и план", "Развёртка по стене М 1:25, план М 1:25  |  Размеры в мм", 2)
    K = 1 / 25
    X, G = 40, 160
    f = lambda x, z: (X + x * K, G - z * K)
    R = lambda x0, z0, x1, z1, fill="none", st="#444", w=0.2: s.e(
        f'<rect x="{X + min(x0, x1) * K:.2f}" y="{G - max(z0, z1) * K:.2f}" width="{abs(x1 - x0) * K:.2f}" height="{abs(z1 - z0) * K:.2f}" fill="{fill}" stroke="{st}" stroke-width="{w}"/>')
    R(0, 0, WALL, H, "#fafaf8", "#999", 0.15)
    R(*WIN[:1], WIN[2], WIN[1], WIN[3], "url(#glass)", "#555", 0.3)
    R(DOOR[0], 0, DOOR[1], DOOR[3], "url(#glass)", "#555", 0.3)
    R(0, Z_BOX, X_FR, H, "url(#ven)")
    R(X_FR, Z_BOX, XT, H, "url(#ven)")
    R(XT, Z_BOX, END, H, "url(#ven)")
    R(END, Z_BOX, WALL, H, "url(#ven)")
    # холодильник
    R(0, 0, F, Z_BOX, "url(#ven)")
    R(X_FR - F, 0, X_FR, Z_BOX, "url(#ven)")
    R(F + GAP_FR, 0, F + GAP_FR + FRIDGE[0], FRIDGE[1], "#c4c7ca")
    R(F, Z_FRT, X_FR - F, Z_FRT + T, "#ddd")
    for i in range(2):
        a = F + i * (X_FR - 2 * F) / 2
        R(a + 1.5, Z_FRT + T + 3, a + (X_FR - 2 * F) / 2 - 1.5, Z_BOX - 3, "url(#ven)")
    x, y = f(X_FR / 2, 900)
    s.t(x, y, "NFFD 185 DX", 1.9, fill="#333")
    # низ
    R(X_FR, ZB, XT, ZB + CT, "#efede8")
    R(X_FR, 0, XT, PL, "#e2e0db")
    x = X_FR
    for w, kd in BASE:
        if kd == "oven":
            R(x + 1.5, PL + 3, x + w - 1.5, 235, "#fff")
            R(x + 1.5, 251, x + w - 1.5, 846, "#2a2b2e", "#111")
        elif kd == "drawers":
            for z0, z1 in ((PL + 3, 451), (483, 656), (659, ZB - 30)):
                R(x + 1.5, z0, x + w - 1.5, z1, "#fff")
        elif kd == "sink":
            R(x + 1.5, PL + 3, x + w / 2 - 1.5, ZB - 30, "#fff")
            R(x + w / 2 + 1.5, PL + 3, x + w - 1.5, ZB - 30, "#fff")
        else:
            R(x + 1.5, PL + 3, x + w - 1.5, ZB - 30, "#fff")
        names = {"oven": "духовка", "drawers": "ящики", "sink": "мойка", "dw": "ПММ", "bottle": "бут."}
        xx, yy = f(x + w / 2, 560)
        s.t(xx, yy, names[kd], 1.7, fill="#777")
        x += w
    # верх
    for a, b, kd in UPPER:
        if kd == "open":
            R(a, Z_U0, b, Z_BOX, "url(#ven)")
            for z in (1850, 2210):
                R(a + F, z, b - F, z + T, "#c8b194")
        else:
            n = 1 if kd == "hood" else 2
            for i in range(n):
                R(a + i * (b - a) / n + 1.5, Z_U0 + 2, a + (i + 1) * (b - a) / n - 1.5, Z_BOX - 3, "#fff")
    R(XT, 0, XT + 600, Z_BOX, "url(#ven)")
    R(XT + 60, PL + 60, XT + 540, Z_BOX - 60, "url(#glass)", "#555", 0.15)
    R(XT + 600, 0, END, Z_BOX, "url(#ven)")
    R(XT, 0, END, PL, "url(#ven)")

    def dh(x1, x2, y, lab, size=1.8):
        s.ln(x1, y, x2, y, 0.15, RED)
        for xx in (x1, x2):
            s.ln(xx - 0.6, y + 0.6, xx + 0.6, y - 0.6, 0.28, RED)
        s.t((x1 + x2) / 2, y - 0.7, lab, size, fill=RED)

    def dv(y1, y2, x, lab, size=1.8, side=1.5):
        s.ln(x, y1, x, y2, 0.15, RED)
        for yy in (y1, y2):
            s.ln(x - 0.6, yy + 0.6, x + 0.6, yy - 0.6, 0.28, RED)
        s.t(x + side * 0.7, (y1 + y2) / 2, lab, size, fill=RED, rot=-90)

    xs = [0, X_FR]
    for w, _ in BASE:
        xs.append(xs[-1] + w)
    xs += [XT + 600, END, DOOR[0], DOOR[1], WALL]
    for a, b in zip(xs, xs[1:]):
        dh(f(a, 0)[0], f(b, 0)[0], G + 5, str(round(b - a)), 1.6)
    dh(f(0, 0)[0], f(WALL, 0)[0], G + 10, "5580", 2.2)
    for a, b in ((0, WIN[0]), (WIN[0], WIN[1]), (WIN[1], DOOR[0])):
        dh(f(a, 0)[0], f(b, 0)[0], f(0, H)[1] - 4, str(b - a), 1.7)
    xr = f(WALL, 0)[0] + 5
    lv = [0, PL, ZB + CT, Z_U0, Z_BOX, H]
    for a, b in zip(lv, lv[1:]):
        dv(f(0, a)[1], f(0, b)[1], xr, str(b - a))
    dv(f(0, 0)[1], f(0, H)[1], xr + 6, str(H), 2.0)
    dv(f(0, 0)[1], f(0, Z_FRT)[1], X - 4, f"{Z_FRT}", 1.7, -1.5)
    s.t(X + WALL * K / 2, f(0, H)[1] - 9, "РАЗВЁРТКА", 3, weight="bold")

    # план
    Y = 205
    p = lambda x, y: (X + x * K, Y + y * K)
    def Rp(x0, y0, x1, y1, fill="none", st="#444", w=0.2):
        a, b = p(x0, y0), p(x1, y1)
        s.e(f'<rect x="{a[0]:.2f}" y="{a[1]:.2f}" width="{b[0]-a[0]:.2f}" height="{b[1]-a[1]:.2f}" fill="{fill}" stroke="{st}" stroke-width="{w}"/>')
    s.ln(*p(-100, 0), *p(WALL + 100, 0), 0.6)
    s.ln(*p(WIN[0], -60), *p(WIN[1], -60), 1.2, "#9cc3d2")
    s.ln(*p(DOOR[0], 0), *p(DOOR[1], 0), 1.5, "#fff")
    s.e(f'<path d="M{p(DOOR[0], 0)[0]:.2f} {p(DOOR[0], 0)[1]:.2f} A{915 * K:.2f} {915 * K:.2f} 0 0 0 {p(DOOR[1], 915)[0]:.2f} {p(DOOR[1], 915)[1]:.2f}" fill="none" stroke="#999" stroke-width="0.2" stroke-dasharray="1 0.8"/>')
    Rp(0, 0, WALL, BOX_D, "none", "#888", 0.15)
    Rp(0, 0, F, X_FRD, "url(#ven)")
    Rp(X_FR - F, 0, X_FR, X_FRD, "url(#ven)")
    Rp(F + GAP_FR, 40, F + GAP_FR + FRIDGE[0], 40 + FRIDGE[2], "#c4c7ca")
    Rp(X_FR, 0, XT, D_TOP, "#efede8")
    Rp(X_FR + 10, 50, X_FR + 590, 570, "#1d1e20")
    Rp(X_FR + 950, 90, X_FR + 1650, 570, "#cfd2d4")
    Rp(XT, 0, END, D_TALL, "url(#ven)")
    s.ln(*p(XT + 600, 0), *p(XT + 600, D_TALL), 0.2)
    s.ln(*p(X_FR, D_UP), *p(XT, D_UP), 0.25, "#444", "2 1")
    for x_, lab in ((X_FR + 300, "варочная"), (X_FR + 1300, "мойка 700")):
        a = p(x_, 330)
        s.t(a[0], a[1], lab, 1.7, fill="#fff" if lab == "варочная" else "#333")
    for a, b in ((0, X_FR), (X_FR, X_FR + 600), (X_FR + 600, X_FR + 950), (X_FR + 950, X_FR + 1650), (X_FR + 1650, XT), (XT, XT + 600), (XT + 600, END)):
        dh(p(a, 0)[0], p(b, 0)[0], p(0, D_TALL)[1] + 5, str(round(b - a)), 1.6)
    dh(p(X_FR, 0)[0], p(XT, 0)[0], p(0, D_TALL)[1] + 10, f"столешница {XT - X_FR} × 700", 1.8)
    dv(p(0, 0)[1], p(0, D_TALL)[1], p(END, 0)[0] + 4, "725")
    dv(p(0, 0)[1], p(0, D_TOP)[1], p(X_FR, 0)[0] + 3, "700")
    dv(p(0, 0)[1], p(0, X_FRD)[1], X - 3, "665", 1.7, -1.5)
    s.t(X + WALL * K / 2, Y - 4, "ПЛАН (пунктир — верхние шкафы 400, тонкая линия — короб 380)", 2.6, weight="bold")

    # примечания
    X2, Y2 = 300, 175
    s.t(X2, Y2, "Примечания", 3, "start", "bold")
    notes = [
        "• Холодильник Kuppersberg NFFD 185 DX 910 × 1825 (× ~695,",
        "  глубину сверить по паспорту): зазоры 80 с боков и сверху,",
        "  ниша 1070 × 1905; планки ниши утоплены на 60 от фасадов.",
        "• Столешница 700; пеналы 725 — столешница не выступает.",
        "• Верхние шкафы глубиной 400 (корпус 380 — по коробу).",
        "• Короб 380 × 230 обшит шпоном ореха по всей длине.",
        "• Конец кухни — 60 мм до двери (под наличник).",
        "• Высоты окна (низ 1000, верх 2350) — уточнить по замеру.",
        "• Над варочной — шкаф 600 под встраиваемую вытяжку.",
        "• Фасады: МДФ эмаль (2 стороны), Gola; пеналы, обшивка",
        "  короба и шкаф над холодильником — шпон ореха. Blum.",
    ]
    for i, n in enumerate(notes):
        s.t(X2, Y2 + 5 + i * 3.6, n, 2.1, "start")
    s.save("list2.svg")


if __name__ == "__main__":
    print("кухня:", END, "холодильник-пенал:", X_FR, "низ:", BASE, "пеналы с", XT)
    axo()
    sheet2()
