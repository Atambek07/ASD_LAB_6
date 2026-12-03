#!/usr/bin/env python3
"""Пошаговые картинки: как меняются указатели prev/next при операциях.
Каждая картинка - строки «До», «Шаг 1», ..., «После». Изменённая на шаге
связь рисуется красным. Запуск: .venv/bin/python step_pictures.py
(PNG в tools/fig/steps/)
"""

from PIL import Image, ImageDraw
from make_diagrams import font, put_text, OUT

RED = (200, 0, 0)
BLACK = (0, 0, 0)
BW, BH = 116, 56          # узел
SLOT, X0 = 200, 470       # шаг по горизонтали, левый край узлов
CAP_W = 440               # ширина колонки подписей


def _arrow(d, pts, color, width):
    for a, b in zip(pts, pts[1:]):
        d.line([a, b], fill=color, width=width)
    (x1, y1), (x2, y2) = pts[-2], pts[-1]
    dx, dy = x2 - x1, y2 - y1
    n = max((dx * dx + dy * dy) ** 0.5, 1)
    ux, uy = dx / n, dy / n
    s = 14
    d.polygon([(x2, y2), (x2 - ux * s - uy * s * 0.45, y2 - uy * s + ux * s * 0.45),
               (x2 - ux * s + uy * s * 0.45, y2 - uy * s - ux * s * 0.45)], fill=color)


def draw_row(d, top, caption, pos, links, ptrs, hl):
    """pos: имя -> (слот, уровень 0/1); links: (имя, 'next'/'prev') -> имя/None;
    ptrs: подпись -> имя (beg, end, current ...); hl: изменённые ключи."""
    lines, cur = [], ""
    for w in caption.split(" "):
        cand = (cur + " " + w).strip()
        if cur and d.textlength(cand, font=font(21)) > CAP_W - 20:
            lines.append(cur)
            cur = w
        else:
            cur = cand
    lines.append(cur)
    for k, line in enumerate(lines):
        d.text((20, top + 30 + k * 27), line, font=font(21, k == 0), fill=BLACK)

    def box(name):
        slot, lvl = pos[name]
        return X0 + slot * SLOT, top + 95 + lvl * 120

    for name in pos:
        x, y = box(name)
        d.rectangle([x, y, x + BW, y + BH], outline=BLACK, width=3, fill="white")
        put_text(d, x + BW / 2, y + BH / 2, [name], font(24, True))

    # метки указателей (beg, end, current ...) над узлами
    stack = {}
    for label, target in ptrs.items():
        if target is None or target not in pos:
            continue
        x, y = box(target)
        k = stack.get(target, 0)
        stack[target] = k + 1
        color = RED if (label, "ptr") in hl else BLACK
        below = pos[target][1] == 1
        ty = y + BH + 22 + k * 26 if below else y - 62 - k * 24
        d.text((x + BW / 2, ty), label, font=font(20, True), fill=color, anchor="mm")
        if k == 0:
            _arrow(d, [(x + BW / 2, ty - 12), (x + BW / 2, y + BH)] if below
                   else [(x + BW / 2, ty + 12), (x + BW / 2, y)], color, 2)

    for (src, kind), dst in links.items():
        if kind not in ("next", "prev") or src not in pos:
            continue
        hot = (src, kind) in hl
        color, width = (RED, 4) if hot else (BLACK, 2)
        sx, sy = box(src)
        off = 16 if kind == "next" else BH - 16
        if dst is None or dst not in pos:
            if not hot:
                continue
            # пустой указатель - короткая стрелка вниз с подписью
            nx = sx + BW - 24 if kind == "next" else sx + 24
            _arrow(d, [(nx, sy + BH), (nx, sy + BH + 34)], color, width)
            d.text((nx, sy + BH + 48), f"{kind}=nullptr", font=font(16), fill=color, anchor="mm")
            continue
        tx, ty = box(dst)
        if dst == src:                                   # узел ссылается сам на себя
            if kind == "next":
                pts = [(sx + BW - 20, sy), (sx + BW - 20, sy - 28), (sx + 20, sy - 28), (sx + 20, sy)]
            else:
                pts = [(sx + 20, sy + BH), (sx + 20, sy + BH + 28), (sx + BW - 20, sy + BH + 28),
                       (sx + BW - 20, sy + BH)]
            _arrow(d, pts, color, width)
            continue
        same_row = pos[src][1] == pos[dst][1]
        gap = abs(pos[src][0] - pos[dst][0])
        lo, hi = sorted((pos[src][0], pos[dst][0]))
        blocked = same_row and any(v[1] == pos[src][1] and lo < v[0] < hi for v in pos.values())
        shift = 8 * gap + 7 * (pos[src][0] % 3)   # разная высота дуг, чтобы не сливались
        if kind == "next":
            if same_row and (tx < sx or blocked):        # назад или через узел - поверху
                lift = sy - 18 - shift
                a, b = (sx + BW - 22, sy), (tx + 22, ty)
                _arrow(d, [a, (a[0], lift), (b[0], lift), b], color, width)
            else:
                _arrow(d, [(sx + BW, sy + off), (tx, ty + off)], color, width)
        else:
            if same_row and (tx > sx or blocked):        # вперёд или через узел - понизу
                drop = sy + BH + 18 + shift
                a, b = (sx + 22, sy + BH), (tx + BW - 22, ty + BH)
                _arrow(d, [a, (a[0], drop), (b[0], drop), b], color, width)
            else:
                _arrow(d, [(sx, sy + off), (tx + BW, ty + off)], color, width)


