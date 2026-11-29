#!/usr/bin/env python3
"""Листы: 1 — аксонометрия (3D-рендер axo.png + выноски и размеры), 2 — развёртка и план.
`python3 sheet.py points` — список 3D-точек для проекции; без аргумента — сборка SVG."""
import base64
import json
import os
import sys

from model import *          # noqa: F401,F403

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = "DejaVu Sans, Arial, sans-serif"
RED = "#b03a2e"
IMG = (60, 30, 300)          # картинка на листе: x, y, ширина (мм)
PXW, PXH = 4800, 3200

# ---- точки для размеров
xs = [0, X_B0]
for w, _ in BASE:
    xs.append(xs[-1] + w)
xs += [XT + 600, WALL]
YD = D_TALL + 260
DIMS = []                                  # (p0, p1, текст, сдвиг текста)
for a, b in zip(xs, xs[1:]):
    DIMS.append(((a, YD, 0), (b, YD, 0), str(round(b - a)), "chain"))
DIMS.append(((0, YD + 330, 0), (WALL, YD + 330, 0), "5580", "total"))
lv = [0, PL, ZB + CT, Z_U0, Z_BOX, H]
for a, b in zip(lv, lv[1:]):
    DIMS.append(((WALL + 450, D_TALL, a), (WALL + 450, D_TALL, b), str(b - a), "h"))
DIMS.append(((WALL + 850, D_TALL, 0), (WALL + 850, D_TALL, H), str(H), "h"))
DIMS.append(((WALL + 60, 0, -5), (WALL + 60, D_TALL, -5), "725", "d"))
DIMS.append(((X_FR + 40, 0, ZB + CT + 4), (X_FR + 40, D_TOP, ZB + CT + 4), "700", "d"))
DIMS.append(((WIN[1] + 80, 0, Z_U0 - 6), (WIN[1] + 80, D_UP, Z_U0 - 6), "400", "d"))
DIMS.append(((-60, 0, -5), (-60, D_FR, -5), "725", "d"))
ANCH = json.load(open(os.path.join(HERE, "model.json")))["anchors"] if os.path.exists(os.path.join(HERE, "model.json")) else {}
KEYS = list(ANCH)


def points():
    pts = [ANCH[k] for k in KEYS]
    for p0, p1, *_ in DIMS:
        pts += [list(p0), list(p1)]
    json.dump(pts, open(os.path.join(HERE, "points.json"), "w"))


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
        s.e(f'<line x1="{x1:.2f}" y1="{y1:.2f}" x2="{x2:.2f}" y2="{y2:.2f}" stroke="{c}" stroke-width="{w}" stroke-linecap="round"{d}/>')

    def save(s, name):
        defs = ('<defs><pattern id="ven" width="1.6" height="8" patternUnits="userSpaceOnUse"><rect width="1.6" height="8" fill="#9c7a5c"/>'
                '<line x1="0.4" y1="0" x2="0.5" y2="8" stroke="#6e4e35" stroke-width="0.18"/><line x1="1.2" y1="0" x2="1.15" y2="8" stroke="#86644a" stroke-width="0.1"/></pattern>'
                '<pattern id="glass" width="3" height="3" patternUnits="userSpaceOnUse" patternTransform="rotate(-45)"><rect width="3" height="3" fill="#eaf3f6"/>'
                '<line x1="0" y1="0" x2="0" y2="3" stroke="#b7d2dc" stroke-width="0.2"/></pattern></defs>')
        with open(os.path.join(HERE, name), "w") as f:
            f.write(f'<svg xmlns="http://www.w3.org/2000/svg" width="420mm" height="297mm" viewBox="0 0 420 297">{defs}'
                    f'<rect width="420" height="297" fill="#fff"/><rect x="5" y="5" width="410" height="287" fill="none" stroke="#222" stroke-width="0.4"/>'
                    f'{"".join(s.o)}</svg>')


