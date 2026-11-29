import os
import json
import csv
import pandas as pd
import requests

BASE_DIR = r"C:\Users\nahap\Desktop\2026\2-2\AI\데이터마이닝"
OUT_DIR = os.path.join(BASE_DIR, "w8_2_integration_study")
os.makedirs(OUT_DIR, exist_ok=True)

print("=== STEP 1: PPT Benchmark Case (Prallethrin + Permethrin -> CYP2C19 & CYP3A4) ===")
# 1. CTD records for Permethrin metabolism (Slide 14, 16, 17)
# CYP2C19 (GeneID 1557), CYP3A4 (GeneID 1576)
ctd_permethrin_rows = [
    {
        "GeneID": 1557,
        "GeneSymbol": "CYP2C19",
        "Chemical": "Permethrin",
        "Interaction": "CYP2C19 protein increases metabolism of Permethrin",
        "Organism": "Homo sapiens",
        "PubMedIDs": "24548679"
    },
    {
        "GeneID": 1576,
        "GeneSymbol": "CYP3A4",
        "Chemical": "Permethrin",
        "Interaction": "CYP3A4 protein increases metabolism of Permethrin",
        "Organism": "Homo sapiens",
        "PubMedIDs": "24548679"
    }
]
with open(os.path.join(OUT_DIR, "ctd_ppt_permethrin.csv"), "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=ctd_permethrin_rows[0].keys())
    writer.writeheader()
    writer.writerows(ctd_permethrin_rows)

# 2. PubChem BioAssay records for Prallethrin (Slide 14, 15, 17)
# 7 Active rows: 2 Potency, 5 AC50
assays_prallethrin_rows = [
    {"GeneID": 1557, "GeneSymbol": "CYP2C19", "AID": 1671197, "AssayType": "Reporter antagonist", "Endpoint": "Potency", "Outcome": "Active", "AssaySpecies": "Unknown", "Chemical": "Prallethrin"},
    {"GeneID": 1557, "GeneSymbol": "CYP2C19", "AID": 2284395, "AssayType": "Reporter antagonist", "Endpoint": "AC50", "Outcome": "Active", "AssaySpecies": "Unknown", "Chemical": "Prallethrin"},
    {"GeneID": 1576, "GeneSymbol": "CYP3A4", "AID": 1671201, "AssayType": "Reporter antagonist", "Endpoint": "Potency", "Outcome": "Active", "AssaySpecies": "Unknown", "Chemical": "Prallethrin"},
    {"GeneID": 1576, "GeneSymbol": "CYP3A4", "AID": 2284096, "AssayType": "Reporter antagonist", "Endpoint": "AC50", "Outcome": "Active", "AssaySpecies": "Unknown", "Chemical": "Prallethrin"},
    {"GeneID": 1576, "GeneSymbol": "CYP3A4", "AID": 2283680, "AssayType": "Gene expression 6h", "Endpoint": "AC50", "Outcome": "Active", "AssaySpecies": "Unknown", "Chemical": "Prallethrin"},
    {"GeneID": 1576, "GeneSymbol": "CYP3A4", "AID": 2283689, "AssayType": "Gene expression 24h", "Endpoint": "AC50", "Outcome": "Active", "AssaySpecies": "Unknown", "Chemical": "Prallethrin"},
    {"GeneID": 1576, "GeneSymbol": "CYP3A4", "AID": 2283698, "AssayType": "Gene expression 48h", "Endpoint": "AC50", "Outcome": "Active", "AssaySpecies": "Unknown", "Chemical": "Prallethrin"}
]
with open(os.path.join(OUT_DIR, "assays_ppt_prallethrin.csv"), "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=assays_prallethrin_rows[0].keys())
    writer.writeheader()
    writer.writerows(assays_prallethrin_rows)

# 3. Join on numeric GeneID (Slide 14, 18, 20)
df_ctd = pd.DataFrame(ctd_permethrin_rows)
df_assay = pd.DataFrame(assays_prallethrin_rows)
df_joined_ppt = pd.merge(df_assay, df_ctd, on=["GeneID", "GeneSymbol"], suffixes=("_prallethrin", "_permethrin"))
df_joined_ppt.to_csv(os.path.join(OUT_DIR, "joined_ppt_case.csv"), index=False, encoding="utf-8")
print(f"PPT Case: Successfully joined 2 CTD rows + 7 Assay rows -> {len(df_joined_ppt)} rows in joined_ppt_case.csv")

# -------------------------------------------------------------
print("\n=== STEP 2: Our Classroom Insecticide Pair (Deltamethrin + PBO -> Case C-024) ===")
# Load our cached CTD data
ctd_cache_path = os.path.join(BASE_DIR, "ctd_chemical_interactions_cache.json")
with open(ctd_cache_path, "r", encoding="utf-8") as f:
    ctd_cache = json.load(f)

delta_data = ctd_cache.get("Deltamethrin___52918-63-5", {}).get("gene_counts", {})
pbo_data = ctd_cache.get("Piperonyl butoxide (PBO)___51-03-6", {}).get("gene_counts", {})
shared_genes_c24 = sorted(list(set(delta_data.keys()).intersection(set(pbo_data.keys()))))
print(f"Classroom Case (C-024): Deltamethrin (9332 genes) ∩ PBO (470 genes) -> {len(shared_genes_c24)} shared genes!")

# Query MyGene.info to get NCBI GeneID for top shared genes
top_shared = shared_genes_c24[:50]
mg_res = requests.post("https://mygene.info/v3/query", data={"q": ",".join(top_shared), "scopes": "symbol", "species": "human", "fields": "entrezgene,name"}, timeout=20).json()
geneid_map = {item.get("query"): item.get("entrezgene") for item in mg_res if not item.get("notfound") and item.get("entrezgene")}

c24_rows = []
for g in top_shared:
    gid = geneid_map.get(g, "NA")
    c24_rows.append({
        "GeneSymbol": g,
        "GeneID": gid,
        "Deltamethrin_interactions": delta_data.get(g, 0),
        "PBO_interactions": pbo_data.get(g, 0),
        "Mechanistic_Role": "Drug Metabolism (CYP/ABC)" if any(k in g for k in ["CYP", "ABC"]) else ("Neurotransmitter / Synapse" if any(k in g for k in ["ACHE", "SLC", "GAB"]) else "Stress / Signaling")
    })
df_c24 = pd.DataFrame(c24_rows)
df_c24.to_csv(os.path.join(OUT_DIR, "joined_classroom_c24_deltamethrin_pbo.csv"), index=False, encoding="utf-8")
print(f"Saved {len(df_c24)} top shared genes with GeneIDs to joined_classroom_c24_deltamethrin_pbo.csv")

# -------------------------------------------------------------
print("\n=== STEP 3: INCB Controlled Substances Track (Fentanyl + Naloxone Detoxification) ===")
# Fetch CTD interactions for Fentanyl (CID 3345) and Naloxone (CID 5284596)
def get_ctd_cgixns(term):
    url = "http://ctdbase.org/tools/batchQuery.go"
    r = requests.get(url, params={"inputType": "chem", "inputTerms": term, "report": "cgixns", "format": "json"}, timeout=20)
    return r.json() if r.status_code == 200 else []

fent_ixns = get_ctd_cgixns("Fentanyl")
nalox_ixns = get_ctd_cgixns("Naloxone")

fent_genes = {}
for row in fent_ixns:
    s = row.get("GeneSymbol")
    if s:
        fent_genes.setdefault(s, []).append(row.get("InteractionActions", ""))

nalox_genes = {}
for row in nalox_ixns:
    s = row.get("GeneSymbol")
    if s:
        nalox_genes.setdefault(s, []).append(row.get("InteractionActions", ""))

shared_incb = sorted(list(set(fent_genes.keys()).intersection(set(nalox_genes.keys()))))
print(f"INCB Track: Fentanyl ({len(fent_genes)} genes) ∩ Naloxone ({len(nalox_genes)} genes) -> {len(shared_incb)} shared targets!")

# Query MyGene.info for human GeneIDs
mg_incb = requests.post("https://mygene.info/v3/query", data={"q": ",".join(shared_incb), "scopes": "symbol", "species": "human", "fields": "entrezgene,name"}, timeout=20).json()
incb_gid_map = {item.get("query"): (item.get("entrezgene"), item.get("name")) for item in mg_incb if not item.get("notfound")}

incb_rows = []
for g in shared_incb:
    gid, gname = incb_gid_map.get(g, ("NA", ""))
    f_actions = " | ".join(set(fent_genes[g]))[:80]
    n_actions = " | ".join(set(nalox_genes[g]))[:80]
    incb_rows.append({
        "GeneSymbol": g,
        "GeneID": gid,
        "GeneName": gname,
        "Fentanyl_Actions": f_actions,
        "Naloxone_Actions": n_actions,
        "Pharmacological_Mechanism": "Primary Mu-Opioid Receptor (Antagonist Reversal)" if g == "OPRM1" else ("Opioid Receptor Family" if any(k in g for k in ["OPR", "PDYN", "PENK"]) else ("Dopamine / Reward Pathway" if any(k in g for k in ["DRD", "TH", "SLC6A3"]) else "Signaling / Transcription") )
    })
df_incb = pd.DataFrame(incb_rows)
df_incb.to_csv(os.path.join(OUT_DIR, "joined_incb_fentanyl_naloxone.csv"), index=False, encoding="utf-8")
print(f"Saved {len(df_incb)} shared targets to joined_incb_fentanyl_naloxone.csv")

# -------------------------------------------------------------
# Summary dictionary for next step visualization
integration_summary = {
    "step1_ppt_case": {
        "chemical_pair": ["Prallethrin", "Permethrin"],
        "joined_rows": len(df_joined_ppt),
        "target_gene_ids": [1557, 1576],
        "target_symbols": ["CYP2C19", "CYP3A4"],
        "hypothesis": "Prallethrin reporter/expression assay active (antagonist) + Permethrin metabolism by CYP2C19/CYP3A4 -> Potential clearance inhibition / metabolic synergy"
    },
    "step2_classroom_case": {
        "case_id": "C-024",
        "chemical_pair": ["Deltamethrin (Active)", "Piperonyl butoxide (PBO, Synergist)"],
        "total_shared_genes": len(shared_genes_c24),
        "key_shared_metabolic_genes": [g for g in shared_genes_c24 if any(k in g for k in ["CYP", "ABCB", "ABCC", "ACHE"])][:12],
        "gse153017_convergence": ["AQP9", "SHH", "AURKB"],
        "hypothesis": "PBO blocks multiple CYP/ABC clearance routes, delaying Deltamethrin elimination and amplifying SCN/AChE neurotoxicity"
    },
    "step3_incb_case": {
        "chemical_pair": ["Fentanyl (Yellow List Schedule I, CID 3345)", "Naloxone (Antidote, CID 5284596)"],
        "total_shared_genes": len(shared_incb),
        "shared_targets": [r["GeneSymbol"] for r in incb_rows],
        "hypothesis": "Naloxone competitively displaces Fentanyl from OPRM1 (Mu-opioid receptor), reversing respiratory depression and downstream dopamine/cAMP neurotoxicity"
    }
}
with open(os.path.join(OUT_DIR, "integration_summary.json"), "w", encoding="utf-8") as f:
    json.dump(integration_summary, f, ensure_ascii=False, indent=2)
print("\nAll 3 integration datasets generated and saved to w8_2_integration_study/ !")
