---
name: evidence-report
description: Audit multi-database evidence in data/ and experiment/, verify provenance and solid/dashed link rules, and generate a concise (<= 20 pages, target 8-10 pages) reproducible English final report in report/.
recommended_model: solar-pro4
reasoning_effort: medium
context_window: max
---

# 1. Repository Discovery (Run First)
1. Read `README.md` to locate `data/`, `experiment/`, `skill/`, and `report/`.
2. Run `python experiment/build_analysis.py` to confirm all summary CSVs (`experiment/table_*.csv`) and 300-DPI figures (`experiment/fig*.png`) regenerate cleanly from `data/*.csv`.
3. Read `experiment/attempt_log.md` to populate the mandatory Attempts, Mistakes, and Improvements table (translated cleanly into English — never leave Korean words like "완료" in the English report).

# 2. Pre-Writing Evidence Audit Gate (Must Pass Before Writing)
1. **Provenance completeness**: Every row cited from `data/*.csv` must contain `db_name`, `record_id`, `source_url`, and `retrieved`. Drop or flag any row missing provenance.
2. **Species & condition context**: Preserve `Homo sapiens` vs mammalian/cell-line context and units (`IC50`, `Ki`, `EC50`, `AC50`, `TPM`, `log2FC`, `padj`). Never pool `AC50` and `IC50`/`Ki` into a single potency ranking.
3. **Status discipline**: Distinguish `OBSERVED` from `NO_MATCH` (0-record coverage gap), `EXCLUDED_TEXT_MATCH`, and `EXCLUDED_DO_NOT_CITE` (`AOP 646` is excluded and never used as interaction evidence).
4. **Prohibited sources**: Do **NOT** use or mention `STITCH` (`stitch-db.org`), unverified blogs, or fabricated PMIDs/URLs.
5. **CTD provenance**: Insecticide human interactions come from `CTD_All_Ingredients_Human_Interactions.xlsx` (`2026-09-21`), and all 15 screening drugs (`3,650` curated human rows in `data/ctd_chemical_genes.csv` and all 120 pairs in `data/step1_ctd_screening_120pairs.csv`) come from the official CTD web UI batch export (`2026-12-19`, resolving the automated `2026-12-17` ALTCHA block without bypassing anti-bot controls).

