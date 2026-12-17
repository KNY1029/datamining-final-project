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
- **Visual-first compression**: Embed **ALL 6 figures** (`experiment/fig0_kegg_screening.png` through `fig5_pgx_and_trials_audit.png`; verify `embedded image count == 6` before finishing), place tables and figures first, and limit prose interpretation to **1-3 crisp sentences per paragraph**.
- **Required detail tables**: Include Step 1 official KEGG screening (`table_0_screening_top10.csv`, `fig0_kegg_screening.png`), compound identity (`compounds_identity.csv`), representative human ChEMBL & iLINCS records, AOP 10/442 event chains, per-pair mechanistic cards (Pairs 1-4), Reactome & GEO GSE251778 MDD evidence, and ClinPGx/ClinicalTrials extra-credit audit tables so no extracted DB evidence is omitted.
- **Table row cap (CRITICAL for <= 20p)**: Never dump full raw CSVs into Word tables (e.g., do NOT print all 43 ChEMBL rows, 38 expression rows, or 33 CTD disease rows). Cap every detail table at **<= 10 representative rows** (1-2 exemplars per compound or top differential hits), use `0.70"-0.75"` page margins and `8.0-8.5pt` table font, and keep total PDF length strictly **10-16 pages (hard cap <= 20 pages)**.
- **Page budget**: Title/Abstract/DB Summary & Step 1 Screening (3p) | Identity, Linkage, ChEMBL/iLINCS & AOP Chains (3p) | 4-Pair Results & Per-Pair Cards (2-3p) | Reactome/GEO/STRING Context, Extra Credit (ClinPGx/Trials) & Literature (3p) | Attempts/Mistakes, Limitations & References (2p).
- **No hype**: State only what the CSVs and verified literature support. Never claim proven clinical synergy without mixture assay data.

# 5. Output & Reproducibility Loop
- Generate `report/report.docx` (and convert to `report/report.pdf`) dynamically via `report/build_report.py` reading directly from `data/` and `experiment/`.
- If wording, length (> 20 pages), or conclusions need adjustment, **never hand-edit `report.docx`**; update this `SKILL.md` and `report/build_report.py`, then regenerate.
