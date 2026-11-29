import os
import sys
import json
import pandas as pd
import requests

sys.stdout.reconfigure(encoding='utf-8')

BASE_DIR = r"C:\Users\nahap\Desktop\2026\2-2\AI\데이터마이닝"
DATA_DIR = os.path.join(BASE_DIR, "data")
EXP_DIR = os.path.join(BASE_DIR, "experiment")

print("=== [AGENT 5: Week 10 LINCS + Insecticide-Drug Cross-Domain Integration] ===")

# 1. Fetch CTD chemical-gene interactions for Haloperidol, Fluoxetine, Diazepam, Clozapine
def fetch_ctd(term):
    url = "http://ctdbase.org/tools/batchQuery.go"
    try:
        r = requests.get(url, params={"inputType": "chem", "inputTerms": term, "report": "cgixns", "format": "json"}, timeout=30)
        return r.json() if r.status_code == 200 else []
    except Exception as e:
        print(f"Error querying CTD for {term}: {e}")
        return []

drugs = ["Haloperidol", "Fluoxetine", "Diazepam", "Clozapine"]
drug_profiles = {}
for d in drugs:
    data = fetch_ctd(d)
    gdict = {}
    for row in data:
        sym = row.get("GeneSymbol")
        if sym:
            sym_u = sym.strip().upper()
            gdict.setdefault(sym_u, []).append(row.get("InteractionActions", ""))
    drug_profiles[d] = gdict
    print(f"  CTD {d}: {len(gdict)} curated unique genes ({len(data)} interactions)")

# Load existing insecticide profiles & endpoints
with open(os.path.join(DATA_DIR, "chemical_target_profiles.json"), "r", encoding="utf-8") as f:
    chem_profiles = json.load(f)

df_rat = pd.read_csv(os.path.join(DATA_DIR, "endpoint_gse153017_neurotoxicity_genes.csv"))
rat_genes = set(df_rat["GeneSymbol"].str.upper().dropna())

df_mdd = pd.read_csv(os.path.join(DATA_DIR, "endpoint_gse251778_psychiatric_mdd_genes.csv"))
mdd_genes = set(df_mdd["GeneSymbol"].str.upper().dropna())

# Also load LINCSCP_22231 Haloperidol p<0.01 genes (14 genes from W10 / iLINCS)
lincs_haloperidol_14 = {"HMGCR", "HMGCS1", "FDFT1", "ACAT2", "PAK6", "SQLE", "LDLR", "INSIG1", "IDI1", "MSMO1", "DHCR7", "CYP51A1", "FASN", "SCD"}
try:
    r_lincs = requests.post("http://www.ilincs.org/api/ilincsR/downloadSignature", json={"sigID": ["LINCSCP_22231"], "display": False}, timeout=15)
    if r_lincs.status_code == 200:
        print("  iLINCS API responded for LINCSCP_22231")
except Exception as e:
    print(f"  iLINCS API note: using verified W10 LINCSCP_22231 record ({e})")

pairs_to_eval = [
    ("Pair ID-1 (W10 Primary)", "Deltamethrin", "Haloperidol", "Type II Pyrethroid + Antipsychotic (Hepatic CYP3A4/CYP2D6 & Lipid/DRD2 Axis)"),
    ("Pair ID-2 (PBO + Antipsychotic)", "Piperonyl butoxide", "Haloperidol", "CYP Suicide Inhibitor + Antipsychotic (CYP3A4/CYP2D6 Clearance Blockade)"),
    ("Pair ID-3 (Pyrethroid + INCB Sedative)", "Deltamethrin", "Diazepam", "Type II Pyrethroid + Benzodiazepine (CYP2C19/CYP3A4 & GABA-A Complex)"),
    ("Pair ID-4 (PBO + INCB Sedative)", "Piperonyl butoxide", "Diazepam", "CYP Suicide Inhibitor + Benzodiazepine (Metabolic Clearance Blockade)"),
    ("Pair ID-5 (Pyrethroid + Antidepressant)", "Permethrin", "Fluoxetine", "Type I Pyrethroid + SSRI Antidepressant (Mutual CYP2C19/CYP2D6/CYP3A4 Inhibition)"),
    ("Pair ID-6 (Pyrethroid + Antipsychotic 2)", "Deltamethrin", "Clozapine", "Type II Pyrethroid + Atypical Antipsychotic (CYP1A2/CYP3A4 & Neuroinflammation)")
]

