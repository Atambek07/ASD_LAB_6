#!/usr/bin/env python3
"""Рисунки к отчёту по лаб. №6: структура списка, декомпозиция, блок-схемы.

Блок-схемы описываются списком блоков основной колонки, раскладка
считается автоматически. Обозначения: овал — начало/конец, прямоугольник —
действие, ромб — условие, параллелограмм — ввод/вывод.
Запуск: .venv/bin/python make_diagrams.py  (PNG появятся в tools/fig/)
"""

from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

OUT = Path(__file__).resolve().parent / "fig"
LINE = (0, 0, 0)
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONT_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
_fonts = {}


def font(size=24, bold=False):
    if (size, bold) not in _fonts:
        _fonts[(size, bold)] = ImageFont.truetype(FONT_B if bold else FONT, size)
    return _fonts[(size, bold)]


_probe = ImageDraw.Draw(Image.new("RGB", (10, 10)))


def wrap(text, width, f):
    lines = []
    for paragraph in text.split("\n"):
        cur = ""
        for word in paragraph.split(" "):
            cand = (cur + " " + word).strip()
            if cur and _probe.textlength(cand, font=f) > width:
                lines.append(cur)
                cur = word
            else:
                cur = cand
        lines.append(cur)
    return lines


def put_text(d, cx, cy, lines, f, step=31):
    y = cy - step * (len(lines) - 1) / 2
    for line in lines:
        d.text((cx, y), line, font=f, fill=LINE, anchor="mm")
        y += step


def arrow(d, pts, head=True):
    for a, b in zip(pts, pts[1:]):
        d.line([a, b], fill=LINE, width=3)
    if head:
        (x1, y1), (x2, y2) = pts[-2], pts[-1]
        dx, dy = x2 - x1, y2 - y1
        n = max((dx * dx + dy * dy) ** 0.5, 1)
        ux, uy = dx / n, dy / n
        s = 15
        d.polygon([(x2, y2),
                   (x2 - ux * s - uy * s * 0.45, y2 - uy * s + ux * s * 0.45),
                   (x2 - ux * s + uy * s * 0.45, y2 - uy * s - ux * s * 0.45)],
                  fill=LINE)


def label(d, x, y, text):
    d.text((x, y), text, font=font(24, True), fill=LINE, anchor="mm")


def save(img, name):
    OUT.mkdir(exist_ok=True)
    img.save(OUT / name, "PNG", dpi=(200, 200))
    print("saved", name)


# ---------------------------------------------------------------------------
#  ОПИСАНИЕ БЛОКОВ
# ---------------------------------------------------------------------------
def T(text):
    return {"kind": "T", "text": text}


def P(text, id=None, goto=None):
    return {"kind": "P", "text": text, "id": id, "goto": goto}


def IO(text, id=None, goto=None):
    return {"kind": "IO", "text": text, "id": id, "goto": goto}


def D(text, side=(), to="end", merge=1, yes_side=True, id=None, goto=None):
    """Условие. side - блоки боковой ветви, to - куда она ведёт:
    'end' - к блоку «Конец», 'next' - обратно в колонку через merge блоков,
    'back' - цикл на вход этого же условия, ('back', id) - на вход блока id.
    goto - основной выход условия ведёт не вниз, а к блоку id."""
    return {"kind": "D", "text": text, "side": list(side), "to": to,
            "merge": merge, "id": id, "goto": goto,
            "side_label": "Да" if yes_side else "Нет",
            "main_label": "Нет" if yes_side else "Да"}


def MARK(tag):
    """Метка: следующий за ней блок получает id=tag (для переходов вперёд)."""
    return {"kind": "MARK", "tag": tag}


MW, DW, SW, TW = 480, 560, 440, 260   # ширины: действие, ромб, бок. ветвь, овал
G = 44                                 # вертикальный зазор между блоками
F = 24


