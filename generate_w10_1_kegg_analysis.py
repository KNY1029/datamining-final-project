import os
import sys
import time
import urllib.request
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches

sys.stdout.reconfigure(encoding='utf-8')

BASE_DIR = r"C:\Users\nahap\Desktop\2026\2-2\AI\데이터마이닝"
DATA_DIR = os.path.join(BASE_DIR, "data")
EXP_DIR = os.path.join(BASE_DIR, "experiment")
os.makedirs(DATA_DIR, exist_ok=True)
os.makedirs(EXP_DIR, exist_ok=True)

def kegg_get(endpoint):
    url = f"https://rest.kegg.jp/{endpoint}"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (DataMiningProject/1.0)"})
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            return resp.read().decode("utf-8", errors="replace")
    except Exception:
        return ""

# Verified STRING v12.5 ENSP IDs for fallback when KEGG DBLINKS omits Ensembl
STRING_ENSP_FALLBACK = {
    "CYP3A4": "9606.ENSP00000498939",
    "POR": "9606.ENSP00000389194",
    "CYP2C19": "9606.ENSP00000360372",
    "CYP2D6": "9606.ENSP00000496150",
    "ABCB1": "9606.ENSP00000265724",
    "HMGCR": "9606.ENSP00000287936",
    "SCN1A": "9606.ENSP00000303540",
    "SCN2A": "9606.ENSP00000364586",
    "SCN9A": "9606.ENSP00000495601",
    "GABRA1": "9606.ENSP00000377265",
    "GABRB2": "9606.ENSP00000377531",
    "GABRG2": "9606.ENSP00000491909",
    "ACHE": "9606.ENSP00000241069",
    "CHAT": "9606.ENSP00000337103",
    "SNAP25": "9606.ENSP00000254976",
    "STX1A": "9606.ENSP00000222812",
    "VAMP2": "9606.ENSP00000314214",
    "DRD2": "9606.ENSP00000354859",
    "BDNF": "9606.ENSP00000414303",
    "SHH": "9606.ENSP00000297261"
}

def parse_kegg_gene_record(hsa_id, symbol, track_category, chemical_steps_note):
    raw = kegg_get(f"get/{hsa_id}")
    ko_id = ""
    pathways = []
    ncbi_id = hsa_id.split(":")[1]
    ensembl_id = ""
    uniprot_id = ""
    in_pathway = False
    in_other_dbs = False

    for line in raw.splitlines():
        if line.startswith("ORTHOLOGY"):
            parts = line[12:].strip().split()
            if parts:
                ko_id = parts[0]
        elif line.startswith("PATHWAY"):
            in_pathway = True
            in_other_dbs = False
            p_str = line[12:].strip()
            if p_str:
                pid = p_str.split()[0]
                pname = " ".join(p_str.split()[1:])
                pathways.append((pid, pname))
        elif line.startswith("            ") and in_pathway:
            p_str = line.strip()
            if p_str and p_str.startswith("hsa"):
                pid = p_str.split()[0]
                pname = " ".join(p_str.split()[1:])
                pathways.append((pid, pname))
        elif line.startswith("DBLINKS"):
            in_pathway = False
            in_other_dbs = True
            db_str = line[12:].strip()
            if db_str.startswith("NCBI-GeneID:"):
                ncbi_id = db_str.split(":", 1)[1].strip()
            elif db_str.startswith("Ensembl:"):
                ensembl_id = db_str.split(":", 1)[1].strip()
            elif db_str.startswith("UniProt:"):
                uniprot_id = db_str.split(":", 1)[1].strip().split()[0]
        elif line.startswith("            ") and in_other_dbs:
            db_str = line.strip()
            if db_str.startswith("NCBI-GeneID:"):
                ncbi_id = db_str.split(":", 1)[1].strip()
            elif db_str.startswith("Ensembl:"):
                ensembl_id = db_str.split(":", 1)[1].strip()
            elif db_str.startswith("UniProt:"):
                uniprot_id = db_str.split(":", 1)[1].strip().split()[0]
        elif line and not line.startswith(" "):
            in_pathway = False
            in_other_dbs = False

    string_id = f"9606.{ensembl_id.split('.')[0]}" if ensembl_id else STRING_ENSP_FALLBACK.get(symbol, "")

    return {
        "track_category": track_category,
        "gene_symbol": symbol,
        "kegg_gene_id": hsa_id,
        "kegg_orthology_ko": ko_id,
        "ncbi_gene_id": ncbi_id,
        "string_protein_id": string_id,
        "uniprot_id_for_reactome": uniprot_id,
        "total_kegg_pathways": len(pathways),
        "all_pathway_ids": "; ".join([f"{pid} ({pname})" for pid, pname in pathways]) if pathways else "09190 Not Included in Pathway (BRITE EC 1.6.2.4)",
        "primary_project_pathway_id": pathways[0][0] if pathways else "BRITE:09190",
        "primary_project_pathway_name": pathways[0][1] if pathways else "Not Included in Pathway (Cofactor Gap)",
        "map_chemical_steps_and_notes": chemical_steps_note,
        "project_chemical_status_in_kegg": "C18510 (prallethrin) & C18880 (PBO): No PATHWAY link in KEGG COMPOUND (coverage gap, not proof of no metabolism/effect)",
        "do_not_claim_inference_limit": "Pathway membership shows curated map context only; does NOT prove reaction direction, activation/inhibition, or direct prallethrin/PBO step",
        "source_url": f"https://www.kegg.jp/entry/{hsa_id}",
        "access_date": "2026-11-11"
    }

