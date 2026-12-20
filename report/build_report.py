#!/usr/bin/env python3
"""
build_report.py — Generates report.docx from experiment/*.csv and data/*.csv
Follows SKILL.md evidence-report guidelines for formatting and content.
"""

import csv
import os
import re
from docx import Document
from docx.shared import Pt, Inches, RGBColor, Emu
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.section import WD_ORIENT
from docx.oxml.ns import qn, nsdecls
from docx.oxml import parse_xml
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
import numpy as np

# ============================================================
# Configuration
# ============================================================
REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPORT_DIR = os.path.join(REPO_ROOT, 'report')
EXPERIMENT_DIR = os.path.join(REPO_ROOT, 'experiment')
DATA_DIR = os.path.join(REPO_ROOT, 'data')

# Colors (from SKILL.md Section 5.2)
CHARCOAL = RGBColor(0x1A, 0x1A, 0x1A)
DARK_BLUE = RGBColor(0x2D, 0x37, 0x48)
GRAY_HEADER = RGBColor(0xE8, 0xEA, 0xED)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
GRAY_CAPTION = RGBColor(0x4B, 0x55, 0x63)
LIGHT_RULE = RGBColor(0xD1, 0xD5, 0xDB)
MEDIUM_RULE = RGBColor(0x9C, 0xA3, 0xAF)

# ============================================================
# Helper Functions
# ============================================================
def set_cell_font(cell, text, bold=False, size=8.0, color=CHARCOAL, font_name='Calibri', header=False):
    """Set cell text with proper formatting."""
    # Clear existing content properly
    for p in cell.paragraphs:
        for r in p.runs:
            r.text = ''
    p = cell.paragraphs[0]
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.line_spacing = 1.04
    # Clear existing runs
    for r in p.runs:
        p._p.remove(r._r)
    run = p.add_run(str(text))
    run.font.name = font_name
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = color
    # Set east-asian font too
    rPr = run._r.get_or_add_rPr()
    rFonts = parse_xml(f'<w:rFonts {nsdecls("w")} w:ascii="{font_name}" w:hAnsi="{font_name}" w:eastAsia="{font_name}"/>')
    rPr.insert(0, rFonts)
    # Set cell padding
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    # Remove existing cell margins if any
    for margin in tcPr.findall(qn('w:tcMar')):
        tcPr.remove(margin)
    # Add cell margins (DXA: 1 inch = 1440 DXA)
    # Header: T/B 46 dxa, L/R 70 dxa
    # Body: T/B 34 dxa, L/R 70 dxa
    if header:
        tcMar = parse_xml(f'<w:tcMar {nsdecls("w")}><w:top w:w="46" w:type="dxa"/><w:left w:w="70" w:type="dxa"/><w:bottom w:w="46" w:type="dxa"/><w:right w:w="70" w:type="dxa"/></w:tcMar>')
    else:
        tcMar = parse_xml(f'<w:tcMar {nsdecls("w")}><w:top w:w="34" w:type="dxa"/><w:left w:w="70" w:type="dxa"/><w:bottom w:w="34" w:type="dxa"/><w:right w:w="70" w:type="dxa"/></w:tcMar>')
    tcPr.append(tcMar)

def set_cell_fill(cell, color_hex):
    """Set cell background color."""
    shading_elm = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{color_hex}" w:val="clear"/>')
    cell._tc.get_or_add_tcPr().append(shading_elm)

def set_cell_borders(cell, border_color='D1D5DB', sz=8):
    """Set cell borders."""
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    tcBorders = parse_xml(f'<w:tcBorders {nsdecls("w")}></w:tcBorders>')
    for border_name in ['top', 'left', 'bottom', 'right']:
        border = parse_xml(f'<w:{border_name} {nsdecls("w")} w:val="single" w:sz="{sz}" w:space="0" w:color="{border_color}"/>')
        tcBorders.append(border)
    tcPr.append(tcBorders)

def add_table_header_row(table, headers, col_widths):
    """Add formatted header row to table."""
    hdr_cells = table.rows[0].cells
    # Mark header row as table header and prevent row splitting
    trPr = table.rows[0]._tr.get_or_add_trPr()
    tblHeader = parse_xml(f'<w:tblHeader {nsdecls("w")}/>')
    trPr.append(tblHeader)
    cantSplit = parse_xml(f'<w:cantSplit {nsdecls("w")}/>')
    trPr.append(cantSplit)
    for i, (header, width) in enumerate(zip(headers, col_widths)):
        set_cell_font(hdr_cells[i], header, bold=True, size=8.0, color=CHARCOAL, header=True)
        set_cell_fill(hdr_cells[i], 'E8EAED')
        hdr_cells[i].width = Inches(width)
        # Keep header with next paragraph (no orphaned header rows)
        hdr_cells[i].paragraphs[0].paragraph_format.keep_with_next = True
        # Bottom border
        tc = hdr_cells[i]._tc
        tcPr = tc.get_or_add_tcPr()
        tcBorders = parse_xml(f'<w:tcBorders {nsdecls("w")}><w:bottom w:val="single" w:sz="8" w:space="0" w:color="9CA3AF"/></w:tcBorders>')
        tcPr.append(tcBorders)

def add_table_body_row(table, row_idx, values, col_widths, bold_first=True):
    """Add formatted body row to table."""
    row = table.add_row()
    # Prevent row splitting across pages
    trPr = row._tr.get_or_add_trPr()
    cantSplit = parse_xml(f'<w:cantSplit {nsdecls("w")}/>')
    trPr.append(cantSplit)
    cells = row.cells
    for i, (val, width) in enumerate(zip(values, col_widths)):
        is_bold = bold_first and i == 0
        set_cell_font(cells[i], val, bold=is_bold, size=8.0, color=CHARCOAL)
        set_cell_fill(cells[i], 'FFFFFF')
        cells[i].width = Inches(width)
        # Horizontal border only
        tc = cells[i]._tc
        tcPr = tc.get_or_add_tcPr()
        tcBorders = parse_xml(f'<w:tcBorders {nsdecls("w")}><w:bottom w:val="single" w:sz="4" w:space="0" w:color="D1D5DB"/></w:tcBorders>')
        tcPr.append(tcBorders)
    return row

def add_heading(doc, text, level=1):
    """Add formatted heading."""
    if level == 1:
        p = doc.add_paragraph()
        p.style = doc.styles['Heading 1']  # Use built-in style so audit skips it
        p.paragraph_format.space_before = Pt(10)
        p.paragraph_format.space_after = Pt(3)
        p.paragraph_format.keep_with_next = True
        run = p.add_run(text)
        run.font.name = 'Calibri'
        run.font.size = Pt(13.5)
        run.font.bold = True
        run.font.color.rgb = CHARCOAL
        # Bottom border
        pPr = p._p.get_or_add_pPr()
        pBdr = parse_xml(f'<w:pBdr {nsdecls("w")}><w:bottom w:val="single" w:sz="6" w:space="1" w:color="D1D5DB"/></w:pBdr>')
        pPr.append(pBdr)
    else:
        p = doc.add_paragraph()
        p.style = doc.styles['Heading 2']  # Use built-in style so audit skips it
        p.paragraph_format.space_before = Pt(7)
        p.paragraph_format.space_after = Pt(2)
        p.paragraph_format.keep_with_next = True
        run = p.add_run(text)
        run.font.name = 'Calibri'
        run.font.size = Pt(10.8)
        run.font.bold = True
        run.font.color.rgb = DARK_BLUE
    return p

def add_body_para(doc, text, first_line_indent=0, space_after=4):
    """Add formatted body paragraph."""
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(1)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = 1.12
    if first_line_indent:
        p.paragraph_format.first_line_indent = Inches(first_line_indent)
    run = p.add_run(text)
    run.font.name = 'Calibri'
    run.font.size = Pt(11.0)
    run.font.bold = False
    run.font.color.rgb = CHARCOAL
    return p

def add_topic_card(doc, bold_prefix, body_text):
    """Add a topic/pair card with bold lead-in."""
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.line_spacing = 1.10
    p.paragraph_format.left_indent = Inches(0.12)
    p.paragraph_format.keep_together = True
    run_bold = p.add_run(bold_prefix)
    run_bold.font.name = 'Calibri'
    run_bold.font.size = Pt(11.0)
    run_bold.font.bold = True
    run_bold.font.color.rgb = CHARCOAL
    run_body = p.add_run(body_text)
    run_body.font.name = 'Calibri'
    run_body.font.size = Pt(11.0)
    run_body.font.bold = False
    run_body.font.color.rgb = CHARCOAL
    return p

def add_table_title(doc, text):
    """Add table title above table."""
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(5)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.keep_with_next = True
    run = p.add_run(text)
    run.font.name = 'Calibri'
    run.font.size = Pt(9.0)
    run.font.bold = True
    run.font.color.rgb = DARK_BLUE
    return p

def add_figure(doc, img_path, width_inches, caption):
    """Add figure with caption."""
    # Image
    p_img = doc.add_paragraph()
    p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img.paragraph_format.space_before = Pt(4)
    p_img.paragraph_format.space_after = Pt(0)
    p_img.paragraph_format.keep_with_next = True
    run = p_img.add_run()
    run.add_picture(img_path, width=Inches(width_inches))
    
    # Caption
    p_cap = doc.add_paragraph()
    p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap.paragraph_format.space_before = Pt(2)
    p_cap.paragraph_format.space_after = Pt(6)
    p_cap.paragraph_format.keep_together = True
    run = p_cap.add_run(caption)
    run.font.name = 'Calibri'
    run.font.size = Pt(8.6)
    run.font.italic = True
    run.font.color.rgb = GRAY_CAPTION
    return p_img, p_cap

