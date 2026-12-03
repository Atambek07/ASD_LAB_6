#!/usr/bin/env python3
"""Подробные блок-схемы для полного отчёта: по одной на каждый пункт меню
и на каждую самостоятельную работу. Каждая схема расписана целиком, без
ссылок на другие рисунки. Повторяющиеся куски собираются из фрагментов ниже,
но на рисунке они нарисованы полностью.

Для операций по значению два варианта:
  А - берётся первый элемент с data == x;
  Б - как в программе: при добавлении и удалении нужный элемент выбирается
      по ключу (с повторным вводом), поиск обрабатывает все совпадения.

Запуск: .venv/bin/python full_schemes.py  (PNG в tools/fig/full/)
"""

from make_diagrams import T, P, IO, D, MARK, flowchart, OUT

_uid = [0]
# падежи: «перед ним» / «после него» и т. п.
HIM = {"перед": "перед ним", "после": "после него"}
GIVEN = {"перед": "перед указанным", "после": "после указанного"}
CHOSEN = {"перед": "перед выбранным", "после": "после выбранного"}
FIRST = {"перед": "перед первым элементом", "после": "после первого элемента"}


def uid(prefix):
    _uid[0] += 1
    return f"{prefix}{_uid[0]}"


# ---------------------------------------------------------------------------
#  ФРАГМЕНТЫ
# ---------------------------------------------------------------------------
def empty_check():
    return [D("beg == nullptr?", [IO("Вывод: список пуст")])]


def find_pos(var):
    """Поиск элемента var по позиции position с ближнего конца списка."""
    after = uid("pos")
    return [
        IO("Ввод позиции position"),
        D("0 ≤ position < size?", [IO("Вывод: такой позиции нет")], yes_side=False),
        D("position < size / 2?", [], yes_side=False, to="next", merge=2),
        P(f"{var} = beg\ni = 0"),
        D("i < position?", [P(f"{var} = {var}->next\ni = i + 1")], to="back", goto=after),
        P(f"{var} = end\ni = size - 1"),
        D("i > position?", [P(f"{var} = {var}->prev\ni = i - 1")], to="back"),
        MARK(after),
    ]


def find_value_first(var):
    """Вариант А: первый элемент со значением x."""
    return [
        IO("Ввод значения x"),
        P(f"{var} = beg"),
        D(f"{var} != nullptr и {var}->data != x?", [P(f"{var} = {var}->next")], to="back"),
        D(f"{var} == nullptr?", [IO("Вывод: элемент со значением x не найден")]),
    ]


def find_value_key(var):
    """Вариант Б: все совпадения выводятся, при нескольких - выбор по ключу.
    q - рабочий указатель прохода, var - выбранный элемент."""
    loop, key_in = uid("v"), uid("k")
    return [
        IO("Ввод значения x"),
        P("q = beg\nfound = 0"),
        D("q != nullptr?", [], yes_side=False, to="next", merge=2, id=loop),
        D("q->data == x?",
          [P(f"found = found + 1\n{var} = q"), IO("Вывод q: позиция, key, адрес")],
          to="next", merge=0),
        P("q = q->next", goto=loop),
        D("found == 0?", [IO("Вывод: элемент со значением x не найден")]),
        D("found > 1?", [], yes_side=False, to="next", merge=5),
        IO("Ввод ключа k нужного совпадения", id=key_in),
        P(f"{var} = beg"),
        D(f"{var} != nullptr и ({var}->key != k или {var}->data != x)?",
          [P(f"{var} = {var}->next")], to="back"),
        D(f"{var} == nullptr?", [], yes_side=False, to="next", merge=1),
        IO("Вывод: среди совпадений нет ключа k", goto=key_in),
    ]


def key_input():
    k = uid("key")
    return [
        IO("Ввод нового key", id=k),
        D("key > 0 и key ещё не использовался?",
          [IO("Вывод: ключ недопустим, повторите ввод")], yes_side=False, to=("back", k)),
        IO("Ввод data"),
        P("pv = new Node\npv->key = key, pv->data = data\nключ заносится в историю"),
    ]


