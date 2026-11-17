#!/usr/bin/env python3
"""FR : Convertit un document Markdown simple (titres, paragraphes, listes, tableaux, gras, figures,
     blocs de code) en document Word avec la charte du projet (titres bleu marine et bleu, tableaux a
     en-tete bleu clair, numeros de page). Une ligne `[[TOC]]` devient une table des matieres Word,
     mise a jour a l'ouverture ou par le script d'export PDF.
EN : Converts a simple Markdown document (headings, paragraphs, lists, tables, bold, figures, code
     blocks) into a Word document with the project style (navy and blue headings, light-blue table
     headers, page numbers). A `[[TOC]]` line becomes a Word table of contents, refreshed on open or
     by the PDF export script.

Usage : python3 scripts/docs/md2docx.py docs/guide-debutant.md docs/rapport/BADGER-Guide-debutant.docx
"""

import re
import sys
from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

NAVY = RGBColor(0x1F, 0x49, 0x7D)
BLUE = RGBColor(0x2E, 0x74, 0xB5)
GREY = RGBColor(0x59, 0x59, 0x59)
IMAGE_LINE = re.compile(r"^!\[([^\]]*)\]\(([^)]+)\)\s*\.?$")


def shade(cell, fill):
    """FR : Couleur de fond d'une cellule. / EN : Cell background colour."""
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    tc_pr.append(shd)


def shade_paragraph(paragraph, fill):
    """FR : Couleur de fond d'un paragraphe (blocs de code). / EN : Paragraph background (code blocks)."""
    p_pr = paragraph._p.get_or_add_pPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    p_pr.append(shd)


def add_field(paragraph, instruction):
    """FR : Insere un champ Word (TOC, PAGE). / EN : Inserts a Word field (TOC, PAGE)."""
    run = paragraph.add_run()
    begin = OxmlElement("w:fldChar")
    begin.set(qn("w:fldCharType"), "begin")
    begin.set(qn("w:dirty"), "true")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = instruction
    separate = OxmlElement("w:fldChar")
    separate.set(qn("w:fldCharType"), "separate")
    end = OxmlElement("w:fldChar")
    end.set(qn("w:fldCharType"), "end")
    run._r.append(begin)
    run._r.append(instr)
    run._r.append(separate)
    run._r.append(end)


def add_runs(paragraph, text, size=11, bold=False):
    """FR : Gere **gras** et `code`, y compris le code a l'interieur du gras.
    EN : Handles **bold** and `code`, including code inside bold."""
    for part in re.split(r"(\*\*[^*]+\*\*|`[^`]+`)", text):
        if not part:
            continue
        if part.startswith("**"):
            add_runs(paragraph, part[2:-2], size=size, bold=True)
            continue
        if part.startswith("`"):
            run = paragraph.add_run(part[1:-1])
            run.font.name = "Consolas"
        else:
            run = paragraph.add_run(part)
        run.bold = bold
        run.font.size = Pt(size)


def flush_table(doc, rows):
    """FR : Ecrit un tableau Markdown en tableau Word. / EN : Writes a Markdown table as a Word table."""
    if not rows:
        return
    header, body = rows[0], [r for r in rows[1:] if not set("".join(r)) <= set("-:| ")]
    t = doc.add_table(rows=1, cols=len(header))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, h in enumerate(header):
        cell = t.rows[0].cells[i]
        cell.text = ""
        add_runs(cell.paragraphs[0], h, size=10)
        for run in cell.paragraphs[0].runs:
            run.bold = True
        shade(cell, "DDEBF7")
    for r, row in enumerate(body):
        cells = t.add_row().cells
        for i in range(len(header)):
            cells[i].text = ""
            add_runs(cells[i].paragraphs[0], row[i] if i < len(row) else "", size=10)
            if r % 2 == 1:
                shade(cells[i], "F2F7FC")
    doc.add_paragraph()


def add_figure(doc, caption, path):
    """FR : Image centree sur 16 cm puis legende. / EN : Centered 16 cm picture then caption."""
    if not path.exists():
        p = doc.add_paragraph()
        add_runs(p, f"[figure absente / missing figure: {path.name}]")
        return
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.keep_with_next = True
    p.add_run().add_picture(str(path), width=Cm(16))
    c = doc.add_paragraph()
    c.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = c.add_run(caption)
    run.italic = True
    run.font.size = Pt(10)
    run.font.color.rgb = GREY
    c.paragraph_format.space_after = Pt(10)


def add_code(doc, lines):
    """FR : Bloc de code en Consolas sur fond gris clair. / EN : Code block in Consolas on light grey."""
    for line in lines or [""]:
        p = doc.add_paragraph()
        run = p.add_run(line)
        run.font.name = "Consolas"
        run.font.size = Pt(8.5)
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.left_indent = Cm(0.4)
        shade_paragraph(p, "F2F2F2")
    doc.add_paragraph().paragraph_format.space_after = Pt(4)


