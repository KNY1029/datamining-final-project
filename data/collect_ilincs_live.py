#!/usr/bin/env python3
"""Refresh exact-compound LIB_5 metadata and Flumazenil profiles from iLINCS.

The iLINCS endpoint searches synonyms, so returned metadata are locally filtered
to rows whose `compound` field exactly matches the requested compound name.
"""

import csv
import json
import time
import urllib.parse
import urllib.request
from collections import Counter
from datetime import date
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
EXPERIMENT = ROOT / "experiment"
TODAY = date.today().isoformat()
BASE = "https://www.ilincs.org/api"
CHEMICALS = [
    "Zeta-Cypermethrin",
    "Deltamethrin",
    "Phenobarbital",
    "Carbamazepine",
    "Fluoxetine",
    "Diazepam",
    "Flumazenil",
]
TERMS = {
    "Zeta-Cypermethrin": ["zeta-cypermethrin", "zeta cypermethrin"],
    "Deltamethrin": ["deltamethrin"],
    "Phenobarbital": ["phenobarbital", "phenobarbitone"],
    "Carbamazepine": ["carbamazepine"],
    "Fluoxetine": ["fluoxetine"],
    "Diazepam": ["diazepam"],
    "Flumazenil": ["flumazenil"],
}


def request_json(url, data=None):
    headers = {
        "User-Agent": "datamining-final-project evidence refresh",
        "Accept": "application/json",
    }
    if data is not None:
        headers["Content-Type"] = "application/x-www-form-urlencoded"
    req = urllib.request.Request(url, data=data, headers=headers)
    with urllib.request.urlopen(req, timeout=60) as response:
        return json.loads(response.read().decode("utf-8"))


def fetch_term(term):
    query = urllib.parse.urlencode({"term": term, "library": "LIB_5"})
    return request_json(f"{BASE}/SignatureMeta/findTermWithSynonyms?{query}").get("data", [])


