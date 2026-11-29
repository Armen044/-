#!/usr/bin/env python3
"""Лист 3 — коммерческое предложение (оформление по примеру заказчика)."""
import base64
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = "DejaVu Sans, Arial, sans-serif"
INK, GREY, LINE = "#1a1a1a", "#7a7a7a", "#cfcfcf"
o = []


def e(x):
    o.append(x)


def t(x, y, s, size=2.6, anchor="start", weight="normal", fill=INK, ls=0):
    e(f'<text x="{x:.2f}" y="{y:.2f}" font-family="{FONT}" font-size="{size}" text-anchor="{anchor}" '
      f'font-weight="{weight}" fill="{fill}" letter-spacing="{ls}">{s}</text>')


def ln(x1, y1, x2, y2, w=0.2, c=LINE):
    e(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{c}" stroke-width="{w}"/>')


_n = [0]


def img(path, x, y, w, h, fit="slice", border=True, bg="#fff"):
    _n[0] += 1
    b64 = base64.b64encode(open(os.path.join(HERE, path), "rb").read()).decode()
    e(f'<clipPath id="c{_n[0]}"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="1.2"/></clipPath>'
      f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="1.2" fill="{bg}"/>'
      f'<image x="{x}" y="{y}" width="{w}" height="{h}" preserveAspectRatio="xMidYMid {fit}" clip-path="url(#c{_n[0]})" '
      f'href="data:image/jpeg;base64,{b64}"/>')
    if border:
        e(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="1.2" fill="none" stroke="#e2e2e2" stroke-width="0.25"/>')


def table(x, y, w, title, rows, cols):
    t(x, y, title, 3.3, weight="bold")
    ln(x, y + 2.5, x + w, y + 2.5, 0.35, INK)
    yy = y + 2.5
    for r in rows:
        lines = max(len(c.split("\n")) for c in r)
        h = 3.6 + lines * 3.1
        for (cx, cw), c in zip(cols, r):
            for i, part in enumerate(c.split("\n")):
                bold = cx == cols[0][0]
                strong = part.startswith("**")
                part = part.strip("*")
                t(x + cx, yy + 4.6 + i * 3.2, part, 2.35, weight="bold" if bold or strong else "normal",
                  fill=INK if bold or strong or cx != cols[-1][0] else GREY,
                  anchor="end" if cx == cols[-1][0] and cw == "end" else "start")
        yy += h
        ln(x, yy, x + w, yy)
    return yy


W, H = 420, 297
e(f'<rect width="{W}" height="{H}" fill="#fff"/>')
e(f'<rect x="14" y="10" width="392" height="2.2" fill="{INK}"/>')
t(14, 22, "RUSTAMYAN", 3.0, weight="bold", ls=1.2)
t(210, 22, "Коммерческое предложение · 29.11.2026", 2.5, "middle", fill=GREY)
t(406, 22, "03", 2.6, "end", fill=GREY)
t(14, 35, "Позиция 01", 2.6, fill=GREY)
t(34, 35.4, "Кухня", 6.2, weight="normal")
t(406, 35, "Кухня-гостиная · стена 5580", 2.8, "end")

# ---- ряд изображений
Y0, HH = 42, 84
img("kp/axo.jpg", 14, Y0, 150, HH, "meet")
img("kp/drawing.jpg", 168, Y0, 136, HH, "meet")
# карточка шпона
e(f'<rect x="308" y="{Y0}" width="98" height="{HH}" rx="1.2" fill="#f7f6f4" stroke="#e2e2e2" stroke-width="0.25"/>')
img("kp/veneer.jpg", 312, Y0 + 4, 50, HH - 8, "slice", False)
t(366, Y0 + 10, "Орех американский", 3.0, weight="bold")
t(366, Y0 + 14.5, "натуральный шпон", 2.4, fill=GREY)
e(f'<rect x="366" y="{Y0 + 19}" width="22" height="5" rx="1" fill="#e9d48a"/>')
t(377, Y0 + 22.4, "основной", 2.1, "middle")
for i, (a, b) in enumerate((("Где", "пеналы, витрина,"), ("", "шкаф над холод.,"), ("", "обшивка короба"),
                            ("Покрытие", "лак, матовый"), ("Текстура", "вертикально"))):
    t(366, Y0 + 32 + i * 4.6, a, 2.1, fill=GREY)
    t(380, Y0 + 32 + i * 4.6, b, 2.1)
img("kp/veneer2.jpg", 366, Y0 + 58, 36, 22, "slice", False)
for x, s in ((14, "Визуализация"), (168, "Чертёж"), (308, "Материал")):
    t(x, Y0 + HH + 5, s, 2.3, fill=GREY)

# ---- таблицы
YT = Y0 + HH + 17
mat_cols = [(0, ""), (34, ""), (82, "")]
mats = [
    ("Корпус", "ЛДСП Egger, 16 мм", "задняя стенка — ЛДСП 16 мм\nв цвет корпуса"),
    ("Фасад 1\n(низ, верх)", "МДФ", "эмаль, двусторонняя покраска;\n% блеска лака — по согласованию"),
    ("Фасад 2\n(пеналы)", "МДФ", "шпон американский орех"),
    ("Витрина", "корпус — шпон\nамериканский орех", "стеклянные полки, подсветка"),
    ("Фасад 3\n(витрина)", "алюм. рамка, чёрная", "стекло — по согласованию"),
    ("Обшивка короба", "МДФ", "шпон американский орех"),
    ("Столешница", "700 мм", "**не входит в стоимость"),
]
table(14, YT, 186, "Материалы", mats, mat_cols)
fit_cols = [(0, ""), (30, ""), (186, "end")]
fits = [
    ("Петли", "Blum CLIP top BLUMOTION, с доводчиком", "вкл. в стоимость"),
    ("Ящики", "Blum MERIVOBOX, полное выдвижение", "вкл. в стоимость"),
    ("Колонна", "выкатная Firmax, 300 мм", "вкл. в стоимость"),
    ("Ручки", "профиль Gola, чёрный", "вкл. в стоимость"),
    ("Верхние шкафы", "над рабочей зоной — двойное дно\nс профилем Gola, чёрный", "вкл. в стоимость"),
    ("Подсветка", "витрина — вертикальная LED\nс двух сторон; рабочая зона — по ТЗ", "вкл. в стоимость"),
    ("Холодильник", "Kuppersberg NFFD 185 DX, рамка шпон", "техника заказчика"),
]
table(220, YT, 186, "Фурнитура и подсветка", fits, fit_cols)

# ---- фото фурнитуры
YP = 232
t(14, YP - 3, "Фурнитура", 3.3, weight="bold")
ln(14, YP - 0.5, 406, YP - 0.5, 0.35, INK)
cards = [("kp/drawer1.jpg", "Blum MERIVOBOX", "высокий ящик с рейлингом"),
         ("kp/drawer2.jpg", "Blum MERIVOBOX", "ящик, полное выдвижение"),
         ("kp/column.jpg" if os.path.exists(os.path.join(HERE, "kp/column.jpg")) else None, "Firmax, колонна 300", "выкатная, 6 корзин"),
         ("kp/veneer2.jpg", "Шпон ам. орех", "текстура фасадов")]
cw = 94
for i, (p, a, b) in enumerate(cards):
    x = 14 + i * (cw + 5.33)
    if p:
        img(p, x, YP + 3, 34, 34, "slice")
    else:
        e(f'<rect x="{x}" y="{YP + 3}" width="34" height="34" rx="1.2" fill="#f3f3f3" stroke="#e2e2e2" stroke-width="0.25"/>')
        for k in range(4):
            e(f'<rect x="{x + 9}" y="{YP + 7 + k * 7}" width="16" height="5" rx="0.6" fill="none" stroke="#999" stroke-width="0.3"/>')
        e(f'<rect x="{x + 7}" y="{YP + 5}" width="20" height="30" rx="0.8" fill="none" stroke="#777" stroke-width="0.35"/>')
    t(x + 38, YP + 10, a, 2.6, weight="bold")
    t(x + 38, YP + 14.5, b, 2.2, fill=GREY)

with open(os.path.join(HERE, "list3.svg"), "w") as f:
    f.write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}mm" height="{H}mm" viewBox="0 0 {W} {H}">{"".join(o)}</svg>')


# ================================================================ лист КП-2: варианты и стоимость
o.clear()
e(f'<rect width="{W}" height="{H}" fill="#fff"/>')
e(f'<rect x="14" y="10" width="392" height="2.2" fill="{INK}"/>')
t(14, 22, "RUSTAMYAN", 3.0, weight="bold", ls=1.2)
t(210, 22, "Коммерческое предложение · 29.11.2026", 2.5, "middle", fill=GREY)
t(406, 22, "04", 2.6, "end", fill=GREY)
t(14, 35, "Позиция 01", 2.6, fill=GREY)
t(34, 35.4, "Кухня — варианты и стоимость", 6.2)
t(406, 35, "Отличие вариантов — выкатные ящики", 2.8, "end")

VARS = [
    ("Вариант 1", "Blum MERIVOBOX", "высокие ящики с рейлингом", "kp/drawer1.jpg"),
    ("Вариант 2", "Blum MERIVOBOX", "высокие ящики со стеклянной боковиной", "kp/v2.jpg"),
    ("Вариант 3", "М'АРТБОКС", "ящики чёрные, с доводчиком (софт)", "kp/v3.jpg"),
]
PRICES = json.load(open(os.path.join(HERE, "prices.json"))) if os.path.exists(os.path.join(HERE, "prices.json")) else {}
cw, Y1 = 124, 44
for i, (vn, a, b, p) in enumerate(VARS):
    x = 14 + i * (cw + 10)
    e(f'<rect x="{x}" y="{Y1}" width="{cw}" height="150" rx="1.5" fill="#f7f6f4" stroke="#e2e2e2" stroke-width="0.25"/>')
    t(x + 6, Y1 + 9, vn, 2.6, fill=GREY)
    t(x + 6, Y1 + 16, a, 3.6, weight="bold")
    t(x + 6, Y1 + 21.5, b, 2.4, fill=GREY)
    if p and os.path.exists(os.path.join(HERE, p)):
        img(p, x + 6, Y1 + 26, cw - 12, 84, "slice")
    else:
        e(f'<rect x="{x + 6}" y="{Y1 + 26}" width="{cw - 12}" height="84" rx="1.2" fill="#fff" stroke="#d9d9d9" stroke-width="0.3" stroke-dasharray="1.5 1"/>')
        t(x + cw / 2, Y1 + 69, "фото — после согласования", 2.4, "middle", fill=GREY)
    ln(x + 6, Y1 + 118, x + cw - 6, Y1 + 118, 0.3, INK)
    t(x + 6, Y1 + 126, "Стоимость", 2.4, fill=GREY)
    t(x + cw - 6, Y1 + 141, PRICES.get(str(i + 1), "по расчёту"), 6.0, "end")

YB = 208
t(14, YB, "Сроки", 3.3, weight="bold")
ln(14, YB + 2.5, 200, YB + 2.5, 0.35, INK)
t(14, YB + 11, "45–50 рабочих дней", 5.0)
t(14, YB + 18, "со дня оплаты", 2.6, fill=GREY)
t(220, YB, "Не входит в стоимость", 3.3, weight="bold")
ln(220, YB + 2.5, 406, YB + 2.5, 0.35, INK)
for i, s_ in enumerate(("Столешница", "Накладные ручки", "Подключение электрики", "Подключение сантехники")):
    yy = YB + 9 + i * 6.5
    e(f'<circle cx="{221.5}" cy="{yy - 1}" r="0.8" fill="{INK}"/>')
    t(225, yy, s_, 2.9, weight="bold")
    ln(220, yy + 2.6, 406, yy + 2.6)
t(14, 280, "Во всех вариантах одинаковы корпус, фасады, витрина, колонна Firmax, петли Blum и профиль Gola — см. стр. 03.", 2.4, fill=GREY)
with open(os.path.join(HERE, "list4.svg"), "w") as f:
    f.write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}mm" height="{H}mm" viewBox="0 0 {W} {H}">{"".join(o)}</svg>')
