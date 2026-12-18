---
name: evidence-report
description: Audit multi-database evidence in data/ and experiment/, verify provenance and solid/dashed link rules, and generate a concise (<= 20 pages, target 10-12 pages) reproducible English final report in report/.
recommended_model: solar-pro4
reasoning_effort: medium
context_window: max
---

# 1. Repository Discovery (Run First)
1. Read `README.md` to locate `data/`, `experiment/`, `skill/`, and `report/`.
2. Run `python experiment/build_analysis.py` to confirm all tables (`experiment/table_*.csv`) and `matplotlib` figures (`experiment/fig*.png`) regenerate cleanly from `data/*.csv`.
3. Read `experiment/attempt_log.md` to include the mandatory Attempts, Mistakes, and Improvements table.

# 2. Pre-Writing Evidence Audit Gate (Must Pass Before Writing)
1. **Provenance completeness**: Every row cited from `data/*.csv` must contain `db_name`, `record_id`, `source_url`, and `retrieved`. Drop or flag any row missing provenance.
2. **Species & condition context**: Preserve `Homo sapiens` vs mammalian/cell-line context and units (`IC50`, `AC50`, `TPM`, `log2FC`, `padj`). Never pool `AC50` and `IC50` into a single potency ranking.
3. **Status discipline**: Distinguish `OBSERVED` from `NO_MATCH` (coverage gap), `EXCLUDED_TEXT_MATCH`, and `EXCLUDED_DO_NOT_CITE` (e.g., `AOP 646` is structure/audit only, never interaction evidence).
4. **Prohibited sources**: Do **NOT** use or mention `STITCH` (`stitch-db.org`), unverified blogs, or fabricated PMIDs/URLs.
5. **CTD Altcha transparency**: If `ctdbase.org` live re-query is gated, state transparently that insecticide interactions come from `CTD_All_Ingredients_Human_Interactions.xlsx` (`2026-09-21`) and drug screening totals from `2026-12-01` pre-screening + non-gated APIs.

