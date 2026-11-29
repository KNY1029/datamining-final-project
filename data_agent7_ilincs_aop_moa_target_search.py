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

API_META = "http://www.ilincs.org/api/SignatureMeta"
API_DL = "http://www.ilincs.org/api/ilincsR/downloadSignature"

print("=== [AGENT 7: iLINCS Search by AOP-Wiki MIE/KE, Pharmacological Mechanism (MoA), and Target Genes] ===")

# 1. Systematic Query Table: Chemical Name (0 hits) -> AOP-Wiki MIE/KE -> iLINCS Mechanism / Target / Knockdown
search_definitions = [
    {
        "aop_id_and_event": "AOP 442 | MIE 1353 & KE 1977 (VGSC Binding & Na+ Gating)",
        "unmatched_chemical_class": "Pyrethroids (Permethrin, Deltamethrin, Prallethrin: 0 by name)",
        "ilincs_search_mode": "Mechanism (integratedMoas)",
        "query_term": "sodium channel",
        "field": "integratedMoas",
        "exact": False,
        "key_exemplar_sig": "LINCSCP_260163 (Carbamazepine, NEU) & LINCSCP_262049 (Mexiletine, NPC)"
    },
    {
        "aop_id_and_event": "AOP 442 | MIE 1353 (Voltage-Gated Na+ Channel Alpha Subunits)",
        "unmatched_chemical_class": "Pyrethroids (VGSC Target Family)",
        "ilincs_search_mode": "Target Gene (GeneTargets)",
        "query_term": "SCN",
        "field": "GeneTargets",
        "exact": False,
        "key_exemplar_sig": "LINCSCP_21478 (Mexiletine, HEPG2, SCN1A-11A) & LINCSCP_259636 (NEU)"
    },
    {
        "aop_id_and_event": "AOP 442 | MIE 1353 (Direct Genetic Perturbation of Na+ Channel)",
        "unmatched_chemical_class": "Pyrethroids (Genetic Target Proxy)",
        "ilincs_search_mode": "Consensus Gene Knockdown (LIB_6)",
        "query_term": "SCN9A",
        "field": "treatment",
        "exact": True,
        "key_exemplar_sig": "LINCSKD_17083 (SCN9A KD, HEPG2) & LINCSKD_10861 (SCN9A KD, HA1E)"
    },
    {
        "aop_id_and_event": "AOP 10 | MIE (Ionotropic GABA-A Receptor / Cl- Channel Blockade)",
        "unmatched_chemical_class": "Type II Pyrethroid (Deltamethrin) + Benzodiazepine (Diazepam)",
        "ilincs_search_mode": "Mechanism (integratedMoas)",
        "query_term": "GABA",
        "field": "integratedMoas",
        "exact": False,
        "key_exemplar_sig": "LINCSCP_262037 (Fipronil, NPC) & LINCSCP_219075 (Fipronil, HEPG2)"
    },
    {
        "aop_id_and_event": "AOP 10 | MIE (GABA-A Receptor Subunits GABRA1-6)",
        "unmatched_chemical_class": "Deltamethrin + Diazepam Shared Receptor Complex",
        "ilincs_search_mode": "Target Gene (GeneTargets)",
        "query_term": "GABRA",
        "field": "GeneTargets",
        "exact": False,
        "key_exemplar_sig": "LINCSCP_40970 (CI-218872, NEU, GABRA1) & LINCSCP_11209 (Propofol, GABRA1-6)"
    },
    {
        "aop_id_and_event": "AOP 10 | MIE (Direct Genetic Knockdown of GABRA1)",
        "unmatched_chemical_class": "GABA-A Subunit Loss-of-Function Proxy",
        "ilincs_search_mode": "Consensus Gene Knockdown (LIB_6)",
        "query_term": "GABRA1",
        "field": "treatment",
        "exact": True,
        "key_exemplar_sig": "LINCSKD_1130 (GABRA1 KD, A375) & LINCSKD_14287 (GABRA1 KD, HEKTE)"
    },
    {
        "aop_id_and_event": "AOP 16 | MIE 12 (Acetylcholinesterase [AChE] Inhibition)",
        "unmatched_chemical_class": "Organophosphates (Malathion, Chlorpyrifos: 0 in L1000 by name)",
        "ilincs_search_mode": "Mechanism (integratedMoas)",
        "query_term": "cholinesterase",
        "field": "integratedMoas",
        "exact": False,
        "key_exemplar_sig": "LINCSCP_262156 (Temefos OP insecticide, NPC) & LINCSCP_11448 (Carbofuran, ASC)"
    },
    {
        "aop_id_and_event": "AOP 16 | MIE 12 (ACHE Target Gene)",
        "unmatched_chemical_class": "Organophosphates & Antidote Target",
        "ilincs_search_mode": "Target Gene (GeneTargets)",
        "query_term": "ACHE",
        "field": "GeneTargets",
        "exact": False,
        "key_exemplar_sig": "LINCSCP_21506 (Desoxypeganine, HEPG2, ACHE) & Physostigmine / Neostigmine"
    },
    {
        "aop_id_and_event": "Metabolic Synergism | MIE (Cytochrome P450 Inhibition)",
        "unmatched_chemical_class": "Synergist (Piperonyl Butoxide [PBO]: 0 by name)",
        "ilincs_search_mode": "Mechanism (integratedMoas)",
        "query_term": "Cytochrome P450",
        "field": "integratedMoas",
        "exact": False,
        "key_exemplar_sig": "LINCSCP_21541 (HEPG2, targets ABCB1|CYP3A4|CYP51A1) & LINCSCP_22551 (HEPG2, CYP2C19|CYP3A4)"
    },
    {
        "aop_id_and_event": "Metabolic Synergism | ER Electron Transfer Hub (POR)",
        "unmatched_chemical_class": "PBO / Drug / Sterol Shared Redox Bottleneck",
        "ilincs_search_mode": "Consensus Gene Knockdown (LIB_6)",
        "query_term": "POR",
        "field": "treatment",
        "exact": True,
        "key_exemplar_sig": "LINCSKD_16728 (POR KD in HEPG2 liver cells)"
    },
    {
        "aop_id_and_event": "Efflux Barrier | MIE (P-glycoprotein / ABCB1 Blockade & KD)",
        "unmatched_chemical_class": "PBO + Deltamethrin + Haloperidol/Clozapine Efflux Collision",
        "ilincs_search_mode": "Target Gene + Knockdown (LIB_5 & LIB_6)",
        "query_term": "ABCB1",
        "field": "GeneTargets",
        "exact": False,
        "key_exemplar_sig": "LINCSKD_14540 (ABCB1 KD in HEPG2) & LINCSCP_108941 (Zosuquidar)"
    },
    {
        "aop_id_and_event": "Hepatic Sterol Axis | Rate-Limiting Enzyme (HMGCR)",
        "unmatched_chemical_class": "Haloperidol (LINCSCP_22231) + Deltamethrin Sterol Convergence",
        "ilincs_search_mode": "Target Gene + Knockdown (LIB_5 & LIB_6)",
        "query_term": "HMGCR",
        "field": "GeneTargets",
        "exact": False,
        "key_exemplar_sig": "LINCSKD_15789 (HMGCR KD in HEPG2) & 483 HMGCR Inhibitor Signatures"
    },
    {
        "aop_id_and_event": "AOP 442 KE 2005 & KE 758 | Neurotransmission & Plasticity (SHH / BDNF)",
        "unmatched_chemical_class": "GEO GSE153017 Pyrethroid+PBO Cortical Hub & Synaptic Target",
        "ilincs_search_mode": "Consensus Gene Knockdown (LIB_6)",
        "query_term": "SHH",
        "field": "treatment",
        "exact": True,
        "key_exemplar_sig": "LINCSKD_17132 (SHH KD in HEPG2) & LINCSKD_29282 (BDNF KD in SHSY5Y)"
    }
]

