import os
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

plt.rcParams['font.sans-serif'] = 'DejaVu Sans'
plt.rcParams['axes.unicode_minus'] = False

out_dir = r"C:\Users\nahap\Desktop\2026\2-2\AI\데이터마이닝\experiment"
os.makedirs(out_dir, exist_ok=True)

# Data for 4 pesticide pairs
pesticide_pairs = [
    "C-024\n(Deltamethrin+PBO)",
    "Benchmark\n(Permethrin+Prallethrin)",
    "OP-PYR Dual 1\n(Chlorpyrifos+Deltamethrin)",
    "OP-PYR Dual 2\n(Malathion+Permethrin)"
]
shared_genes = [290, 13, 3644, 185]
metabolic_genes = [14, 0, 41, 10]
neural_genes = [4, 1, 54, 3]
gse153017_conv = [3, 0, 19, 1]

# Data for 3 INCB detox pairs
incb_pairs = [
    "INCB 1\n(Fentanyl + Naloxone)",
    "INCB 2\n(Diazepam + Flumazenil)",
    "INCB 3\n(Morphine + Naloxone)"
]
incb_shared = [17, 9, 53]
incb_reversal_targets = ["OPRM1, BDNF, MAPK1", "GABRA1-6, GABRB1-3", "OPRM1, OPRK1, BAX"]

fig, axes = plt.subplots(1, 2, figsize=(16, 6), gridspec_kw={'width_ratios': [1.2, 1]})

# Subplot 1: Pesticide Convergence & Functional Distribution
x = np.arange(len(pesticide_pairs))
width = 0.2

b1 = axes[0].bar(x - 1.5*width, np.log10(np.array(shared_genes) + 1), width, label="Total Shared (log10)", color="#2b5c8f")
b2 = axes[0].bar(x - 0.5*width, metabolic_genes, width, label="Metabolic Targets (CYPs/GSTs)", color="#4682b4")
b3 = axes[0].bar(x + 0.5*width, neural_genes, width, label="Neural Receptors/Channels", color="#d95f02")
b4 = axes[0].bar(x + 1.5*width, gse153017_conv, width, label="GSE153017 Neurotox Convergence", color="#7570b3")

axes[0].set_xticks(x)
axes[0].set_xticklabels(pesticide_pairs, fontsize=9, fontweight='bold')
axes[0].set_ylabel("Gene Count (Log10 for Total Shared, Exact for Subsets)", fontsize=10, fontweight='bold')
axes[0].set_title("Panel A: Pesticide Interaction Pairs & Endpoint Convergence", fontsize=12, fontweight='bold')
axes[0].grid(axis='y', linestyle='--', alpha=0.5)
axes[0].legend(loc="upper left", fontsize=8)

# Add exact count text above bars
for i, count in enumerate(shared_genes):
    axes[0].text(i - 1.5*width, np.log10(count + 1) + 0.1, f"n={count}", ha='center', va='bottom', fontsize=8, fontweight='bold', color="#1a365d")

# Subplot 2: INCB Detoxification Reversal Pairs
colors = ["#2ca02c", "#ff7f0e", "#1f77b4"]
bars = axes[1].bar(incb_pairs, incb_shared, color=colors, width=0.5, edgecolor='black', linewidth=1)
axes[1].set_ylabel("Shared Target Count (Antidote Reversal Axis)", fontsize=10, fontweight='bold')
axes[1].set_title("Panel B: INCB Controlled Substances & Reversal Antidotes", fontsize=12, fontweight='bold')
axes[1].grid(axis='y', linestyle='--', alpha=0.5)

for bar, label, targets in zip(bars, incb_shared, incb_reversal_targets):
    yval = bar.get_height()
    axes[1].text(bar.get_x() + bar.get_width()/2.0, yval + 1, f"Shared: {yval}\nKey: {targets}", ha='center', va='bottom', fontsize=8, fontweight='bold')

axes[1].set_ylim(0, 65)

plt.suptitle("Multi-Database Convergence Landscape: Synergistic Pesticides vs. Controlled Substance Reversals", fontsize=14, fontweight='bold', y=1.02)
plt.tight_layout()

out_fig = os.path.join(out_dir, "fig4_four_pairs_convergence_heatmap.png")
with open(out_fig, "wb") as f:
    fig.savefig(f, dpi=300, bbox_inches='tight')
plt.close(fig)

print(f"Generated comprehensive figure: {out_fig}")
