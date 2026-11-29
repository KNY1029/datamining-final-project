import os
import sys
import json
import requests
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

sys.stdout.reconfigure(encoding='utf-8')

BASE_DIR = r"C:\Users\nahap\Desktop\2026\2-2\AI\데이터마이닝"
DATA_DIR = os.path.join(BASE_DIR, "data")
EXP_DIR = os.path.join(BASE_DIR, "experiment")

print("=== [W9-2 STRING: Expanding from CYP3A4-POR Demo to Neurotoxicity Protein Association Networks] ===")

# Query pairs: Class demo (CYP3A4-POR) + Extensive Neurotoxicity Target Pairs
pairs_to_evaluate = [
    # Class Demo: Hepatic Foreign Chemical Metabolism
    ("CYP3A4", "POR", "Class Demo: Hepatic CYP450 Electron Transfer"),
    
    # Neurotoxicity Track 1: Voltage-Gated Sodium Channel (VGSC / AOP 442) & Axonal Clustering
    ("SCN1A", "SCN2A", "AOP 442 MIE 1353: VGSC Alpha Subunit Heterodimer/Co-localization"),
    ("SCN1A", "SCN4A", "AOP 442: CNS vs. Skeletal Muscle VGSC Cross-Talk"),
    ("SCN1A", "SCN9A", "AOP 442: Peripheral Nociceptive & Central VGSC Coupling"),
    ("SCN1A", "ANK3",  "AOP 442 KE 1983: Axon Initial Segment (AIS) Anchoring (Ankyrin-G)"),
    ("SCN2A", "ANK3",  "AOP 442 KE 1983: Axonal Action Potential Generation Complex"),
    ("SCN1A", "FGF12", "AOP 442 KE 1977: Intracellular FGF Modulation of Na+ Inactivation"),
    
    # Neurotoxicity Track 2: GABA-A Receptor Complex (AOP 10 / Sedative & Pyrethroid)
    ("GABRA1", "GABRB2", "AOP 10 MIE: Ionotropic GABA-A Receptor Pentamer (Alpha1-Beta2)"),
    ("GABRA1", "GABRG2", "AOP 10 MIE: Benzodiazepine Allosteric Pocket (Alpha1-Gamma2)"),
    ("GABRA1", "GABRA2", "AOP 10: Subunit Heterogeneity across Cortical Interneurons"),
    
    # Neurotoxicity Track 3: Cholinergic Neurotransmission & Apoptosis (AOP 16 / OP Insecticides)
    ("ACHE", "CHAT",   "AOP 16 MIE 12: Acetylcholine Turnover Hub (AChE + ChAT)"),
    ("ACHE", "CHRM1",  "AOP 16 KE: Muscarinic M1 Receptor Hyperactivation"),
    
    # Neurotoxicity Track 4: Synaptic Plasticity & Morphogen Maturation (GEO GSE153017 Hubs)
    ("SHH", "PTCH1",   "GSE153017 Cortical Hub: Sonic Hedgehog Primary Receptor Complex"),
    ("SHH", "SMO",     "GSE153017 Cortical Hub: Smoothened G-Protein Coupled Transducer"),
    ("SHH", "BDNF",    "GSE153017 to Synaptic Plasticity Functional Association"),
    ("BDNF", "NTRK2",  "Neurotrophin Survival Signaling: BDNF to TrkB Receptor (Physical PPI)"),
    
    # Neurotoxicity Track 5: Dopaminergic Neurotransmission (Antipsychotic / INCB Psychotropic)
    ("DRD2", "DRD1",   "Dopamine D1-D2 Receptor Heteromer / Antagonist Competition"),
    ("DRD2", "SLC6A3", "Presynaptic Dopamine Transporter (DAT) & D2 Autoreceptor"),
    ("DRD2", "AKT1",   "D2 Receptor Post-Synaptic Arrestin-Akt Signaling Cascade")
]

# Fetch from STRING 12.5 API
url = "https://string-db.org/api/json/network"
genes = sorted(list(set([g for p in pairs_to_evaluate for g in (p[0], p[1])])))
params = {"identifiers": "\r".join(genes), "species": 9606, "required_score": 400}
r = requests.get(url, params=params, timeout=30)
raw_data = r.json() if r.status_code == 200 else []

