# Data Mining Final Project (`KNY1029/datamining-final-project`)

Multi-tiered public database integration for xenobiotic interaction toxicology, synergistic neurotoxicity, and antidote reversal pharmacology.

## Repository Structure

- `data/`: Lightweight, curated evidence tables extracted from public databases (PubChem, CTD, NCBI GEO, INCB, AOP-Wiki, iLINCS/GeneMANIA, STRING v12.5, KEGG, Reactome Release 98, TCGA/cBioPortal, ClinPGx, ClinicalTrials.gov). Large raw database dumps (`w8_geo_lab/`, `E-MTAB-513.tsv`, etc.) are intentionally excluded via `.gitignore` and kept locally.
- `experiment/`: Reproducible Python analysis scripts, summary metrics, and publication-grade `matplotlib` figures (`fig4`–`fig12`).
- `skill/`: Agent reproducibility skill (`SKILL.md`), authoritative data manifest (`data_manifest.json`), and orchestration scripts for Solar Pro 4 report generation.
- `report/`: English and Korean report drafts (`drafts/`, `drafts_ko/`), Word DOCX compilers (`compile_master_report.py`, `translate_and_compile_ko.py`), and compiled final reports.

## Continuing Work on Another Computer

```bash
git clone https://github.com/KNY1029/datamining-final-project.git
cd datamining-final-project
python -m pip install pandas numpy matplotlib networkx python-docx python-dotenv requests
```

> **Note**: Large raw archives (e.g., `GSE208338_series_matrix.txt.gz`, `E-MTAB-513.tsv`) and private `.env` files are excluded from Git tracking. All downstream curated CSV/JSON tables needed to reproduce figures, skills, and reports are already tracked in `data/`.