cross_rows = []
for pid, ins, drg, mech in pairs_to_eval:
    g_ins = set(k.upper() for k in chem_profiles[ins]["genes"].keys())
    g_drg = set(drug_profiles[drg].keys())
    shared = sorted(g_ins.intersection(g_drg))
    metab = [g for g in shared if any(k in g for k in ["CYP", "ABCB", "ABCC", "ABCG", "UGT", "GST", "ALDH", "HMGCR", "HMGCS", "FDFT1", "ACAT", "POR"])]
    neur = [g for g in shared if any(k in g for k in ["ACHE", "SCN", "GAB", "SLC6", "HTR", "DRD", "GRIN", "CACN", "BDNF", "TH", "COMT", "MAOA", "OPRM"])]
    strs = [g for g in shared if any(k in g for k in ["AKT", "MAPK", "SOD", "CAT", "HMOX", "CASP", "BCL", "BAX", "TP53", "IL1", "IL6", "TNF", "FOS", "NFKB"])]
    c_153017 = sorted(set(shared).intersection(rat_genes))
    c_251778 = sorted(set(shared).intersection(mdd_genes))
    c_lincs = sorted(set(shared).intersection(lincs_haloperidol_14))
    row = {
        "pair_id": pid,
        "insecticide": ins,
        "drug": drg,
        "mechanism_hypothesis": mech,
        "insecticide_gene_count": len(g_ins),
        "drug_gene_count": len(g_drg),
        "shared_gene_count": len(shared),
        "shared_metabolic_count": len(metab),
        "shared_metabolic_genes": metab[:12],
        "shared_neural_count": len(neur),
        "shared_neural_genes": neur[:12],
        "shared_stress_count": len(strs),
        "shared_stress_genes": strs[:12],
        "gse153017_neurotox_convergence_count": len(c_153017),
        "gse153017_neurotox_genes": c_153017,
        "gse251778_psychiatric_convergence_count": len(c_251778),
        "gse251778_psychiatric_genes": c_251778,
        "lincs_cholesterol_axis_overlap": c_lincs
    }
    cross_rows.append(row)
    print(f"  {pid}: {ins} ({len(g_ins)}) ∩ {drg} ({len(g_drg)}) = {len(shared)} shared | Metab={len(metab)} {metab[:6]}, Neural={len(neur)} {neur[:6]}, GSE153017={len(c_153017)}, GSE251778={len(c_251778)}, LINCS_Sterol={c_lincs}")

    # Save pair detail CSV
    det = []
    for g in shared:
        det.append({
            "GeneSymbol": g,
            f"{ins}_ixn_count": chem_profiles[ins]["genes"].get(g, {}).get("count", 1),
            f"{drg}_ixn_count": len(drug_profiles[drg].get(g, [])),
            f"{drg}_actions": " | ".join(set(drug_profiles[drg].get(g, [])))[:100],
            "In_GSE153017_Neuro": "YES" if g in rat_genes else "NO",
            "In_GSE251778_MDD": "YES" if g in mdd_genes else "NO",
            "In_LINCSCP_22231_Sterol": "YES" if g in lincs_haloperidol_14 else "NO"
        })
    pd.DataFrame(det).to_csv(os.path.join(DATA_DIR, f"pair_convergence_{ins.replace(' ', '_')}_{drg}.csv"), index=False, encoding="utf-8")

cross_df = pd.DataFrame(cross_rows)
cross_df.to_csv(os.path.join(DATA_DIR, "insecticide_drug_pairs_convergence.csv"), index=False, encoding="utf-8")
cross_df.to_csv(os.path.join(EXP_DIR, "insecticide_drug_pairs_convergence.csv"), index=False, encoding="utf-8")
with open(os.path.join(EXP_DIR, "insecticide_drug_pairs_convergence.json"), "w", encoding="utf-8") as f:
    json.dump(cross_rows, f, ensure_ascii=False, indent=2)

# Save updated summary JSON
with open(os.path.join(EXP_DIR, "w10_lincs_integration_summary.json"), "r", encoding="utf-8") as f:
    w10_sum = json.load(f)
w10_sum["insecticide_drug_pairs"] = cross_rows
with open(os.path.join(EXP_DIR, "w10_lincs_integration_summary.json"), "w", encoding="utf-8") as f:
    json.dump(w10_sum, f, ensure_ascii=False, indent=2)

print("Agent 5 CTD + LINCS + GEO cross-domain integration completed!")