summary_rows = []
for item in search_definitions:
    field = item["field"]
    pat = item["query_term"]
    where_clause = {field: pat} if item["exact"] else {field: {"like": f"%{pat}%"}}
    r = requests.get(API_META, params={"filter": json.dumps({"where": where_clause, "limit": 2500})}, timeout=30)
    rows = r.json() if r.status_code == 200 else []
    l1000_cp = sum(1 for x in rows if x.get("libraryid") == "LIB_5")
    l1000_kd = sum(1 for x in rows if x.get("libraryid") in ("LIB_6", "LIB_11"))
    cmap_dm = sum(1 for x in rows if x.get("libraryid") in ("LIB_2", "LIB_12", "LIB_10"))
    hepg2_cnt = sum(1 for x in rows if (x.get("cellline") or "").upper() == "HEPG2")
    neuro_cnt = sum(1 for x in rows if (x.get("cellline") or "").upper() in ("NEU", "NPC", "SHSY5Y"))

    summary_rows.append({
        "aop_id_and_event": item["aop_id_and_event"],
        "unmatched_chemical_class": item["unmatched_chemical_class"],
        "ilincs_search_mode": item["ilincs_search_mode"],
        "query_term": pat,
        "total_ilincs_signatures": len(rows),
        "l1000_compound_sigs_LIB5": l1000_cp,
        "l1000_genetic_kd_oe_LIB6_11": l1000_kd,
        "cmap_drugmatrix_other": cmap_dm,
        "hepg2_liver_sigs": hepg2_cnt,
        "neural_NEU_NPC_SHSY5Y_sigs": neuro_cnt,
        "key_exemplar_signatures": item["key_exemplar_sig"]
    })
    print(f"  {item['aop_id_and_event']:<58} | Mode={item['ilincs_search_mode']:<32} | Total={len(rows):>4} (HEPG2={hepg2_cnt}, Neural={neuro_cnt})")