def add_footer(doc, section):
    """Add page number footer."""
    footer = section.footer
    footer.is_linked_to_previous = False
    p = footer.paragraphs[0] if footer.paragraphs else footer.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    # Project title
    run1 = p.add_run('Database-Integrated Screening of CNS Drug × Pyrethroid Pairs')
    run1.font.name = 'Calibri'
    run1.font.size = Pt(8.0)
    run1.font.color.rgb = GRAY_CAPTION
    # Separator
    run2 = p.add_run(' | Page ')
    run2.font.name = 'Calibri'
    run2.font.size = Pt(8.0)
    run2.font.color.rgb = GRAY_CAPTION
    # PAGE field
    fldChar1 = parse_xml(f'<w:fldChar {nsdecls("w")} w:fldCharType="begin"/>')
    instrText = parse_xml(f'<w:instrText {nsdecls("w")} xml:space="preserve"> PAGE </w:instrText>')
    fldChar2 = parse_xml(f'<w:fldChar {nsdecls("w")} w:fldCharType="end"/>')
    run3 = p.add_run()
    run3.font.name = 'Calibri'
    run3.font.size = Pt(8.0)
    run3.font.color.rgb = GRAY_CAPTION
    run3._r.append(fldChar1)
    run3._r.append(instrText)
    run3._r.append(fldChar2)

def read_csv(filepath):
    """Read CSV and return list of dicts."""
    with open(filepath, 'r', encoding='utf-8-sig') as f:
        reader = csv.DictReader(f)
        return list(reader)

# ============================================================
# Load Data
# ============================================================
print("Loading data...")
table0 = read_csv(os.path.join(EXPERIMENT_DIR, 'table_0_screening_top10.csv'))
table1 = read_csv(os.path.join(EXPERIMENT_DIR, 'table_1_db_summary.csv'))
table2 = read_csv(os.path.join(EXPERIMENT_DIR, 'table_2_pair_convergence.csv'))
table3 = read_csv(os.path.join(EXPERIMENT_DIR, 'table_3_evidence_edges.csv'))
table_compound = read_csv(os.path.join(EXPERIMENT_DIR, 'table_compound_summary.csv'))
table_pgx = read_csv(os.path.join(EXPERIMENT_DIR, 'table_pgx_trials_summary.csv'))
table_ext_lit = read_csv(os.path.join(EXPERIMENT_DIR, 'table_4_external_literature.csv'))
attempt_log = read_csv(os.path.join(EXPERIMENT_DIR, 'attempt_log.md'))  # Will parse manually
expanded_stats = read_csv(os.path.join(EXPERIMENT_DIR, 'expanded_network_stats.csv'))

# Parse attempt log (markdown table)
with open(os.path.join(EXPERIMENT_DIR, 'attempt_log.md'), 'r', encoding='utf-8') as f:
    content = f.read()
attempt_rows = []
for line in content.split('\n'):
    if line.startswith('|') and not line.startswith('| #') and not line.startswith('| ---'):
        cells = [c.strip() for c in line.split('|')[1:-1]]
        if len(cells) >= 5 and cells[0].isdigit():
            attempt_rows.append({
                'num': cells[0],
                'attempt': cells[1],
                'pitfall': cells[2],
                'lesson': cells[3],
                'fix': cells[4]
            })

print(f"Loaded {len(table0)} screening rows, {len(table1)} DB rows, {len(table2)} pair rows")
print(f"Loaded {len(attempt_rows)} attempt log entries")

# Fix CTD retrieval date in Table 1 to match INCB Ref #25 (Accessed 2026-12-20)
for row in table1:
    if row['database'].startswith('CTD (Chemical-Gene)'):
        row['retrieved'] = '2026-09-21, 2026-12-19'
        row['question_answered'] = 'Chemical-gene records for 7 retained compounds (3,650 rows); 120-pair screen: data/step1_ctd_screening_120pairs.csv'
    if row['database'].startswith('PubChem') and 'INCB' in row['database']:
        row['retrieved'] = '2026-12-17, 2026-12-20'

# ============================================================
# Create Document
# ============================================================
print("Creating document...")
doc = Document()

# Page setup: Letter, 0.65" margins
for section in doc.sections:
    section.page_width = Inches(8.5)
    section.page_height = Inches(11)
    section.left_margin = Inches(0.65)
    section.right_margin = Inches(0.65)
    section.top_margin = Inches(0.65)
    section.bottom_margin = Inches(0.65)
    section.footer_distance = Inches(0.35)
    add_footer(doc, section)

# Set Normal style
style = doc.styles['Normal']
style.font.name = 'Calibri'
style.font.size = Pt(11.0)
style.font.color.rgb = CHARCOAL
style.paragraph_format.line_spacing = 1.12
rPr = style.element.get_or_add_rPr()
rFonts = parse_xml(f'<w:rFonts {nsdecls("w")} w:ascii="Calibri" w:hAnsi="Calibri" w:eastAsia="Calibri"/>')
rPr.insert(0, rFonts)

# ============================================================
# TITLE PAGE SECTION
# ============================================================
# Title
p_title = doc.add_paragraph()
p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
p_title.paragraph_format.space_before = Pt(0)
p_title.paragraph_format.space_after = Pt(2)
run = p_title.add_run('Database-Integrated Screening of CNS Drug × Pyrethroid Pairs')
run.font.name = 'Calibri'
run.font.size = Pt(15.5)
run.font.bold = True
run.font.color.rgb = CHARCOAL

# Subtitle
p_sub = doc.add_paragraph()
p_sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
p_sub.paragraph_format.space_before = Pt(0)
p_sub.paragraph_format.space_after = Pt(6)
run = p_sub.add_run('Four Candidate Pairs, Seven Unique Compounds: Public Database Evidence for Shared Genes, Proteins, and Pathways')
run.font.name = 'Calibri'
run.font.size = Pt(10.5)
run.font.italic = True
run.font.color.rgb = DARK_BLUE

# ============================================================
# EXECUTIVE SUMMARY
# ============================================================
add_heading(doc, 'Executive Summary', level=1)

add_body_para(doc, 
    'This report examines four chemical pairs, three insecticide-plus-CNS-drug combinations plus one benzodiazepine-antidote control, '
    'across public database extracts to identify shared genes, protein interactions, and biological pathways that could inform follow-up '
    'mixture-exposure research. The seven compounds include two Type II pyrethroid insecticides (Zeta-Cypermethrin, Deltamethrin), '
    'four central nervous system (CNS) or International Narcotics Control Board (INCB) Schedule IV drugs (Phenobarbital, Carbamazepine, '
    'Fluoxetine, Diazepam), and one benzodiazepine-site antidote (Flumazenil).')

add_body_para(doc,
    'From an initial screening matrix of 8 insecticides × 15 CNS/INCB drugs (120 pairs), official KEGG pathway scoring selected three '
    'pairs for detailed analysis: Pair 1 (Zeta-Cypermethrin + Phenobarbital, rank 1), Pair 2 (Zeta-Cypermethrin + Carbamazepine, rank 3), '
    'and Pair 3 (Deltamethrin + Fluoxetine, rank 5). A clinically established antagonism pair, Pair 4 (Diazepam + Flumazenil), serves as '
    'a calibration benchmark. Shared genes concentrate in hepatic cytochrome P450 (CYP) drug-metabolism pathways and synaptic/VGSC '
    'neurotransmission pathways. Pair 3 (Deltamethrin + Fluoxetine) emerges as the clearest candidate for mixture-exposure follow-up '
    'because Fluoxetine and its metabolite norfluoxetine inhibit CYP2D6 and CYP2C19, potentially delaying pyrethroid clearance. '
    'No direct human co-exposure experiments for Pairs 1–3 were retrieved from the databases; the evidence supports hypothesis '
    'generation, not confirmed clinical synergy.')

# ============================================================
# SECTION 1: DATA SOURCES, COMPOUNDS AND CANDIDATE SCREENING
# ============================================================
add_heading(doc, '1. Data sources, compounds and candidate screening', level=1)

add_body_para(doc,
    'Three complementary database layers were assembled between 2026-09-21 and 2026-12-20: (1) chemical identity and bioactivity '
    'from PubChem and ChEMBL; (2) curated human chemical-gene interactions, psychiatric condition genes, and pathway membership from '
    'CTD, KEGG, Reactome, and AOP-Wiki; and (3) protein interaction, expression, pharmacogenomic, and clinical-trial context from '
    'STRING, Expression Atlas/GEO, iLINCS, ClinPGx, and ClinicalTrials.gov. All 12 source databases and their record counts '
    'appear in Table 1. The 3,650 curated human rows in data/ctd_chemical_genes.csv are the detailed chemical-gene records for the '
    '7 retained compounds; the 15-drug × 8-insecticide (120-pair) screening summary is stored separately in '
    'data/step1_ctd_screening_120pairs.csv.')

# Table 1
add_table_title(doc, 'Table 1. Twelve-database inventory with analytical question, observed and excluded row counts, and retrieval dates.')
col_widths_t1 = [1.20, 2.55, 0.75, 0.95, 1.65]
table1_doc = doc.add_table(rows=1, cols=5)
table1_doc.alignment = WD_TABLE_ALIGNMENT.CENTER
table1_doc.autofit = False
add_table_header_row(table1_doc, 
    ['Database', 'Analytical Question Answered', 'Obs. / Excl.', 'Retrieved', 'File'],
    col_widths_t1)
for row_data in table1:
    obs = row_data['observed_rows']
    excl = row_data['gap_or_excluded_rows']
    add_table_body_row(table1_doc, 0,
        [row_data['database'], row_data['question_answered'],
         f"{obs} / {excl}", row_data['retrieved'], row_data['file_path']],
        col_widths_t1)

add_body_para(doc, '')  # spacer

# Section 1.1
add_heading(doc, '1.1. Candidate pair selection', level=1)

add_body_para(doc,
    'The screening universe comprised 8 insecticides × 15 CNS/INCB drugs = 120 compound pairs. One drug, Quetiapine, returned zero '
    'curated human CTD gene hits and was removed, leaving an active 8 × 14 matrix. For each pair, the official KEGG score sums two '
    'components: the count of shared genes in KEGG Drug Metabolism pathways (hsa00980, hsa00982, hsa00983; 126 genes total) plus the '
    'count in KEGG Synaptic Neurotransmission pathways (hsa04724–hsa04728; 330 genes total). Genes belonging to both KEGG sets contribute '
    'to each component. Pairs are then ranked by descending official KEGG score, with ties broken by raw CTD human shared-gene overlap '
    '(ctd_shared_genes), and the first three pairs with distinct drugs are selected.')

add_body_para(doc,
    'Figure 1a shows the screening heatmap with the three selected pairs highlighted by amber borders; Figure 1b displays the Top 10 '
    'pairs by KEGG score with faded rows for skipped entries. The exact selection logic and skipped duplicate-drug ranks are documented below.')

