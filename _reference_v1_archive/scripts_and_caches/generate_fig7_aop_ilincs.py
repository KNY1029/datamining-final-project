import os
import sys
import json
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

sys.stdout.reconfigure(encoding='utf-8')

BASE_DIR = r"C:\Users\nahap\Desktop\2026\2-2\AI\데이터마이닝"
DATA_DIR = os.path.join(BASE_DIR, "data")
EXP_DIR = os.path.join(BASE_DIR, "experiment")

df = pd.read_csv(os.path.join(EXP_DIR, "w10_ilincs_aop_moa_target_signatures.csv"))

fig, axes = plt.subplots(1, 2, figsize=(16.5, 6.8), gridspec_kw={'width_ratios': [1.25, 1.0]})

# Panel A: Chemical Name Search (0 hits) vs. AOP-Wiki Mechanism & Target Search in iLINCS
ax1 = axes[0]
labels_a = [
    "Metabolic Synergism: Cytochrome P450 MoA\n(Proxy for PBO: 0 by Chemical Name)",
    "AOP 442 MIE 1353: SCN1A-11A Target Family\n(Proxy for Pyrethroids: 0 by Chemical Name)",
    "AOP 442 MIE 1353: Sodium Channel Blocker MoA\n(Proxy for Pyrethroids: 0 by Chemical Name)",
    "AOP 10 MIE: GABA-A Receptor / Cl- Channel MoA\n(Includes Fipronil Insecticide & Diazepam)",
    "Hepatic Sterol Axis: HMGCR Target & KD\n(Haloperidol LINCSCP_22231 + Deltamethrin)",
    "AOP 10 MIE: GABRA1-6 Subunit Target Family\n(Deltamethrin + Diazepam Shared Receptor)",
    "AOP 16 MIE 12: Cholinesterase Inhibitor MoA\n(Includes Temefos OP & Carbofuran Insecticides)",
    "AOP 16 MIE 12: ACHE Direct Target Gene\n(Proxy for Malathion & Chlorpyrifos)",
    "Efflux Barrier MIE: ABCB1 (P-gp) Target & KD\n(PBO + Pyrethroid + Drug Efflux Collision)"
][::-1]

l1000_cp_vals = [775, 770, 616, 512, 381, 460, 343, 271, 61][::-1]
other_vals    = [128,  91,  38,   8, 102,   4,   2,  21,  9][::-1]
totals        = [a + b for a, b in zip(l1000_cp_vals, other_vals)]

y = np.arange(len(labels_a))
b1 = ax1.barh(y, l1000_cp_vals, color="#2b6cb0", height=0.62, label="LINCS L1000 Chemical Perturbagen Signatures (LIB_5)", edgecolor="#1a202c", linewidth=0.6)
b2 = ax1.barh(y, other_vals, left=l1000_cp_vals, color="#dd6b20", height=0.62, label="CMap / DrugMatrix / Consensus Knockdown (LIB_2, 6, 12)", edgecolor="#1a202c", linewidth=0.6)

ax1.set_yticks(y)
ax1.set_yticklabels(labels_a, fontsize=8.5, fontweight="bold")
ax1.set_xlabel("Number of Retrieved iLINCS Signatures ('Find signatures with...' MoA / Target)", fontsize=9.5, fontweight="bold")
ax1.set_title("Panel A: Overcoming the Chemical-Name Gap via AOP-Wiki MIE/KE & Target Search\n(0 Hits by Insecticide Name -> Up to 903 Signatures by AOP Mechanism & Target)",
              fontsize=10.5, fontweight="bold", color="#1a365d", pad=10)
ax1.set_xlim(0, 1060)
ax1.grid(axis="x", linestyle="--", alpha=0.5)
ax1.legend(loc="lower right", fontsize=8, frameon=True)

for idx, tot in enumerate(totals):
    ax1.text(tot + 14, y[idx], f"{tot} sigs\n(Name=0)", va="center", fontsize=8, fontweight="bold", color="#1a202c")

# Panel B: Direct Hepatic (HEPG2) & Neural (NEU / NPC / SHSY5Y) Coverage Across AOP Steps
ax2 = axes[1]
aop_steps = [
    "Metabolic MIE: CYP450 Inhibition\n(LINCSCP_21541: ABCB1|CYP3A4|CYP51A1)",
    "AOP 10 MIE: GABA-A Cl- Channel\n(LINCSCP_262037: Fipronil in NPC)",
    "AOP 442 MIE 1353: VGSC (SCN1A-10A)\n(LINCSCP_260163: Carbamazepine in NEU)",
    "Sterol Hub: HMGCR Target & KD\n(LINCSKD_15789: HMGCR KD in HEPG2)",
    "AOP 16 MIE 12: AChE Inhibition\n(LINCSCP_262156: Temefos OP in NPC)",
    "Efflux MIE: ABCB1 (P-gp) Blockade/KD\n(LINCSKD_14540: ABCB1 KD in HEPG2)",
    "ER Redox Hub: POR Genetic KD\n(LINCSKD_16728: POR KD in HEPG2)",
    "AOP 442 KE 2005/758: SHH & BDNF KD\n(LINCSKD_17132 HEPG2 / 29282 SHSY5Y)"
][::-1]

hepg2_counts  = [22, 18, 11, 16,  3, 2, 1, 1][::-1]
neural_counts = [36, 20, 16, 14, 10, 4, 0, 1][::-1]

y2 = np.arange(len(aop_steps))
h = 0.34
ax2.barh(y2 + h/2, hepg2_counts, height=h, color="#319795", label="Hepatic Context (HEPG2 Liver Cells)", edgecolor="#1a202c", linewidth=0.6)
ax2.barh(y2 - h/2, neural_counts, height=h, color="#805ad5", label="Neural Context (NEU Neurons / NPC / SHSY5Y)", edgecolor="#1a202c", linewidth=0.6)

ax2.set_yticks(y2)
ax2.set_yticklabels(aop_steps, fontsize=8.5, fontweight="bold")
ax2.set_xlabel("Context-Specific iLINCS Signatures (Hepatic vs. Human Neural Cells)", fontsize=9.5, fontweight="bold")
ax2.set_title("Panel B: Hepatic (HEPG2) vs. Human Neural (NEU/NPC/SHSY5Y) Signatures\nRetrieved by AOP-Wiki MIE/KE Mechanism & Consensus Gene Knockdown",
              fontsize=10.5, fontweight="bold", color="#1a365d", pad=10)
ax2.set_xlim(0, 44)
ax2.grid(axis="x", linestyle="--", alpha=0.5)
ax2.legend(loc="lower right", fontsize=8.2, frameon=True)

for idx, (hv, nv) in enumerate(zip(hepg2_counts, neural_counts)):
    if hv > 0:
        ax2.text(hv + 0.6, y2[idx] + h/2, f"{hv}", va="center", fontsize=8, fontweight="bold", color="#234e52")
    if nv > 0:
        ax2.text(nv + 0.6, y2[idx] - h/2, f"{nv}", va="center", fontsize=8, fontweight="bold", color="#44337a")

plt.suptitle("AOP-Wiki to iLINCS Bridge: Searching 'Find Signatures With' by Pharmacological Action, Mechanism (MoA), and Target Gene",
             fontsize=12.5, fontweight="bold", y=1.02)
plt.tight_layout()

out_fig7 = os.path.join(EXP_DIR, "fig7_ilincs_aop_moa_target_bridge.png")
with open(out_fig7, "wb") as f:
    fig.savefig(f, dpi=300, bbox_inches="tight")
plt.close(fig)
print("Generated Figure 7:", out_fig7)