def measure(b, width):
    f = font(F)
    if b["kind"] == "T":
        b["lines"], b["h"], b["w"] = [b["text"]], 58, TW
    elif b["kind"] == "D":
        b["lines"] = wrap(b["text"], DW * 0.6, f)
        b["h"], b["w"] = len(b["lines"]) * 31 + 56, DW
    else:
        b["w"] = width
        b["lines"] = wrap(b["text"], width - (80 if b["kind"] == "IO" else 34), f)
        b["h"] = len(b["lines"]) * 31 + 22


def shape(d, b, cx, cy):
    w, h = b["w"], b["h"]
    x0, x1, y0, y1 = cx - w / 2, cx + w / 2, cy - h / 2, cy + h / 2
    if b["kind"] == "T":
        d.rounded_rectangle([x0, y0, x1, y1], radius=h / 2, outline=LINE, width=3, fill="white")
        put_text(d, cx, cy, b["lines"], font(F, True))
        return
    if b["kind"] == "P":
        d.rectangle([x0, y0, x1, y1], outline=LINE, width=3, fill="white")
    elif b["kind"] == "IO":
        o = 28
        pts = [(x0 + o, y0), (x1, y0), (x1 - o, y1), (x0, y1)]
        d.polygon(pts, fill="white")
        d.line(pts + [pts[0]], fill=LINE, width=3)
    else:
        pts = [(cx, y0), (x1, cy), (cx, y1), (x0, cy)]
        d.polygon(pts, fill="white")
        d.line(pts + [pts[0]], fill=LINE, width=3)
    put_text(d, cx, cy, b["lines"], font(F))