def picture(name, pos0, links0, ptrs0, steps, pos_final=None, slots=4):
    """steps: [(подпись, {ключ: новое значение}, [доп. подсветка])]."""
    links, ptrs = dict(links0), dict(ptrs0)
    rows = [("До", pos0, dict(links), dict(ptrs), set())]
    for k, step in enumerate(steps, 1):
        caption, changes = step[0], step[1]
        extra = set(step[2]) if len(step) > 2 else set()
        for key, val in changes.items():
            if key[1] == "ptr":
                ptrs[key[0]] = val
            else:
                links[key] = val
        rows.append((f"Шаг {k}. {caption}", pos0, dict(links), dict(ptrs),
                     set(changes) | extra))
    if pos_final is not None:
        rows.append(("После", pos_final, dict(links), dict(ptrs), set()))
    has_lvl1 = any(v[1] == 1 for v in pos0.values())
    row_h = 325 if has_lvl1 else 235
    width = X0 + slots * SLOT + 60
    img = Image.new("RGB", (width, row_h * len(rows) + 20), "white")
    d = ImageDraw.Draw(img)
    for k, (cap, pos, lk, pt, hl) in enumerate(rows):
        top = 10 + k * row_h
        if k:
            d.line([(10, top), (width - 10, top)], fill=(190, 190, 190), width=1)
        draw_row(d, top, cap, pos, lk, pt, hl)
    (OUT / "steps").mkdir(parents=True, exist_ok=True)
    img.save(OUT / "steps" / name, "PNG", dpi=(200, 200))
    print("saved", name)


def chain_links(names, ring=False):
    lk = {}
    for a, b in zip(names, names[1:]):
        lk[(a, "next")] = b
        lk[(b, "prev")] = a
    if names:
        lk[(names[0], "prev")] = names[-1] if ring else None
        lk[(names[-1], "next")] = names[0] if ring else None
    return lk


# имя файла -> (заголовок, пояснение)
PICTURES = {}


