"""Collect PubChem/INCB, ChEMBL, AOP-Wiki, KEGG, Reactome, and STRING v12.5 evidence for the 7 target compounds.
Outputs standardized CSV files into data/ with full provenance (db_name, record_id, source_url, retrieved, species, evidence_status).
Run from repository root: python data/collect_1_chem_pathway.py
"""
import csv
import datetime
import json
import re
import time
from pathlib import Path
import openpyxl
import requests

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
DATA_DIR.mkdir(exist_ok=True)
TODAY = datetime.date.today().isoformat()

COMPOUNDS = [
    {"name": "Zeta-Cypermethrin", "cas": "52315-07-8", "role": "Insecticide (Type II pyrethroid)", "kegg_cid": "C11044"},
    {"name": "Deltamethrin", "cas": "52918-63-5", "role": "Insecticide (Type II pyrethroid)", "kegg_cid": "C10984"},
    {"name": "Phenobarbital", "cas": "50-06-6", "role": "INCB Green List (Schedule IV) / Anticonvulsant", "kegg_cid": "C07439"},
    {"name": "Carbamazepine", "cas": "298-46-4", "role": "Psychiatric-Neuro / Mood stabilizer & Anticonvulsant", "kegg_cid": "C06868"},
    {"name": "Fluoxetine", "cas": "54910-89-3", "role": "Psychiatric / SSRI Antidepressant", "kegg_cid": "C07007"},
    {"name": "Diazepam", "cas": "439-14-5", "role": "INCB Green List (Schedule IV) / Benzodiazepine", "kegg_cid": "C06948"},
    {"name": "Flumazenil", "cas": "78755-81-4", "role": "Antidote / Benzodiazepine receptor antagonist", "kegg_cid": "C07006"},
]

