#!/usr/bin/env python3
"""
Build report/report.docx strictly following skill/evidence-report/SKILL.md.

- Calibri 10pt body text
- Charcoal headings (#1A1A1A Title/H1, #2D3748 H2)
- Tables: light gray header (#E8EAED) with dark charcoal bold text (#1A1A1A),
  pure white body rows (#FFFFFF)
- All 6 figures embedded centered 6.3-6.5", italicized captions below
- Tables and figures first; prose 1-3 crisp sentences per paragraph
- <=10 rows per detail table; 0.7-0.75" margins; 8.0-8.5pt table font
- 10-16 pages (hard cap <= 20 pages)
- keep_with_next on headings/captions/figures; cantSplit on table rows
"""

import csv
import os
from docx import Document
from docx.shared import Inches, Pt, RGBColor, Twips
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXPERIMENT = os.path.join(ROOT, "experiment")
DATA = os.path.join(ROOT, "data")
OUTPUT = os.path.join(ROOT, "report", "report.docx")

# Colors
HEADER_BG = "E8EAED"
HEADER_FG = RGBColor(0x1A, 0x1A, 0x1A)
BODY_BG = "FFFFFF"
BODY_FG = RGBColor(0x1A, 0x1A, 0x1A)
H1_COLOR = RGBColor(0x1A, 0x1A, 0x1A)
H2_COLOR = RGBColor(0x2D, 0x37, 0x48)

# Margins
PAGE_MARGIN = Inches(0.72)

# Figure width
FIG_WIDTH = Inches(6.35)
CAP_HEIGHT = Inches(0.2)

def set_cell_bg(cell, color_hex):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), color_hex)
    tcPr.append(shd)

def set_cell_margins(cell, top=20, bottom=20, left=60, right=60):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement("w:tcMar")
    for m, v in (("top", top), ("bottom", bottom), ("left", left), ("right", right)):
        node = OxmlElement(f"w:{m}")
        node.set(qn("w:w"), str(v))
        node.set(qn("w:type"), "dxa")
        tcMar.append(node)
    tcPr.append(tcMar)

def no_autofit(table):
    table.autofit = False
    tblPr = table._tbl.tblPr
    layout = OxmlElement("w:tblLayout")
    layout.set(qn("w:type"), "fixed")
    tblPr.append(layout)

def set_row_cant_split(row):
    trPr = row._tr.get_or_add_trPr()
    cantSplit = OxmlElement("w:cantSplit")
    cantSplit.set(qn("w:val"), "1")
    trPr.append(cantSplit)

def style_header_row(row):
    set_row_cant_split(row)
    for cell in row.cells:
        set_cell_bg(cell, HEADER_BG)
        for p in cell.paragraphs:
            for run in p.runs:
                run.font.bold = True
                run.font.color.rgb = HEADER_FG

def style_body_rows(table):
    for row in table.rows[1:]:
        set_row_cant_split(row)
        for cell in row.cells:
            set_cell_bg(cell, BODY_BG)
            for p in cell.paragraphs:
                for run in p.runs:
                    run.font.color.rgb = BODY_FG

def read_csv(path):
    with open(path, newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))

