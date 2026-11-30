import os
import json
import csv
import pandas as pd
import requests

BASE_DIR = r"C:\Users\nahap\Desktop\2026\2-2\AI\데이터마이닝"
DATA_DIR = os.path.join(BASE_DIR, "data")
EXP_DIR = os.path.join(BASE_DIR, "experiment")
os.makedirs(DATA_DIR, exist_ok=True)
os.makedirs(EXP_DIR, exist_ok=True)

print("=== [AGENT 1: Chemical-First Multi-Target Profiling] ===")

# Target Chemicals to Profile Comprehensively
# 1. Deltamethrin (Type II Pyrethroid)
# 2. Piperonyl butoxide (PBO, Synergist)
# 3. Permethrin (Type I Pyrethroid)
# 4. Prallethrin (Type I Pyrethroid)
# 5. Chlorpyrifos (Organophosphate)
# 6. Malathion (Organophosphate)

chemicals = [
    {"name": "Deltamethrin", "cas": "52918-63-5", "cid": 40592, "class": "Type II Pyrethroid"},
    {"name": "Piperonyl butoxide", "cas": "51-03-6", "cid": 4806, "class": "Synergist / CYP-ABC inhibitor"},
    {"name": "Permethrin", "cas": "52645-53-1", "cid": 40326, "class": "Type I Pyrethroid"},
    {"name": "Prallethrin", "cas": "23031-36-9", "cid": 9839306, "class": "Type I Pyrethroid"},
    {"name": "Chlorpyrifos", "cas": "2921-88-2", "cid": 2730, "class": "Organophosphate"},
    {"name": "Malathion", "cas": "121-75-5", "cid": 4004, "class": "Organophosphate"}
]

# Fetch or extract CTD chemical-gene interactions
def fetch_ctd_cgixns(chem_name):
    url = "http://ctdbase.org/tools/batchQuery.go"
    try:
        r = requests.get(url, params={"inputType": "chem", "inputTerms": chem_name, "report": "cgixns", "format": "json"}, timeout=25)
        if r.status_code == 200:
            return r.json()
    except Exception as e:
        print(f"Error fetching {chem_name}: {e}")
    return []

# Use existing cache if available, else fetch live
cache_path = os.path.join(BASE_DIR, "ctd_chemical_interactions_cache.json")
cached_ctd = {}
if os.path.exists(cache_path):
    with open(cache_path, "r", encoding="utf-8") as f:
        cached_ctd = json.load(f)

chem_profiles = {}
all_gene_symbols = set()

for c in chemicals:
    name = c["name"]
    print(f"Processing {name}...")
    # Check cache first
    rows = []
    # If in cached_ctd
    found = False
    for k, v in cached_ctd.items():
        if name.lower() in k.lower():
            # v has gene_counts
            found = True
            break
    
    live_rows = fetch_ctd_cgixns(name)
    if not live_rows and found:
        # Fallback to key terms
        print(f"  Live query empty for {name}, trying synonym...")
        live_rows = fetch_ctd_cgixns(name.split()[0])
        
    print(f"  -> Retrieved {len(live_rows)} interaction rows for {name}")
    
    gene_map = {}
    for r in live_rows:
        sym = r.get("GeneSymbol")
        act = r.get("InteractionActions", "")
        pmid = r.get("PubMedIDs", "")
        org = r.get("Organism", "")
        if sym:
            all_gene_symbols.add(sym)
            if sym not in gene_map:
                gene_map[sym] = {"actions": set(), "pmids": set(), "organisms": set(), "count": 0}
            gene_map[sym]["actions"].add(act)
            if pmid: gene_map[sym]["pmids"].add(pmid)
            if org: gene_map[sym]["organisms"].add(org)
            gene_map[sym]["count"] += 1
            
    chem_profiles[name] = {
        "metadata": c,
        "total_interactions": len(live_rows),
        "unique_genes": len(gene_map),
        "genes": {k: {
            "count": v["count"],
            "actions": list(v["actions"])[:3],
            "pmids": list(v["pmids"])[:3],
            "organisms": list(v["organisms"])[:2]
        } for k, v in gene_map.items()}
    }

# Save chemical profiles to data/
with open(os.path.join(DATA_DIR, "chemical_target_profiles.json"), "w", encoding="utf-8") as f:
    json.dump(chem_profiles, f, ensure_ascii=False, indent=2)

# Save pairwise overlap matrix between all 6 chemicals
overlap_matrix = {}
for c1 in chemicals:
    n1 = c1["name"]
    s1 = set(chem_profiles[n1]["genes"].keys())
    overlap_matrix[n1] = {}
    for c2 in chemicals:
        n2 = c2["name"]
        s2 = set(chem_profiles[n2]["genes"].keys())
        overlap_matrix[n1][n2] = len(s1.intersection(s2))

df_ov = pd.DataFrame(overlap_matrix)
df_ov.to_csv(os.path.join(DATA_DIR, "chemical_pairwise_gene_overlaps.csv"), encoding="utf-8")
print("\nPairwise chemical gene overlap matrix:")
print(df_ov)

print(f"\nAgent 1 completed: profiled {len(chemicals)} chemicals, saved data/chemical_target_profiles.json and data/chemical_pairwise_gene_overlaps.csv")
