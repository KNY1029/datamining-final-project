import os
import json
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as patches

BASE_DIR = r"C:\Users\nahap\Desktop\2026\2-2\AI\데이터마이닝"
OUT_DIR = os.path.join(BASE_DIR, "w8_2_integration_study")

plt.rcParams["font.sans-serif"] = ["Malgun Gothic", "DejaVu Sans", "Arial"]
plt.rcParams["axes.unicode_minus"] = False

# -------------------------------------------------------------
# FIGURE 1: PPT Benchmark Case Network (Slide 17 Re-creation)
# Prallethrin (7 Assays) + Permethrin (2 CTD rows) -> CYP2C19 & CYP3A4
# -------------------------------------------------------------
fig, ax = plt.subplots(figsize=(13, 6.5))

# Draw Chemical Nodes
ax.text(1.2, 5.0, "Prallethrin\n(CID 9839306)", ha="center", va="center", fontsize=12, fontweight="bold",
        bbox=dict(boxstyle="round,pad=0.6", facecolor="#e8d8f8", edgecolor="#7b3294", lw=2))

ax.text(8.8, 5.0, "Permethrin\n(CID 40326)", ha="center", va="center", fontsize=12, fontweight="bold",
        bbox=dict(boxstyle="round,pad=0.6", facecolor="#fee8c8", edgecolor="#d95f02", lw=2))

# Draw Target Gene Nodes (Center)
ax.text(5.0, 6.5, "CYP2C19\n(GeneID 1557)", ha="center", va="center", fontsize=11, fontweight="bold",
        bbox=dict(boxstyle="round,pad=0.5", facecolor="#e0f3f8", edgecolor="#2b83ba", lw=2))

ax.text(5.0, 3.5, "CYP3A4\n(GeneID 1576)", ha="center", va="center", fontsize=11, fontweight="bold",
        bbox=dict(boxstyle="round,pad=0.5", facecolor="#e0f3f8", edgecolor="#2b83ba", lw=2))

# Connect Prallethrin -> Targets (Assay Links)
# CYP2C19 links
ax.annotate("", xy=(4.2, 6.6), xytext=(2.2, 5.3), arrowprops=dict(arrowstyle="->", color="#7b3294", lw=2.5))
ax.text(3.0, 6.2, "Reporter Antagonist\n(AID 1671197, 2284395)", fontsize=8.5, color="#7b3294", fontweight="bold", rotation=25)

# CYP3A4 links
ax.annotate("", xy=(4.2, 3.7), xytext=(2.2, 4.7), arrowprops=dict(arrowstyle="->", color="#7b3294", lw=2.5))
ax.text(3.1, 4.0, "Reporter Antagonist (AID 1671201, 2284096)\n+ Gene Expression (AIDs 2283680/89/98)", fontsize=8.5, color="#7b3294", fontweight="bold", rotation=-20)

# Connect Permethrin -> Targets (CTD Metabolism Links)
ax.annotate("", xy=(5.8, 6.6), xytext=(7.8, 5.3), arrowprops=dict(arrowstyle="->", color="#d95f02", lw=2.5, linestyle="--"))
ax.text(6.6, 6.2, "Increases metabolism\n(Homo sapiens, PMID 24548679)", fontsize=8.5, color="#d95f02", fontweight="bold", rotation=-25)

ax.annotate("", xy=(5.8, 3.7), xytext=(7.8, 4.7), arrowprops=dict(arrowstyle="->", color="#d95f02", lw=2.5, linestyle="--"))
ax.text(6.6, 4.0, "Increases metabolism\n(Homo sapiens, PMID 24548679)", fontsize=8.5, color="#d95f02", fontweight="bold", rotation=20)

# Annotation Box
ax.text(5.0, 1.2,
        "[PPT Slide 17 Benchmark Integration]\n"
        "• Integration Mechanism: GeneID join on numeric keys (1557 & 1576).\n"
        "• Testable Hypothesis: Prallethrin acts as an antagonist against CYP2C19/CYP3A4 in bioassays,\n"
        "  which could competitively inhibit Permethrin clearance, prolonging systemic neural exposure.",
        ha="center", va="center", fontsize=9.5, bbox=dict(boxstyle="square,pad=0.6", facecolor="#f7f7f7", edgecolor="#cccccc"))

