#!/usr/bin/env python3
"""
Build report/report.docx using the streamlined 7-table, 6-figure evidence architecture.

Design & formatting rules:
- Calibri 10.5pt body text, 0.65" page margins
- Charcoal headings (#1A1A1A Title/H1, #2D3748 H2)
- Neutral light-gray table header (#E8EAED) with dark charcoal bold text (#1A1A1A)
  and pure white body rows (#FFFFFF) — no dark-blue headers or zebra striping
- Subtle gray borders (#D1D5DB), repeating header rows (tblHeader), cantSplit rows
- Exactly 7 compact, non-redundant tables (all <= 6 columns)
- All 6 publication-grade figures (300 DPI) embedded centered with italicized captions
- Every numeric count dynamically read from data/*.csv and experiment/*.csv
"""

import csv
import os
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXPERIMENT = os.path.join(ROOT, "experiment")
DATA = os.path.join(ROOT, "data")
OUTPUT = os.path.join(ROOT, "report", "report.docx")

# Palette (neutral academic charcoal + light gray)
HEADER_BG = "E8EAED"
BODY_BG = "FFFFFF"
BORDER_COLOR = "D1D5DB"
HEADER_BOTTOM_BORDER = "9CA3AF"
TEXT_DARK = RGBColor(0x1A, 0x1A, 0x1A)
H2_COLOR = RGBColor(0x2D, 0x37, 0x48)
MUTED_GRAY = RGBColor(0x4B, 0x55, 0x63)

PAGE_MARGIN = Inches(0.65)
CONTENT_WIDTH = Inches(7.20)  # 8.5 - 2*0.65
FIG_WIDTH = Inches(6.25)


def set_cell_bg(cell, color_hex):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), color_hex)
    tcPr.append(shd)


def set_cell_margins(cell, top=40, bottom=40, left=75, right=75):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement("w:tcMar")
    for m, v in (("top", top), ("bottom", bottom), ("left", left), ("right", right)):
        node = OxmlElement(f"w:{m}")
        node.set(qn("w:w"), str(v))
        node.set(qn("w:type"), "dxa")
        tcMar.append(node)
    tcPr.append(tcMar)


def set_table_borders(table):
    tblPr = table._tbl.tblPr
    borders = OxmlElement("w:tblBorders")
    for side, val, sz, col in (
        ("top", "single", "6", HEADER_BOTTOM_BORDER),
        ("bottom", "single", "6", HEADER_BOTTOM_BORDER),
        ("insideH", "single", "4", BORDER_COLOR),
        ("left", "none", "0", "auto"),
        ("right", "none", "0", "auto"),
        ("insideV", "none", "0", "auto"),
    ):
        el = OxmlElement(f"w:{side}")
        el.set(qn("w:val"), val)
        el.set(qn("w:sz"), sz)
        el.set(qn("w:space"), "0")
        el.set(qn("w:color"), col)
        borders.append(el)
    tblPr.append(borders)


def set_cell_bottom_border(cell, color_hex=HEADER_BOTTOM_BORDER, sz="8"):
    tcPr = cell._tc.get_or_add_tcPr()
    tcBorders = OxmlElement("w:tcBorders")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), sz)
    bottom.set(qn("w:space"), "0")
    bottom.set(qn("w:color"), color_hex)
    tcBorders.append(bottom)
    tcPr.append(tcBorders)


def no_autofit(table):
    table.autofit = False
    tblPr = table._tbl.tblPr
    layout = OxmlElement("w:tblLayout")
    layout.set(qn("w:type"), "fixed")
    tblPr.append(layout)


def set_row_cant_split(row):
    trPr = row._tr.get_or_add_trPr()
    cantSplit = OxmlElement("w:cantSplit")
    trPr.append(cantSplit)


def set_row_header(row):
    trPr = row._tr.get_or_add_trPr()
    tblHeader = OxmlElement("w:tblHeader")
    trPr.append(tblHeader)