# Parse into clean table
target_lookup = {(p[0], p[1]): p[2] for p in pairs_to_evaluate}
target_lookup.update({(p[1], p[0]): p[2] for p in pairs_to_evaluate})

records = []
for d in raw_data:
    ga = d["preferredName_A"]
    gb = d["preferredName_B"]
    if (ga, gb) in target_lookup:
        desc = target_lookup[(ga, gb)]
        comb = float(d.get("score", 0))
        phys = float(d.get("escore", 0))
        coex = float(d.get("ascore", 0))
        db = float(d.get("dscore", 0))
        txt = float(d.get("tscore", 0))
        fus = float(d.get("fscore", 0))
        neigh = float(d.get("nscore", 0))
        
        records.append({
            "target_pair": f"{ga}–{gb}",
            "biological_context": desc,
            "category": "Hepatic CYP Demo" if "CYP3A4" in (ga, gb) else "Neurotoxicity Track",
            "combined_score": comb,
            "physical_subnetwork_score": phys,
            "experimental_score": phys,
            "fusion_score": fus,
            "database_score": db,
            "textmining_score": txt,
            "coexpression_score": coex,
            "string_id_A": d.get("stringId_A"),
            "string_id_B": d.get("stringId_B")
        })

df_string = pd.DataFrame(records).drop_duplicates(subset=["target_pair"]).sort_values(by="combined_score", ascending=False)
out_csv = os.path.join(DATA_DIR, "w9_2_string_neurotoxicity_evidence_table.csv")
out_exp_csv = os.path.join(EXP_DIR, "w9_2_string_neurotoxicity_evidence_table.csv")
df_string.to_csv(out_csv, index=False, encoding="utf-8")
df_string.to_csv(out_exp_csv, index=False, encoding="utf-8")
print(f"Saved {len(df_string)} STRING evidence records to {out_csv}")
print(df_string[["target_pair", "combined_score", "physical_subnetwork_score", "biological_context"]].to_string())

# ==============================================================================
# Generate Figure 8: STRING Evidence Channel Breakdown & Neurotoxicity Landscape
# ==============================================================================
fig, axes = plt.subplots(1, 2, figsize=(16.8, 7.5), gridspec_kw={'width_ratios': [1.15, 1.0]})

# Left Panel: Top Neurotoxicity Associations vs. CYP3A4-POR Demo (Evidence Channel Breakdown)
ax1 = axes[0]
plot_df = df_string.head(10).iloc[::-1]

y_pos = np.arange(len(plot_df))
height = 0.58

# Stacked channels: Experiments (magenta), Fusion (red), Databases (cyan), Textmining (yellow-green), Co-expression (grey)
exp_sc = plot_df["experimental_score"].values
fus_sc = plot_df["fusion_score"].values
db_sc  = plot_df["database_score"].values
txt_sc = plot_df["textmining_score"].values
co_sc  = plot_df["coexpression_score"].values

p1 = ax1.barh(y_pos, exp_sc, height=height, color="#d53f8c", label="Experiments (Lab assays / Physical)", edgecolor="#1a202c", linewidth=0.5)
p2 = ax1.barh(y_pos, fus_sc, left=exp_sc, height=height, color="#e53e3e", label="Gene Fusion (Fused in other species)", edgecolor="#1a202c", linewidth=0.5)
p3 = ax1.barh(y_pos, db_sc, left=exp_sc+fus_sc, height=height, color="#319795", label="Curated Databases (KEGG / Reactome)", edgecolor="#1a202c", linewidth=0.5)
p4 = ax1.barh(y_pos, txt_sc*0.35, left=exp_sc+fus_sc+db_sc, height=height, color="#b7791f", label="Textmining (Literature co-occurrence)", edgecolor="#1a202c", linewidth=0.5)