def link_after(cur="current"):
    """Вставка pv после cur (cur существует)."""
    return [
        P(f"pv->prev = {cur}\npv->next = {cur}->next"),
        P(f"{cur}->next = pv"),
        D("pv->next == nullptr?", [P("end = pv")], to="next", merge=1),
        P("pv->next->prev = pv"),
        P("size = size + 1"),
        IO("Вывод: новый узел (адрес, prev, next) и список"),
    ]


def link_before(cur="current"):
    """Вставка pv перед cur (cur существует)."""
    return [
        P(f"pv->next = {cur}\npv->prev = {cur}->prev"),
        D(f"{cur}->prev == nullptr?", [P("beg = pv")], to="next", merge=1),
        P(f"{cur}->prev->next = pv"),
        P(f"{cur}->prev = pv"),
        P("size = size + 1"),
        IO("Вывод: новый узел (адрес, prev, next) и список"),
    ]


def unlink(pv="pv"):
    """Исключение pv из списка и освобождение памяти."""
    return [
        IO(f"Вывод удаляемого {pv}: key, data, адрес"),
        D(f"{pv} == beg?", [P(f"beg = {pv}->next")], to="next", merge=1),
        P(f"{pv}->prev->next = {pv}->next"),
        D(f"{pv} == end?", [P(f"end = {pv}->prev")], to="next", merge=1),
        P(f"{pv}->next->prev = {pv}->prev"),
        P(f"delete {pv}\nsize = size - 1"),
        IO("Вывод списка после удаления"),
    ]


def neighbour(side, src="current", dst="pv"):
    """dst = сосед src; если его нет - сообщение и конец."""
    field, where = ("prev", "перед первым (beg)") if side < 0 else ("next", "после последнего (end)")
    return [
        D(f"{src}->{field} == nullptr?", [IO(f"Вывод: {where} элементов нет")]),
        P(f"{dst} = {src}->{field}"),
    ]


def print_node(var):
    return [IO(f"Вывод {var}: позиция, key, data, адреса {var}, prev, next")]


def chart(blocks):
    return [T("Начало")] + blocks + [T("Конец")]


def find_all_with_neighbour(side):
    """Вариант Б для поиска: проход по всем совпадениям, для каждого - сосед."""
    loop = uid("a")
    field, where = ("prev", "перед beg") if side < 0 else ("next", "после end")
    body = [
        P("found = found + 1"),
        IO("Вывод current: позиция, key, адрес"),
    ]
    if side:
        body += [
            D(f"current->{field} == nullptr?", [IO(f"Вывод: {where} элементов нет")],
              to="next", merge=1),
            IO(f"Вывод current->{field}: позиция, key, data, адреса"),
        ]
    n = len(body)
    return [
        IO("Ввод значения x"),
        P("current = beg\nfound = 0"),
        D("current != nullptr?", [], yes_side=False, to="next", merge=n + 2, id=loop),
        D("current->data == x?", [], yes_side=False, to="next", merge=n),
    ] + body + [
        P("current = current->next", goto=loop),
        D("found == 0?", [IO("Вывод: элемент со значением x не найден")]),
    ]