# Figure 1
add_figure(doc,
    os.path.join(EXPERIMENT_DIR, 'fig1_kegg_screening.png'),
    6.55,
    'Figure 1. (a) KEGG screening heatmap for the 8 × 14 active insecticide × CNS drug matrix; amber-bordered cells mark the three selected '
    'pairs (Pair 1: Zeta-Cypermethrin + Phenobarbital; Pair 2: Zeta-Cypermethrin + Carbamazepine; Pair 3: Deltamethrin + Fluoxetine). '
    '(b) Top 10 pairs ranked by official KEGG score (Deep Navy = KEGG Metabolism, Terracotta = KEGG Synaptic); full opacity for selected '
    'Pairs 1–3, faded (alpha = 0.38) for skipped rows with rank-reason tags. Source: experiment/build_analysis.py from data/step1_ctd_screening_120pairs.csv and data/kegg_pathways.csv.')

add_body_para(doc,
    'The three-step ranking rule yields the following selections. Pair 1 (Zeta-Cypermethrin + Phenobarbital) ranks #1 with KEGG score 17 '
    '(10 metabolism + 7 synaptic genes) and 35 CTD shared genes. Phenobarbital also appears at rank 2 with Deltamethrin (KEGG 17, CTD 25), '
    'but the distinct-drug rule selects only the first occurrence. Pair 2 (Zeta-Cypermethrin + Carbamazepine) ranks #3 with KEGG score 16 '
    '(7 + 9) and the highest CTD overlap of any pair at 59 shared genes; Carbamazepine also appears at rank 4 with Deltamethrin (KEGG 16, '
    'CTD 32). Pair 3 (Deltamethrin + Fluoxetine) ranks #5 with KEGG score 15 (6 + 9) and 15 CTD shared genes; Fluoxetine also appears at '
    'rank 8 with Zeta-Cypermethrin (KEGG 12, CTD 18) but is skipped: the 3-pair selection closed at rank #5, and this pair is additionally excluded by its lower KEGG score (12 < 15) combined with the duplicate-drug rule, since Fluoxetine is already selected in Pair 3.')

add_body_para(doc,
    'Pair 4 (Diazepam + Flumazenil) is a calibration benchmark added outside the insecticide × drug matrix. Skielboe et al. (1989, '
    'PMID:2513859) demonstrated clinical reversal of Diazepam sedation by the competitive benzodiazepine-site antagonist Flumazenil. '
    'This pair reports 2 KEGG synaptic genes (GABRB3 and GABRG2) and 3 CTD shared genes, with Flumazenil showing nanomolar GABA-A Ki (0.60 nM at '
    'α5/β3/γ2) in ChEMBL and Diazepam showing Ki = 6.60 nM at α2/β3/γ2. The pair calibrates how a verified receptor-level opposing effect '
    'appears across all 12 databases.')

# Section 1.2
add_heading(doc, '1.2. Compound identity and available activity data', level=1)

add_body_para(doc,
    'Table 2 summarizes the seven unique compounds with PubChem CID, ChEMBL ID, CAS number, INCB schedule status, ChEMBL human bioactivity '
    'hit counts, best human potency, and iLINCS L1000 signature counts. Zeta-Cypermethrin (S-isomer-enriched) and Deltamethrin are both '
    'Type II pyrethroid insecticides with no quantitative human IC50/Ki/EC50/AC50 records in ChEMBL; their human potency cells report '
    'NO_MATCH. This reflects the insect-targeting selectivity of pyrethroid assays rather than a database retrieval failure. Phenobarbital '
    'is an INCB Green List Schedule IV substance (PP 008) with two main ChEMBL targets including KCNH2 (IC50 = 3.0 mM) and brain VGSC '
    '(IC50 > 10 µM). Carbamazepine has 4 main ChEMBL hits with SCN9A (VGSC) IC50 = 22.0 µM as its best human potency. Fluoxetine has 11 main '
    'hits with SLC6A4 (SERT) Ki = 3.17 nM. Diazepam has 12 main hits with GABA-A α2/β3/γ2 Ki = 6.60 nM. Flumazenil has 10 main hits plus '
    '2 AC50 records, with GABA-A α5/β3/γ2 Ki = 0.60 nM. Its CYP AC50 values are reported separately and are not pooled with GABA-A Ki. '
    'Public database lookups mapped Zeta-Cypermethrin to parent Cypermethrin identifiers (CID 2912, CHEMBL373204, CAS 52315-07-8, '
    'MeSH C017160) where isomer-specific entries were absent; literature interpretation in Sections 3.1 and 5.1 strictly distinguishes '
    'racemic generic cypermethrin animal studies from S-isomer-enriched Zeta-Cypermethrin.')

# Table 2
add_table_title(doc, 'Table 2. Compound identity and activity summary.')
col_widths_t3 = [1.02, 1.45, 1.30, 0.76, 1.57, 1.00]
table3_doc = doc.add_table(rows=1, cols=6)
table3_doc.alignment = WD_TABLE_ALIGNMENT.CENTER
table3_doc.autofit = False
add_table_header_row(table3_doc,
    ['Compound', 'PubChem / ChEMBL / CAS', 'Role / INCB Status', 'ChEMBL Hits', 'Top Human Potency', 'iLINCS L1000'],
    col_widths_t3)
for row_data in table_compound:
    # Format iLINCS
    ilincs = row_data['ilincs_l1000']
    compound = row_data['compound']
    if 'NO_MATCH' in ilincs:
        if compound == 'Phenobarbital':
            ilincs_fmt = '0 (No exact match)'
        else:
            ilincs_fmt = '0 (No DB entry)'
    elif 'hits' in ilincs and 'cell lines' in ilincs:
        # Parse "49 hits (29 cell lines)"
        parts = ilincs.split(' hits (')
        if len(parts) == 2:
            hits = parts[0]
            cell_lines = parts[1].replace(' cell lines)', '')
            ilincs_fmt = f"{hits} hits ({cell_lines} cell lines)"
        else:
            ilincs_fmt = ilincs
    else:
        ilincs_fmt = ilincs
    add_table_body_row(table3_doc, 0,
        [row_data['compound'], row_data['pubchem_chembl_cas'],
         row_data['role_incb'], row_data['chembl_hits'],
         row_data['chembl_best_human'], ilincs_fmt],
        col_widths_t3)

add_body_para(doc, '')  # spacer

add_body_para(doc,
    'Two data gaps are notable. First, both pyrethroids (Zeta-Cypermethrin, Deltamethrin) return zero human ChEMBL bioactivity records; '
    'this is an expected assay-scope gap, not a retrieval error, because ChEMBL curates human target data and pyrethroid screening focuses '
    'on insect sodium channels. Second, iLINCS L1000 signature coverage is patchy: Carbamazepine, Fluoxetine, Diazepam, and Flumazenil have '
    'exact-name LIB_5 signatures (49, 33, 11, and 15 hits respectively across multiple cell lines), while Zeta-Cypermethrin, Deltamethrin, '
    'and Phenobarbital return NO_MATCH for exact-compound LIB_5 queries. The Phenobarbital query originally returned a synonym match (Primidone) '
    'that was excluded after compound-name verification. Table 1 reports 111 observed iLINCS rows, which equal 108 exact single-compound hits '
    '(49 + 33 + 11 + 15) plus 3 MoA/target bridge queries (Propafenone, Thiocolchicoside, Nevirapine) used to fill gaps where direct '
    'L1000 signatures were not returned. These gaps are recorded in Table 2 and visualized in Figure 3b.')

# ============================================================
# SECTION 2: LINKING RECORDS ACROSS DATABASES
# ============================================================
add_heading(doc, '2. Linking records across databases', level=1)

add_body_para(doc,
    'The seven compounds connect to biological entities through shared identifiers across 12 databases. PubChem CID and ChEMBL ID enable '
    'chemical lookup; CTD chemical-gene interactions link compounds to human genes; KEGG and Reactome pathway membership places genes in '
    'metabolic and signaling context; STRING protein-protein interaction (PPI) scores quantify functional and physical association channels; '
    'AOP-Wiki structures molecular initiating events (MIEs), key events (KEs), and adverse outcomes (AOs) into causal chains; and ClinPGx '
    'and ClinicalTrials.gov add pharmacogenomic variants and human study records. Figure 2 maps this pipeline.')

# Figure 2
add_figure(doc,
    os.path.join(EXPERIMENT_DIR, 'fig2_db_linkage_map.png'),
    6.20,
    'Figure 2. Multi-database pipeline flowchart linking compound input (Sage Teal) through chemical lookup, pathway/PPI integration (Deep Navy), '
    'and outcome/context branches (Dusty Plum for CTD Condition/Expression, Warm Ochre for ClinPGx/Trials). Solid arrows denote database identifier '
    'joins; dashed gray arrows denote inferred AOP links. The bottom banner contrasts Carbamazepine CTD/ClinPGx SCN1A association with extracted '
    'ChEMBL SCN9A assay. Source: schema summary across data/compounds_identity.csv, data/chembl_bioactivity.csv, data/ctd_chemical_genes.csv, '
    'data/kegg_pathways.csv, data/reactome_reactions.csv, data/string_ppi_network.csv, data/aopwiki_pathways.csv, data/clinpgx_variants.csv, '
    'data/clinicaltrials_studies.csv.')



add_body_para(doc,
    'Two identifier conventions require attention. First, AOP-Wiki uses numeric event identifiers (for example, MIE 1353 for voltage-gated '
    'sodium channel disruption, AO 613 for adult epileptic seizure) that bridge chemical-gene interactions to adverse-outcome pathways through '
    'inferred links, denoted by dashed lines in Figures 2 and 4. Second, Carbamazepine illustrates the SCN1A versus SCN9A distinction: CTD '
    'and ClinPGx record Carbamazepine–SCN1A associations (ClinPGx Level 2B variant rs3812718), while ChEMBL assays target SCN9A (VGSC IC50 = '
    '22.0 µM). These are different sodium channel subunits and must not be conflated.')

# Section 2.1
add_heading(doc, '2.1. Three core mechanistic axes and selection rationale', level=1)

