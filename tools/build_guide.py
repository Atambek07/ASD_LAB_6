#!/usr/bin/env python3
"""Пояснения к лабораторной №6: как работает алгоритм каждой из 40 схем.
По каждой схеме: что делает, идея, шаги с объяснением «зачем», особые случаи,
пример на числах, пошаговые картинки указателей и сама схема для сверки.
Сначала: full_schemes.py. Запуск: .venv/bin/python build_guide.py
"""

from pathlib import Path
from PIL import Image
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.shared import Cm, Pt

from explain import EXPL, LIST
from full_schemes import schemes
from step_pictures import PICTURES, all_pictures

TOOLS = Path(__file__).resolve().parent
OUT = TOOLS.parent / "Пояснения_алгоритмы_Лаб6.docx"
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
         after=0, before=0, size=14, keep=False, page=False):
    p = doc.add_paragraph()
    p.alignment = align
    pf = p.paragraph_format
    pf.first_line_indent = Cm(indent) if indent else None
    pf.space_after, pf.space_before = Pt(after), Pt(before)
    pf.keep_with_next = keep
    pf.page_break_before = page
    if text:
        r = p.add_run(text)
        r.bold, r.font.size = bold, Pt(size)
    return p


def label_text(label, text):
    """Абзац вида «Метка: текст» с жирной меткой."""
    p = para(indent=0)
    r = p.add_run(label + " ")
    r.bold = True
    p.add_run(text)


def item(text, mark):
    p = para(f"{mark} {text}".strip(), indent=0, align=WD_ALIGN_PARAGRAPH.LEFT, size=13)
    p.paragraph_format.left_indent = Cm(0.8)
    p.paragraph_format.first_line_indent = Cm(-0.8 if mark else 0)


def image(path, caption, max_w=16.0, max_h=20.0):
    w, h = Image.open(path).size
    width = min(max_w, max_h * w / h)
    p = para(align=WD_ALIGN_PARAGRAPH.CENTER, indent=0, before=4, keep=True)
    p.add_run().add_picture(str(path), width=Cm(width))
    para(caption, align=WD_ALIGN_PARAGRAPH.CENTER, indent=0, after=8, size=12)


all_pictures()

para("Лабораторная работа №6. Двусвязный линейный список", bold=True,
     align=WD_ALIGN_PARAGRAPH.CENTER, indent=0)
para("Как работают алгоритмы всех 40 схем", bold=True,
     align=WD_ALIGN_PARAGRAPH.CENTER, indent=0, after=8)
para("Узел двусвязного списка хранит key, data и два указателя: prev — на левого "
     "соседа и next — на правого. Список задают beg (первый элемент) и end "
     "(последний); у beg prev = nullptr, у end next = nullptr. Почти каждая операция "
     "состоит из двух частей: сначала найти нужный элемент, потом аккуратно "
     "переставить указатели. Особые случаи (пустой список, первый, последний элемент) — "
     "это и есть условия в блок-схемах.")
para("На картинках строки идут сверху вниз: «До», шаги, «После». Красным выделена "
     "связь, которая меняется на этом шаге; верхняя стрелка между узлами — next, "
     "нижняя — prev; над узлом подписаны beg, end, current.")
para(f"Во всех примерах используется один список: {LIST}.", after=6)

for k, (name, title, _, _) in enumerate(schemes(), 1):
    e = EXPL[name[:3]]
    para(f"Схема {k}. {title}", bold=True, align=WD_ALIGN_PARAGRAPH.LEFT, indent=0,
         before=8, after=4, keep=True, page=k > 1)
    label_text("Что делает:", e["what"])
    label_text("Идея:", e["idea"])
    para("Как работает:", bold=True, indent=0, before=4, keep=True)
    for i, s in enumerate(e["steps"], 1):
        item(s, f"{i}.")
    if e["cases"]:
        para("Особые случаи:", bold=True, indent=0, before=4, keep=True)
        for s in e["cases"]:
            item(s, "–")
    para("Пример:", bold=True, indent=0, before=4, keep=True)
    for s in e["example"]:
        item(s, "")
    for pic in e["pics"]:
        pic_title, pic_text = PICTURES[pic]
        para(f"{pic_title}. {pic_text}", indent=0, before=6, size=13, keep=True)
        image(TOOLS / "fig" / "steps" / pic, pic_title, max_h=19.5)
    image(TOOLS / "fig" / "full" / name, f"Схема {k} — {title}", max_h=19)

doc.save(OUT)
print("saved", OUT)