def all_pictures():
    lk = chain_links(["A", "B"])
    picture("g01_insert_after_mid.png", {"A": (0, 0), "B": (2, 0), "pv": (1, 1)}, lk,
            {"current": "A"}, [
                ("pv->next = current->next  (pv смотрит вперёд на B)", {("pv", "next"): "B"}),
                ("pv->prev = current  (pv смотрит назад на A)", {("pv", "prev"): "A"}),
                ("current->next = pv  (A смотрит вперёд на pv)", {("A", "next"): "pv"}),
                ("pv->next->prev = pv  (B смотрит назад на pv)", {("B", "prev"): "pv"}),
            ], {"A": (0, 0), "pv": (1, 0), "B": (2, 0)}, slots=3)
    PICTURES["g01_insert_after_mid.png"] = (
        "Вставка нового узла pv после current (в середине списка)",
        "Сначала настраиваются оба указателя нового узла (шаги 1–2), затем соседи "
        "переключаются на него (шаги 3–4). Если поменять порядок и сначала выполнить "
        "шаг 3, адрес B будет потерян.")

    lk = chain_links(["A", "B"])
    picture("g02_insert_after_last.png", {"A": (0, 0), "B": (1, 0), "pv": (2, 1)}, lk,
            {"current": "B", "end": "B"}, [
                ("pv->next = current->next  (у последнего next = nullptr)", {("pv", "next"): None}),
                ("pv->prev = current", {("pv", "prev"): "B"}),
                ("current->next = pv", {("B", "next"): "pv"}),
                ("pv->next == nullptr, поэтому end = pv", {("end", "ptr"): "pv"}),
            ], {"A": (0, 0), "B": (1, 0), "pv": (2, 0)}, slots=3)
    PICTURES["g02_insert_after_last.png"] = (
        "Вставка после последнего элемента (current = end)",
        "Правого соседа нет, поэтому вместо «pv->next->prev = pv» меняется указатель end.")

    lk = chain_links(["A", "B"])
    picture("g03_insert_before_mid.png", {"A": (0, 0), "B": (2, 0), "pv": (1, 1)}, lk,
            {"current": "B"}, [
                ("pv->next = current", {("pv", "next"): "B"}),
                ("pv->prev = current->prev  (это A)", {("pv", "prev"): "A"}),
                ("current->prev->next = pv  (A смотрит вперёд на pv)", {("A", "next"): "pv"}),
                ("current->prev = pv  (B смотрит назад на pv)", {("B", "prev"): "pv"}),
            ], {"A": (0, 0), "pv": (1, 0), "B": (2, 0)}, slots=3)
    PICTURES["g03_insert_before_mid.png"] = (
        "Вставка нового узла pv перед current (в середине списка)",
        "Левый сосед current известен сразу (current->prev), поэтому искать "
        "предыдущий элемент не нужно. Шаг 3 выполняется раньше шага 4, пока "
        "current->prev ещё указывает на A.")

    lk = chain_links(["A", "B"])
    picture("g04_insert_before_first.png", {"pv": (0, 1), "A": (1, 0), "B": (2, 0)}, lk,
            {"current": "A", "beg": "A"}, [
                ("pv->next = current", {("pv", "next"): "A"}),
                ("pv->prev = current->prev  (у первого prev = nullptr)", {("pv", "prev"): None}),
                ("current->prev == nullptr, поэтому beg = pv", {("beg", "ptr"): "pv"}),
                ("current->prev = pv", {("A", "prev"): "pv"}),
            ], {"pv": (0, 0), "A": (1, 0), "B": (2, 0)}, slots=3)
    PICTURES["g04_insert_before_first.png"] = (
        "Вставка перед первым элементом (current = beg)",
        "Левого соседа нет, поэтому вместо «current->prev->next = pv» новым первым "
        "элементом становится pv: beg = pv.")

    lk = chain_links(["A", "B"])
    picture("g05_add_begin.png", {"pv": (0, 1), "A": (1, 0), "B": (2, 0)}, lk,
            {"beg": "A", "end": "B"}, [
                ("pv->prev = nullptr", {("pv", "prev"): None}),
                ("pv->next = beg", {("pv", "next"): "A"}),
                ("beg->prev = pv  (список не пуст)", {("A", "prev"): "pv"}),
                ("beg = pv", {("beg", "ptr"): "pv"}),
            ], {"pv": (0, 0), "A": (1, 0), "B": (2, 0)}, slots=3)
    PICTURES["g05_add_begin.png"] = (
        "Добавление в начало непустого списка",
        "Новый узел ставится перед beg; старый первый элемент получает prev = pv.")

    picture("g06_add_empty.png", {"pv": (0, 0)}, {}, {}, [
        ("pv->prev = nullptr, pv->next = beg (= nullptr)",
         {("pv", "prev"): None, ("pv", "next"): None}),
        ("beg == nullptr, поэтому end = pv", {("end", "ptr"): "pv"}),
        ("beg = pv", {("beg", "ptr"): "pv"}),
    ], None, slots=2)
    PICTURES["g06_add_empty.png"] = (
        "Добавление в пустой список (beg = end = nullptr)",
        "Единственный элемент одновременно первый и последний: на него указывают и "
        "beg, и end, а оба его указателя пустые.")

    lk = chain_links(["A", "B"])
    picture("g07_add_end.png", {"A": (0, 0), "B": (1, 0), "pv": (2, 1)}, lk,
            {"beg": "A", "end": "B"}, [
                ("pv->next = nullptr", {("pv", "next"): None}),
                ("pv->prev = end", {("pv", "prev"): "B"}),
                ("end->next = pv  (список не пуст)", {("B", "next"): "pv"}),
                ("end = pv", {("end", "ptr"): "pv"}),
            ], {"A": (0, 0), "B": (1, 0), "pv": (2, 0)}, slots=3)
    PICTURES["g07_add_end.png"] = (
        "Добавление в конец списка",
        "Благодаря указателю end проходить по списку не нужно: операция выполняется за O(1).")

    lk = chain_links(["A", "pv", "B"])
    picture("g08_delete_mid.png", {"A": (0, 0), "pv": (1, 0), "B": (2, 0)}, lk, {}, [
        ("pv->prev->next = pv->next  (A смотрит вперёд на B)", {("A", "next"): "B"}),
        ("pv->next->prev = pv->prev  (B смотрит назад на A)", {("B", "prev"): "A"}),
        ("delete pv, size = size - 1", {}),
    ], {"A": (0, 0), "B": (2, 0)}, slots=3)
    PICTURES["g08_delete_mid.png"] = (
        "Удаление узла pv из середины списка",
        "Соседи связываются друг с другом «в обход» pv, после чего память pv "
        "освобождается. Адрес pv выводится до delete.")

    lk = chain_links(["pv", "A", "B"])
    picture("g09_delete_first.png", {"pv": (0, 0), "A": (1, 0), "B": (2, 0)}, lk,
            {"beg": "pv"}, [
                ("pv == beg, поэтому beg = pv->next", {("beg", "ptr"): "A"}),
                ("pv->next->prev = pv->prev  (= nullptr)", {("A", "prev"): None}),
                ("delete pv", {}),
            ], {"A": (1, 0), "B": (2, 0)}, slots=3)
    PICTURES["g09_delete_first.png"] = (
        "Удаление первого элемента (pv = beg)",
        "Левого соседа нет, поэтому вместо «pv->prev->next = pv->next» меняется beg.")

    lk = chain_links(["A", "B", "pv"])
    picture("g10_delete_last.png", {"A": (0, 0), "B": (1, 0), "pv": (2, 0)}, lk,
            {"end": "pv"}, [
                ("pv->prev->next = pv->next  (= nullptr)", {("B", "next"): None}),
                ("pv == end, поэтому end = pv->prev", {("end", "ptr"): "B"}),
                ("delete pv", {}),
            ], {"A": (0, 0), "B": (1, 0)}, slots=3)
    PICTURES["g10_delete_last.png"] = (
        "Удаление последнего элемента (pv = end)",
        "Правого соседа нет, поэтому вместо «pv->next->prev = pv->prev» меняется end.")

    picture("g11_delete_only.png", {"pv": (0, 0)}, chain_links(["pv"]),
            {"beg": "pv", "end": "pv"}, [
                ("pv == beg, поэтому beg = pv->next = nullptr", {("beg", "ptr"): None}),
                ("pv == end, поэтому end = pv->prev = nullptr", {("end", "ptr"): None}),
                ("delete pv: список пуст", {}),
            ], None, slots=2)
    PICTURES["g11_delete_only.png"] = (
        "Удаление единственного элемента",
        "Выполняются обе замены — и beg, и end становятся nullptr, список пуст.")

    names = ["0", "1", "2", "3", "4", "5"]
    picture("g12_find_position.png", {n: (i, 0) for i, n in enumerate(names)},
            chain_links(names), {"beg": "0", "end": "5"}, [
                ("position = 1 < size / 2 = 3: идём от beg по next, 1 шаг",
                 {}, [("0", "next")]),
                ("position = 4 ≥ size / 2: идём от end по prev, 1 шаг",
                 {}, [("5", "prev")]),
            ], None, slots=6)
    PICTURES["g12_find_position.png"] = (
        "Поиск элемента по позиции с ближнего конца (size = 6, в узлах — номера позиций)",
        "К позициям из первой половины идём от beg по next, ко второй — от end по prev. "
        "Получается не больше size / 2 шагов.")

    lk = chain_links(["p", "a", "b", "n"])
    picture("g13_swap.png", {"p": (0, 0), "a": (1, 0), "b": (2, 0), "n": (3, 0)}, lk, {}, [
        ("p->next = b", {("p", "next"): "b"}),
        ("n->prev = a", {("n", "prev"): "a"}),
        ("b->prev = p", {("b", "prev"): "p"}),
        ("b->next = a", {("b", "next"): "a"}),
        ("a->prev = b", {("a", "prev"): "b"}),
        ("a->next = n", {("a", "next"): "n"}),
    ], {"p": (0, 0), "b": (1, 0), "a": (2, 0), "n": (3, 0)}, slots=4)
    PICTURES["g13_swap.png"] = (
        "Перестановка соседних узлов a и b (заранее запомнены b = a->next, "
        "p = a->prev, n = b->next)",
        "Меняются 6 указателей; на промежуточных шагах связи временно «перекрещены», "
        "в строке «После» узлы показаны в новом порядке p, b, a, n. Если p нет — вместо "
        "шага 1 beg = b, если n нет — вместо шага 2 end = a.")

    picture("g14_ring_empty.png", {"pv": (0, 0)}, {}, {}, [
        ("pv->next = pv, pv->prev = pv", {("pv", "next"): "pv", ("pv", "prev"): "pv"}),
        ("beg = pv", {("beg", "ptr"): "pv"}),
    ], None, slots=2)
    PICTURES["g14_ring_empty.png"] = (
        "Кольцевой список: добавление в пустой список",
        "Единственный узел кольца ссылается сам на себя в обе стороны.")

    lk = chain_links(["A", "B"], ring=True)
    picture("g15_ring_add.png", {"A": (0, 0), "B": (1, 0), "pv": (2, 0)}, lk, {"beg": "A"}, [
        ("end = beg->prev  (это B)", {("end", "ptr"): "B"}),
        ("pv->next = beg", {("pv", "next"): "A"}),
        ("pv->prev = end", {("pv", "prev"): "B"}),
        ("end->next = pv", {("B", "next"): "pv"}),
        ("beg->prev = pv", {("A", "prev"): "pv"}),
    ], {"A": (0, 0), "B": (1, 0), "pv": (2, 0)}, slots=3)
    PICTURES["g15_ring_add.png"] = (
        "Кольцевой список: вставка pv между end и beg",
        "Добавление в конец: beg не меняется, pv становится end (= beg->prev). "
        "Добавление в начало: те же 5 шагов и затем beg = pv.")

    lk = chain_links(["A", "pv", "B"], ring=True)
    picture("g16_ring_delete.png", {"A": (0, 0), "pv": (1, 0), "B": (2, 0)}, lk,
            {"beg": "A"}, [
                ("pv->prev->next = pv->next", {("A", "next"): "B"}),
                ("pv->next->prev = pv->prev", {("B", "prev"): "A"}),
                ("pv != beg, beg не меняется; delete pv", {}),
            ], {"A": (0, 0), "B": (2, 0)}, slots=3)
    PICTURES["g16_ring_delete.png"] = (
        "Кольцевой список: удаление узла",
        "В кольце у каждого узла есть оба соседа, поэтому особых случаев «первый» и "
        "«последний» нет; только при удалении beg началом становится pv->next, а при "
        "удалении единственного узла beg = nullptr.")

    lk = chain_links(["a1", "a2"])
    lk.update(chain_links(["b1", "b2"]))
    picture("g17_concat.png", {"a1": (0, 0), "a2": (1, 0), "b1": (2, 0), "b2": (3, 0)}, lk,
            {"A.end": "a2", "B.beg": "b1", "B.end": "b2"}, [
                ("A.end->next = B.beg", {("a2", "next"): "b1"}),
                ("B.beg->prev = A.end", {("b1", "prev"): "a2"}),
                ("A.end = B.end, A.size = A.size + B.size", {("A.end", "ptr"): "b2"}),
                ("B.beg = B.end = nullptr, B.size = 0",
                 {("B.beg", "ptr"): None, ("B.end", "ptr"): None}),
            ], None, slots=4)
    PICTURES["g17_concat.png"] = (
        "Сцепление A = A + B",
        "Хвост A и голова B связываются в обе стороны. Если забыть шаг 2, обход "
        "справа налево оборвётся на b1. Шаг 4 обязателен: иначе узлы b1, b2 "
        "принадлежали бы двум спискам и удалились бы дважды.")


if __name__ == "__main__":
    all_pictures()
