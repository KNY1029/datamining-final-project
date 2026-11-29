import os
import sys
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

sys.stdout.reconfigure(encoding='utf-8')

BASE_DIR = r"C:\Users\nahap\Desktop\2026\2-2\AI\데이터마이닝"
DATA_DIR = os.path.join(BASE_DIR, "data")
EXP_DIR = os.path.join(BASE_DIR, "experiment")

out_rxn_csv = os.path.join(DATA_DIR, "w10_2_reactome_official_evidence_rows.csv")
df_rxn = pd.read_csv(out_rxn_csv)

# Exact live-verified Reactome Reaction stIds and displayNames from Reactome Release 98 ContentService
exact_updates = {
    "CYP3A4": ("R-HSA-211948", "CYP3A4 can N-demethylate loperamide", "PMID 15365656 (Kim et al. 2004, human liver microsomes)"),
    "POR": ("R-HSA-76494", "POR reduces CYP450:Fe3+ to CYP450:Fe2+", "PMID 12381719, 18838505"),
    "CYP2C19": ("R-HSA-211929", "CYP2C19 5-hydroxylates omeprazole", "PMID 7574697 (Human liver microsomes)"),
    "CYP2D6": ("R-HSA-211966", "CYP2D6 4-hydroxylates debrisoquine", "PMID 8314707 (Polymorphic CYP2D6 oxidation)"),
    "ABCB1": ("R-HSA-9659680", "ABCB1 transports xenobiotics out of the cell", "PMID 22237395, 20414203"),
    "HMGCR": ("R-HSA-2426162", "SREBP1A,2 binds the HMGCR promoter (Cholesterol biosynthesis R-HSA-191273)", "PMID 1831692, 1764995"),
    "SCN1A": ("R-HSA-5576895", "SCNAs:SNCBs transport Na+ from extracellular region to cytosol", "PMID 1309946, 14500339"),
    "SCN2A": ("R-HSA-5576895", "SCNAs:SNCBs transport Na+ from extracellular region to cytosol", "PMID 1309946, 14500339"),
    "SCN9A": ("R-HSA-5576895", "SCNAs:SNCBs transport Na+ from extracellular region to cytosol", "PMID 1309946, 14500339"),
    "GABRA1": ("R-HSA-975340", "GABR heteropentamers:GABA transport Cl- from extracellular region to cytosol", "PMID 10075644"),
    "GABRB2": ("R-HSA-975340", "GABR heteropentamers:GABA transport Cl- from extracellular region to cytosol", "PMID 10075644"),
    "GABRG2": ("R-HSA-975340", "GABR heteropentamers:GABA transport Cl- from extracellular region to cytosol", "PMID 10075644"),
    "ACHE": ("R-HSA-372519", "AcCho is hydrolyzed to Cho and acetate by ACHE (paired with R-HSA-9634834 ACHEIs bind ACHE)", "PMID 1995683"),
    "CHAT": ("R-HSA-264622", "Cho is acetylated to AcCho by CHAT", "PMID 8407885"),
    "SNAP25": ("R-HSA-194818", "botA LC cleaves target cell SNAP25 (in R-HSA-168799 Neurotoxicity of clostridium toxins)", "PMID 8542759, 24106296"),
    "STX1A": ("R-HSA-194793", "botC LC cleaves target cell SNAP25/STX1A (in R-HSA-5250971 Toxicity of BoNT/C)", "PMID 8542759"),
    "VAMP2": ("R-HSA-5228578", "tetX LC cleaves target cell VAMP2 (in R-HSA-168799 Neurotoxicity of clostridium toxins)", "PMID 8542759, 21632541"),
    "DRD2": ("R-HSA-9654054", "DRD2 antagonist drugs (e.g. Haloperidol) bind to DRD2", "PMID 9311023"),
    "BDNF": ("R-HSA-9024909", "BDNF activates NTRK2 (TRKB) signaling (paired with R-HSA-9006122 BDNF transcription)", "PMID 1315923, 1844238"),
    "SHH": ("R-HSA-5635838", "Activation of SMO (relieved by SHH:PTCH1 in R-HSA-5358351 Signaling by Hedgehog)", "PMID 23565096, 21257310")
}

for idx, row in df_rxn.iterrows():
    sym = row["gene_symbol"]
    if sym in exact_updates:
        rid, rname, pmid = exact_updates[sym]
        df_rxn.at[idx, "curated_reaction_id"] = rid
        df_rxn.at[idx, "curated_reaction_name"] = rname
        df_rxn.at[idx, "literature_reference"] = pmid
        df_rxn.at[idx, "source_url"] = f"https://reactome.org/content/detail/{rid}"

