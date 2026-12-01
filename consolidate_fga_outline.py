from pathlib import Path
import re
from docx import Document
from docx.shared import Pt, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH

PLAN = Path(r"C:\ANGEL\Personal\Articles\FGA\PLAN.md")
OUTLINE = Path(r"C:\ANGEL\Personal\Articles\FGA\Series Outline.docx")
INDEX = Path(r"C:\ANGEL\Personal\Articles\FGA\Index.docx")
OUT = Path(r"C:\ANGEL\Personal\Articles\FGA\FGA Master Outline Updated.docx")

def add_md(doc, text):
    for raw in text.splitlines():
        line = raw.rstrip()
        if not line:
            doc.add_paragraph()
            continue
        if line.startswith('### '):
            doc.add_heading(line[4:], level=3)
        elif line.startswith('## '):
            doc.add_heading(line[3:], level=2)
        elif line.startswith('# '):
            doc.add_heading(line[2:], level=1)
        elif line.startswith('- '):
            doc.add_paragraph(line[2:], style='List Bullet')
        elif line.startswith('> '):
            p = doc.add_paragraph(line[2:])
            p.style = 'Intense Quote'
        else:
            doc.add_paragraph(line)

def shifted(text):
    def repl(m):
        n = int(m.group(1))
        return f'FGA {n+1:02d}' if n >= 8 else m.group(0)
    text = re.sub(r'FGA\s+(\d{2})', repl, text)
    text = text.replace('FGA 08–11', 'FGA 09–12').replace('FGA 12–14', 'FGA 13–15').replace('FGA 15–19', 'FGA 16–20')
    text = text.replace('FGA 08-11', 'FGA 09-12').replace('FGA 12-14', 'FGA 13-15').replace('FGA 15-19', 'FGA 16-20')
    return text

def add_new_article(doc):
    doc.add_heading('FGA 08 — The World Around the Case', level=2)
    doc.add_paragraph('New article inserted after FGA 07. Existing FGA 08–19 articles move forward by one number.')
    doc.add_paragraph('Purpose: define the narrative and sensory layer that surrounds the investigation without making atmosphere a dependency for understanding or completing the case.')
    sections = {
        'Opening and closing comics': [
            'Design the opening comic as briefing, stakes and investigative invitation.',
            'Design the closing comic as consequence, verdict and emotional closure.',
            'Use transcripts, skip controls and text equivalents for every panel.',
            'Keep the comic presentation reusable across all cases and endings.'
        ],
        'Radio and diegetic context': [
            'Use radio as atmosphere and world-building, not as the only place where clues appear.',
            'Separate fictional broadcasts from historical context and case truth.',
            'Support interruption, mute, replay and transcript behavior.'
        ],
        'Music and sound effects': [
            'Define functional music states for menu, difficulty, investigation, evaluation and each ending.',
            'Define effects for folders, clue discovery, identity links, commands, credit changes, save, submission and verdicts.',
            'Use ducking, loop points, loading fallback and restrained sound stacking.'
        ],
        'Voices, accessibility and fallback': [
            'Keep voices optional and limited to opening lines, discoveries, submission and closure.',
            'Provide master, music, voice and effects controls, immediate mute, persistence and reduced-sensory mode.',
            'Guarantee complete playability without audio through text, captions and transcripts.',
            'Document rights, licenses, pronunciation and asset provenance.'
        ],
        'Production and release gate': [
            'Create one manifest for comics, radio, music, effects and voices with version, source, license and approval fields.',
            'Test autoplay, missing files, delayed loading, mute persistence, captions, screen readers, loop seams and asset budgets.',
            'Enable the layer only after accessibility, licensing and fallback approval.'
        ]
    }
    for heading, bullets in sections.items():
        doc.add_heading(heading, level=3)
        for b in bullets:
            doc.add_paragraph(b, style='List Bullet')

def copy_docx_content(doc, src):
    for p in src.paragraphs:
        text = shifted(p.text)
        if text.strip() == 'FGA 09: It’s Alive, but It Does Nothing' or text.strip() == 'FGA 09: It�s Alive, but It Does Nothing':
            pass
        if p.text.strip() == 'FGA 08: Bring Me the Usual Suspects' or p.text.strip().startswith('FGA 08: Bring Me the Usual'):
            add_new_article(doc)
        if not text.strip():
            doc.add_paragraph()
        elif p.style.name.startswith('Heading'):
            level = int(p.style.name.split()[-1]) if p.style.name.split()[-1].isdigit() else 2
            doc.add_heading(text, level=min(level, 3))
        else:
            doc.add_paragraph(text)
    for table in src.tables:
        out = doc.add_table(rows=0, cols=len(table.columns))
        out.style = 'Table Grid'
        for row in table.rows:
            cells = out.add_row().cells
            for i, cell in enumerate(row.cells):
                cells[i].text = cell.text

doc = Document()
sec = doc.sections[0]
sec.top_margin = Inches(0.7); sec.bottom_margin = Inches(0.7)
sec.left_margin = Inches(0.8); sec.right_margin = Inches(0.8)
styles = doc.styles
styles['Normal'].font.name = 'Aptos'; styles['Normal'].font.size = Pt(9.5)
for s in ['Title', 'Heading 1', 'Heading 2', 'Heading 3']:
    styles[s].font.name = 'Aptos Display' if s == 'Title' else 'Aptos'
    styles[s].font.color.rgb = __import__('docx').shared.RGBColor(0, 0, 0)

title = doc.add_paragraph(style='Title')
title.alignment = WD_ALIGN_PARAGRAPH.CENTER
title.add_run('Fraud Graph Arena Master Outline Updated')
doc.add_paragraph('Consolidated editorial outline, index and development plan. This document preserves the distinction between editorial instructions, article content and implementation requirements.')

doc.add_heading('Editorial decision added in this revision', level=1)
doc.add_paragraph('A new article is inserted after FGA 07. The following articles are renumbered from FGA 08–19 to FGA 09–20.')

doc.add_page_break()
doc.add_heading('Part I — Series index and article outline', level=1)
copy_docx_content(doc, Document(OUTLINE))

doc.add_page_break()
doc.add_heading('Part II — Consolidated index document', level=1)
copy_docx_content(doc, Document(INDEX))

doc.add_page_break()
doc.add_heading('Part III — Master development plan', level=1)
add_md(doc, PLAN.read_text(encoding='utf-8'))

doc.save(OUT)
print(OUT)