df_summary = pd.DataFrame(summary_rows)
df_summary.to_csv(os.path.join(DATA_DIR, "w10_ilincs_aop_moa_target_signatures.csv"), index=False, encoding="utf-8")
df_summary.to_csv(os.path.join(EXP_DIR, "w10_ilincs_aop_moa_target_signatures.csv"), index=False, encoding="utf-8")

# 2. Download actual differential expression profiles for 6 key AOP/MoA/Target exemplar signatures
exemplar_sigs = [
    ("LINCSCP_260163", "AOP 442 MIE 1353: VGSC Blocker (Carbamazepine in NEU Human Neurons)"),
    ("LINCSCP_262037", "AOP 10 MIE: GABA-Gated Cl- Channel Blocker (Fipronil Insecticide in NPC)"),
    ("LINCSCP_262156", "AOP 16 MIE 12: Cholinesterase Inhibitor (Temefos OP Insecticide in NPC)"),
    ("LINCSCP_21541",  "CYP3A4 / ABCB1 / CYP51A1 Inhibitor (Erythromycin in HEPG2 Liver Cells)"),
    ("LINCSKD_16728",  "ER Redox Bridge Hub Knockdown (POR Consensus Knockdown in HEPG2)"),
    ("LINCSKD_14540",  "Efflux Pump Knockdown (ABCB1 Consensus Knockdown in HEPG2)")
]

deg_summary = []
for sig_id, desc in exemplar_sigs:
    try:
        r_dl = requests.post(API_DL, json={"sigID": [sig_id], "display": True}, timeout=25)
        if r_dl.status_code == 200:
            payload = r_dl.json()
            sig_rows = payload.get("data", {}).get("signature", [])
            if sig_rows:
                df_s = pd.DataFrame(sig_rows)
                pcol = "Significance_pvalue" if "Significance_pvalue" in df_s.columns else "PValue"
                vcol = "Value_LogDiffExp" if "Value_LogDiffExp" in df_s.columns else "logDiffExp"
                gcol = "Name_GeneSymbol" if "Name_GeneSymbol" in df_s.columns else "geneSymbol"
                df_s[pcol] = pd.to_numeric(df_s[pcol], errors="coerce")
                df_s[vcol] = pd.to_numeric(df_s[vcol], errors="coerce")
                df_sig = df_s[df_s[pcol] < 0.01].sort_values(by=pcol)
                up_df = df_sig[df_sig[vcol] > 0]
                dn_df = df_sig[df_sig[vcol] < 0]
                top_up = ", ".join(f"{r[gcol]} ({r[vcol]:+.2f})" for _, r in up_df.head(5).iterrows())
                top_dn = ", ".join(f"{r[gcol]} ({r[vcol]:+.2f})" for _, r in dn_df.head(5).iterrows())
                deg_summary.append({
                    "signature_id": sig_id,
                    "aop_or_target_role": desc,
                    "measured_genes": len(df_s),
                    "sig_genes_p_lt_0_01": len(df_sig),
                    "up_genes_p_lt_0_01": len(up_df),
                    "down_genes_p_lt_0_01": len(dn_df),
                    "top_up_regulated_genes": top_up,
                    "top_down_regulated_genes": top_dn
                })
                print(f"  [Downloaded {sig_id}] total={len(df_s)} | p<0.01={len(df_sig)} (Up={len(up_df)}, Down={len(dn_df)}) | Top Up: {top_up}")
    except Exception as e:
        print(f"  Error downloading {sig_id}: {e}")

df_degs = pd.DataFrame(deg_summary)
df_degs.to_csv(os.path.join(EXP_DIR, "w10_aop_exemplar_signature_degs.csv"), index=False, encoding="utf-8")
df_degs.to_csv(os.path.join(DATA_DIR, "w10_aop_exemplar_signature_degs.csv"), index=False, encoding="utf-8")