# ---------------------------------------------------------------- лист 1
LABELS = {
    "box": ("L", ["Короб h 330 (230 + 100)", "обшивка — шпон ореха"]),
    "above_fr": ("L", ["Шкаф над холодильником", "фасады МДФ шпон ореха"]),
    "fridge": ("L", ["Kuppersberg NFFD 185 DX", "910 × 1825"]),
    "frame": ("L", ["Рамка 80 из шпона вокруг", "холодильника, утоплена на 60", "(725 − 60 = 665)"]),
    "hob": ("L", ["Варочная панель 600", "под окном, духовой шкаф 600"]),
    "dw": ("L", ["Посудомойка 600", "встраиваемая"]),
    "gola": ("L", ["Gola профиль L + C", "ящики Blum MERIVOBOX"]),
    "sink": ("L", ["Мойка 700", "в модуле 750"]),
    "upper": ("R", ["Фасады МДФ в эмали", "покраска с двух сторон"]),
    "window": ("R", ["Окно 970"]),
    "glass": ("R", ["Витрина 600: шпон ореха,", "фасад — чёрная алюм. рамка,", "стекло, полки стекло, LED"]),
    "handle": ("R", ["Торцевая ручка", "массив ореха"]),
    "column": ("R", ["Выкатная колонна 300", "фасад h 2000, шпон ореха"]),
    "col_top": ("R", ["Над колонной — дверь", "шпон ореха"]),
    "top": ("R", ["Столешница 700", "пеналы 725 — заподлицо"]),
}


def sheet1():
    s = Sheet("Кухня — общий вид, материалы",
              "Аксонометрия по замеру: стена 5580, короб 380 × 330 (с обшивкой), потолок 2795; дверь справа закрывается пеналами  |  Размеры в мм", 1)
    proj = json.load(open(os.path.join(HERE, "proj.json")))
    k = IMG[2] / PXW
    S = lambda p: (IMG[0] + p[0] * k, IMG[1] + p[1] * k)
    b64 = base64.b64encode(open(os.path.join(HERE, "axo.png"), "rb").read()).decode()
    s.e(f'<image x="{IMG[0]}" y="{IMG[1]}" width="{IMG[2]}" height="{IMG[2] * PXH / PXW:.2f}" href="data:image/png;base64,{b64}"/>')
    an = {key: S(proj[i]) for i, key in enumerate(KEYS)}
    dp = proj[len(KEYS):]
    # размеры
    for i, (p0, p1, lab, kind) in enumerate(DIMS):
        a, b = S(dp[2 * i]), S(dp[2 * i + 1])
        s.ln(*a, *b, 0.16, "#333")
        for q in (a, b):
            s.ln(q[0] - 0.7, q[1] + 0.7, q[0] + 0.7, q[1] - 0.7, 0.3, "#333")
        mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        if kind in ("chain", "total"):
            import math
            ang = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
            s.t(mx, my - 0.9, lab, 2.0 if kind == "chain" else 2.5, rot=ang, weight="bold" if kind == "total" else "normal")
        elif kind == "h":
            s.t(mx + 1.2, my + 0.8, lab, 2.1, "start")
        else:
            s.t(mx + (1.5 if p0[0] > 0 else -1.5), my + 2.6, lab, 2.0, "start" if p0[0] > 0 else "end")
    # выноски: по каждой стороне — в порядке экранного y, без пересечений
    for kk in LABELS:
        LABELS[kk] = ("L" if an[kk][0] < 210 or kk in ("sink", "dw") else "R", LABELS[kk][1])
    for side, xl in (("L", 58), ("R", 362)):
        keys = sorted([kk for kk, (sd, _) in LABELS.items() if sd == side], key=lambda kk: an[kk][1])
        ys, y_min = [], 42
        for kk in keys:
            n = len(LABELS[kk][1])
            y = max(an[kk][1] - 6, y_min)
            ys.append(y)
            y_min = y + 6 + n * 3.3
        for kk, y in zip(keys, ys):
            ax, ay = an[kk]
            lines = LABELS[kk][1]
            s.e(f'<circle cx="{ax:.2f}" cy="{ay:.2f}" r="0.6" fill="#222"/>')
            if side == "L":
                s.ln(ax, ay, xl + 2, y, 0.18, "#555")
                s.ln(xl + 2, y, xl - 42, y, 0.18, "#555")
                for i, l in enumerate(lines):
                    s.t(xl - 42, y - 1.0 + i * 3.3 - (0 if i == 0 else 0) + (0 if i == 0 else 1.4), l, 2.35, "start", "bold" if i == 0 else "normal")
            else:
                s.ln(ax, ay, xl - 2, y, 0.18, "#555")
                s.ln(xl - 2, y, xl + 42, y, 0.18, "#555")
                for i, l in enumerate(lines):
                    s.t(xl, y - 1.0 + (0 if i == 0 else 1.4) + i * 3.3, l, 2.35, "start", "bold" if i == 0 else "normal")
    s.save("list1.svg")