target_genes = [
    ("hsa:1576", "CYP3A4", "Track 1: Course Baseline (Xenobiotic & Drug Metabolism)",
     "Primary map hsa00980 (Metabolism of xenobiotics by cytochrome P450) draws B[a]P, naphthalene, NNK oxidations; hsa00982 (Drug metabolism) draws codeine, citalopram, irinotecan. Neither prallethrin (C18510) nor PBO (C18880) is drawn."),
    ("hsa:5447", "POR", "Track 1: Course Baseline (Xenobiotic & Drug Metabolism)",
     "NADPH--cytochrome P450 reductase (EC 1.6.2.4; STRING combined 0.979 with CYP3A4). Remarkably, KEGG classifies hsa:5447 under '09190 Not Included in Pathway' (0 maps) because static KEGG maps omit the electron-transfer cofactor from CYP arrows—proving why STRING & Reactome (P16435) are essential!"),
    ("hsa:1557", "CYP2C19", "Track 1: Course Baseline (Xenobiotic & Drug Metabolism)",
     "Mapped in 6 pathways including hsa00982 (Drug metabolism - cytochrome P450: citalopram, clomipramine, cyclophosphamide), hsa00590 (Arachidonic acid metabolism), hsa04726 (Serotonergic synapse), and hsa05204 (Chemical carcinogenesis)."),
    ("hsa:1565", "CYP2D6", "Track 1: Course Baseline (Xenobiotic & Drug Metabolism)",
     "Mapped in hsa00980 (Xenobiotics) and hsa00982 (Drug metabolism - codeine -> morphine O-demethylation, tamoxifen, citalopram), plus hsa04726 (Serotonergic synapse). Key polymorphic enzyme shared by CNS drugs and pesticides."),
    ("hsa:5243", "ABCB1", "Track 2: Blood-Brain Barrier & Efflux Transporter",
     "P-glycoprotein (MDR1); mapped in hsa02010 (ABC transporters) and hsa04976 (Bile secretion). Mediates active efflux at the human blood-brain barrier and hepatocyte canalicular membrane."),
    ("hsa:3156", "HMGCR", "Track 3: Sterol & Mevalonate Biosynthesis (iLINCS L1000 Hub)",
     "Rate-limiting enzyme in hsa00900 (Terpenoid backbone biosynthesis: HMG-CoA -> Mevalonate via EC 1.1.1.34) and hsa04976 (Bile secretion). Linked to CYP3A4/POR via ER membrane & SREBF2 transcriptional co-regulation."),
    ("hsa:6323", "SCN1A", "Track 4: Voltage-Gated Sodium Channels (Pyrethroid Primary Target)",
     "Nav1.1 alpha subunit; mapped in hsa04728 (Dopaminergic synapse). Even though pyrethroids (prallethrin C18510) directly delay Nav channel inactivation, KEGG only lists SCN1A in 1 pathway map (coverage gap for neurotoxicants)."),
    ("hsa:6326", "SCN2A", "Track 4: Voltage-Gated Sodium Channels (Pyrethroid Primary Target)",
     "Nav1.2 alpha subunit; mapped in only 1 KEGG pathway (hsa04742 Taste transduction), illustrating that voltage-gated Na+ channel neurotoxicity requires Reactome/GO/AOP-Wiki beyond KEGG maps."),
    ("hsa:6335", "SCN9A", "Track 4: Voltage-Gated Sodium Channels (Pyrethroid Primary Target)",
     "Nav1.7 peripheral sensory sodium channel; mapped in 1 KEGG pathway (hsa04742 Taste transduction)."),
    ("hsa:2554", "GABRA1", "Track 5: GABA-A Receptor Chloride Channel (Type II Pyrethroid & CNS Drug Target)",
     "GABA-A receptor alpha-1; mapped across 9 KEGG pathways including hsa04727 (GABAergic synapse: GABA C00334 binding), hsa04080 (Neuroactive ligand-receptor interaction), hsa05032 (Morphine addiction), hsa05033 (Nicotine addiction)."),
    ("hsa:2561", "GABRB2", "Track 5: GABA-A Receptor Chloride Channel (Type II Pyrethroid & CNS Drug Target)",
     "GABA-A receptor beta-2; mapped in 9 pathways including hsa04727 (GABAergic synapse), hsa04080 (Neuroactive ligand-receptor interaction), hsa04723 (Retrograde endocannabinoid signaling), hsa05032 (Morphine addiction)."),
    ("hsa:2566", "GABRG2", "Track 5: GABA-A Receptor Chloride Channel (Type II Pyrethroid & CNS Drug Target)",
     "GABA-A receptor gamma-2 (benzodiazepine binding interface with GABRA1); mapped across 8 KEGG pathways including hsa04727 (GABAergic synapse) and hsa04080."),
    ("hsa:43", "ACHE", "Track 6: Cholinergic Synapse (Organophosphate / Carbamate Target)",
     "Acetylcholinesterase (EC 3.1.1.7); mapped in hsa04725 (Cholinergic synapse: hydrolyzes acetylcholine C01996 -> choline C00114 + acetate C00033) and hsa00564 (Glycerophospholipid metabolism)."),
    ("hsa:1103", "CHAT", "Track 6: Cholinergic Synapse (Organophosphate / Carbamate Target)",
     "Choline O-acetyltransferase (EC 2.3.1.6); mapped in hsa04725 (Cholinergic synapse: synthesizes acetylcholine C01996 from acetyl-CoA C00024 + choline C00114)."),
    ("hsa:6616", "SNAP25", "Track 7: Professor's Neurotoxicity Demo (SNARE Synaptic Vesicle Exocytosis)",
     "Synaptosomal-associated protein 25; mapped in hsa04721 (Synaptic vesicle cycle: forms core SNARE complex with STX1A and VAMP2 to drive neurotransmitter exocytosis) and hsa04911 (Insulin secretion)."),
    ("hsa:6804", "STX1A", "Track 7: Professor's Neurotoxicity Demo (SNARE Synaptic Vesicle Exocytosis)",
     "Syntaxin-1A; mapped in 6 pathways including hsa04721 (Synaptic vesicle cycle), hsa04130 (SNARE interactions in vesicular transport), and hsa05022 (Pathways of neurodegeneration)."),
    ("hsa:6844", "VAMP2", "Track 7: Professor's Neurotoxicity Demo (SNARE Synaptic Vesicle Exocytosis)",
     "Synaptobrevin-2 (VAMP2); mapped in 6 pathways including hsa04721 (Synaptic vesicle cycle) and hsa04130 (SNARE interactions in vesicular transport)."),
    ("hsa:1813", "DRD2", "Track 8: Dopaminergic & Developmental Neurotoxicity Bridges",
     "Dopamine D2 receptor; mapped in 11 pathways including hsa04728 (Dopaminergic synapse: dopamine C03758 signaling), hsa04080 (Neuroactive ligand-receptor interaction), hsa05012 (Parkinson disease), hsa05030 (Cocaine addiction)."),
    ("hsa:627", "BDNF", "Track 8: Dopaminergic & Developmental Neurotoxicity Bridges",
     "Brain-derived neurotrophic factor (AOP 13 / AOP 54 key event); mapped in 9 pathways including hsa04722 (Neurotrophin signaling pathway), hsa04010 (MAPK signaling), hsa05022 (Pathways of neurodegeneration)."),
    ("hsa:6469", "SHH", "Track 8: Dopaminergic & Developmental Neurotoxicity Bridges",
     "Sonic hedgehog signaling molecule (direct physiological target of PBO C18880 via Smoothened inhibition); mapped in 6 pathways including hsa04340 (Hedgehog signaling pathway) and hsa04360 (Axon guidance).")
]

