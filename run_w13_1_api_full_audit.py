import os
import sys
import json
import urllib.request
import urllib.parse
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

HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) DataMiningProject/1.0"}

def ct_get_json(url):
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=15) as resp:
        return json.loads(resp.read().decode("utf-8"))

def extract_study_row(st, query_term):
    ps = st.get("protocolSection", {})
    id_mod = ps.get("identificationModule", {})
    stat_mod = ps.get("statusModule", {})
    spon_mod = ps.get("sponsorCollaboratorsModule", {})
    cond_mod = ps.get("conditionsModule", {})
    des_mod = ps.get("designModule", {})
    arms_mod = ps.get("armsInterventionsModule", {})
    elig_mod = ps.get("eligibilityModule", {})
    out_mod = ps.get("outcomesModule", {})

    nct_id = id_mod.get("nctId", "")
    title = id_mod.get("briefTitle", "")
    sponsor = spon_mod.get("leadSponsor", {}).get("name", "")
    status = stat_mod.get("overallStatus", "")
    has_results = st.get("hasResults", False)
    conditions = "; ".join(cond_mod.get("conditions", []))
    enrollment = des_mod.get("enrollmentInfo", {}).get("count", "")
    study_type = des_mod.get("studyType", "")
    alloc = des_mod.get("designInfo", {}).get("allocation", "N/A")
    model = des_mod.get("designInfo", {}).get("interventionModel", "N/A")

    interventions = [f"{i.get('type', '')}: {i.get('name', '')}" for i in arms_mod.get("interventions", [])]
    int_str = "; ".join(interventions)
    prim_outcomes = [o.get("measure", "") for o in out_mod.get("primaryOutcomes", [])]
    out_str = "; ".join(prim_outcomes[:2])
    min_age = elig_mod.get("minimumAge", "All")
    max_age = elig_mod.get("maximumAge", "All")

    # Classify study according to W13-1 Slide 4 & Slide 11 rules
    cond_lower = (conditions + " " + title + " " + int_str).lower()
    if query_term == "prallethrin" and "prallethrin" not in int_str.lower():
        category = "DROP: Text-Match Only (No Prallethrin Arm)"
        neuro_measured = "No (ED discharge study)"
    elif "lice" in cond_lower or "pedicul" in cond_lower:
        category = "Context: Topical Head Lice (Pediculicide)"
        neuro_measured = "No (Eradication of lice / local skin safety)"
    elif "malaria" in cond_lower or "mosquito" in cond_lower or "vector" in cond_lower or "net" in cond_lower or "llin" in cond_lower:
        category = "Context: Malaria / Vector Control (PBO Bed Net)"
        neuro_measured = "No (Malaria prevalence / mosquito mortality)"
    else:
        category = "Other Context"
        neuro_measured = "No"

    return {
        "query_intervention": query_term,
        "nct_id": nct_id,
        "brief_title": title,
        "lead_sponsor": sponsor,
        "overall_status": status,
        "has_results": has_results,
        "enrollment": enrollment,
        "conditions": conditions,
        "interventions_in_arms": int_str,
        "study_design": f"{study_type} ({alloc}, {model})",
        "eligibility_ages": f"{min_age} to {max_age}",
        "primary_outcomes": out_str,
        "measures_human_neurotoxicity": neuro_measured,
        "w13_1_screening_category": category,
        "api_v2_url": f"https://clinicaltrials.gov/api/v2/studies/{nct_id}",
        "access_date": "2026-11-18"
    }

all_rows = []
for q_term in ["piperonyl butoxide", "prallethrin"]:
    url = f"https://clinicaltrials.gov/api/v2/studies?query.intr={urllib.parse.quote(q_term)}&countTotal=true&pageSize=50"
    res = ct_get_json(url)
    print(f"Query '{q_term}' -> totalCount = {res.get('totalCount')}")
    for st in res.get("studies", []):
        all_rows.append(extract_study_row(st, q_term))

df_all = pd.DataFrame(all_rows)
out_all_csv = os.path.join(DATA_DIR, "w13_1_clinicaltrials_pbo_prallethrin_all_studies.csv")
df_all.to_csv(out_all_csv, index=False, encoding="utf-8-sig")
print(f"Saved all {len(df_all)} PBO & Prallethrin studies to {out_all_csv}")