# 3. Mandatory Report Content (All 6 Required)
1. **Database Summary Table (`experiment/table_1_db_summary.csv`)**: List all 12 DBs, the analytical question each answered, observed vs no-hit/excluded row counts, exact `retrieved` dates, and `file_path` in Table 1 (matching the course repository template; keep Tables 2–7 and all table captions clean without raw file paths).
2. **Cross-DB Linkage Map (`experiment/fig1_db_linkage_map.png`)**: Explain deterministic identifier bridges (`CAS/CID/InChIKey -> GeneSymbol/NCBI GeneID -> UniProt/ENSP -> KEGG/Reactome/AOP/ClinPGx/NCT`) and explicitly separate **solid lines (DB-observed)** from **dashed lines (analyst-inferred)**.
3. **Final 4 Candidate Pairs & Interaction Rationale (`experiment/table_2_pair_convergence.csv`, `fig2`, `fig3`)**:
   - Pair 1: `Zeta-Cypermethrin + Phenobarbital` (INCB Green x Pyrethroid, Official KEGG Rank #1)
   - Pair 2: `Zeta-Cypermethrin + Carbamazepine` (Psychiatric-Neuro x Pyrethroid, KEGG Rank #2 / CTD #1, `SCN1A` + `CYP3A4`)
   - Pair 3: `Deltamethrin + Fluoxetine` (SSRI x Pyrethroid, KEGG Rank #3, `CYP2D6/2C19` phenoconversion risk)
   - Pair 4: `Diazepam + Flumazenil` (INCB Green Antidote Control, competitive GABA-A antagonism)
   - Report shared-node counts, interaction classification criteria, counter-evidence, and missingness side by side.
4. **External Peer-Reviewed Literature (`experiment/table_4_external_literature.csv`)**: Cite verified PubMed PMIDs/DOIs (Soderlund 2012 `PMID:21710279`, Phillips et al. 2018 `PMID:29392710`, Bousman/Hicks et al. 2023 `PMID:37032427`, Skielboe et al. 1989 `PMID:2513859`, Wang et al. 2021 `PMID:35008465`).
5. **Attempts, Mistakes, and Improvements Table**: Summarize `experiment/attempt_log.md` (6 attempts) in one concise English table.
6. **Extra-Credit Analyses (`fig4`, `fig5`, `table_pgx_trials_summary.csv`)**:
   - Psychiatric disease association (`CTD_DISEASE`, `GEO GSE251778` MDD peripheral blood context, `ClinicalTrials.gov` psychiatric studies).
   - Inter-individual pharmacogenomic differences (`ClinPGx` `HLA-B*15:02` Level 1A, `SCN1A` Level 2B, `CYP2D6`/`CYP2C19` Level 3, plus pyrethroid 0-record coverage gaps).

# 4. Page Budget & Style Rules (Target 8-10 Pages, Hard Cap <= 20 Pages)
- **Language**: English only for `report/report.docx` and `report/report.pdf` (zero Korean characters anywhere).
- **Streamlined 7-Table Architecture (CRITICAL — Zero Redundancy, All <= 6 Columns)**:
  - Produce **exactly 7 compact, non-redundant tables** — every table MUST have **<= 6 columns** so cells never wrap awkwardly.
  - **Never duplicate data already plotted in figures** (do NOT add separate tables for Step 1 Top 10 already in `Fig 0`, STRING scores already in `Fig 4a`, E-MTAB-513 TPM already in `Fig 4b`, or raw unrelated GEO MDD gene dumps).
  - Use **1-row-per-compound aggregated summary tables** (`table_compound_summary.csv` and `table_pgx_trials_summary.csv`) instead of multi-page raw ChEMBL/iLINCS/ClinPGx/ClinicalTrials dumps.
- **Typography, Layout & Pagination**:
  - `Calibri 9.8-10pt` body text, `0.65"-0.72"` margins, dark charcoal headings (`#1A1A1A` Title/H1 with subtle bottom border, `#2D3748` H2 — no bright blue headings).
  - Do **NOT** insert manual `add_page_break()` calls.
  - Set `w:cantSplit` on every table row, `w:tblHeader` on every table header row, `keep_with_next = True` on all headings, table titles, figure paragraphs, and table header-row paragraphs (and keep small tables `<= 8 rows` intact on a single page via `keep_with_next` on rows `0..n-2`).
  - Round long floating-point decimals in prose/tables (`log2FC` to 3 decimals, `padj` to `%.2e`).
- **Table styling (Clean Academic / Non-AI Look)**: Neutral light-gray header (`#E8EAED`) with dark charcoal bold text (`#1A1A1A`), pure white body rows (`#FFFFFF`), and subtle horizontal borders (`#D1D5DB`). Do **NOT** use dark blue headers (`#1F4E79`) or alternating blue zebra-striped rows.
- **Figure palette & semantic consistency (`scientific-visualization` standard)**: Use the muted Nature / Paul Tol colorblind-safe editorial palette (`#2B4C7E` Deep Navy for KEGG Metabolism/Drugs, `#C85A32` Terracotta for KEGG Synaptic/Alerts, `#2A7B6F` Deep Teal for Insecticides/Physical/Selected, `#7D5A82` Dusty Plum for Psychiatric Disease, `#C99738` Warm Ochre for ClinPGx, `PuBu` sequential for heatmaps, and `#F5F5F4` neutral gray labeled `0` for zero-record coverage cells rather than opaque `GAP` abbreviations). Keep the same semantic color for the same concept across all 6 figures (`300 DPI`, `despine`, `layout="constrained"`).
- **Visual-first compression**: Embed **ALL 6 figures** (`fig0_kegg_screening.png` through `fig5_pgx_and_trials_audit.png`; verify `embedded image count == 6`) numbered cleanly **`Figure 1` through `Figure 6`** (never start at `Figure 0`), centered at `6.2"-6.55"` width with italicized captions below. Match every caption strictly to the panels actually drawn in the PNG. Write prose in natural academic sentences (avoid ASCII `->` chains inside body paragraphs), use trailing periods on subsection headings (`1.1.`, `2.1.`, `3.1.`, `4.1.`, `4.2.`, `4.3.`, `5.1.`), and separate paired Reactome IDs with commas (`R-HSA-211948, R-HSA-211897`) so `check_numbers.py` achieves `0 unmatched`.
- **Dynamic counts**: Compute all entity counts dynamically from `data/*.csv` and `experiment/*.csv` in Python (never hardcode prose counts).
- **No hype, word-choice & self-contained prose**:
  - *Prohibited wording*: Never use `STITCH`, ad-like/inflated claims (`100%`, `pure`, `perfect`, `proven synergy`), course/slide meta-commentary (`class exemplars excluded`, `from class slides`), abrupt references to discarded earlier drafts inside Sections 1–4 (confine all trial-and-error history strictly to Table 7), awkward `analyst-inferred`/`analyst-proposed` labels, `Figure 0`, inline ASCII `->` chains in prose, opaque `GAP` labels in charts, or any Korean characters (`완료`, etc.) in the English report.
  - *Preferred wording*: Use clean `inferred` / `inferred link` (solid = DB-observed, dashed = inferred), explicit `0` / `0 (No DB entry)` / `0 (No PGx annotations)` labels, `Figure 1` through `Figure 6`, and plain academic prose (`For reproducible, pathway-level candidate screening...`). State only what the CSVs and verified literature support.

# 5. Section-by-Section Paragraph & Content Blueprint (7 Tables, 6 Figures)
Follow this exact structure when generating `report/report.docx`:
- **Title & Executive Summary** (1 paragraph, <= 4 sentences): State the target adverse-outcome focus first (adult seizure `AOP 10 AO 613`, VGSC disruption `AOP 442 MIE 1353`, hepatic `CYP` metabolism), then summarize the 12 DB extracts, 7 unique compounds across 4 candidate pairs, objective KEGG screening of 120 pairs, and mechanistic scope (no mixture assay claim).
- **Section 1 — Databases Extracted, Compound Scope & Step 1 Screening**:
  - *Paragraph + Table 1* (12 rows x 5 cols from `experiment/table_1_db_summary.csv`): Introduce the 3-layer DB architecture (chemical/bioactivity, pathways/interactions/expression, clinical/PGx) and retrieval range (`2026-09-21` to `2026-12-19`, storing source URL and retrieval date per record), followed by `Database | Analytical Question Answered | Obs. / Excl. | Retrieved | File`.
  - *Section 1.1. + Figure 1*: State `For reproducible, pathway-level candidate screening, we used official KEGG gene sets` (126 metab + 330 synaptic), explain `8 x 15 = 120` pairs reduced to `8 x 14` active pairs after excluding 0-hit Quetiapine, explicitly note skipping duplicate-drug ties at Ranks `#2` and `#4` so `#1, #3, #5` are selected, and explicitly state why `Pair 4 (Diazepam + Flumazenil; Skielboe et al., 1989, PMID:2513859)` was added separately outside the insecticide x drug matrix as a clinically established antagonism control.
  - *Section 1.2. + Table 2* (7 rows x 6 cols from `experiment/table_compound_summary.csv`): Introduce the 7 unique compounds forming the 4 selected pairs (`Compound | PubChem / ChEMBL / CAS | Role / INCB Status | ChEMBL Hits | Top Human Potency | iLINCS L1000`), explicitly explaining why pyrethroids have 0 quantitative human ChEMBL hits (non-human insect/rodent assays) and why pyrethroids/Phenobarbital/Flumazenil have 0 hits in drug-focused `iLINCS L1000 LIB_5` (supplemented by 3 MoA/Target bridges).
- **Section 2 — Cross-Database Identifier Linkage & Mechanistic Context**:
  - *Paragraph + Figure 2* (`fig1_db_linkage_map.png`): Explain identifier bridges in natural prose (no ASCII `->` chains) and separate solid (DB-observed) vs dashed (analyst-inferred) edges.
  - *Table 3* (10 rows x 6 cols from `experiment/table_3_evidence_edges.csv`): `Edge | Source -> Target | Link Type | Mechanistic Relation | DB & Record ID | Species`.
  - *Section 2.1.* (1 citation-backed paragraph): Explicitly justify why the 3 mechanistic anchors were selected using DB records and peer-reviewed citations (`AOP 10` OECD-endorsed adult seizure for GABAergic drugs + ChEMBL Ki + Skielboe/Wang; `AOP 442 MIE 1353` VGSC target + Soderlund 2012 `PMID:21710279` + CTD `SCN1A`/ChEMBL `SCN9A`, noting developmental `AO 402` caveat and `AOP 646` `EXCLUDED_DO_NOT_CITE`; hepatic CYP axis + KEGG/E-MTAB-513/Bousman 2023 `PMID:37032427` + key `Reactome` reactions `R-HSA-76494`, `R-HSA-211948, R-HSA-211897`, `R-HSA-977443`, `R-HSA-5576891`, `R-HSA-112315`).
- **Section 3 — Candidate Pair Convergence & Mechanistic Interaction Hypotheses**:
  - *Paragraph + Figure 3* (`fig2_pair_shared_nodes.png`) + *Figure 4* (`fig3_integrated_network.png`).
  - *Table 4* (4 rows x 6 cols from `experiment/table_2_pair_convergence.csv`): `Pair & Compounds | KEGG & CTD Overlap | Psych & PGx Nodes | AOP / Pathway Anchor | Interaction Class | Counter-Evidence / Gap`.
  - *Section 3.1 — Per-Pair Mechanistic Cards* (Pairs 1–4, 2–3 crisp sentences each): Dynamic shared counts, PK/PD directionality, and counter-evidence/missingness.
- **Section 4 — Physicality Audit, Tissue Context, Extra-Credit PGx & Literature**:
  - *Section 4.1 + Figure 5* (`fig4_string_and_expression.png`): Contrast `STRING` functional vs physical dumbbell (`CYP3A4-POR` `0.979` to `0.597` drop vs `GABRA1-GABRB2` `>=0.99`), `E-MTAB-513` adult Brain vs Liver TPM, and `GEO GSE251778` whole-blood MDD context (top hit `GPR18`, `log2FC = -0.493`, `padj = 3.73e-07`, transparently separated from CNS targets).
  - *Section 4.2 + Figure 6* (`fig5_pgx_and_trials_audit.png`) + *Table 5* (7 rows x 6 cols from `experiment/table_pgx_trials_summary.csv`): `Compound | ClinPGx Hits | Key Variants (Ordinal Level) | Total NCTs | Verified Active-Arm Exemplars | Audit Exclusions`.
  - *Section 4.3 + Table 6* (5 rows x 5 cols from `experiment/table_4_external_literature.csv`): `Ref | Authors (Year) | Title & Journal | PMID / DOI | Role in Synthesis`.
- **Section 5 — Documented Attempts, Limitations & Reproducibility**:
  - *Paragraph + Table 7* (6 rows x 5 cols from `experiment/attempt_log.md`): `# | Attempt | Identified Pitfall | Lesson Learned | Implemented Fix`.
  - *Section 5.1. — Core Limitations & Reproducibility*: State the 3 scientific boundaries (no mixture assay data; pyrethroid human clinical/PGx/iLINCS 0-record gaps; AOP 442 developmental AO & GEO whole-blood tissue boundary) plus 1 concise reproducibility paragraph referencing `data/`, `experiment/`, `skill/`, and `report/`.
  - *Section 5.2. — References*: List 18 individual numbered references: the 5 verified peer-reviewed publications (PMID/DOI) followed by 13 individual database/record citations with exact URLs and retrieval dates (`2026-09-21` to `2026-12-19`).

# 6. Output, Numeric Audit & Reproducibility Loop
- Generate `report/report.docx` (and convert to `report/report.pdf`) dynamically via `report/build_report.py` reading directly from `data/` and `experiment/`.
- Run `python experiment/check_numbers.py --report report/report.docx --data . --ignore-small-ints` to verify numeric consistency against `data/` and `experiment/` source files.
- If wording, length (> 20 pages), or conclusions need adjustment, **never hand-edit `report.docx`**; update this `SKILL.md` and `report/build_report.py`, then regenerate.