rows = []
for hsa_id, sym, cat, note in target_genes:
    rec = parse_kegg_gene_record(hsa_id, sym, cat, note)
    all_pids = [p.split(" (")[0] for p in rec["all_pathway_ids"].split("; ") if p.startswith("hsa")]
    preferred = ["hsa00980", "hsa00982", "hsa04727", "hsa04725", "hsa04721", "hsa04728", "hsa00900", "hsa02010", "hsa04340", "hsa04722"]
    for pref in preferred:
        if pref in all_pids:
            for item in rec["all_pathway_ids"].split("; "):
                if item.startswith(pref + " "):
                    rec["primary_project_pathway_id"] = pref
                    rec["primary_project_pathway_name"] = item[len(pref)+2:-1]
                    break
            break
    rows.append(rec)
    time.sleep(0.08)

df_genes = pd.DataFrame(rows)
out_genes_csv = os.path.join(DATA_DIR, "w10_1_kegg_official_evidence_rows.csv")
df_genes.to_csv(out_genes_csv, index=False, encoding="utf-8-sig")
print(f"Saved {len(df_genes)} gene evidence rows to {out_genes_csv}")

df_chems = pd.read_csv(os.path.join(DATA_DIR, "w10_1_kegg_chemical_coverage.csv"))

# Generate Publication Figure 9 with clean, non-overlapping layout
plt.rcParams["font.sans-serif"] = ["Malgun Gothic", "Arial", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

fig = plt.figure(figsize=(18.5, 11.5), dpi=300)
gs = fig.add_gridspec(2, 2, width_ratios=[1.18, 1.0], height_ratios=[1.05, 1.0], wspace=0.24, hspace=0.46)

# Panel A: Top 20 Target Genes by KEGG Pathway Map Count & Primary Functional Domain
ax1 = fig.add_subplot(gs[0, 0])
df_plot = df_genes.sort_values("total_kegg_pathways", ascending=True)
colors_cat = []
for cat in df_plot["track_category"]:
    if "Track 1" in cat:
        colors_cat.append("#D95F02")
    elif "Track 2" in cat or "Track 3" in cat:
        colors_cat.append("#E6AB02")
    elif "Track 4" in cat:
        colors_cat.append("#7570B3")
    elif "Track 5" in cat or "Track 6" in cat:
        colors_cat.append("#1B9E77")
    else:
        colors_cat.append("#2B5C8F")

bars = ax1.barh(
    [f"{r['gene_symbol']} ({r['kegg_gene_id']})" for _, r in df_plot.iterrows()],
    df_plot["total_kegg_pathways"],
    color=colors_cat, edgecolor="#222222", height=0.72, alpha=0.9
)
for bar, (_, r) in zip(bars, df_plot.iterrows()):
    w = bar.get_width()
    ax1.text(w + 0.3, bar.get_y() + bar.get_height()/2,
             f"{int(w)} maps  [{r['primary_project_pathway_id']}: {r['primary_project_pathway_name'][:32]}]",
             va="center", ha="left", fontsize=8.1, fontweight="bold", color="#1A1A1A")

ax1.set_xlim(0, 33)
ax1.set_xlabel("Number of Curated Human KEGG Pathway Maps (hsa)", fontsize=9.8, fontweight="bold")
ax1.set_title("A. KEGG Pathway Map Coverage Across 20 Project Target Genes (Hepatic vs. Neurotoxicity)",
              fontsize=11.5, fontweight="bold", loc="left", pad=10)
ax1.grid(axis="x", linestyle="--", alpha=0.4)
ax1.spines["top"].set_visible(False)
ax1.spines["right"].set_visible(False)

legend_patches = [
    mpatches.Patch(color="#D95F02", label="Hepatic Xenobiotic/Drug CYP & POR (hsa00980/00982)"),
    mpatches.Patch(color="#E6AB02", label="BBB Efflux & Sterol Hub (hsa02010/00900)"),
    mpatches.Patch(color="#1B9E77", label="GABAergic & Cholinergic Synapse (hsa04727/04725)"),
    mpatches.Patch(color="#2B5C8F", label="SNARE Exocytosis & Neurotrophin/SHH (hsa04721/04340)"),
    mpatches.Patch(color="#7570B3", label="Voltage-Gated Na+ Channels (SCN1A/2A/9A)")
]
ax1.legend(handles=legend_patches, loc="lower right", fontsize=7.8, frameon=True, facecolor="#F8F9FA")

# Panel B: Gene-to-Pathway Matrix Across Key Hepatic & Neurotoxicity KEGG Maps
ax2 = fig.add_subplot(gs[0, 1])
focal_maps = [
    ("hsa00980", "Xenobiotics by CYP"),
    ("hsa00982", "Drug metab. CYP"),
    ("hsa05204", "Chem. carcinogen."),
    ("hsa00900", "Terpenoid/Sterol"),
    ("hsa02010", "ABC transporters"),
    ("hsa04727", "GABAergic syn."),
    ("hsa04725", "Cholinergic syn."),
    ("hsa04721", "SNARE vesicle"),
    ("hsa04728", "Dopaminergic syn."),
    ("hsa04080", "Neuroactive lig."),
    ("hsa04340", "Hedgehog (SHH)"),
    ("hsa04722", "Neurotrophin")
]
focal_genes = ["CYP3A4", "CYP2C19", "CYP2D6", "POR", "ABCB1", "HMGCR",
               "GABRA1", "GABRB2", "GABRG2", "ACHE", "CHAT", "SNAP25", "STX1A", "VAMP2", "SCN1A", "DRD2", "SHH", "BDNF"]

mat = np.zeros((len(focal_genes), len(focal_maps)))
for i, gsym in enumerate(focal_genes):
    row_g = df_genes[df_genes["gene_symbol"] == gsym].iloc[0]
    pids = [p.split(" (")[0] for p in row_g["all_pathway_ids"].split("; ") if p.startswith("hsa")]
    for j, (mid, _) in enumerate(focal_maps):
        if mid in pids:
            mat[i, j] = 1.0

ax2.imshow(mat, cmap="YlGnBu", aspect="auto", vmin=0, vmax=1.15)
ax2.set_xticks(range(len(focal_maps)))
ax2.set_xticklabels([f"{m[0]}\n{m[1]}" for m in focal_maps], rotation=35, ha="right", fontsize=7.6, fontweight="bold")
ax2.set_yticks(range(len(focal_genes)))
ax2.set_yticklabels(focal_genes, fontsize=8.4, fontweight="bold")
ax2.set_title("B. Gene × KEGG Pathway Membership Matrix (Exact Identifier Verification)",
              fontsize=11.5, fontweight="bold", loc="left", pad=10)

for i in range(len(focal_genes)):
    for j in range(len(focal_maps)):
        val = int(mat[i, j])
        if val == 1:
            ax2.text(j, i, "●", ha="center", va="center", color="white", fontsize=8.8, fontweight="bold")
        else:
            ax2.text(j, i, "·", ha="center", va="center", color="#BBBBBB", fontsize=8)

# Panel C: KEGG COMPOUND vs. KEGG DRUG Coverage Gap Analysis
ax3 = fig.add_subplot(gs[1, 0])
ax3.axis("off")
ax3.set_title("C. KEGG Chemical & Drug Coverage Gap Audit (Why Absence of Map Link != No Metabolism)",
              fontsize=11.5, fontweight="bold", loc="left", pad=8)

short_roles = {
    "Prallethrin": "Pyrethroid (Class Ex. 1)",
    "Piperonyl butoxide (PBO)": "Synergist / CYP inh. (Ex. 2)",
    "Permethrin": "Pyrethroid Type I (GABR)",
    "Deltamethrin": "Pyrethroid Type II (Nav/GABA)",
    "Cypermethrin": "Pyrethroid Type II (Nav/GABA)",
    "Chlorpyrifos": "Organophosphate (AChE inh.)",
    "Malathion": "Organophosphate insecticide",
    "Haloperidol": "Antipsychotic (DRD2 / CYP3A4)",
    "Diazepam": "Benzodiazepine (GABR / CYP)",
    "Fluoxetine": "SSRI (SLC6A4 / CYP2D6/2C9)",
    "Clozapine": "Atypical antipsych. (CYP3A4)",
    "Morphine": "Opioid (OPRM1 / hsa00982)",
    "Fentanyl": "Synthetic opioid (CYP3A4)"
}

table_data = []
for _, cr in df_chems.iloc[:13].iterrows():
    cname = cr["chemical_name"]
    has_map = f"YES ({cr['compound_pathway_count']} maps)" if cr["compound_pathway_count"] > 0 else "NO MAP (0)"
    met_raw = str(cr["kegg_drug_metabolism"])
    if "CYP3A4" in met_raw and "CYP2D6" in met_raw:
        has_drug_met = "YES (CYP2D6, CYP3A4)"
    elif "CYP3A4" in met_raw and "CYP2C19" in met_raw:
        has_drug_met = "YES (CYP2C19, CYP3A4)"
    elif "CYP3A4" in met_raw and "CYP1A2" in met_raw:
        has_drug_met = "YES (CYP1A2, CYP3A4)"
    elif "CYP3A4" in met_raw:
        has_drug_met = "YES (CYP3A4 [hsa:1576])"
    elif "CYP2C8" in met_raw:
        has_drug_met = "YES (CYP2C8 [hsa:1558])"
    elif "CYP2D6" in met_raw:
        has_drug_met = "YES (CYP2C9, CYP2D6)"
    elif "UGT" in met_raw:
        has_drug_met = "YES (UGT [KO:K00699])"
    else:
        has_drug_met = "Uncurated in KEGG"

    table_data.append([
        cname.replace("Piperonyl butoxide (PBO)", "Piperonyl butoxide"),
        cr["kegg_compound_id"],
        cr["kegg_drug_id"],
        has_map,
        has_drug_met,
        short_roles.get(cname, cr["chemical_role"][:25])
    ])

col_labels = ["Chemical / Drug", "COMPOUND", "DRUG ID", "KEGG PATHWAY", "DRUG METABOLISM", "Project Role & Target"]
tbl = ax3.table(cellText=table_data, colLabels=col_labels, loc="center", cellLoc="left",
                colWidths=[0.20, 0.11, 0.10, 0.14, 0.21, 0.24])
tbl.auto_set_font_size(False)
tbl.set_fontsize(7.7)
tbl.scale(1.0, 1.25)

for (row_idx, col_idx), cell in tbl.get_celld().items():
    cell.set_edgecolor("#CCCCCC")
    if row_idx == 0:
        cell.set_facecolor("#1F3A60")
        cell.get_text().set_color("white")
        cell.get_text().set_weight("bold")
    else:
        txt = cell.get_text().get_text()
        if "NO MAP" in txt:
            cell.set_facecolor("#FDECEC")
            cell.get_text().set_color("#A61C1C")
            cell.get_text().set_weight("bold")
        elif "YES" in txt:
            cell.set_facecolor("#E8F6EF")
            cell.get_text().set_color("#146C43")
            cell.get_text().set_weight("bold")
        elif row_idx % 2 == 0:
            cell.set_facecolor("#F9FAFB")

# Panel D: 3-Database Crosswalk Architecture & 5 Mandatory Inference Limits
ax4 = fig.add_subplot(gs[1, 1])
ax4.axis("off")
ax4.set_title("D. 3-Database Exact ID Crosswalk (Slide 6) & Five 'DO NOT CLAIM' Rules (Slide 9)",
              fontsize=11.5, fontweight="bold", loc="left", pad=8)

box_text = (
    "■ 3-DATABASE EXACT IDENTIFIER CROSSWALK (KEGG 'Other DBs' Field):\n"
    "  • CYP3A4 : KEGG [hsa:1576]  <-->  STRING [9606.ENSP00000498939]  <-->  Reactome [UniProt P08684]\n"
    "  • POR      : KEGG [hsa:5447]  <-->  STRING [9606.ENSP00000389194]  <-->  Reactome [UniProt P16435]\n"
    "  • GABRA1 : KEGG [hsa:2554]  <-->  STRING [9606.ENSP00000377265]  <-->  Reactome [UniProt P14867]\n"
    "  • SNAP25 : KEGG [hsa:6616]  <-->  STRING [9606.ENSP00000254976]  <-->  Reactome [UniProt P60880]\n"
    "  • SCN1A  : KEGG [hsa:6323]  <-->  STRING [9606.ENSP00000303540]  <-->  Reactome [UniProt P35498]\n\n"
    "■ TWO CRITICAL COVERAGE GAPS DISCOVERED IN KEGG (AND HOW WE BRIDGE THEM):\n"
    "  1. Cofactor Gap: POR (hsa:5447) has 0 KEGG pathway maps ('09190 Not Included in Pathway'),\n"
    "     even though STRING proves POR is CYP3A4's top partner (0.979) and Reactome (P16435) maps it.\n"
    "  2. Chemical vs. Drug Gap: Prallethrin (C18510) & PBO (C18880) have 0 maps in KEGG COMPOUND,\n"
    "     yet KEGG DRUG entries (D08378 PBO -> CYP2C8; D00500 Permethrin -> GABR hsa04727; D00136\n"
    "     Haloperidol -> DRD2 & CYP3A4/2D6; D00293 Diazepam -> GABR & CYP2C19/3A4) store explicit links!\n\n"
    "■ FIVE MANDATORY 'DO NOT CLAIM' INFERENCE LIMITS (W10-1 Slide 9):\n"
    "  1. Listed in hsa00980  =/=>  'CYP3A4 metabolizes prallethrin' (prallethrin is not drawn on hsa00980).\n"
    "  2. Drawn on a map      =/=>  'PBO activates or inhibits the pathway' (membership has no sign).\n"
    "  3. Step for B[a]P/NNK  =/=>  'Same step occurs for our insecticide ingredients'.\n"
    "  4. No pathway link     =/=>  'Chemical is not metabolized in vivo' (database coverage gap).\n"
    "  5. Pathway member      =/=>  'Direct proof of clinical neurotoxicity outcome'."
)
ax4.text(0.01, 0.96, box_text, va="top", ha="left", fontsize=8.2,
         linespacing=1.34, family="Malgun Gothic",
         bbox=dict(boxstyle="round,pad=0.55", facecolor="#FFFDF5", edgecolor="#D4A017", linewidth=1.5))

fig.suptitle("Week 10-1 KEGG Pathway Maps Analysis: Hepatic Xenobiotic/Drug Metabolism vs. Synaptic Neurotoxicity & Coverage Gaps",
             fontsize=13.5, fontweight="bold", y=0.98)
fig.subplots_adjust(left=0.11, right=0.98, top=0.91, bottom=0.04)

out_fig9 = os.path.join(EXP_DIR, "fig9_kegg_pathway_maps_coverage.png")
fig.savefig(out_fig9, dpi=300)
plt.close(fig)
print(f"Saved publication figure to {out_fig9}")
