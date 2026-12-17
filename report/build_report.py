"""Generate the concise English final report (report/report.docx) strictly from data/ and experiment/.
Follows skill/evidence-report/SKILL.md: visual-first, <= 3 sentences per paragraph, target 11-14 pages (cap <= 20).
To revise wording or structure, update SKILL.md and this script rather than hand-editing report.docx.
Run from repository root: python report/build_report.py
"""
import csv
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


t0_screen = read_csv(EXP, "table_0_screening_top10.csv")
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
reactome = read_csv(DATA, "reactome_reactions.csv")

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
    s.top_margin = Inches(0.75)
    s.bottom_margin = Inches(0.75)
    s.left_margin = Inches(0.75)
    s.right_margin = Inches(0.75)

normal = doc.styles["Normal"]
normal.font.name = "Calibri"
normal.font.size = Pt(10.0)

NAVY = RGBColor(0x1A, 0x1A, 0x1A)
BLUE = RGBColor(0x2D, 0x37, 0x48)
TEAL = RGBColor(0x4A, 0x55, 0x68)
DARK = RGBColor(0x1F, 0x29, 0x37)
MUTED = RGBColor(0x55, 0x55, 0x55)


def set_shading(cell, hex_color):
    cell._tc.get_or_add_tcPr().append(parse_xml(f'<w:shd {nsdecls("w")} w:fill="{hex_color}"/>'))


