#!/usr/bin/env python3
"""Кухня по замеру — геометрия. X вдоль стены от левого угла, Y от стены, Z от пола. мм.
Кухня на всю стену 5580: дверь справа закрывается пеналами."""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
WALL, BOX_D, H = 5580, 380, 2795
BOX_H = 330                                        # короб с обшивкой: +100 к замеру 230
Z_BOX = H - BOX_H                                  # 2465
WIN = (1910, 2880, 1000, 2350)                     # окно x0, x1, низ, верх (высоты уточнить)
DOOR = (4520, 5435)
T, F = 16, 19
PL, ZB, CT = 100, 862, 38
DC, D_TOP, D_TALL, D_UP = 660, 700, 725, 400
GAP_FR, RECESS = 80, 60
FRIDGE = (910, 1825, 695)
X_FR = F + GAP_FR + FRIDGE[0] + GAP_FR + F         # 1108
Z_FRT = FRIDGE[1] + GAP_FR                         # 1905
D_FR = D_TALL                                      # боковины пенала холодильника — полная глубина 725
FRAME_Y = D_TALL - RECESS                          # 665 — лицо рамки 80 вокруг холодильника (утоплена на 60)
XT = WALL - 900                                    # 4680 — пеналы 600 + 300 до угла
BASE = [(900, "drawers"), (600, "oven"), (600, "dw"), (570, "drawers"), (750, "sink"), (150, "bottle")]
X_B0 = XT - sum(w for w, _ in BASE)                # 1110: 2 мм компенсация у пенала холодильника
assert 0 <= X_B0 - X_FR <= 5
OFF = {}
_x = X_B0
for _w, _k in BASE:
    OFF.setdefault(_k, _x)
    _x += _w
Z_COL = 2000                                       # фасад выкатной колонны; выше — отдельная дверь
Z_U0 = 1500
UPPER = [(X_FR, WIN[0] - 50, 2), (WIN[1] + 50, XT, 4)]
DRW = [(PL + 3, 451), (483, 656), (659, ZB - 30)]