def add_table_from_rows(doc, headers, rows, font_size=Pt(8.2), col_widths=None):
    table = doc.add_table(rows=1, cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    no_autofit(table)
    hdr = table.rows[0]
    for i, h in enumerate(headers):
        cell = hdr.cells[i]
        p = cell.paragraphs[0]
        p.paragraph_format.space_before = Pt(1)
        p.paragraph_format.space_after = Pt(1)
        run = p.add_run(h)
        run.font.size = font_size
        run.font.name = "Calibri"
        set_cell_margins(cell)
    for row_data in rows:
        cells = table.add_row().cells
        for i, val in enumerate(row_data):
            cell = cells[i]
            p = cell.paragraphs[0]
            p.paragraph_format.space_before = Pt(1)
            p.paragraph_format.space_after = Pt(1)
            run = p.add_run(str(val))
            run.font.size = font_size
            run.font.name = "Calibri"
            set_cell_margins(cell)
    style_header_row(hdr)
    style_body_rows(table)
    if col_widths:
        for i, w in enumerate(col_widths):
            for row in table.rows:
                row.cells[i].width = w
    return table

def heading(doc, text, level=1):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.keep_with_next = True
    run = p.add_run(text)
    run.font.bold = True
    run.font.name = "Calibri"
    if level == 1:
        run.font.size = Pt(15)
        run.font.color.rgb = H1_COLOR
    else:
        run.font.size = Pt(12)
        run.font.color.rgb = H2_COLOR
    return p

def body(doc, text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.line_spacing = 1.05
    run = p.add_run(text)
    run.font.size = Pt(10)
    run.font.name = "Calibri"
    return p

def caption(doc, text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(1)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.keep_with_next = True
    run = p.add_run(text)
    run.font.italic = True
    run.font.size = Pt(9)
    run.font.name = "Calibri"
    return p

def add_figure(doc, path, caption_text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.keep_with_next = True
    run = p.add_run()
    run.add_picture(path, width=FIG_WIDTH)
    caption(doc, caption_text)

def cell_value(d, key, default=""):
    val = d.get(key, default)
    return val if val else default

def main():
    doc = Document()
    # Core font
    style = doc.styles["Normal"]
    style.font.name = "Calibri"
    style.font.size = Pt(10)
    style.element.rPr.rFonts.set(qn("w:eastAsia"), "Calibri")
    # Section margins
    for section in doc.sections:
        section.top_margin = PAGE_MARGIN
        section.bottom_margin = PAGE_MARGIN
        section.left_margin = PAGE_MARGIN
        section.right_margin = PAGE_MARGIN

    # Read data
    db_summary = read_csv(os.path.join(EXPERIMENT, "table_1_db_summary.csv"))
    compounds = read_csv(os.path.join(DATA, "compounds_identity.csv"))
    screening = read_csv(os.path.join(EXPERIMENT, "table_0_screening_top10.csv"))
    pair_conv = read_csv(os.path.join(EXPERIMENT, "table_2_pair_convergence.csv"))
    evidence_edges = read_csv(os.path.join(EXPERIMENT, "table_3_evidence_edges.csv"))
    external_lit = read_csv(os.path.join(EXPERIMENT, "table_4_external_literature.csv"))
    chemin = read_csv(os.path.join(DATA, "chembl_bioactivity.csv"))
    ilincs = read_csv(os.path.join(DATA, "ilincs_signatures.csv"))
    aop = read_csv(os.path.join(DATA, "aopwiki_pathways.csv"))
    expr = read_csv(os.path.join(DATA, "expression_context.csv"))
    reactome = read_csv(os.path.join(DATA, "reactome_reactions.csv"))
    string = read_csv(os.path.join(DATA, "string_ppi_network.csv"))
    clinpgx = read_csv(os.path.join(DATA, "clinpgx_variants.csv"))
    trials = read_csv(os.path.join(DATA, "clinicaltrials_studies.csv"))
    ctd_chem = read_csv(os.path.join(DATA, "ctd_chemical_genes.csv"))
    ctd_psych = read_csv(os.path.join(DATA, "ctd_psychiatric_genes.csv"))
    kegg = read_csv(os.path.join(DATA, "kegg_pathways.csv"))
    attempt_log_lines = []
    with open(os.path.join(EXPERIMENT, "attempt_log.md"), encoding="utf-8") as f:
        attempt_log_lines = f.readlines()

    # ---------- Title & Abstract ----------
    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    title.paragraph_format.space_after = Pt(2)
    trun = title.add_run(
        "Multi-Database Mixture Neurotoxicity & Psychiatric-PGx Interaction Analysis"
    )
    trun.font.bold = True
    trun.font.size = Pt(15)
    trun.font.name = "Calibri"
    trun.font.color.rgb = H1_COLOR

    sub = doc.add_paragraph()
    sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    sub.paragraph_format.space_after = Pt(6)
    srun = sub.add_run("Cross-DB integration of 12 public biomedical & toxicological sources across 4 insecticide–drug/antidote candidate pairs")
    srun.font.size = Pt(10)
    srun.font.name = "Calibri"
    srun.font.italic = True
    srun.font.color.rgb = H2_COLOR

    body(doc,
        "This report integrates 12 standardized public DB extracts to evaluate shared-node convergence, "
        "mechanistic interaction hypotheses, psychiatric disease links, and inter-individual pharmacogenomic (PGx) "
        "variability across four candidate insecticide–drug/antidote pairs. The target adverse-outcome focus is adult "
        "seizure (AOP 10 AO 613), voltage-gated sodium channel (VGSC) disruption (AOP 442 MIE 1353), and hepatic CYP "
        "metabolism. Official KEGG screening of 120 insecticide–drug pairs (126 metabolism + 330 synaptic genes) "
        "identified four ranked pairs; CTD chemical-gene, psychiatric, and ClinPGx variant tables supply the shared-node "
        "and PGx evidence. No mixture assay data exist, so claims are limited to mechanistic convergence and PK/PD "
        "plausibility.")

    # ================= Section 1 — Databases Extracted & Step 1 Screening =================
    heading(doc, "Section 1 — Databases Extracted & Step 1 Screening", 1)

    body(doc,
        "Twelve standardized DB extracts (data/*.csv) were generated with provenance columns (db_name, record_id, "
        "source_url, retrieved, species, evidence_status). Table 1 summarizes the exact question each DB answered and "
        "the observed vs gap/excluded row counts.")
    # Table 1 — DB summary
    db_rows = []
    for r in db_summary:
        db_rows.append([
            r["database"],
            r["question_answered"],
            cell_value(r, "observed_rows"),
            cell_value(r, "gap_or_excluded_rows"),
            r["file_path"],
        ])
    add_table_from_rows(
        doc,
        ["Database", "Question answered", "Observed rows", "Gap/Excluded rows", "File path"],
        db_rows,
        font_size=Pt(8.0),
        col_widths=[Inches(1.2), Inches(2.6), Inches(0.7), Inches(0.85), Inches(1.8)],
    )
    caption(doc, "Table 1. Database summary (experiment/table_1_db_summary.csv).")

    heading(doc, "Section 1.1 — Compound Identity", 2)
    body(doc,
        "Compound identity was verified against PubChem CID, ChEMBL ID, and the 14-character InChIKey, and cross-checked "
        f"against the INCB control schedule. Table 2 lists the {len(compounds)} compounds used across the four candidate pairs.")
    comp_rows = []
    for r in compounds:
        comp_rows.append([
            r["compound"],
            r["cas"],
            r["pubchem_cid"],
            r["chembl_id"],
            cell_value(r, "inchikey"),
            cell_value(r, "mw"),
            cell_value(r, "incb_ids_schedule"),
        ])
    add_table_from_rows(
        doc,
        ["Compound", "CAS", "PubChem CID", "ChEMBL ID", "InChIKey (14)", "MW", "INCB schedule"],
        comp_rows,
        font_size=Pt(8.0),
        col_widths=[Inches(1.15), Inches(0.75), Inches(0.7), Inches(0.85), Inches(1.55), Inches(0.5), Inches(1.2)],
    )
    caption(doc, "Table 2. Compound identity (data/compounds_identity.csv).")

    heading(doc, "Section 1.2 — Official KEGG Screening (Step 1)", 2)
    body(doc,
        "The original 46-gene manual panel was discarded and replaced with the official KEGG pathway gene sets: three "
        "drug-metabolism pathways (hsa00980/982/983, 126 genes) and five synaptic pathways (hsa04724-28, 330 genes). "
        "A 120-pair insecticide–drug screen was run over the combined 456-gene union; Quetiapine (0-hit) was dropped. "
        "Table 2B shows the top 10 ranked pairs and the four selected candidates.")
    scr_rows = []
    for r in screening:
        scr_rows.append([
            cell_value(r, "rank"),
            r["insecticide"],
            r["drug"],
            cell_value(r, "kegg_metab"),
            cell_value(r, "kegg_neuro"),
            cell_value(r, "kegg_sum"),
            cell_value(r, "ctd_shared"),
            cell_value(r, "selection_status"),
        ])
    add_table_from_rows(
        doc,
        ["Rank", "Insecticide", "Drug", "KEGG metab", "KEGG neuro", "KEGG sum", "CTD shared", "Selection status"],
        scr_rows,
        font_size=Pt(8.0),
        col_widths=[Inches(0.45), Inches(1.15), Inches(1.0), Inches(0.65), Inches(0.7), Inches(0.65), Inches(0.7), Inches(2.0)],
    )
    caption(doc, "Table 2B. Official KEGG screening top 10 (experiment/table_0_screening_top10.csv); 126 metabolism + 330 synaptic genes, 120 pairs.")
    add_figure(doc, os.path.join(EXPERIMENT, "fig0_kegg_screening.png"),
        "Figure 0. Official KEGG screening: top 10 insecticide–drug pairs by composite KEGG + CTD shared-node score. Four candidates (Pairs 1–4) were selected from the ranked list.")

    # ================= Section 2 — Cross-DB Linkage, Bioactivity, Signatures & AOP Chains =================
    heading(doc, "Section 2 — Cross-DB Linkage, Bioactivity, Signatures & AOP Chains", 1)

    body(doc,
        "Identifier bridges connect chemical identity to gene targets and adverse-outcome pathways: CAS/CID/InChIKey -> "
        "GeneSymbol/NCBI GeneID -> UniProt/ENSP -> KEGG/Reactome/AOP/ClinPGx/NCT. Figure 1 shows the cross-DB linkage map; "
        "solid lines denote DB-observed edges while dashed lines denote analyst-inferred associations.")
    add_figure(doc, os.path.join(EXPERIMENT, "fig1_db_linkage_map.png"),
        "Figure 1. Cross-DB linkage map. Solid lines = DB-observed edges (CTD, ChEMBL, ClinPGx, KEGG, Reactome, STRING, AOP-Wiki); dashed lines = analyst-inferred associations.")

    heading(doc, "Section 2.1 — Evidence Edge Table", 2)
    body(doc,
        "Table 3 lists the curated evidence edges that connect the six compounds to shared genes, AOP events, and PGx "
        "variants, with the source DB, record IDs, and species context.")
    edge_rows = []
    for r in evidence_edges:
        edge_rows.append([
            r["edge_id"],
            r["source_node"],
            r["target_node"],
            cell_value(r, "edge_type").replace("_", " "),
            cell_value(r, "relation"),
            cell_value(r, "db_name"),
            cell_value(r, "record_id"),
            cell_value(r, "species"),
        ])
    add_table_from_rows(
        doc,
        ["Edge", "Source node", "Target node", "Type", "Relation", "DB", "Record ID", "Species"],
        edge_rows,
        font_size=Pt(7.8),
        col_widths=[Inches(0.4), Inches(1.05), Inches(1.15), Inches(0.85), Inches(1.6), Inches(0.7), Inches(1.05), Inches(0.7)],
    )
    caption(doc, "Table 3. Evidence edges (experiment/table_3_evidence_edges.csv); solid = OBSERVED, dashed = INFERRED.")

    heading(doc, "Section 2.2 — Human ChEMBL Bioactivity & iLINCS L1000 Signatures", 2)
    body(doc,
        "ChEMBL quantitative human hits were extracted separately for IC50, Ki, and EC50; AC50 from Flumazenil CYP assays "
        "was not pooled into the same potency ranking. The two pyrethroids (Zeta-Cypermethrin, Deltamethrin) returned "
        "NO_MATCH gaps (0 quantitative human records). Table 4 shows representative ChEMBL records per compound "
        "(<=10 rows).")
    # Representative ChEMBL rows: 1 exemplar per compound, plus Flumazenil CYP1A2/AC50
    chemin_by_compound = {}
    for r in chemin:
        c = r["compound"]
        chemin_by_compound.setdefault(c, []).append(r)
    chemin_rows = []
    exemplars = []
    for c in ["Zeta-Cypermethrin", "Deltamethrin", "Phenobarbital", "Carbamazepine", "Fluoxetine", "Diazepam", "Flumazenil"]:
        recs = chemin_by_compound.get(c, [])
        if not recs:
            continue
        if c in ("Zeta-Cypermethrin", "Deltamethrin"):
            exempl = recs[0]
            exempl["standard_value"] = cell_value(exempl, "standard_value", "N/A")
            exempl["standard_type"] = cell_value(exempl, "standard_type", "N/A")
            exempl["target_name"] = cell_value(exempl, "target_name", "No quantitative Homo sapiens IC50/Ki/EC50/AC50")
            exempl["assay_id"] = cell_value(exempl, "assay_id", "N/A")
            exempl["pchembl_value"] = cell_value(exempl, "pchembl_value", "N/A")
            exemplars.append((c, exempl, True))
        else:
            # pick first observed with a real value if possible
            with_val = [x for x in recs if cell_value(x, "standard_value")]
            exempl = (with_val or recs)[0]
            exemplars.append((c, exempl, False))
    for c, exempl, is_gap in exemplars:
        chemin_rows.append([
            c,
            cell_value(exempl, "record_id"),
            cell_value(exempl, "target_name"),
            cell_value(exempl, "standard_type"),
            cell_value(exempl, "standard_relation"),
            cell_value(exempl, "standard_value"),
            cell_value(exempl, "standard_units"),
            cell_value(exempl, "pchembl_value"),
            cell_value(exempl, "evidence_status"),
        ])
    add_table_from_rows(
        doc,
        ["Compound", "Record ID", "Target", "Type", "Rel.", "Value", "Units", "pChEMBL", "Status"],
        chemin_rows,
        font_size=Pt(7.6),
        col_widths=[Inches(1.05), Inches(1.05), Inches(1.55), Inches(0.5), Inches(0.4), Inches(0.75), Inches(0.5), Inches(0.6), Inches(0.85)],
    )
    caption(doc, "Table 4. Representative ChEMBL human bioactivity records per compound (data/chembl_bioactivity.csv, <=10 rows). AC50 not pooled with IC50/Ki.")

    body(doc,
        "iLINCS L1000 transcriptomic signatures were queried by treatment name; the two pyrethroids, Phenobarbital, and "
        "Flumazenil returned NO_MATCH (coverage gap), while Carbamazepine, Fluoxetine, and Diazepam returned observed "
        "records across neuro/ liver/ vascular cell lines. Three MoA/Target bridge queries (sodium channel, GABA, CYP3A4) "
        "were added to support pathway mapping. Table 4B shows <=10 representative iLINCS records.")
    ilincs_rows = []
    ilincs_obs = [r for r in ilincs if r["evidence_status"] == "OBSERVED"]
    for r in ilincs_obs[:9]:
        ilincs_rows.append([
            r["compound"],
            cell_value(r, "record_id"),
            cell_value(r, "library"),
            cell_value(r, "cell_line"),
            cell_value(r, "concentration"),
            cell_value(r, "time_point"),
            cell_value(r, "condition_or_context"),
        ])
    add_table_from_rows(
        doc,
        ["Compound", "Record ID", "Library", "Cell line", "Dose", "Time", "Context"],
        ilincs_rows,
        font_size=Pt(7.8),
        col_widths=[Inches(1.1), Inches(1.1), Inches(0.7), Inches(0.65), Inches(0.7), Inches(0.65), Inches(2.1)],
    )
    caption(doc, "Table 4B. Representative iLINCS L1000 observed records (data/ilincs_signatures.csv, <=10 rows); 4 NO_MATCH rows excluded.")

    heading(doc, "Section 2.3 — AOP Event Chains", 2)
    body(doc,
        "Two AOP-Wiki pathways were parsed from the official HTML pages: AOP 10 (adult seizure, picrotoxin site of iGABAR) "
        "and AOP 442 (VGSC disruption; note that the downstream AO is developmental, but the MIE/KE are used here for VGSC "
        "target context). AOP 646 is marked EXCLUDED_DO_NOT_CITE and is never used as interaction evidence. Table 5 lists "
        "the observed MIE/KE/AO events.")
    aop_rows = []
    aop_obs = [r for r in aop if r["evidence_status"] == "OBSERVED"]
    for r in aop_obs:
        aop_rows.append([
            r["aop_id"],
            cell_value(r, "event_role"),
            cell_value(r, "event_id"),
            r["event_title"],
            cell_value(r, "species"),
            cell_value(r, "evidence_status"),
        ])
    add_table_from_rows(
        doc,
        ["AOP ID", "Role", "Event ID", "Event title", "Species", "Status"],
        aop_rows,
        font_size=Pt(7.8),
        col_widths=[Inches(0.55), Inches(0.55), Inches(0.6), Inches(2.6), Inches(1.0), Inches(0.7)],
    )
    caption(doc, "Table 5. AOP-Wiki observed event chains (data/aopwiki_pathways.csv); AOP 646 excluded (EXCLUDED_DO_NOT_CITE).")

    # ================= Section 3 — Candidate Pairs, Shared Nodes & Per-Pair Cards =================
    heading(doc, "Section 3 — Candidate Pairs, Shared Nodes & Per-Pair Cards", 1)

    body(doc,
        "Four candidate pairs were selected from the official KEGG screen. Figure 2 shows the multi-layer shared-node counts "
        "(KEGG metabolism, KEGG synaptic, CTD human, psychiatric nodes) for each pair, with Pair 2 reaching the highest "
        "composite node count (66). Figure 3 shows the integrated cross-DB network.")
    add_figure(doc, os.path.join(EXPERIMENT, "fig2_pair_shared_nodes.png"),
        "Figure 2. Multi-layer shared-node counts per candidate pair (KEGG metabolism, KEGG synaptic, CTD human, psychiatric nodes).")
    add_figure(doc, os.path.join(EXPERIMENT, "fig3_integrated_network.png"),
        "Figure 3. Integrated cross-DB network for the four candidate pairs; solid edges = DB-observed, dashed edges = analyst-inferred.")
    body(doc,
        "Table 6 summarizes shared-node counts, PGx variant genes, psychiatric nodes, the AOP pathway link, the interaction "
        "classification, the classification basis, and counter-evidence/missingness for each pair.")
    pair_rows = []
    for r in pair_conv:
        pair_rows.append([
            r["pair_id"],
            r["compound_a"],
            r["compound_b"],
            cell_value(r, "role"),
            cell_value(r, "kegg_metab_shared"),
            cell_value(r, "kegg_neuro_shared"),
            cell_value(r, "ctd_human_shared"),
            cell_value(r, "pgx_gene_count"),
            cell_value(r, "psychiatric_nodes"),
            cell_value(r, "total_composite_nodes"),
            cell_value(r, "aop_pathway_link"),
            cell_value(r, "interaction_class"),
            cell_value(r, "classification_basis"),
        ])
    add_table_from_rows(
        doc,
        ["Pair", "Compound A", "Compound B", "Role", "KEGG metab", "KEGG neuro", "CTD shared",
         "PGx genes", "Psych nodes", "Composite nodes", "AOP link", "Class", "Basis"],
        pair_rows,
        font_size=Pt(7.4),
        col_widths=[Inches(0.45), Inches(1.0), Inches(1.0), Inches(1.35), Inches(0.55), Inches(0.55), Inches(0.55),
                    Inches(0.5), Inches(0.5), Inches(0.6), Inches(0.85), Inches(0.85), Inches(1.2)],
    )
    caption(doc, "Table 6. Candidate pair convergence (experiment/table_2_pair_convergence.csv).")

    heading(doc, "Section 3.1 — Per-Pair Mechanistic Cards", 2)
    body(doc,
        "Each pair is summarized in 2–3 sentences covering shared KEGG/CTD/psychiatric/PGx counts, the PK/PD mechanism, and "
        "counter-evidence or missingness.")

    pair_cards = [
        ("Pair 1 — Zeta-Cypermethrin + Phenobarbital (INCB Green x Pyrethroid, KEGG Rank #1)",
         "This pair shares 10 KEGG metabolism, 7 KEGG synaptic, and 35 CTD human genes, with 6 psychiatric nodes "
         "(BCL2, CASP3, CYP2D6, SCN1A) and 42 composite nodes. Phenobarbital induces CYP2B6/3A4 while acting as a GABA-A "
         "PAM opposing the AOP 10 seizure outcome, producing a mixed PK-induction + PD-opposing profile. Counter-evidence: "
         "the pyrethroid lacks ClinPGx, iLINCS, and ClinicalTrials human data, and Phenobarbital suppresses rather than "
         "augments seizures."),
        ("Pair 2 — Zeta-Cypermethrin + Carbamazepine (Psychiatric-Neuro x Pyrethroid, KEGG Rank #2 / CTD #1)",
         "This pair shows the highest CTD shared-gene count (58) and 16 KEGG genes, with 5 psychiatric nodes and 66 composite "
         "nodes. Both compounds converge on SCN1A (VGSC) with opposing gating effects (carbamazepine blocks, pyrethroids "
         "prolong opening), and carbamazepine induces CYP3A4. ClinPGx adds CYP3A4 (Level 3), HLA-B*15:02 (Level 1A), and "
         "SCN1A rs3812718 (Level 2B). Counter-evidence: the net VGSC effect depends on dose and CYP3A4 induction."),
        ("Pair 3 — Deltamethrin + Fluoxetine (SSRI x Pyrethroid, KEGG Rank #3)",
         "This pair shares 6 KEGG metabolism, 9 KEGG synaptic, and 15 CTD human genes, with 9 psychiatric nodes "
         "(ABCB1, BCL2, BDNF, CASP3, CYP2D6, SCN2A) and 25 composite nodes. Fluoxetine and norfluoxetine inhibit CYP2D6/"
         "CYP2C19 (phenoconversion), potentially delaying pyrethroid clearance; the KEGG link is via hsa04726 serotonergic "
         "and hsa00982 CYP2C19/2D6. Counter-evidence: CPIC 2023 assigns no genotype-only dosing change for fluoxetine alone, "
         "and deltamethrin lacks human ChEMBL IC50 data."),
        ("Pair 4 — Diazepam + Flumazenil (INCB Antidote Control Pair, competitive GABA-A antagonism)",
         "This control pair shares 1 KEGG synaptic and 3 CTD human genes, with 6 psychiatric nodes (GABRA1, GABRB2) and 10 "
         "composite nodes. Flumazenil competitively displaces diazepam at the GABA-A benzodiazepine site (GABRG2 shared in CTD "
         "and ChEMBL GABA-A targets), consistent with AOP 10 (iGABAR) and KEGG hsa04727. Counter-evidence: high micromolar "
         "diazepam can bypass flumazenil via non-classical low-affinity sites (Wang et al., 2021, PMID 35008465)."),
    ]
    for title_text, body_text in pair_cards:
        heading(doc, title_text, 2)
        body(doc, body_text)

    # ================= Section 4 — Physicality, Tissue Context, Extra Credit & Literature =================
    heading(doc, "Section 4 — Physicality, Tissue Context, Extra Credit & Literature", 1)

    heading(doc, "Section 4.1 — STRING Functional vs Physical, Expression Context & Reactome", 2)
    body(doc,
        "STRING v12.5 was queried in parallel for functional and physical subnetworks. The default combined score for "
        "CYP3A4–POR is 0.979 (functional), but falls to 0.597 in the physical subnetwork (below the 0.700 cutoff), whereas "
        "GABRA1–GABRB2 remains >= 0.98 in both. Figure 4 contrasts these channels, adult brain/liver TPM (E-MTAB-513), and "
        "reactome reactions.")
    add_figure(doc, os.path.join(EXPERIMENT, "fig4_string_and_expression.png"),
        "Figure 4. (a) STRING functional vs physical scores for key pairs; (b) E-MTAB-513 adult brain vs liver baseline TPM for selected shared genes.")

    # Table 6B: STRING, expression, reactome combined (<=10 rows each, compact)
    heading(doc, "Table 6B — STRING, Expression & Reactome Context", 3)

    # STRING representative rows: focus on CYP3A4-POR, GABRA1-GABRB2, SCN1A-SCN2A, CASP3-BCL2, CYP2C19-CYP3A4
    string_focus = ["functional:POR-CYP3A4", "physical:POR-CYP3A4", "functional:GABRA1-GABRB2", "physical:GABRA1-GABRB2",
                    "functional:SCN1A-SCN2A", "physical:SCN1A-SCN2A", "functional:CASP3-BCL2", "physical:CASP3-BCL2",
                    "functional:CYP2C19-CYP3A4", "physical:CYP2C19-CYP3A4"]
    string_rows = []
    string_by_id = {r["record_id"]: r for r in string}
    for rid in string_focus:
        r = string_by_id.get(rid)
        if not r:
            continue
        string_rows.append([
            cell_value(r, "network_type"),
            f"{r['protein_a']}–{r['protein_b']}",
            cell_value(r, "combined_score"),
            cell_value(r, "escore"),
            cell_value(r, "dscore"),
            cell_value(r, "tscore"),
        ])
    add_table_from_rows(
        doc,
        ["Network", "Protein pair", "Combined", "E-score", "D-score", "T-score"],
        string_rows,
        font_size=Pt(7.8),
        col_widths=[Inches(0.85), Inches(1.7), Inches(0.75), Inches(0.65), Inches(0.65), Inches(0.65)],
    )
    caption(doc, "Table 6B-i. Selected STRING v12.5 functional vs physical scores (data/string_ppi_network.csv, <=10 rows).")

    # Expression representative rows: E-MTAB-513 baseline TPM genes
    expr_baseline = [r for r in expr if r["db_name"] == "ExpressionAtlas"]
    expr_rows = []
    for r in expr_baseline:
        expr_rows.append([
            r["gene_symbol"],
            r["tissue_or_cell"],
            cell_value(r, "brain_tpm"),
            cell_value(r, "liver_tpm"),
            cell_value(r, "evidence_status"),
        ])
    add_table_from_rows(
        doc,
        ["Gene", "Tissue/cell", "Brain TPM", "Liver TPM", "Status"],
        expr_rows,
        font_size=Pt(7.8),
        col_widths=[Inches(0.8), Inches(1.7), Inches(0.7), Inches(0.7), Inches(0.85)],
    )
    caption(doc, "Table 6B-ii. E-MTAB-513 adult brain vs liver baseline TPM (data/expression_context.csv, <=10 rows).")

    # GEO top MDD DEGs: top 10 by padj (smallest)
    geo_rows = [r for r in expr if r["db_name"] == "GEO"]
    geo_sorted = sorted(geo_rows, key=lambda x: float(x["padj"]) if x["padj"] else 1.0)
    geo_top = geo_sorted[:10]
    geo_rows_out = []
    for r in geo_top:
        raw_log2fc = cell_value(r, "log2fc")
        raw_padj = cell_value(r, "padj")
        try:
            log2fc_str = f"{float(raw_log2fc):.3f}"
        except (ValueError, TypeError):
            log2fc_str = raw_log2fc
        try:
            padj_str = f"{float(raw_padj):.2e}"
        except (ValueError, TypeError):
            padj_str = raw_padj
        geo_rows_out.append([
            cell_value(r, "gene_symbol") or "—",
            r["record_id"],
            log2fc_str,
            padj_str,
            cell_value(r, "evidence_status"),
        ])
    add_table_from_rows(
        doc,
        ["Gene", "Record ID", "log2FC", "padj", "Status"],
        geo_rows_out,
        font_size=Pt(7.8),
        col_widths=[Inches(0.7), Inches(1.7), Inches(0.7), Inches(0.85), Inches(0.85)],
    )
    caption(doc, "Table 6B-iii. Top 10 GEO GSE251778 MDD vs control DEGs by padj (data/expression_context.csv, <=10 rows).")

    # Reactome representative rows: observed reactions (interested in CYP3A4-POR, GABA-A, VGSC)
    reactome_obs = [r for r in reactome if r["evidence_status"] == "OBSERVED"]
    reactome_rows = []
    for r in reactome_obs:
        reactome_rows.append([
            r["record_id"],
            r["reaction_or_pathway"],
            cell_value(r, "functional_group"),
            cell_value(r, "evidence_status"),
        ])
    add_table_from_rows(
        doc,
        ["Record ID", "Reaction/pathway", "Functional group", "Status"],
        reactome_rows,
        font_size=Pt(7.8),
        col_widths=[Inches(1.05), Inches(2.35), Inches(1.1), Inches(0.7)],
    )
    caption(doc, "Table 6B-iv. Reactome curated human reactions (data/reactome_reactions.csv, <=10 rows).")

    heading(doc, "Section 4.2 — Extra-Credit: ClinPGx Variants & ClinicalTrials.gov Audit", 2)
    body(doc,
        "Figure 5 summarizes the extra-credit pharmacogenomic and clinical-trial audit. ClinPGx supplied Level 1A/2B/3 "
        "variant annotations for carbamazepine (HLA-B*15:02, SCN1A rs3812718, CYP3A4) and fluoxetine/diazepam CYP variants; "
        "the two pyrethroids returned NO_MATCH (pesticide coverage gap). ClinicalTrials.gov active-arm audits separated "
        "verified intervention arms from EXCLUDED_TEXT_MATCH records.")
    add_figure(doc, os.path.join(EXPERIMENT, "fig5_pgx_and_trials_audit.png"),
        "Figure 5. Extra-credit audit: ClinPGx variant levels per compound and ClinicalTrials.gov active-arm vs text-match-only audit.")

    heading(doc, "Table 7 — ClinPGx Variant Annotations", 3)
    clinpgx_rows = []
    for r in clinpgx:
        clinpgx_rows.append([
            r["compound"],
            cell_value(r, "chemical_pa_id"),
            cell_value(r, "gene_symbol"),
            cell_value(r, "variant_or_allele"),
            cell_value(r, "evidence_level"),
            cell_value(r, "phenotype_category"),
            cell_value(r, "evidence_status"),
        ])
    add_table_from_rows(
        doc,
        ["Compound", "PA ID", "Gene", "Variant/allele", "Level", "Phenotype", "Status"],
        clinpgx_rows,
        font_size=Pt(7.8),
        col_widths=[Inches(1.0), Inches(0.95), Inches(0.7), Inches(1.35), Inches(0.6), Inches(0.7), Inches(0.85)],
    )
    caption(doc, "Table 7. ClinPGx variant annotations (data/clinpgx_variants.csv, <=10 rows). Pesticide NO_MATCH gap preserved.")

    heading(doc, "Table 8 — ClinicalTrials.gov Audit", 3)
    trials_rows = []
    for r in trials:
        trials_rows.append([
            r["compound"],
            cell_value(r, "record_id"),
            cell_value(r, "total_registered_studies"),
            cell_value(r, "overall_status"),
            cell_value(r, "has_results"),
            cell_value(r, "conditions"),
            cell_value(r, "interventions"),
            cell_value(r, "evidence_status"),
        ])
    add_table_from_rows(
        doc,
        ["Compound", "Record ID", "Total studies", "Status", "Has results", "Conditions", "Interventions", "Status"],
        trials_rows,
        font_size=Pt(7.4),
        col_widths=[Inches(0.95), Inches(0.95), Inches(0.6), Inches(0.75), Inches(0.5), Inches(1.1), Inches(1.5), Inches(0.85)],
    )
    caption(doc, "Table 8. ClinicalTrials.gov audit (data/clinicaltrials_studies.csv, <=10 rows). EXCLUDED_TEXT_MATCH records lack verified intervention arms.")

    heading(doc, "Section 4.3 — External Peer-Reviewed Literature", 2)
    body(doc,
        "Table 9 lists the five verified peer-reviewed references used to anchor VGSC targeting, CPIC HLA-B*15:02 and "
        "CYP2D6/2C19 guidelines, flumazenil competitive reversal, and high-dose benzodiazepine counter-evidence.")
    lit_rows = []
    for r in external_lit:
        lit_rows.append([
            r["ref_id"],
            cell_value(r, "authors_year"),
            cell_value(r, "title"),
            cell_value(r, "journal"),
            cell_value(r, "pmid_or_doi"),
            cell_value(r, "key_finding_for_project"),
        ])
    add_table_from_rows(
        doc,
        ["Ref", "Authors (year)", "Title", "Journal", "PMID/DOI", "Key finding"],
        lit_rows,
        font_size=Pt(7.8),
        col_widths=[Inches(0.5), Inches(0.95), Inches(1.95), Inches(0.85), Inches(1.15), Inches(1.85)],
    )
    caption(doc, "Table 9. Verified peer-reviewed references (experiment/table_4_external_literature.csv).")

    # ================= Section 5 — Attempts, Limitations & References =================
    heading(doc, "Section 5 — Attempts, Limitations & References", 1)

    heading(doc, "Section 5.1 — Attempts, Mistakes & Improvements", 2)
    body(doc,
        "Table 10 summarizes the six attempts recorded in experiment/attempt_log.md, including the subjective gene-panel "
        "bias that was replaced by official KEGG sets, the CTD Altcha gate that was handled transparently, the AOP JSON "
        "parse failure that was corrected with HTML parsing, the iLINCS filter-key error, the ClinicalTrials.gov text-match "
        "pitfall, and the STRING score misinterpretation.")
    # Build attempt table from attempt_log.md (parsed manually from known content)
    attempt_rows = [
        ["1", "46-gene manual panel for candidate ranking", "Subjective gene selection bias (Sertraline vs Fluoxetine ranking distortion)", "Use public DB-defined pathway sets for reproducibility", "Discarded manual panel; replaced with KEGG hsa00980/982/983 (126) + hsa04724-28 (330); re-selected 4 pairs", "완료"],
        ["2", "ctdbase.org batchQuery re-query (2026-12-17)", "HTTP 302 + Altcha anti-bot challenge blocked automated collection", "Do not bypass bot-gate; use verified snapshots + transparent recording", "Insecticide interactions from CTD_All_Ingredients_Human_Interactions.xlsx (2026-09-21); drug screening from 2026-12-01 pre-screening + 8 non-gated APIs; evidence_status reflects this", "완료"],
        ["3", "aopwiki.org/aops/10.json & 442.json API", "Event list stored as 0 rows; aopwiki_pathways.csv had 1 row only", "JSON API schema differs from HTML; verify row counts immediately", "Reparsed official HTML pages (/aops/10, /aops/442) via BeautifulSoup; 14 MIE/KE/AO rows secured; AOP 646 marked 'Do not cite' (EXCLUDED_DO_NOT_CITE)", "완료"],
        ["4", "iLINCS SignatureMeta query by perturbagen field", "Same A375 default 3 rows (LINCSCP_1/10/100) returned for every compound", "Unknown filter key ignored by API; verify actual cell line / compound names", "Corrected filter key to 'treatment'; prioritized HEPG2/NEU/NPC; preserved pesticide NO_MATCH gaps; added 3 MoA/Target bridges", "완료"],
        ["5", "Trust Deltamethrin ClinicalTrials.gov count (13) as human safety evidence", "Included NCT07004257 (urolithiasis) & NCT04230161 (chlorfenapyr net) — no real deltamethrin arm", "Total counts alone are not human safety evidence; open armsInterventionsModule", "Added intervention-arm validation; non-arm text matches recorded as EXCLUDED_TEXT_MATCH", "완료"],
        ["6", "Interpret STRING CYP3A4–POR 0.979 as direct physical binding", "Physical subnetwork score drops to 0.597 (<0.700 cutoff); GABRA1–GABRB2 stays high", "STRING default score is integrated association across 7 channels, not direct binding probability", "Collected & visualized functional and physical subnetworks in parallel (Figure 4a); interpretation limits stated", "완료"],
    ]
    add_table_from_rows(
        doc,
        ["#", "Attempt", "Result / mistake", "Lesson learned", "Improvement", "Status"],
        attempt_rows,
        font_size=Pt(7.8),
        col_widths=[Inches(0.3), Inches(1.45), Inches(1.35), Inches(1.1), Inches(1.65), Inches(0.4)],
    )
    caption(doc, "Table 10. Attempts, mistakes & improvements (experiment/attempt_log.md, 6 attempts).")

    heading(doc, "Section 5.2 — Limitations", 2)
    body(doc,
        "Three core limitations apply: (1) no mixture assay data exist, so no claim of proven clinical synergy can be made — "
        "all pair conclusions are limited to mechanistic convergence and PK/PD plausibility; (2) CTD live re-query was gated "
        "by an Altcha anti-bot challenge on 2026-12-17, so insecticide interactions rely on the official CTD_All_Ingredients_"
        "Human_Interactions.xlsx snapshot (2026-09-21) and drug screening totals from 2026-12-01 pre-screening plus non-gated "
        "APIs (ChEMBL, KEGG, ClinPGx, etc.); (3) both pyrethroids show pesticide NO_MATCH gaps in ClinPGx, iLINCS, and "
        "ClinicalTrials.gov human data, limiting direct human pharmacogenomic and transcriptomic evidence for the insecticide "
        "side of the pairs.")
    body(doc,
        "Additional minor limitations: AOP 442's downstream adverse outcome is developmental, so only the MIE/KE are used for "
        "VGSC target context; CTD drug records for fluoxetine were drawn from an archived batchQuery with interaction counts "
        "rather than full re-query; and ClinicalTrials.gov text-match-only records were excluded from active-arm claims.")

    heading(doc, "Section 5.3 — References", 2)
    refs = [
        "Soderlund DM (2012). Molecular mechanisms of pyrethroid insecticide neurotoxicity: recent advances. Arch Toxicol. PMID:21710279 | DOI:10.1007/s00204-011-0726-x.",
        "Phillips EJ et al. (2018). CPIC Guideline for HLA Genotype and Use of Carbamazepine and Oxcarbazepine: 2017 Update. Clin Pharmacol Ther. PMID:29392710 | DOI:10.1002/cpt.1004.",
        "Bousman CA, Hicks JK et al. (2023). CPIC Guideline for CYP2D6, CYP2C19, CYP2B6, SLC6A4, and HTR2A Genotypes and SSRI Antidepressants. Clin Pharmacol Ther. PMID:37032427 | PMCID:PMC10564324.",
        "Skielboe M et al. (1989). Antagonism of diazepam sedation by flumazenil. Br J Anaesth. PMID:2513859.",
        "Wang N et al. (2021). High-Dose Benzodiazepines Positively Modulate GABAA Receptors via a Flumazenil-Insensitive Mechanism. Int J Mol Sci. PMID:35008465.",
    ]
    for i, ref in enumerate(refs, 1):
        p = doc.add_paragraph()
        p.paragraph_format.space_after = Pt(2)
        p.paragraph_format.left_indent = Inches(0.25)
        p.paragraph_format.first_line_indent = Inches(-0.25)
        run = p.add_run(f"{i}. {ref}")
        run.font.size = Pt(9.5)
        run.font.name = "Calibri"

    doc.save(OUTPUT)
    print(f"Saved {OUTPUT}")

if __name__ == "__main__":
    main()