labels = [f"{r['target_pair']}\n({r['biological_context'][:38]}...)" for _, r in plot_df.iterrows()]
ax1.set_yticks(y_pos)
ax1.set_yticklabels(labels, fontsize=8.2, fontweight="bold")
ax1.set_xlabel("STRING 12.5 Multi-Channel Evidence Contribution", fontsize=9.5, fontweight="bold")
ax1.set_title("Panel A: Seven Evidence Channels for Top Neurotoxicity & Hepatic Pairs\n(Experiments, Fusion, Curated Pathways, and Textmining)",
              fontsize=10.5, fontweight="bold", color="#1a365d", pad=10)
ax1.set_xlim(0, 2.5)
ax1.grid(axis="x", linestyle="--", alpha=0.5)
ax1.legend(loc="lower right", fontsize=8.0, frameon=True)

for i, (_, r) in enumerate(plot_df.iterrows()):
    ax1.text(2.05, y_pos[i], f"Score: {r['combined_score']:.3f}\n(Phys: {r['physical_subnetwork_score']:.3f})",
             va="center", fontsize=8, fontweight="bold", color="#1a202c",
             bbox=dict(boxstyle="round,pad=0.2", facecolor="#f7fafc", edgecolor="#cbd5e0", linewidth=0.8))

# Right Panel: Functional vs. Physical Subnetwork Comparison (Slide 11 Principle applied to Neurotoxicity)
ax2 = axes[1]
pairs_compare = df_string[df_string["combined_score"] >= 0.70].sort_values(by="physical_subnetwork_score", ascending=True)

y2 = np.arange(len(pairs_compare))
h2 = 0.35

ax2.barh(y2 + h2/2, pairs_compare["combined_score"], height=h2, color="#2b6cb0", label="Full Functional Network (≥ 0.700)", edgecolor="#1a202c", linewidth=0.6)
ax2.barh(y2 - h2/2, pairs_compare["physical_subnetwork_score"], height=h2, color="#dd6b20", label="Physical Subnetwork (Same Complex Only)", edgecolor="#1a202c", linewidth=0.6)

# Cut-off vertical lines
ax2.axvline(0.700, color="#e53e3e", linestyle="--", linewidth=1.5, label="High Confidence Cut-off (0.700)")
ax2.axvline(0.400, color="#718096", linestyle=":", linewidth=1.2, label="Medium Confidence Cut-off (0.400)")

labels2 = [f"{r['target_pair']} ({'Demo' if 'CYP3A4' in r['target_pair'] else 'Neuro'})" for _, r in pairs_compare.iterrows()]
ax2.set_yticks(y2)
ax2.set_yticklabels(labels2, fontsize=8.5, fontweight="bold")
ax2.set_xlabel("STRING Confidence Score (0 to 1.0)", fontsize=9.5, fontweight="bold")
ax2.set_title("Panel B: Functional vs. Physical Subnetwork Comparison\n(Why Physical Edges Differ: e.g., CYP3A4-POR = 0.597 vs. GABRA1-GABRB2 = 0.986)",
              fontsize=10.5, fontweight="bold", color="#1a365d", pad=10)
ax2.set_xlim(0, 1.15)
ax2.grid(axis="x", linestyle="--", alpha=0.5)
ax2.legend(loc="lower left", fontsize=8.0, frameon=True)

for idx, (_, r) in enumerate(pairs_compare.iterrows()):
    ax2.text(r["combined_score"] + 0.015, y2[idx] + h2/2, f"{r['combined_score']:.3f}", va="center", fontsize=7.5, fontweight="bold", color="#1a365d")
    ax2.text(r["physical_subnetwork_score"] + 0.015, y2[idx] - h2/2, f"{r['physical_subnetwork_score']:.3f}", va="center", fontsize=7.5, fontweight="bold", color="#7b341e")

plt.suptitle("STRING Protein Association Networks: From Hepatic CYP Demo (CYP3A4–POR) to Multilateral Neurotoxicity Complexes",
             fontsize=12.5, fontweight="bold", y=1.01)
plt.tight_layout()

out_fig8 = os.path.join(EXP_DIR, "fig8_string_neurotoxicity_networks.png")
with open(out_fig8, "wb") as f:
    fig.savefig(f, dpi=300, bbox_inches="tight")
plt.close(fig)
print("Generated Figure 8:", out_fig8)
