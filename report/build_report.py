"""Generate the concise English final report (report/report.docx) strictly from data/ and experiment/.
Follows skill/evidence-report/SKILL.md: visual-first, <= 3 sentences per paragraph, target 10-12 pages (cap <= 20).
To revise wording or structure, update SKILL.md and this script rather than hand-editing report.docx.
Run from repository root: python report/build_report.py
"""
import csv
import re
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Inches, Pt, RGBColor

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
EXP = ROOT / "experiment"
OUT = ROOT / "report"
OUT.mkdir(exist_ok=True)


def read_csv(folder, name):
    with open(folder / name, encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


t1_db = read_csv(EXP, "table_1_db_summary.csv")
t2_pairs = read_csv(EXP, "table_2_pair_convergence.csv")
t3_edges = read_csv(EXP, "table_3_evidence_edges.csv")
t4_lit = read_csv(EXP, "table_4_external_literature.csv")

ident = read_csv(DATA, "compounds_identity.csv")
chembl = read_csv(DATA, "chembl_bioactivity.csv")
aop = read_csv(DATA, "aopwiki_pathways.csv")
clinpgx = read_csv(DATA, "clinpgx_variants.csv")
trials = read_csv(DATA, "clinicaltrials_studies.csv")
ilincs = read_csv(DATA, "ilincs_signatures.csv")
expr = read_csv(DATA, "expression_context.csv")

# Parse attempt_log.md dynamically
attempt_rows = []
with open(EXP / "attempt_log.md", encoding="utf-8") as f:
    for line in f:
        line = line.strip()
        if line.startswith("|") and not line.startswith("| #") and not line.startswith("|---"):
            cells = [c.strip() for c in line.strip("|").split("|")]
            if len(cells) >= 6:
                attempt_rows.append(cells[:6])

# Translate concise Korean attempt_log entries into crisp English or map cleanly
# (Ensure 100% English report per Mandatory Item 6)
attempt_en = [
    ["1", "Used 46 hand-picked PPT/family genes for initial pair screening", "Risk of subjective selection bias", "Manual gene lists lack objective DB-wide reproducibility", "Replaced with official KEGG metabolism (126) & synaptic (330) pathways", "Done"],
    ["2", "Queried ctdbase.org batchQuery API on 2026-12-17 for drug gene rows", "Blocked by HTTP 302 Altcha anti-bot gate", "Anti-bot gates must not be bypassed; preserve audited snapshots", "Used class CTD Excel (2026-09-21), 2026-12-01 screen & 8 open APIs", "Done"],
    ["3", "Queried aopwiki.org/aops/{10,442}.json for AOP events", "Returned 0 event rows in JSON schema", "Inspect parsed row counts immediately after extraction", "Switched to BeautifulSoup HTML parsing (14 rows); excluded AOP 646", "Done"],
    ["4", "Queried iLINCS SignatureMeta with 'perturbagen' filter", "Returned identical A375 rows across all compounds", "Unrecognized filter keys silently return default records", "Corrected filter key to 'treatment' + added MoA/Target bridges", "Done"],
    ["5", "Screened ClinicalTrials.gov total counts (Deltamethrin n=13)", "Included text-only matches without Deltamethrin arm", "Total hit counts cannot establish human exposure or safety", "Audited armsInterventionsModule; flagged non-arm hits as EXCLUDED", "Done"],
    ["6", "Inspected STRING CYP3A4-POR combined score (0.979)", "Dropped to 0.597 (<0.700) in physical subnetwork", "Full STRING score reflects 7 functional channels, not direct binding", "Reported functional vs physical scores side by side (Figure 4a)", "Done"],
]

doc = Document()
for s in doc.sections:
    s.top_margin = Inches(0.65)
    s.bottom_margin = Inches(0.65)
    s.left_margin = Inches(0.70)
    s.right_margin = Inches(0.70)

normal = doc.styles["Normal"]
normal.font.name = "Calibri"
normal.font.size = Pt(9.8)

NAVY = RGBColor(0x16, 0x2B, 0x48)
BLUE = RGBColor(0x1F, 0x4E, 0x79)
TEAL = RGBColor(0x00, 0x6D, 0x70)
DARK = RGBColor(0x22, 0x22, 0x22)
MUTED = RGBColor(0x55, 0x55, 0x55)


def set_shading(cell, hex_color):
    cell._tc.get_or_add_tcPr().append(parse_xml(f'<w:shd {nsdecls("w")} w:fill="{hex_color}"/>'))


def set_margins(cell, top=45, bottom=45, left=75, right=75):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement("w:tcMar")
    for m, val in [("top", top), ("bottom", bottom), ("left", left), ("right", right)]:
        node = OxmlElement(f"w:{m}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tcMar.append(node)
    tcPr.append(tcMar)


def add_para(text, size=9.8, bold=False, italic=False, color=DARK, space_before=1, space_after=4):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(space_before)
    p.paragraph_format.space_after = Pt(space_after)
    r = p.add_run(text)
    r.font.name = "Calibri"
    r.font.size = Pt(size)
    r.bold = bold
    r.italic = italic
    r.font.color.rgb = color
    return p


def add_h1(text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    r.font.name = "Calibri"
    r.font.size = Pt(12.5)
    r.bold = True
    r.font.color.rgb = NAVY
    return p


def add_table(headers, rows, widths, caption=None):
    if caption:
        cp = add_para(caption, size=9.0, italic=True, color=MUTED, space_before=3, space_after=2)
        cp.paragraph_format.keep_with_next = True
    t = doc.add_table(rows=len(rows) + 1, cols=len(headers))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for ci, h in enumerate(headers):
        c = t.rows[0].cells[ci]
        c.width = Inches(widths[ci])
        set_shading(c, "1F4E79")
        set_margins(c)
        p = c.paragraphs[0]
        p.paragraph_format.space_before = Pt(1)
        p.paragraph_format.space_after = Pt(1)
        r = p.add_run(h)
        r.font.name = "Calibri"
        r.font.size = Pt(8.5)
        r.bold = True
        r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
    for ri, row in enumerate(rows, 1):
        t.rows[ri]._tr.get_or_add_trPr().append(OxmlElement("w:cantSplit"))
        for ci, v in enumerate(row):
            c = t.rows[ri].cells[ci]
            c.width = Inches(widths[ci])
            if ri % 2 == 0:
                set_shading(c, "F4F7FA")
            set_margins(c)
            p = c.paragraphs[0]
            p.paragraph_format.space_before = Pt(1)
            p.paragraph_format.space_after = Pt(1)
            r = p.add_run(str(v))
            r.font.name = "Calibri"
            r.font.size = Pt(8.2)
            r.font.color.rgb = DARK
    add_para("", size=4, space_after=2)


def add_fig(filename, caption, width_in=6.6):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(3)
    p.paragraph_format.space_after = Pt(1)
    p.paragraph_format.keep_with_next = True
    p.add_run().add_picture(str(EXP / filename), width=Inches(width_in))
    add_para(caption, size=8.6, italic=True, color=MUTED, space_before=0, space_after=5).alignment = WD_ALIGN_PARAGRAPH.CENTER


# ===================== TITLE & ABSTRACT =====================
add_para("Multi-Database Shared-Node Screening of Pyrethroid, INCB Controlled Substance, and Psychiatric Drug Interactions",
         size=15.0, bold=True, color=NAVY, space_before=0, space_after=2)
add_para("Data Mining Final Project Report | Reproducible Evidence Synthesis via skill/evidence-report/SKILL.md | Generated from data/ and experiment/",
         size=8.8, italic=True, color=TEAL, space_before=0, space_after=6)

add_para(
    "To prioritize chemical-drug mixture interactions without wet-lab exhaustive screening, we integrated 12 curated database extracts "
    "across 7 compounds forming 4 non-exemplar candidate pairs around adult seizure (AOP 10, AO 613), voltage-gated sodium channel "
    "disruption (AOP 442, MIE 1353), and hepatic CYP metabolism. Shared-node convergence, pharmacogenomic variants (ClinPGx), and "
    "psychiatric disease links (CTD, GEO, ClinicalTrials.gov) identify Zeta-Cypermethrin + Carbamazepine (58 CTD genes; 16 official KEGG "
    "genes; SCN1A convergence) and Zeta-Cypermethrin + Phenobarbital (35 CTD genes; 17 KEGG genes) as top candidates alongside "
    "Deltamethrin + Fluoxetine (15 KEGG genes) and the competitive antagonist control Diazepam + Flumazenil.",
    size=9.4, space_after=6
)

# ===================== SECTION 1: DATABASE SUMMARY =====================
add_h1("1. Databases Extracted and Questions Answered")
add_para(
    "Table 1 summarizes the 12 standardized CSV datasets in data/ extracted across public repositories. Every row retains its database name, "
    "stable record ID, species/condition context, retrieval date, and explicit status (OBSERVED vs NO_MATCH/EXCLUDED).",
    size=9.5
)
t1_table_rows = [[r["database"], r["question_answered"], r["observed_rows"], r["gap_or_excluded_rows"], r["file_path"]] for r in t1_db]
add_table(
    ["Database", "Question Answered", "Observed", "Gap / Excl.", "Repository File"],
    t1_table_rows,
    [1.35, 2.75, 0.65, 0.70, 1.65],
    caption="Table 1. Summary of extracted database records and provenance files in data/."
)

# ===================== SECTION 2: LINKAGE METHOD =====================
add_h1("2. Cross-Database Linkage Method (Observed vs. Inferred)")
add_fig("fig1_db_linkage_map.png",
        "Figure 1. Multi-database identifier linkage map. Solid arrows denote DB-recorded identifier joins; dashed arrows denote analyst-proposed target-to-AOP mappings.",
        width_in=6.4)
add_para(
    "Compounds are resolved by CAS, PubChem CID, and InChIKey (data/compounds_identity.csv) and joined to human genes/proteins via "
    "NCBI GeneID, HGNC GeneSymbol, UniProt, and Ensembl ENSP (Table 3). Solid edges represent direct database records, whereas dashed edges "
    "represent analyst-proposed mechanistic links (e.g., mapping human SCN1A to AOP 442 MIE 1353). AOP 646 ('Do not cite') and non-arm "
    "ClinicalTrials text matches are explicitly excluded from quantitative counts.",
    size=9.5
)
t3_table_rows = [[r["edge_id"], f"{r['source_node']} -> {r['target_node']}", r["edge_type"], r["db_name"], r["record_id"]] for r in t3_edges]
add_table(
    ["ID", "Edge (Source -> Target)", "Link Type", "Database(s)", "Record / PMID"],
    t3_table_rows,
    [0.45, 2.35, 1.25, 1.25, 1.80],
    caption="Table 2. Representative cross-database edges separating DB-observed (solid) and analyst-inferred (dashed) links."
)

# ===================== SECTION 3: CANDIDATE PAIRS & INTERACTION =====================
add_h1("3. Candidate Pairs, Shared-Node Convergence, and Interaction Classification")
add_fig("fig2_pair_shared_nodes.png",
        "Figure 2. (a) Multi-layer shared-node counts across official KEGG metabolism (hsa00980/982/983), KEGG synaptic (hsa04724-28), psychiatric disease, and ClinPGx nodes. (b) Compound x DB coverage matrix highlighting search gaps.",
        width_in=6.7)

t2_table_rows = [
    [
        f"{r['pair_id']}: {r['compound_a']} + {r['compound_b']}",
        f"Metab {r['kegg_metab_shared']} / Neuro {r['kegg_neuro_shared']} (CTD {r['ctd_human_shared']})",
        f"Psych {r['psychiatric_nodes']} / PGx {r['pgx_variant_genes']}",
        r["interaction_class"],
        r["counter_evidence_and_gap"],
    ]
    for r in t2_pairs
]
add_table(
    ["Candidate Pair", "KEGG / CTD Shared", "Psych / PGx Nodes", "Proposed Interaction Type", "Counter-Evidence & Coverage Gap"],
    t2_table_rows,
    [1.45, 1.25, 1.20, 1.35, 1.85],
    caption="Table 3. Shared-node convergence, mechanistic classification, and counter-evidence across the 4 candidate pairs."
)

add_fig("fig3_integrated_network.png",
        "Figure 3. Integrated compound-target-AOP-psychiatric-PGx network across all 4 pairs. Solid lines = DB-observed; dashed lines = analyst-inferred.",
        width_in=6.6)
add_para(
    "Pair 2 (Zeta-Cypermethrin + Carbamazepine) shows the strongest multi-layer convergence (58 human CTD genes, 16 official KEGG genes, "
    "8 psychiatric nodes, and 3 ClinPGx genes), meeting directly on SCN1A (VGSC) and CYP3A4. Pair 1 (Zeta-Cypermethrin + Phenobarbital, "
    "INCB Green List) ranks #1 on official KEGG overlap (17 genes) but pairs CYP induction with opposing GABA-A antiseizure modulation. "
    "Pair 3 (Deltamethrin + Fluoxetine) poses a pharmacokinetic inhibition risk via CYP2D6/CYP2C19 phenoconversion, whereas Pair 4 "
    "(Diazepam + Flumazenil) serves as a verified competitive antagonism control at GABRG2. Because mixture IC50/Bliss data are absent "
    "in public extracts, classifications remain mechanistic hypotheses.",
    size=9.5
)

# ===================== SECTION 4: TISSUE CONTEXT, EXTRA CREDIT & LITERATURE =====================
add_h1("4. Network Physicality, Tissue Context, Psychiatric & PGx Extra Credit")
add_fig("fig4_string_and_expression.png",
        "Figure 4. (a) STRING v12.5 functional vs physical subnetwork scores (CYP3A4-POR drops from 0.979 to 0.597; GABRA1-GABRB2 remains >= 0.98). (b) Adult human brain vs liver baseline TPM (E-MTAB-513).",
        width_in=6.6)
add_para(
    "STRING v12.5 confirms that GABA-A subunits (GABRA1-GABRB2-GABRG2) and sodium channels (SCN1A-SCN2A) form high-confidence physical "
    "complexes (>0.97), whereas CYP3A4-POR (0.979 functional vs 0.597 physical) reflects transient electron-transfer association (Reactome "
    "R-HSA-76494). Adult E-MTAB-513 expression confirms brain localization for GABRA1/GABRB2/SCN1A/SCN2A and hepatic enrichment for CYP2D6, "
    "while GEO GSE251778 captures 30 human MDD differential genes.",
    size=9.5
)

add_fig("fig5_pgx_and_trials_audit.png",
        "Figure 5. Extra-credit analyses: (a) ClinPGx curated annotations (Level 1A-3) and (b) ClinicalTrials.gov human trial audit.",
        width_in=6.6)
add_para(
    "ClinPGx identifies actionable inter-individual variability for Carbamazepine (HLA-B*15:02 Level 1A, PA166134627; SCN1A rs3812718 Level 2B) "
    "and Level 3 metabolic annotations for Phenobarbital (HLA-B), Fluoxetine (CYP2D6), and Diazepam (CYP2C19), whereas both pyrethroids "
    "record explicit NO_MATCH gaps. ClinicalTrials.gov audits confirm 233 Carbamazepine, 388 Fluoxetine, 152 Diazepam, and 69 Phenobarbital "
    "human studies, while Zeta-Cypermethrin has 0 trials and Deltamethrin text matches without active arms are excluded.",
    size=9.5
)

t4_table_rows = [[r["ref_id"], r["authors_year"], r["journal"], r["pmid_or_doi"], r["key_finding_for_project"]] for r in t4_lit]
add_table(
    ["ID", "Authors (Year)", "Journal", "PMID / DOI", "Project Relevance & Nuance"],
    t4_table_rows,
    [0.55, 1.35, 1.05, 1.65, 2.50],
    caption="Table 4. External peer-reviewed literature supporting target mechanisms, PGx guidelines, and counter-evidence."
)

# ===================== SECTION 5: ATTEMPTS, LIMITATIONS & REFERENCES =====================
add_h1("5. Attempts, Mistakes, Improvements, and Limitations")
add_table(
    ["#", "Attempt", "Result", "Lesson Learned", "Improvement", "Status"],
    attempt_en,
    [0.30, 1.45, 1.20, 1.40, 2.15, 0.60],
    caption="Table 5. Audit log of analytical attempts, mistakes, and improvements (from experiment/attempt_log.md)."
)
add_para(
    "Key limitations: (1) mixture dose-response measurements are unavailable in the queried public DBs, preventing quantitative Bliss/Loewe "
    "synergy proof; (2) ctdbase.org enforced an Altcha anti-bot gate on 2026-12-17, so drug gene counts rely on audited 2026-09-21/2026-12-01 "
    "snapshots and 8 non-gated live APIs; (3) pesticide coverage gaps in ChEMBL, iLINCS, ClinPGx, and ClinicalTrials.gov are preserved as "
    "NO_MATCH rather than imputed.",
    size=9.3
)

add_h1("References")
refs = [
    "1. PubChem, ChEMBL, CTD, AOP-Wiki (AOP 10 & 442), Expression Atlas (E-MTAB-513), GEO (GSE251778), iLINCS, STRING v12.5, KEGG, Reactome, ClinPGx, ClinicalTrials.gov (retrieved 2026-09-21 to 2026-12-17).",
    "2. Soderlund DM (2012). Arch Toxicol. PMID:21710279 | DOI:10.1007/s00204-011-0726-x.",
    "3. Phillips EJ et al. (2018). CPIC Guideline for HLA Genotype and Carbamazepine. Clin Pharmacol Ther. PMID:29392710.",
    "4. Bousman CA, Hicks JK et al. (2023). CPIC Guideline for CYP2D6/CYP2C19 and SSRIs. Clin Pharmacol Ther. PMID:37032427.",
    "5. Skielboe M et al. (1989). Br J Anaesth. PMID:2513859; Wang N et al. (2021). Int J Mol Sci. PMID:35008465.",
]
for rf in refs:
    add_para(rf, size=8.4, color=MUTED, space_before=0, space_after=1.5)

docx_path = OUT / "report.docx"
doc.save(docx_path)
print("Saved report/report.docx successfully!")
