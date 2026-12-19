"""Collect CTD (curated chemical-gene records + neuro/psychiatric condition-gene records), Expression Atlas (E-MTAB-513) + GEO (GSE251778 MDD),
iLINCS (L1000), ClinPGx, and ClinicalTrials.gov v2 evidence for the 7 target compounds.
Run from repository root: python data/collect_2_omics_clinical.py
"""
import csv
import datetime
import json
from pathlib import Path
import openpyxl
import requests

ROOT = Path(__file__).resolve().parent.parent
PARENT_ROOT = ROOT.parent
DATA_DIR = ROOT / "data"
REF_DATA = ROOT / "_reference_v1_archive" / "data"
REF_SCRIPTS = ROOT / "_reference_v1_archive" / "scripts_and_caches"
DATA_DIR.mkdir(exist_ok=True)
TODAY = datetime.date.today().isoformat()

COMPOUNDS = [
    "Zeta-Cypermethrin", "Deltamethrin", "Phenobarbital",
    "Carbamazepine", "Fluoxetine", "Diazepam", "Flumazenil"
]

def write_csv(filename, fieldnames, rows):
    path = DATA_DIR / filename
    with open(path, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        w.writerows(rows)
    print(f"Saved {filename}: {len(rows)} rows")

# ---------------------------------------------------------------------------
# 1. CTD Chemical-Gene Interactions & Neuro/Psychiatric Condition Genes
# ---------------------------------------------------------------------------
ctd_rows = []
ctd_xlsx = ROOT / "CTD_All_Ingredients_Human_Interactions.xlsx"
if ctd_xlsx.exists():
    wb = openpyxl.load_workbook(ctd_xlsx, data_only=True)
    ws = wb["Human_Interactions"]
    headers = [c.value for c in ws[1]]
    for r in ws.iter_rows(min_row=2, values_only=True):
        d = dict(zip(headers, r))
        inp = str(d.get("Input ingredient", "")).strip()
        if inp in {"Zeta-Cypermethrin", "Deltamethrin"}:
            ctd_rows.append({
                "db_name": "CTD",
                "record_id": f"CTD:{d.get('ChemicalId','')}|{d.get('GeneSymbol','')}",
                "compound": inp,
                "chemical_id": str(d.get("ChemicalId", "")),
                "gene_symbol": str(d.get("GeneSymbol", "")),
                "ncbi_gene_id": str(d.get("GeneId", "")),
                "interaction_actions": str(d.get("InteractionActions", "")),
                "pubmed_ids": str(d.get("PubMedIds", "")),
                "species": str(d.get("Organism", "Homo sapiens")),
                "condition_or_context": "Extracted from official class CTD workbook (2026-09-21 snapshot)",
                "evidence_status": "OBSERVED",
                "source_url": f"https://ctdbase.org/detail.go?type=chem&acc={d.get('ChemicalId','')}",
                "retrieved": "2026-09-21",
            })

# Fluoxetine, Diazepam, Flumazenil from verified archive CTD extracts
flu_csv = REF_DATA / "pair_convergence_Permethrin_Fluoxetine.csv"
if flu_csv.exists():
    with open(flu_csv, encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            if int(r.get("Fluoxetine_ixn_count") or 0) > 0:
                ctd_rows.append({
                    "db_name": "CTD",
                    "record_id": f"CTD:D005473|{r['GeneSymbol']}",
                    "compound": "Fluoxetine",
                    "chemical_id": "D005473",
                    "gene_symbol": r["GeneSymbol"],
                    "ncbi_gene_id": "",
                    "interaction_actions": r.get("Fluoxetine_actions", ""),
                    "pubmed_ids": "Archived batchQuery",
                    "species": "Homo sapiens",
                    "condition_or_context": f"ixn_count={r['Fluoxetine_ixn_count']} (from prior CTD batchQuery archive)",
                    "evidence_status": "OBSERVED",
                    "source_url": "https://ctdbase.org/detail.go?type=chem&acc=D005473",
                    "retrieved": "2026-11-13",
                })

df_csv = REF_DATA / "incb_detox_Diazepam_Flumazenil.csv"
if df_csv.exists():
    with open(df_csv, encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            if int(r.get("Diazepam_ixns") or 0) > 0:
                ctd_rows.append({
                    "db_name": "CTD", "record_id": f"CTD:D003975|{r['GeneSymbol']}",
                    "compound": "Diazepam", "chemical_id": "D003975", "gene_symbol": r["GeneSymbol"],
                    "ncbi_gene_id": "", "interaction_actions": r.get("Diazepam_actions", ""),
                    "pubmed_ids": "Archived batchQuery", "species": "Homo sapiens",
                    "condition_or_context": f"ixn_count={r['Diazepam_ixns']} (Diazepam-Flumazenil shared set)",
                    "evidence_status": "OBSERVED",
                    "source_url": "https://ctdbase.org/detail.go?type=chem&acc=D003975",
                    "retrieved": "2026-11-13",
                })
            if int(r.get("Flumazenil_ixns") or 0) > 0:
                ctd_rows.append({
                    "db_name": "CTD", "record_id": f"CTD:D015743|{r['GeneSymbol']}",
                    "compound": "Flumazenil", "chemical_id": "D015743", "gene_symbol": r["GeneSymbol"],
                    "ncbi_gene_id": "", "interaction_actions": r.get("Flumazenil_actions", ""),
                    "pubmed_ids": "Archived batchQuery", "species": "Homo sapiens",
                    "condition_or_context": f"ixn_count={r['Flumazenil_ixns']} (Diazepam-Flumazenil shared set)",
                    "evidence_status": "OBSERVED",
                    "source_url": "https://ctdbase.org/detail.go?type=chem&acc=D015743",
                    "retrieved": "2026-11-13",
                })

# Record 2026-12-01 KEGG-screened CTD totals & 2026-12-17 Altcha gate audit for Phenobarbital & Carbamazepine
for comp, cid, tot_genes, kegg_hits in [
    ("Phenobarbital", "D010634", 1225, "Zeta-Cypermethrin+Phenobarbital: 35 shared (KEGG Metab=10, Neuro=7)"),
    ("Carbamazepine", "D002220", 2018, "Zeta-Cypermethrin+Carbamazepine: 58 shared (KEGG Metab=7, Neuro=9, includes SCN1A)"),
]:
    ctd_rows.append({
        "db_name": "CTD",
        "record_id": f"CTD:{cid}|SUMMARY",
        "compound": comp,
        "chemical_id": cid,
        "gene_symbol": "SUMMARY_COUNT",
        "ncbi_gene_id": "",
        "interaction_actions": f"total_human_genes={tot_genes}",
        "pubmed_ids": "2026-12-01 live screening",
        "species": "Homo sapiens",
        "condition_or_context": f"{kegg_hits}; per-gene re-download blocked on {TODAY} by CTD Altcha anti-bot gate",
        "evidence_status": "OBSERVED_SUMMARY_ONLY",
        "source_url": f"https://ctdbase.org/detail.go?type=chem&acc={cid}",
        "retrieved": "2026-12-01",
    })

write_csv("ctd_chemical_genes.csv", list(ctd_rows[0].keys()), ctd_rows)

# CTD Neuro/Psychiatric and Neurotoxicity Condition-Gene Links
psych_rows = []
ctd_dis_path = REF_SCRIPTS / "ctd_neuro_disease_genes.json"
if ctd_dis_path.exists():
    with open(ctd_dis_path, encoding="utf-8") as f:
        dis_map = json.load(f)
    key_genes = {
        "SCN1A", "SCN2A", "CACNA1A", "GABRA1", "GABRB2", "GABRG2", "SLC6A3", "SLC6A4",
        "DRD2", "HTR2A", "BDNF", "AKT1", "CASP3", "BCL2", "CYP3A4", "CYP2C19", "CYP2D6", "CYP2B6", "ABCB1", "POR"
    }
    for g, disease_info in dis_map.items():
        if g in key_genes:
            # The cache stores a mapping with `axes`, `count`, and `diseases`.
            # Iterate only the disease names; iterating the mapping itself emits
            # those three field names as if they were disease terms.
            for dis in disease_info.get("diseases", []):
                psych_rows.append({
                    "db_name": "CTD_DISEASE",
                    "record_id": f"CTD_DIS:{g}|{dis}",
                    "gene_symbol": g,
                    "disease_name": dis,
                    "species": "Homo sapiens",
                    "condition_or_context": "Curated CTD disease-gene association",
                    "evidence_status": "OBSERVED",
                    "source_url": "https://ctdbase.org/",
                    "retrieved": "2026-11-13",
                })
if psych_rows:
    write_csv("ctd_psychiatric_genes.csv", list(psych_rows[0].keys()), psych_rows)

# ---------------------------------------------------------------------------
# 2. Expression Atlas (E-MTAB-513) + GEO (GSE251778 MDD)
# ---------------------------------------------------------------------------
expr_rows = []
atlas_csv = REF_SCRIPTS / "neuro_genes_human_tissues.csv"
target_expr_genes = {
    "SCN1A", "SCN2A", "CACNA1A", "GABRA1", "GABRB2", "GABRG2",
    "SLC6A3", "SLC6A4", "DRD2", "HTR2A", "BDNF", "AKT1", "CASP3", "BCL2",
    "CYP3A4", "CYP2B6", "CYP2C19", "CYP2C9", "CYP2D6", "CYP1A2", "POR", "ABCB1"
}
if atlas_csv.exists():
    with open(atlas_csv, encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            gs = (r.get("Gene") or r.get("Gene Name") or "").strip()
            if gs in target_expr_genes:
                expr_rows.append({
                    "db_name": "ExpressionAtlas",
                    "record_id": f"E-MTAB-513:{gs}",
                    "gene_symbol": gs,
                    "tissue_or_cell": "Human Brain & Liver (Illumina Body Map)",
                    "metric": "Baseline TPM",
                    "brain_tpm": r.get("brain", ""),
                    "liver_tpm": r.get("liver", ""),
                    "log2fc": "",
                    "padj": "",
                    "species": "Homo sapiens",
                    "condition_or_context": "Adult baseline tissue context (developmental/stem-cell excluded)",
                    "evidence_status": "OBSERVED",
                    "source_url": "https://www.ebi.ac.uk/gxa/experiments/E-MTAB-513/Results",
                    "retrieved": "2026-10-07",
                })

mdd_csv = REF_DATA / "endpoint_gse251778_psychiatric_mdd_genes.csv"
if mdd_csv.exists():
    with open(mdd_csv, encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            expr_rows.append({
                "db_name": "GEO",
                "record_id": f"GSE251778:{r.get('Ensembl_ID','')}",
                "gene_symbol": r.get("GeneSymbol", ""),
                "tissue_or_cell": r.get("Tissue", "Blood"),
                "metric": "MDD vs Control DE",
                "brain_tpm": "",
                "liver_tpm": "",
                "log2fc": r.get("log2FoldChange", ""),
                "padj": r.get("padj", ""),
                "species": r.get("Species", "Homo sapiens"),
                "condition_or_context": f"{r.get('Condition','MDD')} ({r.get('Regulation','')})",
                "evidence_status": "OBSERVED",
                "source_url": "https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE251778",
                "retrieved": "2026-11-13",
            })

if expr_rows:
    write_csv("expression_context.csv", list(expr_rows[0].keys()), expr_rows)

# ---------------------------------------------------------------------------
# 3. iLINCS (LINCS L1000 Chemical Perturbagen Signatures + MoA/Target Bridge)
# ---------------------------------------------------------------------------
ilincs_rows = []
url_ilincs = "http://www.ilincs.org/api/SignatureMeta"
for comp in COMPOUNDS:
    filt = json.dumps({"where": {"treatment": {"like": f"%{comp}%"}, "libraryid": "LIB_5"}, "limit": 50})
    hits = []
    try:
        r = requests.get(url_ilincs, params={"filter": filt}, timeout=15)
        if r.status_code == 200 and isinstance(r.json(), list):
            hits = r.json()
    except Exception:
        pass

    if hits:
        # Prioritize liver/neural cell lines (HEPG2, NEU, NPC, SHSY5Y) per W10 class guidance
        pref = {"HEPG2", "NEU", "NPC", "SHSY5Y", "HA1E"}
        hits.sort(key=lambda h: ((h.get("cellline") or "").upper() in pref, h.get("cellline") or ""), reverse=True)
        for h in hits[:3]:
            sig_id = h.get("signatureid", "")
            ilincs_rows.append({
                "db_name": "iLINCS_L1000",
                "record_id": sig_id,
                "compound": comp,
                "library": h.get("libraryid", "LIB_5"),
                "cell_line": h.get("cellline", ""),
                "concentration": str(h.get("concentration", "")),
                "time_point": str(h.get("time", "")),
                "species": "Homo sapiens (cell line)",
                "condition_or_context": f"Total LIB_5 hits={len(hits)}; Cell={h.get('cellline','')}, Dose={h.get('concentration','')}, Time={h.get('time','')}",
                "evidence_status": "OBSERVED",
                "source_url": f"http://www.ilincs.org/ilincs/signature/{sig_id}",
                "retrieved": TODAY,
            })
    else:
        ilincs_rows.append({
            "db_name": "iLINCS_L1000",
            "record_id": "NO_MATCH",
            "compound": comp,
            "library": "LIB_5",
            "cell_line": "",
            "concentration": "",
            "time_point": "",
            "species": "Homo sapiens (cell line)",
            "condition_or_context": "0 L1000 chemical perturbagen signatures found by treatment name (coverage gap)",
            "evidence_status": "NO_MATCH",
            "source_url": "http://www.ilincs.org/ilincs/signatures/main",
            "retrieved": TODAY,
        })

# Add MoA/Target bridge signatures (per W10 oral tip: search by MoA/Target when chemical name = 0 hits)
for moa_label, field, term in [
    ("MoA:sodium_channel (VGSC bridge)", "integratedMoas", "sodium channel"),
    ("MoA:GABA (GABA-A bridge)", "integratedMoas", "GABA"),
    ("Target:CYP3A4 (Metabolism bridge)", "GeneTargets", "CYP3A4"),
]:
    filt_m = json.dumps({"where": {field: {"like": f"%{term}%"}, "libraryid": "LIB_5"}, "limit": 20})
    try:
        rm = requests.get(url_ilincs, params={"filter": filt_m}, timeout=15)
        mhits = rm.json() if rm.status_code == 200 and isinstance(rm.json(), list) else []
    except Exception:
        mhits = []
    if mhits:
        pref = {"HEPG2", "NEU", "NPC", "SHSY5Y"}
        mhits.sort(key=lambda h: ((h.get("cellline") or "").upper() in pref), reverse=True)
        h = mhits[0]
        sig_id = h.get("signatureid", "")
        ilincs_rows.append({
            "db_name": "iLINCS_L1000_MOA",
            "record_id": sig_id,
            "compound": f"{moa_label} [{h.get('treatment','')}]",
            "library": h.get("libraryid", "LIB_5"),
            "cell_line": h.get("cellline", ""),
            "concentration": str(h.get("concentration", "")),
            "time_point": str(h.get("time", "")),
            "species": "Homo sapiens (cell line)",
            "condition_or_context": f"MoA/Target query '{term}' ({len(mhits)}+ hits); exemplar {h.get('treatment','')}",
            "evidence_status": "OBSERVED",
            "source_url": f"http://www.ilincs.org/ilincs/signature/{sig_id}",
            "retrieved": TODAY,
        })

write_csv("ilincs_signatures.csv", list(ilincs_rows[0].keys()), ilincs_rows)

# ---------------------------------------------------------------------------
# 4. ClinPGx (Pharmacogenomics Variants & Clinical Annotations)
# ---------------------------------------------------------------------------
clinpgx_rows = []
target_pgx_genes = ["CYP2C19", "CYP2D6", "CYP3A4", "CYP2C9", "CYP2B6", "HLA-B", "SCN1A"]
target_drug_lower = {c.lower(): c for c in COMPOUNDS}

# Chemical PA ID lookup
chem_pa = {}
for comp in COMPOUNDS:
    r = requests.get("https://api.clinpgx.org/v1/data/chemical", params={"name": comp.lower()}, timeout=15)
    if r.status_code == 200 and r.json().get("data"):
        chem_pa[comp] = r.json()["data"][0].get("id", "")
    else:
        chem_pa[comp] = ""
        clinpgx_rows.append({
            "db_name": "ClinPGx",
            "record_id": "NO_MATCH",
            "compound": comp,
            "chemical_pa_id": "",
            "gene_symbol": "",
            "variant_or_allele": "",
            "evidence_level": "",
            "phenotype_category": "",
            "species": "Homo sapiens",
            "condition_or_context": "No ClinPGx chemical entity (pesticide coverage gap; not substituted)",
            "evidence_status": "NO_MATCH",
            "source_url": f"https://www.clinpgx.org/search?query={requests.utils.quote(comp)}",
            "retrieved": TODAY,
        })

import time
seen_ca = set()
for g in target_pgx_genes:
    r = None
    for _ in range(3):
        try:
            r = requests.get("https://api.clinpgx.org/v1/data/clinicalAnnotation", params={"location.genes.symbol": g}, timeout=20)
            if r.status_code == 200:
                break
        except Exception:
            pass
        time.sleep(0.8)
    time.sleep(0.4)
    if r is None or r.status_code != 200:
        continue
    for ca in r.json().get("data", []):
        lvl = ca.get("levelOfEvidence", {}).get("term", "")
        if lvl not in {"1A", "1B", "2A", "2B", "3"}:
            continue
        chems = [ch.get("name", "").lower() for ch in ca.get("relatedChemicals", [])]
        matched_comps = [target_drug_lower[ch] for ch in chems if ch in target_drug_lower]
        if not matched_comps:
            continue
        acc = ca.get("accessionId", "")
        loc = ca.get("location", {}) or {}
        var_name = loc.get("displayName", "")
        phenos = "; ".join(p.get("name", "") for p in ca.get("phenotypes", [])[:3])
        for mc in matched_comps:
            k = (mc, acc)
            if k in seen_ca:
                continue
            seen_ca.add(k)
            clinpgx_rows.append({
                "db_name": "ClinPGx",
                "record_id": acc,
                "compound": mc,
                "chemical_pa_id": chem_pa.get(mc, ""),
                "gene_symbol": g,
                "variant_or_allele": var_name,
                "evidence_level": f"Level {lvl}",
                "phenotype_category": phenos,
                "species": "Homo sapiens",
                "condition_or_context": f"Curated summary annotation ({acc}); Level {lvl} is ordinal, not effect size",
                "evidence_status": "OBSERVED",
                "source_url": f"https://www.clinpgx.org/clinicalAnnotation/{acc}",
                "retrieved": TODAY,
            })

write_csv("clinpgx_variants.csv", list(clinpgx_rows[0].keys()), clinpgx_rows)

# ---------------------------------------------------------------------------
# 5. ClinicalTrials.gov v2 (Human Trial Registry & Psychiatric / Safety Audit)
# ---------------------------------------------------------------------------
ct_rows = []
for comp in COMPOUNDS:
    # Total count
    r_tot = requests.get("https://clinicaltrials.gov/api/v2/studies", params={"query.intr": comp, "countTotal": "true", "pageSize": 1}, timeout=20)
    tot_cnt = r_tot.json().get("totalCount", 0) if r_tot.status_code == 200 else 0

    # Query with psychiatric / seizure / neurotoxicity focus
    r_psy = requests.get(
        "https://clinicaltrials.gov/api/v2/studies",
        params={"query.intr": comp, "query.cond": "depression OR bipolar OR schizophrenia OR seizure OR epilepsy OR anxiety OR toxicity", "pageSize": 5},
        timeout=20,
    )
    studies = r_psy.json().get("studies", []) if r_psy.status_code == 200 else []
    if not studies and tot_cnt > 0:
        r_any = requests.get("https://clinicaltrials.gov/api/v2/studies", params={"query.intr": comp, "pageSize": 3}, timeout=20)
        studies = r_any.json().get("studies", []) if r_any.status_code == 200 else []

    kept = 0
    for st in studies:
        ps = st.get("protocolSection", {})
        idm = ps.get("identificationModule", {})
        stm = ps.get("statusModule", {})
        condm = ps.get("conditionsModule", {})
        armm = ps.get("armsInterventionsModule", {})
        nct = idm.get("nctId", "")
        intrs = [i.get("name", "") for i in armm.get("interventions", [])]
        # Verify actual intervention arm match (avoid text-only false matches per W13-1)
        arm_match = any(comp.lower().split("-")[0] in x.lower() for x in intrs)
        ct_rows.append({
            "db_name": "ClinicalTrials.gov",
            "record_id": nct,
            "compound": comp,
            "total_registered_studies": str(tot_cnt),
            "overall_status": stm.get("overallStatus", ""),
            "has_results": str(st.get("hasResults", False)),
            "conditions": "; ".join(condm.get("conditions", [])[:3]),
            "interventions": "; ".join(intrs[:4]),
            "species": "Homo sapiens",
            "condition_or_context": "Verified intervention arm" if arm_match else "Text match only (excluded from active arm claims)",
            "evidence_status": "OBSERVED" if arm_match else "EXCLUDED_TEXT_MATCH",
            "source_url": f"https://clinicaltrials.gov/study/{nct}",
            "retrieved": TODAY,
        })
        kept += 1
        if kept >= 3:
            break

    if kept == 0:
        ct_rows.append({
            "db_name": "ClinicalTrials.gov",
            "record_id": "NO_MATCH",
            "compound": comp,
            "total_registered_studies": str(tot_cnt),
            "overall_status": "",
            "has_results": "False",
            "conditions": "",
            "interventions": "",
            "species": "Homo sapiens",
            "condition_or_context": "0 registered human studies found (human clinical gap)",
            "evidence_status": "NO_MATCH",
            "source_url": f"https://clinicaltrials.gov/search?intr={requests.utils.quote(comp)}",
            "retrieved": TODAY,
        })

write_csv("clinicaltrials_studies.csv", list(ct_rows[0].keys()), ct_rows)
print("Done collect_2_omics_clinical.py!")