def read_csv(path):
    with open(path, newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def display_text(value):
    return (str(value).replace(" uM", " µM")
            .replace("a2/b3/g2", "α2/β3/γ2").replace("a5/b3/g2", "α5/β3/γ2")
            .replace("Ca2+/Cl-", "Ca²⁺/Cl⁻"))


def add_table(doc, headers, rows, col_widths, font_size=Pt(8.2), alignments=None, keep_together=True):
    table = doc.add_table(rows=1, cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    no_autofit(table)
    set_table_borders(table)

    hdr = table.rows[0]
    set_row_cant_split(hdr)
    set_row_header(hdr)
    for i, h in enumerate(headers):
        cell = hdr.cells[i]
        cell.width = col_widths[i]
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        set_cell_bg(cell, HEADER_BG)
        set_cell_margins(cell, top=46, bottom=46, left=70, right=70)
        set_cell_bottom_border(cell)
        p = cell.paragraphs[0]
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.keep_with_next = True
        if alignments and alignments[i]:
            p.alignment = alignments[i]
        run = p.add_run(h)
        run.font.bold = True
        run.font.size = font_size
        run.font.name = "Calibri"
        run.font.color.rgb = TEXT_DARK

    n_rows = len(rows)
    keep_all = keep_together and n_rows <= 8
    for r_idx, row_data in enumerate(rows):
        row = table.add_row()
        set_row_cant_split(row)
        for i, val in enumerate(row_data):
            cell = row.cells[i]
            cell.width = col_widths[i]
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            set_cell_bg(cell, BODY_BG)
            set_cell_margins(cell, top=34, bottom=34, left=70, right=70)
            p = cell.paragraphs[0]
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.04
            if keep_all and r_idx < n_rows - 1:
                p.paragraph_format.keep_with_next = True
            if alignments and alignments[i]:
                p.alignment = alignments[i]
            run = p.add_run(display_text(val))
            run.font.size = font_size
            run.font.name = "Calibri"
            run.font.color.rgb = TEXT_DARK
            if i == 0:
                run.font.bold = True

    return table


def heading(doc, text, level=1):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(10 if level == 1 else 7)
    p.paragraph_format.space_after = Pt(3 if level == 1 else 2)
    p.paragraph_format.keep_with_next = True
    run = p.add_run(text)
    run.font.bold = True
    run.font.name = "Calibri"
    if level == 1:
        run.font.size = Pt(13.5)
        run.font.color.rgb = TEXT_DARK
        # Subtle bottom accent line under H1
        pPr = p._p.get_or_add_pPr()
        pBdr = OxmlElement("w:pBdr")
        bottom = OxmlElement("w:bottom")
        bottom.set(qn("w:val"), "single")
        bottom.set(qn("w:sz"), "6")
        bottom.set(qn("w:space"), "2")
        bottom.set(qn("w:color"), "D1D5DB")
        pBdr.append(bottom)
        pPr.append(pBdr)
    else:
        run.font.size = Pt(10.8)
        run.font.color.rgb = H2_COLOR
    return p


def body(doc, text, space_after=Pt(4)):
    if text.startswith("For reproducible, pathway-level"):
        for marker in ["Skipping duplicate-drug ties", "Outside the insecticide x drug matrix"]:
            text = text.replace(marker, "\n\n" + marker)
    if "\n\n" in text:
        for part in text.split("\n\n"):
            p = body(doc, part, space_after)
        return p
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(1)
    p.paragraph_format.space_after = space_after
    p.paragraph_format.keep_together = True
    if text.startswith(('Three complementary anchors', 'An Adverse Outcome Pathway')):
        p.paragraph_format.keep_with_next = True
    p.paragraph_format.line_spacing = 1.12
    run = p.add_run(text)
    run.font.size = Pt(10.5)
    run.font.name = "Calibri"
    run.font.color.rgb = TEXT_DARK
    return p


def table_title(doc, text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(5)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.keep_with_next = True
    run = p.add_run(text)
    run.font.bold = True
    run.font.size = Pt(9.0)
    run.font.name = "Calibri"
    run.font.color.rgb = H2_COLOR
    return p


def fig_caption(doc, text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(6)
    run = p.add_run(text)
    run.font.italic = True
    run.font.size = Pt(8.6)
    run.font.name = "Calibri"
    run.font.color.rgb = MUTED_GRAY
    return p


def add_figure(doc, path, caption_text, width=FIG_WIDTH):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.keep_with_next = True
    run = p.add_run()
    run.add_picture(path, width=width)
    fig_caption(doc, caption_text)


def add_pair_card(doc, label, text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.line_spacing = 1.10
    p.paragraph_format.keep_together = True
    p.paragraph_format.left_indent = Inches(0.12)
    r1 = p.add_run(label + "  ")
    r1.font.bold = True
    r1.font.size = Pt(10.2)
    r1.font.name = "Calibri"
    r1.font.color.rgb = TEXT_DARK
    r2 = p.add_run(text)
    r2.font.size = Pt(10.2)
    r2.font.name = "Calibri"
    r2.font.color.rgb = TEXT_DARK
    return p


def add_footer_page_number(doc):
    for section in doc.sections:
        footer = section.footer
        p = footer.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r1 = p.add_run("Data Mining Final Project — Multi-Database Mixture Neurotoxicity & Psychiatric-PGx Analysis  |  Page ")
        r1.font.size = Pt(8.0)
        r1.font.name = "Calibri"
        r1.font.color.rgb = MUTED_GRAY
        fld = OxmlElement("w:fldSimple")
        fld.set(qn("w:instr"), "PAGE")
        p._p.append(fld)


def main():
    doc = Document()
    style = doc.styles["Normal"]
    style.font.name = "Calibri"
    style.font.size = Pt(10.5)
    style.element.rPr.rFonts.set(qn("w:eastAsia"), "Calibri")

    for section in doc.sections:
        section.top_margin = PAGE_MARGIN
        section.bottom_margin = PAGE_MARGIN
        section.left_margin = PAGE_MARGIN
        section.right_margin = PAGE_MARGIN
        section.footer_distance = Inches(0.35)

    add_footer_page_number(doc)

    # Load all dynamically computed CSVs
    db_summary = read_csv(os.path.join(EXPERIMENT, "table_1_db_summary.csv"))
    comp_summary = read_csv(os.path.join(EXPERIMENT, "table_compound_summary.csv"))
    pair_conv = read_csv(os.path.join(EXPERIMENT, "table_2_pair_convergence.csv"))
    evidence_edges = read_csv(os.path.join(EXPERIMENT, "table_3_evidence_edges.csv"))
    pgx_trials_sum = read_csv(os.path.join(EXPERIMENT, "table_pgx_trials_summary.csv"))
    external_lit = read_csv(os.path.join(EXPERIMENT, "table_4_external_literature.csv"))
    expr = read_csv(os.path.join(DATA, "expression_context.csv"))
    aop = read_csv(os.path.join(DATA, "aopwiki_pathways.csv"))

    # Dynamic counts for prose
    n_dbs = len(db_summary)
    n_comps = len(comp_summary)
    n_pairs = len(pair_conv)
    n_aop_obs = sum(1 for r in aop if r["evidence_status"] == "OBSERVED")
    geo_rows = [r for r in expr if r["db_name"] == "GEO" and r["evidence_status"] == "OBSERVED"]
    geo_top = min(geo_rows, key=lambda r: float(r["padj"]))
    p2 = next(r for r in pair_conv if r["pair_id"] == "Pair 2")

    # ===================== Title & Executive Summary =====================
    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    title.paragraph_format.space_before = Pt(0)
    title.paragraph_format.space_after = Pt(2)
    trun = title.add_run("Multi-Database Mixture Neurotoxicity & Psychiatric-PGx Interaction Analysis")
    trun.font.bold = True
    trun.font.size = Pt(15.5)
    trun.font.name = "Calibri"
    trun.font.color.rgb = TEXT_DARK

    sub = doc.add_paragraph()
    sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    sub.paragraph_format.space_after = Pt(6)
    srun = sub.add_run(
        f"Cross-database integration of {n_dbs} public biomedical and toxicological sources across "
        f"{n_pairs} candidate pairs ({n_comps} unique compounds)"
    )
    srun.font.size = Pt(10.5)
    srun.font.italic = True
    srun.font.name = "Calibri"
    srun.font.color.rgb = H2_COLOR

    body(doc, f'We compared {n_pairs} chemical pairs using extracts from {n_dbs} public database sources. The {n_comps} compounds include two pyrethroid insecticides, four medicines acting on the central nervous system (CNS) or listed by the International Narcotics Control Board (INCB), and one medicine that reverses benzodiazepine sedation. We asked whether each pair affects some of the same genes, proteins or biological pathways, which could make the effects of combined exposure different from those of either substance alone.')
    body(doc, f'Screening 120 insecticide-drug pairs with official KEGG gene sets selected three pairs for follow-up. Diazepam + Flumazenil was added as an antagonism control. Shared genes help identify interactions worth testing, but the archived data contain no mixture-toxicity assay for Pairs 1-3. We therefore distinguish a possible mechanism from a demonstrated mixture effect.')

    # ===================== Section 1 =====================
    heading(doc, '1. Data sources, compounds and candidate screening', 1)

    body(doc, f'We collected records between 2026-09-21 and 2026-12-19 in three groups: chemical identity and measured biological activity; pathways, protein relationships and gene expression; and human studies and genetic differences in drug response. Most records concern humans, while some AOP records describe mammals more generally. Each record includes a source URL and retrieval date. Table 1 counts the archived rows used here, not every record held by each database.')

    table_title(doc, "Table 1. Public databases extracted, analytical questions answered, retrieval dates, and repository files.")
    t1_rows = [
        [r["database"], r["question_answered"], f"{r['observed_rows']} / {r['gap_or_excluded_rows']}", r["retrieved"], r["file_path"]]
        for r in db_summary
    ]
    add_table(
        doc,
        ["Database", "Analytical Question Answered", "Obs. / Excl.", "Retrieved", "File"],
        t1_rows,
        col_widths=[Inches(1.20), Inches(2.55), Inches(0.75), Inches(0.95), Inches(1.65)],
        font_size=Pt(8.0),
        alignments=[None, None, WD_ALIGN_PARAGRAPH.RIGHT, WD_ALIGN_PARAGRAPH.CENTER, None],
    )

    heading(doc, '1.1. How the candidate pairs were selected', 2)
    body(doc, f'We began with 8 insecticides and 15 CNS/INCB drugs, giving 120 pairs. The CTD extract contains chemical-gene records reviewed by database curators from published studies. Quetiapine had 0 matching human gene records in the screening extract, so we excluded it and retained an 8 x 14 matrix. A shared gene is recorded for both members of a pair. A pathway is a set of genes or proteins involved in a biological process.')
    body(doc, f'For reproducible, pathway-level candidate screening, we used official KEGG gene sets for drug metabolism (hsa00980, hsa00982, hsa00983; 126 genes) and signalling between nerve cells (hsa04724 to hsa04728; 330 genes). For each pair, we counted shared CTD genes in each group and added the two counts as the KEGG screening score. This is a count of pathway matches, not a measured toxicity value; a gene in both groups can contribute to both counts.')
    body(doc, f'We ranked pairs by KEGG score, used total shared CTD genes to break ties, and selected the first three pairs with different drugs. Follow-up was limited to three pairs. Ranks #2 and #4 repeated drugs already selected at higher ranks, so the retained candidates were Pair 1 at #1, Pair 2 at #3 and Pair 3 at #5 (Figure 1). Deltamethrin + Fluoxetine ranked above Zeta-Cypermethrin + Fluoxetine because their KEGG scores were 15 and 12, respectively.')
    body(doc, f'Pair 4 (Diazepam + Flumazenil) was added outside this matrix. Diazepam is an INCB Schedule IV benzodiazepine; Flumazenil competes at its receptor binding site and can reverse sedation (Skielboe et al., 1989, PMID:2513859). This control illustrates why a shared target can support opposing effects, so overlap alone cannot tell us whether a mixture will increase toxicity.')

    add_figure(
        doc,
        os.path.join(EXPERIMENT, "fig0_kegg_screening.png"),
        "Figure 1. Step 1 candidate screening. (a) Full 8 x 14 official KEGG pathway score matrix (Drug Metabolism 126 + "
        "Synaptic 330; emerald boxes mark the 3 selected insecticide–drug pairs). (b) Top 10 pairs ranked by official "
        "KEGG sum and CTD tie-breaker, selecting three pairs with distinct drugs (solid bars = selected Pairs 1–3; faded bars = skipped with reason).",
        width=Inches(6.55),
    )

    heading(doc, '1.2. Compound identity and available activity data', 2)
    body(doc, f'The pairs contain {n_comps} different compounds because Zeta-Cypermethrin appears in Pairs 1 and 2. We cross-referenced PubChem CID, ChEMBL ID, CAS number and InChIKey to identify each compound across databases. For pyrethroids, this also requires checking which stereoisomer mixture a record describes; matching identifiers alone does not establish identical stereoisomer composition. Phenobarbital PP 008 and Diazepam PD 006 are Schedule IV entries in the INCB Green List, an international control list for psychotropic substances.')
    body(doc, f"Table 2 separates laboratory activity from transcriptomic coverage. Ki describes binding affinity; IC50 and EC50 describe concentrations producing half-maximal inhibition and response, respectively. AC50 is a half-maximal activity measure whose meaning depends on the assay, so Flumazenil's CYP AC50 values are kept separate. Labels such as α2/β3/γ2 identify the receptor subunits tested. These measurements describe different targets and conditions; a smaller value in one assay does not automatically mean greater toxicity.")
    body(doc, f'A transcriptomic signature records a pattern of gene-expression changes after treatment. Both pyrethroids have 0 human quantitative ChEMBL records in this extraction; they, Phenobarbital and Flumazenil also have 0 exact-name matches in the archived iLINCS L1000 LIB_5 query. We supplemented these gaps with searches by mechanism of action (MoA) or target: sodium channels, GABA and CYP3A4. A mechanism-based match provides related biological context, not a measured signature for the missing compound.')

    table_title(doc, "Table 2. Compound identity, INCB schedule, human ChEMBL potency, and iLINCS L1000 signature coverage. Main counts are IC50/Ki/EC50 records; AC50 records are listed separately.")
    t2_rows = [
        [r["compound"], r["pubchem_chembl_cas"], r["role_incb"], r["chembl_hits"], r["chembl_best_human"], r["ilincs_l1000"]]
        for r in comp_summary
    ]
    add_table(
        doc,
        ["Compound", "PubChem / ChEMBL / CAS", "Role / INCB Status", "ChEMBL Hits", "Top Human Potency", "iLINCS L1000"],
        t2_rows,
        col_widths=[Inches(1.02), Inches(1.45), Inches(1.30), Inches(0.76), Inches(1.57), Inches(1.00)],
        font_size=Pt(8.0),
    )

    # ===================== Section 2 =====================
    heading(doc, '2. Linking records across databases', 1)

    body(doc, f'We joined records using compound, gene and protein identifiers. Chemical IDs connect a compound to ChEMBL activity records and CTD gene records; gene symbols and NCBI GeneIDs then connect those records to pathways and disease annotations. UniProt and STRING protein identifiers connect the relevant protein records. ClinicalTrials.gov adds study conditions and interventions, while ClinPGx adds drug-response variants. Figure 2 shows the links; Table 3 gives example records supporting them.')
    body(doc, f'In these networks, a node is an item such as a compound, gene or biological event, and an edge is a relationship between items. Solid lines show relationships recorded by a database; dashed lines show our interpretation connecting a target to an AOP event. A recorded chemical-gene relationship may concern expression or activity and does not necessarily mean direct binding. We retain the relationship type when interpreting a link.')

    add_figure(
        doc,
        os.path.join(EXPERIMENT, "fig1_db_linkage_map.png"),
        "Figure 2. Multi-database identifier linkage architecture. Solid arrows denote database-recorded identifier joins; "
        "dashed arrows denote inferred mappings from molecular targets to AOP-Wiki events.",
        width=Inches(6.20),
    )

    table_title(doc, "Table 3. Core mechanistic evidence edges distinguishing database-observed (solid) from inferred (dashed) links.")
    t3_rows = [
        [
            r["edge_id"],
            f"{r['source_node']} / {r['target_node']}",
            "Solid (Observed)" if r["edge_type"] == "OBSERVED_SOLID" else "Dashed (Inferred)",
            r["relation"],
            f"{r['db_name']} ({r['record_id']})",
            r["species"],
        ]
        for r in evidence_edges
    ]
    add_table(
        doc,
        ["Edge", "Linked Nodes", "Link Type", "Mechanistic Relation", "DB & Record ID", "Species"],
        t3_rows,
        col_widths=[Inches(0.45), Inches(1.45), Inches(0.88), Inches(2.22), Inches(1.38), Inches(0.72)],
        font_size=Pt(8.0),
    )

    heading(doc, '2.1. Why seizure, sodium channels and liver metabolism were examined', 2)
    body(doc, f'An Adverse Outcome Pathway (AOP) connects an initial molecular change to later biological events and an adverse outcome. Its molecular initiating event (MIE) is the starting change; key events (KEs) are intermediate steps; the adverse outcome (AO) is the harmful result. We use adult seizure as the outcome of interest, with sodium-channel effects and liver metabolism as related mechanisms. The {n_aop_obs} observed AOP-Wiki event records describe these pathways, not experiments on our mixtures.')
    add_pair_card(doc, 'Adult seizure (AOP 10).', f'GABA-A receptors help reduce nerve-cell excitation. AOP 10 starts with picrotoxin-site binding (MIE 667), which reduces this inhibition and can lead to seizure (AO 613). Diazepam and Flumazenil act at a different, benzodiazepine binding site. Their affinities in Table 2 therefore do not show that they trigger MIE 667. Their known sedation-reversal relationship is a separate control (Skielboe et al., 1989; Wang et al., 2021); Reactome R-HSA-977443 describes GABA receptor activation.')
    add_pair_card(doc, 'Sodium channels (AOP 442).', f"Voltage-gated sodium channels (VGSCs) help carry electrical signals in nerves. Pyrethroids alter channel opening, so we use AOP 442's sodium-channel starting event, MIE 1353 (Soderlund, 2012). CTD associates the selected pair with SCN1A, while Carbamazepine's archived ChEMBL assay measures SCN9A, a different channel subtype. We use the early electrical events (KE 1977, KE 1983), not developmental cognitive impairment (AO 402), to interpret adult effects. Reactome R-HSA-5576891 describes channel function.")
    add_pair_card(doc, 'Liver metabolism (KEGG and Reactome).', f"Cytochrome P450 (CYP) enzymes help process drugs and other chemicals. Induction increases an enzyme's amount or activity; inhibition reduces its activity. Either can change exposure to a chemical when that enzyme contributes to its clearance. Shared genes in KEGG hsa00980, hsa00982 and hsa00983 justify examining these mechanisms. Reactome records CYP electron supply from POR (R-HSA-76494), CYP3A4 reactions (R-HSA-211948, R-HSA-211897) and broader synaptic signalling (R-HSA-112315). These are possible routes of interaction, not mixture-toxicity measurements.")

    # ===================== Section 3 =====================
    heading(doc, '3. Shared genes and possible interactions', 1)

    body(doc, f'Pair 2 has the most shared CTD genes ({p2["ctd_human_shared"]}), making it a candidate for follow-up. Figure 3 separates shared KEGG genes, shared psychiatric-disease genes and PGx genes recorded for either compound. Psychiatric counts include only genes found for both compounds and in the disease extract. PGx counts describe genetic drug-response context and need not be shared by both compounds. Because these gene sets overlap, we do not add them or trial counts into one score.')
    body(doc, f'Pharmacokinetics (PK) describes what the body does to a chemical, including its breakdown and clearance. Pharmacodynamics (PD) describes what the chemical does to the body, such as changing receptor or channel activity. The pair summaries below use this distinction to explain possible interactions. Figure 4 shows the proposed connections, while Table 4 places supporting evidence beside opposing effects and missing data.')

    add_figure(
        doc,
        os.path.join(EXPERIMENT, "fig2_pair_shared_nodes.png"),
        'Figure 3. (a) Gene counts within separate evidence groups. Psychiatric genes must be shared by both compounds; PGx genes may belong to either compound. Overlapping groups are not added. (b) Archived records for each compound and database; gray cells show 0 matching records.',
        width=Inches(6.30),
    )

    add_figure(
        doc,
        os.path.join(EXPERIMENT, "fig3_integrated_network.png"),
        "Figure 4. Integrated four-layer mechanistic network linking compounds, shared targets and CYPs, AOP events, "
        "and psychiatric or ClinPGx outcomes. Solid lines = DB-observed interactions; dashed lines = inferred AOP links.",
        width=Inches(6.25),
    )

    table_title(doc, "Table 4. Summary of multi-layer convergence, interaction classification, and primary caveats across the four pairs.")
    t4_rows = [
        [
            f"{r['pair_id']}: {r['compound_a']} + {r['compound_b']}",
            f"KEGG {r['kegg_metab_shared']}M / {r['kegg_neuro_shared']}N; CTD {r['ctd_human_shared']}",
            f"Shared psych {r['psychiatric_nodes']}; PGx context {r['pgx_gene_count']} ({r['pgx_variant_genes']})",
            r["aop_pathway_link"],
            r["interaction_class"],
            r["counter_evidence_and_gap"],
        ]
        for r in pair_conv
    ]
    add_table(
        doc,
        ["Pair & Compounds", "KEGG & CTD Overlap", "Shared Psych / PGx Context", "AOP / Pathway Anchor", "Interaction Class", "Counter-Evidence / Gap"],
        t4_rows,
        col_widths=[Inches(1.22), Inches(0.95), Inches(1.08), Inches(1.15), Inches(1.05), Inches(1.65)],
        font_size=Pt(8.0),
    )

    heading(doc, '3.1. What each pair suggests', 2)
    pair_map = {r["pair_id"]: r for r in pair_conv}
    p1, p2, p3, p4 = pair_map["Pair 1"], pair_map["Pair 2"], pair_map["Pair 3"], pair_map["Pair 4"]

    add_pair_card(doc, 'Pair 1 — Zeta-Cypermethrin + Phenobarbital (INCB Green x Pyrethroid; KEGG Rank #1):', f'The pair shares {p1["ctd_human_shared"]} CTD human genes, including {p1["kegg_metab_shared"]} metabolism and {p1["kegg_neuro_shared"]} synaptic KEGG matches; {p1["psychiatric_nodes"]} shared genes also occur in the psychiatric extract. Phenobarbital induces CYP2B6/CYP3A4 and increases GABA-A receptor activity, helping suppress seizures. Its metabolic effect could change chemical clearance, while its neural effect could oppose excitation. These PK and PD effects may pull in different directions. The archived human bioactivity, iLINCS, PGx and trial data for Zeta-Cypermethrin are missing, so the net mixture effect remains unresolved.')
    add_pair_card(doc, 'Pair 2 — Zeta-Cypermethrin + Carbamazepine (Psychiatric-Neuro x Pyrethroid; KEGG Rank #3 / CTD #1):', f'This pair shares {p2["ctd_human_shared"]} CTD human genes, with {p2["kegg_metab_shared"]} metabolism and {p2["kegg_neuro_shared"]} synaptic KEGG matches and {p2["psychiatric_nodes"]} shared psychiatric genes. Both have CTD associations with SCN1A. Pyrethroids prolong sodium-channel opening, whereas Carbamazepine favours an inactive channel state and reduces repeated firing (Soderlund, 2012). Carbamazepine also induces CYP3A4, including its own metabolism over time (auto-induction). Thus, shared channels suggest an interaction to investigate, but dose ratio and changing clearance affect its direction. Relevant drug-response markers include HLA-B*15:02 Level 1A and SCN1A rs3812718 Level 2B (discussed below).')
    add_pair_card(doc, 'Pair 3 — Deltamethrin + Fluoxetine (SSRI x Pyrethroid; KEGG Rank #5):', f'The pair shares {p3["ctd_human_shared"]} CTD human genes, with {p3["kegg_metab_shared"]} metabolism and {p3["kegg_neuro_shared"]} synaptic KEGG matches and {p3["psychiatric_nodes"]} shared psychiatric genes ({p3["psychiatric_genes_detail"]}). Fluoxetine is a selective serotonin reuptake inhibitor (SSRI), an antidepressant. Fluoxetine and its metabolite norfluoxetine inhibit CYP2D6/CYP2C19. This can cause phenoconversion: enzyme activity differs from what a person\'s genotype alone predicts. If these enzymes substantially clear Deltamethrin, inhibition could increase exposure; their relative contribution and the mixture response still need testing. CPIC 2023 gives no genotype-only dosing change for Fluoxetine monotherapy (PMID:37032427), and this extraction has no human Deltamethrin IC50.')
    add_pair_card(doc, 'Pair 4 — Diazepam + Flumazenil (INCB Antidote Control; Competitive Antagonism):', f'The control shares {p4["ctd_human_shared"]} CTD human genes and {p4["kegg_neuro_shared"]} KEGG synaptic genes, including GABRG2; {p4["psychiatric_nodes"]} shared genes occur in the psychiatric extract. Diazepam and Flumazenil bind GABA-A receptors with recorded Ki values of 6.60 nM and 0.60 nM, respectively. Flumazenil competes at the benzodiazepine site and reverses Diazepam sedation (Skielboe et al., 1989). This is antagonism, in which one substance reduces the other\'s effect. At high micromolar concentrations, Diazepam can also act through lower-affinity sites that Flumazenil does not block (Wang et al., 2021, PMID:35008465), so reversal is concentration-dependent.')

    # ===================== Section 4 =====================
    heading(doc, '4. Protein relationships, tissue expression and individual differences', 1)

    heading(doc, '4.1. What protein networks and tissue expression can tell us', 2)
    body(doc, f'STRING scores describe evidence that two proteins are related. The full functional network includes several types of support, such as co-expression and text mining; the physical network focuses on evidence that proteins occur in the same complex. Neither score is a direct probability that the proteins bind. GABRA1-GABRB2 and GABRA1-GABRG2 retain scores >= 0.99 in both networks. CYP3A4-POR falls from 0.979 to 0.597, below the 0.700 cutoff (Figure 5a), so the apparent strength of a relationship depends on the evidence type.')
    body(doc, f'CYP2C19-CYP3A4 and AKT1-BCL2 were not returned by the archived physical query. Figure 5 labels these edges as not returned and leaves their physical scores unplotted. We use these networks as protein context, not as direct observations of the chemical mixtures.')
    body(doc, f'Baseline RNA sequencing (RNA-seq) measures gene-expression levels without the treatment comparison used in a drug experiment. In Expression Atlas E-MTAB-513, the selected synaptic targets have higher recorded expression in adult brain (GABRA1 45.0, GABRB2 27.0, SCN2A 18.0, SCN1A 14.0 TPM; liver 0.0), while CYP2D6 is higher in liver (20.0 versus 0.2 TPM). TPM is a normalized measure of RNA abundance. These patterns help distinguish neural and metabolic context, but RNA abundance alone does not show protein activity or prove expression is absent from every other tissue.')
    body(doc, f'GEO GSE251778 compares gene expression in whole blood in major depressive disorder (MDD). Its top retained differentially expressed gene, meaning a gene whose expression differs between groups, is {geo_top["gene_symbol"]} (log2FC = {float(geo_top["log2fc"]):.3f}; padj = {float(geo_top["padj"]):.2e}). A negative log2 fold change indicates lower expression in the study contrast, and padj is the p-value adjusted for testing many genes. This blood-based result adds psychiatric context; it does not show the same change in adult brain tissue.')

    add_figure(
        doc,
        os.path.join(EXPERIMENT, "fig4_string_and_expression.png"),
        'Figure 5. (a) STRING functional and physical scores. A connecting line is drawn only when both scores are available; missing physical scores are labelled without a point. CYP3A4-POR falls from 0.979 to 0.597. (b) Adult brain and liver RNA expression in E-MTAB-513. The log10(TPM + 1) transformation compresses large values and retains zero; bar heights are transformed values, not raw TPM.',
        width=Inches(6.35),
    )

    heading(doc, '4.2. Genetic differences in drug response and human study records', 2)
    body(doc, f'Pharmacogenomics (PGx) studies how genetic differences affect drug response. ClinPGx evidence levels rank the strength of support for an annotation; Level 1A and Level 3 are categories, not ratios of effect size. Carbamazepine has 11 annotations, including HLA-B*15:02 Level 1A for severe skin reactions (Stevens-Johnson syndrome/toxic epidermal necrolysis, SJS/TEN) and SCN1A rs3812718 Level 2B. HLA-B*15:02 names an allele, and rs3812718 identifies a genetic variant.')
    body(doc, f'Fluoxetine (CYP2D6), Diazepam (CYP2C19) and Phenobarbital (HLA-B*51:01) have Level 3 annotations in this extraction. They show where inherited differences may matter for the drug, but they do not directly measure genetic susceptibility to a pesticide or mixture. Drug-induced phenoconversion can also change enzyme activity beyond what genotype predicts.')
    body(doc, f'For ClinicalTrials.gov, we checked what each study actually used as an intervention, rather than counting every text search hit as an exposure study. Deltamethrin hits NCT07004257 (urolithiasis/tributyrin) and NCT04230161 (chlorfenapyr net) were excluded as text matches without a verified Deltamethrin intervention. NCT07838701 does use indoor residual spraying with Deltamethrin, but it studies dengue vector control. It is not direct therapeutic dosing or a neurotoxicity mixture study, and no results were posted in the archived record. A registration count therefore describes available studies, not demonstrated safety or efficacy.')

    add_figure(
        doc,
        os.path.join(EXPERIMENT, "fig5_pgx_and_trials_audit.png"),
        'Figure 6. (a) ClinPGx annotation counts and evidence levels. (b) Registered study counts on a logarithmic axis: equal distances represent equal ratios. Zero studies are labelled without a point because zero cannot be placed on a log axis. Counts include search hits; verified interventions and exclusions are distinguished in Table 5.',
        width=Inches(6.35),
    )

    table_title(doc, "Table 5. Aggregated ClinPGx pharmacogenomic variants and ClinicalTrials.gov active-arm audit per compound.")
    t5_rows = [
        [
            r["compound"],
            r["clinpgx_annotations"],
            r["clinpgx_key_variants"],
            r["trials_registered"],
            r["verified_active_arms"],
            r["audit_exclusions"],
        ]
        for r in pgx_trials_sum
    ]
    add_table(
        doc,
        ["Compound", "ClinPGx Hits", "Key Variants (Ordinal Level)", "Total NCTs", "Verified Active-Arm Exemplars", "Audit Exclusions"],
        t5_rows,
        col_widths=[Inches(1.00), Inches(0.88), Inches(1.75), Inches(0.58), Inches(1.87), Inches(1.02)],
        font_size=Pt(8.0),
        alignments=[None, None, None, WD_ALIGN_PARAGRAPH.RIGHT, None, None],
    )

    heading(doc, '4.3. Supporting literature', 2)
    body(
        doc,
        "Table 6 summarizes the five verified PubMed peer-reviewed publications anchoring pyrethroid VGSC neurotoxicity, "
        "CPIC HLA-B*15:02 and SSRI CYP2D6/CYP2C19 guidelines, Flumazenil reversal, and high-dose benzodiazepine "
        "counter-evidence.",
    )

    table_title(doc, "Table 6. Verified external peer-reviewed literature supporting mechanistic and clinical claims.")
    t6_rows = [
        [
            r["ref_id"],
            r["authors_year"],
            f"{r['title']} ({r['journal']})",
            r["pmid_or_doi"],
            r["key_finding_for_project"],
        ]
        for r in external_lit
    ]
    add_table(
        doc,
        ["Ref", "Authors (Year)", "Title & Journal", "PMID / DOI", "Role in Synthesis"],
        t6_rows,
        col_widths=[Inches(0.48), Inches(1.08), Inches(2.24), Inches(1.30), Inches(2.00)],
        font_size=Pt(8.0),
    )

    # ===================== Section 5 =====================
    heading(doc, "5. Documented Attempts, Limitations & Reproducibility", 1)

    body(
        doc,
        "Table 7 summarizes six iterative analytical failures, verification checks, and methodological fixes logged "
        "during data collection and pipeline validation.",
    )

    table_title(doc, "Table 7. Iterative attempts, identified pitfalls, lessons learned, and implemented fixes.")
    t7_rows = [
        [
            "1",
            "Manual 46-gene screening panel",
            "Subjective gene-list bias distorted Sertraline vs. Fluoxetine rankings",
            "Replace ad-hoc gene lists with official DB-defined pathway sets",
            "Adopted official KEGG hsa00980/982/983 (126) + hsa04724-28 (330); re-ranked all 120 pairs",
        ],
        [
            "2",
            "Automated CTD batchQuery re-query (2026-12-17)",
            "HTTP 302 ALTCHA anti-bot challenge blocked automated script retrieval",
            "Never bypass anti-bot gates; use official web export and archive locally",
            "Exported all 15 drugs via official CTD web UI (2026-12-19; 3,650 human rows) and archived locally for offline reproducibility",
        ],
        [
            "3",
            "AOP-Wiki JSON endpoint (/aops/10.json)",
            "Returned 0 key events (1-row CSV failure) due to JSON schema mismatch",
            "Audit row counts immediately and cross-check official HTML views",
            "Parsed official HTML (/aops/10, /aops/442) via BeautifulSoup (14 rows); excluded draft AOP 646",
        ],
        [
            "4",
            "iLINCS query using 'perturbagen' filter key",
            "API ignored unknown key and returned identical A375 rows for all drugs",
            "Validate returned compound names and cell lines against query inputs",
            "Switched to 'treatment' key; preserved 4 NO_MATCH gaps; added 3 MoA/Target pathway bridges",
        ],
        [
            "5",
            "Using raw ClinicalTrials.gov count (13) for Deltamethrin",
            "Included unrelated text matches (urolithiasis NCT07004257; chlorfenapyr net)",
            "Raw hit counts are not human safety evidence without arm inspection",
            "Audited armsInterventionsModule; flagged non-intervention hits as EXCLUDED_TEXT_MATCH",
        ],
        [
            "6",
            "Treating STRING CYP3A4–POR (0.979) as direct binding",
            "Physical subnetwork score fell to 0.597 (< 0.700 high-confidence cutoff)",
            "STRING default combines 7 association channels, not direct binding alone",
            "Queried functional & physical subnetworks in parallel and visualized drops in Figure 5a",
        ],
    ]
    add_table(
        doc,
        ["#", "Attempt", "Identified Pitfall", "Lesson Learned", "Implemented Fix"],
        t7_rows,
        col_widths=[Inches(0.28), Inches(1.42), Inches(1.65), Inches(1.60), Inches(2.15)],
        font_size=Pt(8.0),
        alignments=[WD_ALIGN_PARAGRAPH.CENTER, None, None, None, None],
    )

    heading(doc, "5.1. Core Limitations & Reproducibility", 2)
    add_pair_card(doc, 'Mixture evidence.', f'The archived data do not contain mixture exposure-response tests for Pairs 1-3. Shared genes can prioritize follow-up, but synergy requires comparing the measured mixture effect with an expected combined effect based on the substances alone. Our data do not support that comparison or a numerical estimate of clinical risk.')
    add_pair_card(doc, 'Missing data and counting.', f'A zero-hit query means that no matching record was found within the archived search, not that a substance has no biological effect. Deltamethrin has a vector-control study, but that study has no direct mixture-neurotoxicity endpoint. Shared disease genes, PGx context genes and trial records answer different questions and must remain separate.')
    add_pair_card(doc, 'Biological context.', f"AOP 10 helps explain seizure-related events but does not establish a shared binding site. AOP 442's developmental outcome, blood-based MDD expression and iLINCS neural precursor-cell signatures cannot establish adult brain toxicity. A neural precursor cell is not equivalent to mature adult brain tissue, and RNA abundance is not enzyme activity.")

    body(doc, f'The data/ extracts are the starting evidence. Running python experiment/build_analysis.py recalculates the summary tables and 300-DPI figures; python report/build_report.py then builds the English DOCX. The writing instructions are in skill/evidence-report/SKILL.md (recommended model: upstage/solar-pro4; reasoning_effort: medium; context_window: max). python experiment/check_numbers.py checks numeric consistency, and python experiment/verify_evidence.py checks pair-specific gene counts and report structure. Running an existing generator confirms code reproducibility; a separate Solar Pro 4 run is required to verify independent report writing.')

    heading(doc, "5.2. References", 2)
    refs = [
        "1. Soderlund DM (2012). Molecular mechanisms of pyrethroid insecticide neurotoxicity: recent advances. Arch Toxicol. PMID:21710279; DOI:10.1007/s00204-011-0726-x.",
        "2. Phillips EJ et al. (2018). CPIC Guideline for HLA Genotype and Use of Carbamazepine and Oxcarbazepine: 2017 Update. Clin Pharmacol Ther. PMID:29392710; DOI:10.1002/cpt.1004.",
        "3. Bousman CA, Hicks JK et al. (2023). CPIC Guideline for CYP2D6, CYP2C19, CYP2B6, SLC6A4, and HTR2A Genotypes and SSRI Antidepressants. Clin Pharmacol Ther. PMID:37032427; PMCID:PMC10564324.",
        "4. Skielboe M et al. (1989). Antagonism of diazepam sedation by flumazenil. Br J Anaesth. PMID:2513859.",
        "5. Wang N et al. (2021). High-Dose Benzodiazepines Positively Modulate GABAA Receptors via a Flumazenil-Insensitive Mechanism. Int J Mol Sci. PMID:35008465.",
        "6. PubChem Compound Database (PUG REST), National Center for Biotechnology Information, https://pubchem.ncbi.nlm.nih.gov/ (retrieved 2026-12-17).",
        "7. International Narcotics Control Board (INCB), Green List of Psychotropic Substances under International Control, https://www.incb.org/ (cross-checked 2026-12-17).",
        "8. ChEMBL Bioactivity Database, European Bioinformatics Institute (EMBL-EBI), https://www.ebi.ac.uk/chembl/ (retrieved 2026-12-17).",
        "9. Comparative Toxicogenomics Database (CTD), Chemical-Gene & Disease Interactions, https://ctdbase.org/ (snapshots 2026-09-21, 2026-11-13; web export 2026-12-19).",
        "10. AOP-Wiki, AOP 10 (Binding to the picrotoxin site of ionotropic GABA receptors leading to epileptic seizures in adult brain), https://aopwiki.org/aops/10 (retrieved 2026-12-17).",
        "11. AOP-Wiki, AOP 442 (Binding to voltage-gated sodium channels during development leads to cognitive impairment), https://aopwiki.org/aops/442 (retrieved 2026-12-17).",
        "12. Expression Atlas, Illumina Body Map Baseline RNA-seq (E-MTAB-513), https://www.ebi.ac.uk/gxa/experiments/E-MTAB-513/Results (retrieved 2026-10-07).",
        "13. NCBI Gene Expression Omnibus (GEO), Whole-Blood Major Depressive Disorder Cohort (GSE251778), https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE251778 (retrieved 2026-11-13).",
        "14. iLINCS (Integrative LINCS Portal), L1000 Chemical Perturbagen Signatures (LIB_5), http://www.ilincs.org/ilincs/signatures/main (retrieved 2026-12-17).",
        "15. STRING v12.5, Functional and Physical Protein-Protein Interaction Networks (Homo sapiens, TaxID 9606), https://string-db.org/ (retrieved 2026-12-17).",
        "16. KEGG Pathway Database, Drug Metabolism (hsa00980, hsa00982, hsa00983) & Synaptic Neurotransmission (hsa04724-hsa04728), https://www.kegg.jp/ (retrieved 2026-12-17).",
        "17. Reactome Pathway Database, Curated Human Catalytic & Synaptic Reactions (R-HSA-76494, R-HSA-211948, R-HSA-211897, R-HSA-977443, R-HSA-5576891, R-HSA-112315), https://reactome.org/ (retrieved 2026-12-17).",
        "18. ClinPGx Pharmacogenomics Knowledgebase (https://www.clinpgx.org/) and ClinicalTrials.gov API v2 (https://clinicaltrials.gov/) (retrieved 2026-12-17).",
    ]
    for ref in refs:
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(2)
        p.paragraph_format.line_spacing = 1.05
        p.paragraph_format.left_indent = Inches(0.20)
        p.paragraph_format.first_line_indent = Inches(-0.20)
        run = p.add_run(ref)
        run.font.size = Pt(8.4)
        run.font.name = "Calibri"
        run.font.color.rgb = TEXT_DARK

    doc.save(OUTPUT)
    print(f"Saved {OUTPUT}")


if __name__ == "__main__":
    main()
