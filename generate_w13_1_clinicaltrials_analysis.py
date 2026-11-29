import os
import sys
import json
import urllib.request
import urllib.parse
import pandas as pd

sys.stdout.reconfigure(encoding='utf-8')

BASE_DIR = r"C:\Users\nahap\Desktop\2026\2-2\AI\데이터마이닝"
DATA_DIR = os.path.join(BASE_DIR, "data")
os.makedirs(DATA_DIR, exist_ok=True)

HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) DataMiningProject/1.0"}

def ct_get_json(url):
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=15) as resp:
        return json.loads(resp.read().decode("utf-8"))

def parse_nct_record(nct_id, query_ingredient, screening_decision, inference_limit):
    d = ct_get_json(f"https://clinicaltrials.gov/api/v2/studies/{nct_id}")
    ps = d.get("protocolSection", {})
    id_mod = ps.get("identificationModule", {})
    stat_mod = ps.get("statusModule", {})
    spon_mod = ps.get("sponsorCollaboratorsModule", {})
    des_mod = ps.get("designModule", {})
    arms_mod = ps.get("armsInterventionsModule", {})
    elig_mod = ps.get("eligibilityModule", {})
    out_mod = ps.get("outcomesModule", {})

    title = id_mod.get("briefTitle", "")
    sponsor = spon_mod.get("leadSponsor", {}).get("name", "")
    status = stat_mod.get("overallStatus", "")
    has_results = d.get("hasResults", False)
    start_date = stat_mod.get("startDateStruct", {}).get("date", "")
    comp_date = stat_mod.get("completionDateStruct", {}).get("date", "")
    enrollment = des_mod.get("enrollmentInfo", {}).get("count", "")
    study_type = des_mod.get("studyType", "")
    alloc = des_mod.get("designInfo", {}).get("allocation", "")
    model = des_mod.get("designInfo", {}).get("interventionModel", "")

    arms = [a.get("label", "") for a in arms_mod.get("armGroups", [])]
    interventions = [f"{i.get('type', '')}: {i.get('name', '')}" for i in arms_mod.get("interventions", [])]
    min_age = elig_mod.get("minimumAge", "N/A")
    max_age = elig_mod.get("maximumAge", "N/A")
    healthy = elig_mod.get("healthyVolunteers", False)
    prim_outcomes = [o.get("measure", "") for o in out_mod.get("primaryOutcomes", [])]

    return {
        "query_ingredient": query_ingredient,
        "nct_id": nct_id,
        "brief_title": title,
        "lead_sponsor": sponsor,
        "overall_status": status,
        "has_results": has_results,
        "start_to_completion": f"{start_date} to {comp_date}",
        "enrollment_actual": enrollment,
        "study_design": f"{study_type} | {alloc} | {model}",
        "arms_summary": "; ".join(arms[:4]),
        "interventions_listed": "; ".join(interventions[:4]),
        "eligibility_ages_and_healthy": f"Ages: {min_age} to {max_age} | Healthy volunteers: {healthy}",
        "primary_outcome_measures": "; ".join(prim_outcomes[:3]),
        "screening_decision": screening_decision,
        "do_not_claim_inference_limit": inference_limit,
        "source_url": f"https://clinicaltrials.gov/study/{nct_id}",
        "access_date": "2026-11-18"
    }

# 1. Query intervention counts across our project ingredients & CNS/INCB drugs
ingredients = [
    ("piperonyl butoxide", "Insecticide Synergist (W13-1 Worked Example)"),
    ("prallethrin", "Pyrethroid Insecticide (W13-1 Worked Example)"),
    ("permethrin", "Pyrethroid Insecticide (Type I / Topical Scabies & Bed Nets)"),
    ("deltamethrin", "Pyrethroid Insecticide (Type II / Vector Control Nets)"),
    ("chlorpyrifos", "Organophosphate Insecticide"),
    ("malathion", "Organophosphate Insecticide (Head Lice / Vector Control)"),
    ("haloperidol", "Antipsychotic Drug (DRD2 Antagonist)"),
    ("diazepam", "INCB Green List Benzodiazepine (GABA-A PAM)"),
    ("flumazenil", "Benzodiazepine Antidote (GABA-A Antagonist)"),
    ("fentanyl", "INCB Yellow List Synthetic Opioid (OPRM1 Agonist)"),
    ("naloxone", "Opioid Overdose Antidote (OPRM1 Antagonist)")
]

