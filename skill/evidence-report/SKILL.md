---
name: evidence-report
description: Audit multi-database extracts in data/ and experiment/, enforce strict provenance, controlled terminology, and analytical decision rules, and synthesize a reproducible English final report (hard cap <= 20 pages; written for a second-year undergraduate who took this course) in report/.
recommended_model: solar-pro4
reasoning_effort: medium
context_window: max
---

# Purpose & Core Reproducibility Principle
This skill instructs an AI agent to independently audit the repository's extracted database tables (`data/*.csv`) and analytical outputs (`experiment/*`), then synthesize a complete, clear, evidence-traceable English report (`report/report.docx` and `report/report.pdf`) from scratch.
- **Never fabricate numbers, PMIDs, URLs, or assay findings.** Every quantitative figure, gene symbol, variant ID, and NCT number must come directly from `data/*.csv` or `experiment/table_*.csv`.
- **Never blindly copy stale text.** Always regenerate `experiment/table_*.csv` and `experiment/fig*.png` from `data/*.csv` first, inspect all data files, and write a clean, self-contained `report/build_report.py` that builds `report/report.docx` dynamically from the CSVs according to every specification below.
- **Never hand-edit `report/report.docx`.** If wording, layout, page count, or analytical conclusions need revision, update this `SKILL.md` and `report/build_report.py`, then regenerate.

---

# 1. Repository Discovery & Analysis Regeneration (Run First)
1. Read `README.md` to confirm repository structure (`data/`, `experiment/`, `skill/`, `report/`).
2. Run `python experiment/build_analysis.py` from the repository root and verify that all **7 summary CSVs** (`experiment/table_*.csv`) and all **6 high-resolution 300-DPI figures** (`experiment/fig*.png`) regenerate cleanly without error from `data/*.csv`.
3. Inspect `experiment/attempt_log.md` to capture all 6 iterative attempts, pitfalls, lessons learned, and implemented fixes (translate cleanly into English; never leave Korean characters such as `"완료"` in the English report).
4. Inspect `data/compounds_identity.csv`, `data/aopwiki_pathways.csv`, `data/expression_context.csv`, and all 7 CSVs in `experiment/` to confirm every dynamic count before writing.

---

