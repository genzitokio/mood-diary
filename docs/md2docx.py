"""
Конвертер report.md → report.docx без pandoc.
Парсит markdown через python-markdown в HTML, затем переводит ключевые
HTML-теги в форматированные параграфы python-docx.

Достаточно для итогового академического отчёта:
- заголовки h1..h3 → Heading 1..3
- p, ul, ol → Normal + bullet/number списки
- table → docx-таблица
- code, pre → моноширинный шрифт
- strong/em → bold/italic inline
"""

from __future__ import annotations

import re
import sys
from pathlib import Path
from xml.etree import ElementTree as ET

import markdown
from docx import Document
from docx.enum.table import WD_ALIGN_VERTICAL
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor


HERE = Path(__file__).resolve().parent
SRC = HERE / "report.md"
DST = HERE / "report.docx"


def set_cell_border(cell):
    tc_pr = cell._tc.get_or_add_tcPr()
    tc_borders = ET.SubElement(tc_pr, qn("w:tcBorders"))
    for edge in ("top", "left", "bottom", "right"):
        b = ET.SubElement(tc_borders, qn(f"w:{edge}"))
        b.set(qn("w:val"), "single")
        b.set(qn("w:sz"), "4")
        b.set(qn("w:color"), "808080")


def add_runs_from_inline(paragraph, element):
    """Рекурсивно добавляет runs из inline-элементов (b/i/code/a/text)."""
    if element.text:
        paragraph.add_run(element.text)
    for child in element:
        tag = child.tag.lower()
        if tag in ("strong", "b"):
            r = paragraph.add_run(child.text or "")
            r.bold = True
            for sub in child:
                add_runs_from_inline(paragraph, sub)
        elif tag in ("em", "i"):
            r = paragraph.add_run(child.text or "")
            r.italic = True
        elif tag == "code":
            r = paragraph.add_run(child.text or "")
            r.font.name = "Consolas"
            r.font.size = Pt(10)
        elif tag == "a":
            r = paragraph.add_run(child.text or "")
            r.font.color.rgb = RGBColor(0x10, 0x6E, 0xBE)
            r.font.underline = True
        elif tag == "br":
            paragraph.add_run().add_break()
        else:
            r = paragraph.add_run(child.text or "")
        if child.tail:
            paragraph.add_run(child.tail)


def html_to_docx(html: str, doc: Document) -> None:
    wrapped = f"<root>{html}</root>"
    root = ET.fromstring(wrapped)

    for el in root:
        tag = el.tag.lower()
        text = "".join(el.itertext())

        if tag == "h1":
            p = doc.add_heading(text.strip(), level=1)
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        elif tag == "h2":
            doc.add_heading(text.strip(), level=2)
        elif tag == "h3":
            doc.add_heading(text.strip(), level=3)
        elif tag == "h4":
            doc.add_heading(text.strip(), level=4)
        elif tag == "hr":
            doc.add_paragraph().add_run().add_break()
        elif tag == "p":
            p = doc.add_paragraph()
            add_runs_from_inline(p, el)
        elif tag == "blockquote":
            for child in el:
                p = doc.add_paragraph(style="Intense Quote")
                add_runs_from_inline(p, child)
        elif tag == "ul":
            for li in el.findall("li"):
                p = doc.add_paragraph(style="List Bullet")
                add_runs_from_inline(p, li)
        elif tag == "ol":
            for li in el.findall("li"):
                p = doc.add_paragraph(style="List Number")
                add_runs_from_inline(p, li)
        elif tag == "pre":
            code_el = el.find("code") if el.find("code") is not None else el
            text = "".join(code_el.itertext())
            p = doc.add_paragraph()
            r = p.add_run(text.rstrip())
            r.font.name = "Consolas"
            r.font.size = Pt(9)
        elif tag == "table":
            rows = el.findall(".//tr")
            if not rows:
                continue
            n_cols = max(len(r.findall(".//th")) + len(r.findall(".//td")) for r in rows)
            t = doc.add_table(rows=len(rows), cols=n_cols)
            t.style = "Light Grid Accent 1"
            for r_i, tr in enumerate(rows):
                cells = tr.findall(".//th") + tr.findall(".//td")
                for c_i, cell_el in enumerate(cells):
                    if c_i >= n_cols:
                        continue
                    cell = t.cell(r_i, c_i)
                    cell.vertical_alignment = WD_ALIGN_VERTICAL.TOP
                    para = cell.paragraphs[0]
                    para.text = ""
                    add_runs_from_inline(para, cell_el)
                    if cell_el.tag.lower() == "th":
                        for run in para.runs:
                            run.bold = True
        else:
            # fallback: just dump text
            if text.strip():
                doc.add_paragraph(text.strip())


def post_process_titlepage(doc: Document) -> None:
    """Первые ~12 параграфов до Содержания — это титульник. Центрируем нужные."""
    # титульник заранее сверстан в md через <div align>; в docx эти теги
    # игнорируются, поэтому делаем грубое выравнивание по эвристике первых строк
    for i, p in enumerate(doc.paragraphs[:20]):
        t = p.text.strip()
        if not t:
            continue
        if any(t.startswith(prefix) for prefix in (
            "Министерство", "ФГАОУ", "Институт", "Кафедра",
            "ОТЧЁТ", "на тему:", "«Разработка", "(Кейс 3)",
            "Екатеринбург",
        )):
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        elif t.startswith(("Выполнил:", "Руководитель", "направления", "программа",
                           "Видякин")):
            p.alignment = WD_ALIGN_PARAGRAPH.RIGHT


def setup_styles(doc: Document) -> None:
    style = doc.styles["Normal"]
    style.font.name = "Times New Roman"
    style.font.size = Pt(12)
    pf = style.paragraph_format
    pf.first_line_indent = Cm(1.25)
    pf.line_spacing = 1.5
    pf.space_after = Pt(0)

    for lvl, size in ((1, 16), (2, 14), (3, 13), (4, 12)):
        h = doc.styles[f"Heading {lvl}"]
        h.font.name = "Times New Roman"
        h.font.size = Pt(size)
        h.font.bold = True
        h.font.color.rgb = RGBColor(0, 0, 0)

    # margins ГОСТ-style
    for section in doc.sections:
        section.top_margin = Cm(2.0)
        section.bottom_margin = Cm(2.0)
        section.left_margin = Cm(3.0)
        section.right_margin = Cm(1.5)


def main():
    md_text = SRC.read_text(encoding="utf-8")
    # уберём raw HTML вёрстку титульника (div align/br) — она не нужна в docx
    md_text = re.sub(r"<div[^>]*>|</div>", "", md_text)
    md_text = re.sub(r"<br\s*/?>", "\n", md_text)

    html = markdown.markdown(
        md_text,
        extensions=["tables", "fenced_code", "sane_lists"],
    )

    doc = Document()
    setup_styles(doc)
    html_to_docx(html, doc)
    post_process_titlepage(doc)
    doc.save(DST)
    print(f"OK → {DST}")
    print(f"   {DST.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()
