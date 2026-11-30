import os
import sys
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

sys.stdout.reconfigure(encoding='utf-8')

BASE_DIR = r"C:\Users\nahap\Desktop\2026\2-2\AI\데이터마이닝"
DATA_DIR = os.path.join(BASE_DIR, "data")
EXP_DIR = os.path.join(BASE_DIR, "experiment")

df = pd.read_csv(os.path.join(DATA_DIR, "w9_2_string_official_evidence_rows.csv"))

fig, axes = plt.subplots(1, 2, figsize=(17.5, 9.2), gridspec_kw={'width_ratios': [1.2, 1.0]})

# Panel A: 12 Key Target Pairs across Evidence Channels
ax1 = axes[0]
target_subset = [
    "GABRA1–GABRG2", "SNAP25–VAMP2", "STX1A–SNAP25", "SHH–PTCH1", "BDNF–NTRK2",
    "SCN1A–SCN2A", "SCN1A–SCN9A", "SNAP25–SYT1", "DRD2–SLC6A3",
    "CYP3A4–POR", "SCN1A–FGF12", "HMGCR–INSIG1"
]
plot_df = df[df.apply(lambda r: f"{r['seed_gene']}–{r['partner_gene']}" in target_subset, axis=1)].copy()
plot_df = plot_df.drop_duplicates(subset=['seed_gene', 'partner_gene']).head(12).iloc[::-1]

y_pos = np.arange(len(plot_df))
height = 0.62

exp_sc  = plot_df["experiments_score"].values
fus_sc  = plot_df["fusion_score"].values
db_sc   = plot_df["database_score"].values
txt_sc  = plot_df["textmining_score"].values * 0.40 # scaled for visual balance
co_sc   = plot_df["coexpression_score"].values

ax1.barh(y_pos, exp_sc, height=height, color="#d53f8c", label="Experiments (Laboratory interaction assays)", edgecolor="#1a202c", linewidth=0.5)
ax1.barh(y_pos, fus_sc, left=exp_sc, height=height, color="#e53e3e", label="Gene Fusion (Fused in other species)", edgecolor="#1a202c", linewidth=0.5)
ax1.barh(y_pos, db_sc, left=exp_sc+fus_sc, height=height, color="#319795", label="Curated Databases (KEGG / Reactome)", edgecolor="#1a202c", linewidth=0.5)
ax1.barh(y_pos, txt_sc, left=exp_sc+fus_sc+db_sc, height=height, color="#b7791f", label="Textmining (PubMed co-mention)", edgecolor="#1a202c", linewidth=0.5)
ax1.barh(y_pos, co_sc, left=exp_sc+fus_sc+db_sc+txt_sc, height=height, color="#718096", label="Co-expression (Shared RNA profiles)", edgecolor="#1a202c", linewidth=0.5)

y_labels = [f"{r['seed_gene']}–{r['partner_gene']}\n[{r['biological_track']}]" for _, r in plot_df.iterrows()]
ax1.set_yticks(y_pos)
ax1.set_yticklabels(y_labels, fontsize=8.5, fontweight="bold")
ax1.set_xlabel("STRING 12.5 Multi-Channel Evidence Composition", fontsize=10, fontweight="bold")
ax1.set_title("Panel A: Seven Evidence Channels for Key Neurotoxicity & Hepatic Pairs\n(W9-2 Slide 8-10 Framework: Experiments, Fusion, Databases, Textmining, Co-expression)",
              fontsize=10.5, fontweight="bold", color="#1a365d", pad=10)
ax1.set_xlim(0, 2.75)
ax1.grid(axis="x", linestyle="--", alpha=0.5)
ax1.legend(loc="lower right", fontsize=8.0, frameon=True)

for i, (_, r) in enumerate(plot_df.iterrows()):
    ax1.text(2.25, y_pos[i], f"Comb: {r['combined_score']:.3f}\nPhys: {r['physical_subnetwork_score']:.3f}",
             va="center", fontsize=7.8, fontweight="bold", color="#1a202c",
             bbox=dict(boxstyle="round,pad=0.2", facecolor="#f7fafc", edgecolor="#cbd5e0", linewidth=0.8))

# Panel B: Full Functional Network vs. Physical Subnetwork Comparison
ax2 = axes[1]
compare_df = plot_df.sort_values(by="physical_subnetwork_score", ascending=True)

y2 = np.arange(len(compare_df))
h2 = 0.35

ax2.barh(y2 + h2/2, compare_df["combined_score"], height=h2, color="#2b6cb0", label="Full STRING Network (Functional + Physical)", edgecolor="#1a202c", linewidth=0.6)
ax2.barh(y2 - h2/2, compare_df["physical_subnetwork_score"], height=h2, color="#dd6b20", label="Physical Subnetwork (Direct Complex Binding Only)", edgecolor="#1a202c", linewidth=0.6)

ax2.axvline(0.700, color="#e53e3e", linestyle="--", linewidth=1.5, label="High Confidence Cut-off (0.700)")
ax2.axvline(0.400, color="#718096", linestyle=":", linewidth=1.2, label="Medium Confidence Cut-off (0.400)")

labels2 = [f"{r['seed_gene']}–{r['partner_gene']}" for _, r in compare_df.iterrows()]
ax2.set_yticks(y2)
ax2.set_yticklabels(labels2, fontsize=8.8, fontweight="bold")
ax2.set_xlabel("STRING Confidence Score (0 to 1.0)", fontsize=10, fontweight="bold")
ax2.set_title("Panel B: Functional vs. Physical Subnetwork Comparison (W9-2 Slide 11)\n(Why CYP3A4–POR Drops to 0.597 while SNARE/GABA-A Complexes Retain ≥ 0.990)",
              fontsize=10.5, fontweight="bold", color="#1a365d", pad=10)
ax2.set_xlim(0, 1.15)
ax2.grid(axis="x", linestyle="--", alpha=0.5)
ax2.legend(loc="lower left", fontsize=8.0, frameon=True)

for idx, (_, r) in enumerate(compare_df.iterrows()):
    ax2.text(r["combined_score"] + 0.015, y2[idx] + h2/2, f"{r['combined_score']:.3f}", va="center", fontsize=7.5, fontweight="bold", color="#1a365d")
    ax2.text(r["physical_subnetwork_score"] + 0.015, y2[idx] - h2/2, f"{r['physical_subnetwork_score']:.3f}", va="center", fontsize=7.5, fontweight="bold", color="#7b341e")

plt.suptitle("STRING Protein Association Networks: Systematic Neurotoxicity & Hepatic Evidence Rows (W9-2 Protocol)",
             fontsize=12.5, fontweight="bold", y=1.01)
plt.tight_layout()

out_fig8 = os.path.join(EXP_DIR, "fig8_string_neurotoxicity_networks.png")
with open(out_fig8, "wb") as f:
    fig.savefig(f, dpi=300, bbox_inches="tight")
plt.close(fig)
print("Updated Figure 8:", out_fig8)