def flowchart(name, blocks):
    # метки MARK превращаются в id следующего блока
    clean, pending = [], None
    for b in blocks:
        if b["kind"] == "MARK":
            pending = b["tag"]
            continue
        if pending:   # у блока может быть свой id, поэтому метка - дополнительное имя
            b = dict(b, aliases=b.get("aliases", []) + [pending])
            pending = None
        clean.append(b)
    blocks = clean

    gotos = [b for b in blocks if b.get("goto")]
    empties = [b for b in blocks if b["kind"] == "D" and b["to"] == "next" and not b["side"]]
    mx = DW / 2 + 60 + 30 * len(gotos)
    sx = mx + DW / 2 + 70 + SW / 2
    lr = sx + SW / 2 + 32                      # рейка циклов боковой ветви
    for k, b in enumerate(empties):
        b["rail"] = lr + 26 * (k + 1)          # своя рейка у каждой пустой ветви
    rx = lr + 26 * (len(empties) + 1) + 30     # рейка к блоку «Конец»
    width = int(rx + 40)

    for b in blocks:
        measure(b, MW)
        for s in b.get("side", []):
            measure(s, SW)

    # --- раскладка по вертикали
    y, side_free, need, ids = 30, 0, {}, {}
    for i, b in enumerate(blocks):
        top = max(y, need.get(i, 0))
        if b["kind"] in ("D", "T"):
            top = max(top, side_free)
        b["top"], b["cy"] = top, top + b["h"] / 2
        b["bot"] = top + b["h"]
        for name_ in [b.get("id")] + b.get("aliases", []):
            if name_:
                ids[name_] = b
        if b["kind"] == "D":
            prev_bot = None
            for s in b["side"]:
                s["cy"] = b["cy"] if prev_bot is None else prev_bot + G * 0.7 + s["h"] / 2
                s["top"], s["bot"] = s["cy"] - s["h"] / 2, s["cy"] + s["h"] / 2
                prev_bot = s["bot"]
            side_bot = prev_bot if prev_bot is not None else b["cy"]
            extra = 30 if b["to"] != "next" and b["to"] != "end" else 0
            side_free = max(side_free, side_bot + extra + G)
            if b["to"] == "next":
                t = i + 1 + b["merge"]
                need[t] = max(need.get(t, 0), side_bot + G)
                b["target"] = t
        y = b["bot"] + G + (44 if b.get("goto") else 0)
    height = int(max(b["bot"] for b in blocks) + 40)
    for b in blocks:
        for s in b.get("side", []):
            height = max(height, int(s["bot"] + 60))

    img = Image.new("RGB", (width, height), "white")
    d = ImageDraw.Draw(img)
    end = blocks[-1]

    # --- стрелки основной колонки
    for i, b in enumerate(blocks[:-1]):
        if b["kind"] == "D":
            label(d, mx + 36, b["bot"] + 16, b["main_label"])
        if b.get("goto"):
            continue
        arrow(d, [(mx, b["bot"]), (mx, blocks[i + 1]["top"])])

    # --- переходы из основной колонки (циклы и обходы) по левым рейкам
    for k, b in enumerate(gotos):
        tgt = ids[b["goto"]]
        lx = mx - DW / 2 - 30 - 30 * k
        jy = tgt["top"] - G / 2
        arrow(d, [(mx, b["bot"]), (mx, b["bot"] + 26), (lx, b["bot"] + 26),
                  (lx, jy), (mx, jy)])
        if tgt["top"] > b["bot"]:      # переход вперёд: довести стрелку до блока
            arrow(d, [(mx, jy), (mx, tgt["top"])])

    # --- боковые ветви
    for b in blocks:
        if b["kind"] != "D":
            continue
        side, rv = b["side"], (mx + DW / 2, b["cy"])
        label(d, rv[0] + 34, b["cy"] - 22, b["side_label"])
        last = side[-1] if side else None
        if side:
            arrow(d, [rv, (sx - SW / 2, b["cy"])])
            for s1, s2 in zip(side, side[1:]):
                arrow(d, [(sx, s1["bot"]), (sx, s2["top"])])
        to = b["to"]
        if to == "end":
            start = (sx + SW / 2, last["cy"]) if side else rv
            arrow(d, [start, (rx, start[1]), (rx, end["cy"]),
                      (mx + end["w"] / 2, end["cy"])])
        elif to == "back" or isinstance(to, tuple):
            tgt = b if to == "back" else ids[to[1]]
            # возврат к другому блоку входит ниже точки слияния обходных линий
            jy = tgt["top"] - (G / 2 if to == "back" else G / 4)
            arrow(d, [(sx, last["bot"]), (sx, last["bot"] + 30), (lr, last["bot"] + 30),
                      (lr, jy), (mx, jy)])
        else:
            tgt = blocks[b["target"]]
            jy = tgt["top"] - G / 2
            if side:
                arrow(d, [(sx, last["bot"]), (sx, jy), (mx, jy)])
            else:
                arrow(d, [rv, (b["rail"], rv[1]), (b["rail"], jy), (mx, jy)])
            arrow(d, [(mx, jy), (mx, tgt["top"])])
        for s in side:
            shape(d, s, sx, s["cy"])

    for b in blocks:
        shape(d, b, mx, b["cy"])
    save(img, name)


# ---------------------------------------------------------------------------
#  РИСУНОК 1. СТРУКТУРА ДВУСВЯЗНОГО СПИСКА (линейного и кольцевого)
# ---------------------------------------------------------------------------
def node_box(d, x, y, key, data):
    """Узел: | prev | key, data | next |. Возвращает (left, right, top, bottom)."""
    w1, w2, h = 70, 130, 70
    d.rectangle([x, y, x + w1 * 2 + w2, y + h], outline=LINE, width=3)
    d.line([x + w1, y, x + w1, y + h], fill=LINE, width=3)
    d.line([x + w1 + w2, y, x + w1 + w2, y + h], fill=LINE, width=3)
    put_text(d, x + w1 / 2, y + h / 2, ["prev"], font(20))
    put_text(d, x + w1 + w2 / 2, y + h / 2, [f"key {key}", f"data {data}"], font(20), 26)
    put_text(d, x + w1 * 1.5 + w2, y + h / 2, ["next"], font(20))
    return x, x + w1 * 2 + w2, y, y + h


def link_row(d, boxes):
    for (l0, r0, t0, b0), (l1, r1, t1, b1) in zip(boxes, boxes[1:]):
        arrow(d, [(r0 - 35, t0 + 22), (l1, t1 + 22)])   # next
        arrow(d, [(l1 + 35, b1 - 22), (r0, b0 - 22)])   # prev