ax.set_xlim(0, 10)
ax.set_ylim(0.5, 8.0)
ax.axis("off")
ax.set_title("Track 1 (PPT Benchmark): Prallethrin Assay Signals + Permethrin CTD Metabolism Joined by GeneID", fontsize=12.5, fontweight="bold", pad=10)
fig.savefig(os.path.join(OUT_DIR, "w8_2_fig1_ppt_prallethrin_permethrin_join.png"), dpi=300, bbox_inches="tight")
plt.close(fig)

# -------------------------------------------------------------
# FIGURE 2: Classroom Case C-024 (Deltamethrin + PBO) Multi-DB Convergence
# -------------------------------------------------------------
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 6.5), gridspec_kw={"width_ratios": [1, 1.2]})

# Panel A: Venn/Bar distribution of overlap
cats = [
    "Deltamethrin (9,332)\n∩ PBO (470)",
    "Shared Metabolic Genes\n(CYP & ABC transporters)",
    "Shared Neuro Targets\n(ACHE, SCN, GABA)",
    "3-Way Convergence:\nC-024 ∩ GSE153017\n(AQP9, SHH, AURKB)"
]
counts = [290, 38, 14, 3]
bars = ax1.barh(cats[::-1], counts[::-1], color=["#b2182b", "#d6604d", "#4393c3", "#2166ac"], edgecolor="black", height=0.55)
for b, v in zip(bars, counts[::-1]):
    ax1.text(v + 4, b.get_y() + b.get_height()/2, f"{v} genes", va="center", fontsize=9.5, fontweight="bold")
ax1.set_xlim(0, 340)
ax1.set_xlabel("Number of Convergent Genes", fontsize=10)
ax1.set_title("A. Target Convergence of Case C-024\n(Deltamethrin + PBO in Classroom Excel)", fontsize=11, fontweight="bold")
ax1.grid(axis="x", linestyle=":", alpha=0.5)

# Panel B: Key Functional Target Heatmap
key_genes = [
    ("CYP3A4", "Major Phase I Drug Metabolism", 3, 2),
    ("CYP1A2", "Arylamine / Pesticide Oxidation", 4, 3),
    ("CYP2B6", "Pyrethroid Hydroxylation", 2, 2),
    ("ABCB1", "P-glycoprotein / Blood-Brain Barrier", 12, 4),
    ("ABCC2", "Multidrug Resistance Protein 2", 6, 3),
    ("ACHE", "Acetylcholinesterase Neurotransmission", 8, 2),
    ("AQP9", "Brain Water/Metabolite Transport (GSE153017)", 2, 1),
    ("SHH", "Sonic Hedgehog Neuroregeneration (GSE153017)", 2, 1),
    ("AURKB", "Cell Division / Chromosome Stability", 3, 1),
    ("AKT1", "PI3K/Akt Survival Signaling Pathway", 9, 3)
]
gene_names = [f"{g[0]} ({g[1]})" for g in key_genes]
mat_c24 = np.array([[g[2], g[3]] for g in key_genes])

im = ax2.imshow(mat_c24, aspect="auto", cmap="YlOrRd", vmin=1, vmax=12)
ax2.set_xticks([0, 1])
ax2.set_xticklabels(["Deltamethrin\nInteraction Hits", "PBO Synergist\nInteraction Hits"], fontsize=9.5, fontweight="bold")
ax2.set_yticks(range(len(gene_names)))
ax2.set_yticklabels(gene_names, fontsize=8.5)
for i in range(len(key_genes)):
    for j in range(2):
        val = mat_c24[i, j]
        ax2.text(j, i, f"{val} ixns", ha="center", va="center", fontsize=8.5, fontweight="bold", color="black" if val < 8 else "white")
cbar = plt.colorbar(im, ax=ax2, fraction=0.04, pad=0.03)
cbar.set_label("CTD Interaction Records", fontsize=9)
ax2.set_title("B. Dual Attack Mechanism: Clearance Blockade (PBO)\n+ Neural Excitation Amplification (Deltamethrin)", fontsize=11, fontweight="bold")

fig.tight_layout(pad=2.0)
fig.savefig(os.path.join(OUT_DIR, "w8_2_fig2_classroom_c24_deltamethrin_pbo.png"), dpi=300, bbox_inches="tight")
plt.close(fig)

# -------------------------------------------------------------
# FIGURE 3: INCB Controlled Substances Track (Fentanyl + Naloxone Detoxification)
# -------------------------------------------------------------
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 6.5), gridspec_kw={"width_ratios": [1, 1.25]})

