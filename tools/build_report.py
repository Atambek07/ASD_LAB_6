#!/usr/bin/env python3
"""Сборка короткого отчёта Отчёт_Лаб6.docx (6-7 страниц, объединённые схемы).
Сначала make_diagrams.py. Запуск из tools/: .venv/bin/python build_report.py
"""

from pathlib import Path
from PIL import Image
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml.ns import qn
from docx.shared import Cm, Pt

TOOLS = Path(__file__).resolve().parent
LAB = TOOLS.parent
FIG = TOOLS / "fig"
OUT = LAB / "Отчёт_Лаб6.docx"
TNR = "Times New Roman"

doc = Document()
sec = doc.sections[0]
sec.page_height, sec.page_width = Cm(29.7), Cm(21.0)
sec.top_margin, sec.bottom_margin = Cm(2), Cm(2)
sec.left_margin, sec.right_margin = Cm(2.5), Cm(1.5)

normal = doc.styles["Normal"]
normal.font.name = TNR
normal.font.size = Pt(14)
normal.element.rPr.rFonts.set(qn("w:eastAsia"), TNR)
normal.paragraph_format.space_after = Pt(0)
normal.paragraph_format.line_spacing = 1.15


def para(text="", bold=False, align=WD_ALIGN_PARAGRAPH.JUSTIFY, indent=1.25,
         after=0, before=0, size=14, keep=False):
    p = doc.add_paragraph()
    p.alignment = align
    pf = p.paragraph_format
    pf.first_line_indent = Cm(indent) if indent else None
    pf.space_after, pf.space_before = Pt(after), Pt(before)
    pf.keep_with_next = keep
    if text:
        r = p.add_run(text)
        r.bold, r.font.size = bold, Pt(size)
    return p


def heading(text):
    para(text, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, indent=0,
         before=12, after=6, keep=True)


def subheading(text):
    para(text, bold=True, align=WD_ALIGN_PARAGRAPH.LEFT, indent=0,
         before=6, after=3, keep=True)


def bullets(items):
    for item in items:
        p = para("– " + item, indent=0, align=WD_ALIGN_PARAGRAPH.LEFT)
        p.paragraph_format.left_indent = Cm(1.25)
        p.paragraph_format.first_line_indent = Cm(-0.5)


def code(lines, size=10):
    for k, line in enumerate(lines):
        p = doc.add_paragraph()
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.keep_with_next = k < len(lines) - 1  # блок кода не рвётся
        p.paragraph_format.line_spacing = 1.0
        r = p.add_run(line if line else " ")
        r.font.name = "Consolas"
        r._element.rPr.rFonts.set(qn("w:eastAsia"), "Consolas")
        r.font.size = Pt(size)


fig_no = 0


def figure(name, caption, max_w=16.0, max_h=22.0):
    global fig_no
    fig_no += 1
    w, h = Image.open(FIG / name).size
    width = min(max_w, max_h * w / h)
    p = para(align=WD_ALIGN_PARAGRAPH.CENTER, indent=0, before=6, keep=True)
    p.add_run().add_picture(str(FIG / name), width=Cm(width))
    para(f"Рисунок {fig_no} — {caption}", align=WD_ALIGN_PARAGRAPH.CENTER,
         indent=0, after=8, size=12)


def page_break():
    doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)

# ---------------------------------------------------------------------------
para("Лабораторная работа №6", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, indent=0)
para("Двусвязный линейный список", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER,
     indent=0, after=8)

heading("Контрольные вопросы")
QA = [
    ("1. Организация структуры двусвязного списка",
     "Узел хранит данные (key, data) и два указателя: prev — на левого соседа, "
     "next — на правого. Список задаётся указателями beg и end; у beg prev = "
     "nullptr, у end next = nullptr, пустой список: beg = end = nullptr."),
    ("2. В чем принципиальное отличие двусвязного от односвязного списка?",
     "Узел знает обоих соседей: список проходится в обе стороны, а "
     "предшественник доступен за один шаг, без прохода от начала."),
    ("3. В чем отличие вставки в двусвязный список от вставки в односвязный?",
     "Меняются 4 указателя вместо 2: pv->next = current->next; pv->prev = current; "
     "current->next = pv; pv->next->prev = pv. Вставка перед элементом — это "
     "вставка после current->prev, искать предыдущий не нужно."),
    ("4. В чем отличие удаления из двусвязного списка от удаления из односвязного?",
     "Предыдущий узел известен, его не ищут: pv->prev->next = pv->next; "
     "pv->next->prev = pv->prev; delete pv. Для первого меняется beg, для "
     "последнего — end."),
    ("5. Как осуществляется перестановка элементов в двусвязном списке?",
     "Обменом значений или перенастройкой указателей. Для соседей a и b меняются "
     "6 указателей (рисунок 6), соседей p и n запоминают заранее."),
    ("6. Какие ошибки могут быть допущены при сцеплении двусвязных списков?",
     "Забыть B.beg->prev = A.end (обход справа налево обрывается), не обновить "
     "A.end и size, не обработать пустой список, не обнулить B — узлы будут "
     "удалены дважды, сцепить список с самим собой — получится цикл."),
    ("7. В чем разница при просмотре слева направо и справа налево?",
     "Слева направо — от beg по next, справа налево — от end по prev, оба до "
     "nullptr. Алгоритмы симметричны, сложность O(n) (рисунок 5)."),
    ("8. Изобразите возможные структуры двусвязных кольцевых списков.",
     "Без заголовка: end->next = beg, beg->prev = end (рисунок 1, б). С фиктивным "
     "заголовком: его next — первый элемент, prev — последний, в пустом списке "
     "заголовок ссылается сам на себя."),
    ("9. Достоинства двусвязного списка",
     "Проход в обе стороны, вставка перед элементом и удаление по указателю за "
     "O(1), с указателем end — добавление в конец и сцепление за O(1)."),
    ("10. Недостатки двусвязного списка",
     "Лишний указатель в каждом узле, больше операций при вставке и удалении, "
     "легко нарушить согласованность prev и next; нет доступа по индексу."),
]
for q, a in QA:
    para(q, bold=True, indent=0, before=3, keep=True)
    para(a)