df_rxn.to_csv(out_rxn_csv, index=False, encoding="utf-8-sig")
print("Updated exact reaction IDs in:", out_rxn_csv)

df_chem_rxn = pd.read_csv(os.path.join(DATA_DIR, "w10_2_reactome_chemical_coverage.csv"))
df_kegg = pd.read_csv(os.path.join(DATA_DIR, "w10_1_kegg_official_evidence_rows.csv"))

plt.rcParams["font.sans-serif"] = ["Malgun Gothic", "Arial", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

fig = plt.figure(figsize=(18.5, 11.8), dpi=300)
gs = fig.add_gridspec(2, 2, width_ratios=[1.14, 1.0], height_ratios=[1.05, 1.0], wspace=0.22, hspace=0.38)

# Panel A: Reactome Low-Level Pathway Counts vs. KEGG Pathway Counts Across 20 Project Target Genes
ax1 = fig.add_subplot(gs[0, 0])
df_merge = pd.merge(df_rxn, df_kegg[["gene_symbol", "total_kegg_pathways"]], on="gene_symbol", how="left")
df_merge = df_merge.sort_values("total_reactome_low_pathways", ascending=True)

y_pos = np.arange(len(df_merge))
bar_h = 0.38

ax1.barh(y_pos + bar_h/2, df_merge["total_reactome_low_pathways"], height=bar_h,
         color="#1B7837", edgecolor="#111111", alpha=0.9, label="Reactome Release 98 Low-Level Pathways (via UniProt)")
ax1.barh(y_pos - bar_h/2, df_merge["total_kegg_pathways"], height=bar_h,
         color="#2B5C8F", edgecolor="#111111", alpha=0.85, label="KEGG Pathway Maps (via hsa: NCBI-GeneID)")

ax1.set_yticks(y_pos)
ax1.set_yticklabels([f"{r['gene_symbol']} ({r['uniprot_id']})" for _, r in df_merge.iterrows()], fontsize=8.3, fontweight="bold")
for idx, (_, r) in enumerate(df_merge.iterrows()):
    max_w = max(r["total_reactome_low_pathways"], r["total_kegg_pathways"])
    ax1.text(max_w + 0.35, idx,
             f"{r['curated_reaction_id']}: {r['curated_reaction_name'][:35]}",
             va="center", ha="left", fontsize=7.6, fontweight="bold", color="#1A1A1A")

ax1.set_xlim(0, 32)
ax1.set_xlabel("Number of Curated Human Pathways (Reactome vs. KEGG)", fontsize=9.8, fontweight="bold")
ax1.set_title("A. Reactome vs. KEGG Pathway Coverage & Verified Reactions Across 20 Target Genes",
              fontsize=11.4, fontweight="bold", loc="left", pad=10)
ax1.grid(axis="x", linestyle="--", alpha=0.4)
ax1.spines["top"].set_visible(False)
ax1.spines["right"].set_visible(False)
ax1.legend(loc="lower right", fontsize=8.2, frameon=True, facecolor="#F8F9FA")

# Panel B: Curated Reaction Role Architecture (Inputs -> Catalyst [Member vs. CandidateSet] -> Outputs)
ax2 = fig.add_subplot(gs[0, 1])
ax2.axis("off")
ax2.set_title("B. Reactome Curated Reaction Role Dissection (Input -> Catalyst -> Output)",
              fontsize=11.4, fontweight="bold", loc="left", pad=8)

rxn_table_data = [
    ["R-HSA-211948\n(W10-2 Demo)", "LPAM (loperamide)\n+ NADPH + O2 + H+", "CYP3A4 [P08684] (Member)\n[Candidates: CYP3A5/7/43]", "DLOP + NADP+ + H2O", "Xenobiotics (R-HSA-211981)\n< Phase I (R-HSA-211945)"],
    ["R-HSA-76494\n(Cofactor Link)", "CYP450:Fe3+\n+ NADPH + H+", "POR [P16435]\n(Direct Member R-HSA-59988)", "CYP450:Fe2+ + NADP+\n(Electron transfer)", "Cytochrome P450 (R-HSA-211897)\n[Fills KEGG hsa:5447 0-map gap!]"],
    ["R-HSA-2426162\n(Sterol Hub)", "SREBP1A/2 + HMGCR\npromoter / HMG-CoA", "HMGCR [P04035] & SREBP2\n(ER Membrane Member)", "HMGCR transcription &\nMevalonate synthesis", "Cholesterol biosyn. (R-HSA-191273)\n[Matches iLINCS p=7.9e-9!]"],
    ["R-HSA-5576895\n(Pyrethroid Target)", "Na+ [extracellular]\n(Depolarising stimulus)", "SCNAs:SNCBs [SCN1A/2A/9A]\n(P35498 / Q99250 / Q15858)", "Na+ [cytosol]\n(Phase 0 depolarisation)", "Phase 0 depolarisation\n(R-HSA-5576892)"],
    ["R-HSA-975340\n(GABA-A & Diazepam)", "GABA + Cl-\n[extracellular]", "GABR heteropentamer\n[GABRA1/B2/G2 Member]", "Cl- [cytosol]\n(Inhibitory Cl- influx)", "GABA A receptor activation\n(R-HSA-977441)"],
    ["R-HSA-372519 &\nR-HSA-9634834", "Acetylcholine + H2O\n(or ACHEI inhibitors)", "ACHE tetramer [P22303]\n(EC 3.1.1.7 Member)", "Choline + Acetate\n(or inhibited ACHEI:ACHE)", "ACh Release Cycle\n(R-HSA-264642)"],
    ["R-HSA-194818 &\nR-HSA-5228578", "SNAP25 [P60880] &\nVAMP2 [P63027]", "Botulinum (botA) & Tetanus\n(tetX) light-chain protease", "Cleaved SNARE fragments\n(Exocytosis arrest)", "Neurotoxicity of clostridium\ntoxins (R-HSA-168799)"],
    ["R-HSA-9654054\n(Haloperidol Target)", "Haloperidol / Antipsych.\n+ DRD2 [plasma memb.]", "DRD2 [P14416]\n(Dopamine D2 receptor)", "Antagonist-bound DRD2\n(Blocks Gi signaling)", "Dopamine receptors\n(R-HSA-390666)"]
]

col_labels_b = ["Reaction ID", "Inputs (Substrates)", "Catalyst / Target (Member vs. Set)", "Outputs (Products)", "Event Hierarchy & Significance"]
tbl_b = ax2.table(cellText=rxn_table_data, colLabels=col_labels_b, loc="center", cellLoc="left",
                  colWidths=[0.16, 0.19, 0.24, 0.18, 0.23])
tbl_b.auto_set_font_size(False)
tbl_b.set_fontsize(7.2)
tbl_b.scale(1.0, 1.62)

for (r_idx, c_idx), cell in tbl_b.get_celld().items():
    cell.set_edgecolor("#CCCCCC")
    if r_idx == 0:
        cell.set_facecolor("#1B4F72")
        cell.get_text().set_color("white")
        cell.get_text().set_weight("bold")
    elif r_idx in (2, 4, 7, 8):
        cell.set_facecolor("#EAF2F8")
        if c_idx == 0:
            cell.get_text().set_weight("bold")
    else:
        if r_idx % 2 == 1:
            cell.set_facecolor("#FBFCFC")
        if c_idx == 0:
            cell.get_text().set_weight("bold")

# Panel C: Reactome Chemical & Drug Search Audit
ax3 = fig.add_subplot(gs[1, 0])
ax3.axis("off")
ax3.set_title("C. Reactome Chemical & Drug Coverage Audit (Insecticide Gap vs. CNS Drug Reactions)",
              fontsize=11.4, fontweight="bold", loc="left", pad=8)

chem_table_data = []
for _, cr in df_chem_rxn.iloc[:14].iterrows():
    has_rxn = cr["reactome_curated_reactions"]
    if "NO CURATED" in has_rxn:
        rxn_disp = "NO ENTRY / NO REACTION (Gap)"
    else:
        rxn_disp = has_rxn.split(";")[0][:38]
    chem_table_data.append([
        cr["chemical_query"],
        str(cr["reactome_total_hits"]),
        rxn_disp,
        "Log Gap (2026-11-11); Keep candidate" if "NO CURATED" in has_rxn else "Parse Input/Catalyst/Output Roles",
        cr["project_role"][:31]
    ])

col_labels_c = ["Chemical / Drug", "Hits", "Primary Reactome Reaction", "Workflow Decision (Slide 12)", "Project Role / Context Status"]
tbl_c = ax3.table(cellText=chem_table_data, colLabels=col_labels_c, loc="center", cellLoc="left",
                  colWidths=[0.17, 0.06, 0.29, 0.23, 0.25])
tbl_c.auto_set_font_size(False)
tbl_c.set_fontsize(7.4)
tbl_c.scale(1.0, 1.22)

for (r_idx, c_idx), cell in tbl_c.get_celld().items():
    cell.set_edgecolor("#CCCCCC")
    if r_idx == 0:
        cell.set_facecolor("#145A32")
        cell.get_text().set_color("white")
        cell.get_text().set_weight("bold")
    else:
        txt = cell.get_text().get_text()
        if "NO ENTRY" in txt or "Log Gap" in txt:
            if c_idx in (2, 3):
                cell.set_facecolor("#FDEDEC")
                cell.get_text().set_color("#922B21")
                cell.get_text().set_weight("bold")
        elif "R-HSA-" in txt or "Parse Input" in txt:
            if c_idx in (2, 3):
                cell.set_facecolor("#E8F8F5")
                cell.get_text().set_color("#0E6251")
                cell.get_text().set_weight("bold")
        elif r_idx % 2 == 0:
            cell.set_facecolor("#F9FAFB")

# Panel D: Complete Synthesis of the 3-Database Series (STRING v12.5 -> KEGG -> Reactome v98) & 5 Rules
ax4 = fig.add_subplot(gs[1, 1])
ax4.axis("off")
ax4.set_title("D. Synthesis of the 3-Database Trilogy (Slide 10) & Five 'DO NOT CLAIM' Rules (Slide 11)",
              fontsize=11.4, fontweight="bold", loc="left", pad=8)

trilogy_text = (
    "■ THE 3-DATABASE TRILOGY: SAME TARGET, THREE COMPLEMENTARY RECORD TYPES (W10-2 Slide 10):\n"
    "  1. STRING v12.5 (Protein Association) : CYP3A4–POR (0.979; physical 0.597) & SNARE 10-protein cluster.\n"
    "     • Answers: Which proteins work with my target, and on what channel evidence?\n"
    "     • Cannot answer: What is the chemical substrate or enzymatic reaction direction?\n"
    "  2. KEGG Pathway Maps (Process Map)    : hsa:1576 on hsa00980/00982; GABRA1 on hsa04727; ACHE on hsa04725.\n"
    "     • Answers: Which biological pathway maps draw my target or reference chemicals?\n"
    "     • Gap: Omits POR (hsa:5447 = 0 maps) and draws no map for prallethrin (C18510) or PBO (C18880).\n"
    "  3. Reactome v98 (Curated Reaction)    : R-HSA-211948 (CYP3A4), R-HSA-76494 (POR reduces CYP450:Fe3+),\n"
    "     R-HSA-5576895 (SCN1A/2A/9A Na+ influx), R-HSA-975340 (GABRA1 Cl- influx), R-HSA-9654054 (Haloperidol:DRD2).\n"
    "     • Answers: Who is the exact Input, Output, and Catalyst (Member vs. CandidateSet) in one reaction?\n\n"
    "■ FIVE MANDATORY 'DO NOT CLAIM' INFERENCE LIMITS FOR REACTOME (W10-2 Slide 11):\n"
    "  1. CYP3A4 + loperamide (R-HSA-211948)  =/=>  'CYP3A4 clears prallethrin' (reaction cannot be transferred).\n"
    "  2. CandidateSet (CYP3A5/3A7/3A43)       =/=>  'CYP3A5 also metabolizes loperamide' (added by homology only).\n"
    "  3. Worked example (loperamide)          =/=>  'Loperamide is a project candidate' (context demo only!).\n"
    "  4. No Reactome entry (prallethrin/PBO)  =/=>  'Ingredient is not metabolized in vivo' (curated DB gap).\n"
    "  5. Liver microsome reaction (PMID)      =/=>  'Direct proof of brain neurotoxicity or mixture synergy'."
)
ax4.text(0.01, 0.97, trilogy_text, va="top", ha="left", fontsize=8.1,
         linespacing=1.32, family="Malgun Gothic",
         bbox=dict(boxstyle="round,pad=0.55", facecolor="#F4ECF7", edgecolor="#6C3483", linewidth=1.5))

fig.suptitle("Week 10-2 Reactome Curated Reactions Analysis & STRING → KEGG → Reactome 3-Database Synthesis",
             fontsize=13.5, fontweight="bold", y=0.98)
fig.subplots_adjust(left=0.11, right=0.98, top=0.91, bottom=0.04)

out_fig10 = os.path.join(EXP_DIR, "fig10_reactome_curated_reactions_and_3db_synthesis.png")
fig.savefig(out_fig10, dpi=300)
plt.close(fig)
print(f"Saved updated publication figure to {out_fig10}")