# Panel A: Opioid Reversal Mechanism Diagram
ax1.text(0.5, 0.85, "Fentanyl (CID 3345)\n[INCB Yellow List Schedule I]", ha="center", va="center", fontsize=10.5, fontweight="bold",
         bbox=dict(boxstyle="round,pad=0.5", facecolor="#fee0d2", edgecolor="#de2d26", lw=2))
ax1.text(0.5, 0.15, "Naloxone (CID 5284596)\n[Competitive Antidote / Antagonist]", ha="center", va="center", fontsize=10.5, fontweight="bold",
         bbox=dict(boxstyle="round,pad=0.5", facecolor="#deebf7", edgecolor="#3182bd", lw=2))

ax1.text(0.5, 0.50, "OPRM1 (Mu-Opioid Receptor)\n[Human GeneID 4988]", ha="center", va="center", fontsize=11, fontweight="bold",
         bbox=dict(boxstyle="round,pad=0.6", facecolor="#e5f5e0", edgecolor="#31a354", lw=2))

ax1.annotate("Agonist Activation\n-> Arrestin / Gi Coupling\n-> Fatal Respiratory Arrest", xy=(0.5, 0.58), xytext=(0.5, 0.76),
             arrowprops=dict(arrowstyle="->", color="#de2d26", lw=2.5), ha="center", fontsize=8.5, fontweight="bold")

ax1.annotate("High-affinity Displacement\n-> Complete Blockade\n-> Restores Breathing & Arousal", xy=(0.5, 0.42), xytext=(0.5, 0.24),
             arrowprops=dict(arrowstyle="->", color="#3182bd", lw=2.5), ha="center", fontsize=8.5, fontweight="bold")

ax1.set_xlim(0, 1)
ax1.set_ylim(0, 1)
ax1.axis("off")
ax1.set_title("A. Target Displacement Mechanism at OPRM1\n(Competitive Antidote Reversal)", fontsize=11, fontweight="bold")

# Panel B: Downstream Shared Signal Pathways (17 Shared Genes in CTD)
incb_targets = [
    ("OPRM1", "Mu Opioid Receptor (Primary Target)", "Agonist Binding", "Antagonist Blockade"),
    ("DRD2", "Dopamine D2 Receptor (Reward / Motor)", "Increases expression", "Decreases expression"),
    ("TH", "Tyrosine Hydroxylase (Dopamine Synth.)", "Alters activity", "Decreases activity"),
    ("SLC6A3", "Dopamine Transporter (DAT)", "Alters expression", "Inhibits transport"),
    ("BDNF", "Brain-Derived Neurotrophic Factor", "Decreases expression", "Restores / Alters"),
    ("CREB1", "cAMP Response Element Binding Protein", "Phosphorylation", "Blocks induction"),
    ("CYP3A4", "Primary Hepatic Clearance Enzyme", "Metabolized substrate", "Alters metabolism"),
    ("PTGS2", "COX-2 Neuroinflammatory Marker", "Increases expression", "Blocks elevation")
]
labels_incb = [f"{t[0]} — {t[1]}" for t in incb_targets]
y_pos = np.arange(len(labels_incb))

ax2.barh(y_pos - 0.2, [1]*len(incb_targets), height=0.35, color="#de2d26", alpha=0.85, label="Fentanyl Toxicological Effect")
ax2.barh(y_pos + 0.2, [1]*len(incb_targets), height=0.35, color="#3182bd", alpha=0.85, label="Naloxone Mitigating Effect")
ax2.set_yticks(y_pos)
ax2.set_yticklabels(labels_incb, fontsize=8.5)
ax2.set_xlim(0, 1.8)
ax2.set_xticks([])
for idx, t in enumerate(incb_targets):
    ax2.text(1.05, idx - 0.2, f"[{t[2]}]", va="center", fontsize=8, color="#a50f15", fontweight="bold")
    ax2.text(1.05, idx + 0.2, f"[{t[3]}]", va="center", fontsize=8, color="#08519c", fontweight="bold")

ax2.legend(loc="upper right", fontsize=8.5)
ax2.set_title("B. 17 Shared CTD Bridge Targets: Toxicity Amplification vs Detoxification", fontsize=11, fontweight="bold")

fig.tight_layout(pad=2.0)
fig.savefig(os.path.join(OUT_DIR, "w8_2_fig3_incb_fentanyl_naloxone_detox.png"), dpi=300, bbox_inches="tight")
plt.close(fig)

print("Generated all 3 integration figures successfully in w8_2_integration_study/ !")
