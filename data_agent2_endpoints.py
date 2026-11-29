import os
import json
import pandas as pd
import requests

BASE_DIR = r"C:\Users\nahap\Desktop\2026\2-2\AI\데이터마이닝"
DATA_DIR = os.path.join(BASE_DIR, "data")
os.makedirs(DATA_DIR, exist_ok=True)

print("=== [AGENT 2: Endpoint-First Multi-Study Profiling (GSE153017 & GSE251778)] ===")

# Load our previously verified full results from Week 8
w8_res_path = os.path.join(BASE_DIR, "w8_geo_lab", "full_analysis_results.json")
with open(w8_res_path, "r", encoding="utf-8") as f:
    w8_res = json.load(f)

# 1. GSE153017 Rat Striatum Manganese Neurotoxicity (84 mapped significant genes)
rat_sig_genes = w8_res["gse153017"]["annotated_sig_genes"]
rat_rows = []
for g in rat_sig_genes:
    rat_rows.append({
        "Study": "GSE153017",
        "Species": "Rattus norvegicus",
        "Tissue": "Striatum",
        "Condition": "Manganese 25mg/kg vs Control",
        "Ensembl_ID": g["ensembl_id"],
        "GeneSymbol": g["symbol"].upper(),
        "GeneName": g["name"],
        "baseMean": g["baseMean"],
        "log2FoldChange": g["log2FC"],
        "padj": g["padj"],
        "Regulation": "UP" if g["log2FC"] > 0 else "DOWN",
        "GO_terms": "; ".join(g["go_terms"][:3])
    })
df_rat = pd.DataFrame(rat_rows)
df_rat.to_csv(os.path.join(DATA_DIR, "endpoint_gse153017_neurotoxicity_genes.csv"), index=False, encoding="utf-8")
print(f"Saved {len(df_rat)} GSE153017 significant neurotoxicity genes to data/endpoint_gse153017_neurotoxicity_genes.csv")

# 2. GSE251778 Human Peripheral Blood MDD vs Control (Top differential genes)
mdd_genes = w8_res["gse251778"]["top_differential_genes"]
mdd_rows = []
for g in mdd_genes:
    mdd_rows.append({
        "Study": "GSE251778",
        "Species": "Homo sapiens",
        "Tissue": "Whole blood",
        "Condition": "Major Depressive Disorder vs Control",
        "Ensembl_ID": g["ensembl_id"],
        "GeneSymbol": g["symbol"].upper(),
        "GeneName": g["name"],
        "baseMean": g["baseMean"],
        "log2FoldChange": g["log2FC"],
        "pvalue": g["pvalue"],
        "padj": g["padj"],
        "Regulation": "UP" if g["log2FC"] > 0 else "DOWN",
        "GO_BP": "; ".join(g.get("go_bp", [])[:3])
    })
df_mdd = pd.DataFrame(mdd_rows)
df_mdd.to_csv(os.path.join(DATA_DIR, "endpoint_gse251778_psychiatric_mdd_genes.csv"), index=False, encoding="utf-8")
print(f"Saved {len(df_mdd)} GSE251778 psychiatric depression genes to data/endpoint_gse251778_psychiatric_mdd_genes.csv")

# 3. Create a master endpoint signature dictionary
endpoint_master = {
    "studies_analyzed": ["GSE153017 (Rat Striatum Mn RNA-seq)", "GSE251778 (Human Blood MDD RNA-seq)", "GSE208338 (Human DLPFC Brain Array)"],
    "gse153017_summary": {
        "total_tested": w8_res["gse153017"]["tested_non_missing_padj"],
        "significant_up_log2fc_gt_1": w8_res["gse153017"]["up_sig_count"],
        "significant_down_log2fc_lt_minus_1": w8_res["gse153017"]["down_sig_count"],
        "top_markers": [g["symbol"] for g in rat_sig_genes[:15]]
    },
    "gse251778_summary": {
        "total_tested": w8_res["gse251778"]["tested_genes"],
        "mdd_sample_count": w8_res["gse251778"]["matched_mdd"],
        "control_sample_count": w8_res["gse251778"]["matched_ctrl"],
        "top_markers": [g["symbol"] for g in mdd_genes[:15] if g["symbol"]]
    }
}
with open(os.path.join(DATA_DIR, "endpoint_master_signatures.json"), "w", encoding="utf-8") as f:
    json.dump(endpoint_master, f, ensure_ascii=False, indent=2)

print("Agent 2 completed: endpoint signatures ready in data/ !")