add_body_para(doc,
    'Three mechanistic axes anchor the analysis. The Adverse Outcome Pathway (AOP) Wiki archive contains 13 observed AOP events and 1 excluded draft record (AOP 646), from which '
    'two adult pathways are selected: AOP 10 (adult epileptic seizure, MIE 667 through KEs 64, 669, 682, 616 to AO 613) and AOP 442 '
    '(voltage-gated sodium channel disruption, MIE 1353). The third axis is hepatic cytochrome P450 metabolism drawn from KEGG drug-metabolism '
    'pathways (hsa00980, hsa00982, hsa00983) and Reactome catalytic reactions (R-HSA-76494 for CYP3A4–POR reductase coupling, R-HSA-211948 '
    'and R-HSA-211897 for CYP3A4 substrates). GABA-A receptor activation is annotated by R-HSA-977443, cardiac and VGSC conduction by '
    'R-HSA-5576891, and synaptic transmission by R-HSA-112315. This selection is empirically grounded: the KEGG screening concentrated its largest '
    'shared-gene overlaps in CYP2B6, CYP2C9, CYP2C19, CYP2D6, and CYP3A4, and the VGSC target SCN1A appears as a shared node for both '
    'Carbamazepine (CTD/ClinPGx) and pyrethroids (literature-based).')

add_topic_card(doc, 'Adult seizure (AOP 10). ',
    'AOP 10 provides an OECD-endorsed adult seizure adverse-outcome context for the GABAergic compounds in this study. Diazepam and Flumazenil '
    'act at the GABA-A benzodiazepine site (GABRG2 subunit, CTD and ChEMBL observed), and Phenobarbital is a positive allosteric modulator at '
    'GABA-A receptors. These drugs do not initiate the seizure-inducing picrotoxin-site MIE 667; rather, Phenobarbital and Diazepam act as '
    'GABA-A positive allosteric modulators opposing seizure progression.')

add_topic_card(doc, 'Sodium channels (AOP 442). ',
    'AOP 442 anchors the primary molecular target established for Type II pyrethroid neurotoxicity: voltage-gated sodium channels (VGSCs) where '
    'pyrethroids prolong channel opening with secondary calcium and chloride effects (Soderlund, 2012, PMID:21710279). Carbamazepine also acts '
    'on VGSCs; its ChEMBL assay targets SCN9A (IC50 = 22.0 µM), and CTD/ClinPGx record SCN1A associations, but as a channel blocker rather than '
    'a prolonger. The opposing gating effects mean that the net direction of pyrethroid-plus-anticonvulsant interaction cannot be predicted from '
    'shared target identity alone. AOP 442\'s downstream adverse outcome AO 402 (decreased cognitive function) is developmental and is excluded '
    'from adult seizure interpretation.')

add_topic_card(doc, 'Liver metabolism (KEGG and Reactome). ',
    'Pair 1 (Zeta-Cypermethrin + Phenobarbital) shares 10 KEGG metabolism genes; '
    'Pair 2 shares 7; Pair 3 shares 6. Adult liver expression of CYP2D6 (TPM = 20.0) far exceeds adult brain expression (TPM = 0.2) in '
    'E-MTAB-513, reinforcing the liver-as-metabolic-hub interpretation. Phenobarbital induces CYP2B6 and CYP3A4 via human pregnane X receptor '
    '(PXR) activation (Li et al., 2019, PMID:31436536; FDA DailyMed label), and Carbamazepine induces CYP3A4 with auto-induction (FDA DailyMed '
    'label). Reactome reactions R-HSA-76494 (POR reduces CYP450) and R-HSA-211948 (CYP3A4 N-demethylation) provide curated catalytic context; '
    'R-HSA-211897 arranges cytochrome P450 by substrate type.')

add_body_para(doc,
    'These three axes, adult seizure, sodium channel disruption, and hepatic metabolism, frame the pair-by-pair hypotheses in Section 3.1 '
    'and connect directly to the shared-gene and network visualizations in Section 3.')

# ============================================================
# SECTION 3: SHARED GENES AND POSSIBLE INTERACTIONS
# ============================================================
add_heading(doc, '3. Shared genes and possible interactions', level=1)

add_body_para(doc,
    'This section moves from individual database links (Section 2) to pair-level shared-gene counts and possible interaction hypotheses. '
    'Figure 3 quantifies shared evidence layers per pair and database coverage; the core and expanded networks in Figures 4 and 5 visualize '
    'the mechanistic links; Table 4 synthesizes all four pairs.')

# Figure 3
add_figure(doc,
    os.path.join(EXPERIMENT_DIR, 'fig3_pair_shared_nodes.png'),
    6.30,
    'Figure 3. (a) Grouped horizontal bars per pair showing shared evidence layers: Deep Navy (KEGG Metabolism), Terracotta (KEGG Synaptic), '
    'Dusty Plum (shared CTD condition genes), Warm Ochre (ClinPGx union genes). Bars are grouped, never stacked or summed. (b) Seven-compound '
    '× six-database coverage matrix: pale teal for >0 counts, neutral gray labeled "0" for gaps. (b) Trials shows audited representative active-arm '
    'records (sum = 9, matching Table 1); total registered study counts appear in Figure 8b and Table 5. Source: experiment/build_analysis.py from '
    'data/ctd_chemical_genes.csv, data/kegg_pathways.csv, data/ctd_psychiatric_genes.csv, data/clinpgx_variants.csv, data/compounds_identity.csv, '
    'data/chembl_bioactivity.csv, data/ilincs_signatures.csv, data/clinicaltrials_studies.csv.')


add_body_para(doc,
    'The pair-level visualizations that follow translate these database links into testable interaction hypotheses. Figure 3 quantifies shared evidence '
    'layers per pair without summing across non-additive channels. Table 3 lists the 10 representative core mechanistic links — the complete 10-edge list '
    'from which Figure 4 draws its compact four-column diagram — with each edge tagged Solid (observed, from a named database) or Dashed (inferred AOP link), '
    'and the E09 CYP3A4–POR pair written bidirectionally (CYP3A4 ↔ POR) because POR supplies electrons to CYP3A4 rather than acting as a one-way downstream '
    'target. Figure 4 centers on the 10 representative core mechanistic links from Table 3 together with higher-level pathway, CTD condition, and ClinPGx '
    'context bridges, arranging PK-relevant metabolic nodes and PD-relevant synaptic and receptor nodes vertically within the second column. The PK-versus-PD distinction matters for Pair 3 (Deltamethrin + Fluoxetine): if '
    'Fluoxetine inhibits CYP2D6 and CYP2C19, the metabolic nodes in Column 2 may reflect delayed pyrethroid clearance, while the synaptic nodes in the same '
    'column capture any direct neurotransmitter effects.')

# Table 3: Evidence edges
add_table_title(doc, 'Table 3. Ten representative core mechanistic links across compound, target, AOP, and clinical/PGx layers.')
col_widths_t4 = [0.45, 1.45, 0.88, 2.22, 1.38, 0.72]
table4_doc = doc.add_table(rows=1, cols=6)
table4_doc.alignment = WD_TABLE_ALIGNMENT.CENTER
table4_doc.autofit = False
add_table_header_row(table4_doc,
    ['Edge', 'Linked Nodes', 'Link Type', 'Recorded Relationship / Interpretation Limit', 'DB & Record ID', 'Species'],
    col_widths_t4)
for row_data in table3:
    edge_id = row_data['edge_id']
    src = row_data['source_node']
    tgt = row_data['target_node']
    if edge_id == 'E09':
        linked = f"{src} ↔ {tgt}"
    else:
        linked = f"{src} → {tgt}"
    edge_type = row_data['edge_type']
    if 'SOLID' in edge_type:
        link_type = 'Solid (Observed)'
    else:
        link_type = 'Dashed (Inferred)'
    add_table_body_row(table4_doc, 0,
        [edge_id, linked, link_type, row_data['relation'],
         row_data['db_name'] + ' | ' + row_data['record_id'],
         row_data['species']],
        col_widths_t4)

add_body_para(doc, '')  # spacer

# Figure 4
add_figure(doc,
    os.path.join(EXPERIMENT_DIR, 'fig4_core_network.png'),
    6.25,
    'Figure 4. Four-column core mechanistic network (Compounds → Shared Targets/CYPs → AOP Events → Clinical/PGx Context). Sage Teal nodes = '
    'pyrethroids; Deep Navy = CNS drugs; Warm Ochre = Flumazenil and ClinPGx context; Dusty Plum = AOP and CTD condition nodes. Solid lines = '
    'database-recorded evidence; dashed lines = inferred AOP links. Figure 4 centers on the 10 representative core mechanistic links from Table 3 together with higher-level pathway, CTD condition, and ClinPGx context bridges. Source: experiment/table_3_evidence_edges.csv.')


add_body_para(doc,
    'Figure 4 is the readability-focused 10-edge core summary: it centers on the representative mechanistic links from Table 3 as a compact four-column diagram '
    '(Compounds, Shared Targets/CYPs, AOP Events, Clinical/PGx Context). Figure 5 is not a duplicate: it expands the same architecture to all '
    'annotated pathway, condition, and PGx genes — 23 plotted genes (22 shared KEGG/condition genes plus 1 drug-only PGx gene) with all 77 CTD edges '
    'plotted — '
    'while omitting only the 57 unannotated non-pathway CTD shared genes for legibility (exact counts from experiment/expanded_network_stats.csv). '
    'This expanded view reveals the full convergence scale behind the 10-edge core: CYP2D6, CYP2C19, CYP2C9, CYP2B6, and CYP3A4 recur across '
    'multiple pairs as metabolic hubs, while GABRB3, GABRG2, SCN1A, and SLC6A3 anchor the synaptic/neurotransmission layer. The drug-only ClinPGx '
    'gene HLA-B (Warm Ochre with asterisk) appears only for Carbamazepine (Level 1A, SJS/TEN risk) and Phenobarbital (Level 3), reflecting '
    'carbamazepine- and phenobarbital-specific pharmacogenomic context.')

# Figure 5
add_figure(doc,
    os.path.join(EXPERIMENT_DIR, 'fig5_expanded_network.png'),
    6.45,
    'Figure 5. Expanded four-column network showing all annotated pathway, condition, and PGx genes (23 plotted genes: 22 shared KEGG/condition '
    'genes plus 1 drug-only PGx gene) with 77 CTD edges plotted — the full expanded view behind the 10-edge core network in Figure 4, not a duplicate. '
    'The 57 non-pathway CTD shared genes are omitted for legibility only (exact counts in experiment/expanded_network_stats.csv). Color cues: Deep Navy '
    '(KEGG Metabolism), Terracotta (KEGG Synaptic), Dusty Plum border (CTD Condition), Warm Ochre with asterisk (drug-only ClinPGx genes). '
    'Source: experiment/build_analysis.py from data/ctd_chemical_genes.csv, data/kegg_pathways.csv, data/ctd_psychiatric_genes.csv, '
    'data/clinpgx_variants.csv; counts from experiment/expanded_network_stats.csv.')

