---
name: evidence-report
description: Audit multi-database extracts in data/ and experiment/, enforce strict provenance, controlled terminology, and analytical decision rules, and synthesize an English submission report of 20 pages or fewer plus a reproducible Solar evaluation report in report/.
recommended_model: solar-pro4
reasoning_effort: max
context_window: max
---

# Purpose & Core Reproducibility Principle
This skill instructs an AI agent to independently audit the repository's extracted database tables (`data/*.csv`) and analytical outputs (`experiment/*`), then synthesize a complete, clear, evidence-traceable English report (`report/report.docx` and `report/report.pdf`) from scratch.
- **Evaluation protocol**: Omx uses this GitHub repository to ask the named report-writing model to create a new report from `skill/`, `experiment/` and `data/`. Follow the model and reasoning settings explicitly named in this skill, and use maximum context. If model/reasoning settings are absent, use Solar Pro 4 with `max` reasoning. Before grading, compare the new report with the submitted report and summarize material differences.
- **Reproduce the broad flow and conclusions**: The instructor does not expect identical reports. Preserve the project scope, main analytical flow, selected candidate conclusions and evidence-based interpretation. Keep the coverage, depth and length reasonably close to the completed submission, without forcing identical wording, section order, table/figure count or layout. Do not pad the report or compress it into a substantially different one. The submitted report has a 20-page limit; the reproduction is not penalized solely for exceeding 20 pages, but should remain comparable in length to the submitted reference.
- **Never fabricate numbers, PMIDs, URLs, or assay findings.** Every quantitative figure, gene symbol, variant ID, and NCT number must come directly from `data/*.csv` or `experiment/table_*.csv`.
- **Recompute from the archived source extracts.** `experiment/build_analysis.py` reads the fixed `data/*.csv` snapshots and regenerates derived metrics, summary CSVs and figures; do not treat existing summary CSVs as the only source of truth or re-query live databases unless an extract is missing or a check fails.
- **The selected Solar Pro 4 run must author the final report.** Inspect the regenerated outputs and source records, then write the report narrative and its DOCX-generation code from the evidence. The existing `report/build_report.py` is a local editorial and layout reference; simply rerunning its saved prose is not a Solar-authored reproduction. Mechanical helpers and verified calculations may be reused, but review and author the final claims and wording in the Solar run.
- **Never hand-edit `report/report.docx`.** If wording, layout, page count, or analytical conclusions need revision, update this `SKILL.md` and `report/build_report.py`, then regenerate.

---