# Also query across 10 project chemicals to get exact breakdown of total vs hasResults=True
comp_chems = [
    ("Prallethrin", "prallethrin", "Insecticide (Pyrethroid)"),
    ("Piperonyl butoxide", "piperonyl butoxide", "Synergist (CYP Inhibitor)"),
    ("Chlorpyrifos", "chlorpyrifos", "Insecticide (Organophosphate)"),
    ("Malathion", "malathion", "Insecticide (OP / Lice)"),
    ("Deltamethrin", "deltamethrin", "Insecticide (Pyrethroid Net)"),
    ("Permethrin", "permethrin", "Insecticide (Scabies / Net)"),
    ("Flumazenil", "flumazenil", "INCB Antidote (GABA-A)"),
    ("Diazepam", "diazepam", "INCB Sedative (GABA-A)"),
    ("Haloperidol", "haloperidol", "Antipsychotic (DRD2)"),
    ("Naloxone", "naloxone", "INCB Antidote (OPRM1)"),
    ("Fentanyl", "fentanyl", "INCB Opioid (OPRM1)")
]

chem_stats = []
for label, q_str, ctype in comp_chems:
    u_all = f"https://clinicaltrials.gov/api/v2/studies?query.intr={urllib.parse.quote(q_str)}&countTotal=true&pageSize=1"
    u_res = f"https://clinicaltrials.gov/api/v2/studies?query.intr={urllib.parse.quote(q_str)}&aggFilters=results:with&countTotal=true&pageSize=1"
    tot = ct_get_json(u_all).get("totalCount", 0)
    w_res = ct_get_json(u_res).get("totalCount", 0)
    chem_stats.append({
        "chemical": label,
        "type": ctype,
        "total_studies": tot,
        "with_results": w_res,
        "without_results": tot - w_res
    })

df_cstats = pd.DataFrame(chem_stats)
out_cstats_csv = os.path.join(DATA_DIR, "w13_1_clinicaltrials_intervention_counts.csv")
df_cstats.to_csv(out_cstats_csv, index=False, encoding="utf-8-sig")