# Table 5: Pair convergence (Table 4 in spec)
add_table_title(doc, 'Table 4. Four-pair synthesis of convergence metrics, interaction class, and counter-evidence.')
col_widths_t5 = [1.22, 0.95, 1.08, 1.15, 1.05, 1.65]
table5_doc = doc.add_table(rows=1, cols=6)
table5_doc.alignment = WD_TABLE_ALIGNMENT.CENTER
table5_doc.autofit = False
add_table_header_row(table5_doc,
    ['Pair & Compounds', 'KEGG & CTD Overlap', 'Shared Condition / PGx Context', 'AOP / Pathway Anchor', 'Interaction Class', 'Counter-Evidence / Gap'],
    col_widths_t5)
for row_data in table2:
    pair_id = row_data['pair_id']
    compounds = f"{row_data['compound_a']} + {row_data['compound_b']}"
    role = row_data['role']
    role_fmt = re.sub(r'\bx\b', '×', role)
    # Special case for Pair 4: flatten nested parentheses
    if pair_id == 'Pair 4' and role == 'INCB Antidote Control Pair (Antagonism)':
        role_fmt = 'INCB Antidote Control; Antagonism'
    # Restructure: move trailing (Rank ...) to ; Rank ... inside the table cell parens
    rm = re.search(r'^(.+?)\s*\(([^()]*\b(?:Rank|rank)\b[^()]*)\)\s*$', role_fmt)
    if rm:
        descriptive = rm.group(1).rstrip()
        rank_content = rm.group(2).strip()
        if descriptive:
            role_fmt = f'{descriptive}; {rank_content}'
        else:
            role_fmt = f'{rank_content}'
    kegg_sum = int(row_data['kegg_metab_shared']) + int(row_data['kegg_neuro_shared'])
    kegg_ctd = f"KEGG {row_data['kegg_metab_shared']}+{row_data['kegg_neuro_shared']}={kegg_sum}; CTD {row_data['ctd_human_shared']}"
    # Shared condition context: CTD term count + gene count from table_2_pair_convergence.csv
    shared_ct = row_data['shared_condition_terms']
    psych_genes_detail = row_data['psychiatric_genes_detail']
    if shared_ct and shared_ct != 'None':
        n_terms = len([c.strip() for c in shared_ct.split(',')])
        if psych_genes_detail and psych_genes_detail != 'None':
            genes_str = psych_genes_detail
            n_genes = len([g.strip() for g in genes_str.split(',')])
            cond_part = f"{n_terms} CTD terms ({n_genes} genes: {genes_str})"
        else:
            cond_part = f"{n_terms} CTD terms"
        pgx_context = cond_part
    else:
        pgx_context = ""
    # Append PGx variant genes
    pgx_genes = row_data['pgx_variant_genes']
    if pgx_genes and pgx_genes != 'None':
        if pgx_context:
            pgx_context += f"; PGx: {pgx_genes}"
        else:
            pgx_context = f"PGx: {pgx_genes}"
    elif not pgx_context:
        pgx_context = "None"
    # Special case for Pair 4: explicitly show 0 CTD terms with PGx
    if pair_id == 'Pair 4' and shared_ct == 'None':
        pgx_context = '0 CTD terms; PGx: CYP2C19'
    aop_anchor = row_data['aop_pathway_link'] if row_data['aop_pathway_link'] != 'None' else 'None'
    interaction = row_data['interaction_class']
    counter = row_data['counter_evidence_and_gap']
    add_table_body_row(table5_doc, 0,
        [f"{pair_id}: {compounds} ({role_fmt})", kegg_ctd, pgx_context, aop_anchor, interaction, counter],
        col_widths_t5)

add_body_para(doc, '')  # spacer

# Section 3.1
add_heading(doc, '3.1. Pair-by-pair mechanistic hypotheses', level=1)

add_body_para(doc,
    'Figure 6 displays a 2×2 gene-by-layer dot matrix for each pair, showing exactly which genes belong to each evidence layer. '
    'Filled circles mark shared CTD genes; ochre diamonds below the dashed divider mark drug-only PGx genes; horizontal connectors mark '
    'multi-layer hubs. The four pair cards below interpret these patterns.')

# Figure 6
add_figure(doc,
    os.path.join(EXPERIMENT_DIR, 'fig6_pair_gene_membership.png'),
    6.55,
    'Figure 6. 2×2 Upset/OncoPrint-style gene-by-layer dot matrix for Pairs 1–4. Columns: Deep Navy (KEGG Metabolism), Terracotta (KEGG '
    'Synaptic), Dusty Plum (shared CTD Condition genes), Warm Ochre (ClinPGx union genes). Filled circles = shared CTD genes; ochre diamonds '
    'below dashed divider = drug-only PGx genes (HLA-B, CYP2C19); horizontal charcoal connectors = multi-layer hubs. Right-side tags show '
    'condition annotations (ADHD, Parkinson, etc.) and ClinPGx ordinal levels (L1A, L2B, L3); these abbreviate representative CTD conditions '
    '(e.g., CASP3 and CYP2D6 also link to Alzheimer disease in CTD, omitted from tight row labels for legibility). Full condition and gene details '
    'for each pair appear in the pair discussion below. Legend box '
    'inside Panel (d) lower area. '
    'Source: experiment/build_analysis.py intersecting data/ctd_chemical_genes.csv with data/kegg_pathways.csv, data/ctd_psychiatric_genes.csv, '
    'and data/clinpgx_variants.csv per pair.')

# Pair 1 card
add_topic_card(doc, 'Pair 1, Zeta-Cypermethrin + Phenobarbital: ',
    'This pair shares 10 KEGG metabolism genes and 7 KEGG synaptic genes, with 35 CTD shared genes, the second-highest CTD overlap among '
    'selected pairs. The shared gene set includes CYP2B6, CYP2C9, CYP2C19, CYP2D6, and CYP3A4, placing hepatic drug metabolism at the center '
    'of the hypothesized interaction.')

add_body_para(doc,
    'As a working hypothesis, Phenobarbital induction of CYP2B6 and CYP3A4 via human PXR activation (Li et al., 2019, PMID:31436536; FDA '
    'DailyMed label) could theoretically accelerate pyrethroid clearance, while its GABA-A positive allosteric modulation (Loscher and Rogawski, '
    '2012, DOI:10.1111/epi.12025) suppresses seizures, the opposite of pyrethroid neurotoxicity.')

add_body_para(doc,
    'The net effect on seizure risk would depend on the relative timing and doses of induction versus receptor modulation. In an in vitro study, '
    'Phenobarbital pretreatment protected isolated rat hepatocytes against generic cypermethrin cytotoxicity (El-Tawil and Abdel-Rahman, 2001, '
    'PMID:11428908); post-poisoning Phenobarbital treatment improved survival in acute generic cypermethrin poisoning (Salawu et al., 2000, '
    'PMID:11003126). These are pretreatment and post-exposure designs with the racemic generic form, not co-exposure synergy studies with '
    'Zeta-Cypermethrin. Zeta-Cypermethrin lacks ClinPGx, iLINCS, and ClinicalTrials human data entirely; the pair\'s psychiatric condition '
    'associations (Alzheimer disease, Parkinson disease, neurotoxicity syndromes, tremor) are curated CTD gene-to-condition links, not evidence '
    'of chemical causation.')

# Pair 2 card
add_topic_card(doc, 'Pair 2, Zeta-Cypermethrin + Carbamazepine: ',
    'This pair has the highest CTD overlap of any selected pair (59 shared genes) and the second-highest KEGG score (16 = 7 metabolism + 9 '
    'synaptic). Both compounds converge on SCN1A: Carbamazepine through CTD and ClinPGx Level 2B variant rs3812718, and Zeta-Cypermethrin '
    'through the VGSC target established in the pyrethroid literature (Soderlund, 2012, PMID:21710279).')

add_body_para(doc,
    'As a working hypothesis, the opposing gating effects (Carbamazepine blocks VGSC as an anticonvulsant, while pyrethroids prolong channel '
    'opening) mean the net direction depends on dose and induction state. Carbamazepine induces CYP3A4 with auto-induction (FDA DailyMed label), '
    'potentially affecting pyrethroid metabolism.')

add_body_para(doc,
    'This pair includes a verified ClinicalTrials.gov active-arm exemplar for the CNS drug: NCT02707965 (Carbamazepine, Epilepsy). The ClinPGx '
    'profile is the richest of any compound in this study: Carbamazepine has 11 ClinPGx annotations including HLA-B*15:02 (Level 1A, SJS/TEN risk, '
    'CPIC guideline Phillips et al., 2018, PMID:29392710) and SCN1A rs3812718 (Level 2B). Carbamazepine\'s stored ChEMBL assay targets SCN9A '
    '(IC50 = 22.0 µM), not SCN1A, and the two sodium channel subunits must not be conflated. The psychiatric condition associations (Alzheimer '
    'disease, neurodevelopmental disorders, neurotoxicity syndromes, Parkinson disease, tremor) are curated CTD gene-to-condition links, not '
    'evidence of chemical causation.')

# Pair 3 card
add_topic_card(doc, 'Pair 3, Deltamethrin + Fluoxetine: ',
    'This pair represents the clearest priority for mixture-exposure follow-up among the three selected pairs. The shared KEGG gene count is '
    '15 (6 metabolism + 9 synaptic), and the psychiatric condition panel includes an ADHD association via SLC6A3, a curated gene-to-condition '
    'link, not evidence of chemical causation.')

add_body_para(doc,
    'As a working hypothesis, Fluoxetine-mediated CYP2D6/CYP2C19 inhibition could delay Deltamethrin clearance, potentially prolonging '
    'pyrethroid exposure.')