subheading("Графическое представление:")
figure("fig01_structure.png", "Линейный и кольцевой двусвязные списки", max_w=15)

subheading("Объявление типов данных:")
code([
    "struct Node {",
    "    int key;    // уникальный ключ",
    "    int data;   // значение (может повторяться)",
    "    Node *prev; // левый сосед",
    "    Node *next; // правый сосед",
    "};",
    "struct List {",
    "    Node *beg;  // первый элемент",
    "    Node *end;  // последний элемент",
    "    int size;   // количество элементов",
    "};",
    "Node *current; // указанный элемент;  Node *pv; // добавляемый / удаляемый",
])

heading("Алгоритмы (блок-схемы) основных операций")
para("Все операции «перед/после» и «по позиции/по значению» устроены одинаково: "
     "сначала находится указанный элемент current (по позиции — от ближнего "
     "конца, по значению — проходом от beg; при нескольких совпадениях нужный "
     "выбирается по ключу), затем выполняется действие над ним или его соседом "
     "current->prev / current->next. Поэтому каждая группа операций показана "
     "одной схемой.")
figure("s_insert.png", "Добавление элемента перед/после указанного по позиции "
       "и по значению (в начало и в конец — частные случаи)", max_h=14.5)
figure("s_find.png", "Поиск элемента, а также элемента перед/после указанного "
       "по позиции и по значению", max_h=11)
figure("s_delete.png", "Удаление элемента по позиции и по значению, а также "
       "перед/после указанного", max_h=12)
figure("s_print.png", "Просмотр списка слева направо и справа налево", max_h=6.5)
para("Очистка списка: pv = beg; пока pv != nullptr — запомнить next = pv->next, "
     "delete pv, pv = next; затем beg = end = nullptr, size = 0.")

heading("Самостоятельная работа")
subheading("1. Перестановка двух соседних элементов")
para("Переставляются сами узлы, а не значения: после обмена адреса узлов "
     "остаются прежними, меняется только порядок связей. Если a — первый "
     "элемент, вместо p->next меняется beg, если b — последний, вместо n->prev "
     "меняется end.")
figure("s_swap.png", "Перестановка узла a с правым соседом b", max_w=13)

subheading("2. Сортировка (пузырьковая)")
para("Проход слева направо: если pv->next->data < pv->data, соседи меняются "
     "местами той же функцией обмена (рисунок 6). После каждого прохода "
     "наибольший элемент оказывается в конце, поэтому следующий проход на одну "
     "пару короче; если за проход обменов не было — список отсортирован. "
     "Сложность O(n²), порядок равных элементов сохраняется.")
para("Пример: 5 1 3 1 → проход 1: 1 3 1 5 → проход 2: 1 1 3 5 → проход 3: "
     "обменов нет, конец.")
figure("fig15_sr2_bubble.png", "Пузырьковая сортировка двусвязного списка", max_h=9)

subheading("3. Кольцевой двусвязный список")
para("Последний элемент ссылается на первый (end->next = beg), первый — на "
     "последний (beg->prev = end), рисунок 1, б. Пустых ссылок нет, поэтому end "
     "не хранится (end = beg->prev), а любой обход делает ровно size шагов. "
     "Вставка нового pv между end и beg: pv->next = beg; pv->prev = end; "
     "end->next = pv; beg->prev = pv; при вставке в начало beg = pv.")
para("Доказательство кольцевости: из beg сделать size шагов по next и size "
     "шагов по prev — оба обхода должны вернуться в beg, и у каждого узла "
     "pv->next->prev == pv. Вывод программы для списка 10, 20, 30: после 3 шагов "
     "вперёд снова получен адрес beg, после 3 шагов назад — адрес end, проверка "
     "подтверждает кольцо:", keep=True)
sr3_all = [s for s in (TOOLS / "sample_sr3.txt").read_text(encoding="utf-8").splitlines()
           if s.strip()]
cut = next(i for i, s in enumerate(sr3_all) if "снова в beg" in s)
# обход вперёд полностью, обход назад и проверка - итоговыми строками
sr3 = sr3_all[:cut + 1] + [s for s in sr3_all[cut + 1:] if "снова в end" in s or "[OK]" in s]
code(sr3, size=9)

subheading("4. Слияние двусвязных списков")
para("Сцепление A = A + B выполняется за O(1) без прохода по спискам благодаря "
     "указателю end. Упорядоченное слияние двух списков, отсортированных по "
     "возрастанию, выполняется за O(n + m): на каждом шаге в конец результата "
     "переносится узел с меньшим data. Узлы не копируются, после слияния B "
     "обнуляется.")
figure("s_concat.png", "Сцепление двусвязных списков A и B", max_w=14)
para("Пример упорядоченного слияния A = (1, 9) и B = (4, 12):", keep=True)
code((TOOLS / "sample_sr4.txt").read_text(encoding="utf-8").splitlines(), size=9)

doc.save(OUT)
print("saved", OUT)