# 1. Repository Discovery & Analysis Regeneration (Run First)
1. Read `README.md` to confirm repository structure (`data/`, `experiment/`, `skill/`, `report/`).
2. Run `python experiment/build_analysis.py` from the repository root and verify that all **7 summary CSVs** (`experiment/table_*.csv`) and all **7 high-resolution 300-DPI figures** (`experiment/fig*.png`) regenerate cleanly without error from `data/*.csv`.
3. Inspect `experiment/attempt_log.md` to capture all 6 iterative attempts, pitfalls, lessons learned, and implemented fixes (translate cleanly into English; never leave Korean characters such as `"완료"` in the English report).
4. Inspect `data/compounds_identity.csv`, `data/aopwiki_pathways.csv`, `data/expression_context.csv`, and all 7 derived CSVs in `experiment/` to confirm every dynamic count before writing. Trace material claims back to the archived `data/*.csv` rows.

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
  - Abrupt traces of discarded earlier drafts inside Sections 1–4 (e.g., never write `"replaced an initial 46-gene list"` in Section 1.1; confine all iterative trial-and-error history strictly to Section 5 / Table 6 so Sections 1–4 read self-contained to a first-time reader)
  - Awkward phrasing such as `"analyst-inferred"` or `"analyst-proposed"`
  - `Figure 0` (always number figures `Figure 1` through `Figure 7`)
  - Inline ASCII arrow chains (`->`) inside prose paragraphs (explain identifier bridges and AOP progressions in natural English sentences)
  - Opaque `GAP` abbreviations inside charts or prose where plain `0` / `0 (No DB entry)` / `0 (No PGx annotations)` is clearer
  - Raw repository file paths (`data/*.csv`, `experiment/*.csv`) inside Tables 2–7 or table captions (file paths belong **only** in Table 1's `File` column and the Section 5.1 Reproducibility paragraph)
  - Any Korean characters (`완료`, etc.) anywhere in the English report
  - Repetitive defensive `"not-X-but-Y"` phrasing (e.g., `"is X, not Y"` repeated across consecutive paragraphs) or awkward `"archived"` adjectives in reader-facing prose (prefer `"public database extracts"`, `"collected records"`, or `"extracted"`), as well as uncited documentation/help URLs in Section 5.2 References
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
- **Separate Antagonism Control Pair**: Outside the insecticide × drug matrix, add **Pair 4 (`Diazepam + Flumazenil`)** as a clinically established pharmacological benchmark control combining an INCB Schedule IV benzodiazepine (`PD 006`) with its competitive GABA-A receptor antagonist (`Skielboe et al., 1989, PMID:2513859`), yielding **7 unique compounds** across the 4 pairs (`Zeta-Cypermethrin` shared by Pairs 1 and 2). Explain its benchmark role explicitly: it demonstrates how a clinically verified receptor-level interaction appears across the 12 databases (only 3 CTD and 2 KEGG shared genes, yet nanomolar ChEMBL binding affinity and confirmed clinical reversal), calibrating interpretation against the high shared-gene counts of Pairs 1–3.

## 4.2. Mechanistic Anchor Rationale (Strictly Data- & Literature-Backed)
Justify the three mechanistic anchors purely from database evidence and peer-reviewed literature:
1. **Adult Epileptic Seizure (`AOP 10`, `AO 613`)**: OECD-endorsed adult seizure pathway (`MIE 667` through `KEs 64, 669, 682, 616` to `AO 613`) providing adverse-outcome context for our GABAergic compounds, whose benzodiazepine-site affinities do not establish initiation at the picrotoxin site: (`Diazepam ChEMBL Ki = 6.60 nM`, `Flumazenil Ki = 0.60 nM`; `Skielboe et al., 1989`; `Wang et al., 2021`).
2. **Voltage-Gated Sodium Channel Disruption (`AOP 442`, `MIE 1353`)**: Anchors the primary molecular target established for Type II pyrethroid neurotoxicity (`Soderlund, 2012, PMID:21710279`) and directly shared with Carbamazepine in `CTD` (`SCN1A`) and `ChEMBL` (`SCN9A IC50 = 22.0 µM`); explicitly bound `AO 402` as developmental and exclude draft `AOP 646`.
3. **Hepatic Cytochrome P450 Metabolism (`KEGG hsa00980, hsa00982, hsa00983`)**: Selected empirically because the 120-pair `CTD × KEGG` screen concentrated its largest shared-gene overlaps in `CYP2B6`, `CYP2C9`, `CYP2C19`, `CYP2D6`, and `CYP3A4` pathways (up to `10` shared genes per pair), reinforced by hepatic tissue enrichment (`E-MTAB-513` liver `CYP2D6` `20.0` vs. brain `0.2` TPM), clinical phenoconversion guidelines (`Bousman et al., 2023, PMID:37032427`), and Reactome catalytic reactions (`R-HSA-76494`, `R-HSA-211948, R-HSA-211897`).

## 4.3. Interaction Classification & Counter-Evidence Rule
- No direct co-exposure response test for the exact selected Pair 1–3 ingredients was retrieved. Related animal/cell studies of generic cypermethrin with Phenobarbital exist; distinguish those treatment/pretreatment analogues from Zeta-Cypermethrin mixture-synergy evidence. **Never claim confirmed clinical synergy.**
- Classify directional PK/PD interaction hypotheses strictly from convergent nodes, known enzyme induction/inhibition, and receptor pharmacology, and **always present counter-evidence and missingness side by side** in Table 4 and Section 3.1.

---

# 5. Page Budget (Per-Section Allocation), Layout & Visual Design Rules

## 5.1. Section Scope and Length Control
The submitted English report must be understandable to a second-year undergraduate who has taken this data-mining course and must stay within 20 pages, including references, figures and tables. The evaluation reproduction should follow the submitted report's composition and approximate length rather than treating a different page count as a goal. Use the word ranges below to preserve comparable depth, not to pad or cut evidence mechanically. Preserve the analytical questions and broad flow, but allow equivalent displays and section arrangements when they convey the same evidence and conclusions.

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
| Section 5 introduction | 15-45 | Purpose of the historical attempts table without repeating its contents. |
| Section 5.1 | 200-320 | Scientific limits and a brief repository reproducibility pointer; keep exact commands, runtime settings and recovery steps in this skill. Distinguish code regeneration from independent model generation. |
| Section 5.2 | As needed | Trace each substantive claim to archived records and include only the relevant, verified external references with identifiers and retrieval dates. |

These ranges guide comparable depth, not word-for-word reproduction or mandatory padding. Count narrative prose separately from headings, captions, table cells and references. The submitted report must stay within 20 pages. For the evaluation reproduction, compare its actual length with the completed submission and keep them reasonably close; do not force an exact page count or remove necessary evidence solely to meet the submission cap. Inspect the actual document rather than estimating pages from word counts. Cut repeated values and generic background before cutting an explanation needed to interpret a result.

### Paragraph Plan (Soft Targets; Preserve the Section Budgets Above)
Use the following paragraph sequence as a provisional plan for consistent report structure. The per-paragraph ranges are approximate planning bands, not quotas; the subsection word range above takes priority. After the submitted report is complete, check this plan against its actual paragraph sequence and length, then use the finished submission as the primary reference for the Omx reproduction. A paragraph should answer one question, connect a result to its interpretation, and state its relevant limit where needed. Do not force fixed sentence counts or repeat every table value in prose.

| Location | Paragraph sequence and purpose | Approximate words |
|---|---|---:|
| Executive summary | One compact overview: question and scope; selected pairs; what the archived evidence can and cannot establish. | 130–190 total |
| Section 1 introduction | One paragraph introducing the database groups, extraction window and archived-record counts. | 60–120 |
| Section 1.1 | (1) candidate universe and pathway score; (2) ranking, tie and distinct-drug rule; (3) selected pairs and separate control. | 3 × 75–110 |
| Section 1.2 | (1) chemical identity and assay comparability; (2) signature coverage and bounded zero-record findings. | 2 × 85–135 |
| Section 2 introduction | One paragraph explaining identifier bridges, observed links and inferred links. | 120–200 |
| Section 2.1 | Three short bold-led paragraphs: adult seizure/AOP 10; sodium-channel disruption/AOP 442; hepatic CYP metabolism. | 3 × 85–125 |
| Section 3 introduction | (1) compare shared biological evidence; (2) distinguish PGx context and PK/PD interpretation. | 2 × 60–105 |
| Section 3.1 | Four pair cards, each covering its strongest evidence, plausible interaction direction and counter-evidence or uncertainty. | 4 × 95–140 |
| Section 4.1 | (1) functional versus physical STRING links; (2) adult brain versus liver expression; (3) whole-blood psychiatric context and its tissue limit. | 3 × 85–125 |
| Section 4.2 | (1) ClinPGx variants and drug-specific adverse-response context; (2) ClinicalTrials.gov intervention audit and coverage limits. | 2 × 95–160 |
| Section 5 introduction | One sentence or short paragraph introducing the attempt log. | 15–45 |
| Section 5.1 | Three concise scientific-boundary paragraphs, followed by one brief repository/reproduction pointer. | 4 × 45–80 |
| Section 5.2 | Numbered reference list; preserve identifiers and retrieval dates for cited sources, adding authoritative sources only when they support a material claim. | As needed |

Keep a paragraph only when its evidence or explanation is needed. Combine adjacent roles when the section would otherwise repeat itself, or split a paragraph if it carries multiple independent claims; preserve the sequence and section-level budget rather than matching this table mechanically.

### Reader-Level Writing Rules
- Define unfamiliar terms and abbreviations briefly at first use, then use the same term consistently. Explain PK/PD, induction/inhibition, phenoconversion, PGx tiers, assay measures, RNA/TPM and plot transformations where they affect interpretation. Do not repeat definitions in every section.
- Keep scientific identifiers so claims remain traceable, but place supporting record lists in tables/references. Explain what a gene or pathway contributes before listing IDs.
- Prefer direct sentences with one main claim. Break a dense paragraph by its question or mechanism. Do not impose a fixed sentence count that forces several ideas into one sentence.
- For a result that needs interpretation, explain what it means for the candidate pair and state the relevant limit. Preserve evidence strength, uncertainty and alternative directions; simple wording must not turn an association into a direct mechanism or a possible interaction into measured synergy.
- Use tables and figures for comparisons, not as substitutes for explaining unfamiliar measures. Captions should explain non-obvious scales and missing values. Never add unsupported results or a long textbook glossary to make the prose easier.

The exact table and figure architecture below describes the current submission design. The assignment allows a free report format; in an independent reproduction, equivalent tables, reordered sections or a different figure count are acceptable when they preserve the required analyses, conclusions and useful visual evidence.

## 5.2. Typography, Table Styling & Pagination Rules
- **Body font & margins**: `Calibri 11pt` fixed across all narrative paragraphs and pair cards — explicitly set `Pt(11.0)` on BOTH the Word `Normal` style AND every body run so font size never drifts across PCs (line spacing `1.12`), `0.65"` page margins on all sides (`7.20"` content width), centered page-number footer.
- **Headings**: Dark charcoal (`#1A1A1A` Title `15.5pt` bold; `#1A1A1A` H1 `13.5pt` bold with thin `#D1D5DB` bottom border; `#2D3748` H2 `10.8pt` bold). Never use bright blue headings.
- **Tables (Clean Academic / Non-AI Look)**:
  - The current submission design uses **6 compact, non-redundant tables** — every table MUST have **<= 6 columns**. Cite supporting literature in relevant prose and the numbered reference list; do not duplicate it in a separate literature table. In an independent reproduction, equivalent displays are acceptable when they preserve the same analytical information.
  - **Never duplicate data already plotted in figures** (no separate tables for Step 1 Top 10 already in Figure 1, STRING scores already in Figure 6a, E-MTAB-513 TPM already in Figure 6b, or raw unrelated GEO MDD gene dumps).
  - Use **1-row-per-compound aggregated summary tables** (`table_compound_summary.csv` and `table_pgx_trials_summary.csv`) rather than multi-page raw CSV dumps.
  - Header row: light neutral gray fill (`#E8EAED`), dark charcoal bold text (`#1A1A1A`), `#9CA3AF` bottom border, repeating header XML (`w:tblHeader`), `keep_with_next = True`.
  - Body rows: pure white fill (`#FFFFFF`), `8.0–8.2pt` Calibri, subtle `#D1D5DB` horizontal rules only (no vertical borders, no dark-blue headers, no zebra striping).
  - Pagination integrity: NO manual `add_page_break()` calls; apply `w:cantSplit` on every table row and `keep_with_next = True` on headings, table titles, figure paragraphs, and rows `0..n-2` of small tables (`<= 8` rows) so small tables never split awkwardly across pages.
  - Numeric formatting: round long floats (`log2FC` to 3 decimals, `padj` to `%.2e`).
- **Figures (`scientific-visualization` standard)**:
  - Embed **ALL 7 PNGs** from `experiment/` (verify `embedded image count == 7`) centered at `6.20"–6.55"` width with italicized `8.6pt` gray captions below.
  - Palette (muted editorial; check contrast at the delivered size): Deep Navy `#2B4C7E` (KEGG Metabolism / CNS Drugs), Warm Terracotta `#C85A32` (KEGG Synaptic / Alert Drop), Deep Sage Teal `#2A7B6F` (Insecticides / Physical PPI / Selected Highlights), Dusty Plum `#7D5A82` (Psychiatric Disease / Brain TPM), Warm Ochre `#C99738` (ClinPGx / Liver TPM / Antidote; use soft Ochre `#E5C98B` for Level-3-only ClinPGx bars in Figure 7a so all ClinPGx bars share one hue), smooth muted-navy sequential heatmap (`#F5F7FA` at `0` through `#1B3D63` at max with thin white cell gridlines so `0` blends cleanly without stark white holes), `#F5F5F4` neutral gray labeled `0` for zero-record coverage cells. Maintain strict semantic color consistency across all 7 figures (`300 DPI`, `despine`, `layout="constrained"`).

---

# 6. Current Submission Design and Reproduction Content Guide

## 6.1. Current Submission's 6-Table Specification (All <= 6 Columns)
| Table | Source CSV | Exact Columns (`<= 6`) | Rows | Notes |
|---|---|---|---|---|
| **Table 1** | `experiment/table_1_db_summary.csv` | `Database \| Analytical Question Answered \| Obs. / Excl. \| Retrieved \| File` | 12 | Format `Obs. / Excl.` as `f"{observed_rows} / {gap_or_excluded_rows}"`; right-align counts, center `Retrieved`. |
| **Table 2** | `experiment/table_compound_summary.csv` | `Compound \| PubChem / ChEMBL / CAS \| Role / INCB Status \| ChEMBL Hits \| Top Human Potency \| iLINCS L1000` | 7 | 1 row per unique compound; Flumazenil CYP `AC50` noted separately. |
| **Table 3** | `experiment/table_3_evidence_edges.csv` | `Edge \| Linked Nodes \| Link Type \| Mechanistic Relation \| DB & Record ID \| Species` | 10 | Render `OBSERVED_SOLID` as `Solid (Observed)` and `INFERRED_DASHED` as `Dashed (Inferred)`. |
| **Table 4** | `experiment/table_2_pair_convergence.csv` | `Pair & Compounds \| KEGG & CTD Overlap \| Shared Psych / PGx Context \| AOP / Pathway Anchor \| Interaction Class \| Counter-Evidence / Gap` | 4 | Compact 6-col synthesis of all dynamically computed pair metrics. |
| **Table 5** | `experiment/table_pgx_trials_summary.csv` | `Compound \| ClinPGx Hits \| Key Variants (Ordinal Level) \| Total NCTs \| Verified Active-Arm Exemplars \| Audit Exclusions` | 7 | 1 row per compound aggregating ClinPGx & ClinicalTrials.gov active-arm audit. |
| **Table 6** | `experiment/attempt_log.md` | `# \| Attempt \| Identified Pitfall \| Lesson Learned \| Implemented Fix` | 6 | Pure English summary of all 6 logged iterations (zero Korean characters; no raw `data/` paths inside cells). |

## 6.2. Current Submission's 7-Figure Mapping
| Report Number | File in `experiment/` | Width | Panels & Required Caption Content |
|---|---|---|---|
| **Figure 1** | `fig0_kegg_screening.png` | `6.55"` | `(a)` Full `8 x 14` official KEGG pathway score matrix (126 metab + 330 synaptic; green boxes on 3 selected pairs); `(b)` Top 10 ranked selection waterfall (solid = selected Pairs 1–3; faded = skipped with explicit tie/dup/rank reason). |
| **Figure 2** | `fig1_db_linkage_map.png` | `6.20"` | Four-stage multi-database pipeline with input, chemical-to-gene/activity lookup, pathway/PPI integration and outcome/context branches. The Carbamazepine trace must distinguish CTD/ClinPGx SCN1A associations from the extracted ChEMBL SCN9A assay; the CTD condition panel mixes ADHD and neurological terms. |
| **Figure 3** | `fig2_pair_shared_nodes.png` | `6.30"` | `(a)` Grouped counts of shared KEGG genes, shared condition-panel genes, and separate PGx context across 4 pairs; never stack or sum these overlapping layers. CTD terms mix psychiatric and neurological conditions, so do not label the whole panel psychiatric; identify Pair 3's SLC6A3–ADHD association specifically; `(b)` Compound x DB coverage matrix showing observed counts vs. `0` (gray) cells. |
| **Figure 4** | `fig3_integrated_network.png` | `6.25"` | Four-column integrated evidence network (Compounds, Shared Targets/CYPs, AOP Events, Clinical/PGx Context) connecting verified CTD/ChEMBL/STRING/Reactome/CTD-Condition/ClinPGx links (solid) and inferred AOP links (dashed) with zero box text overflow. |
| **Figure 5** | `fig6_pair_gene_membership.png` | `6.55"` | 2×2 per-pair exact gene-by-layer membership matrix (`(a)` Pair 1 through `(d)` Pair 4) showing exact gene symbols across KEGG Metabolism, KEGG Synaptic, CTD Condition Panel, and ClinPGx (with ochre diamonds below a dashed divider for drug-only PGx genes, horizontal connectors for multi-layer hubs, and exact `+other CTD` counts in each panel subtitle). |
| **Figure 6** | `fig4_string_and_expression.png` | `6.35"` | `(a)` Dumbbell comparison of STRING v12.5 full functional vs. physical scores (`CYP3A4–POR` `0.979` to `0.597` drop vs. `GABRA1–GABRB2` `>= 0.99`); `(b)` `E-MTAB-513` adult human brain vs. liver baseline `log10(TPM + 1)`. |
| **Figure 7** | `fig5_pgx_and_trials_audit.png` | `6.35"` | `(a)` ClinPGx variant annotation counts and top ordinal evidence levels per compound (`0 (No DB entry)` / `0 (No PGx annotations)`); `(b)` ClinicalTrials.gov coverage audit (log scale), shown as database coverage rather than evidence for an individual-risk bonus; use points for positive counts and text only for zero. |

## 6.3. Current Submission Blueprint and Reproduction Content Checks

The report must describe information extracted from the databases, explain how records from different databases were linked, and discuss the selected combinations and evidence for possible interactions. Credible external literature and institutional sources may supplement the database evidence; any added source must be authoritative and traceable. Use tables and `matplotlib` visualizations to present analysis clearly, and write the submitted report in English. The course's W14 guidance also calls for a concise attempts/lessons/improvements table. The current six-table/six-figure arrangement is one presentation design, not a prescribed format.

When reports receive equal scores, the shorter report receives extra credit. Remove repeated values and generic background, and use figures and tables to present comparisons concisely without dropping evidence or explanation needed to support the conclusions.

For the Omx comparison, check whether the new report retains these required contents, the main candidate conclusions, key supporting and counter-evidence, and the overall analytical flow. A different section order, table count or visual layout is not by itself a failure when the same conclusions and evidence remain clear.
- **Title, Subtitle & Executive Summary**: Describe the archived database evidence by its role and scope without stating a total database count; cover 4 candidate pairs spanning 7 unique compounds (2 Type II pyrethroids, 4 CNS/INCB drugs, 1 antidote), target adverse-outcome anchors (`AOP 10 AO 613`, `AOP 442 MIE 1353`, hepatic `CYP` metabolism), official KEGG screening of 120 pairs + antagonism control, and distinguish the archived database gap from the targeted literature search: no exact selected-pair response was retrieved; related generic cypermethrin + Phenobarbital studies exist for Pair 1, with different compounds or treatment designs.
- **Section 1. Databases Extracted, Compound Scope & Step 1 Screening**:
  - *Intro paragraph + Table 1*: Introduce extraction period (`2026-09-21` to `2026-12-19`), the 3 complementary DB layers (chemical/bioactivity, pathways/interactions/expression, clinical/PGx), and note that every record stores its source URL and retrieval date.
  - *Section 1.1. Objective Step 1 Screening + Figure 1*: State `For reproducible, pathway-level candidate screening, we used official KEGG gene sets` (`hsa00980/982/983` 126 genes + `hsa04724-28` 330 genes), `8 x 15 = 120` pairs -> `8 x 14` active pairs after excluding 0-hit `Quetiapine`, the 3-step selection rule, skipping duplicate-drug ties at Ranks `#2` and `#4` to select `#1, #3, #5`, and adding `Pair 4 (Diazepam + Flumazenil; Skielboe et al., 1989, PMID:2513859)` separately outside the matrix as a clinically established antagonism control.
  - *Section 1.2. Selected Compound Identity, Bioactivity & Signature Coverage + Table 2*: Introduce the 7 unique compounds (Zeta-Cypermethrin shared across Pairs 1–2), INCB Schedule IV status (`Phenobarbital PP 008`, `Diazepam PD 006`), and Flumazenil `AC50` separation. ChEMBL pyrethroid zeroes apply only to the selected human-target quantitative endpoints. For iLINCS `LIB_5`, retain only returned signatures whose compound field exactly matches the requested name after synonym search: current exact-name counts are Carbamazepine 49, Fluoxetine 33, Diazepam 11, Flumazenil 15, and 0 for both pyrethroids and Phenobarbital. The Phenobarbital synonym query returns 14 `Primidone` rows; exclude them. These are single-compound human-cell signatures, not adult-brain or mixture data. Keep the three MoA/Target bridge examples separate from exact compound signatures.
- **Section 2. Cross-Database Identifier Linkage & Mechanistic Context**:
  - *Intro paragraph + Figure 2 + Table 3*: Explain identifier bridges in natural prose (PubChem CID/CAS/InChIKey to ChEMBL/CTD NCBI GeneID/HGNC symbols, then via UniProt/ENSP to pathway/PPI/AOP/PGx/clinical DBs) without ASCII `->` chains, separating solid (DB-observed) from dashed (inferred) edges.
  - *Section 2.1. Mechanistic Anchor Rationale, AOP-Wiki & Reactome Context*: Give the brief DB- and literature-backed justification for all 3 anchors in separate bold-lead paragraphs (Section 4.2 above), `n_aop_obs` observed events (`13`), developmental `AO 402` boundary, retain the exclusion of `AOP 646` in the audit and Table 6 without inserting that drafting history into this subsection, give relevant Reactome IDs (`R-HSA-76494`, `R-HSA-211948, R-HSA-211897`, `R-HSA-977443`, `R-HSA-5576891`, `R-HSA-112315`), and end with a 1-sentence signpost linking forward to Section 3 where the four candidate pairs are evaluated against these anchors.
- **Section 3. Candidate Pair Convergence & Mechanistic Interaction Hypotheses**:
  - *Intro paragraph + Figure 3 + Figure 4 + Table 4*: Highlight CTD overlap (`Pair 2` highest); compare separate overlapping evidence layers without a composite total, systematic pyrethroid 0-record human gaps in ChEMBL/iLINCS/ClinPGx, and 4-layer synthesis.
  - *Section 3.1. Per-Pair Mechanistic Cards* (4 bold-lead cards, short explanations sized by the Section 5.1 guide, all counts dynamically read from `table_2_pair_convergence.csv`):
    - **Pair 1 (`Zeta-Cypermethrin + Phenobarbital`)**: KEGG 10M/7N, CTD 35, dynamically computed shared condition-panel genes and separate PGx context; Phenobarbital hepatic-enzyme induction and GABA-A positive modulation can affect PK and PD in different directions. Mention related generic-cypermethrin/Phenobarbital animal-cell studies (PMIDs `11428908`, `11003126`) as analogue or treatment evidence, not tests of the selected Zeta-Cypermethrin mixture; the exact pair response remains untested in retrieved sources.
    - **Pair 2 (`Zeta-Cypermethrin + Carbamazepine`)**: Highest CTD (`59`), KEGG 7M/9N, dynamically computed shared condition-panel genes and separate PGx context; CTD `SCN1A` associations with VGSC-family interpretation with opposing gating (pyrethroid prolongs opening [`Soderlund, 2012`] vs. Carbamazepine stabilizes inactivated state) + `CYP3A4` induction + `ClinPGx` `HLA-B*15:02` L1A & `SCN1A rs3812718` L2B; caveat: net direction depends on exposure ratio and CYP3A4 auto-induction.
    - **Pair 3 (`Deltamethrin + Fluoxetine`)**: KEGG 6M/9N, CTD 15, dynamically computed shared condition-panel genes and separate PGx context (`BCL2, CASP3, CYP2D6, SLC6A3`); name the specific CTD ADHD association through `SLC6A3` and distinguish it from neurological terms in the panel. `CYP2D6/CYP2C19` inhibition (phenoconversion) motivating a conditional PK-inhibition hypothesis, with enzyme contributions and mixture exposure-response unresolved; caveat: CPIC 2023 (`PMID:37032427`) assigns no genotype-only dosing change for Fluoxetine monotherapy and Deltamethrin lacks human ChEMBL `IC50`.
    - **Pair 4 (`Diazepam + Flumazenil`)**: KEGG 0M/2N, CTD 3, dynamically computed shared condition-panel genes and separate PGx context centered on `GABRG2` and nanomolar human ChEMBL `Ki` (`6.60 nM` vs. `0.60 nM`); competitive benzodiazepine-site reversal (`Skielboe et al., 1989`); counter-evidence: high micromolar Diazepam bypasses Flumazenil via low-affinity sites (`Wang et al., 2021, PMID:35008465`).
- **Section 4. Physicality Audit, Tissue Context, PGx Context & Literature**:
  - *Section 4.1. STRING Physical vs. Functional Audit & Human Tissue Expression + Figure 6*: Contrast `GABRA1–GABRB2` / `GABRA1–GABRG2` (`>= 0.99`) vs. `CYP3A4–POR` (`0.979` to `0.597`, below `0.700`) and `CYP2C19–CYP3A4` / `AKT1–BCL2` (not returned in the physical subnetwork query; label as missing without plotting a zero score); report `E-MTAB-513` higher recorded brain expression, without asserting tissue exclusivity (`GABRA1` `45.0`, `GABRB2` `27.0`, `SCN2A` `18.0`, `SCN1A` `14.0` TPM; Liver `0.0`) vs. liver `CYP2D6` (`20.0` vs. `0.2` TPM); report `GEO GSE251778` top whole-blood MDD DEG dynamically (`GPR18`, `log2FC = -0.493`, `padj = 3.73e-07`) strictly as peripheral psychiatric context.
  - *Section 4.2. Individual drug-response PGx context & ClinicalTrials.gov coverage audit + Figure 7 + Table 5*: Explain ClinPGx evidence tiers (`Carbamazepine` 11 annotations led by `HLA-B*15:02` L1A & `SCN1A rs3812718` L2B; L3 for Fluoxetine `CYP2D6`, Diazepam `CYP2C19`, Phenobarbital `HLA-B*51:01`) as drug-response context, not evidence of pesticide susceptibility. Treat `ClinicalTrials.gov` as a DB coverage audit; exclude non-intervention text matches (`NCT07004257`, `NCT04230161`) and do not present trial counts as the psychiatric-link or individual-adverse-effect bonus analysis.
- **Section 5. Documented Attempts, Limitations & Reproducibility**:
  - *Intro + Table 6*: Summarize all 6 documented iterations from `experiment/attempt_log.md` in crisp English: (1) manual 46-gene panel -> official KEGG pathways; (2) automated `2026-12-17` CTD ALTCHA block -> official `2026-12-19` web UI export of all 15 drugs (`3,650` human rows); (3) AOP-Wiki JSON 0-event failure -> BeautifulSoup HTML parse (`14` rows, `AOP 646` excluded); (4) iLINCS synonym-search and exact-name audit: exclude 14 Phenobarbital-query rows labelled Primidone, retain exact-compound counts (including 15 Flumazenil signatures), and download Flumazenil single-agent profiles; keep 3 MoA bridges separate; (5) raw Deltamethrin ClinicalTrials count (`13`) -> `armsInterventionsModule` audit; (6) STRING `CYP3A4–POR` `0.979` misinterpretation -> parallel functional/physical subnetwork dumbbell audit.
  - *Section 5.1. Core Limitations & Reproducibility*: State the boundaries: no direct pair-specific mixture response data retrieved (with related Pair 1 analogues distinguished); PK/PD hypotheses only; exact archived human quantitative bioactivity/PGx/iLINCS coverage limits; Deltamethrin vector-control registration is not direct mixture evidence; CTD condition terms mix psychiatric and neurological labels; candidate selection depends on pathway overlap; `AOP 442` developmental `AO 402` and `GEO` whole-blood tissue boundaries. Follow with one concise repository pointer naming `data/`, `experiment/`, `report/` and `skill/`.
  - *Section 5.2. References*: Include a numbered, claim-driven list of verified database records, peer-reviewed papers and authoritative labels. The current report is a working baseline, not a fixed reference count or required bibliography. Place citations near the claims they support. For mechanism claims, trace CTD action records to their PMIDs and check the original papers; use current DailyMed/FDA labels for drug-label claims. Do not infer enzyme induction solely from pathway membership. Current additions include Li et al. (2019), Loscher & Rogawski (2012), Harvey & Preskorn (2001), and official phenobarbital, Carbamazepine and Fluoxetine labels.
---

# 7. Output, Automated Verification & Completion Checklist
1. Before the Omx evaluation run, preserve a read-only copy of the completed submitted report outside the output path. Inspect this skill's YAML and use its specified model/reasoning settings; set context to maximum. If model/reasoning settings are absent, use Solar Pro 4 with `max` reasoning.
2. Run the analysis and evidence audits, then have the selected Solar model author a fresh report from the regenerated evidence. Save executable DOCX-generation code as `report/build_report.py`, run it to create `report/report.docx`, and export `report/report.pdf` when a local renderer is available. Do not claim Solar authorship if the existing saved prose is merely rerun unchanged.
3. Before grading, compare the new report with the preserved submitted report and prepare a concise difference summary. Check section order and coverage, candidate conclusions, key numbers and evidence, tables/figures, limitations and approximate length. Classify material items as retained, changed, omitted or added; do not score the reports by sentence-level similarity.
4. Run all mandatory post-build audits for the project submission generator:
   - `python experiment/check_numbers.py --report report/report.docx --data . --ignore-small-ints` -> **MUST PASS (`Unmatched candidates: 0`)**.
   - For the submitted report, confirm the current design has 6 tables (all `<= 6` columns), 7 embedded figures, explicit `11pt` body font (`Normal` style and body runs), no `stitch` mention and no Korean characters, and is `<= 20` pages. Before spending final `Solar Pro 4` runs, stress-test `SKILL.md` in a clean session using a lightweight model (e.g., `Gemini Helium` / `GPT-6 Luna` / `solar mini 4.5`) and refine `SKILL.md` until all checks pass; then run `Solar Pro 4` cleanly to confirm the final submission. For an Omx reproduction, verify the required contents and conclusions; record page and word counts and compare them with the preserved submission, but do not fail it solely for a different number of tables/figures or for exceeding 20 pages.
5. In your final response, include a **Completion Checklist** mapping the instructor-required content, psychiatric-association and individual-adverse-effect bonus analyses, and concise visual presentation to the generated report. Report section and table/figure locations where they help identify the evidence; do not imply that the exact current layout is a course requirement.
6. A failed check starts the repair-and-rebuild procedure in Section 8. Do not treat an error message, an unverified draft, or a list of failures as the completed deliverable.

---

# 8. Recovery, Repair and Revalidation (Persist Until a Usable Deliverable Exists)

## 8.1. Default Behaviour and Repair Loop
- **Actively resolve failures and continue.** A missing package, parsing error, failed command, numeric discrepancy, or layout defect is a repair task, not a reason to stop. Make routine reversible fixes without asking the user to approve each retry.
- Before changing generated files, preserve the last successfully verified outputs in a temporary directory outside the submitted report. Build replacements in a separate working directory when practical; promote them only after validation. A previous report may be a recovery checkpoint, but must not be silently presented as a new reproduction.
- On failure: inspect the exact error and affected inputs; identify the earliest faulty stage; repair its code, configuration, extraction method, or interpretation; regenerate all dependent tables, figures and report files; rerun the failed check and any checks affected by the repair.
- If the same error recurs, change the diagnosis or method. Do not spend the remaining run repeating an unchanged command. Continue independent report sections and validations while resolving the blocked component.
- Record material failures, attempted remedies, their actual outcomes and remaining dependencies in `experiment/reproduction_log.md`. Keep this execution log separate from the six historical collection attempts in Table 6; never describe an attempted repair as successful before checking it.

## 8.2. Failure-Specific Recovery Routes
| Failure | Required recovery sequence | Revalidation |
|---|---|---|
| Script, import, path or CSV failure | Confirm repository root and interpreter; install missing packages from `requirements.txt` in an isolated environment when needed; check encoding (`utf-8-sig`), delimiters, headers, types and required files; repair the responsible stage. Do not substitute empty data or zero counts for a failed read. | Rerun analysis and verify output schemas, counts and pair-specific evidence. |
| DOCX/PDF table extraction fails | Follow Section 8.3. Recover the table structure using an alternative parser or rendered-page inspection; reconcile it against authoritative structured data. | Check headers, row and column counts, merged cells, units, signs, decimals and record IDs. |
| Numbers, candidate ranks or evidence disagree | Trace each disputed claim to the relevant compound, source row, status filter and set operation. Recompute from source CSVs and repair the earliest wrong computation or wording. Expected selections are regression checks, not values to force into the output. | Run both numeric and semantic checks. If verified source evidence changes a result, document the difference and revise dependent conclusions rather than forcing agreement. |
| Source URL, API or remote database unavailable | Use the provenance-bearing archived extracts first. If information is genuinely missing, try official exports, alternative official endpoints or authoritative records with matching identifiers. Respect access controls. Preserve the original snapshot and log any newly retrieved evidence separately before integration. | Verify identifiers, species, conditions, dates and provenance. Distinguish a real zero-hit query from a retrieval failure. |
| Evidence missing or ambiguous | Inspect other archived records and authoritative supporting sources; distinguish direct evidence from mechanistic context. Narrow or remove only the unsupported claim, retain the supported analysis and explain the scientific boundary. | Recheck all affected text, tables and network edges; do not fabricate a result to fill a required slot. |
| Submitted report exceeds 20 pages, or reproduction scope/length drifts materially from the submitted report; dense prose, clipped tables, overlaps or unreadable figures | For a submission, remove redundancy and repair layout to meet the 20-page cap. For an evaluation reproduction, compare with the submitted reference and restore its broad analytical flow, key conclusions, evidence depth and approximate length. Do not require identical sections or displays, and do not cut required evidence solely to force the reproduction below 20 pages. | Rebuild DOCX and PDF; count pages, compare required contents, conclusions and length with the reference, and inspect rendered pages for usability. |
| PDF conversion or document rendering fails | Diagnose the converter; try Word or LibreOffice as available, then another usable local renderer. DOCX alone is an allowed submission format, so complete and inspect that document through Word or another compatible viewer if PDF remains unavailable. | Confirm the actual document page count and layout in a working renderer. Do not infer page count from word count or announce visual validation without viewing the result. |
| Required generation model fails or is misconfigured | Check the available model identifier, provider connection and runtime reasoning/context settings; repair configuration and retry the requested Solar Pro 4 run. Use code and other tools to diagnose and prepare inputs while retaining Solar Pro 4 as the final report-writing model. | Record actual model/runtime settings and generation outcome. YAML recommendations alone do not prove the settings were applied; another model's draft is not a Solar reproduction. |

## 8.3. Table Reading: Structured Data First, Unstructured as a Recovery Option
1. Prefer authoritative `data/*.csv` and regenerated `experiment/table_*.csv` for calculations and table contents. Do not read numbers back out of rendered report tables when their structured sources are available.
2. When a document itself must be read, inspect DOCX tables with `python-docx` (including merged cells and text split across runs); for PDFs, attempt layout-aware extraction and compare against the rendered page. Plain text extraction alone does not preserve table structure.
3. If these methods lose rows, columns or cell relationships, try **Unstructured**: for example, its local `partition_docx` or `partition_pdf` interfaces, choosing table inference/OCR options supported by the installed version. Inspect the extracted table structure/HTML and compare it with the page image and source data. Treat OCR and inferred cells as candidates requiring verification.
4. Install optional parsing/OCR dependencies in an isolated environment as needed; they are not required for the ordinary CSV-based report build. Use another local parser or visual reconstruction for the affected table if installation or extraction fails. Save a verified structured copy and its document/page provenance so the same recovery need not be repeated.
5. Instructor-recommended introduction: https://youtu.be/fsdW-W2uPB8?si=czr2LIx7062NsKoc . The instructor mentioned a free allowance of about 10,000 pages per person; verify current service terms and availability rather than assuming that allowance is still offered. Local parsing does not require a hosted-service account. If a hosted route is needed, use only appropriately shareable material and authorized credentials; never put keys in the repository.

## 8.4. Completion and Last-Resort Handling
- The goal is a **usable English report and reproducible supporting files**, not merely a successful command. Before completion, run the analysis, numeric audit and semantic audit; check all required content, tables, figures, terminology and English-only text; inspect pagination and rendered layout; confirm Solar Pro 4 authored the final narrative and generation code when claiming a Solar-generated final submission.
- Repair invalid outputs and repeat validation until all required checks pass. Do not obtain a pass by disabling a check, loosening a threshold, changing a number without evidence, deleting a required section, or relabelling a broken extraction as `NO_MATCH`.
- Lack of scientific evidence is different from a technical failure: a supported statement that mixture evidence is unavailable is a legitimate scientific limitation. A broken script or unread table is a technical problem to resolve, not a substitute scientific conclusion.
- Treat unresolved failure as a **last resort**, only after applicable recovery routes and materially different methods have been tried and documented, or when an unavailable external dependency requires user action or a real deadline/resource constraint prevents further work. Ask for a specific missing input early while continuing independent work; do not wait until the end to reveal a known dependency.
- Even then, save the best supported, usable report and its generator, preserve the last verified version, and clearly identify the exact unresolved requirement and its effect. Do not return only an error or discard completed work. Do not label an unverified or non-Solar fallback as fully compliant; state precisely what remains to finish.


# Evidence Semantics and Readability Audit
- The archived CTD condition panel contains mixed psychiatric, neurological and broad neurotoxicity terms. Intersect compound CTD genes with the observed panel genes, preserve gene-to-condition labels, and do not describe every panel term as psychiatric. Among currently shared links, identify the ADHD association (`SLC6A3`, Pair 3) explicitly; other mapped terms include Alzheimer disease, Parkinson disease, neurotoxicity syndromes, tremor and neurodevelopmental disorders. These are curated associations, not evidence of chemical causation. Do not add trial counts. PGx context is the union of annotated genes for either compound, not a shared-gene count. Never sum overlapping evidence layers into composite nodes or rank candidates by such a sum.
- Verify raw CTD intersections against screening totals. Recompute candidate selection with the explicit three-candidate budget and distinct-drug rule. Report full matrix ranks, not renumbered selected ranks. Because these same overlaps contribute to selection, describe them as screening evidence rather than independent validation.
- A CTD gene association is not a binding assay or proof of a causal adverse direction. Carbamazepine's archived ChEMBL sodium-channel assay concerns SCN9A, not SCN1A; use CTD and ClinPGx for SCN1A links.
- Use AOP 10 for adult seizure context; benzodiazepine-site pharmacology does not establish MIE 667 picrotoxin-site initiation. Do not draw a causal AOP 442 to AOP 10 edge without archived shared-event or KER evidence.
- Zero-record claims are bounded to archived queries. Deltamethrin NCT07838701 concerns vector-control spraying and dengue, not direct therapeutic dosing or mixture neurotoxicity. Trial registration and completion do not establish efficacy, safety, or posted results.
- For iLINCS `findTermWithSynonyms`, record both returned rows and exact compound-field matches; synonym matches can be another chemical (the Phenobarbital query returned `Primidone`). Store query term, library, retrieved IDs, cell line, dose, time and retrieval date. Do not call a missing result proof that the compound was never tested.
- Missing STRING physical edges are not measured zero scores. Label them without score markers or connecting lines, and state the query scope; a physical network is not direct pairwise binding proof. Baseline RNA does not establish tissue exclusivity or enzyme activity.
- Separate Sections 1.1, 2.1, 4.1, 4.2 and 5.1 into short paragraphs by analytical question. Keep detailed potency and expression values in their dedicated table/section. Explain iLINCS precursor-cell signatures as coverage context, not adult CNS observations.
- Run `python experiment/verify_evidence.py` in addition to `check_numbers.py`; numeric occurrence alone does not verify the correct compound, relation, or meaning. The disease cache is a mapping with `axes`, `count`, and `diseases`; use its disease list, never the mapping keys, as condition names.
- For drug-mechanism claims, follow archived CTD action records to their cited PMIDs and verify the proposition in the primary source. Use current official labels (e.g., DailyMed/FDA) for autoinduction and drug-interaction statements; pathway membership alone does not establish induction or inhibition.

- Derive control-pair pathway counts from the same CTD intersections and KEGG sets as other pairs: GABRB3 and GABRG2 give two synaptic genes, not one. Preserve archived chemical identifiers without asserting stereoisomer equivalence.


# Reader Feedback: Editorial Rules
- Assume the course reader already knows antagonism and nano/micromolar concentration units. Do not add a basic unit lesson or repeatedly define antagonism. Explain curation as database review of source evidence and state that Schedule IV is an INCB controlled-substance category at first use.
- Write the selection rule directly and name Table 1's `Obs. / Excl.` column explicitly when explaining retained row counts. Avoid gratuitous negative statements (`not-X-but-Y`), repetitive `"archived"` wording, or phrasing that implies an earlier draft is being corrected inside the scientific account. Keep all four Pair card bold lead-ins identically formatted and include only references actually cited in the report or tables (no uncited help-doc URLs).
- Connect stereoisomer limits to the identity-matching step honestly: state that `Zeta-Cypermethrin` (S-isomer-enriched) entries were distinguished from generic racemic cypermethrin entries rather than assuming stereoisomer equivalence (do not overclaim isomer-composition verification across every DB). Keep excluded draft-AOP history in the evidence audit and historical attempts, while keeping the main mechanistic explanation focused on retained evidence.
- Preserve raw data notation, but render micro concentrations as µM and receptor subunits with Greek letters (for example, α2/β3/γ2). Check symbols across prose and displayed tables.
- In generated tables use vertical centre alignment and zero paragraph spacing before/after cell text. Remove accidental empty cell paragraphs during regeneration; do not use blank lines to simulate alignment.
- Figure 2 retains the multi-database pipeline structure: compound input, three lookup sources, pathway/PPI integration and outcome/context branches. Label iLINCS compound-treatment signatures separately from MoA/target bridge searches. Keep its concrete Carbamazepine trace and distinguish the CTD/ClinPGx SCN1A association from the ChEMBL SCN9A assay.
- Figure 4 displays the four-column integrated evidence network (Compounds, Shared Targets/CYPs, AOP Events, Clinical/PGx Context) using solid lines for recorded/curated database evidence and dashed lines for inferred AOP links, ensuring every label fits cleanly inside its node box.
