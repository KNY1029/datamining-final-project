#!/usr/bin/env python3
"""Run targeted PubMed searches for direct co-exposure evidence for Pairs 1-3.

This is a bounded search, not a systematic review. It saves query counts/PMIDs
and the PubMed titles/abstracts returned for manual relevance screening.
"""

import csv
import json
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from collections import defaultdict
from datetime import date
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "experiment"
TODAY = date.today().isoformat()
EUTILS = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils"
QUERIES = {
    "Pair 1 exact selected ingredient": '"zeta-cypermethrin"[Title/Abstract] AND (phenobarbital OR phenobarbitone) AND (toxicity OR poisoning OR exposure OR interaction)',
    "Pair 1 related parent pyrethroid": '(cypermethrin[Title/Abstract]) AND (phenobarbital OR phenobarbitone) AND (toxicity OR poisoning OR exposure OR interaction)',
    "Pair 2 exact selected ingredient": '"zeta-cypermethrin"[Title/Abstract] AND carbamazepine AND (toxicity OR poisoning OR exposure OR interaction)',
    "Pair 2 related parent pyrethroid": '(cypermethrin[Title/Abstract]) AND carbamazepine AND (toxicity OR poisoning OR exposure OR interaction)',
    "Pair 3 exact selected ingredient": 'deltamethrin[Title/Abstract] AND fluoxetine AND (toxicity OR poisoning OR exposure OR interaction)',
    "Pair 3 pyrethroid class search": '(pyrethroid OR pyrethroids)[Title/Abstract] AND fluoxetine AND (toxicity OR poisoning OR exposure OR interaction)',
}


def get_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "datamining-final-project literature audit"})
    with urllib.request.urlopen(req, timeout=60) as response:
        return json.loads(response.read().decode("utf-8"))


def fetch_article(pmid):
    query = urllib.parse.urlencode({"db": "pubmed", "id": pmid, "retmode": "xml"})
    req = urllib.request.Request(f"{EUTILS}/efetch.fcgi?{query}", headers={"User-Agent": "datamining-final-project literature audit"})
    with urllib.request.urlopen(req, timeout=60) as response:
        root = ET.fromstring(response.read())
    article = root.find(".//PubmedArticle")
    if article is None:
        return {"pmid": pmid, "title": "", "year": "", "abstract": ""}
    title_node = article.find(".//ArticleTitle")
    title = " ".join("".join(title_node.itertext()).split()) if title_node is not None else ""
    year = article.findtext(".//PubDate/Year") or article.findtext(".//PubDate/MedlineDate") or ""
    abstract_node = article.find(".//Abstract")
    abstract = " ".join(" ".join(abstract_node.itertext()).split()) if abstract_node is not None else ""
    return {"pmid": pmid, "title": title, "year": year, "abstract": abstract}


def main():
    audit = []
    memberships = defaultdict(list)
    for label, term in QUERIES.items():
        params = urllib.parse.urlencode({"db": "pubmed", "term": term, "retmode": "json", "retmax": 100})
        result = get_json(f"{EUTILS}/esearch.fcgi?{params}")["esearchresult"]
        ids = result.get("idlist", [])
        audit.append({
            "query_label": label,
            "database": "PubMed",
            "endpoint": "/entrez/eutils/esearch.fcgi",
            "query": term,
            "reported_count": result.get("count", ""),
            "retrieved_pmid_count": len(ids),
            "pmids": "; ".join(ids),
            "retmax": 100,
            "retrieved": TODAY,
            "scope_note": "Targeted query; title/abstract terms vary by query; not a systematic review",
        })
        for pmid in ids:
            memberships[pmid].append(label)
        time.sleep(0.35)

    articles = []
    for pmid, labels in memberships.items():
        article = fetch_article(pmid)
        article["matched_query_labels"] = "; ".join(labels)
        article["retrieved"] = TODAY
        article["pubmed_url"] = f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/"
        articles.append(article)
        time.sleep(0.35)

    with (OUT / "mixture_literature_audit.csv").open("w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=list(audit[0]))
        w.writeheader()
        w.writerows(audit)
    with (OUT / "mixture_literature_search_results.csv").open("w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=["pmid", "year", "title", "matched_query_labels", "abstract", "pubmed_url", "retrieved"])
        w.writeheader()
        w.writerows(articles)
    for row in audit:
        print(f"{row['query_label']}: {row['reported_count']} results; {row['retrieved_pmid_count']} downloaded; PMID {row['pmids']}")
    print(f"Downloaded {len(articles)} unique PubMed records with abstracts.")


if __name__ == "__main__":
    main()
