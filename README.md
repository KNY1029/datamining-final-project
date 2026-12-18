# Multi-Database Mixture Neurotoxicity & Psychiatric-PGx Interaction Analysis

Reproducible final project repository for Data Mining (2026-2). This project integrates 10+ public biomedical and toxicological databases to evaluate shared-node convergence, mechanistic interaction hypotheses, psychiatric disease links, and inter-individual pharmacogenomic variability across 4 candidate insecticide–drug/antidote pairs.

## Repository Structure

| Folder | Role | Key Files |
|---|---|---|
| `data/` | Standardized DB extracts (CSV with `db_name`, `record_id`, `source_url`, `retrieved`, `species`, `evidence_status`) & collection scripts | `collect_1_chem_pathway.py`, `collect_2_omics_clinical.py`, 13 curated CSVs |
| `experiment/` | Cross-DB network integration, shared-node metrics, `matplotlib` figures, and audit log | `build_analysis.py`, `7 table_*.csv files`, `6 fig*.png files`, `attempt_log.md` |
| `skill/` | Instructions and audit gates for `Solar Pro 4` / coding agents | `skill/evidence-report/SKILL.md` |
| `report/` | Reproducible English final report (`<= 20 pages`) & build script | `build_report.py`, `report.docx`, `report.pdf` |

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
python experiment/build_analysis.py       # Generates experiment/table_*.csv and 6 fig*.png files
python report/build_report.py             # Generates report/report.docx; export PDF separately using Word/LibreOffice
```

## Reproducibility Settings & Agent Instructions (for Omx / Solar Pro 4)
- **Recommended Model**: `solar-pro4` (`upstage/solar-pro4`)
- **Recommended Reasoning Effort**: `medium` (compatible with `high`/`max`)
- **Context Window**: `max`

> **Grader Reproducibility Prompt**:
> "Read `README.md` and `skill/evidence-report/SKILL.md` in this repository. Verify `data/` and `experiment/` (run `python experiment/build_analysis.py` if needed), and generate a concise English final report (`report/report.docx`, <= 20 pages) strictly following `SKILL.md`. Do not fabricate numbers or mention discontinued chemical-protein databases."

## Evidence validation

Candidate screening selects three pairs with distinct drugs after sorting by KEGG sum and CTD overlap. Psychiatric shared genes are intersections of both compounds and the disease extract; PGx genes describe either compound's context. Overlapping layers and trial counts are not summed into a score. The control pair has two shared KEGG synaptic genes.

```bash
python experiment/check_numbers.py --report report/report.docx --data . --ignore-small-ints
python experiment/verify_evidence.py
```

The first check detects numeric occurrence with report rounding; the second verifies pair-specific CTD/KEGG intersections, psychiatric shared genes, PGx context and report structure. A separate clean Solar Pro 4 generation is still required to establish model-based reproducibility; running the existing report script alone does not establish that requirement.

## Reader level and length

Write for a second-year undergraduate who has taken this course. Define unfamiliar terms briefly at first use and explain what each result means without repeating table contents. Section-specific word guides in SKILL.md control explanatory depth; the only overall page limit is 20 pages, including tables, figures and references.