def write_csv(filename, fieldnames, rows):
    path = DATA_DIR / filename
    with open(path, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        w.writerows(rows)
    print(f"Saved {filename}: {len(rows)} rows")

# ---------------------------------------------------------------------------
# 1. PubChem + INCB Identity
# ---------------------------------------------------------------------------
incb_map = {}
incb_xlsx = ROOT / "INCB_PubChem_대조표.xlsx"
if incb_xlsx.exists():
    wb = openpyxl.load_workbook(incb_xlsx, data_only=True)
    for sheet in ["Yellow List (마약)", "Green List (향정신)"]:
        ws = wb[sheet]
        for r in ws.iter_rows(min_row=2, values_only=True):
            if r[2]:
                nm = str(r[2]).strip().upper()
                incb_map[nm] = {"list": sheet, "ids_code": str(r[0]), "schedule": str(r[1]), "page": str(r[6])}

identity_rows = []
for c in COMPOUNDS:
    name, cas = c["name"], c["cas"]
    cid, inchi_key, smiles, formula, mw = "", "", "", "", ""
    # Query PubChem by CAS first, fallback to name
    for query in [cas, name]:
        url = f"https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/name/{requests.utils.quote(query)}/property/IsomericSMILES,InChIKey,MolecularFormula,MolecularWeight/JSON"
        try:
            r = requests.get(url, timeout=15)
            if r.status_code == 200:
                props = r.json()["PropertyTable"]["Properties"][0]
                cid = str(props.get("CID", ""))
                inchi_key = props.get("InChIKey", "")
                smiles = props.get("IsomericSMILES") or props.get("SMILES") or props.get("ConnectivitySMILES", "")
                formula = props.get("MolecularFormula", "")
                mw = str(props.get("MolecularWeight", ""))
                break
        except Exception:
            pass
        time.sleep(0.2)

    # Resolve ChEMBL ID via ChEMBL API (InChIKey first, then pref_name)
    chembl_id = ""
    if inchi_key:
        try:
            rc = requests.get(f"https://www.ebi.ac.uk/chembl/api/data/molecule.json?molecule_structures__standard_inchi_key={inchi_key}", timeout=15)
            if rc.status_code == 200 and rc.json().get("molecules"):
                chembl_id = rc.json()["molecules"][0]["molecule_chembl_id"]
        except Exception:
            pass
    if not chembl_id:
        try:
            rc = requests.get(f"https://www.ebi.ac.uk/chembl/api/data/molecule/search.json?q={requests.utils.quote(name)}&limit=3", timeout=15)
            if rc.status_code == 200 and rc.json().get("molecules"):
                chembl_id = rc.json()["molecules"][0]["molecule_chembl_id"]
        except Exception:
            pass

    incb_info = incb_map.get(name.upper(), {})
    c["cid"] = cid
    c["chembl_id"] = chembl_id
    identity_rows.append({
        "db_name": "PubChem;INCB",
        "record_id": f"CID:{cid}" if cid else "NO_MATCH",
        "compound": name,
        "cas": cas,
        "role": c["role"],
        "pubchem_cid": cid,
        "chembl_id": chembl_id,
        "inchikey": inchi_key,
        "smiles": smiles,
        "formula": formula,
        "mw": mw,
        "incb_list": incb_info.get("list", "Not listed"),
        "incb_ids_schedule": f"{incb_info.get('ids_code', '')} ({incb_info.get('schedule', '')})".strip(" ()"),
        "species": "N/A (Chemical identity)",
        "condition_or_context": "PUG REST property lookup + INCB 대조표 cross-check",
        "evidence_status": "OBSERVED" if cid else "NO_MATCH",
        "source_url": f"https://pubchem.ncbi.nlm.nih.gov/compound/{cid}" if cid else "",
        "retrieved": TODAY,
    })

write_csv("compounds_identity.csv", list(identity_rows[0].keys()), identity_rows)

# ---------------------------------------------------------------------------
# 2. ChEMBL Human Bioactivity
# ---------------------------------------------------------------------------
chembl_rows = []
for c in COMPOUNDS:
    cid_ch = c["chembl_id"]
    name = c["name"]
    if not cid_ch:
        chembl_rows.append({
            "db_name": "ChEMBL", "record_id": "NO_MATCH", "compound": name, "chembl_id": "",
            "target_chembl_id": "", "target_name": "", "species": "Homo sapiens",
            "assay_id": "", "assay_type": "", "standard_type": "", "standard_relation": "",
            "standard_value": "", "standard_units": "", "pchembl_value": "",
            "condition_or_context": "No ChEMBL molecule ID resolved",
            "evidence_status": "NO_MATCH", "source_url": "https://www.ebi.ac.uk/chembl/", "retrieved": TODAY
        })
        continue

    url = (
        f"https://www.ebi.ac.uk/chembl/api/data/activity.json"
        f"?molecule_chembl_id={cid_ch}&target_organism=Homo%20sapiens"
        f"&standard_type__in=IC50,Ki,EC50,AC50&limit=50"
    )
    try:
        r = requests.get(url, timeout=20)
        acts = r.json().get("activities", []) if r.status_code == 200 else []
    except Exception:
        acts = []

    kept = 0
    seen_pairs = set()
    # Sort so entries with pchembl_value come first
    acts.sort(key=lambda a: (a.get("pchembl_value") is not None, a.get("standard_value") is not None), reverse=True)
    for a in acts:
        val = a.get("standard_value")
        if val is None:
            continue
        t_id = a.get("target_chembl_id", "")
        st_type = a.get("standard_type", "")
        key = (t_id, st_type)
        if key in seen_pairs:
            continue
        seen_pairs.add(key)
        act_id = str(a.get("activity_id", ""))
        chembl_rows.append({
            "db_name": "ChEMBL",
            "record_id": f"CHEMBL_ACT:{act_id}",
            "compound": name,
            "chembl_id": cid_ch,
            "target_chembl_id": t_id,
            "target_name": a.get("target_pref_name", ""),
            "species": a.get("target_organism", "Homo sapiens"),
            "assay_id": a.get("assay_chembl_id", ""),
            "assay_type": a.get("assay_type", ""),
            "standard_type": st_type,
            "standard_relation": a.get("standard_relation", ""),
            "standard_value": str(val),
            "standard_units": a.get("standard_units", ""),
            "pchembl_value": str(a.get("pchembl_value") or ""),
            "condition_or_context": f"Assay {a.get('assay_chembl_id', '')} ({a.get('assay_type', '')}) | PMID:{a.get('document_pubmed_id') or 'N/A'}",
            "evidence_status": "OBSERVED",
            "source_url": f"https://www.ebi.ac.uk/chembl/explore/compound/{cid_ch}",
            "retrieved": TODAY,
        })
        kept += 1
        if kept >= 12:
            break

    if kept == 0:
        chembl_rows.append({
            "db_name": "ChEMBL", "record_id": "NO_MATCH", "compound": name, "chembl_id": cid_ch,
            "target_chembl_id": "", "target_name": "No quantitative Homo sapiens IC50/Ki/EC50/AC50",
            "species": "Homo sapiens", "assay_id": "", "assay_type": "", "standard_type": "",
            "standard_relation": "", "standard_value": "", "standard_units": "", "pchembl_value": "",
            "condition_or_context": f"ChEMBL query for {cid_ch} returned 0 quantitative human IC50/Ki/EC50/AC50 records",
            "evidence_status": "NO_MATCH",
            "source_url": f"https://www.ebi.ac.uk/chembl/explore/compound/{cid_ch}",
            "retrieved": TODAY,
        })
    time.sleep(0.2)

write_csv("chembl_bioactivity.csv", list(chembl_rows[0].keys()), chembl_rows)

# ---------------------------------------------------------------------------
# 3. AOP-Wiki (AOP 10, AOP 442, and AOP 646 marked EXCLUDED Do-not-cite)
# ---------------------------------------------------------------------------
from bs4 import BeautifulSoup

aop_rows = []
for aop_id, status_note in [
    (10, "OBSERVED"),
    (442, "OBSERVED"),
    (646, "EXCLUDED_DO_NOT_CITE"),
]:
    url = f"https://aopwiki.org/aops/{aop_id}"
    r = requests.get(url, headers={"User-Agent": "Mozilla/5.0"}, timeout=20)
    s = BeautifulSoup(r.text, "html.parser")
    sec = s.find("section", id="aop_title")
    title = sec.find("div", class_="section-content").get_text(" ", strip=True) if sec else f"AOP {aop_id}"
    if status_note == "EXCLUDED_DO_NOT_CITE":
        aop_rows.append({
            "db_name": "AOP-Wiki",
            "record_id": f"AOP:{aop_id}",
            "aop_id": str(aop_id),
            "aop_title": title,
            "event_role": "EXCLUDED",
            "event_id": "",
            "event_title": "Under development: Not open for comment. Do not cite.",
            "species": "Homo sapiens / Mammalian",
            "condition_or_context": "Excluded from quantitative interaction evidence per W14-1 rule (Do not cite)",
            "evidence_status": status_note,
            "source_url": url,
            "retrieved": TODAY,
        })
        continue

    seen_ev = set()
    for tb in s.find_all("table"):
        for tr in tb.find_all("tr"):
            a = tr.find("a", href=re.compile(r"^/events/\d+"))
            if not a:
                continue
            ev_id = a["href"].split("/")[-1]
            if ev_id in seen_ev:
                continue
            seen_ev.add(ev_id)
            tds = [td.get_text(" ", strip=True) for td in tr.find_all("td")]
            ev_role = tds[0] if tds else "KE"
            ev_title = a.get_text(" ", strip=True)
            ctx = "Adult seizure pathway (OECD Endorsed)" if aop_id == 10 else "VGSC molecular initiating event (note: downstream AO is developmental; MIE/KE used for VGSC target context)"
            aop_rows.append({
                "db_name": "AOP-Wiki",
                "record_id": f"AOP:{aop_id}|KE:{ev_id}",
                "aop_id": str(aop_id),
                "aop_title": title,
                "event_role": ev_role,
                "event_id": ev_id,
                "event_title": ev_title,
                "species": "Mammalian / Homo sapiens",
                "condition_or_context": ctx,
                "evidence_status": "OBSERVED",
                "source_url": f"https://aopwiki.org/events/{ev_id}",
                "retrieved": TODAY,
            })

write_csv("aopwiki_pathways.csv", list(aop_rows[0].keys()), aop_rows)

# ---------------------------------------------------------------------------
# 4. KEGG Official Pathways & Compound Coverage
# ---------------------------------------------------------------------------
kegg_paths = [
    ("hsa00980", "Metabolism of xenobiotics by cytochrome P450", "Drug_Metabolism"),
    ("hsa00982", "Drug metabolism - cytochrome P450", "Drug_Metabolism"),
    ("hsa00983", "Drug metabolism - other enzymes", "Drug_Metabolism"),
    ("hsa04724", "Glutamatergic synapse", "Synaptic_Neuro"),
    ("hsa04725", "Cholinergic synapse", "Synaptic_Neuro"),
    ("hsa04726", "Serotonergic synapse", "Synaptic_Neuro"),
    ("hsa04727", "GABAergic synapse", "Synaptic_Neuro"),
    ("hsa04728", "Dopaminergic synapse", "Synaptic_Neuro"),
]
kegg_rows = []
for pid, pname, pgroup in kegg_paths:
    r = requests.get(f"https://rest.kegg.jp/get/{pid}", timeout=20)
    genes = []
    in_gene = False
    for line in r.text.splitlines():
        if line.startswith("GENE"):
            in_gene = True
            line = line[12:]
        elif in_gene and not line.startswith(" "):
            break
        if in_gene:
            m = re.search(r"^\s*(\d+)\s+([A-Za-z0-9\-_]+);", line)
            if m:
                genes.append((m.group(1), m.group(2)))
    for ncbi_id, sym in genes:
        kegg_rows.append({
            "db_name": "KEGG",
            "record_id": f"{pid}|hsa:{ncbi_id}",
            "pathway_id": pid,
            "pathway_name": pname,
            "pathway_group": pgroup,
            "gene_symbol": sym,
            "ncbi_gene_id": ncbi_id,
            "species": "Homo sapiens",
            "condition_or_context": "Official KEGG pathway gene membership",
            "evidence_status": "OBSERVED",
            "source_url": f"https://www.kegg.jp/entry/{pid}",
            "retrieved": TODAY,
        })
    time.sleep(0.15)

# Check KEGG Compound pathway membership for our 7 compounds
for c in COMPOUNDS:
    kcid = c["kegg_cid"]
    r = requests.get(f"https://rest.kegg.jp/get/{kcid}", timeout=15)
    has_path = "PATHWAY" in r.text if r.status_code == 200 else False
    kegg_rows.append({
        "db_name": "KEGG_COMPOUND",
        "record_id": f"KEGG:{kcid}",
        "pathway_id": "COMPOUND_CHECK",
        "pathway_name": f"{c['name']} KEGG Compound pathway link",
        "pathway_group": "Chemical_Coverage",
        "gene_symbol": c["name"],
        "ncbi_gene_id": kcid,
        "species": "N/A (Compound entry)",
        "condition_or_context": "Has KEGG PATHWAY field" if has_path else "No KEGG PATHWAY map links compound directly (DB gap)",
        "evidence_status": "OBSERVED" if has_path else "NO_MATCH",
        "source_url": f"https://www.kegg.jp/entry/{kcid}",
        "retrieved": TODAY,
    })

write_csv("kegg_pathways.csv", list(kegg_rows[0].keys()), kegg_rows)

# ---------------------------------------------------------------------------
# 5. Reactome Curated Reactions
# ---------------------------------------------------------------------------
reactome_ids = [
    ("R-HSA-76494", "POR reduces CYP450:Fe3+ to CYP450:Fe2+", "CYP_Reductase_Core"),
    ("R-HSA-211948", "CYP3A4 can N-demethylate loperamide (CYP3A4 reference reaction)", "PhaseI_CYP3A4"),
    ("R-HSA-211897", "Cytochrome P450 - arranged by substrate type", "CYP_Pathway"),
    ("R-HSA-977443", "GABA receptor activation", "GABA_A_Signaling"),
    ("R-HSA-5576891", "Cardiac conduction (Voltage-gated Na+ channels SCN1A/2A/5A)", "VGSC_Signaling"),
    ("R-HSA-112315", "Transmission across Chemical Synapses", "Synaptic_Transmission"),
]
reactome_rows = []
for rid, desc, group in reactome_ids:
    r = requests.get(f"https://reactome.org/ContentService/data/query/{rid}", timeout=15)
    st = "OBSERVED" if r.status_code == 200 else "NO_MATCH"
    disp = r.json().get("displayName", desc) if r.status_code == 200 else desc
    reactome_rows.append({
        "db_name": "Reactome",
        "record_id": rid,
        "reaction_or_pathway": disp,
        "functional_group": group,
        "species": "Homo sapiens",
        "condition_or_context": "Expert-curated human reaction/pathway",
        "evidence_status": st,
        "source_url": f"https://reactome.org/content/detail/{rid}",
        "retrieved": TODAY,
    })

# Check compound hits in Reactome ContentService
for c in COMPOUNDS:
    url = f"https://reactome.org/ContentService/search/query?query={requests.utils.quote(c['name'])}&species=Homo%20sapiens&cluster=true"
    r = requests.get(url, timeout=15)
    hits = 0
    if r.status_code == 200:
        for grp in r.json().get("results", []):
            hits += len(grp.get("entries", []))
    reactome_rows.append({
        "db_name": "Reactome",
        "record_id": f"SEARCH:{c['name']}",
        "reaction_or_pathway": f"{c['name']} Reactome human search ({hits} entries)",
        "functional_group": "Chemical_Coverage",
        "species": "Homo sapiens",
        "condition_or_context": "Curated human reaction/entity search",
        "evidence_status": "OBSERVED" if hits > 0 else "NO_MATCH",
        "source_url": f"https://reactome.org/content/query?q={requests.utils.quote(c['name'])}",
        "retrieved": TODAY,
    })

write_csv("reactome_reactions.csv", list(reactome_rows[0].keys()), reactome_rows)

# ---------------------------------------------------------------------------
# 6. STRING v12.5 Human PPI (Full Network + Physical Subnetwork)
# ---------------------------------------------------------------------------
string_genes = [
    "SCN1A", "SCN2A", "CACNA1A", "GABRA1", "GABRB2", "GABRG2",
    "SLC6A3", "SLC6A4", "HTR2A", "DRD2", "BDNF", "AKT1", "CASP3", "BCL2",
    "CYP3A4", "CYP2B6", "CYP2C19", "CYP2C9", "CYP2D6", "CYP1A2", "POR", "ABCB1"
]
string_rows = []
for net_type in ["functional", "physical"]:
    resp = requests.post(
        "https://string-db.org/api/json/network",
        data={
            "identifiers": "\r".join(string_genes),
            "species": 9606,
            "required_score": 400,
            "network_type": net_type,
            "caller_identity": "duksung_datamining_final",
        },
        timeout=25,
    )
    if resp.status_code == 200:
        for edge in resp.json():
            a, b = edge.get("preferredName_A", ""), edge.get("preferredName_B", "")
            sc = edge.get("score", 0)
            string_rows.append({
                "db_name": "STRING_v12.5",
                "record_id": f"{net_type}:{a}-{b}",
                "network_type": net_type,
                "protein_a": a,
                "protein_b": b,
                "string_id_a": edge.get("stringId_A", ""),
                "string_id_b": edge.get("stringId_B", ""),
                "combined_score": str(sc),
                "escore": str(edge.get("escore", 0)),
                "dscore": str(edge.get("dscore", 0)),
                "tscore": str(edge.get("tscore", 0)),
                "species": "Homo sapiens (9606)",
                "condition_or_context": f"STRING v12.5 {net_type} network, score >= 0.400",
                "evidence_status": "OBSERVED",
                "source_url": "https://string-db.org/",
                "retrieved": TODAY,
            })
    time.sleep(0.3)

write_csv("string_ppi_network.csv", list(string_rows[0].keys()), string_rows)
print("Done collect_1_chem_pathway.py!")