def fig_structure():
    img = Image.new("RGB", (1500, 860), "white")
    d = ImageDraw.Draw(img)
    xs = [200, 620, 1040]

    d.text((40, 30), "а) Линейный двусвязный список", font=font(26, True), fill=LINE)
    y = 170
    boxes = [node_box(d, x, y, k, v) for x, k, v in zip(xs, (1, 2, 3), (10, 20, 30))]
    link_row(d, boxes)
    put_text(d, 100, y + 160, ["nullptr"], font(22))
    arrow(d, [(boxes[0][0] + 35, y + 70), (boxes[0][0] + 35, y + 110), (100, y + 110), (100, y + 140)])
    put_text(d, 1420, y + 160, ["nullptr"], font(22))
    arrow(d, [(boxes[2][1] - 35, y + 70), (boxes[2][1] - 35, y + 110), (1420, y + 110), (1420, y + 140)])
    for (x0, x1, t, _), name in ((boxes[0], "beg"), (boxes[2], "end")):
        cx = (x0 + x1) / 2
        put_text(d, cx, t - 60, [name], font(24, True))
        arrow(d, [(cx, t - 42), (cx, t)])

    d.text((40, 450), "б) Кольцевой двусвязный список: end->next = beg, beg->prev = end",
           font=font(26, True), fill=LINE)
    y = 620
    boxes = [node_box(d, x, y, k, v) for x, k, v in zip(xs, (1, 2, 3), (10, 20, 30))]
    link_row(d, boxes)
    first, last = boxes[0], boxes[2]
    arrow(d, [(last[1] - 35, y + 22), (last[1] + 40, y + 22), (last[1] + 40, y - 40),
              (first[0] - 40, y - 40), (first[0] - 40, y + 22), (first[0], y + 22)])
    arrow(d, [(first[0] + 35, y + 70), (first[0] + 35, y + 130), (last[1] + 60, y + 130),
              (last[1] + 60, y + 48), (last[1], y + 48)])
    put_text(d, 830, y - 62, ["end->next"], font(20))
    put_text(d, 830, y + 155, ["beg->prev"], font(20))
    put_text(d, (first[0] + first[1]) / 2, y - 100, ["beg"], font(24, True))
    arrow(d, [((first[0] + first[1]) / 2, y - 82), ((first[0] + first[1]) / 2, y - 44)])
    save(img, "fig01_structure.png")


# ---------------------------------------------------------------------------
#  РИСУНОК 2. ДЕКОМПОЗИЦИЯ
# ---------------------------------------------------------------------------
def fig_decomposition():
    six = ["по позиции", "по значению", "перед (по позиции)", "перед (по значению)",
           "после (по позиции)", "после (по значению)"]
    branches = [
        ("Создание\nсписка", ["initList:\nbeg = end = nullptr"]),
        ("Просмотр\nсписка", ["слева направо", "справа налево"]),
        ("Добавление\nэлемента", ["в начало", "в конец", "перед (по позиции)",
                                  "перед (по значению)", "после (по позиции)",
                                  "после (по значению)"]),
        ("Поиск\nэлемента", six),
        ("Удаление\nэлемента", six),
        ("Очистка\nсписка", ["clearList:\ndelete всех узлов"]),
    ]
    bw, gap = 300, 40
    width = len(branches) * (bw + gap) + gap
    img = Image.new("RGB", (width, 960), "white")
    d = ImageDraw.Draw(img)
    cx = width / 2
    d.rectangle([cx - 270, 30, cx + 270, 130], outline=LINE, width=3)
    put_text(d, cx, 80, ["Главное меню", "(Lab6_DoublyList.cpp)"], font(26, True), 34)
    centers = [gap + bw / 2 + i * (bw + gap) for i in range(len(branches))]
    d.line([(cx, 130), (cx, 180)], fill=LINE, width=3)
    d.line([(centers[0], 180), (centers[-1], 180)], fill=LINE, width=3)
    for c, (title, subs) in zip(centers, branches):
        arrow(d, [(c, 180), (c, 230)])
        d.rectangle([c - bw / 2, 230, c + bw / 2, 330], outline=LINE, width=3)
        put_text(d, c, 280, title.split("\n"), font(26, True), 32)
        rail, y = c - bw / 2 + 25, 380
        for s in subs:
            lines = s.split("\n")
            h = 34 * len(lines) + 30
            d.rectangle([rail + 30, y, c + bw / 2, y + h], outline=LINE, width=3)
            put_text(d, (rail + 30 + c + bw / 2) / 2, y + h / 2, lines, font(21), 28)
            d.line([(rail, y + h / 2), (rail + 30, y + h / 2)], fill=LINE, width=3)
            last_mid = y + h / 2
            y += h + 25
        d.line([(rail, 330), (rail, last_mid)], fill=LINE, width=3)
    save(img, "fig02_decomposition.png")