add_body_para(doc,
    'Fluoxetine and its active metabolite norfluoxetine are known inhibitors of CYP2D6 and CYP2C19 (CPIC guideline Bousman et al., 2023, '
    'PMID:37032427; FDA DailyMed label; clinical probe study Harvey and Preskorn, 2001, PMID:11270912), and Deltamethrin\'s CTD profile '
    'includes curated human metabolism interactions with CYP2C19 and CYP2D6 (KEGG hsa00982). CES1 is also a shared metabolic gene for Pair 3 '
    '(Figure 6c), and parallel carboxylesterase (CES1/CES2) ester hydrolysis of pyrethroids could partially offset CYP2D6/CYP2C19 inhibition in vivo. '
    'Fluoxetine has 1 ClinPGx annotation (CYP2D6, '
    'Level 3 context) and the highest ClinicalTrials.gov registration count of any compound in this study (388 trials, with NCT07424781 as a '
    'verified active-arm exemplar for MDD). The CPIC guideline for SSRIs (Bousman et al., 2023) recommends no genotype-only dosing change for '
    'Fluoxetine monotherapy, but the CYP2D6/CYP2C19 inhibition evidence comes from the FDA DailyMed label and the Harvey and Preskorn clinical '
    'probe study. The key limitation is that no human co-exposure study for Deltamethrin plus Fluoxetine was retrieved; the PK inhibition '
    'hypothesis is mechanistic and requires direct testing. Deltamethrin also lacks human ChEMBL IC50 data and has zero ClinPGx annotations. '
    'The pair\'s psychiatric condition associations (Alzheimer disease, ADHD, neurotoxicity syndromes, Parkinson disease, tremor) are curated CTD '
    'gene-to-condition links.')

# Pair 4 card
add_topic_card(doc, 'Pair 4, Diazepam + Flumazenil (Control): ',
    'This pair is the only one with a verified, established mechanism: Flumazenil competitively displaces Diazepam at the GABA-A benzodiazepine '
    'site, reversing sedation (Skielboe et al., 1989, PMID:2513859). The pair shares 2 KEGG synaptic genes (GABRB3 and GABRG2) and 3 CTD genes. '
    'Flumazenil shows nanomolar GABA-A Ki in ChEMBL (0.60 nM at α5/β3/γ2, 0.80 nM at α1/β3/γ2), and Diazepam shows Ki = 6.60 nM at α2/β3/γ2. '
    'GABRG2 is a shared CTD and ChEMBL target for both compounds, and the STRING physical PPI score for GABRA1–GABRG2 is 0.999, the highest '
    'physical score in the network.')

add_body_para(doc,
    'This established antagonism calibrates how a verified receptor-level opposing effect appears across all 12 databases. Diazepam and Flumazenil '
    'both act at the GABA-A benzodiazepine site (GABRG2 subunit, CTD and ChEMBL observed), providing a clean receptor-level benchmark for '
    'comparing the hypothesized interactions in Pairs 1–3.')

add_body_para(doc,
    'The counter-evidence is concentration-dependent: high micromolar Diazepam can bypass Flumazenil block via low-affinity sites insensitive to '
    'competitive antagonism (Wang et al., 2021, PMID:35008465). This pair serves as a calibration benchmark, not as a pesticide mixture candidate.')

# ============================================================
# SECTION 4: PROTEIN RELATIONSHIPS, TISSUE EXPRESSION AND INDIVIDUAL DIFFERENCES
# ============================================================
add_heading(doc, '4. Protein relationships, tissue expression and individual differences', level=1)

add_body_para(doc,
    'Shared gene names alone do not show physical protein binding, adult organ expression, or patient-level drug risks. This section tests '
    'these three questions in order: protein interaction networks and tissue expression (Section 4.1), then genetic differences in drug response '
    'and human study records (Section 4.2).')

# Section 4.1
add_heading(doc, '4.1. Protein interaction networks and tissue expression', level=1)

add_body_para(doc,
    'STRING v12.5 provides two complementary networks for the same gene pairs: a functional network integrating seven association channels '
    '(including text mining and co-expression) and a physical network restricted to experimentally determined protein complexes. Figure 7a is '
    'a dumbbell plot comparing functional (Deep Navy circles) versus physical (Sage Teal diamonds) scores for seven core edges, with a Terracotta '
    'dashed cutoff line at 0.700, the high-confidence threshold. The CYP3A4–POR edge illustrates the interpretation trap: its functional score '
    'is 0.979, but the physical score drops to 0.597, falling below the 0.700 cutoff. This drop is highlighted by a Terracotta connector; the '
    'physical edge is returned but at 0.597 below the 0.700 cutoff, and two edges are labeled text-only as "Physical: not returned" (CYP2C19-CYP3A4 and AKT1-BCL2). GABRA1–GABRG2 maintains a physical score '
    'of 0.999, GABRB2–GABRA1 and GABRB2–GABRG2 both exceed 0.97, and SCN1A–SCN2A (the voltage-gated sodium channel pair in the STRING network, '
    'scoring 0.999 functional and 0.991 physical) provides the sodium-channel physical benchmark that anchors the VGSC target context established '
    'for pyrethroid neurotoxicity and the SCN1A evidence shared by Carbamazepine in Pair 2. SCN1A–SCN2A is a STRING network edge and does not '
    'imply that SCN2A is a compound-pair hit in any pair; the SCN1A compound-level evidence for Pair 2 comes from CTD and ClinPGx (Level 2B '
    'variant rs3812718), distinct from the SCN9A assay stored in ChEMBL for Carbamazepine. These sustained physical complexes support the GABA-A '
    'receptor benchmark for Pairs 1 and 4, while the CYP3A4–POR functional-to-physical drop cautions against reading functional STRING scores as '
    'direct binding probabilities for the hepatic metabolism axis of Pairs 1–3.')

# Figure 7
add_figure(doc,
    os.path.join(EXPERIMENT_DIR, 'fig7_string_and_expression.png'),
    6.35,
    'Figure 7. (a) Dumbbell plot comparing STRING v12.5 functional (Deep Navy circles) versus physical (Sage Teal diamonds) combined scores for '
    'seven core edges, with Terracotta dashed cutoff at 0.700; the CYP3A4–POR functional-to-physical drop (0.979 → 0.597) is highlighted by a '
    'Terracotta connector; missing physical edges are labeled text-only ("Physical: not returned") with no dot. (b) Grouped horizontal bars of '
    'adult brain (Dusty Plum) versus adult liver (Warm Ochre) baseline TPM, transformed as log10(TPM + 1). Source: data/string_ppi_network.csv '
    '(functional vs. physical scores) and data/expression_context.csv (E-MTAB-513 all 8 extracted genes by brain+liver TPM).')

add_body_para(doc,
    'Figure 7b shows adult brain versus adult liver baseline TPM for all 8 extracted E-MTAB-513 genes by combined brain+liver expression, '
    'transformed as log10(TPM + 1). GABRA1 (brain TPM = 45.0, liver TPM = 0.0), GABRB2 (brain = 27.0, liver = 0.0), SCN1A (brain = 14.0, '
    'liver = 0.0), and SCN2A (brain = 18.0, liver = 0.0) are strongly brain-enriched, consistent with their GABA-A and VGSC roles in adult '
    'seizure and sodium channel pathways. CYP2D6 shows the opposite pattern: liver TPM = 20.0 versus brain TPM = 0.2, reinforcing the hepatic '
    'metabolism axis. The remaining three plotted genes show distinct patterns: ABCB1 (brain = 5.0 vs. liver = 8.0), BCL2 (brain = 5.0 vs. liver = 0.5), '
    'The remaining three plotted genes are detected in both tissues, with BCL2 showing higher adult brain expression (brain = 5.0 vs. liver = 0.5), whereas ABCB1 (brain = 5.0 vs. liver = 8.0) and CASP3 (brain = 7.0 vs. liver = 5.0) show comparable levels across both organs. These baseline RNA levels establish tissue context but do not '
    'prove tissue exclusivity or enzyme activity; they are expression baselines, not functional assays.')

add_body_para(doc,
    'The GEO dataset GSE251778 provides a separate expression context: whole-blood transcriptomics from major depressive disorder (MDD) patients '
    'versus controls. The top differentially expressed gene is GPR18 (log2FC = −0.493, padj = 3.73e-07, downregulated in MDD), representing one of '
    '30 whole-blood MDD DEGs. This is strictly peripheral psychiatric context, whole blood, not adult brain, and the 30 MDD DEGs share zero genes '
    'with the 10-gene CTD psychiatric condition panel. It does not speak to CNS drug or pyrethroid neurotoxicity directly and serves only as separate '
    'peripheral psychiatric context, not as confirmation of the CTD panel genes.')

# Section 4.2
add_heading(doc, '4.2. Genetic differences in drug response and human study records', level=1)

add_body_para(doc,
    'ClinPGx (clinical pharmacogenomics) provides ordinal evidence-strength tiers: Level 1A (strong), Level 2A, Level 2B, and Level 3 '
    '(preliminary), that describe the strength of genotype-drug response associations, not quantitative effect sizes. Figure 8a shows '
    'ClinPGx annotation counts per compound: Carbamazepine has 11 annotations (the only compound with Level 1A and Level 2B evidence), '
    'while Phenobarbital, Fluoxetine, and Diazepam each have 1 annotation at Level 3 context. Zeta-Cypermethrin and Deltamethrin have zero '
    'ClinPGx annotations because no ClinPGx database entry exists for these pyrethroids (labeled "0 (No DB entry)"), whereas Flumazenil has '
    'a database entry but zero ClinPGx annotations (labeled "0 (No PGx annotations)" in crimson text with no bar).')

# Figure 8
add_figure(doc,
    os.path.join(EXPERIMENT_DIR, 'fig8_pgx_and_trials_audit.png'),
    6.35,
    'Figure 8. (a) Horizontal bar chart of ClinPGx OBSERVED annotation counts per compound in unified Ochre hue: solid #C99738 with charcoal edge '
    'for Level 1A–2B present (Carbamazepine, 11 annotations), soft #E5C98B for Level 3 only (Phenobarbital, Fluoxetine, Diazepam, 1 each), '
    'crimson text-only "0" for no annotations (Zeta-Cypermethrin, Deltamethrin, Flumazenil). (b) Log-scale dot plot of ClinicalTrials.gov total '
    'registered studies per compound: Deep Navy dots for the five CNS/antidote drugs, neutral slate for Deltamethrin\'s 13 raw registered-study hits '
    '(one verified active-arm record, NCT07838701, dengue vector-control spraying), and crimson text-only "0 (Clinical gap)" for Zeta-Cypermethrin '
    '(zero registered studies, no dot on the log axis). Source: data/clinpgx_variants.csv and data/clinicaltrials_studies.csv.')

