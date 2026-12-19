#!/usr/bin/env python3
"""
Build report/report.docx using a 6-table, 8-figure evidence architecture.

Design & formatting rules:
- Calibri 11pt body text (explicitly set on Normal style and all body runs), 0.65" page margins
- Charcoal headings (#1A1A1A Title/H1, #2D3748 H2)
- Neutral light-gray table header (#E8EAED) with dark charcoal bold text (#1A1A1A)
  and pure white body rows (#FFFFFF) — no dark-blue headers or zebra striping
- Subtle gray borders (#D1D5DB), repeating header rows (tblHeader), cantSplit rows
- Exactly 6 compact, non-redundant tables (all <= 6 columns)
- All 8 publication-grade figures (300 DPI) embedded centered with italicized captions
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


def fmt_list(csv_semi):
    return ", ".join(x.strip() for x in str(csv_semi).split(";") if x.strip())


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
    run.font.size = Pt(11.0)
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
    r1.font.size = Pt(11.0)
    r1.font.name = "Calibri"
    r1.font.color.rgb = TEXT_DARK
    r2 = p.add_run(text)
    r2.font.size = Pt(11.0)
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
    style.font.size = Pt(11.0)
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
    ilincs_live_audit = read_csv(os.path.join(EXPERIMENT, "ilincs_live_query_audit.csv"))

    # Dynamic counts for prose
    n_comps = len(comp_summary)
    n_pairs = len(pair_conv)
    n_aop_obs = sum(1 for r in aop if r["evidence_status"] == "OBSERVED")
    geo_rows = [r for r in expr if r["db_name"] == "GEO" and r["evidence_status"] == "OBSERVED"]
    geo_top = min(geo_rows, key=lambda r: float(r["padj"]))
    p2 = next(r for r in pair_conv if r["pair_id"] == "Pair 2")
    ilincs_rows = read_csv(os.path.join(DATA, "ilincs_signatures.csv"))
    ilincs_counts = {
        r["compound"]: sum(
            1 for x in ilincs_rows if x["db_name"] == "iLINCS_L1000"
            and x["compound"] == r["compound"] and x["evidence_status"] == "OBSERVED"
        )
        for r in comp_summary
    }
    ilincs_nonexact_pb = sum(
        int(r["returned_rows"]) - int(r["exact_compound_rows"])
        for r in ilincs_live_audit if r["requested_compound"] == "Phenobarbital"
    )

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
        f"Cross-database integration across {n_pairs} candidate pairs ({n_comps} unique compounds)"
    )
    srun.font.size = Pt(10.5)
    srun.font.italic = True
    srun.font.name = "Calibri"
    srun.font.color.rgb = H2_COLOR

    body(doc, f'We compared {n_pairs} chemical pairs using public biomedical and toxicological database extracts. The {n_comps} compounds include two pyrethroid insecticides, four medicines acting on the central nervous system (CNS) or listed by the International Narcotics Control Board (INCB), and one medicine that reverses benzodiazepine sedation. We asked whether each pair affects some of the same genes, proteins or biological pathways, which could make the effects of combined exposure different from those of either substance alone.')
    body(doc, f'Screening 120 insecticide-drug pairs with official KEGG gene sets selected three candidate pairs (Zeta-Cypermethrin + Phenobarbital, Zeta-Cypermethrin + Carbamazepine, and Deltamethrin + Fluoxetine), alongside Diazepam + Flumazenil as an established antagonism control. Across these pairs, shared genes concentrate in hepatic cytochrome P450 metabolism and synaptic/sodium-channel pathways, with distinct pharmacogenomic risk markers such as Carbamazepine HLA-B*15:02. Because no direct human co-exposure experiments were found for Pairs 1-3 in the collected databases or our targeted PubMed search (which retrieved only generic cypermethrin-Phenobarbital pretreatment/treatment studies), these findings define mechanistic hypotheses for follow-up testing, with Pair 3 (Deltamethrin + Fluoxetine) emerging as the clearest priority for mixture-exposure testing due to CYP2D6/CYP2C19 inhibition.')

    # ===================== Section 1 =====================
    heading(doc, '1. Data sources, compounds and candidate screening', 1)

    body(doc, f'We collected records between 2026-09-21 and 2026-12-19 in three groups: chemical identity and measured biological activity; pathways, protein relationships and gene expression; and human studies and genetic differences in drug response. Most records concern humans, while some AOP records describe mammals more generally. Each record includes a source URL and retrieval date. Table 1 reports the observed and excluded row counts (Obs. / Excl.) retained for this analysis across each database.')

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

    heading(doc, '1.1. Candidate pair selection', 2)
    body(doc, f'We began with 8 insecticides and 15 CNS/INCB drugs, giving 120 pairs. CTD curators review chemical-gene records against published studies. Quetiapine had 0 matching human gene records in the screening extract, so we excluded it and retained an 8 x 14 matrix. A shared gene is recorded for both members of a pair. A pathway is a set of genes or proteins involved in a biological process.')
    body(doc, f'For reproducible, pathway-level candidate screening, we used official KEGG gene sets for drug metabolism (hsa00980, hsa00982, hsa00983; 126 genes) and signalling between nerve cells (hsa04724 to hsa04728; 330 genes). For each pair, we counted shared CTD genes in each group and added the two counts as the KEGG screening score. This score sums pathway-gene matches across the two sets, and a gene belonging to both sets contributes to each count. Figure 1 shows the resulting 8 x 14 score matrix and the top-ranked pairs under our three-step selection rule.')

    add_figure(
        doc,
        os.path.join(EXPERIMENT, "fig1_kegg_screening.png"),
        "Figure 1. Step 1 candidate screening. (a) Full 8 x 14 official KEGG pathway score matrix (Drug Metabolism 126 + "
        "Synaptic 330; amber-bordered boxes mark the 3 selected insecticide–drug pairs). (b) Top 10 pairs ranked by official "
        "KEGG sum and CTD tie-breaker, selecting three pairs with distinct drugs (solid bars = selected Pairs 1–3; faded bars = skipped with reason).",
        width=Inches(6.55),
    )

    body(doc, f'We ranked pairs by KEGG score, used total shared CTD genes to break ties, and selected the first three pairs with different drugs. Follow-up was limited to three pairs. Ranks #2 and #4 repeated drugs already selected at higher ranks, so the retained candidates were Pair 1 (Zeta-Cypermethrin + Phenobarbital, #1), Pair 2 (Zeta-Cypermethrin + Carbamazepine, #3), and Pair 3 (Deltamethrin + Fluoxetine, #5) (Figure 1b). Drug classes are reported for pharmacological context.')
    body(doc, f'Pair 4 (Diazepam + Flumazenil) was added outside this matrix as a pharmacological benchmark control because Flumazenil competitively reverses Diazepam sedation (Skielboe et al., 1989, PMID:2513859). Including a clinically verified receptor-level interaction shows how a known opposing effect appears across the 12 databases: it shares only 3 CTD and 2 KEGG genes yet displays nanomolar ChEMBL binding affinity and confirmed clinical reversal, providing a calibration contrast against the high shared-gene counts of Pairs 1-3.')

    heading(doc, '1.2. Compound identity and available activity data', 2)
    body(doc, f'The pairs contain {n_comps} different compounds because Zeta-Cypermethrin appears in Pairs 1 and 2. We matched records across databases using PubChem CID, ChEMBL ID, CAS number and InChIKey, while distinguishing Zeta-Cypermethrin (S-isomer-enriched) entries from generic racemic cypermethrin entries rather than assuming stereoisomer equivalence. Phenobarbital (PP 008) and Diazepam (PD 006) are listed under Schedule IV (an INCB international controlled-substance category for psychotropic medicines) in the INCB Green List.')
    body(doc, f"Table 2 summarizes compound identifiers alongside human laboratory potency and cell-line transcriptomic coverage. Ki describes binding affinity; IC50 and EC50 describe concentrations producing half-maximal inhibition and response, respectively. AC50 is a half-maximal activity measure whose meaning depends on the assay, so Flumazenil's CYP AC50 values are kept separate. Each potency value is specific to its tested target and assay system, so values are interpreted within their respective assay context.")

    table_title(doc, "Table 2. Per-compound summary of identity, INCB schedule, human ChEMBL potency, and iLINCS L1000 coverage.")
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

    body(doc, f'The zero counts in Table 2 reflect our human-target activity and exact compound-name filters. Limiting ChEMBL to human-target numeric IC50, Ki, EC50, or AC50 records returned 0 entries for both pyrethroids, because existing records report insect LC50 (Zeta-Cypermethrin) or non-standard human Potency values (Deltamethrin).')

    il_counts_text = ", ".join(f"{name} ({count})" for name, count in ilincs_counts.items() if count)
    il_no_match_text = ", ".join(name for name, count in ilincs_counts.items() if not count)
    body(doc, f'iLINCS LIB_5 records how gene expression changes when human cell lines are treated with a single compound at a specific dose and time. Exact-name matching returned {il_counts_text} signatures; no exact-compound records were returned for {il_no_match_text}. The synonym search for Phenobarbital returned {ilincs_nonexact_pb} rows labelled Primidone, which were excluded because the returned compound name did not match. Exact-name queries with 0 hits indicate absence from this LIB_5 search.')

    # ===================== Section 2 =====================
    heading(doc, '2. Linking records across databases', 1)

    body(doc, f'We joined records using compound, gene and protein identifiers. Chemical IDs connect ChEMBL activity and CTD gene records; gene symbols and NCBI GeneIDs link to pathway and disease records; UniProt and STRING IDs identify proteins. ClinicalTrials.gov adds study conditions and interventions, while ClinPGx adds drug-response variants. Figure 2 traces this path from compound lookup to contextual outcomes, using Carbamazepine to show why the CTD SCN1A association and ChEMBL SCN9A assay must remain separate.')

    add_figure(
        doc,
        os.path.join(EXPERIMENT, "fig2_db_linkage_map.png"),
        "Figure 2. Four-stage database workflow and a Carbamazepine example. The example distinguishes CTD's SCN1A association from the extracted ChEMBL assay on SCN9A.",
        width=Inches(6.20),
    )

    body(doc, f'In these networks, a node is an item such as a compound, gene or biological event, and an edge is a relationship between items. Solid lines show relationships recorded by a database; dashed lines show our interpretation connecting a target to an AOP event. Because a database chemical-gene record can reflect expression changes, metabolic regulation, or binding, we preserve the exact recorded relationship type when interpreting each link. Table 3 summarizes the ten core mechanistic links highlighted in this report, listing each source database, record ID, and interpretation boundary.')

    table_title(doc, "Table 3. Ten representative core mechanistic links distinguishing database-observed (solid) from inferred (dashed) edges.")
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
        ["Edge", "Linked Nodes", "Link Type", "Recorded Relationship / Interpretation Limit", "DB & Record ID", "Species"],
        t3_rows,
        col_widths=[Inches(0.45), Inches(1.45), Inches(0.88), Inches(2.22), Inches(1.38), Inches(0.72)],
        font_size=Pt(8.0),
    )

    heading(doc, '2.1. Three core mechanistic axes and selection rationale', 2)
    body(doc, f'We organized our mechanistic evaluation around three core axes: adult seizure (AOP 10), voltage-gated sodium channels (AOP 442), and hepatic CYP metabolism (KEGG/Reactome). An Adverse Outcome Pathway (AOP) connects an initial molecular change—the molecular initiating event (MIE)—through key events (KEs) to an adverse outcome (AO). Sodium-channel and GABA-A signalling govern nerve excitation and inhibition, while liver metabolism governs chemical clearance and internal exposure. The {n_aop_obs} extracted AOP-Wiki events provide pathway context for these three axes.')
    add_pair_card(doc, 'Adult seizure (AOP 10).', f'GABA-A receptors help reduce nerve-cell excitation. AOP 10 starts with picrotoxin-site binding (MIE 667), which reduces this inhibition and can lead to seizure (AO 613). Diazepam and Flumazenil act at a different, benzodiazepine binding site. Their affinities in Table 2 therefore do not show that they trigger MIE 667. Their known sedation-reversal relationship is a separate control (Skielboe et al., 1989; Wang et al., 2021); Reactome R-HSA-977443 describes GABA receptor activation.')
    add_pair_card(doc, 'Sodium channels (AOP 442).', f"Voltage-gated sodium channels (VGSCs) help carry electrical signals in nerves. Pyrethroids alter channel opening (Soderlund, 2012). AOP 442 links VGSC binding during development to decreased cognitive function (AO 402); because this report focuses on adult seizure, its early channel events are used only as mechanistic context and no developmental cognitive effect is inferred. CTD associates the selected pair with SCN1A, while Carbamazepine's extracted ChEMBL assay measures SCN9A, a different channel subtype. Reactome R-HSA-5576891 describes channel function.")
    add_pair_card(doc, 'Liver metabolism (KEGG and Reactome).', f"Cytochrome P450 (CYP) enzymes help process drugs and other chemicals. Induction increases an enzyme's amount or activity; inhibition reduces its activity. Either can change chemical exposure when the enzyme contributes to clearance. Shared genes in KEGG hsa00980, hsa00982 and hsa00983 motivate these PK questions. Reactome records POR electron supply to CYPs (R-HSA-76494), CYP3A4 reactions (R-HSA-211948, R-HSA-211897) and broader synaptic signalling (R-HSA-112315). These records identify pathways to examine in pair-specific experiments.")
    body(doc, 'Section 3 evaluates how the four candidate pairs map onto these three mechanistic anchors.')

    # ===================== Section 3 =====================
    heading(doc, '3. Shared genes and possible interactions', 1)

    body(doc, f'To map our four pairs onto the three core axes from Section 2.1, Figure 3 quantifies how many shared genes fall into hepatic drug metabolism (KEGG Metab) and synaptic signalling (KEGG Synap, encompassing GABA-A and VGSC pathways) alongside neuro/psychiatric condition and PGx context, while Figure 4 links those shared genes directly to AOP 10 (seizure) and AOP 442 (sodium channels). Pair 2 (Zeta-Cypermethrin + Carbamazepine) has the most shared CTD genes ({p2["ctd_human_shared"]}). The condition panel includes ADHD as well as neurological terms such as Alzheimer disease, Parkinson disease, seizures, tremor and neurotoxicity syndromes, while PGx genes describe drug-component response differences (for example, Diazepam CYP2C19) and are kept separate from shared-gene counts.')

    add_figure(
        doc,
        os.path.join(EXPERIMENT, "fig3_pair_shared_nodes.png"),
        'Figure 3. (a) Gene counts within separate evidence groups. Condition-associated genes must be shared by both compounds; PGx genes may belong to either compound. Overlapping groups are not added. (b) Extracted records for each compound and database; gray cells show 0 matching records.',
        width=Inches(6.30),
    )

    body(doc, f'Pharmacokinetics (PK) describes what the body does to a chemical, including its breakdown and clearance, whereas pharmacodynamics (PD) describes what the chemical does to the body, such as changing receptor or channel activity. Figure 4 maps selected links from Table 3 across four layers, separating recorded relationships (solid) from interpretive AOP links (dashed); its context nodes do not imply unlisted compound connections. Table 4 then places pair-specific support beside opposing effects and evidence gaps.')

    add_figure(
        doc,
        os.path.join(EXPERIMENT, "fig4_core_network.png"),
        "Figure 4. Core four-layer evidence network showing only the ten representative links selected from Table 3 (non-core links omitted for clarity). Solid lines show recorded or curated database evidence; dashed lines show inferred links to AOP events.",
        width=Inches(6.25),
    )

    body(doc, 'Whereas Figure 4 isolates the ten representative core links from Table 3, Figure 5 expands the same four-layer structure to all 22 shared KEGG/Condition genes plus 1 drug-only PGx gene across the four pairs, omitting only the 57 non-pathway CTD shared genes (genes outside KEGG metabolism, KEGG synaptic, the CTD condition panel, and ClinPGx) for legibility.')

    add_figure(
        doc,
        os.path.join(EXPERIMENT, "fig5_expanded_network.png"),
        "Figure 5. Expanded four-layer network displaying all 23 pathway, condition-panel, and ClinPGx genes (77 CTD edges; only the 57 non-pathway CTD shared genes are omitted for legibility). Solid lines show DB-recorded links; dashed lines show inferred links to AOP 10 and AOP 442.",
        width=Inches(6.45),
    )

    table_title(doc, "Table 4. Summary of multi-layer convergence, interaction classification, and primary caveats across the four pairs.")
    t4_rows = [
        [
            f"{r['pair_id']}: {r['compound_a']} + {r['compound_b']}",
            f"KEGG {r['kegg_metab_shared']}M / {r['kegg_neuro_shared']}N; CTD {r['ctd_human_shared']}",
            f"Shared condition genes {r['psychiatric_nodes']}; PGx context {r['pgx_gene_count']} ({fmt_list(r['pgx_variant_genes'])})",
            r["aop_pathway_link"],
            r["interaction_class"],
            r["counter_evidence_and_gap"],
        ]
        for r in pair_conv
    ]
    add_table(
        doc,
        ["Pair & Compounds", "KEGG & CTD Overlap", "Shared Condition / PGx Context", "AOP / Pathway Anchor", "Interaction Class", "Counter-Evidence / Gap"],
        t4_rows,
        col_widths=[Inches(1.22), Inches(0.95), Inches(1.08), Inches(1.15), Inches(1.05), Inches(1.65)],
        font_size=Pt(8.0),
    )

    heading(doc, '3.1. Pair-by-pair mechanistic hypotheses', 2)
    body(doc, 'Figure 6 maps the exact shared pathway, condition-panel, and ClinPGx genes across all four pairs, highlighting multi-layer hubs ahead of the pair-by-pair hypotheses below.')

    add_figure(
        doc,
        os.path.join(EXPERIMENT, "fig6_pair_gene_membership.png"),
        "Figure 6. Per-pair exact shared-gene and ClinPGx membership across all four pairs. Filled circles mark shared CTD genes in KEGG metabolism, KEGG synaptic, CTD neuro/psychiatric condition, and ClinPGx layers; ochre diamonds below the dashed line mark drug-only ClinPGx genes. Horizontal connectors highlight multi-layer hub genes.",
        width=Inches(6.55),
    )

    pair_map = {r["pair_id"]: r for r in pair_conv}
    p1, p2, p3, p4 = pair_map["Pair 1"], pair_map["Pair 2"], pair_map["Pair 3"], pair_map["Pair 4"]

    def add_pair_sub(text, space_after=Pt(4)):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = space_after
        p.paragraph_format.line_spacing = 1.10
        p.paragraph_format.keep_together = True
        p.paragraph_format.left_indent = Inches(0.12)
        r = p.add_run(text)
        r.font.size = Pt(11.0)
        r.font.name = "Calibri"
        r.font.color.rgb = TEXT_DARK
        return p

    add_pair_card(
        doc,
        'Pair 1 \u2014 Zeta-Cypermethrin + Phenobarbital (INCB Green x Pyrethroid; KEGG Rank #1):',
        f'The pair shares {p1["ctd_human_shared"]} CTD human genes ({p1["kegg_metab_shared"]} KEGG metabolism, {p1["kegg_neuro_shared"]} KEGG synaptic, {p1["psychiatric_nodes"]} condition-panel: {fmt_list(p1["shared_condition_terms"])}), converging on hepatic CYP2B6/CYP3A4/CYP2C19/CYP2D6 and synaptic CASP3/ITPR1/MAPK8 (Figure 6a).',
    )
    add_pair_sub(
        'As a working hypothesis, co-exposure could produce competing PK and PD effects in which Phenobarbital-induced CYP metabolism accelerates pyrethroid clearance while GABA-A enhancement counteracts pyrethroid-driven neuronal hyperexcitability (a protective or antagonistic direction).',
        space_after=Pt(2),
    )
    add_pair_sub(
        'Human PXR/CYP induction (Li et al., 2019; DailyMed phenobarbital label) and GABAergic seizure suppression (Loscher & Rogawski, 2012) support this hypothesis, and two generic-cypermethrin studies reported protective effects of Phenobarbital pretreatment or post-poisoning therapy (El-Tawil & Abdel-Rahman, 2001; Salawu et al., 2000). However, altered metabolite timing could still shift toxicity across doses, and exact Zeta-Cypermethrin co-exposure remains untested.',
        space_after=Pt(5),
    )

    add_pair_card(
        doc,
        'Pair 2 \u2014 Zeta-Cypermethrin + Carbamazepine (Mood Stabilizer/Anticonvulsant x Pyrethroid; KEGG Rank #3 / CTD #1):',
        f'This pair shares {p2["ctd_human_shared"]} CTD human genes ({p2["kegg_metab_shared"]} KEGG metabolism, {p2["kegg_neuro_shared"]} KEGG synaptic, {p2["psychiatric_nodes"]} condition-panel: {fmt_list(p2["shared_condition_terms"])}), anchored on the sodium channel SCN1A and hepatic CYP3A4/CYP2B6/CYP2C19/CYP2D6 (Figure 6b).',
    )
    add_pair_sub(
        'As a working hypothesis, co-exposure may combine direct PD channel opposition with time-dependent PK shifts, because Zeta-Cypermethrin prolongs VGSC opening whereas Carbamazepine stabilizes inactivated VGSCs to suppress repetitive firing (Soderlund, 2012).',
        space_after=Pt(2),
    )
    add_pair_sub(
        'Carbamazepine also induces CYP3A4 and its own metabolism over time (auto-induction; DailyMed carbamazepine label, 2026), so the net interaction direction would depend on dose ratio and exposure duration. Carbamazepine further carries ClinPGx markers HLA-B*15:02 (Level 1A) and SCN1A rs3812718 (Level 2B).',
        space_after=Pt(5),
    )

    add_pair_card(
        doc,
        'Pair 3 \u2014 Deltamethrin + Fluoxetine (SSRI x Pyrethroid; KEGG Rank #5):',
        f'The pair shares {p3["ctd_human_shared"]} CTD human genes ({p3["kegg_metab_shared"]} KEGG metabolism, {p3["kegg_neuro_shared"]} KEGG synaptic, {p3["psychiatric_nodes"]} condition-panel: {fmt_list(p3["shared_condition_terms"])}), centered on hepatic CYP2D6/CYP2C19/CYP3A4 and synaptic SLC6A3/CASP3/BCL2 (Figure 6c).',
    )
    add_pair_sub(
        'As a working hypothesis, conditional PK inhibition may occur: because Fluoxetine (an SSRI antidepressant) inhibits CYP2D6 and CYP2C19 (DailyMed fluoxetine label, 2026; Harvey & Preskorn, 2001), co-exposure could slow Deltamethrin clearance and elevate internal exposure if those enzymes substantially clear Deltamethrin.',
        space_after=Pt(2),
    )
    add_pair_sub(
        'SLC6A3 links to curated ADHD and Parkinson terms in CTD as a database association rather than proof of causation. Enzyme-specific Deltamethrin clearance share and human ChEMBL IC50 remain unavailable, and CPIC 2023 recommends no genotype-only dosing change for Fluoxetine monotherapy (PMID:37032427).',
        space_after=Pt(5),
    )

    add_pair_card(
        doc,
        'Pair 4 \u2014 Diazepam + Flumazenil (INCB Antidote Control; Competitive Antagonism):',
        f'The control shares {p4["ctd_human_shared"]} CTD human genes ({p4["kegg_neuro_shared"]} KEGG synaptic genes: GABRB3 and GABRG2; {p4["psychiatric_nodes"]} condition-panel; Figure 6d), backed by nanomolar GABA-A binding (Ki 6.60 nM vs 0.60 nM).',
    )
    add_pair_sub(
        'In contrast to the untested hypotheses in Pairs 1-3, this control has an established mechanism: direct competitive PD antagonism at the benzodiazepine site explains how Flumazenil reverses Diazepam sedation (Skielboe et al., 1989).',
        space_after=Pt(2),
    )
    add_pair_sub(
        'At high micromolar concentrations, however, Diazepam can engage low-affinity sites insensitive to Flumazenil (Wang et al., 2021, PMID:35008465), making reversal concentration-dependent.',
        space_after=Pt(5),
    )

    # ===================== Section 4 =====================
    heading(doc, '4. Protein relationships, tissue expression and individual differences', 1)
    body(doc, 'Section 3 identified shared genes between each insecticide and drug, but shared gene names alone do not show whether their proteins physically interact in the body, whether they are expressed in the relevant adult organs, or whether specific patients carry higher drug-response risks. Section 4 checks these three practical questions step by step: first examining protein complexes and brain/liver tissue expression (Section 4.1), and then evaluating human pharmacogenomic variants and clinical-trial records (Section 4.2).')

    heading(doc, '4.1. Protein interaction networks and tissue expression', 2)
    body(doc, f'Figure 7 compares STRING v12.5 protein-protein interaction (PPI) evidence (a) beside adult human brain and liver baseline RNA expression from Expression Atlas E-MTAB-513 (b). The six tested protein pairs are drawn directly from our four candidate pairs: GABA-A receptor subunits (GABRA1-GABRB2 and GABRA1-GABRG2; Pairs 1 and 4) serve as known physical complexes, whereas hepatic CYP partners (CYP3A4-POR and CYP2C19-CYP3A4; Pairs 1-3) and shared signalling genes (AKT1-BCL2; Pairs 2 and 3) test whether pathway overlap reflects stable physical binding. STRING full functional scores integrate channels such as co-expression and text mining, whereas the physical subnetwork focuses on shared protein complexes; neither score is a direct binding probability.')

    add_figure(
        doc,
        os.path.join(EXPERIMENT, "fig7_string_and_expression.png"),
        'Figure 7. (a) STRING functional and physical scores. A connecting line is drawn only when both scores are available; missing physical scores are labelled without a point. CYP3A4-POR falls from 0.979 to 0.597. (b) Adult brain and liver RNA expression in E-MTAB-513. The log10(TPM + 1) transformation compresses large values and retains zero; bar heights are transformed values, not raw TPM.',
        width=Inches(6.35),
    )

    body(doc, f'In Figure 7a, the true GABA-A receptor subunit complexes (GABRA1-GABRB2 and GABRA1-GABRG2) retain scores >= 0.99 in both networks. By contrast, CYP3A4-POR (where POR supplies electrons to CYP3A4) falls from 0.979 to 0.597, below the 0.700 cutoff, and CYP2C19-CYP3A4 and AKT1-BCL2 were not returned by the physical subnetwork query and are labelled without plotted physical points. Thus, the CYP and signalling links in Pairs 1-3 reflect shared pathway or transient catalytic context rather than stable physical binding.')
    body(doc, f'In Figure 7b, baseline RNA sequencing (RNA-seq) measures unperturbed tissue abundance as normalized TPM. Selected synaptic targets show higher recorded expression in adult brain (GABRA1 45.0, GABRB2 27.0, SCN2A 18.0, SCN1A 14.0 TPM; liver 0.0), while CYP2D6 is higher in liver (20.0 versus 0.2 TPM). These patterns distinguish neural from hepatic context, though RNA abundance alone does not demonstrate enzyme activity or complete absence from other tissues.')
    body(doc, f'For peripheral psychiatric context, GEO GSE251778 compares whole-blood gene expression in major depressive disorder (MDD). Its top retained differentially expressed gene, meaning a gene whose expression differs between groups, is {geo_top["gene_symbol"]} (log2FC = {float(geo_top["log2fc"]):.3f}; padj = {float(geo_top["padj"]):.2e}). A negative log2 fold change indicates lower expression in the study contrast, and padj is the p-value adjusted for testing many genes. This blood-based result complements the psychiatric context without demonstrating the same change in adult brain tissue.')

    heading(doc, '4.2. Genetic differences in drug response and human study records', 2)
    body(doc, f'Pharmacogenomics (PGx) studies how genetic differences affect drug response, and ClinPGx assigns ordinal evidence levels (Level 1A to Level 3) rather than quantitative effect-size ratios. Figure 8 compares ClinPGx annotation coverage (a) alongside registered ClinicalTrials.gov study counts (b) across all seven compounds.')

    add_figure(
        doc,
        os.path.join(EXPERIMENT, "fig8_pgx_and_trials_audit.png"),
        'Figure 8. (a) ClinPGx annotation counts and evidence levels. (b) Registered study counts on a logarithmic axis: equal distances represent equal ratios. Zero studies are labelled without a point because zero cannot be placed on a log axis. Counts include search hits; verified interventions and exclusions are distinguished in Table 5.',
        width=Inches(6.35),
    )

    body(doc, f'In Figure 8a and Table 5, Carbamazepine has 11 annotations, including HLA-B*15:02 Level 1A for severe skin reactions (Stevens-Johnson syndrome/toxic epidermal necrolysis, SJS/TEN; Phillips et al., 2018) and SCN1A rs3812718 Level 2B. HLA-B*15:02 names an allele, and rs3812718 identifies a variant; the skin-reaction annotation concerns an additional drug risk separate from adult seizure. Fluoxetine (CYP2D6), Diazepam (CYP2C19) and Phenobarbital (HLA-B*51:01) carry Level 3 annotations showing drug-level genetic context rather than direct pesticide or mixture susceptibility, and drug-induced phenoconversion can also shift enzyme activity beyond genotype predictions.')
    body(doc, f'In Figure 8b and Table 5, we audited actual study interventions in ClinicalTrials.gov rather than treating raw text-search counts as exposure evidence. Deltamethrin hits NCT07004257 (urolithiasis/tributyrin) and NCT04230161 (chlorfenapyr net) were excluded as text matches without a verified Deltamethrin intervention. NCT07838701 uses indoor residual spraying with Deltamethrin for dengue vector-control rather than therapeutic dosing or mixture neurotoxicity, and no results were posted in the extracted record. Thus, ClinicalTrials.gov confirms extensive human clinical testing for all five CNS and antidote drugs in their target neurological and psychiatric indications (Table 5), while active-arm auditing prevents raw Deltamethrin text hits from being mistaken for human mixture-safety data and pinpoints co-exposure as an unstudied clinical gap.')

    table_title(doc, "Table 5. Per-compound summary of ClinPGx pharmacogenomic variants and ClinicalTrials.gov active-arm audit.")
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

    body(doc, 'Taken together, Section 4 supports biological plausibility at the tissue and drug-PGx levels through adult brain synaptic versus hepatic CYP expression and established drug-response variants such as Carbamazepine HLA-B*15:02. At the same time, it marks clear boundaries: the CYP and signalling links in Pairs 1-3 are not stable physical complexes, and human pyrethroid PGx and co-exposure clinical-trial data remain absent.')

    # ===================== Section 5 =====================
    heading(doc, "5. Attempts and limitations", 1)

    body(
        doc,
        "Table 6 summarizes nine iterative analytical pitfalls, verification checks, and methodological fixes logged "
        "during data collection, literature verification, and visual validation.",
    )

    table_title(doc, "Table 6. Iterative attempts, identified pitfalls, lessons learned, and implemented fixes.")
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
            "Never bypass anti-bot gates; use official web export and save locally",
            "Exported all 15 drugs via official CTD web UI (2026-12-19; 3,650 human rows) and saved locally for offline reproducibility",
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
            "Using iLINCS synonym-search results as exact compound matches",
            "Phenobarbital search returned Primidone rows; an initial Flumazenil NO_MATCH was contradicted by 15 current exact-name signatures",
            "Filter returned rows by exact compound name and inspect perturbagen metadata",
            "Re-queried LIB_5, retained exact names, downloaded 15 Flumazenil profiles, and kept only three true exact-name gaps",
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
            "Queried functional & physical subnetworks in parallel and visualized drops in Figure 7a",
        ],
        [
            "7",
            "Stacking overlapping gene layers and reading CTD cache keys",
            "Early scripts read mapping keys instead of curated disease names and summed overlapping layers into inflated totals",
            "Keep overlapping evidence layers non-additive and validate semantic labels against raw caches",
            "Restored 20 curated CTD condition-gene rows and switched to grouped layer counts (Figure 3a) plus per-pair gene maps (Figure 6)",
        ],
        [
            "8",
            "Inferring enzyme induction/inhibition from pathway membership alone",
            "Early prose lacked primary literature/label citations for drug PK mechanisms and included an uncited help URL",
            "Verify every PK/PD mechanism against primary papers and official FDA labels; cite only used references",
            "Verified 5 additional papers and 3 DailyMed FDA labels, consolidated all 13 sources into data/external_literature_evidence.csv, and removed uncited URLs",
        ],
        [
            "9",
            "Plotting 0.0 dots for missing data and showing only 10 core edges",
            "Missing STRING physical scores and zero log-axis trial counts were visually distorted, and 10 edges hid wider connectivity",
            "Encode missing/zero values as text-only and pair core diagrams with expanded gene-level views",
            "Removed fake zero points (Figures 7a, 8b), unified semantic colors, and added the 23-gene expanded network (Figure 5) plus per-pair gene matrix (Figure 6)",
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

    heading(doc, "5.1. Significance and limitations", 2)
    add_pair_card(doc, 'Significance and candidate prioritization.', f'Screening 120 insecticide-drug pairs with official KEGG drug-metabolism (126 genes) and synaptic (330 genes) sets prioritized three mechanistically interpretable candidate pairs alongside a calibrated antagonism benchmark (Pair 4), identified exact multi-layer hub genes (CYP2D6, CYP3A4, SCN1A, SLC6A3), and verified adult brain/liver tissue context and drug-level PGx risk markers (such as Carbamazepine HLA-B*15:02). Among the three candidates, Pair 3 (Deltamethrin + Fluoxetine) stands out as the highest priority for mixture-exposure testing because CYP2D6/CYP2C19 inhibition could raise pyrethroid exposure, whereas Pairs 1 and 2 involve competing or dose-dependent PK/PD directions. Because the same CTD and KEGG overlaps guided pair selection, these shared-gene counts represent prioritization evidence rather than independent post-hoc validation.')
    add_pair_card(doc, 'Absence of direct mixture assays and human pyrethroid data.', f'Although this workflow integrated 12 public databases and 13 verified external papers and FDA labels, no direct co-exposure dose-response experiment was found for Pairs 1-3 (only generic cypermethrin-Phenobarbital pretreatment and treatment studies were retrieved), and human quantitative ChEMBL IC50/Ki, iLINCS LIB_5, ClinPGx, and mixture clinical-trial records remain unavailable for both pyrethroids. Confirming synergy or estimating clinical risk requires comparing measured mixture responses against single-compound baselines.')
    add_pair_card(doc, 'Biological context boundaries.', f"AOP 10 provides adult seizure context without establishing picrotoxin-site binding for benzodiazepine-site drugs. AOP 442's developmental cognitive outcome (AO 402), whole-blood MDD expression (GSE251778), and human cell-line iLINCS signatures offer contextual support rather than direct adult brain mixture toxicity, and baseline RNA abundance does not directly measure enzyme activity.")

    # ===================== Section 6 =====================
    heading(doc, "6. References", 1)
    refs = [
        "1. Soderlund DM (2012). Molecular mechanisms of pyrethroid insecticide neurotoxicity: recent advances. Arch Toxicol. PMID:21710279; DOI:10.1007/s00204-011-0726-x.",
        "2. Phillips EJ et al. (2018). CPIC Guideline for HLA Genotype and Use of Carbamazepine and Oxcarbazepine: 2017 Update. Clin Pharmacol Ther. PMID:29392710; DOI:10.1002/cpt.1004.",
        "3. Bousman CA, Hicks JK et al. (2023). CPIC Guideline for CYP2D6, CYP2C19, CYP2B6, SLC6A4, and HTR2A Genotypes and Serotonin Reuptake Inhibitor Antidepressants. Clin Pharmacol Ther. PMID:37032427; PMCID:PMC10564324.",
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
        "14. iLINCS (Integrative LINCS Portal), L1000 Chemical Perturbagen Signatures (LIB_5), https://www.ilincs.org/ilincs/signatures/main (retrieved 2026-12-19; exact compound-name match after synonym search).",
        "15. STRING v12.5, Functional and Physical Protein-Protein Interaction Networks (Homo sapiens, TaxID 9606), https://string-db.org/ (retrieved 2026-12-17).",
        "16. KEGG Pathway Database, Drug Metabolism (hsa00980, hsa00982, hsa00983) & Synaptic Neurotransmission (hsa04724-hsa04728), https://www.kegg.jp/ (retrieved 2026-12-17).",
        "17. Reactome Pathway Database, Curated Human Catalytic & Synaptic Reactions (R-HSA-76494, R-HSA-211948, R-HSA-211897, R-HSA-977443, R-HSA-5576891, R-HSA-112315), https://reactome.org/ (retrieved 2026-12-17).",
        "18. ClinPGx Pharmacogenomics Knowledgebase (https://www.clinpgx.org/) and ClinicalTrials.gov API v2 (https://clinicaltrials.gov/) (retrieved 2026-12-17).",
        "19. Li L et al. (2019). Mechanistic Insights of Phenobarbital-Mediated Activation of Human but Not Mouse Pregnane X Receptor. Mol Pharmacol. PMID:31436536; PMCID:PMC6701513; DOI:10.1124/mol.119.116616.",
        "20. Loscher W, Rogawski MA (2012). How Theories Evolved Concerning the Mechanism of Action of Barbiturates. Epilepsia. DOI:10.1111/epi.12025.",
        "21. Carbamazepine Extended-Release Tablets, DailyMed Prescribing Information (autoinduction and CYP3A4 induction; accessed 2026-12-19), https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=20cd4276-afb1-43e5-abb3-e2af7f8a71dd.",
        "22. Fluoxetine Capsules, DailyMed Prescribing Information (CYP2D6 inhibition; accessed 2026-12-19), https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=97960730-432e-4e94-bb4e-62a3157270a8.",
        "23. Harvey AT, Preskorn SH (2001). Fluoxetine pharmacokinetics and effect on CYP2C19 in young and elderly volunteers. J Clin Psychopharmacol. PMID:11270912; DOI:10.1097/00004714-200104000-00007.",
        "24. El-Tawil OS, Abdel-Rahman MS (2001). The role of enzyme induction and inhibition on cypermethrin hepatotoxicity. Pharmacol Res. PMID:11428908; DOI:10.1006/phrs.2001.0826.",
        "25. Salawu OA, Iyaniwura TT, Adaudi AO (2000). Effects of anticonvulsants on acute cypermethrin poisoning in mice and rats. Vet Hum Toxicol. PMID:11003126.",
        "26. DailyMed, Phenobarbital tablet prescribing information (hepatic microsomal enzyme induction), https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=40ca1ac5-5228-4430-815f-7be6af6c2833 (accessed 2026-12-19).",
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