def write_csv(path, rows, fields):
    with path.open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def main():
    previous_path = DATA / "ilincs_signatures.csv"
    with previous_path.open(newline="", encoding="utf-8-sig") as f:
        previous = list(csv.DictReader(f))
    moa_rows = [r for r in previous if r["db_name"] == "iLINCS_L1000_MOA"]

    audit_rows = []
    observed_rows = []
    for compound in CHEMICALS:
        by_id = {}
        for term in TERMS[compound]:
            results = fetch_term(term)
            exact = [r for r in results if (r.get("compound") or "").strip().casefold() == compound.casefold()]
            audit_rows.append({
                "database": "iLINCS",
                "endpoint": "/api/SignatureMeta/findTermWithSynonyms",
                "library": "LIB_5",
                "query_term": term,
                "requested_compound": compound,
                "returned_rows": len(results),
                "exact_compound_rows": len(exact),
                "nonexact_compounds": "; ".join(sorted({r.get("compound", "") for r in results if r not in exact})),
                "exact_signature_ids": "; ".join(sorted({r.get("signatureid", "") for r in exact})),
                "retrieved": TODAY,
            })
            for row in exact:
                sid = row.get("signatureid")
                if sid:
                    by_id[sid] = row
            time.sleep(0.35)

        rows = list(by_id.values())
        if rows:
            total = len(rows)
            for row in sorted(rows, key=lambda x: x.get("signatureid", "")):
                cell = row.get("cellline") or ""
                dose = row.get("concentration") or ""
                hours = row.get("time") or ""
                context = (
                    f"Total exact-name LIB_5 signatures={total}; Cell={cell}; Dose={dose}; "
                    f"Time={hours}; PerturbagenID={row.get('perturbagenID') or ''}"
                )
                observed_rows.append({
                    "db_name": "iLINCS_L1000",
                    "record_id": row["signatureid"],
                    "compound": compound,
                    "library": row.get("libraryid") or "LIB_5",
                    "cell_line": cell,
                    "concentration": dose,
                    "time_point": hours,
                    "species": "Homo sapiens (cell line)",
                    "condition_or_context": context,
                    "evidence_status": "OBSERVED",
                    "source_url": f"https://www.ilincs.org/ilincs/signature/{row['signatureid']}",
                    "retrieved": TODAY,
                })
        else:
            observed_rows.append({
                "db_name": "iLINCS_L1000",
                "record_id": "NO_MATCH",
                "compound": compound,
                "library": "LIB_5",
                "cell_line": "",
                "concentration": "",
                "time_point": "",
                "species": "Homo sapiens (cell line)",
                "condition_or_context": "0 exact-compound LIB_5 signatures; synonym-search results excluded if compound name differs",
                "evidence_status": "NO_MATCH",
                "source_url": "https://www.ilincs.org/ilincs/signatures/main",
                "retrieved": TODAY,
            })

    ilincs_fields = [
        "db_name", "record_id", "compound", "library", "cell_line", "concentration",
        "time_point", "species", "condition_or_context", "evidence_status", "source_url", "retrieved",
    ]
    write_csv(previous_path, observed_rows + moa_rows, ilincs_fields)
    audit_fields = [
        "database", "endpoint", "library", "query_term", "requested_compound", "returned_rows",
        "exact_compound_rows", "nonexact_compounds", "exact_signature_ids", "retrieved",
    ]
    write_csv(EXPERIMENT / "ilincs_live_query_audit.csv", audit_rows, audit_fields)

    profile_rows = []
    profile_summary = []
    flumazenil = [r for r in observed_rows if r["compound"] == "Flumazenil" and r["evidence_status"] == "OBSERVED"]
    for row in flumazenil:
        form = urllib.parse.urlencode({"sigID": row["record_id"], "display": "true"}).encode()
        payload = request_json(f"{BASE}/ilincsR/downloadSignature", data=form)
        profile = payload.get("data", {}).get("signature", [])
        pvals = []
        for gene in profile:
            p = gene.get("Significance_pvalue")
            lfc = gene.get("Value_LogDiffExp")
            if p is not None:
                pvals.append(float(p))
            profile_rows.append({
                "db_name": "iLINCS_L1000",
                "record_id": f"{row['record_id']}:{gene.get('Name_GeneSymbol', '') or gene.get('ID_geneid', '')}",
                "signature_id": row["record_id"],
                "compound": "Flumazenil",
                "cell_line": row["cell_line"],
                "concentration": row["concentration"],
                "time_point": row["time_point"],
                "gene_id": gene.get("ID_geneid", ""),
                "gene_symbol": gene.get("Name_GeneSymbol", ""),
                "log_diff_expression": lfc,
                "nominal_p_value": p,
                "source_url": row["source_url"],
                "retrieved": TODAY,
            })
        profile_summary.append({
            "signature_id": row["record_id"],
            "compound": "Flumazenil",
            "cell_line": row["cell_line"],
            "concentration": row["concentration"],
            "time_point": row["time_point"],
            "profile_gene_rows": len(profile),
            "nominal_p_lt_0_05_genes_unadjusted": sum(p < 0.05 for p in pvals),
            "interpretation": "Single-compound cellular signature; nominal p values are unadjusted and not mixture evidence",
            "retrieved": TODAY,
        })
        time.sleep(0.35)

    if profile_rows:
        write_csv(DATA / "ilincs_flumazenil_profiles.csv", profile_rows, list(profile_rows[0]))
        write_csv(EXPERIMENT / "ilincs_flumazenil_profile_summary.csv", profile_summary, list(profile_summary[0]))

    counts = Counter(r["compound"] for r in observed_rows if r["evidence_status"] == "OBSERVED")
    print("LIB_5 exact-compound signatures:", dict(counts))
    print("Flumazenil profile rows downloaded:", len(profile_rows), "across", len(profile_summary), "signatures")
    for row in profile_summary:
        print(row["signature_id"], row["cell_line"], row["concentration"], row["time_point"], row["profile_gene_rows"], row["nominal_p_lt_0_05_genes_unadjusted"])


if __name__ == "__main__":
    main()
