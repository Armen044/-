#!/usr/bin/env python3
"""Кадры для рилс «сборка шкафа»: 1 — детали стопкой на полу, 2 — собран корпус, 3 — готовый шкаф.
Берётся 3D-модель шкафа в прихожей (shkaf), вертикальный формат 1080 × 1920 без интерфейса."""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "..", "shkaf")
sys.path.insert(0, SRC)
import model                                                  # noqa: E402

model.build()
boxes, groups = model.boxes, model.groups
room = [b for b in boxes if b[6].startswith("wall") or b[6] in ("floor", "door_entry")]
room.append([-120, 2935, -100, 2100, model.CEIL, model.CEIL + 30, "wall_back"])   # потолок
cab = [b for b in boxes if b not in room]
no_doors = [b for b in cab if not (len(b) > 7 and b[7].startswith("door"))
            and not b[6].startswith("cloth") and b[6] not in ("box", "box2", "shoe", "rail")]

# стопка деталей на полу перед стеной: панели лежат плашмя
pile, z = [], 0
for L, W, kind, n in ((2280, 600, "carcass", 2), (1580, 580, "carcass", 3), (780, 580, "carcass", 4),
                      (2150, 780, "facade", 2), (2150, 780, "facade", 2), (700, 560, "shelf", 2)):
    for i in range(n):
        x0 = 150 + (i % 2) * 25
        y0 = 650 + (i % 3) * 15
        pile.append([x0, x0 + L, y0, y0 + W, z, z + 16, kind])
        z += 16
pile.append([1350, 1700, 400, 600, 0, 260, "box"])            # коробка с фурнитурой

stages = {"1_detali": room + pile, "2_korpus": room + no_doors, "3_gotovo": room + cab}
tpl = open(os.path.join(SRC, "template.html"), encoding="utf-8").read()
three = open(os.path.join(SRC, "..", "garderobnaya", "vendor", "three.min.js"), encoding="utf-8").read()
kit = open(os.path.join(SRC, "kit.js"), encoding="utf-8").read()
css = "<style>header,nav,#tip{display:none!important}</style>"
for name, bx in stages.items():
    data = {"boxes": bx, "groups": groups, "cloth": model.CLOTH,
            "meta": {"mid": model.MID, "w": model.W, "za": model.ZA, "shelf": model.SHELF, "cd": model.CD}}
    html = tpl.replace("/*__DATA__*/", json.dumps(data)).replace("/*__KIT__*/", kit).replace("/*__THREE__*/", three)
    html = html.replace("const target = new THREE.Vector3(860, 1350, 500);",
                        "const target = new THREE.Vector3(830, 1250, 650);")
    html = html.replace("const sph = { r: 4600, theta: 0.42, phi: 1.28 };",
                        "const sph = { r: 2900, theta: 0.30, phi: 1.40 };")
    html = html.replace("</head>", css + "</head>")
    if name.startswith("1"):
        html = html.replace("scene.add(strip);", "")
    open(os.path.join(HERE, f"_{name}.html"), "w", encoding="utf-8").write(html)
print("ok")