def model():
    M = []           # [x0,x1,y0,y1,z0,z1,mat]

    def b(x0, x1, y0, y1, z0, z1, mat):
        M.append([x0, x1, y0, y1, z0, z1, mat])

    # стена, пол, окно
    b(-300, WALL + 300, -60, 0, 0, H, "wall")
    b(WIN[0], WIN[1], -40, -2, WIN[2], WIN[3], "glass_win")
    for (a, c, d, e) in ((WIN[0], WIN[1], WIN[2], WIN[2] + 60), (WIN[0], WIN[1], WIN[3] - 60, WIN[3]),
                         (WIN[0], WIN[0] + 60, WIN[2], WIN[3]), (WIN[1] - 60, WIN[1], WIN[2], WIN[3]),
                         ((WIN[0] + WIN[1]) / 2 - 25, (WIN[0] + WIN[1]) / 2 + 25, WIN[2], WIN[3])):
        b(a, c, -40, 0, d, e, "frame")
    b(WIN[0] - 10, WIN[1] + 10, 0, 60, WIN[2] - 20, WIN[2], "sill")
    # короб: обшивка шпоном, фронт заподлицо с модулями
    for a, c, d in ((0, X_FR, D_FR), (X_FR, XT, D_UP), (XT, WALL, D_TALL)):
        b(a, c, 0, d, Z_BOX, H, "veneer")
    # холодильник
    fx = F + GAP_FR
    b(fx, fx + FRIDGE[0], 20, 20 + FRIDGE[2], 10, FRIDGE[1] - 1, "steel")
    b(fx + 5, fx + FRIDGE[0] / 2 - 3, 20 + FRIDGE[2], 20 + FRIDGE[2] + 8, 1130, FRIDGE[1] - 5, "steel_d")
    b(fx + FRIDGE[0] / 2 + 3, fx + FRIDGE[0] - 5, 20 + FRIDGE[2], 20 + FRIDGE[2] + 8, 1130, FRIDGE[1] - 5, "steel_d")
    b(fx + 5, fx + FRIDGE[0] - 5, 20 + FRIDGE[2], 20 + FRIDGE[2] + 8, 15, 1122, "steel_d")
    for xx in (fx + FRIDGE[0] / 2 - 45, fx + FRIDGE[0] / 2 + 30):
        b(xx, xx + 15, 20 + FRIDGE[2] + 8, 20 + FRIDGE[2] + 40, 1250, 1750, "handle")
    b(0, F, 0, D_FR, 0, Z_BOX, "veneer")
    b(X_FR - F, X_FR, 0, D_FR, 0, Z_BOX, "veneer")
    b(F, X_FR - F, 0, D_FR - F, Z_FRT, Z_FRT + T, "carcass")
    # рамка из шпона 80 мм вокруг холодильника: слева, справа, сверху; утоплена на 60
    b(F, F + GAP_FR, FRAME_Y - F, FRAME_Y, 0, Z_FRT, "veneer")
    b(X_FR - F - GAP_FR, X_FR - F, FRAME_Y - F, FRAME_Y, 0, Z_FRT, "veneer")
    b(F + GAP_FR, X_FR - F - GAP_FR, FRAME_Y - F, FRAME_Y, FRIDGE[1], Z_FRT, "veneer")
    for i in range(2):
        a = F + i * (X_FR - 2 * F) / 2
        b(a + 1.5, a + (X_FR - 2 * F) / 2 - 1.5, D_FR - F, D_FR, Z_FRT + 3, Z_BOX - 3, "veneer")
    # нижний ряд
    b(X_FR, XT, DC - 80, DC - 64, 0, PL, "plinth")
    b(X_FR, XT, 0, DC, PL, ZB, "carcass")
    x = X_B0
    yf0, yf1 = DC, DC + F
    for w, k in BASE:
        a, c = x + 1.5, x + w - 1.5
        if k == "oven":
            b(a, c, yf0, yf1, PL + 3, 235, "enamel")
            b(a, c, yf0, yf1 + 2, 251, 846, "black")
            b(a + 40, c - 40, yf1 + 2, yf1 + 4, 330, 760, "oven_glass")
            b(a + 60, c - 60, yf1 + 4, yf1 + 22, 790, 805, "handle")
        elif k == "drawers":
            for z0, z1 in DRW:
                b(a, c, yf0, yf1, z0, z1, "enamel")
        elif k == "sink":
            m = (a + c) / 2
            b(a, m - 1.5, yf0, yf1, PL + 3, ZB - 30, "enamel")
            b(m + 1.5, c, yf0, yf1, PL + 3, ZB - 30, "enamel")
        else:
            b(a, c, yf0, yf1, PL + 3, ZB - 30, "enamel")
        x += w
    b(X_FR, XT, 0, D_TOP, ZB, ZB + CT, "top")
    hx = OFF["oven"]
    b(hx + 10, hx + 590, 60, 580, ZB + CT, ZB + CT + 5, "black")
    sx = OFF["sink"] + 375
    b(sx - 350, sx + 350, 90, 560, ZB + CT - 1, ZB + CT + 2, "sink")
    b(sx - 20, sx + 20, 40, 80, ZB + CT, ZB + CT + 320, "black")
    b(sx - 15, sx + 15, 40, 230, ZB + CT + 300, ZB + CT + 325, "black")
    # верх
    for a, c, n in UPPER:
        b(a, c, 0, D_UP - F, Z_U0, Z_BOX, "carcass")
        w = (c - a) / n
        for i in range(n):
            b(a + i * w + 1.5, a + (i + 1) * w - 1.5, D_UP - F, D_UP, Z_U0, Z_BOX - 3, "enamel")
        b(a + 10, c - 10, 30, 60, Z_U0 - 8, Z_U0, "led")
    # пеналы
    b(XT, WALL, 0, D_TALL - F, 0, Z_BOX, "veneer_c")
    b(XT, WALL, D_TALL - 80, D_TALL - 64, 0, PL, "veneer")
    g0, g1 = XT + 1.5, XT + 598.5
    for fx0, fx1, fz0, fz1 in ((g0, g0 + 22, PL + 3, Z_BOX - 3), (g1 - 22, g1, PL + 3, Z_BOX - 3),
                               (g0 + 22, g1 - 22, PL + 3, PL + 25), (g0 + 22, g1 - 22, Z_BOX - 25, Z_BOX - 3)):
        b(fx0, fx1, D_TALL - F, D_TALL, fz0, fz1, "black")
    b(g0 + 22, g1 - 22, D_TALL - 4, D_TALL + 1, PL + 25, Z_BOX - 25, "glass")
    for z in range(470, 2400, 360):
        b(XT + F + 10, XT + 600 - F - 10, 40, D_TALL - 40, z, z + 8, "glass_shelf")
    for xx in (XT + F, XT + 600 - F - 12):
        b(xx, xx + 12, D_TALL - 70, D_TALL - 55, PL + 40, Z_BOX - 40, "led")
    b(XT + 601.5, WALL - 1.5, D_TALL - F, D_TALL, PL + 3, Z_COL, "veneer")
    b(XT + 601.5, WALL - 1.5, D_TALL - F, D_TALL, Z_COL + 3, Z_BOX - 3, "veneer")
    b(XT + 601.5, XT + 616, D_TALL, D_TALL + 22, 1100, 1900, "walnut_solid")
    return M


ANCHORS = {   # точки для выносок и размеров
    "box": (700, D_FR, 2700), "above_fr": (700, D_FR, 2250), "fridge": (500, 20 + FRIDGE[2] + 8, 1500), "frame": (F + 40, FRAME_Y, 1000),
    "upper": (3300, D_UP, 2100), "gola": (X_B0 + 450, DC + F, 467), "top": (3600, 450, ZB + CT),
    "glass": (XT + 300, D_TALL, 1700), "column": (XT + 750, D_TALL, 1300), "col_top": (XT + 750, D_TALL, 2250), "handle": (XT + 608, D_TALL + 22, 1500),
    "window": (2395, 0, 2200), "sink": (OFF["sink"] + 375, 330, ZB + CT), "hob": (OFF["oven"] + 300, 320, ZB + CT + 5), "dw": (OFF["dw"] + 300, DC + F, 500),
}


if __name__ == "__main__":
    json.dump({"boxes": model(), "anchors": ANCHORS}, open(os.path.join(HERE, "model.json"), "w"))
    print("ok", XT, BASE)