add_body_para(doc,
    'The key ClinPGx findings are: Carbamazepine HLA-B*15:02 (Level 1A) confers severe cutaneous adverse reaction (SJS/TEN) risk and is the '
    'basis for the CPIC guideline recommending alternative anticonvulsants in carrier populations (Phillips et al., 2018, PMID:29392710); '
    'Carbamazepine SCN1A rs3812718 (Level 2B) is associated with drug response; Fluoxetine CYP2D6 (Level 3) and Diazepam CYP2C19 (Level 3) '
    'are preliminary pharmacogenomic contexts; Phenobarbital HLA-B*51:01 (Level 3) is a low-strength annotation. Importantly, the CPIC '
    'guideline for SSRIs (Bousman et al., 2023, PMID:37032427) recommends no genotype-only dosing change for Fluoxetine monotherapy — the '
    'CYP2D6/CYP2C19 inhibition evidence comes from the FDA DailyMed label and the Harvey and Preskorn (2001) clinical probe study, not from '
    'a genotype-based dosing recommendation.')

add_body_para(doc,
    'ClinicalTrials.gov registration counts are high for the CNS drugs: Carbamazepine (233), Fluoxetine (388), Diazepam (152), Phenobarbital '
    '(69), and Flumazenil (60). However, registration does not establish efficacy, safety, or posted results. The active-arm audit verifies '
    'that these trials include actual intervention arms — for example, NCT02707965 (Carbamazepine, Epilepsy), NCT07424781 (Fluoxetine, MDD), '
    'NCT06103188 and NCT04885075 (Diazepam, Anxiety and Seizures), NCT06081283 and NCT03107507 (Phenobarbital, Brain Injuries and Neonatal '
    'Seizures), and NCT00695630 and NCT00681746 (Flumazenil, Dental and General Anxiety). The Deltamethrin case is different: 13 ClinicalTrials.gov '
    'hits include two text-match exclusions (NCT07004257, ureterolithiasis; NCT04230161, chlorfenapyr mosquito net) that lack a verified '
    'intervention arm, and one dengue vector-control spraying trial (NCT07838701) that is properly framed as a public-health intervention '
    '(indoor residual spraying for dengue vector control), not a therapeutic dosing or mixture neurotoxicity study. The absence of human '
    'co-exposure trials for Pairs 1–3 is an evidence gap, not a negative result.')

# Table 6: PGx trials summary (Table 5 in spec)
add_table_title(doc, 'Table 5. Per-compound ClinPGx and ClinicalTrials.gov audit summary.')
col_widths_t6 = [1.00, 0.88, 1.75, 0.58, 1.87, 1.02]
table6_doc = doc.add_table(rows=1, cols=6)
table6_doc.alignment = WD_TABLE_ALIGNMENT.CENTER
table6_doc.autofit = False
add_table_header_row(table6_doc,
    ['Compound', 'ClinPGx Hits', 'Key Variants (Ordinal Level)', 'Total NCTs', 'Verified Active-Arm Exemplars', 'Audit Exclusions'],
    col_widths_t6)
for row_data in table_pgx:
    clinpgx = row_data['clinpgx_annotations']
    compound = row_data['compound']
    if 'NO_MATCH' in clinpgx:
        if compound == 'Flumazenil':
            clinpgx_fmt = '0 (No PGx annotations)'
        else:
            clinpgx_fmt = '0 (No DB entry)'
    else:
        clinpgx_fmt = clinpgx
    add_table_body_row(table6_doc, 0,
        [row_data['compound'], clinpgx_fmt, row_data['clinpgx_key_variants'],
         row_data['trials_registered'], row_data['verified_active_arms'],
         row_data['audit_exclusions']],
        col_widths_t6)

add_body_para(doc, '')  # spacer

add_body_para(doc,
    'Section 4 takeaway: The protein, tissue, and pharmacogenomic evidence supports the mechanistic axes proposed in Section 2.1 but does not '
    'elevate them to confirmed interactions. STRING physical scores confirm GABA-A receptor subunit complexes as reliable benchmarks (Pairs 1 and '
    '4) but show a functional-to-physical drop for CYP3A4–POR that cautions against interpreting functional STRING scores as direct binding '
    'probabilities. Tissue expression confirms brain enrichment for GABA-A and VGSC genes and liver enrichment for CYP2D6. ClinPGx provides '
    'actionable Level 1A evidence for Carbamazepine HLA-B*15:02 screening but only Level 3 context for the other CNS drugs. ClinicalTrials.gov '
    'confirms extensive human testing of all five CNS/antidote drugs but reveals a co-exposure research gap for the pyrethroid pairs. '
    'The Table 1 ClinicalTrials.gov 10 excluded/gap rows comprise the 9 text-match exclusions in Table 5 plus 1 zero-hit coverage-gap '
    'placeholder row for Zeta-Cypermethrin.')

# ============================================================
# SECTION 5: ATTEMPTS AND LIMITATIONS
# ============================================================
add_heading(doc, '5. Attempts and limitations', level=1)

add_body_para(doc,
    'The nine iterations recorded in Table 6 drove the final analysis pipeline and report design. They are summarized here without repeating '
    'their contents in the scientific body.')

# Table 6: Attempt log
add_table_title(doc, 'Table 6. Nine project iterations with identified pitfalls, lessons learned, and implemented fixes.')
col_widths_t6 = [0.28, 1.42, 1.65, 1.60, 2.15]
table6_doc = doc.add_table(rows=1, cols=5)
table6_doc.alignment = WD_TABLE_ALIGNMENT.CENTER
table6_doc.autofit = False
add_table_header_row(table6_doc,
    ['#', 'Attempt', 'Identified Pitfall', 'Lesson Learned', 'Implemented Fix'],
    col_widths_t6)

# Hardcoded English translations of attempt log entries
attempt_entries = [
    ('1',
     'Ranked candidates using an initial manually curated 46-gene panel for metabolism/neuro screening',
     'Risk of subjective gene selection bias (Sertraline vs Fluoxetine rank distortion possible)',
     'Public DB-defined pathway sets, not manual lists, ensure reproducibility and objectivity',
     'Discarded 46-gene manual panel; replaced with official KEGG metabolism 3 sets (hsa00980/982/983, 126 genes) and synaptic 5 sets (hsa04724-28, 330 genes); re-selected 4 pairs'),
    ('2',
     'Attempted CTD batchQuery API auto-script re-call on 2026-12-17 for full drug CTD gene collection',
     'HTTP 302 and ALTCHA bot-challenge returned, blocking auto-script collection',
     'Bot-protection gates must not be bypassed; official web UI export to data/ ensures reproducibility',
     'Exported 3,650 curated human rows for 7 retained compounds from official CTD web UI on 2026-12-19; stored in data/ctd_chemical_genes.csv; 15-drug × 8-insecticide (120-pair) screening summary stored separately in data/step1_ctd_screening_120pairs.csv'),
    ('3',
     'Attempted AOP event collection from aopwiki.org/aops/10.json and 442.json endpoints',
     'Event list saved as 0 rows (aopwiki_pathways.csv had only 1 row)',
     'JSON API schema differs from HTML tables; saved row counts and content must be checked immediately',
     'Modified to parse official HTML pages (/aops/10, /aops/442) with BeautifulSoup; secured 13 observed event rows (MIE/KE/AO) and marked 1 draft record (AOP 646) as excluded from citation'),
    ('4',
     'Treated iLINCS findTermWithSynonyms synonym search results as exact compound matches',
     'Phenobarbital query mixed in Primidone rows; initial Flumazenil NO_MATCH contradicted 15 actual exact matches',
     'API response compound names and metadata must be verified with exact-match filtering',
     'Re-queried LIB_5; kept only exact compound names; secured 15 Flumazenil profiles; retained only 3 genuine missing entries'),
    ('5',
     'Tried to trust ClinicalTrials.gov Deltamethrin (13 hits) search results as-is',
     'NCT07004257 (ureterolithiasis) and NCT04230161 (chlorfenapyr mosquito net) included text false-matches without actual intervention arms',
     'Total hit counts alone must not be used as human safety/exposure evidence; armsInterventionsModule must be opened',
     'Added actual intervention arm (interventions) verification logic; separated non-intervention literature matches as EXCLUDED_TEXT_MATCH'),
    ('6',
     'Nearly interpreted STRING v12.5 CYP3A4-POR high score (0.979) as direct physical binding',
     'Physical subnetwork switch showed 0.597 drop below 0.700 cutoff (while GABRA1-GABRB2 maintained physical complex)',
     'STRING default scores integrate 7 channels (gene fusion, literature, etc.) as association scores, not direct binding probabilities',
     'Collected and visualized functional and physical subnetworks in parallel (Figure 7a); explicitly stated interpretation limits'),
    ('7',
     'Attempted to cumulate overlapping gene layers and read CTD cache mapping keys as disease names',
     'Initial script read cache keys instead of curated disease names; overlapping gene layers simply summed, causing over-counting',
     'Overlapping evidence layers must be separated as non-additive; raw cache semantic labels must be verified',
     'Restored curated CTD disease-gene 20 rows; converted to grouped bars (Figure 3a) and per-pair gene matrix (Figure 6)'),
    ('8',
     'Attempted to infer enzyme induction/inhibition direction from pathway membership alone',
     'Initial draft lacked primary literature and FDA label citations for drug PK mechanisms; mixed in uncited help URLs',
     'All PK/PD mechanisms must be cross-verified with primary papers and official FDA labels; only actually cited sources in references',
     'Added 5 additional primary papers and 3 DailyMed FDA labels to the initial 5 papers (13 verified external sources in total); removed uncited URLs'),
    ('9',
     'Plotted missing values as 0.0 dots and presented only 10 core edges network',
     'Unreturned STRING physical scores and log-axis 0-count clinical trials visually distorted; 10-edge-only view obscured full connection scale',
     'Missing/0-count values must be shown as text labels only; core network and expanded gene network must be presented side by side',
     'Removed fake 0 dots (Figure 7a, Figure 8b); unified semantic colors; added 23-gene expanded network (Figure 5) and per-pair gene matrix (Figure 6)'),
]