def set_margins(cell, top=55, bottom=55, left=80, right=80):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement("w:tcMar")
    for m, val in [("top", top), ("bottom", bottom), ("left", left), ("right", right)]:
        node = OxmlElement(f"w:{m}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tcMar.append(node)
    tcPr.append(tcMar)


def add_para(text, size=10.0, bold=False, italic=False, color=DARK, space_before=2, space_after=5):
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
    p.paragraph_format.space_before = Pt(11)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    r.font.name = "Calibri"
    r.font.size = Pt(13.0)
    r.bold = True
    r.font.color.rgb = NAVY
    return p


def add_h2(text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(7)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    r.font.name = "Calibri"
    r.font.size = Pt(10.8)
    r.bold = True
    r.font.color.rgb = BLUE
    return p


def add_table(headers, rows, widths, caption=None):
    if caption:
        cp = add_para(caption, size=9.2, italic=True, color=MUTED, space_before=4, space_after=2)
        cp.paragraph_format.keep_with_next = True
    t = doc.add_table(rows=len(rows) + 1, cols=len(headers))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for ci, h in enumerate(headers):
        c = t.rows[0].cells[ci]
        c.width = Inches(widths[ci])
        set_shading(c, "E8EAED")
        set_margins(c)
        p = c.paragraphs[0]
        p.paragraph_format.space_before = Pt(1.5)
        p.paragraph_format.space_after = Pt(1.5)
        r = p.add_run(h)
        r.font.name = "Calibri"
        r.font.size = Pt(8.5)
        r.bold = True
        r.font.color.rgb = RGBColor(0x1A, 0x1A, 0x1A)
    for ri, row in enumerate(rows, 1):
        t.rows[ri]._tr.get_or_add_trPr().append(OxmlElement("w:cantSplit"))
        for ci, v in enumerate(row):
            c = t.rows[ri].cells[ci]
            c.width = Inches(widths[ci])
            set_margins(c)
            p = c.paragraphs[0]
            p.paragraph_format.space_before = Pt(1.5)
            p.paragraph_format.space_after = Pt(1.5)
            r = p.add_run(str(v))
            r.font.name = "Calibri"
            r.font.size = Pt(8.3)
            r.font.color.rgb = DARK
    add_para("", size=4, space_after=2)


def add_fig(filename, caption, width_in=6.4):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.keep_with_next = True
    p.add_run().add_picture(str(EXP / filename), width=Inches(width_in))
    add_para(caption, size=8.8, italic=True, color=MUTED, space_before=0, space_after=6).alignment = WD_ALIGN_PARAGRAPH.CENTER


# ===================== TITLE & ABSTRACT =====================
add_para("Multi-Database Shared-Node Screening of Pyrethroid, INCB Controlled Substance, and Psychiatric Drug Interactions",
         size=15.5, bold=True, color=NAVY, space_before=0, space_after=2)
add_para("Data Mining Final Project Report | Reproducible Evidence Synthesis via skill/evidence-report/SKILL.md | Generated from data/ and experiment/",
         size=9.0, italic=True, color=TEAL, space_before=0, space_after=6)

add_para(
    "To prioritize chemical-drug mixture interactions without exhaustive wet-lab testing, we integrated 12 curated database extracts "
    "across 7 compounds forming 4 non-exemplar candidate pairs anchored on adult seizure (AOP 10, AO 613), voltage-gated sodium channel "
    "(VGSC) disruption (AOP 442, MIE 1353), and hepatic CYP metabolism. Candidate screening used 100% official KEGG pathways "
    "(hsa00980/982/983 metabolism, 126 genes; hsa04724-28 synaptic neurotransmission, 330 genes) rather than hand-picked gene lists. "
    "Shared-node convergence, ClinPGx pharmacogenomic variants, and psychiatric disease links identify Zeta-Cypermethrin + Carbamazepine "
    "(58 CTD genes; 16 KEGG genes; SCN1A convergence) and Zeta-Cypermethrin + Phenobarbital (35 CTD genes; 17 KEGG genes) as top candidates.",
    size=9.8, space_after=6
)

# ===================== SECTION 1: DATABASE SUMMARY & IDENTITY =====================
add_h1("1. Databases Extracted and Compound Identity Resolution")
add_para(
    "Table 1 summarizes the 12 standardized CSV datasets in data/ extracted across public repositories. Every row retains its database name, "
    "stable record ID, species/condition context, retrieval date, and explicit status (OBSERVED vs NO_MATCH/EXCLUDED).",
    size=9.8
)
t1_table_rows = [[r["database"], r["question_answered"], r["observed_rows"], r["gap_or_excluded_rows"], r["file_path"]] for r in t1_db]
add_table(
    ["Database", "Question Answered", "Observed", "Gap / Excl.", "Repository File"],
    t1_table_rows,
    [1.35, 2.75, 0.65, 0.70, 1.65],
    caption="Table 1. Summary of extracted database records and provenance files in data/."
)

add_para(
    "All 7 compounds were standardized across CAS, PubChem CID, ChEMBL ID, and InChIKey before cross-database joins (Table 2). "
    "Phenobarbital and Diazepam are verified in the INCB Green List (Schedule IV), while Zeta-Cypermethrin and Deltamethrin represent "
    "active Type II pyrethroid insecticides from the classroom 111-case workbook.",
    size=9.8
)
id_rows = [
    [r["compound"], r["cas"], r["pubchem_cid"], r["chembl_id"], r["inchikey"][:14] + "...", r["mw"], r["incb_ids_schedule"] or "Not listed"]
    for r in ident
]
add_table(
    ["Compound", "CAS", "PubChem CID", "ChEMBL ID", "InChIKey (14-char)", "MW", "INCB Schedule"],
    id_rows,
    [1.20, 0.85, 0.85, 0.95, 1.15, 0.60, 1.50],
    caption="Table 2. Standardized chemical identities and INCB controlled-substance status (data/compounds_identity.csv)."
)

add_h2("1.2 Objective Step 1 Candidate Screening (100% Official KEGG Pathways)")
add_para(
    "To avoid subjective gene-list bias, 120 insecticide-drug pairs (8 human-annotated pyrethroids/PBO x 15 INCB/psychiatric/antidote "
    "candidates) were screened exclusively against official KEGG Drug Metabolism (hsa00980/982/983; 126 genes) and Synaptic "
    "Neurotransmission (hsa04724-28; 330 genes) sets after excluding class exemplars and Quetiapine (0 human CTD genes). Figure 0 and "
    "Table 2B show the top 10 pairs establishing why Pairs 1-3 were selected alongside Pair 4 (Diazepam + Flumazenil) as the GABA-A antidote control.",
    size=9.7
)
add_fig("fig0_kegg_screening.png",
        "Figure 0. Step 1 objective screening of 120 pairs using official KEGG metabolism and synaptic pathways (top 10 shown).",
        width_in=6.4)
t0_tbl = [[f"#{r['rank']}", f"{r['insecticide']} + {r['drug']}", f"{r['kegg_metab']} / {r['kegg_neuro']} (Sum {r['kegg_sum']})", r["ctd_shared"], r["selection_status"]] for r in t0_screen]
add_table(
    ["Rank", "Candidate Pair", "KEGG Metab / Neuro", "CTD Total", "Selection Decision"],
    t0_tbl,
    [0.45, 2.00, 1.45, 0.70, 2.50],
    caption="Table 2B. Top 10 insecticide-drug pairs from objective official KEGG pathway screening (experiment/table_0_screening_top10.csv)."
)

# ===================== SECTION 2: LINKAGE METHOD, BIOACTIVITY, SIGNATURES & AOP =====================
add_h1("2. Cross-Database Linkage Method, Bioactivity, and AOP Chains")
add_fig("fig1_db_linkage_map.png",
        "Figure 1. Multi-database identifier linkage map. Solid arrows denote DB-recorded identifier joins; dashed arrows denote analyst-proposed target-to-AOP mappings.",
        width_in=6.3)
add_para(
    "Identifiers bridge chemical structures to human genes/proteins via NCBI GeneID, HGNC GeneSymbol, UniProt, and Ensembl ENSP (Table 3). "
    "Solid edges denote direct database records, whereas dashed edges denote analyst-proposed mechanistic links (e.g., mapping SCN1A to AOP 442 MIE 1353). "
    "AOP 646 ('Do not cite') and non-arm ClinicalTrials text matches are explicitly excluded from quantitative counts.",
    size=9.8
)
t3_table_rows = [[r["edge_id"], f"{r['source_node']} -> {r['target_node']}", r["edge_type"], r["db_name"], r["record_id"]] for r in t3_edges]
add_table(
    ["ID", "Edge (Source -> Target)", "Link Type", "Database(s)", "Record / PMID"],
    t3_table_rows,
    [0.45, 2.35, 1.25, 1.25, 1.80],
    caption="Table 3. Representative cross-database edges separating DB-observed (solid) and analyst-inferred (dashed) links."
)

add_h2("2.1 Quantitative Human Bioactivity (ChEMBL) and L1000 Signatures (iLINCS)")
add_para(
    "ChEMBL human target assays (IC50/Ki/EC50) are observed for all 5 pharmaceutical/INCB compounds, whereas both pyrethroids show NO_MATCH "
    "gaps for quantitative human endpoints (Table 4). Similarly, iLINCS L1000 (LIB_5) yields chemical signatures for Carbamazepine, Fluoxetine, "
    "Diazepam, and Flumazenil, while pyrethroids and Phenobarbital are bridged via MoA/target queries (sodium channel, GABA, CYP3A4).",
    size=9.8
)
# Build compact ChEMBL + iLINCS summary table (1-2 representative rows per compound + MoA bridges)
bio_rows = []
for comp_row in ident:
    cp = comp_row["compound"]
    ch_obs = [r for r in chembl if r["compound"] == cp and r["evidence_status"] == "OBSERVED"]
    il_obs = [r for r in ilincs if r["compound"] == cp and r["evidence_status"] == "OBSERVED"]
    ch_txt = f"{ch_obs[0]['target_name'][:32]} ({ch_obs[0]['standard_type']} {ch_obs[0]['standard_relation']} {ch_obs[0]['standard_value']} {ch_obs[0]['standard_units']})" if ch_obs else "NO_MATCH (0 human quantitative)"
    il_txt = f"{il_obs[0]['record_id']} ({il_obs[0]['cell_line']}, {il_obs[0]['concentration']}, {il_obs[0]['time_point']})" if il_obs else "NO_MATCH (0 LIB_5 by name)"
    bio_rows.append([cp, str(len(ch_obs)), ch_txt, il_txt])
for r in ilincs:
    if r["db_name"] == "iLINCS_L1000_MOA":
        bio_rows.append([r["compound"], "MoA Bridge", "Targets: VGSC / GABA-A / CYP3A4", f"{r['record_id']} ({r['cell_line']}, {r['concentration']}, {r['time_point']})"])

add_table(
    ["Compound / Bridge", "ChEMBL Hits", "Representative Human ChEMBL Record", "iLINCS L1000 (LIB_5) Exemplar"],
    bio_rows,
    [1.55, 0.75, 2.55, 2.25],
    caption="Table 4. Human ChEMBL quantitative bioactivity and iLINCS L1000 cellular signatures (with MoA/Target bridges)."
)

add_h2("2.2 AOP-Wiki Causal Event Chains (AOP 10 & AOP 442)")
add_para(
    "AOP 10 provides an OECD-endorsed adult seizure chain from iGABAR picrotoxin-site binding (MIE 667) to epileptic seizure (AO 613), "
    "whereas AOP 442 links VGSC binding (MIE 1353) and gating disruption (KE 1977) to downstream neurodevelopmental outcomes (Table 5). "
    "Per W14-1 rules, AOP 646 is retained solely as an excluded audit record.",
    size=9.8
)
aop_rows_tbl = [[f"AOP {r['aop_id']}", r["event_role"], r["event_id"] or "-", r["event_title"][:58], r["evidence_status"]] for r in aop]
add_table(
    ["AOP ID", "Role", "Event ID", "Event Title", "Status"],
    aop_rows_tbl,
    [0.70, 0.75, 0.70, 3.65, 1.30],
    caption="Table 5. AOP-Wiki causal events extracted from AOP 10 and AOP 442, with AOP 646 excluded."
)

# ===================== SECTION 3: CANDIDATE PAIRS & INTERACTION =====================
add_h1("3. Candidate Pairs, Shared-Node Convergence, and Per-Pair Analysis")
add_fig("fig2_pair_shared_nodes.png",
        "Figure 2. (a) Multi-layer shared-node counts across official KEGG metabolism (hsa00980/982/983), KEGG synaptic (hsa04724-28), psychiatric disease, and ClinPGx nodes. (b) Compound x DB coverage matrix highlighting search gaps.",
        width_in=6.5)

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
    caption="Table 6. Shared-node convergence, mechanistic classification, and counter-evidence across the 4 candidate pairs."
)

add_fig("fig3_integrated_network.png",
        "Figure 3. Integrated compound-target-AOP-psychiatric-PGx network across all 4 pairs. Solid lines = DB-observed; dashed lines = analyst-inferred.",
        width_in=6.5)

add_h2("Pair 1: Zeta-Cypermethrin + Phenobarbital (INCB Green List x Pyrethroid)")
add_para(
    "This pair ranks #1 on official KEGG pathway overlap (10 drug-metabolism + 7 synaptic genes; 35 total human CTD genes) and links "
    "INCB Schedule IV Phenobarbital to Type II pyrethroid exposure. Mechanistically, Phenobarbital induces CYP2B6/CYP3A4 clearance while "
    "potentiating GABA-A inhibition (opposing AOP 10 AO 613), but Zeta-Cypermethrin lacks human ChEMBL, iLINCS, and ClinicalTrials records.",
    size=9.7
)

p2 = t2_pairs[1]
add_h2("Pair 2: Zeta-Cypermethrin + Carbamazepine (Psychiatric-Neuro x Pyrethroid)")
add_para(
    f"Pair 2 achieves the highest overall human CTD convergence ({p2['ctd_human_shared']} genes; {int(p2['kegg_metab_shared'])+int(p2['kegg_neuro_shared'])} official KEGG genes; "
    f"{p2['psychiatric_nodes']} psychiatric nodes; {p2['pgx_gene_count']} ClinPGx genes) and uniquely converges on SCN1A (VGSC, AOP 442 MIE 1353) alongside CYP3A4. "
    "While Carbamazepine blocks VGSCs (anticonvulsant) in opposition to pyrethroid channel-opening prolongation, co-exposure creates complex PK/PD competition modulated by CYP3A4 auto-induction.",
    size=9.7
)

add_h2("Pair 3: Deltamethrin + Fluoxetine (Psychiatric SSRI x Pyrethroid)")
add_para(
    "Ranking #3 on official KEGG overlap (6 metabolism + 9 synaptic genes; 15 total CTD genes), this pair links major depressive disorder "
    "(MDD) therapy with Type II pyrethroid exposure. Because Fluoxetine and norfluoxetine inhibit CYP2D6 and CYP2C19 (phenoconversion), "
    "co-exposure may reduce pyrethroid clearance, although Deltamethrin lacks human ChEMBL IC50 data and CPIC 2023 issues no genotype dosing change.",
    size=9.7
)

add_h2("Pair 4: Diazepam + Flumazenil (INCB Antidote Control Pair)")
add_para(
    "Representing antagonistic detoxification, both INCB/clinical agents share GABRG2 (CTD) and GABA-A receptor complexes (ChEMBL/KEGG hsa04727). "
    "Flumazenil competitively reverses Diazepam sedation at classical benzodiazepine sites (PMID:2513859), though high micromolar Diazepam "
    "can bypass blockade via low-affinity sites (PMID:35008465).",
    size=9.7
)

# ===================== SECTION 4: TISSUE CONTEXT, EXTRA CREDIT & LITERATURE =====================
add_h1("4. Network Physicality, Tissue Context, Extra Credit, and Literature")
add_fig("fig4_string_and_expression.png",
        "Figure 4. (a) STRING v12.5 functional vs physical subnetwork scores (CYP3A4-POR drops from 0.979 to 0.597; GABRA1-GABRB2 remains >= 0.98). (b) Adult human brain vs liver baseline TPM (E-MTAB-513).",
        width_in=6.5)
add_para(
    "STRING v12.5 confirms that GABA-A subunits (GABRA1-GABRB2-GABRG2) and sodium channels (SCN1A-SCN2A) form high-confidence physical "
    "complexes (>0.97), whereas CYP3A4-POR (0.979 functional vs 0.597 physical) reflects transient electron transfer (Reactome R-HSA-76494). "
    "Adult E-MTAB-513 expression confirms brain localization for GABRA1/GABRB2/SCN1A/SCN2A and hepatic enrichment for CYP2D6, while GEO "
    "GSE251778 captures 30 human MDD differential genes (Table 6B).",
    size=9.8
)

reac_geo_rows = []
for r in reactome:
    if r["evidence_status"] == "OBSERVED" and r["functional_group"] != "Chemical_Coverage":
        reac_geo_rows.append(["Reactome", r["record_id"], r["reaction_or_pathway"][:45], r["functional_group"], "Homo sapiens (curated)"])
geo_mdd = [r for r in expr if r["db_name"] == "GEO"]
geo_mdd.sort(key=lambda x: abs(float(x["log2fc"] or 0)), reverse=True)
for r in geo_mdd[:6]:
    reac_geo_rows.append(["GEO GSE251778", r["gene_symbol"], r["condition_or_context"], f"log2FC={r['log2fc']}", f"padj={r['padj']}"])
add_table(
    ["Source", "ID / Gene", "Reaction or Condition", "Group / Effect", "Context / Significance"],
    reac_geo_rows,
    [1.00, 1.05, 2.35, 1.25, 1.45],
    caption="Table 6B. Curated Reactome human reactions and top GEO GSE251778 human MDD differential genes."
)

add_fig("fig5_pgx_and_trials_audit.png",
        "Figure 5. Extra-credit analyses: (a) ClinPGx curated annotations (Level 1A-3) and (b) ClinicalTrials.gov human trial audit.",
        width_in=6.5)
add_para(
    "ClinPGx provides actionable inter-individual evidence for Carbamazepine (HLA-B*15:02 Level 1A, PA166134627; SCN1A rs3812718 Level 2B) "
    "and Level 3 annotations for Phenobarbital, Fluoxetine, and Diazepam, while pyrethroids remain NO_MATCH (Table 7). ClinicalTrials.gov "
    "audits confirm 233 Carbamazepine and 388 Fluoxetine studies, whereas Deltamethrin non-arm text matches (NCT07004257, NCT04230161) are excluded.",
    size=9.8
)

pgx_tbl = [
    [r["compound"], r["gene_symbol"] or "-", r["variant_or_allele"] or "No entity", r["evidence_level"] or "NO_MATCH", r["record_id"]]
    for r in clinpgx[:10]
]
add_table(
    ["Compound", "Gene", "Variant / Allele", "Evidence Level", "ClinPGx ID"],
    pgx_tbl,
    [1.30, 0.85, 2.35, 1.15, 1.45],
    caption="Table 7. Representative ClinPGx pharmacogenomic annotations and pesticide coverage gaps (data/clinpgx_variants.csv)."
)

ct_tbl = []
for r in trials:
    if r["compound"] in {"Zeta-Cypermethrin", "Deltamethrin", "Carbamazepine", "Phenobarbital", "Fluoxetine", "Diazepam", "Flumazenil"}:
        if r["evidence_status"] in {"OBSERVED", "NO_MATCH", "EXCLUDED_TEXT_MATCH"} and len(ct_tbl) < 10:
            ct_tbl.append([r["compound"], r["record_id"], r["total_registered_studies"], r["overall_status"] or "-", r["has_results"], r["evidence_status"]])
add_table(
    ["Compound", "NCT ID", "Total Hits", "Status", "Has Results", "Audit Disposition"],
    ct_tbl,
    [1.30, 1.15, 0.75, 1.25, 0.80, 1.85],
    caption="Table 8. ClinicalTrials.gov v2 audit separating verified active-arm studies from text-only matches."
)

t4_table_rows = [[r["ref_id"], r["authors_year"], r["journal"], r["pmid_or_doi"], r["key_finding_for_project"]] for r in t4_lit]
add_table(
    ["ID", "Authors (Year)", "Journal", "PMID / DOI", "Project Relevance & Nuance"],
    t4_table_rows,
    [0.55, 1.35, 1.05, 1.65, 2.50],
    caption="Table 9. External peer-reviewed literature supporting target mechanisms, PGx guidelines, and counter-evidence."
)

# ===================== SECTION 5: ATTEMPTS, LIMITATIONS & REFERENCES =====================
add_h1("5. Attempts, Mistakes, Improvements, and Limitations")
add_table(
    ["#", "Attempt", "Result", "Lesson Learned", "Improvement", "Status"],
    attempt_en,
    [0.30, 1.45, 1.20, 1.40, 2.15, 0.60],
    caption="Table 10. Audit log of analytical attempts, mistakes, and improvements (from experiment/attempt_log.md)."
)
add_para(
    "Key limitations: (1) mixture dose-response measurements are unavailable in the queried public DBs, preventing quantitative Bliss/Loewe "
    "synergy proof; (2) ctdbase.org enforced an Altcha anti-bot gate on 2026-12-17, so drug gene counts rely on audited 2026-09-21/2026-12-01 "
    "snapshots and 8 non-gated live APIs; (3) pesticide coverage gaps in ChEMBL, iLINCS, ClinPGx, and ClinicalTrials.gov are preserved as "
    "NO_MATCH rather than imputed.",
    size=9.5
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
    add_para(rf, size=8.6, color=MUTED, space_before=0, space_after=2.0)

docx_path = OUT / "report.docx"
doc.save(docx_path)
print("Saved expanded report/report.docx successfully!")