def style_headings(doc):
    """FR : Styles Titre 1 a 3 aux couleurs du projet (necessaires a la table des matieres).
    EN : Heading 1 to 3 styles in project colours (required by the table of contents)."""
    for level, size, colour in ((1, 18, NAVY), (2, 14, BLUE), (3, 12, BLUE)):
        style = doc.styles[f"Heading {level}"]
        style.font.name = "Calibri"
        style.font.size = Pt(size)
        style.font.bold = True
        style.font.color.rgb = colour
        style.element.rPr.rFonts.set(qn("w:eastAsia"), "Calibri")
        style.paragraph_format.space_before = Pt(18 if level == 1 else 12)
        style.paragraph_format.space_after = Pt(6)
        style.paragraph_format.keep_with_next = True


def add_page_numbers(doc):
    """FR : Numero de page centre en pied de page. / EN : Centered page number in the footer."""
    for section in doc.sections:
        footer = section.footer.paragraphs[0]
        footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
        add_field(footer, "PAGE")
        for run in footer.runs:
            run.font.size = Pt(9)
            run.font.color.rgb = GREY


def convert(src, dst):
    """FR : Conversion complete d'un fichier Markdown. / EN : Full conversion of one Markdown file."""
    src = Path(src)
    doc = Document()
    for section in doc.sections:
        section.left_margin = section.right_margin = Cm(2.2)
        section.top_margin = section.bottom_margin = Cm(2)
    doc.styles["Normal"].font.name = "Calibri"
    doc.styles["Normal"].font.size = Pt(11)
    style_headings(doc)
    add_page_numbers(doc)

    table_rows = []
    paragraph_buffer = []
    code_lines = None
    first_heading = True

    def flush_paragraph():
        if paragraph_buffer:
            p = doc.add_paragraph()
            add_runs(p, " ".join(paragraph_buffer))
            p.paragraph_format.space_after = Pt(6)
            paragraph_buffer.clear()

    for raw in src.read_text(encoding="utf-8").splitlines():
        line = raw.rstrip()
        # FR : bloc de code delimite par ```. / EN : fenced code block.
        if line.startswith("```"):
            flush_paragraph()
            flush_table(doc, table_rows)
            table_rows = []
            if code_lines is None:
                code_lines = []
            else:
                add_code(doc, code_lines)
                code_lines = None
            continue
        if code_lines is not None:
            code_lines.append(raw)
            continue
        if line.startswith("|"):
            flush_paragraph()
            table_rows.append([c.strip() for c in line.strip("|").split("|")])
            continue
        flush_table(doc, table_rows)
        table_rows = []
        if not line.strip():
            flush_paragraph()
            continue
        if line.strip() == "[[TOC]]":
            flush_paragraph()
            p = doc.add_paragraph()
            add_field(p, 'TOC \\o "1-3" \\h \\z \\u')
            continue
        m = IMAGE_LINE.match(line.strip())
        if m:
            flush_paragraph()
            add_figure(doc, m.group(1), (src.parent / m.group(2)).resolve())
            continue
        m = re.match(r"^(#{4,6})\s+(.*)", line)
        if m:
            # FR : titres de niveau 4 a 6 (annexes) : gras, hors table des matieres.
            # EN : level 4 to 6 headings (annexes): bold, outside the table of contents.
            flush_paragraph()
            p = doc.add_paragraph()
            add_runs(p, m.group(2), size=11)
            for run in p.runs:
                run.bold = True
                run.font.color.rgb = BLUE
            p.paragraph_format.space_before = Pt(8)
            p.paragraph_format.keep_with_next = True
            continue
        m = re.match(r"^(#{1,3})\s+(.*)", line)
        if m:
            flush_paragraph()
            level = len(m.group(1))
            p = doc.add_paragraph(style=f"Heading {level}")
            add_runs(p, m.group(2), size={1: 18, 2: 14, 3: 12}[level])
            for run in p.runs:
                run.bold = True
                run.font.color.rgb = NAVY if level == 1 else BLUE
            if level == 1 and not first_heading:
                p.paragraph_format.page_break_before = True
            first_heading = False
            continue
        m = re.match(r"^\s*(\d+)\.\s+(.*)", line)
        if m:
            # FR : liste numerotee ecrite avec son numero (pas de style Word, qui continuerait la
            #      numerotation de la liste precedente). / EN : ordered list written with its own
            #      number (no Word style, which would continue the previous list's numbering).
            flush_paragraph()
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Cm(0.9)
            p.paragraph_format.first_line_indent = Cm(-0.6)
            p.paragraph_format.space_after = Pt(2)
            add_runs(p, f"{m.group(1)}.  {m.group(2)}")
            continue
        m = re.match(r"^\s*[-*]\s+(.*)", line)
        if m:
            flush_paragraph()
            p = doc.add_paragraph(style="List Bullet")
            add_runs(p, m.group(1))
            p.paragraph_format.space_after = Pt(2)
            continue
        paragraph_buffer.append(line.strip())
    flush_paragraph()
    flush_table(doc, table_rows)
    if code_lines is not None:
        add_code(doc, code_lines)
    doc.save(dst)
    print(f"ecrit / written: {dst}")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("usage: md2docx.py <source.md> <cible.docx>")
    convert(sys.argv[1], sys.argv[2])
