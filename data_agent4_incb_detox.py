import os
import json
import pandas as pd
import requests

BASE_DIR = r"C:\Users\nahap\Desktop\2026\2-2\AI\데이터마이닝"
DATA_DIR = os.path.join(BASE_DIR, "data")
EXP_DIR = os.path.join(BASE_DIR, "experiment")

print("=== [AGENT 4: INCB Controlled Substances Track - Detox & Reversal Targets] ===")

# Pair 1: Fentanyl (Opioid Agonist) + Naloxone (Competitive Antagonist)
# Pair 2: Diazepam (Benzodiazepine GABA-A PAM) + Flumazenil (GABA-A Antagonist)
# Pair 3: Morphine (Opioid Agonist) + Naloxone (Antagonist)

incb_pairs = [
    {"name": "INCB Pair 1", "toxic_chem": "Fentanyl", "antidote_chem": "Naloxone", "target_system": "Mu-Opioid Receptor (OPRM1)"},
    {"name": "INCB Pair 2", "toxic_chem": "Diazepam", "antidote_chem": "Flumazenil", "target_system": "GABA-A Receptor Complex (GABRA1-5)"},
    {"name": "INCB Pair 3", "toxic_chem": "Morphine", "antidote_chem": "Naloxone", "target_system": "Mu/Kappa Opioid Receptors (OPRM1/OPRK1)"}
]

def fetch_ctd(term):
    url = "http://ctdbase.org/tools/batchQuery.go"
    try:
        r = requests.get(url, params={"inputType": "chem", "inputTerms": term, "report": "cgixns", "format": "json"}, timeout=20)
        return r.json() if r.status_code == 200 else []
    except Exception as e:
        print(f"Error querying {term}: {e}")
        return []

incb_results = []

for ip in incb_pairs:
    t_name = ip["toxic_chem"]
    a_name = ip["antidote_chem"]
    print(f"Querying {t_name} vs {a_name}...")
    t_data = fetch_ctd(t_name)
    a_data = fetch_ctd(a_name)
    
    t_genes = {}
    for r in t_data:
        sym = r.get("GeneSymbol")
        if sym:
            t_genes.setdefault(sym, []).append(r.get("InteractionActions", ""))
            
    a_genes = {}
    for r in a_data:
        sym = r.get("GeneSymbol")
        if sym:
            a_genes.setdefault(sym, []).append(r.get("InteractionActions", ""))
            
    shared = sorted(list(set(t_genes.keys()).intersection(set(a_genes.keys()))))
    print(f"  -> {t_name} ({len(t_genes)} genes) ∩ {a_name} ({len(a_genes)} genes) = {len(shared)} shared targets")
    
    # Save individual target details
    details = []
    for g in shared:
        details.append({
            "GeneSymbol": g,
            f"{t_name}_ixns": len(t_genes[g]),
            f"{t_name}_actions": " | ".join(set(t_genes[g]))[:80],
            f"{a_name}_ixns": len(a_genes[g]),
            f"{a_name}_actions": " | ".join(set(a_genes[g]))[:80]
        })
    df_det = pd.DataFrame(details)
    df_det.to_csv(os.path.join(DATA_DIR, f"incb_detox_{t_name}_{a_name}.csv"), index=False, encoding="utf-8")
    
    incb_results.append({
        "pair_name": ip["name"],
        "toxic_agent": t_name,
        "antidote": a_name,
        "target_receptor_system": ip["target_system"],
        "toxic_agent_gene_count": len(t_genes),
        "antidote_gene_count": len(a_genes),
        "shared_target_count": len(shared),
        "key_reversal_targets": shared[:10]
    })

df_incb_sum = pd.DataFrame(incb_results)
df_incb_sum.to_csv(os.path.join(EXP_DIR, "incb_detoxification_pairs_summary.csv"), index=False, encoding="utf-8")
with open(os.path.join(EXP_DIR, "incb_detoxification_pairs_summary.json"), "w", encoding="utf-8") as f:
    json.dump(incb_results, f, ensure_ascii=False, indent=2)

print("\nAgent 4 completed: INCB detoxification profiles saved to data/ and experiment/ !")
