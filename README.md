# Multi-Database Mixture Neurotoxicity & Psychiatric-PGx Interaction Analysis

Reproducible final project repository for Data Mining (2026-2). This project integrates public biomedical and toxicological databases to evaluate shared-node convergence, mechanistic interaction hypotheses, psychiatric disease links, and inter-individual pharmacogenomic variability across 4 candidate insecticide–drug/antidote pairs.

## Repository Structure

| Folder | Role | Key Files |
|---|---|---|
| `data/` | Standardized DB extracts (CSV with `db_name`, `record_id`, `source_url`, `retrieved`, `species`, `evidence_status`), consolidated literature/FDA label table, & collection scripts | `collect_1_chem_pathway.py`, `collect_2_omics_clinical.py`, `collect_ilincs_live.py`, 15 curated CSVs (including `external_literature_evidence.csv`) |
| `experiment/` | Cross-DB network integration, shared-node metrics, `matplotlib` figures (`fig1_`–`fig8_`), automated 20-point audit gate, and attempt log | `build_analysis.py`, `audit_report_quality.py`, `verify_evidence.py`, `check_numbers.py`, `7 table_*.csv` + `expanded_network_stats.csv`, `8 fig1_*.png–fig8_*.png`, `attempt_log.md` |
| `skill/` | Primary reproduction skill and 4 bundled companion skills for `Solar Pro 4` / coding agents | `skill/evidence-report/SKILL.md` + bundled `scientific-visualization`, `scientific-writing`, `humanizer`, `docx` |
| `report/` | Reproducible English final report (`15 pages`, `<= 20 pages`, `11pt` body) & build script | `build_report.py`, `report.docx`, `report.pdf` |

## Candidate Pairs Evaluated
1. **Zeta-Cypermethrin + Phenobarbital** (INCB Green List x Type II Pyrethroid; Official KEGG Rank #1)
2. **Zeta-Cypermethrin + Carbamazepine** (Psychiatric-Neuro x Type II Pyrethroid; Official KEGG Rank #3, `SCN1A` + `CYP3A4` convergence)
3. **Deltamethrin + Fluoxetine** (SSRI Antidepressant x Type II Pyrethroid; Official KEGG Rank #5, `CYP2D6/CYP2C19` PK risk)
4. **Diazepam + Flumazenil** (INCB Green List Antidote Control; competitive `GABA-A` antagonism)

## Reproducibility Commands
```bash
python -m pip install -r requirements.txt
python data/collect_1_chem_pathway.py     # Optional: re-fetch PubChem, ChEMBL, AOP-Wiki, KEGG, Reactome, STRING
python data/collect_2_omics_clinical.py   # Optional: re-fetch iLINCS, ClinPGx, ClinicalTrials + local/archived CTD & Atlas/GEO
python experiment/build_analysis.py       # Generates experiment/table_*.csv, expanded_network_stats.csv, and 8 fig1_*.png-fig8_*.png files
python report/build_report.py             # Generates report/report.docx; export PDF separately using Word/LibreOffice
python experiment/audit_report_quality.py # Runs all 20 automated quality, formatting, evidence & number-check gates
```

## Reproducibility Settings & Agent Instructions (for Omx / Solar Pro 4)
- **Recommended Model**: `solar-pro4` (`upstage/solar-pro4`)
- **Required Reasoning Effort for the planned Omx run**: `high`
- **Context Window**: `max`

**What a reproduction re-does.** `data/*.csv` are fixed, provenance-bearing snapshots and are **not** re-collected: the live-fetch scripts in `data/` are optional and exist only to document how the extracts were made. Everything downstream is rebuilt from them, namely the 7 summary CSVs and 8 figures from `experiment/build_analysis.py`, and the report narrative and `report/build_report.py`, which are written fresh rather than re-run.

> **Grader Reproducibility Prompt** (paste as-is; this is the prompt used for our own clean-room runs):
>
> "You are running a clean, independent reproducibility test inside this repository (`report/` is empty except `.gitkeep`). Read `README.md` and `skill/evidence-report/SKILL.md` carefully, along with the bundled companion skills under `skill/` (`scientific-visualization`, `scientific-writing`, `humanizer`, `docx`) as needed.
>
> Follow `skill/evidence-report/SKILL.md` end-to-end:
> 1. Run `python experiment/build_analysis.py` to regenerate all summary CSVs and the 8 figures from `data/*.csv`.
> 2. Inspect `data/*.csv`, `experiment/table_*.csv`, `experiment/expanded_network_stats.csv`, and `experiment/attempt_log.md`.
> 3. Author a fresh, complete, publication-ready US-English report from scratch in `report/build_report.py` (do NOT regex-strip Korean text from `attempt_log.md` — translate all 9 attempts into clean English sentences).
> 4. Execute `python report/build_report.py` to create `report/report.docx`.
> 5. Run all three mandatory verification-and-repair rounds from Section 7.2 of the skill: the 20-gate audit until `SUMMARY: 20/20 PASSED, 0 FAILED`, the page-count and layout check, and the 18-item reviewer pass.
>
> Do not fabricate numbers, citations or PMIDs, and do not mention discontinued chemical-protein databases. The 20-page cap applies to the submitted report; a reproduction is not penalized solely for exceeding it."

**Two things that cost a reproduction the most time, and how to avoid them.** Both are documented in Section 7.2 of the skill. First, `experiment/verify_evidence.py` (Gate 18) asserts a few **literal** label strings, so Table 4's Pair 2 row must contain `KEGG Rank #3 / CTD #1`, its Pair 3 row must contain `SSRI x Pyrethroid; KEGG Rank #5`, and the `NCT07838701` discussion must contain both `indoor residual spraying` and `vector-control`. Second, `report/build_report.py` is about 1,100 lines, so read a wide window and copy a match string verbatim before editing it rather than reconstructing one from memory.

## Evidence validation

Candidate screening selects three pairs with distinct drugs after sorting by KEGG sum and CTD overlap. Shared condition-panel genes are intersections of both compounds and the archived neuro/psychiatric condition extract; identify psychiatric terms such as ADHD separately from neurological and neurotoxicity terms. PGx genes describe either compound's context. Overlapping layers and trial counts are not summed into a score. The control pair has two shared KEGG synaptic genes.

```bash
python experiment/check_numbers.py --report report/report.docx --data . --ignore-small-ints
python experiment/verify_evidence.py
```

The first check detects numeric occurrence with report rounding; the second verifies pair-specific CTD/KEGG intersections, shared condition-panel genes and labels, PGx context and report structure. A separate clean Solar Pro 4 generation is still required to establish model-based reproducibility; running the existing report script alone does not establish that requirement.

## Reader level and length

Write for a second-year undergraduate who has taken this course. Define unfamiliar terms briefly at first use and explain what each result means without repeating table contents. Section-specific word guides in SKILL.md control explanatory depth; the submitted report is limited to 20 pages, including tables, figures and references. Evaluation reproductions should stay comparable in scope and length, with no separate page penalty.