# Generate Publication Figure 12: ClinicalTrials.gov API v2 Full Audit
plt.rcParams["font.sans-serif"] = ["Malgun Gothic", "Arial", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

fig = plt.figure(figsize=(18.5, 11.5), dpi=300)
gs = fig.add_gridspec(2, 2, width_ratios=[1.22, 1.0], height_ratios=[1.12, 1.0], wspace=0.22, hspace=0.38)

# Panel A: All 13 Studies Returned by API v2 for PBO (12) + Prallethrin (1)
ax1 = fig.add_subplot(gs[0, 0])
ax1.axis("off")
ax1.set_title("A. ClinicalTrials.gov API v2 Full Audit of PBO (12 Hits) & Prallethrin (1 Hit)",
              fontsize=11.5, fontweight="bold", loc="left", pad=8)

tbl_a_data = []
for _, r in df_all.iterrows():
    short_cond = r["conditions"].split(";")[0][:24]
    short_out = r["primary_outcomes"].split(";")[0][:30]
    cat_short = (
        "DROP (Text-Match Only)" if "DROP" in r["w13_1_screening_category"]
        else ("Head Lice Topical" if "Lice" in r["w13_1_screening_category"] else "Malaria / Vector Net")
    )
    tbl_a_data.append([
        r["nct_id"],
        r["query_intervention"].replace("piperonyl butoxide", "PBO"),
        r["overall_status"],
        str(r["has_results"]),
        str(r["enrollment"]),
        short_cond,
        cat_short,
        "NO (0)"
    ])

col_labels_a = ["NCT ID", "Query", "Status", "hasResults", "Enroll.", "Condition", "Screening Category", "Neurotox?"]
tbl_a = ax1.table(cellText=tbl_a_data, colLabels=col_labels_a, loc="center", cellLoc="left",
                  colWidths=[0.13, 0.09, 0.13, 0.09, 0.08, 0.19, 0.20, 0.09])
tbl_a.auto_set_font_size(False)
tbl_a.set_fontsize(7.3)
tbl_a.scale(1.0, 1.24)

for (r_idx, c_idx), cell in tbl_a.get_celld().items():
    cell.set_edgecolor("#CCCCCC")
    if r_idx == 0:
        cell.set_facecolor("#1B365D")
        cell.get_text().set_color("white")
        cell.get_text().set_weight("bold")
    else:
        row_txt = tbl_a_data[r_idx - 1]
        if row_txt[0] == "NCT02288637":
            cell.set_facecolor("#FEF9E7")
            if c_idx in (0, 6):
                cell.get_text().set_weight("bold")
                cell.get_text().set_color("#B7950B")
        elif "DROP" in row_txt[6]:
            cell.set_facecolor("#FDEDEC")
            if c_idx in (0, 6):
                cell.get_text().set_weight("bold")
                cell.get_text().set_color("#922B21")
        elif row_txt[3] == "True":
            cell.set_facecolor("#E8F8F5")
            if c_idx == 3:
                cell.get_text().set_weight("bold")
                cell.get_text().set_color("#0E6251")
        elif r_idx % 2 == 0:
            cell.set_facecolor("#F9FAFB")

# Panel B: Worked Example NCT02288637 2x2 Factorial Design & API v2 JSON Breakdown
ax2 = fig.add_subplot(gs[0, 1])
ax2.axis("off")
ax2.set_title("B. Worked Example NCT02288637 (LSHTM Tanzania Trial) via API v2 JSON",
              fontsize=11.5, fontweight="bold", loc="left", pad=8)

nct_box_text = (
    "■ API v2 ENDPOINT: GET https://clinicaltrials.gov/api/v2/studies/NCT02288637\n"
    "  • briefTitle      : Evaluation of the Combination of PBO LLINs and IRS in Tanzania\n"
    "  • leadSponsor     : London School of Hygiene and Tropical Medicine (LSHTM)\n"
    "  • overallStatus   : COMPLETED (2014-09 to 2018-04)  |  hasResults : false (No Results Posted!)\n"
    "  • enrollment      : 3,840 (Actual; 48 clusters/villages in Muleba, Tanzania)\n"
    "  • eligibility     : Households with children aged 6 months to 14 years (healthyVolunteers: true)\n\n"
    "■ 2 × 2 FACTORIAL TRIAL ARMS (Slide 6):\n"
    "  • Arm 1 (No Spray + Conventional Net) : Standard Permethrin LLIN (Olyset)\n"
    "  • Arm 2 (No Spray + PBO Net)          : PBO + Permethrin LLIN (Olyset Plus)\n"
    "  • Arm 3 (Indoor Spray + Conv. Net)    : Standard LLIN + Pirimiphos-methyl IRS\n"
    "  • Arm 4 (Indoor Spray + PBO Net)      : PBO LLIN (Olyset Plus) + Pirimiphos-methyl IRS\n"
    "  * Crucial Role Distinction: PBO is embedded in the bed-net fiber to inhibit mosquito CYP450s,\n"
    "    NOT administered systemically to humans to test human CYP3A4 or neurotoxicity!\n\n"
    "■ PRIMARY OUTCOMES MEASURED vs. NOT MEASURED (Slide 8):\n"
    "  • Primary 1 : Malaria infection prevalence in children aged 0.5–14 years (Rapid Diagnostic Test).\n"
    "  • Primary 2 : Entomological Inoculation Rate (EIR, mosquito malaria transmission).\n"
    "  • NOT Measured : ZERO human neurological, pharmacokinetic, or neurotoxicity endpoints!"
)
ax2.text(0.01, 0.97, nct_box_text, va="top", ha="left", fontsize=8.1,
         linespacing=1.34, family="Malgun Gothic",
         bbox=dict(boxstyle="round,pad=0.55", facecolor="#F4F6F9", edgecolor="#1B365D", linewidth=1.4))

# Panel C: Comparison of Registered Studies & Posted Results Across Insecticides vs. CNS/INCB Drugs
ax3 = fig.add_subplot(gs[1, 0])
y_pos = np.arange(len(df_cstats))
tot_vals = np.log10(df_cstats["total_studies"] + 1)
res_vals = np.log10(df_cstats["with_results"] + 1)

ax3.barh(y_pos + 0.18, tot_vals, height=0.35, color="#2B5C8F", edgecolor="#111111", label="Total Registered Studies (log10(N+1))")
ax3.barh(y_pos - 0.18, res_vals, height=0.35, color="#1B9E77", edgecolor="#111111", label="Studies with Posted Results (hasResults=true)")

ax3.set_yticks(y_pos)
ax3.set_yticklabels([f"{r['chemical']} ({r['type'].split(' ')[0]})" for _, r in df_cstats.iterrows()],
                    fontsize=8.3, fontweight="bold")
for idx, (_, r) in enumerate(df_cstats.iterrows()):
    w = np.log10(r["total_studies"] + 1)
    note_extra = " [Text match only -> 0 true!]" if r["chemical"] == "Prallethrin" else (
        " [11 Malaria net, 1 Lice]" if r["chemical"] == "Piperonyl butoxide" else ""
    )
    ax3.text(w + 0.06, idx,
             f"Total: {r['total_studies']}  |  hasResults=True: {r['with_results']}{note_extra}",
             va="center", ha="left", fontsize=7.9, fontweight="bold", color="#1A1A1A")

ax3.set_xlim(0, 4.4)
ax3.set_xlabel("log10(Number of ClinicalTrials.gov Studies + 1)", fontsize=9.8, fontweight="bold")
ax3.set_title("C. ClinicalTrials.gov Coverage: Insecticide Vector/Topical Trials vs. CNS/INCB Drug Trials",
              fontsize=11.5, fontweight="bold", loc="left", pad=10)
ax3.grid(axis="x", linestyle="--", alpha=0.4)
ax3.spines["top"].set_visible(False)
ax3.spines["right"].set_visible(False)
ax3.legend(loc="lower right", fontsize=8.2, frameon=True, facecolor="#F8F9FA")

# Panel D: Five Mandatory "DO NOT CLAIM" Rules for ClinicalTrials.gov Records (Slide 10)
ax4 = fig.add_subplot(gs[1, 1])
ax4.axis("off")
ax4.set_title("D. Five Mandatory 'DO NOT CLAIM' Inference Limits (W13-1 Slide 10)",
              fontsize=11.5, fontweight="bold", loc="left", pad=8)

rules_text = (
    "■ WHY CLINICALTRIALS.GOV CANNOT REPLACE MOLECULAR TOXICOGENOMICS:\n"
    "  • Intentional human systemic co-exposure trials for pesticide neurotoxicity are ethically\n"
    "    prohibited. Thus, pesticide records in ClinicalTrials.gov represent vector-control bed nets\n"
    "    (Olyset Plus) or topical head-lice/scabies treatments—NOT systemic neurotoxicity trials.\n\n"
    "■ FIVE MANDATORY 'DO NOT CLAIM' RULES (W13-1 Slide 10):\n"
    "  1. PBO bed-net arm exists       =/=>  'PBO is proven safe for human systemic exposure'.\n"
    "  2. overallStatus = COMPLETED    =/=>  'The trial found a positive or negative effect'\n"
    "                                         (NCT02288637 has hasResults = false!).\n"
    "  3. Malaria prevalence endpoint  =/=>  'Human neurotoxicity or CNS safety data'.\n"
    "  4. Search hit for Prallethrin   =/=>  'A clinical trial of prallethrin exists'\n"
    "                                         (NCT02533856 is an ED discharge text match only!).\n"
    "  5. 12 PBO studies in registry   =/=>  '12 human exposure/toxicity studies exist'\n"
    "                                         (11 are mosquito vector-control trials, 1 is head lice)."
)
ax4.text(0.01, 0.96, rules_text, va="top", ha="left", fontsize=8.3,
         linespacing=1.36, family="Malgun Gothic",
         bbox=dict(boxstyle="round,pad=0.55", facecolor="#FFFDF5", edgecolor="#D4A017", linewidth=1.5))

fig.suptitle("Week 13-1 ClinicalTrials.gov API v2 Analysis: Full Audit of PBO & Prallethrin Records vs. CNS/INCB Drugs",
             fontsize=13.5, fontweight="bold", y=0.98)
fig.subplots_adjust(left=0.12, right=0.98, top=0.91, bottom=0.05)

out_fig12 = os.path.join(EXP_DIR, "fig12_w13_1_clinicaltrials_api_audit.png")
fig.savefig(out_fig12, dpi=300)
plt.close(fig)
print(f"Saved publication figure to {out_fig12}")