# ---------------------------------------------------------------- лист 2
def sheet2():
    s = Sheet("Кухня — развёртка и план", "Развёртка по стене М 1:25, план М 1:25  |  Размеры в мм", 2)
    K = 1 / 25
    X, G = 40, 160
    f = lambda x, z: (X + x * K, G - z * K)

    def R(x0, z0, x1, z1, fill="none", st="#444", w=0.2):
        s.e(f'<rect x="{X + min(x0, x1) * K:.2f}" y="{G - max(z0, z1) * K:.2f}" width="{abs(x1 - x0) * K:.2f}" '
            f'height="{abs(z1 - z0) * K:.2f}" fill="{fill}" stroke="{st}" stroke-width="{w}"/>')

    def op(x0, x1, z0, z1, hinge):
        if hinge == "L":
            pts = [f(x1, z0), f(x0, (z0 + z1) / 2), f(x1, z1)]
        elif hinge == "R":
            pts = [f(x0, z0), f(x1, (z0 + z1) / 2), f(x0, z1)]
        else:
            pts = [f(x0, z0), f((x0 + x1) / 2, z1), f(x1, z0)]
        s.e('<polyline points="' + " ".join(f"{a:.2f},{b:.2f}" for a, b in pts) + '" fill="none" stroke="#999" stroke-width="0.15" stroke-dasharray="1 0.8"/>')

    R(0, 0, WALL, H, "#fafaf8", "#999", 0.15)
    R(WIN[0], WIN[2], WIN[1], WIN[3], "url(#glass)", "#555", 0.3)
    R(0, Z_BOX, WALL, H, "url(#ven)")
    R(0, 0, F, Z_BOX, "url(#ven)")
    R(X_FR - F, 0, X_FR, Z_BOX, "url(#ven)")
    R(F, 0, F + GAP_FR, Z_FRT, "url(#ven)")
    R(X_FR - F - GAP_FR, 0, X_FR - F, Z_FRT, "url(#ven)")
    R(F + GAP_FR, FRIDGE[1], X_FR - F - GAP_FR, Z_FRT, "url(#ven)")
    R(F + GAP_FR, 0, F + GAP_FR + FRIDGE[0], FRIDGE[1], "#c4c7ca")
    x, y = f(X_FR / 2, 900)
    s.t(x, y, "NFFD 185 DX", 2.0, fill="#333")
    for i in range(2):
        a = F + i * (X_FR - 2 * F) / 2
        R(a + 1.5, Z_FRT + 3, a + (X_FR - 2 * F) / 2 - 1.5, Z_BOX - 3, "url(#ven)")
        op(a + 1.5, a + (X_FR - 2 * F) / 2 - 1.5, Z_FRT + 3, Z_BOX - 3, "L" if i == 0 else "R")
    R(X_FR, ZB, XT, ZB + CT, "#efede8")
    R(X_FR, 0, XT, PL, "#e2e0db")
    x = X_B0
    for w, kd in BASE:
        a, c = x + 1.5, x + w - 1.5
        if kd == "oven":
            R(a, PL + 3, c, 235, "#fff")
            R(a, 251, c, 846, "#2a2b2e", "#111")
        elif kd == "drawers":
            for z0, z1 in DRW:
                R(a, z0, c, z1, "#fff")
        elif kd == "sink":
            m = (a + c) / 2
            R(a, PL + 3, m - 1.5, ZB - 30, "#fff")
            R(m + 1.5, PL + 3, c, ZB - 30, "#fff")
            op(a, m - 1.5, PL + 3, ZB - 30, "L")
            op(m + 1.5, c, PL + 3, ZB - 30, "R")
        else:
            R(a, PL + 3, c, ZB - 30, "#fff")
            xx, yy = f(x + w / 2, 480)
            s.t(xx, yy, "ПММ" if kd == "dw" else "бут.", 1.8, fill="#888")
        x += w
    for a, c, n in UPPER:
        w = (c - a) / n
        for i in range(n):
            R(a + i * w + 1.5, Z_U0, a + (i + 1) * w - 1.5, Z_BOX - 3, "#fff")
            op(a + i * w + 1.5, a + (i + 1) * w - 1.5, Z_U0, Z_BOX - 3, "L" if i % 2 == 0 else "R")
    R(XT, 0, WALL, PL, "url(#ven)")
    R(XT + 1.5, PL + 3, XT + 598.5, Z_BOX - 3, "#222")
    R(XT + 23, PL + 25, XT + 577, Z_BOX - 25, "url(#glass)", "#555", 0.15)
    op(XT + 1.5, XT + 598.5, PL + 3, Z_BOX - 3, "L")
    R(XT + 601.5, PL + 3, WALL - 1.5, Z_COL, "url(#ven)")
    R(XT + 601.5, Z_COL + 3, WALL - 1.5, Z_BOX - 3, "url(#ven)")
    op(XT + 601.5, WALL - 1.5, Z_COL + 3, Z_BOX - 3, "R")
    R(XT + 601.5, 1100, XT + 616, 1900, "#5c3f27", "#3d2a18", 0.1)
    xx, yy = f((DOOR[0] + DOOR[1]) / 2, 2380)

    def dh(x1, x2, y, lab, size=1.8):
        s.ln(x1, y, x2, y, 0.15, RED)
        for q in (x1, x2):
            s.ln(q - 0.6, y + 0.6, q + 0.6, y - 0.6, 0.28, RED)
        s.t((x1 + x2) / 2, y - 0.7, lab, size, fill=RED)

    def dv(y1, y2, x, lab, size=1.8, side=1.5):
        s.ln(x, y1, x, y2, 0.15, RED)
        for q in (y1, y2):
            s.ln(x - 0.6, q + 0.6, x + 0.6, q - 0.6, 0.28, RED)
        s.t(x + side * 0.7, (y1 + y2) / 2, lab, size, fill=RED, rot=-90)

    for a, b in zip(xs, xs[1:]):
        dh(f(a, 0)[0], f(b, 0)[0], G + 5, str(round(b - a)), 1.6)
    dh(f(0, 0)[0], f(WALL, 0)[0], G + 10, "5580", 2.2)
    for a, b in ((0, WIN[0]), (WIN[0], WIN[1]), (WIN[1], WALL)):
        dh(f(a, 0)[0], f(b, 0)[0], f(0, H)[1] - 4, str(b - a), 1.7)
    xr = f(WALL, 0)[0] + 5
    for a, b in zip(lv, lv[1:]):
        dv(f(0, a)[1], f(0, b)[1], xr, str(b - a))
    dv(f(0, 0)[1], f(0, H)[1], xr + 6, str(H), 2.0)
    dv(f(0, 0)[1], f(0, Z_FRT)[1], X - 4, str(Z_FRT), 1.7, -1.5)
    dv(f(0, 0)[1], f(0, Z_COL)[1], f(WALL, 0)[0] - 2, str(Z_COL), 1.6)
    s.t(X + WALL * K / 2, f(0, H)[1] - 9, "РАЗВЁРТКА (пунктир — открывание)", 2.8, weight="bold")

    # план
    Y = 205
    p = lambda x, y: (X + x * K, Y + y * K)

    def Rp(x0, y0, x1, y1, fill="none", st="#444", w=0.2):
        a, b = p(x0, y0), p(x1, y1)
        s.e(f'<rect x="{a[0]:.2f}" y="{a[1]:.2f}" width="{b[0]-a[0]:.2f}" height="{b[1]-a[1]:.2f}" fill="{fill}" stroke="{st}" stroke-width="{w}"/>')
    s.ln(*p(-100, 0), *p(WALL + 100, 0), 0.6)
    s.ln(*p(WIN[0], -60), *p(WIN[1], -60), 1.2, "#9cc3d2")
    s.ln(*p(DOOR[0], -60), *p(DOOR[1], -60), 1.2, "#bbb")
    Rp(0, 0, WALL, BOX_D, "none", "#888", 0.15)
    Rp(0, 0, F, D_FR, "url(#ven)")
    Rp(X_FR - F, 0, X_FR, D_FR, "url(#ven)")
    Rp(F, FRAME_Y - F, F + GAP_FR, FRAME_Y, "url(#ven)")
    Rp(X_FR - F - GAP_FR, FRAME_Y - F, X_FR - F, FRAME_Y, "url(#ven)")
    Rp(F + GAP_FR, 20, F + GAP_FR + FRIDGE[0], 20 + FRIDGE[2], "#c4c7ca")
    Rp(X_FR, 0, XT, D_TOP, "#efede8")
    Rp(OFF["oven"] + 10, 60, OFF["oven"] + 590, 580, "#1d1e20")
    Rp(OFF["sink"] + 25, 90, OFF["sink"] + 725, 560, "#cfd2d4")
    Rp(XT, 0, WALL, D_TALL, "url(#ven)")
    s.ln(*p(XT + 600, 0), *p(XT + 600, D_TALL), 0.2)
    s.ln(*p(X_FR, D_UP), *p(XT, D_UP), 0.25, "#444", "2 1")
    for x_, lab, col in ((OFF["oven"] + 300, "варочная", "#fff"), (OFF["sink"] + 375, "мойка 700", "#333")):
        a = p(x_, 330)
        s.t(a[0], a[1], lab, 1.7, fill=col)
    seq = [0, X_FR, OFF["oven"] + 10, OFF["oven"] + 590, OFF["sink"] + 25, OFF["sink"] + 725, XT, XT + 600, WALL]
    for a, b in zip(seq, seq[1:]):
        dh(p(a, 0)[0], p(b, 0)[0], p(0, D_TALL)[1] + 5, str(round(b - a)), 1.6)
    dh(p(X_B0, 0)[0], p(XT, 0)[0], p(0, D_TALL)[1] + 10, f"столешница {XT - X_B0} × 700", 1.8)
    dv(p(0, 0)[1], p(0, D_TALL)[1], p(WALL, 0)[0] + 4, "725")
    dv(p(0, 0)[1], p(0, D_TOP)[1], p(X_FR, 0)[0] + 3, "700")
    dv(p(0, 0)[1], p(0, D_FR)[1], X - 3, "725", 1.7, -1.5)
    dv(p(0, 0)[1], p(0, FRAME_Y)[1], X + 1.5, "665", 1.5, 1.5)
    s.t(X + WALL * K / 2, Y - 5, "ПЛАН (пунктир — верхние шкафы 400, тонкая линия — короб 380, серым — дверь за кухней)", 2.6, weight="bold")
    X2, Y2 = 300, 178
    s.t(X2, Y2, "Примечания", 3, "start", "bold")
    for i, n in enumerate([
        "• Кухня на всю стену 5580; дверь справа закрывается пеналами.",
        "• Холодильник Kuppersberg NFFD 185 DX 910 × 1825 (глубину",
        "  ~695 сверить по паспорту): зазоры 80 с боков и сверху,",
        "  ниша 1070 × 1905. Боковины пенала — 725; вокруг холодильника",
        "  рамка из шпона шириной 80, утоплена на 60 (лицо на 665),",
        "  чтобы не мешать открыванию дверей.",
        "• Столешница 700; пеналы 725 — столешница не выступает.",
        "• Верхние шкафы 400 (корпус 380 — по коробу), высота 965.",
        "• Варочная под окном — вытяжку не повесить: нужна встраиваемая",
        "  в столешницу (downdraft) или островная/потолочная.",
        "• Модуль 570 между ПММ и мойкой — шланги ПММ через него.",
        "• Выкатная колонна: фасад до 2000, выше — отдельная дверь.",
        "• 2 мм компенсации — у пенала холодильника.",
        "• Короб 380 × 230 + обшивка шпоном ореха, общая высота 330.",
        "• Высоты окна (низ 1000, верх 2350) — уточнить по замеру.",
        "• Фасады МДФ эмаль (2 стороны), Gola; пеналы, обшивка",
        "  короба, шкаф над холодильником — шпон ореха. Blum, Firmax.",
        "• Витрина: фасад — чёрная алюм. рамка, стекло по согласованию.",
    ]):
        s.t(X2, Y2 + 5 + i * 3.6, n, 2.1, "start")
    s.save("list2.svg")


if __name__ == "__main__":
    if sys.argv[1:] == ["points"]:
        points()
    else:
        sheet1()
        sheet2()