summary_rows = []
for ing, role in ingredients:
    q = urllib.parse.quote(ing)
    url = f"https://clinicaltrials.gov/api/v2/studies?query.intr={q}&countTotal=true&pageSize=5"
    data = ct_get_json(url)
    total = data.get("totalCount", 0)
    studies = data.get("studies", [])
    top_ncts = []
    for st in studies[:3]:
        nid = st.get("protocolSection", {}).get("identificationModule", {}).get("nctId", "")
        btitle = st.get("protocolSection", {}).get("identificationModule", {}).get("briefTitle", "")[:45]
        hres = st.get("hasResults", False)
        top_ncts.append(f"{nid} (hasResults={hres}: {btitle}...)")
    summary_rows.append({
        "intervention_query": ing,
        "project_role": role,
        "total_registered_studies": total,
        "sample_nct_records": "; ".join(top_ncts) if top_ncts else "0 studies (Coverage Gap)"
    })

df_sum = pd.DataFrame(summary_rows)
print("=== ClinicalTrials.gov Intervention Search Counts ===")
print(df_sum[["intervention_query", "total_registered_studies"]].to_string(index=False))

# 2. Fetch detailed Study Context Rows for key records (W13-1 Slide 10 & 11 format)
focal_ncts = [
    ("NCT02288637", "piperonyl butoxide",
     "CONTEXT ONLY (Vector-control 2x2 factorial trial of Olyset Plus PBO+permethrin nets vs IRS in 48 Tanzanian villages; NOT human neurotoxicity exposure)",
     "Do NOT claim 'PBO is safe for humans', 'Completed = found an effect' (hasResults=false), or 'Malaria endpoint = neurotoxicity data'."),
    ("NCT04566510", "piperonyl butoxide",
     "CONTEXT ONLY (Only 1 of 12 PBO studies with hasResults=true; evaluates topical head-lice pediculicide efficacy, not systemic neurotoxicity synergy)",
     "Posted results for topical pediculicide efficacy do NOT establish systemic hepatic CYP3A4 blockade or CNS neurotoxicity in mixture co-exposure."),
    ("NCT02533856", "prallethrin",
     "DROP — TEXT MATCH ONLY (Emergency department discharge study; no prallethrin arm exists in interventions—true prallethrin trial count = 0)",
     "A search hit in ClinicalTrials.gov does NOT mean a clinical trial of that ingredient exists; always open the record and check Arms/Interventions!"),
    ("NCT01680900", "deltamethrin",
     "CONTEXT ONLY (Vector-control insecticide-treated net trial; endpoints measure malaria/vector control rather than human neurological adverse events)",
     "Environmental bed-net trials do NOT measure human voltage-gated sodium channel (SCN1A) or GABA-A neurotoxicity endpoints.")
]

detailed_rows = []
for nid, q_ing, dec, lim in focal_ncts:
    try:
        detailed_rows.append(parse_nct_record(nid, q_ing, dec, lim))
    except Exception as e:
        print("Error on", nid, e)

df_det = pd.DataFrame(detailed_rows)
out_csv = os.path.join(DATA_DIR, "w13_1_clinicaltrials_official_evidence_rows.csv")
df_det.to_csv(out_csv, index=False, encoding="utf-8-sig")
out_sum_csv = os.path.join(DATA_DIR, "w13_1_clinicaltrials_intervention_counts.csv")
df_sum.to_csv(out_sum_csv, index=False, encoding="utf-8-sig")
print(f"Saved {len(df_det)} detailed trial evidence rows to {out_csv}")
print(f"Saved {len(df_sum)} intervention count rows to {out_sum_csv}")