# ---------------------------------------------------------------------------
#  БЛОК-СХЕМЫ
# ---------------------------------------------------------------------------
def flowcharts():
    flowchart("fig03_insert_after.png", [
        T("Начало"),
        IO("Вход: current, key, data"),
        P("pv = new Node\npv->key = key, pv->data = data"),
        D("current == nullptr?", [P("pv->next = beg")], to="next", merge=1),
        P("pv->next = current->next"),
        P("pv->prev = current"),
        D("current == nullptr?", [P("beg = pv")], to="next", merge=1),
        P("current->next = pv"),
        D("pv->next == nullptr?", [P("end = pv")], to="next", merge=1),
        P("pv->next->prev = pv"),
        P("size = size + 1\nключ заносится в историю"),
        T("Конец"),
    ])
    flowchart("fig04_insert_before.png", [
        T("Начало"),
        IO("Вход: current, key, data"),
        D("current == nullptr?", [P("insertAfter(end, key, data)\n(добавление в конец)")],
          to="next", merge=1),
        P("insertAfter(current->prev, key, data)"),
        T("Конец"),
    ])
    flowchart("fig05_node_at.png", [
        T("Начало"),
        IO("Ввод position"),
        D("0 ≤ position < size?", [IO("Вывод: позиции нет")], yes_side=False),
        D("position < size / 2?",
          [P("pv = end"), P("(size - 1 - position) раз:\npv = pv->prev")],
          yes_side=False, to="next", merge=2),
        P("pv = beg"),
        P("position раз: pv = pv->next"),
        IO("Вывод pv: позиция, key, data,\nадреса pv, prev, next"),
        T("Конец"),
    ])
    flowchart("fig06_search_value.png", [
        T("Начало"),
        IO("Ввод значения x"),
        D("beg == nullptr?", [IO("Вывод: список пуст")]),
        P("pv = beg, found = 0"),
        D("pv != nullptr?",
          [P("если pv->data == x:\nfound = found + 1,\nвывести pv"),
           P("pv = pv->next")], to="back"),
        D("found == 0?", [IO("Вывод: элемент не найден")]),
        D("found == 1?", [P("current = единственное совпадение")], to="next", merge=1),
        IO("Ввод ключа среди совпадений,\ncurrent = элемент с этим ключом"),
        IO("Результат: current"),
        T("Конец"),
    ])
    flowchart("fig07_op_insert.png", [
        T("Начало"),
        D("Список пуст?", [IO("Вывод: список пуст")]),
        D("По значению?", [P("current = поиск по значению (рис. 6)")], to="next", merge=1),
        P("Ввод позиции,\ncurrent = nodeAt(позиция) (рис. 5)"),
        D("current найден?", [IO("Вывод: ошибка")], yes_side=False),
        IO("Ввод нового key (уникального) и data"),
        D("Добавить после?", [P("pv = insertAfter(current) (рис. 3)")], to="next", merge=1),
        P("pv = insertBefore(current) (рис. 4)"),
        IO("Вывод нового узла и списка"),
        T("Конец"),
    ])
    flowchart("fig08_op_find.png", [
        T("Начало"),
        D("Список пуст?", [IO("Вывод: список пуст")]),
        P("current = указанный элемент (по позиции; по значению - каждое совпадение)"),
        D("Искать перед?", [P("pv = current->prev")], to="next", merge=1, id="sel"),
        P("pv = current->next"),
        D("pv == nullptr?", [IO("Вывод: перед beg / после end элементов нет")],
          to="next", merge=1),
        IO("Вывод pv: позиция, key, data, адреса"),
        D("Есть ещё совпадения?", [], yes_side=False),
        P("current = следующее совпадение", goto="sel"),
        T("Конец"),
    ])
    flowchart("fig09_remove_node.png", [
        T("Начало"),
        IO("Вход: удаляемый узел pv"),
        D("pv == beg?", [P("beg = pv->next")], to="next", merge=1),
        P("pv->prev->next = pv->next"),
        D("pv == end?", [P("end = pv->prev")], to="next", merge=1),
        P("pv->next->prev = pv->prev"),
        P("delete pv\nsize = size - 1"),
        T("Конец"),
    ])
    flowchart("fig10_op_delete.png", [
        T("Начало"),
        D("Список пуст?", [IO("Вывод: список пуст")]),
        P("current = указанный элемент (по позиции или по значению)"),
        D("current найден?", [IO("Вывод: не найден")], yes_side=False),
        P("pv = current (удалить сам элемент),\ncurrent->prev (перед) или\ncurrent->next (после)"),
        D("pv == nullptr?", [IO("Вывод: перед beg / после end удалять нечего")]),
        IO("Вывод pv и его адреса"),
        P("removeNode(pv) (рис. 9)"),
        IO("Вывод списка"),
        T("Конец"),
    ])
    flowchart("fig11_print_forward.png", [
        T("Начало"),
        D("beg == nullptr?", [IO("Вывод: список пуст")]),
        P("pv = beg"),
        D("pv != nullptr?", [IO("Вывод pv: key, data,\nадреса pv, prev, next"),
                             P("pv = pv->next")], to="back"),
        T("Конец"),
    ])
    flowchart("fig12_print_backward.png", [
        T("Начало"),
        D("end == nullptr?", [IO("Вывод: список пуст")]),
        P("pv = end"),
        D("pv != nullptr?", [IO("Вывод pv: key, data,\nадреса pv, prev, next"),
                             P("pv = pv->prev")], to="back"),
        T("Конец"),
    ])
    flowchart("fig13_clear.png", [
        T("Начало"),
        P("pv = beg"),
        D("pv != nullptr?", [P("next = pv->next\ndelete pv\npv = next")], to="back"),
        P("beg = end = nullptr\nsize = 0"),
        T("Конец"),
    ])
    # --- самостоятельная работа
    flowchart("fig14_sr1_swap.png", [
        T("Начало"),
        IO("Вход: узел a"),
        D("a или a->next отсутствует?", [IO("Вывод: обмен невозможен")]),
        P("b = a->next\np = a->prev\nn = b->next"),
        D("p != nullptr?", [P("beg = b")], yes_side=False, to="next", merge=1),
        P("p->next = b"),
        D("n != nullptr?", [P("end = a")], yes_side=False, to="next", merge=1),
        P("n->prev = a"),
        P("b->prev = p, b->next = a\na->prev = b, a->next = n"),
        T("Конец"),
    ])
    flowchart("fig15_sr2_bubble.png", [
        T("Начало"),
        P("pass = 0"),
        D("pass < size - 1?", [], yes_side=False, id="outer"),
        P("swapped = false\npv = beg, i = 0"),
        D("i < size - 1 - pass?", [], yes_side=False, to="next", merge=3, id="inner"),
        D("pv->next->data < pv->data?",
          [P("swapWithNext(pv) (рис. 14)\nswapped = true")], to="next", merge=1),
        P("pv = pv->next"),
        P("i = i + 1", goto="inner"),
        D("swapped?", [], yes_side=False),
        P("pass = pass + 1", goto="outer"),
        T("Конец"),
    ])
    flowchart("fig16_sr3_insert.png", [
        T("Начало"),
        IO("Ввод key, data; в начало или в конец"),
        P("pv = new Node"),
        D("beg == nullptr?",
          [P("end = beg->prev\npv->next = beg, pv->prev = end\nend->next = pv, beg->prev = pv"),
           P("если вставка в начало: beg = pv")], yes_side=False, to="next", merge=1),
        P("pv->next = pv\npv->prev = pv\nbeg = pv"),
        P("size = size + 1"),
        T("Конец"),
    ])
    flowchart("fig17_sr3_remove.png", [
        T("Начало"),
        IO("Ввод key; pv = узел с этим key"),
        D("pv найден?", [IO("Вывод: не найден")], yes_side=False),
        D("size == 1?", [P("beg = nullptr")], to="next", merge=2),
        P("pv->prev->next = pv->next\npv->next->prev = pv->prev"),
        P("если pv == beg: beg = pv->next"),
        P("delete pv\nsize = size - 1"),
        P("Обход: pv = beg, ровно size шагов по next, вывод каждого узла"),
        T("Конец"),
    ])
    flowchart("fig18_sr4_concat.png", [
        T("Начало"),
        D("B пуст?", []),
        D("A пуст?", [P("A = B")], to="next", merge=1),
        P("A.end->next = B.beg\nB.beg->prev = A.end\nA.end = B.end\nA.size += B.size"),
        P("B.beg = B.end = nullptr\nB.size = 0"),
        T("Конец"),
    ])
    flowchart("fig19_sr4_merge.png", [
        T("Начало"),
        P("x = A.beg, y = B.beg\nR.beg = R.end = nullptr"),
        D("x != nullptr или y != nullptr?",
          [P("R.size = A.size + B.size\nA = R, B обнулить")], yes_side=False, id="loop"),
        D("y == nullptr или x->data ≤ y->data?", [P("pv = y\ny = y->next")],
          yes_side=False, to="next", merge=1),
        P("pv = x\nx = x->next"),
        P("pv->prev = R.end\npv->next = nullptr"),
        D("R.end != nullptr?", [P("R.beg = pv")], yes_side=False, to="next", merge=1),
        P("R.end->next = pv"),
        P("R.end = pv", goto="loop"),
        T("Конец"),
    ])