# 2. Pre-Writing Evidence Audit Gate (Must Pass Before Writing)
1. **Provenance completeness**: Verify every row cited from `data/*.csv` carries `db_name`, `record_id`, `source_url`, and `retrieved`. Exclude and report any row lacking provenance.
2. **Species, tissue & unit discipline**:
   - Preserve `Homo sapiens` vs. mammalian/cell-line context and exact units (`IC50`, `Ki`, `EC50`, `AC50`, `TPM`, `log2FC`, `padj`).
   - **Never pool `AC50` with `IC50`/`Ki`/`EC50`** into a single potency ranking (keep Flumazenil's functional CYP `AC50` separate from its nanomolar GABA-A `Ki`).
   - **Never conflate peripheral blood with adult CNS tissue**: `GEO GSE251778` is whole-blood Major Depressive Disorder (MDD) transcriptomics and must be framed strictly as peripheral psychiatric context, separate from `E-MTAB-513` adult brain vs. liver baseline expression.
   - **Developmental boundary**: `AOP 442`'s downstream adverse outcome (`AO 402`, decreased cognitive function) is developmental; restrict its use to `MIE 1353` and early electrophysiology key events (`KE 1977`, `KE 1983`) for VGSC target context.
3. **Status discipline**: Strictly distinguish `OBSERVED` from `NO_MATCH` (0-record coverage gap), `EXCLUDED_TEXT_MATCH` (ClinicalTrials.gov hits lacking a verified intervention arm), and `EXCLUDED_DO_NOT_CITE` (`AOP 646` is draft/under development and must never be cited as interaction evidence).
4. **Independence & score-interpretation checks**:
   - Two databases citing the same underlying study do **not** count as two independent clinical observations.
   - `STRING v12.5` default combined scores integrate 7 association channels (including text mining and co-expression) and are **not** direct physical binding probabilities; always cross-check against the physical subnetwork (`CYP3A4–POR` drops from `0.979` to `0.597`, below `0.700`, whereas `GABRA1–GABRB2` remains `>= 0.99`).
   - `ClinPGx` clinical annotation levels (`Level 1A`, `2A`, `2B`, `3`) are **ordinal evidence-strength tiers**, not quantitative effect-size ratios.
5. **Prohibited sources**: Do **NOT** use or mention `STITCH` (`stitch-db.org`), unverified blogs, or unverified literature.
6. **CTD provenance**: Insecticide human interactions originate from the curated `2026-09-21` snapshot (`CTD_All_Ingredients_Human_Interactions.xlsx`), and all 15 screening drugs (`3,650` curated human rows in `data/ctd_chemical_genes.csv` and all `120` pairs in `data/step1_ctd_screening_120pairs.csv`) originate from the official CTD web UI batch export (`2026-12-19`, resolving the automated `2026-12-17` ALTCHA anti-bot challenge without bypassing anti-bot controls).

---

# 3. Controlled Terminology & Word-Choice Rules (One Concept, One Term)
Maintain consistent scientific terminology throughout the report:
- **Standard glossary**: `AOP` (Adverse Outcome Pathway), `AOP network`, `MIE` (Molecular Initiating Event), `KE` (Key Event), `KER` (Key Event Relationship), `AO` (Adverse Outcome), `shared node`, `interaction` (default term), `additive`, `synergy`, `antagonism`, `phenoconversion`, `ordinal evidence level`.
- **Prohibited wording (NEVER write any of these)**:
  - `STITCH` (zero mentions anywhere in text, tables, figures, or references)
  - Inflated or promotional claims (`100%`, `pure`, `perfect`, `proven synergy`, `confirmed clinical risk`)
  - Course/slide meta-commentary (`class exemplars excluded`, `from class slides`, `per assignment rubric`)
  - Abrupt traces of discarded earlier drafts inside Sections 1–4 (e.g., never write `"replaced an initial 46-gene list"` in Section 1.1; confine all iterative trial-and-error history strictly to Section 5 / Table 7 so Sections 1–4 read self-contained to a first-time reader)
  - Awkward phrasing such as `"analyst-inferred"` or `"analyst-proposed"`
  - `Figure 0` (always number figures `Figure 1` through `Figure 6`)
  - Inline ASCII arrow chains (`->`) inside prose paragraphs (explain identifier bridges and AOP progressions in natural English sentences)
  - Opaque `GAP` abbreviations inside charts or prose where plain `0` / `0 (No DB entry)` / `0 (No PGx annotations)` is clearer
  - Raw repository file paths (`data/*.csv`, `experiment/*.csv`) inside Tables 2–7 or table captions (file paths belong **only** in Table 1's `File` column and the Section 5.1 Reproducibility paragraph)
  - Any Korean characters (`완료`, etc.) anywhere in the English report
- **Preferred wording**:
  - `inferred` / `inferred link` / `inferred AOP link` (Solid = DB-observed; Dashed = inferred)
  - `For reproducible, pathway-level candidate screening, we used official KEGG gene sets...`
  - Trailing periods on all subsection headings (`1.1.`, `1.2.`, `2.1.`, `3.1.`, `4.1.`, `4.2.`, `4.3.`, `5.1.`, `5.2.`) and comma-separated Reactome IDs (`R-HSA-211948, R-HSA-211897`) so automated numeric verification (`check_numbers.py`) achieves **0 unmatched numbers**.

---

# 4. Analytical & Decision Rules (Must Reproduce Identical Selections & Conclusions)

## 4.1. Step 1 Candidate Screening Rule (120 Pairs -> 4 Final Pairs)
- Input universe (`data/step1_ctd_screening_120pairs.csv`): 8 insecticides × 15 CNS/INCB drugs = `120` pairs. Drop `Quetiapine` after it returns `0` curated human CTD gene hits, leaving an active `8 × 14` screening matrix.
- Official KEGG pathway filter (`data/kegg_pathways.csv`): Drug Metabolism (`hsa00980`, `hsa00982`, `hsa00983`; `126` unique human genes) + Synaptic Neurotransmission (`hsa04724`–`hsa04728`; `330` unique human genes).
- **Exact 3-step selection rule**:
  1. Rank descending by **official KEGG sum** (`kegg_metab + kegg_neuro`),
  2. Break ties by **raw CTD human shared-gene overlap** (`ctd_shared_genes`),
  3. Select the first **three pairs with distinct drugs**, skipping repeated drugs. Three is the fixed follow-up budget; pharmacological classes describe the resulting diversity and are not an additional ranking key.
- **Exact resulting selections (skipping duplicate-drug ties at Ranks #2 and #4)**:
  - **Rank #1 -> Pair 1**: `Zeta-Cypermethrin + Phenobarbital` (`10M + 7N = 17` KEGG; `CTD = 35`; beats Rank #2 `Deltamethrin + Phenobarbital` tied at `17` with `CTD = 25`)
  - **Rank #3 -> Pair 2**: `Zeta-Cypermethrin + Carbamazepine` (`7M + 9N = 16` KEGG; `CTD = 59`, highest CTD overlap; beats Rank #4 `Deltamethrin + Carbamazepine` tied at `16` with `CTD = 32`)
  - **Rank #5 -> Pair 3**: `Deltamethrin + Fluoxetine` (`6M + 9N = 15` KEGG; `CTD = 15`; leading SSRI, outranking Rank #8 `Zeta-Cypermethrin + Fluoxetine` because `15` vs. `12` genes map to official KEGG pathways despite raw CTD `15` vs. `18`)
- **Separate Antagonism Control Pair**: Outside the insecticide × drug matrix, add **Pair 4 (`Diazepam + Flumazenil`)** as a clinically established antagonism control combining an INCB Schedule IV benzodiazepine (`PD 006`) with its competitive GABA-A receptor antagonist (`Skielboe et al., 1989, PMID:2513859`), yielding **7 unique compounds** across the 4 pairs (`Zeta-Cypermethrin` shared by Pairs 1 and 2).

## 4.2. Mechanistic Anchor Rationale (Strictly Data- & Literature-Backed)
Justify the three mechanistic anchors purely from database evidence and peer-reviewed literature:
1. **Adult Epileptic Seizure (`AOP 10`, `AO 613`)**: OECD-endorsed adult seizure pathway (`MIE 667` through `KEs 64, 669, 682, 616` to `AO 613`) providing adverse-outcome context for our GABAergic compounds, whose benzodiazepine-site affinities do not establish initiation at the picrotoxin site: (`Diazepam ChEMBL Ki = 6.60 nM`, `Flumazenil Ki = 0.60 nM`; `Skielboe et al., 1989`; `Wang et al., 2021`).
2. **Voltage-Gated Sodium Channel Disruption (`AOP 442`, `MIE 1353`)**: Anchors the primary molecular target established for Type II pyrethroid neurotoxicity (`Soderlund, 2012, PMID:21710279`) and directly shared with Carbamazepine in `CTD` (`SCN1A`) and `ChEMBL` (`SCN9A IC50 = 22.0 µM`); explicitly bound `AO 402` as developmental and exclude draft `AOP 646`.
3. **Hepatic Cytochrome P450 Metabolism (`KEGG hsa00980, hsa00982, hsa00983`)**: Selected empirically because the 120-pair `CTD × KEGG` screen concentrated its largest shared-gene overlaps in `CYP2B6`, `CYP2C9`, `CYP2C19`, `CYP2D6`, and `CYP3A4` pathways (up to `10` shared genes per pair), reinforced by hepatic tissue enrichment (`E-MTAB-513` liver `CYP2D6` `20.0` vs. brain `0.2` TPM), clinical phenoconversion guidelines (`Bousman et al., 2023, PMID:37032427`), and Reactome catalytic reactions (`R-HSA-76494`, `R-HSA-211948, R-HSA-211897`).

## 4.3. Interaction Classification & Counter-Evidence Rule
- Because no empirical in vitro or clinical mixture-toxicity assays exist for Pairs 1–3, **never claim confirmed clinical synergy**.
- Classify directional PK/PD interaction hypotheses strictly from convergent nodes, known enzyme induction/inhibition, and receptor pharmacology, and **always present counter-evidence and missingness side by side** in Table 4 and Section 3.1.

---

# 5. Page Budget (Per-Section Allocation), Layout & Visual Design Rules

## 5.1. Section Scope and Length Control (Hard Cap <= 20 Pages)
The English report must be understandable to a second-year undergraduate who has taken this data-mining course. There is no 8-10-page target. References, figures and tables count toward the 20-page cap. Keep the existing analytical order and required displays, but allocate explanation by the question each subsection answers.

| Part | Main-text word guide | What the reader should understand |
|---|---|---|
| Title and summary | 130-190 | Research question, scope, selected pairs and what the evidence can establish. |
| Section 1 introduction | 60-120 | What each group of databases contributes and what archived record counts mean. |
| Section 1.1 | 240-340 | Input universe, shared genes, KEGG score, tie-break, distinct-drug rule, three-pair budget and separate control. |
| Section 1.2 | 180-280 | Identity checks, assay measures and units, signatures and genuine query gaps. |
| Section 2 introduction | 120-200 | Identifier links, nodes and edges, observed relationships and inferred links. |
| Section 2.1 | 260-380 | AOP terminology and why adult seizure, sodium channels and metabolism help answer the question; one short paragraph per mechanism after the introduction. |
| Section 3 introduction | 120-210 | Shared versus contextual genes, separate counts, and the PK/PD distinction. |
| Section 3.1 | 380-560 total | Each pair: important result, plain-language mechanism, possible direction and concrete counter-evidence or limitation. |
| Section 4.1 | 260-380 | Functional versus physical evidence, missing scores, baseline RNA/TPM, blood versus brain, log2FC and adjusted p-values. |
| Section 4.2 | 190-320 | PGx and evidence tiers, genetic variant notation, actual interventions and limits of trial registration. |
| Section 4.3 | 25-60 | What the literature adds; retain detailed references in Table 6 and the reference list. |
| Section 5 introduction | 15-45 | Purpose of the historical attempts table without repeating its contents. |
| Section 5.1 | 200-320 | Scientific limits and practical reproduction commands; distinguish code regeneration from independent model generation. |
| Section 5.2 | As needed | The 18 source references, with source IDs and retrieval dates preserved. |

These ranges guide comparable depth, not word-for-word reproduction or mandatory padding. Count narrative prose separately from headings, captions, table cells and references. A justified local deviation is acceptable if the question is answered and the total stays within 20 pages. Inspect the actual document rather than estimating pages from word counts. Cut repeated values and generic background before cutting an explanation needed to interpret a result.

### Reader-Level Writing Rules
- Define unfamiliar terms and abbreviations briefly at first use, then use the same term consistently. Explain PK/PD, induction/inhibition, phenoconversion, PGx tiers, assay measures, RNA/TPM and plot transformations where they affect interpretation. Do not repeat definitions in every section.
- Keep scientific identifiers so claims remain traceable, but place supporting record lists in tables/references. Explain what a gene or pathway contributes before listing IDs.
- Prefer direct sentences with one main claim. Break a dense paragraph by its question or mechanism. Do not impose a fixed sentence count that forces several ideas into one sentence.
- For a result that needs interpretation, explain what it means for the candidate pair and state the relevant limit. Preserve evidence strength, uncertainty and alternative directions; simple wording must not turn an association into a direct mechanism or a possible interaction into measured synergy.
- Use tables and figures for comparisons, not as substitutes for explaining unfamiliar measures. Captions should explain non-obvious scales and missing values. Never add unsupported results or a long textbook glossary to make the prose easier.

## 5.2. Typography, Table Styling & Pagination Rules
- **Body font & margins**: `Calibri 10.5pt` (line spacing `1.12`), `0.65"` page margins on all sides (`7.20"` content width), centered page-number footer.
- **Headings**: Dark charcoal (`#1A1A1A` Title `15.5pt` bold; `#1A1A1A` H1 `13.5pt` bold with thin `#D1D5DB` bottom border; `#2D3748` H2 `10.8pt` bold). Never use bright blue headings.
- **Tables (Clean Academic / Non-AI Look)**:
  - Produce **exactly 7 compact, non-redundant tables** — every table MUST have **<= 6 columns**.
  - **Never duplicate data already plotted in figures** (no separate tables for Step 1 Top 10 already in Figure 1, STRING scores already in Figure 5a, E-MTAB-513 TPM already in Figure 5b, or raw unrelated GEO MDD gene dumps).
  - Use **1-row-per-compound aggregated summary tables** (`table_compound_summary.csv` and `table_pgx_trials_summary.csv`) rather than multi-page raw CSV dumps.
  - Header row: light neutral gray fill (`#E8EAED`), dark charcoal bold text (`#1A1A1A`), `#9CA3AF` bottom border, repeating header XML (`w:tblHeader`), `keep_with_next = True`.
  - Body rows: pure white fill (`#FFFFFF`), `8.0–8.2pt` Calibri, subtle `#D1D5DB` horizontal rules only (no vertical borders, no dark-blue headers, no zebra striping).
  - Pagination integrity: NO manual `add_page_break()` calls; apply `w:cantSplit` on every table row and `keep_with_next = True` on headings, table titles, figure paragraphs, and rows `0..n-2` of small tables (`<= 8` rows) so small tables never split awkwardly across pages.
  - Numeric formatting: round long floats (`log2FC` to 3 decimals, `padj` to `%.2e`).
- **Figures (`scientific-visualization` standard)**:
  - Embed **ALL 6 PNGs** from `experiment/` (verify `embedded image count == 6`) centered at `6.20"–6.55"` width with italicized `8.6pt` gray captions below.
  - Palette (muted editorial; check contrast at the delivered size): Deep Navy `#2B4C7E` (KEGG Metabolism / CNS Drugs), Warm Terracotta `#C85A32` (KEGG Synaptic / Alert Drop), Deep Sage Teal `#2A7B6F` (Insecticides / Physical PPI / Selected Highlights), Dusty Plum `#7D5A82` (Psychiatric Disease / Brain TPM), Warm Ochre `#C99738` (ClinPGx / Liver TPM / Antidote), `PuBu` sequential heatmap, `#F5F5F4` neutral gray labeled `0` for zero-record cells. Maintain strict semantic color consistency across all 6 figures (`300 DPI`, `despine`, `layout="constrained"`).

---

# 6. Exact Specification of All 7 Tables, 6 Figures, Sections & 18 References

## 6.1. Exact 7-Table Specification Matrix (All <= 6 Columns)
| Table | Source CSV | Exact Columns (`<= 6`) | Rows | Notes |
|---|---|---|---|---|
| **Table 1** | `experiment/table_1_db_summary.csv` | `Database \| Analytical Question Answered \| Obs. / Excl. \| Retrieved \| File` | 12 | Format `Obs. / Excl.` as `f"{observed_rows} / {gap_or_excluded_rows}"`; right-align counts, center `Retrieved`. |
| **Table 2** | `experiment/table_compound_summary.csv` | `Compound \| PubChem / ChEMBL / CAS \| Role / INCB Status \| ChEMBL Hits \| Top Human Potency \| iLINCS L1000` | 7 | 1 row per unique compound; Flumazenil CYP `AC50` noted separately. |
| **Table 3** | `experiment/table_3_evidence_edges.csv` | `Edge \| Linked Nodes \| Link Type \| Mechanistic Relation \| DB & Record ID \| Species` | 10 | Render `OBSERVED_SOLID` as `Solid (Observed)` and `INFERRED_DASHED` as `Dashed (Inferred)`. |
| **Table 4** | `experiment/table_2_pair_convergence.csv` | `Pair & Compounds \| KEGG & CTD Overlap \| Shared Psych / PGx Context \| AOP / Pathway Anchor \| Interaction Class \| Counter-Evidence / Gap` | 4 | Compact 6-col synthesis of all dynamically computed pair metrics. |
| **Table 5** | `experiment/table_pgx_trials_summary.csv` | `Compound \| ClinPGx Hits \| Key Variants (Ordinal Level) \| Total NCTs \| Verified Active-Arm Exemplars \| Audit Exclusions` | 7 | 1 row per compound aggregating ClinPGx & ClinicalTrials.gov active-arm audit. |
| **Table 6** | `experiment/table_4_external_literature.csv` | `Ref \| Authors (Year) \| Title & Journal \| PMID / DOI \| Role in Synthesis` | 5 | Verified PubMed articles (`LIT-01` to `LIT-05`). |
| **Table 7** | `experiment/attempt_log.md` | `# \| Attempt \| Identified Pitfall \| Lesson Learned \| Implemented Fix` | 6 | Pure English summary of all 6 logged iterations (zero Korean characters; no raw `data/` paths inside cells). |

## 6.2. Exact 6-Figure Mapping Specification
| Report Number | File in `experiment/` | Width | Panels & Required Caption Content |
|---|---|---|---|
| **Figure 1** | `fig0_kegg_screening.png` | `6.55"` | `(a)` Full `8 x 14` official KEGG pathway score matrix (126 metab + 330 synaptic; green boxes on 3 selected pairs); `(b)` Top 10 ranked selection waterfall (solid = selected Pairs 1–3; faded = skipped with explicit tie/dup/rank reason). |
| **Figure 2** | `fig1_db_linkage_map.png` | `6.20"` | 4-step left-to-right pipeline (`Step 1 Input -> Step 2 Target Lookup -> Step 3 Integration -> Step 4 Outcomes`) with concrete Carbamazepine trace; solid = DB-observed join, dashed = inferred AOP link. |
| **Figure 3** | `fig2_pair_shared_nodes.png` | `6.30"` | `(a)` Grouped counts of shared KEGG genes, shared psychiatric genes, and separate PGx context across 4 pairs; never stack or sum these overlapping layers; `(b)` Compound × DB coverage matrix showing observed counts vs. `0` (gray) cells. |
| **Figure 4** | `fig3_integrated_network.png` | `6.25"` | 4-layer integrated mechanistic network (Compounds, Shared Targets/CYPs, AOP Events, Psychiatric & ClinPGx Outcomes); solid = DB-observed, dashed = inferred AOP links. |
| **Figure 5** | `fig4_string_and_expression.png` | `6.35"` | `(a)` Dumbbell comparison of STRING v12.5 full functional vs. physical scores (`CYP3A4–POR` `0.979` to `0.597` drop vs. `GABRA1–GABRB2` `>= 0.99`); `(b)` `E-MTAB-513` adult human brain vs. liver baseline `log10(TPM + 1)`. |
| **Figure 6** | `fig5_pgx_and_trials_audit.png` | `6.35"` | `(a)` ClinPGx variant annotation counts and top ordinal evidence levels per compound (`0 (No DB entry)` / `0 (No PGx annotations)`); `(b)` Registered human studies in ClinicalTrials.gov (log scale); use points for positive counts and text only for zero, with no invented positive bar. |

## 6.3. Section-by-Section & Paragraph-by-Paragraph Blueprint
- **Title, Subtitle & Executive Summary**: State the 12 standardized DB extracts, 4 candidate pairs spanning 7 unique compounds (2 Type II pyrethroids, 4 CNS/INCB drugs, 1 antidote), target adverse-outcome anchors (`AOP 10 AO 613`, `AOP 442 MIE 1353`, hepatic `CYP` metabolism), official KEGG screening of 120 pairs + antagonism control, and explicit bound that the archive contains no mixture assay for Pairs 1-3.
- **Section 1. Databases Extracted, Compound Scope & Step 1 Screening**:
  - *Intro paragraph + Table 1*: Introduce extraction period (`2026-09-21` to `2026-12-19`), the 3 complementary DB layers (chemical/bioactivity, pathways/interactions/expression, clinical/PGx), and note that every record stores its source URL and retrieval date.
  - *Section 1.1. Objective Step 1 Screening + Figure 1*: State `For reproducible, pathway-level candidate screening, we used official KEGG gene sets` (`hsa00980/982/983` 126 genes + `hsa04724-28` 330 genes), `8 x 15 = 120` pairs -> `8 x 14` active pairs after excluding 0-hit `Quetiapine`, the 3-step selection rule, skipping duplicate-drug ties at Ranks `#2` and `#4` to select `#1, #3, #5`, and adding `Pair 4 (Diazepam + Flumazenil; Skielboe et al., 1989, PMID:2513859)` separately outside the matrix as a clinically established antagonism control.
  - *Section 1.2. Selected Compound Identity, Bioactivity & Signature Coverage + Table 2*: Introduce the 7 unique compounds (Zeta-Cypermethrin shared across Pairs 1–2), INCB Schedule IV status (`Phenobarbital PP 008`, `Diazepam PD 006`), Flumazenil `AC50` separation, and describe 0-hit pyrethroid human ChEMBL records and 0-hit pyrethroid/Phenobarbital/Flumazenil iLINCS records as archived-query coverage gaps, without inventing an assay-distribution explanation (supplemented by 3 MoA/Target bridges: sodium channel, GABA, CYP3A4).
- **Section 2. Cross-Database Identifier Linkage & Mechanistic Context**:
  - *Intro paragraph + Figure 2 + Table 3*: Explain identifier bridges in natural prose (PubChem CID/CAS/InChIKey to ChEMBL/CTD NCBI GeneID/HGNC symbols, then via UniProt/ENSP to pathway/PPI/AOP/PGx/clinical DBs) without ASCII `->` chains, separating solid (DB-observed) from dashed (inferred) edges.
  - *Section 2.1. Mechanistic Anchor Rationale, AOP-Wiki & Reactome Context*: Give the brief DB- and literature-backed justification for all 3 anchors in separate bold-lead paragraphs (Section 4.2 above), `n_aop_obs` observed events (`13`), developmental `AO 402` boundary, retain the exclusion of `AOP 646` in the audit and Table 7 without inserting that drafting history into this subsection, and give relevant Reactome IDs (`R-HSA-76494`, `R-HSA-211948, R-HSA-211897`, `R-HSA-977443`, `R-HSA-5576891`, `R-HSA-112315`).
- **Section 3. Candidate Pair Convergence & Mechanistic Interaction Hypotheses**:
  - *Intro paragraph + Figure 3 + Figure 4 + Table 4*: Highlight CTD overlap (`Pair 2` highest); compare separate overlapping evidence layers without a composite total, systematic pyrethroid 0-record human gaps in ChEMBL/iLINCS/ClinPGx, and 4-layer synthesis.
  - *Section 3.1. Per-Pair Mechanistic Cards* (4 bold-lead cards, short explanations sized by the Section 5.1 guide, all counts dynamically read from `table_2_pair_convergence.csv`):
    - **Pair 1 (`Zeta-Cypermethrin + Phenobarbital`)**: KEGG 10M/7N, CTD 35, dynamically computed shared psychiatric genes and separate PGx context; INCB Schedule IV barbiturate inducing `CYP2B6/CYP3A4` + GABA-A PAM opposing `AOP 10 AO 613` (`Mixed PK Induction + PD Opposing`); caveat: pyrethroid lacks human ChEMBL/iLINCS/ClinPGx/NCT data and Phenobarbital suppresses seizures.
    - **Pair 2 (`Zeta-Cypermethrin + Carbamazepine`)**: Highest CTD (`59`), KEGG 7M/9N, dynamically computed shared psychiatric genes and separate PGx context; CTD `SCN1A` associations with VGSC-family interpretation with opposing gating (pyrethroid prolongs opening [`Soderlund, 2012`] vs. Carbamazepine stabilizes inactivated state) + `CYP3A4` induction + `ClinPGx` `HLA-B*15:02` L1A & `SCN1A rs3812718` L2B; caveat: net direction depends on exposure ratio and CYP3A4 auto-induction.
    - **Pair 3 (`Deltamethrin + Fluoxetine`)**: KEGG 6M/9N, CTD 15, dynamically computed shared psychiatric genes and separate PGx context (`BCL2, CASP3, CYP2D6, SLC6A3`); strong `CYP2D6/CYP2C19` inhibition (phenoconversion) motivating a conditional PK-inhibition hypothesis, with enzyme contributions and mixture exposure-response unresolved; caveat: CPIC 2023 (`PMID:37032427`) assigns no genotype-only dosing change for Fluoxetine monotherapy and Deltamethrin lacks human ChEMBL `IC50`.
    - **Pair 4 (`Diazepam + Flumazenil`)**: KEGG 0M/2N, CTD 3, dynamically computed shared psychiatric genes and separate PGx context centered on `GABRG2` and nanomolar human ChEMBL `Ki` (`6.60 nM` vs. `0.60 nM`); competitive benzodiazepine-site reversal (`Skielboe et al., 1989`); counter-evidence: high micromolar Diazepam bypasses Flumazenil via low-affinity sites (`Wang et al., 2021, PMID:35008465`).
- **Section 4. Physicality Audit, Tissue Context, Extra-Credit PGx & Literature**:
  - *Section 4.1. STRING Physical vs. Functional Audit & Human Tissue Expression + Figure 5*: Contrast `GABRA1–GABRB2` / `GABRA1–GABRG2` (`>= 0.99`) vs. `CYP3A4–POR` (`0.979` to `0.597`, below `0.700`) and `CYP2C19–CYP3A4` / `AKT1–BCL2` (not returned in the archived physical query; label as missing without plotting a zero score); report `E-MTAB-513` higher recorded brain expression, without asserting tissue exclusivity (`GABRA1` `45.0`, `GABRB2` `27.0`, `SCN2A` `18.0`, `SCN1A` `14.0` TPM; Liver `0.0`) vs. liver `CYP2D6` (`20.0` vs. `0.2` TPM); report `GEO GSE251778` top whole-blood MDD DEG dynamically (`GPR18`, `log2FC = -0.493`, `padj = 3.73e-07`) strictly as peripheral psychiatric context.
  - *Section 4.2. Extra Credit: Inter-Individual PGx (ClinPGx) & ClinicalTrials.gov Audit + Figure 6 + Table 5*: Note ordinal ClinPGx tiers (`Carbamazepine` 11 annotations led by `HLA-B*15:02` L1A & `SCN1A rs3812718` L2B; L3 for Fluoxetine `CYP2D6`, Diazepam `CYP2C19`, Phenobarbital `HLA-B*51:01`) and `ClinicalTrials.gov armsInterventionsModule` audit excluding non-intervention text matches (`NCT07004257`, `NCT04230161` -> `EXCLUDED_TEXT_MATCH`).
  - *Section 4.3. External Peer-Reviewed Literature Anchors + Table 6*: Summarize the 5 verified PubMed references.
- **Section 5. Documented Attempts, Limitations & Reproducibility**:
  - *Intro + Table 7*: Summarize all 6 documented iterations from `experiment/attempt_log.md` in crisp English: (1) manual 46-gene panel -> official KEGG pathways; (2) automated `2026-12-17` CTD ALTCHA block -> official `2026-12-19` web UI export of all 15 drugs (`3,650` human rows); (3) AOP-Wiki JSON 0-event failure -> BeautifulSoup HTML parse (`14` rows, `AOP 646` excluded); (4) iLINCS `perturbagen` filter bug -> `treatment` key + 3 MoA bridges; (5) raw Deltamethrin ClinicalTrials count (`13`) -> `armsInterventionsModule` audit; (6) STRING `CYP3A4–POR` `0.979` misinterpretation -> parallel functional/physical subnetwork dumbbell audit.
  - *Section 5.1. Core Limitations & Reproducibility*: State the **3 scientific boundaries** (no mixture assays / PK-PD plausibility only; archived human quantitative bioactivity/PGx/iLINCS gaps, distinguishing Deltamethrin vector-control registration from direct mixture evidence; `AOP 442` developmental `AO 402` & `GEO` whole-blood tissue boundary) followed by 1 concise reproducibility paragraph referencing `data/`, `experiment/build_analysis.py`, `report/build_report.py`, `skill/evidence-report/SKILL.md`, and `experiment/check_numbers.py`.
  - *Section 5.2. References*: List all **18 individual numbered references** (8.4pt hanging indent):
    1. Soderlund DM (2012), *Arch Toxicol*, `PMID:21710279`, `DOI:10.1007/s00204-011-0726-x`
    2. Phillips EJ et al. (2018), *Clin Pharmacol Ther*, `PMID:29392710`, `DOI:10.1002/cpt.1004`
    3. Bousman CA, Hicks JK et al. (2023), *Clin Pharmacol Ther*, `PMID:37032427`, `PMCID:PMC10564324`
    4. Skielboe M et al. (1989), *Br J Anaesth*, `PMID:2513859`
    5. Wang N et al. (2021), *Int J Mol Sci*, `PMID:35008465`
    6. PubChem (`https://pubchem.ncbi.nlm.nih.gov/`, retrieved `2026-12-17`)
    7. INCB Green List (`https://www.incb.org/`, cross-checked `2026-12-17`)
    8. ChEMBL (`https://www.ebi.ac.uk/chembl/`, retrieved `2026-12-17`)
    9. CTD (`https://ctdbase.org/`, snapshots `2026-09-21`, `2026-11-13`; web export `2026-12-19`)
    10. AOP-Wiki AOP 10 (`https://aopwiki.org/aops/10`, retrieved `2026-12-17`)
    11. AOP-Wiki AOP 442 (`https://aopwiki.org/aops/442`, retrieved `2026-12-17`)
    12. Expression Atlas E-MTAB-513 (`https://www.ebi.ac.uk/gxa/experiments/E-MTAB-513/Results`, retrieved `2026-10-07`)
    13. GEO GSE251778 (`https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE251778`, retrieved `2026-11-13`)
    14. iLINCS L1000 LIB_5 (`http://www.ilincs.org/ilincs/signatures/main`, retrieved `2026-12-17`)
    15. STRING v12.5 (`https://string-db.org/`, TaxID 9606, retrieved `2026-12-17`)
    16. KEGG (`https://www.kegg.jp/`, `hsa00980/982/983` & `hsa04724-28`, retrieved `2026-12-17`)
    17. Reactome (`https://reactome.org/`, `R-HSA-76494, R-HSA-211948, R-HSA-211897, R-HSA-977443, R-HSA-5576891, R-HSA-112315`, retrieved `2026-12-17`)
    18. ClinPGx (`https://www.clinpgx.org/`) and ClinicalTrials.gov API v2 (`https://clinicaltrials.gov/`, retrieved `2026-12-17`)

---

# 7. Output, Automated Verification & Completion Checklist
1. Save the generator script as `report/build_report.py`, run it to generate `report/report.docx`, and export `report/report.pdf` (when Word/LibreOffice is available).
2. Run all mandatory post-build audits:
   - `python experiment/check_numbers.py --report report/report.docx --data . --ignore-small-ints` -> **MUST PASS (`Unmatched candidates: 0`)**.
   - Confirm programmatically: `len(tables) == 7` (all `<= 6` columns), `len(inline_shapes) == 6`, `'stitch' not in text.lower()`, zero Korean characters, and `PDF pages <= 20` .
3. In your final response, include a **Completion Checklist** mapping all 6 mandatory requirements + extra-credit items (Psychiatric disease & Inter-individual PGx) to their exact report sections, tables, and figures.
4. A failed check starts the repair-and-rebuild procedure in Section 8. Do not treat an error message, an unverified draft, or a list of failures as the completed deliverable.

---

# 8. Recovery, Repair and Revalidation (Persist Until a Usable Deliverable Exists)

## 8.1. Default Behaviour and Repair Loop
- **Actively resolve failures and continue.** A missing package, parsing error, failed command, numeric discrepancy, or layout defect is a repair task, not a reason to stop. Make routine reversible fixes without asking the user to approve each retry.
- Before changing generated files, preserve the last successfully verified outputs in a temporary directory outside the submitted report. Build replacements in a separate working directory when practical; promote them only after validation. A previous report may be a recovery checkpoint, but must not be silently presented as a new reproduction.
- On failure: inspect the exact error and affected inputs; identify the earliest faulty stage; repair its code, configuration, extraction method, or interpretation; regenerate all dependent tables, figures and report files; rerun the failed check and any checks affected by the repair.
- If the same error recurs, change the diagnosis or method. Do not spend the remaining run repeating an unchanged command. Continue independent report sections and validations while resolving the blocked component.
- Record material failures, attempted remedies, their actual outcomes and remaining dependencies in `experiment/reproduction_log.md`. Keep this execution log separate from the six historical collection attempts in Table 7; never describe an attempted repair as successful before checking it.

## 8.2. Failure-Specific Recovery Routes
| Failure | Required recovery sequence | Revalidation |
|---|---|---|
| Script, import, path or CSV failure | Confirm repository root and interpreter; install missing packages from `requirements.txt` in an isolated environment when needed; check encoding (`utf-8-sig`), delimiters, headers, types and required files; repair the responsible stage. Do not substitute empty data or zero counts for a failed read. | Rerun analysis and verify output schemas, counts and pair-specific evidence. |
| DOCX/PDF table extraction fails | Follow Section 8.3. Recover the table structure using an alternative parser or rendered-page inspection; reconcile it against authoritative structured data. | Check headers, row and column counts, merged cells, units, signs, decimals and record IDs. |
| Numbers, candidate ranks or evidence disagree | Trace each disputed claim to the relevant compound, source row, status filter and set operation. Recompute from source CSVs and repair the earliest wrong computation or wording. Expected selections are regression checks, not values to force into the output. | Run both numeric and semantic checks. If verified source evidence changes a result, document the difference and revise dependent conclusions rather than forcing agreement. |
| Source URL, API or remote database unavailable | Use the provenance-bearing archived extracts first. If information is genuinely missing, try official exports, alternative official endpoints or authoritative records with matching identifiers. Respect access controls. Preserve the original snapshot and log any newly retrieved evidence separately before integration. | Verify identifiers, species, conditions, dates and provenance. Distinguish a real zero-hit query from a retrieval failure. |
| Evidence missing or ambiguous | Inspect other archived records and authoritative supporting sources; distinguish direct evidence from mechanistic context. Narrow or remove only the unsupported claim, retain the supported analysis and explain the scientific boundary. | Recheck all affected text, tables and network edges; do not fabricate a result to fill a required slot. |
| More than 20 pages, dense prose, clipped tables, overlaps or unreadable figures | Remove redundant prose, aggregate repeated rows, split paragraphs by question and repair widths, wrapping and pagination in the generators. Preserve essential evidence, counter-evidence, references and readable type sizes. | Rebuild DOCX and PDF; count pages and inspect every rendered page, including captions and table continuations. |
| PDF conversion or document rendering fails | Diagnose the converter; try Word or LibreOffice as available, then another usable local renderer. DOCX alone is an allowed submission format, so complete and inspect that document through Word or another compatible viewer if PDF remains unavailable. | Confirm the actual document page count and layout in a working renderer. Do not infer page count from word count or announce visual validation without viewing the result. |
| Required generation model fails or is misconfigured | Check the available model identifier, provider connection and runtime reasoning/context settings; repair configuration and retry the requested Solar Pro 4 run. Use code and other tools to diagnose and prepare inputs while retaining Solar Pro 4 as the final report-writing model. | Record actual model/runtime settings and generation outcome. YAML recommendations alone do not prove the settings were applied; another model's draft is not a Solar reproduction. |

## 8.3. Table Reading: Structured Data First, Unstructured as a Recovery Option
1. Prefer authoritative `data/*.csv` and regenerated `experiment/table_*.csv` for calculations and table contents. Do not read numbers back out of rendered report tables when their structured sources are available.
2. When a document itself must be read, inspect DOCX tables with `python-docx` (including merged cells and text split across runs); for PDFs, attempt layout-aware extraction and compare against the rendered page. Plain text extraction alone does not preserve table structure.
3. If these methods lose rows, columns or cell relationships, try **Unstructured**: for example, its local `partition_docx` or `partition_pdf` interfaces, choosing table inference/OCR options supported by the installed version. Inspect the extracted table structure/HTML and compare it with the page image and source data. Treat OCR and inferred cells as candidates requiring verification.
4. Install optional parsing/OCR dependencies in an isolated environment as needed; they are not required for the ordinary CSV-based report build. Use another local parser or visual reconstruction for the affected table if installation or extraction fails. Save a verified structured copy and its document/page provenance so the same recovery need not be repeated.
5. Instructor-recommended introduction: https://youtu.be/fsdW-W2uPB8?si=czr2LIx7062NsKoc . The instructor mentioned a free allowance of about 10,000 pages per person; verify current service terms and availability rather than assuming that allowance is still offered. Local parsing does not require a hosted-service account. If a hosted route is needed, use only appropriately shareable material and authorized credentials; never put keys in the repository.

## 8.4. Completion and Last-Resort Handling
- The goal is a **usable English report and reproducible supporting files**, not merely a successful command. Before completion, run the analysis, numeric audit and semantic audit; check all required content, tables, figures, terminology and English-only text; inspect pagination and rendered layout; confirm the final-writing model when claiming a Solar-generated final submission.
- Repair invalid outputs and repeat validation until all required checks pass. Do not obtain a pass by disabling a check, loosening a threshold, changing a number without evidence, deleting a required section, or relabelling a broken extraction as `NO_MATCH`.
- Lack of scientific evidence is different from a technical failure: a supported statement that mixture evidence is unavailable is a legitimate scientific limitation. A broken script or unread table is a technical problem to resolve, not a substitute scientific conclusion.
- Treat unresolved failure as a **last resort**, only after applicable recovery routes and materially different methods have been tried and documented, or when an unavailable external dependency requires user action or a real deadline/resource constraint prevents further work. Ask for a specific missing input early while continuing independent work; do not wait until the end to reveal a known dependency.
- Even then, save the best supported, usable report and its generator, preserve the last verified version, and clearly identify the exact unresolved requirement and its effect. Do not return only an error or discard completed work. Do not label an unverified or non-Solar fallback as fully compliant; state precisely what remains to finish.


# Evidence Semantics and Readability Audit
- Psychiatric shared genes are the intersection of both compounds' observed CTD genes and observed psychiatric disease genes. Preserve their identities; do not add trial counts. PGx context is the union of annotated genes for either compound, not a shared-gene count. Never sum overlapping evidence layers into composite nodes or rank candidates by such a sum.
- Verify raw CTD intersections against screening totals. Recompute candidate selection with the explicit three-candidate budget and distinct-drug rule. Report full matrix ranks, not renumbered selected ranks.
- A CTD gene association is not a binding assay or proof of a causal adverse direction. Carbamazepine's archived ChEMBL sodium-channel assay concerns SCN9A, not SCN1A; use CTD and ClinPGx for SCN1A links.
- Use AOP 10 for adult seizure context; benzodiazepine-site pharmacology does not establish MIE 667 picrotoxin-site initiation. Do not draw a causal AOP 442 to AOP 10 edge without archived shared-event or KER evidence.
- Zero-record claims are bounded to archived queries. Deltamethrin NCT07838701 concerns vector-control spraying and dengue, not direct therapeutic dosing or mixture neurotoxicity. Trial registration and completion do not establish efficacy, safety, or posted results.
- Missing STRING physical edges are not measured zero scores. Label them without score markers or connecting lines, and state the query scope; a physical network is not direct pairwise binding proof. Baseline RNA does not establish tissue exclusivity or enzyme activity.
- Separate Sections 1.1, 2.1, 4.1, 4.2 and 5.1 into short paragraphs by analytical question. Keep detailed potency and expression values in their dedicated table/section. Explain iLINCS precursor-cell signatures as coverage context, not adult CNS observations.
- Run `python experiment/verify_evidence.py` in addition to `check_numbers.py`; numeric occurrence alone does not verify the correct compound, relation, or meaning.

- Derive control-pair pathway counts from the same CTD intersections and KEGG sets as other pairs: GABRB3 and GABRG2 give two synaptic genes, not one. Preserve archived chemical identifiers without asserting stereoisomer equivalence.


# Reader Feedback: Editorial Rules
- Assume the course reader already knows antagonism and nano/micromolar concentration units. Do not add a basic unit lesson or repeatedly define antagonism; explain database-specific terms such as curation and the meaning of Schedule IV where first needed.
- Write the selection rule directly. Avoid gratuitous negative statements about methods not used, and avoid phrasing that implies an earlier draft is being corrected inside the scientific account.
- Connect stereoisomer limits to the identity-matching step. Keep excluded draft-AOP history in the evidence audit and historical attempts, while keeping the main mechanistic explanation focused on retained evidence.
- Preserve raw data notation, but render micro concentrations as µM and receptor subunits with Greek letters (for example, α2/β3/γ2). Check symbols across prose and displayed tables.
- In generated tables use vertical centre alignment and zero paragraph spacing before/after cell text. Remove accidental empty cell paragraphs during regeneration; do not use blank lines to simulate alignment.