# ---------------------------------------------------------------------------
#  СПИСОК СХЕМ: (файл, подпись, пояснение, блоки)
# ---------------------------------------------------------------------------
def schemes():
    S = []

    def add(name, title, text, blocks):
        S.append((name, title, text, chart(blocks)))

    add("f01_init.png", "Инициализация списка",
        "Пустой список: указатели на первый и последний элементы пустые, размер 0.",
        [P("beg = nullptr\nend = nullptr\nsize = 0")])

    for name, title, start, step, text in [
        ("f02_print_lr.png", "Просмотр списка слева направо", "beg", "next",
         "Обход от первого элемента по указателям next до nullptr."),
        ("f03_print_rl.png", "Просмотр списка справа налево", "end", "prev",
         "Обход от последнего элемента по указателям prev до nullptr. Указатель end "
         "позволяет начать обход сразу с конца."),
    ]:
        add(name, title, text, empty_check() + [
            P(f"pv = {start}\nposition = {'0' if start == 'beg' else 'size - 1'}"),
            D("pv != nullptr?",
              [IO("Вывод: position, key, data, адреса pv, pv->prev, pv->next"),
               P(f"pv = pv->{step}\nposition = position {'+' if start == 'beg' else '-'} 1")],
              to="back"),
            IO("Вывод: количество элементов size"),
        ])

    add("f04_add_begin.png", "Добавление элемента в начало списка",
        "Новый узел становится первым: его next указывает на старый beg, prev пустой. "
        "Если список был пуст, новый узел одновременно и последний.",
        key_input() + [
            P("pv->prev = nullptr\npv->next = beg"),
            D("beg == nullptr?", [P("end = pv")], to="next", merge=1),
            P("beg->prev = pv"),
            P("beg = pv\nsize = size + 1"),
            IO("Вывод: новый узел (адрес, prev, next)"),
        ])
    add("f05_add_end.png", "Добавление элемента в конец списка",
        "Новый узел становится последним: его prev указывает на старый end, next пустой. "
        "Благодаря указателю end проход по списку не нужен.",
        key_input() + [
            P("pv->next = nullptr\npv->prev = end"),
            D("end == nullptr?", [P("beg = pv")], to="next", merge=1),
            P("end->next = pv"),
            P("end = pv\nsize = size + 1"),
            IO("Вывод: новый узел (адрес, prev, next)"),
        ])

    # --- добавление после / перед
    for where, link, word, nums in [("after", link_after, "после", ("06", "07", "08")),
                                    ("before", link_before, "перед", ("09", "10", "11"))]:
        add(f"f{nums[0]}_add_{where}_pos.png", f"Добавление элемента {GIVEN[word]} по позиции",
            "Указанный элемент current ищется по позиции с ближнего конца списка, затем "
            f"новый узел pv связывается с current и его "
            f"{'правым' if where == 'after' else 'левым'} соседом.",
            empty_check() + find_pos("current") + key_input() + link())
        add(f"f{nums[1]}_add_{where}_val_a.png",
            f"Добавление элемента {GIVEN[word]} по значению (вариант А: первое совпадение)",
            f"Указанным считается первый элемент со значением x, новый узел вставляется {HIM[word]}.",
            empty_check() + find_value_first("current") + key_input() + link())
        add(f"f{nums[2]}_add_{where}_val_b.png",
            f"Добавление элемента {GIVEN[word]} по значению (вариант Б: выбор по ключу)",
            "Выводятся все совпадения со значением x. Если их несколько, пользователь "
            "вводит ключ нужного элемента; ввод повторяется, пока ключ не совпадёт с "
            f"одним из найденных. Затем новый узел вставляется {CHOSEN[word]}.",
            empty_check() + find_value_key("current") + key_input() + link())

    # --- поиск
    add("f12_find_pos.png", "Поиск элемента по позиции",
        "Двусвязный список позволяет идти к позиции с ближнего конца: от beg по next "
        "или от end по prev, не более size / 2 шагов.",
        empty_check() + find_pos("current") + print_node("current"))
    add("f13_find_val_a.png", "Поиск элемента по значению (вариант А: первое совпадение)",
        "Проход от beg до первого элемента с data == x.",
        empty_check() + find_value_first("current") + print_node("current"))
    add("f14_find_val_b.png", "Поиск элемента по значению (вариант Б: все совпадения)",
        "Проход по всему списку, выводится каждый элемент с data == x и их количество.",
        empty_check() + find_all_with_neighbour(0))
    num = 15
    for side, word, eng in [(-1, "перед", "before"), (1, "после", "after")]:
        add(f"f{num}_find_{eng}_pos.png", f"Поиск элемента {GIVEN[word]} по позиции",
            "Находится указанный элемент current, затем его "
            f"{'левый сосед current->prev' if side < 0 else 'правый сосед current->next'} — "
            "один переход по указателю.",
            empty_check() + find_pos("current") + neighbour(side) + print_node("pv"))
        add(f"f{num + 1}_find_{eng}_val_a.png",
            f"Поиск элемента {GIVEN[word]} по значению (вариант А: первое совпадение)",
            f"Находится первый элемент со значением x и выводится его сосед {HIM[word]}.",
            empty_check() + find_value_first("current") + neighbour(side) + print_node("pv"))
        add(f"f{num + 2}_find_{eng}_val_b.png",
            f"Поиск элемента {GIVEN[word]} по значению (вариант Б: все совпадения)",
            f"Для каждого элемента со значением x выводится его сосед {HIM[word]} "
            "(если соседа нет — сообщение).",
            empty_check() + find_all_with_neighbour(side))
        num += 3

    # --- удаление
    add("f21_del_pos.png", "Удаление элемента по позиции",
        "Удаляемый узел pv находится по позиции, затем левый сосед связывается с правым "
        "напрямую. Для первого элемента меняется beg, для последнего — end.",
        empty_check() + find_pos("pv") + unlink())
    add("f22_del_val_a.png", "Удаление элемента по значению (вариант А: первое совпадение)",
        "Удаляется первый элемент со значением x.",
        empty_check() + find_value_first("pv") + unlink())
    add("f23_del_val_b.png", "Удаление элемента по значению (вариант Б: выбор по ключу)",
        "Выводятся все совпадения; при нескольких удаляется элемент, ключ которого ввёл "
        "пользователь.",
        empty_check() + find_value_key("pv") + unlink())
    num = 24
    for side, word, eng in [(1, "после", "after"), (-1, "перед", "before")]:
        add(f"f{num}_del_{eng}_pos.png", f"Удаление элемента {GIVEN[word]} по позиции",
            f"Удаляется {'правый' if side > 0 else 'левый'} сосед указанного элемента. "
            f"{'После end' if side > 0 else 'Перед beg'} удалять нечего — список не меняется.",
            empty_check() + find_pos("current") + neighbour(side) + unlink())
        add(f"f{num + 1}_del_{eng}_val_a.png",
            f"Удаление элемента {GIVEN[word]} по значению (вариант А: первое совпадение)",
            f"Удаляется сосед {FIRST[word]} со значением x.",
            empty_check() + find_value_first("current") + neighbour(side) + unlink())
        add(f"f{num + 2}_del_{eng}_val_b.png",
            f"Удаление элемента {GIVEN[word]} по значению (вариант Б: выбор по ключу)",
            "Указанный элемент выбирается среди совпадений по ключу, затем удаляется "
            f"его сосед {HIM[word]}.",
            empty_check() + find_value_key("current") + neighbour(side) + unlink())
        num += 3

    add("f30_clear.png", "Очистка списка",
        "Узлы удаляются по одному от начала; адрес следующего узла запоминается до delete, "
        "потому что после освобождения узел читать нельзя. Ключи остаются в истории.",
        [
            D("beg == nullptr?", [IO("Вывод: список уже пуст")]),
            IO("Ввод подтверждения (1 - да)"),
            D("Подтверждено?", [IO("Вывод: очистка отменена")], yes_side=False),
            P("pv = beg"),
            D("pv != nullptr?", [P("next = pv->next"), P("delete pv"), P("pv = next")],
              to="back"),
            P("beg = nullptr\nend = nullptr\nsize = 0"),
            IO("Вывод: список очищен"),
        ])

    # --- самостоятельная работа
    add("f31_sr1_swap.png", "СР-1. Перестановка элемента на позиции i с соседом i + 1",
        "Переставляются сами узлы: меняются 6 указателей, адреса узлов остаются прежними. "
        "Соседи p и n запоминаются заранее, иначе часть списка будет потеряна.",
        [
            D("size < 2?", [IO("Вывод: нужно минимум 2 элемента")]),
            IO("Ввод позиции i"),
            D("0 ≤ i ≤ size - 2?", [IO("Вывод: такой позиции нет")], yes_side=False),
            P("a = beg\nk = 0"),
            D("k < i?", [P("a = a->next\nk = k + 1")], to="back"),
            P("b = a->next\np = a->prev\nn = b->next"),
            D("p != nullptr?", [P("beg = b")], yes_side=False, to="next", merge=1),
            P("p->next = b"),
            D("n != nullptr?", [P("end = a")], yes_side=False, to="next", merge=1),
            P("n->prev = a"),
            P("b->prev = p\nb->next = a"),
            P("a->prev = b\na->next = n"),
            IO("Вывод списка слева направо и справа налево"),
        ])

    add("f32_sr2_bubble.png", "СР-2. Пузырьковая сортировка двусвязного списка",
        "Соседние элементы сравниваются слева направо; если левый больше правого, "
        "узлы меняются местами перенастройкой 6 указателей (pv при этом сам сдвигается "
        "вправо). После прохода наибольший элемент в конце; если обменов не было — список "
        "отсортирован. Для убывания условие сравнения меняется на «>».",
        [
            D("size < 2?", [IO("Вывод: сортировать нечего")]),
            P("pass = 0"),
            D("pass < size - 1?", [], yes_side=False, id="outer"),
            P("swapped = false\npv = beg\ni = 0"),
            D("i < size - 1 - pass?", [], yes_side=False, to="next", merge=11, id="inner"),
            D("pv->next->data < pv->data?", [], yes_side=False, to="next", merge=8),
            P("b = pv->next\np = pv->prev\nn = b->next"),
            D("p != nullptr?", [P("beg = b")], yes_side=False, to="next", merge=1),
            P("p->next = b"),
            D("n != nullptr?", [P("end = pv")], yes_side=False, to="next", merge=1),
            P("n->prev = pv"),
            P("b->prev = p\nb->next = pv"),
            P("pv->prev = b\npv->next = n"),
            P("swapped = true", goto="inc"),
            P("pv = pv->next"),
            P("i = i + 1", id="inc", goto="inner"),
            D("swapped?", [], yes_side=False),
            P("pass = pass + 1", goto="outer"),
        ])

    for name, title, first, text in [
        ("f33_sr3_add_begin.png", "СР-3. Добавление в начало кольцевого списка", True,
         "Новый узел вставляется между end (= beg->prev) и beg и становится beg. "
         "Единственный узел замыкается сам на себя."),
        ("f34_sr3_add_end.png", "СР-3. Добавление в конец кольцевого списка", False,
         "Новый узел вставляется между end и beg; beg не меняется, поэтому новый узел "
         "становится end = beg->prev."),
    ]:
        add(name, title, text, key_input() + [
            D("beg == nullptr?", [], yes_side=False, to="next", merge=1),
            P("pv->next = pv\npv->prev = pv\nbeg = pv", goto="sz"),
            P("end = beg->prev"),
            P("pv->next = beg\npv->prev = end"),
            P("end->next = pv\nbeg->prev = pv"),
        ] + ([P("beg = pv")] if first else []) + [
            P("size = size + 1", id="sz"),
        ])

    add("f35_sr3_delete.png", "СР-3. Удаление элемента кольцевого списка по ключу",
        "Поиск идёт ровно size шагов (в кольце нет nullptr). У единственного элемента "
        "удаление делает список пустым; при удалении beg началом становится следующий узел.",
        [
            D("beg == nullptr?", [IO("Вывод: список пуст")]),
            IO("Ввод ключа k"),
            P("pv = beg\nj = 0"),
            D("j < size и pv->key != k?", [P("pv = pv->next\nj = j + 1")], to="back"),
            D("j == size?", [IO("Вывод: элемент с ключом k не найден")]),
            IO("Вывод: адрес удаляемого узла"),
            D("size == 1?", [], yes_side=False, to="next", merge=1),
            P("beg = nullptr", goto="del"),
            P("pv->prev->next = pv->next\npv->next->prev = pv->prev"),
            D("pv == beg?", [P("beg = pv->next")], to="next", merge=0),
            P("delete pv\nsize = size - 1", id="del"),
        ])

    for name, title, start, step, text in [
        ("f36_sr3_forward.png", "СР-3. Обход кольца вперёд", "beg", "next",
         "Обход делает ровно size шагов по next; после них pv снова равен beg — "
         "это видно по выведенному адресу."),
        ("f37_sr3_backward.png", "СР-3. Обход кольца назад", "beg->prev", "prev",
         "Обход начинается с end = beg->prev и делает size шагов по prev; после них pv "
         "снова равен end."),
    ]:
        add(name, title, text, [
            D("beg == nullptr?", [IO("Вывод: список пуст")]),
            P(f"pv = {start}\nj = 0"),
            D("j < size?", [IO("Вывод j, key, data, адреса pv, prev, next"),
                            P(f"pv = pv->{step}\nj = j + 1")], to="back"),
            IO("Вывод: после size шагов снова в начальном узле, адрес pv"),
        ])

    add("f38_sr3_check.png", "СР-3. Проверка замкнутости кольца",
        "Доказательство кольцевости: из beg за size шагов по next и за size шагов по prev "
        "нужно вернуться в beg, а у каждого узла pv->next->prev должен быть равен pv.",
        [
            D("beg == nullptr?", [IO("Вывод: пустой список корректен")]),
            P("f = beg\nb = beg\nj = 0"),
            D("j < size?", [], yes_side=False, to="next", merge=2, id="chk"),
            D("f->next->prev != f?", [IO("Вывод: связи prev/next нарушены")]),
            P("f = f->next\nb = b->prev\nj = j + 1", goto="chk"),
            D("f == beg и b == beg?", [IO("Вывод: кольцо нарушено")], yes_side=False),
            IO("Вывод: кольцо замкнуто, связи согласованы"),
        ])

    add("f39_sr4_concat.png", "СР-4. Сцепление списков A = A + B",
        "Хвост A связывается с головой B в обе стороны, проход по спискам не нужен. "
        "После сцепления B обнуляется, иначе одни и те же узлы удалились бы дважды.",
        [
            D("B.beg == nullptr?", [IO("Вывод: B пуст, A не меняется")]),
            D("A.beg == nullptr?", [P("A.beg = B.beg\nA.end = B.end\nA.size = B.size")],
              to="next", merge=3),
            P("A.end->next = B.beg"),
            P("B.beg->prev = A.end"),
            P("A.end = B.end\nA.size = A.size + B.size"),
            P("B.beg = nullptr\nB.end = nullptr\nB.size = 0"),
            IO("Вывод списка A"),
        ])

    add("f40_sr4_merge.png", "СР-4. Упорядоченное слияние списков A и B",
        "Сначала проверяется, что A и B отсортированы по возрастанию. Затем на каждом шаге "
        "в конец результата R переносится узел с меньшим data (при равенстве — из A). "
        "В конце A = R, B обнуляется.",
        [
            P("L = A (затем та же проверка для B)\npv = L.beg"),
            D("pv != nullptr и pv->next != nullptr?", [], yes_side=False, to="next", merge=2,
              id="srtl"),
            D("pv->next->data < pv->data?", [IO("Вывод: списки должны быть отсортированы")]),
            P("pv = pv->next", goto="srtl"),
            P("x = A.beg\ny = B.beg\nR.beg = nullptr, R.end = nullptr"),
            D("x != nullptr или y != nullptr?", [], yes_side=False, to="next", merge=6,
              id="mrg"),
            D("y == nullptr или (x != nullptr и x->data ≤ y->data)?",
              [P("pv = y\ny = y->next")], yes_side=False, to="next", merge=1),
            P("pv = x\nx = x->next"),
            P("pv->prev = R.end\npv->next = nullptr"),
            D("R.end == nullptr?", [P("R.beg = pv")], to="next", merge=1),
            P("R.end->next = pv"),
            P("R.end = pv", goto="mrg"),
            P("R.size = A.size + B.size"),
            P("A = R\nB.beg = nullptr, B.end = nullptr, B.size = 0"),
            IO("Вывод списка A"),
        ])
    return S


if __name__ == "__main__":
    (OUT / "full").mkdir(parents=True, exist_ok=True)
    for name, title, text, blocks in schemes():
        flowchart("full/" + name, blocks)