# ---------------------------------------------------------------------------
#  КОРОТКИЙ ОТЧЁТ: объединённые схемы и картинки к самостоятельной работе
# ---------------------------------------------------------------------------
def short_flowcharts():
    flowchart("s_insert.png", [
        T("Начало"),
        IO("Ввод: по позиции или по значению, перед или после, новые key и data"),
        D("beg == nullptr?", [IO("Вывод: список пуст")]),
        D("По значению?", [P("current = элемент с data == x (при нескольких - выбор по key)")],
          to="next", merge=1),
        P("current = элемент на позиции (идём с ближнего конца)"),
        D("current найден?", [IO("Вывод: не найден")], yes_side=False),
        D("Вставка перед?", [P("current = current->prev (перед = после левого соседа)")],
          to="next", merge=1),
        P("pv = new Node\npv->key = key, pv->data = data"),
        P("pv->next = current ? current->next : beg\npv->prev = current"),
        D("current == nullptr?", [P("beg = pv")], to="next", merge=1),
        P("current->next = pv"),
        D("pv->next == nullptr?", [P("end = pv")], to="next", merge=1),
        P("pv->next->prev = pv"),
        P("size = size + 1"),
        T("Конец"),
    ])
    flowchart("s_find.png", [
        T("Начало"),
        IO("Ввод: по позиции или по значению; сам элемент, перед или после"),
        D("beg == nullptr?", [IO("Вывод: список пуст")]),
        P("current = элемент на позиции или очередное совпадение data == x", id="cur"),
        D("current найден?", [IO("Вывод: не найден")], yes_side=False),
        P("pv = current, current->prev (перед) или current->next (после)"),
        D("pv == nullptr?", [IO("Вывод: перед beg / после end элементов нет")],
          to="next", merge=1),
        IO("Вывод pv: позиция, key, data, адреса pv, prev, next"),
        D("Поиск по значению и есть ещё совпадения?", [], yes_side=False),
        P("переход к следующему совпадению", goto="cur"),
        T("Конец"),
    ])
    flowchart("s_delete.png", [
        T("Начало"),
        IO("Ввод: по позиции или по значению; сам элемент, перед или после"),
        D("beg == nullptr?", [IO("Вывод: список пуст")]),
        P("current = элемент на позиции или с data == x (при нескольких - выбор по key)"),
        D("current найден?", [IO("Вывод: не найден")], yes_side=False),
        P("pv = current, current->prev (перед) или current->next (после)"),
        D("pv == nullptr?", [IO("Вывод: перед beg / после end удалять нечего")]),
        D("pv == beg?", [P("beg = pv->next")], to="next", merge=1),
        P("pv->prev->next = pv->next"),
        D("pv == end?", [P("end = pv->prev")], to="next", merge=1),
        P("pv->next->prev = pv->prev"),
        P("delete pv\nsize = size - 1"),
        T("Конец"),
    ])
    flowchart("s_print.png", [
        T("Начало"),
        IO("Ввод направления просмотра"),
        D("beg == nullptr?", [IO("Вывод: список пуст")]),
        P("pv = beg (слева направо) или pv = end (справа налево)"),
        D("pv != nullptr?", [IO("Вывод pv: key, data, адреса"),
                             P("pv = pv->next (слева направо) или pv->prev (справа налево)")],
          to="back"),
        T("Конец"),
    ])