# 3. Mandatory Report Content (All 6 Required)
1. **Database Summary Table (`experiment/table_1_db_summary.csv`)**: List every DB used, the exact question it answered, observed vs gap row counts, and file path.
2. **Cross-DB Linkage Map (`experiment/fig1_db_linkage_map.png`)**: Explain identifier bridges (`CAS/CID/InChIKey -> GeneSymbol/NCBI GeneID -> UniProt/ENSP -> KEGG/Reactome/AOP/ClinPGx/NCT`) and explicitly separate **solid lines (DB-observed)** from **dashed lines (analyst-inferred)**.
3. **Final 4 Candidate Pairs & Interaction Rationale (`experiment/table_2_pair_convergence.csv`, `fig2`, `fig3`)**:
   - Pair 1: `Zeta-Cypermethrin + Phenobarbital` (INCB Green x Pyrethroid, Official KEGG Rank #1)
   - Pair 2: `Zeta-Cypermethrin + Carbamazepine` (Psychiatric-Neuro x Pyrethroid, KEGG Rank #2 / CTD #1, `SCN1A` + `CYP3A4`)
   - Pair 3: `Deltamethrin + Fluoxetine` (SSRI x Pyrethroid, KEGG Rank #3, `CYP2D6/2C19` phenoconversion risk)
   - Pair 4: `Diazepam + Flumazenil` (INCB Green Antidote Control, competitive GABA-A antagonism)
   - Report shared-node counts, interaction classification criteria, counter-evidence, and missingness side by side.
4. **External Peer-Reviewed Literature (`experiment/table_4_external_literature.csv`)**: Cite verified PubMed PMIDs/DOIs (Soderlund 2012 `PMID:21710279`, Phillips et al. 2018 `PMID:29392710`, Bousman/Hicks et al. 2023 `PMID:37032427`, Skielboe et al. 1989 `PMID:2513859`, Wang et al. 2021 `PMID:35008465`).
5. **Attempts, Mistakes, and Improvements Table**: Summarize `experiment/attempt_log.md` in one concise table, marking completed vs planned items.
6. **Extra-Credit Analyses (`fig4`, `fig5`)**:
   - Psychiatric disease association (`CTD_DISEASE`, `GEO GSE251778` MDD, `ClinicalTrials.gov` psychiatric studies).
   - Inter-individual pharmacogenomic differences (`ClinPGx` `HLA-B*15:02` Level 1A, `SCN1A` Level 2B, `CYP2D6`/`CYP2C19` Level 3, plus pesticide `NO_MATCH` gap).

# 4. Page Budget & Style Rules (Target 11-14 Pages, Hard Cap <= 20 Pages)
- **Language**: English only for `report/report.docx` and `report/report.pdf`.
- **Typography, Layout & Numeric Formatting**: Use `Calibri 10pt` body text; style headings in dark charcoal (`#1A1A1A` for Title/H1, `#2D3748` for H2 — no bright blue headings). Do **NOT** insert manual `add_page_break()` calls between Abstract and Section 1 or between sections (let content flow continuously so Page 1 is not mostly blank and References do not spill a few lines onto an extra page). Prevent split rows with `w:cantSplit` on all table rows and `keep_with_next = True` on headings, table captions, and figure paragraphs. Round long floating-point decimals in tables (e.g., `log2FC` to 3 decimals, `padj` to `%.2e`) so cells never wrap raw 15-digit floats.
- **Dynamic counts & truthful captions**: Compute all entity counts dynamically from `data/*.csv` in Python (e.g., `len(compounds_identity)` — never hardcode prose counts like "six compounds"). Match every figure caption strictly to the panels actually drawn in the PNG (e.g., `fig4_string_and_expression.png` has 2 panels: `(a)` STRING and `(b)` E-MTAB-513; do not invent a `(c)` panel).
- **Visual-first compression**: Embed **ALL 6 figures** (`experiment/fig0_kegg_screening.png` through `fig5_pgx_and_trials_audit.png`; verify `embedded image count == 6` before finishing) centered at `6.3"-6.5"` width with italicized captions below, place tables and figures first, and limit prose interpretation to **1-3 crisp sentences per paragraph**.
- **Required detail tables**: Include Step 1 official KEGG screening (`table_0_screening_top10.csv`, `fig0_kegg_screening.png`), compound identity (`compounds_identity.csv`), representative human ChEMBL & iLINCS records, AOP 10/442 event chains, per-pair mechanistic cards (Pairs 1-4), Reactome & GEO GSE251778 MDD evidence, and ClinPGx/ClinicalTrials extra-credit audit tables so no extracted DB evidence is omitted.
- **Table styling (Clean Academic / Non-AI Look)**: Style all Word tables with a **light neutral gray header (`#E8EAED`)** with dark charcoal bold text (`#1A1A1A`) and **pure white body rows (`#FFFFFF`)**. Do **NOT** use dark blue headers (`#1F4E79`) or alternating blue zebra-striped rows.
- **Figure styling (`scientific-visualization` standard)**: Use the Okabe-Ito colorblind-safe palette, remove top/right spines (despine), use `layout="constrained"`, and export at `300 DPI` on white backgrounds.
- **Table row cap (CRITICAL for <= 20p)**: Never dump full raw CSVs into Word tables (e.g., do NOT print all 43 ChEMBL rows, 38 expression rows, or 33 CTD disease rows). Cap every detail table at **<= 10 representative rows** (1-2 exemplars per compound or top differential hits), use `0.70"-0.75"` page margins and `8.0-8.5pt` table font, and keep total PDF length strictly **10-16 pages (hard cap <= 20 pages)**.
- **Page budget**: Title/Abstract/DB Summary & Step 1 Screening (3p) | Identity, Linkage, ChEMBL/iLINCS & AOP Chains (3p) | 4-Pair Results & Per-Pair Cards (2-3p) | Reactome/GEO/STRING Context, Extra Credit (ClinPGx/Trials) & Literature (3p) | Attempts/Mistakes, Limitations & References (2p).
- **No hype**: State only what the CSVs and verified literature support. Never claim proven clinical synergy without mixture assay data.

# 5. Section-by-Section Paragraph & Content Blueprint
Follow this exact structure when generating `report/report.docx`:
- **Title & Abstract** (1 paragraph, <= 4 sentences): State the target adverse-outcome focus first (adult seizure `AOP 10 AO 613`, VGSC disruption `AOP 442 MIE 1353`, hepatic `CYP` metabolism), then summarize the 12 DB extracts, official KEGG screening, and top-ranked candidate pairs.
- **Section 1 — Databases Extracted & Step 1 Screening**:
  - *Paragraph 1 + Table 1*: Summarize `experiment/table_1_db_summary.csv` (question answered, observed vs gap/excluded rows, file path).
  - *Paragraph 2 + Table 2*: Summarize `data/compounds_identity.csv` (CAS, PubChem CID, ChEMBL ID, 14-char InChIKey, MW, INCB schedule).
  - *Section 1.2 + Figure 0 + Table 2B*: Explain the 120-pair official KEGG screening (`hsa00980/982/983` 126 genes + `hsa04724-28` 330 genes; 0-hit Quetiapine dropped) using `experiment/table_0_screening_top10.csv`.
- **Section 2 — Cross-DB Linkage, Bioactivity, Signatures & AOP Chains**:
  - *Figure 1 + Paragraph + Table 3*: Explain identifier bridges (`CAS/CID/InChIKey -> GeneSymbol/GeneID -> UniProt/ENSP`) and separate DB-observed solid edges from analyst-inferred dashed edges (`table_3_evidence_edges.csv`).
  - *Section 2.1 + Table 4*: Contrast human `ChEMBL` quantitative hits vs pyrethroid `NO_MATCH` gaps (never pool `AC50` and `IC50`), and report `iLINCS L1000` cell/dose/time records + 3 MoA/Target bridges (`<= 10 rows`).
  - *Section 2.2 + Table 5*: Present `AOP 10` (adult seizure) and `AOP 442` (VGSC, note developmental AO context) event chains, keeping `AOP 646` marked `EXCLUDED_DO_NOT_CITE`.
- **Section 3 — Candidate Pairs, Shared Nodes & Per-Pair Cards**:
  - *Figure 2 + Table 6 + Figure 3*: Show multi-layer shared-node counts, DB coverage gaps, and the integrated network (`table_2_pair_convergence.csv`).
  - *Per-Pair Cards (Pair 1–4, 2–3 sentences each)*: For every pair, state (i) shared KEGG/CTD/Psychiatric/PGx counts, (ii) PK/PD mechanism, and (iii) counter-evidence or missingness.
- **Section 4 — Physicality, Tissue Context, Extra Credit & Literature**:
  - *Figure 4 + Paragraph + Table 6B*: Contrast `STRING` functional vs physical scores (`CYP3A4-POR` 0.979 vs 0.597; `GABRA1-GABRB2` >= 0.98), `E-MTAB-513` adult brain vs liver TPM, `Reactome` reactions, and top `GEO GSE251778` MDD DEGs (`<= 10 rows`).
  - *Figure 5 + Paragraph + Table 7 + Table 8*: Report **extra-credit** `ClinPGx` variants (`HLA-B*15:02` L1A, `SCN1A` L2B, `CYP2D6/2C19` L3, pyrethroid `NO_MATCH`) and `ClinicalTrials.gov` active-arm vs `EXCLUDED_TEXT_MATCH` audits (`<= 10 rows` each).
  - *Table 9*: Cite the 5 verified peer-reviewed references (`table_4_external_literature.csv`).
- **Section 5 — Attempts, Limitations & References**:
  - *Table 10 + Paragraph + References*: Summarize `experiment/attempt_log.md` (6 attempts), state the 3 core limitations (no mixture assay data, CTD `2026-12-17` Altcha gate, pesticide `NO_MATCH` gaps), and list References.

# 6. Output, Numeric Audit & Reproducibility Loop
- Generate `report/report.docx` (and convert to `report/report.pdf`) dynamically via `report/build_report.py` reading directly from `data/` and `experiment/`.
- Run `python experiment/check_numbers.py --report report/report.docx --data . --ignore-small-ints` to verify numeric consistency against `data/` and `experiment/` source files.
- If wording, length (> 20 pages), or conclusions need adjustment, **never hand-edit `report.docx`**; update this `SKILL.md` and `report/build_report.py`, then regenerate.
