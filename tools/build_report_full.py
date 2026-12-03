#!/usr/bin/env python3
"""Сборка полного варианта Отчёт_Лаб6_полный.docx: только подробные блок-схемы
(по одной на каждый пункт меню и на каждую самостоятельную работу) с пояснениями.
Сначала full_schemes.py. Запуск из tools/: .venv/bin/python build_report_full.py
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
OUT = LAB / "Отчёт_Лаб6_полный.docx"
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

from full_schemes import schemes

para("Лабораторная работа №6", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, indent=0)
para("Двусвязный линейный список. Блок-схемы алгоритмов", bold=True,
     align=WD_ALIGN_PARAGRAPH.CENTER, indent=0, after=8)
para("Каждая операция меню расписана отдельной блок-схемой полностью: поиск "
     "указанного элемента, проверка ключа, перенастройка каждого указателя. "
     "Обозначения: beg — первый элемент, end — последний, current — указанный "
     "элемент, pv — добавляемый или удаляемый элемент; позиции считаются с 0.")
para("Для операций по значению приведены два варианта. Вариант А: указанным "
     "считается первый элемент со значением x. Вариант Б (как в программе): при "
     "добавлении и удалении выводятся все совпадения и нужное выбирается по ключу, "
     "поиск обрабатывает все совпадения.", after=6)

FIG = TOOLS / "fig" / "full"
items = schemes()
main = [s for s in items if not s[1].startswith("СР-")]
own = [s for s in items if s[1].startswith("СР-")]

first = True
for title_text, group in (("Основное задание", main), ("Самостоятельная работа", own)):
    for k, (name, title, text, _) in enumerate(group):
        start = len(doc.paragraphs)
        if k == 0:
            heading(title_text)
        subheading(title)
        if not first:             # каждая схема с новой страницы (без пустых абзацев-разрывов)
            doc.paragraphs[start].paragraph_format.page_break_before = True
        first = False
        para(text, keep=True)
        fig_no += 1
        w, h = Image.open(FIG / name).size
        width = min(16.0, 20.0 * w / h)   # заголовок, текст, схема и подпись на одной странице
        p = para(align=WD_ALIGN_PARAGRAPH.CENTER, indent=0, before=4, keep=True)
        p.add_run().add_picture(str(FIG / name), width=Cm(width))
        para(f"Рисунок {fig_no} — {title}", align=WD_ALIGN_PARAGRAPH.CENTER,
             indent=0, after=10, size=12)

doc.save(OUT)
print("saved", OUT, "| рисунков:", fig_no)