def chain(d, y, names, x0=60, step=250, w=130, h=60, bold=()):
    """Ряд узлов с двойными связями. Возвращает центры узлов."""
    centers = []
    for i, n in enumerate(names):
        x = x0 + i * step
        d.rectangle([x, y, x + w, y + h], outline=LINE, width=5 if n in bold else 3)
        put_text(d, x + w / 2, y + h / 2, [n], font(24, n in bold))
        centers.append(x + w / 2)
    for i in range(len(names) - 1):
        x = x0 + i * step
        arrow(d, [(x + w, y + 18), (x + step, y + 18)])
        arrow(d, [(x + step, y + h - 18), (x + w, y + h - 18)])
    return centers


def fig_swap_graphic():
    img = Image.new("RGB", (1100, 420), "white")
    d = ImageDraw.Draw(img)
    d.text((30, 20), "До обмена:", font=font(24, True), fill=LINE)
    chain(d, 70, ["p", "a", "b", "n"], x0=140, bold=("a", "b"))
    d.text((30, 200), "После swapWithNext(a):", font=font(24, True), fill=LINE)
    chain(d, 250, ["p", "b", "a", "n"], x0=140, bold=("a", "b"))
    put_text(d, 550, 370, ["Меняются 6 указателей: p->next = b, n->prev = a, b->prev = p,",
                           "b->next = a, a->prev = b, a->next = n. Адреса узлов не меняются."],
             font(21), 30)
    save(img, "s_swap.png")


def fig_concat_graphic():
    img = Image.new("RGB", (1350, 430), "white")
    d = ImageDraw.Draw(img)
    d.text((30, 20), "До: списки A и B", font=font(24, True), fill=LINE)
    chain(d, 70, ["a1", "a2"], x0=60)
    chain(d, 70, ["b1", "b2"], x0=760)
    put_text(d, 385, 160, ["A.end"], font(20))
    put_text(d, 825, 160, ["B.beg"], font(20))
    d.text((30, 210), "После A = A + B (B обнулён)", font=font(24, True), fill=LINE)
    chain(d, 260, ["a1", "a2", "b1", "b2"], x0=60, bold=("a2", "b1"))
    put_text(d, 560, 360, ["A.end->next = B.beg,  B.beg->prev = A.end,  A.end = B.end,",
                           "A.size += B.size,  B.beg = B.end = nullptr"], font(21), 30)
    save(img, "s_concat.png")


if __name__ == "__main__":
    fig_structure()
    fig_decomposition()
    flowcharts()
    short_flowcharts()
    fig_swap_graphic()
    fig_concat_graphic()