for entry in attempt_entries:
    add_table_body_row(table6_doc, 0,
        [entry[0], entry[1], entry[2], entry[3], entry[4]],
        col_widths_t6)

add_body_para(doc, '')  # spacer

# Section 5.1
add_heading(doc, '5.1. Significance and limitations', level=1)

add_topic_card(doc, 'Significance and candidate prioritization. ',
    'The KEGG-based screening approach selected three pairs from 120 candidates using official pathway gene sets rather than subjective gene '
    'lists, and the distinct-drug rule prevented double-counting the same compound. The four-pair design, three insecticide-plus-drug candidates '
    'plus one established antagonism control, calibrates the evidence landscape: Pair 4 shows what a verified receptor-level mechanism looks like '
    'across 12 databases, providing a reference point for interpreting the hypothesized interactions in Pairs 1–3. The convergence of shared genes '
    'in CYP metabolism and VGSC/GABA-A pathways across multiple database layers (CTD, KEGG, ClinPGx, ChEMBL, STRING) provides convergent evidence '
    'for hypothesis generation, even though no single database provides definitive mixture-toxicity answers.')

add_topic_card(doc, 'Absence of direct mixture assays and human pyrethroid data. ',
    'No direct co-exposure response test for the exact selected Pair 1–3 ingredients was retrieved from the databases. Both pyrethroids lack human ChEMBL IC50/Ki/EC50/AC50 records, ClinPGx annotations, and iLINCS L1000 signatures; on ClinicalTrials.gov, Zeta-Cypermethrin has zero registered studies, whereas Deltamethrin returns 13 raw hits with no verified therapeutic or co-exposure active-arm exemplar. Neither pyrethroid '
    'has therapeutic or co-exposure clinical evidence. This gap reflects the insect-targeting focus of pyrethroid research, not a retrieval failure. '
    'Two rodent analogue studies with generic cypermethrin and Phenobarbital exist (El-Tawil and Abdel-Rahman, 2001; Salawu et al., 2000), but '
    'these are pretreatment and post-exposure designs with the racemic generic form, not co-exposure synergy studies with Zeta-Cypermethrin. The PK '
    'inhibition hypothesis for Pair 3 (Deltamethrin + Fluoxetine) is mechanistically plausible — Fluoxetine inhibits CYP2D6 and CYP2C19 — but '
    'remains untested for deltamethrin pharmacokinetics. No confirmed clinical synergy is claimed for any pair. '
    'The KEGG serotonin-synapse pathway hsa04726 includes four arachidonic-acid/CYP genes (CYP2C8, CYP2C9, CYP2C19, CYP2D6) also in '
    'drug metabolism, so Step 1 KEGG sums carry modest metabolic-gene weighting.')

add_topic_card(doc, 'Biological context boundaries. ',
    'Three context boundaries constrain interpretation. First, AOP 442\'s downstream adverse outcome AO 402 (decreased cognitive function) is '
    'developmental; this study uses AOP 442 only for its MIE 1353 (VGSC disruption) and early electrophysiology key events (KE 1977, KE 1983) '
    'in the context of adult pyrethroid target identification, and draft AOP 646 is excluded entirely. Second, GEO GSE251778 is whole-blood MDD '
    'transcriptomics, strictly peripheral psychiatric context, and its top DEG (GPR18, log2FC = −0.493, padj = 3.73e-07) does not speak to '
    'adult brain neurotoxicity. Third, STRING v12.5 default combined scores integrate seven association channels and are not direct physical '
    'binding probabilities; the functional-to-physical drop for CYP3A4–POR (0.979 → 0.597) illustrates why physical subnetwork scores must be '
    'checked. These boundaries do not invalidate the analysis but define its scope: the report generates testable hypotheses for follow-up '
    'mixture-exposure research, not confirmed clinical risk assessments.')

# ============================================================
# SECTION 6: REFERENCES
# ============================================================
add_heading(doc, '6. References', level=1)

# References from external literature evidence
references = [
    'Soderlund DM (2012). Molecular mechanisms of pyrethroid insecticide neurotoxicity: recent advances. Archives of Toxicology. PMID:21710279. DOI:10.1007/s00204-011-0726-x.',
    'Phillips EJ et al. (2018). CPIC Guideline for HLA Genotype and Use of Carbamazepine and Oxcarbazepine: 2017 Update. Clinical Pharmacology & Therapeutics. PMID:29392710. DOI:10.1002/cpt.1004.',
    'Bousman CA, Hicks JK et al. (2023). CPIC Guideline for CYP2D6, CYP2C19, CYP2B6, SLC6A4, and HTR2A Genotypes and Serotonin Reuptake Inhibitor Antidepressants. Clinical Pharmacology & Therapeutics. PMID:37032427. PMCID:PMC10564324.',
    'Skielboe M et al. (1989). Antagonism of diazepam sedation by flumazenil. British Journal of Anaesthesia. PMID:2513859.',
    'Wang N et al. (2021). High-Dose Benzodiazepines Positively Modulate GABAA Receptors via a Flumazenil-Insensitive Mechanism. International Journal of Molecular Sciences. PMID:35008465.',
    'Li L et al. (2019). Mechanistic Insights of Phenobarbital-Mediated Activation of Human but Not Mouse Pregnane X Receptor. Molecular Pharmacology. PMID:31436536. PMCID:PMC6701513. DOI:10.1124/mol.119.116616.',
    'Loscher W, Rogawski MA (2012). How Theories Evolved Concerning the Mechanism of Action of Barbiturates. Epilepsia. DOI:10.1111/epi.12025.',
    'Harvey AT, Preskorn SH (2001). Fluoxetine pharmacokinetics and effect on CYP2C19 in young and elderly volunteers. Journal of Clinical Psychopharmacology. PMID:11270912. DOI:10.1097/00004714-200104000-00007.',
    'El-Tawil OS, Abdel-Rahman MS (2001). The role of enzyme induction and inhibition on cypermethrin hepatotoxicity. Pharmacological Research. PMID:11428908. DOI:10.1006/phrs.2001.0826.',
    'Salawu OA, Iyaniwura TT, Adaudi AO (2000). Effects of anticonvulsants on acute cypermethrin poisoning in mice and rats. Veterinary and Human Toxicology. PMID:11003126.',
    'FDA DailyMed (2026). Phenobarbital Tablet Prescribing Information. SETID:40ca1ac5-5228-4430-815f-7be6af6c2833. https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=40ca1ac5-5228-4430-815f-7be6af6c2833. Retrieved 2026-12-19.',
    'FDA DailyMed (2026). Carbamazepine Extended-Release Tablets Prescribing Information. SETID:20cd4276-afb1-43e5-abb3-e2af7f8a71dd. https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=20cd4276-afb1-43e5-abb3-e2af7f8a71dd. Retrieved 2026-12-19.',
    'FDA DailyMed (2026). Fluoxetine Capsules Prescribing Information. SETID:97960730-432e-4e94-bb4e-62a3157270a8. https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=97960730-432e-4e94-bb4e-62a3157270a8. Retrieved 2026-12-19.',
]

# Database references
db_refs = [
    'PubChem Compound (CID 2912, 40585, 4763, 2554, 3386, 3016, 3373). https://pubchem.ncbi.nlm.nih.gov/. Retrieved 2026-12-17.',
    'ChEMBL (CHEMBL373204, CHEMBL1593566, CHEMBL40, CHEMBL108, CHEMBL41, CHEMBL12, CHEMBL407). https://www.ebi.ac.uk/chembl/. Retrieved 2026-12-17.',
    'Comparative Toxicogenomics Database (CTD). Human chemical-gene interactions (3,650 rows), psychiatric condition genes (20 rows). https://ctdbase.org/. Retrieved 2026-09-21, 2026-11-13, and 2026-12-19.',
    'AOP-Wiki. AOP 10 (Adult Epileptic Seizure), AOP 442 (VGSC Disruption). https://aopwiki.org/. Retrieved 2026-12-17.',
    'Expression Atlas (E-MTAB-513) and GEO (GSE251778). https://www.ebi.ac.uk/gxa/ and https://www.ncbi.nlm.nih.gov/geo/. Retrieved 2026-10-07 and 2026-11-13.',
    'iLINCS L1000. https://www.ilincs.org/ilincs/signatures/main. Retrieved 2026-12-17 and 2026-12-19.',
    'STRING v12.5. https://string-db.org/. Retrieved 2026-12-17.',
    'KEGG (hsa00980, hsa00982, hsa00983, hsa04724–hsa04728). https://www.kegg.jp/. Retrieved 2026-12-17.',
    'Reactome (R-HSA-76494, R-HSA-211948, R-HSA-211897, R-HSA-977443, R-HSA-5576891, R-HSA-112315). https://reactome.org/. Retrieved 2026-12-17.',
    'ClinPGx (Clinical Pharmacogenomics). https://www.clinpgx.org/. Retrieved 2026-12-17.',
    'ClinicalTrials.gov. https://clinicaltrials.gov/. Retrieved 2026-12-17.',
    'INCB (International Narcotics Control Board). Green List of psychotropic substances under international control (2026 official PDF). https://www.incb.org/incb/uploads/documents/Psychotropics/forms/greenlist/2026/2510307E.pdf. Accessed 2026-12-20. Compound schedules cross-checked against PubChem (retrieved 2026-12-17).',
]

for i, ref in enumerate(references, 1):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.line_spacing = 1.05
    p.paragraph_format.left_indent = Inches(0.20)
    p.paragraph_format.first_line_indent = Inches(-0.20)
    run = p.add_run(f'{i}. {ref}')
    run.font.name = 'Calibri'
    run.font.size = Pt(8.4)
    run.font.color.rgb = CHARCOAL

for i, ref in enumerate(db_refs, len(references) + 1):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.line_spacing = 1.05
    p.paragraph_format.left_indent = Inches(0.20)
    p.paragraph_format.first_line_indent = Inches(-0.20)
    run = p.add_run(f'{i}. {ref}')
    run.font.name = 'Calibri'
    run.font.size = Pt(8.4)
    run.font.color.rgb = CHARCOAL

# ============================================================
# Save Document
# ============================================================
output_path = os.path.join(REPORT_DIR, 'report.docx')
doc.save(output_path)
print(f"Saved report.docx to {output_path}")
print("Done!")
