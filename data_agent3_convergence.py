import os
import json
import pandas as pd
import requests

BASE_DIR = r"C:\Users\nahap\Desktop\2026\2-2\AI\데이터마이닝"
DATA_DIR = os.path.join(BASE_DIR, "data")
EXP_DIR = os.path.join(BASE_DIR, "experiment")

print("=== [AGENT 3: Multi-Way Convergence & Pathway/Metabolic Integration] ===")

# 1. Load Chemical Profiles from Agent 1
with open(os.path.join(DATA_DIR, "chemical_target_profiles.json"), "r", encoding="utf-8") as f:
    chem_profiles = json.load(f)

# 2. Load Endpoint Signatures from Agent 2
df_rat = pd.read_csv(os.path.join(DATA_DIR, "endpoint_gse153017_neurotoxicity_genes.csv"))
df_mdd = pd.read_csv(os.path.join(DATA_DIR, "endpoint_gse251778_psychiatric_mdd_genes.csv"))

rat_genes = set(df_rat["GeneSymbol"].str.upper().dropna())
mdd_genes = set(df_mdd["GeneSymbol"].str.upper().dropna())

# 3. Analyze 4 Target Chemical Pairs:
# Pair 1: Deltamethrin + Piperonyl butoxide (Case C-024) [Synergistic Clearance Blockade]
# Pair 2: Prallethrin + Permethrin (Classroom Benchmark) [Competitive CYP Antagonism]
# Pair 3: Chlorpyrifos + Deltamethrin [Organophosphate + Pyrethroid Dual Neural Excitation]
# Pair 4: Malathion + Permethrin [Organophosphate + Pyrethroid Dual Target]

pairs = [
    {"name": "Pair 1 (C-024)", "chem1": "Deltamethrin", "chem2": "Piperonyl butoxide", "type": "Pyrethroid + Metabolic Synergist"},
    {"name": "Pair 2 (Benchmark)", "chem1": "Permethrin", "chem2": "Prallethrin", "type": "Type I + Type I Pyrethroid Competition"},
    {"name": "Pair 3 (OP-PYR Dual)", "chem1": "Chlorpyrifos", "chem2": "Deltamethrin", "type": "Organophosphate + Type II Pyrethroid Dual Target"},
    {"name": "Pair 4 (OP-PYR Dual)", "chem1": "Malathion", "chem2": "Permethrin", "type": "Organophosphate + Type I Pyrethroid Dual Target"}
]

convergence_report = []

for p in pairs:
    c1 = p["chem1"]
    c2 = p["chem2"]
    g1 = set(chem_profiles[c1]["genes"].keys())
    g2 = set(chem_profiles[c2]["genes"].keys())
    
    shared_chem = g1.intersection(g2)
    shared_rat_c1 = g1.intersection(rat_genes)
    shared_rat_c2 = g2.intersection(rat_genes)
    shared_3way_rat = shared_chem.intersection(rat_genes)
    
    shared_mdd_c1 = g1.intersection(mdd_genes)
    shared_mdd_c2 = g2.intersection(mdd_genes)
    shared_3way_mdd = shared_chem.intersection(mdd_genes)
    
    # Functional classification of shared genes
    metabolic_genes = [g for g in shared_chem if any(k in g for k in ["CYP", "ABCB", "ABCC", "UGT", "GSTM", "ALDH"])]
    neural_genes = [g for g in shared_chem if any(k in g for k in ["ACHE", "SCN", "GAB", "SLC6", "HTR", "DRD", "GRIN", "CACN"])]
    stress_genes = [g for g in shared_chem if any(k in g for k in ["AKT", "MAPK", "SOD", "CAT", "HMOX", "CASP", "BCL", "TP53"])]
    
    convergence_report.append({
        "pair_id": p["name"],
        "chem1": c1,
        "chem2": c2,
        "mechanism_type": p["type"],
        "chem1_total_genes": len(g1),
        "chem2_total_genes": len(g2),
        "shared_chemical_genes_count": len(shared_chem),
        "shared_metabolic_count": len(metabolic_genes),
        "shared_metabolic_examples": metabolic_genes[:8],
        "shared_neural_count": len(neural_genes),
        "shared_neural_examples": neural_genes[:8],
        "shared_stress_count": len(stress_genes),
        "shared_stress_examples": stress_genes[:8],
        "convergence_gse153017_count": len(shared_3way_rat),
        "convergence_gse153017_genes": list(shared_3way_rat),
        "convergence_gse251778_count": len(shared_3way_mdd),
        "convergence_gse251778_genes": list(shared_3way_mdd)
    })
    
    # Save detailed shared gene table for each pair
    pair_details = []
    for g in shared_chem:
        pair_details.append({
            "GeneSymbol": g,
            f"{c1}_ixn_count": chem_profiles[c1]["genes"][g]["count"],
            f"{c1}_actions": " | ".join(chem_profiles[c1]["genes"][g]["actions"]),
            f"{c2}_ixn_count": chem_profiles[c2]["genes"][g]["count"],
            f"{c2}_actions": " | ".join(chem_profiles[c2]["genes"][g]["actions"]),
            "In_GSE153017_Neuro": "YES" if g in rat_genes else "NO",
            "In_GSE251778_MDD": "YES" if g in mdd_genes else "NO"
        })
    df_pd = pd.DataFrame(pair_details)
    pair_filename = f"pair_convergence_{c1.replace(' ', '_')}_{c2.replace(' ', '_')}.csv"
    df_pd.to_csv(os.path.join(DATA_DIR, pair_filename), index=False, encoding="utf-8")
    print(f"Saved {len(df_pd)} shared gene interactions for {p['name']} -> data/{pair_filename}")

df_cr = pd.DataFrame(convergence_report)
df_cr.to_csv(os.path.join(EXP_DIR, "four_pairs_convergence_summary.csv"), index=False, encoding="utf-8")
with open(os.path.join(EXP_DIR, "four_pairs_convergence_summary.json"), "w", encoding="utf-8") as f:
    json.dump(convergence_report, f, ensure_ascii=False, indent=2)

print("\n=== Agent 3 Summary Table ===")
for r in convergence_report:
    print(f"[{r['pair_id']}] {r['chem1']} + {r['chem2']}: {r['shared_chemical_genes_count']} shared genes | Metabolic: {r['shared_metabolic_count']} | Neural: {r['shared_neural_count']} | GSE153017: {r['convergence_gse153017_count']}")

print("Agent 3 completed: convergence analysis saved to experiment/ !")
