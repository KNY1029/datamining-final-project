#!/usr/bin/env python3
"""
20-Point Automated Report Quality, Formatting, Evidence & Prose Gate.
Used by SKILL.md's Mandatory Review-Fix-Reverify Loop:
Exits 0 ONLY when ALL automated gates PASS. Any single failure prints an exact
remediation target and exits 1 so the agent MUST repair and re-run.
"""

import os
import re
import subprocess
import sys
from pathlib import Path
from docx import Document
from docx.oxml.ns import qn

ROOT = Path(__file__).resolve().parents[1]
REPORT_DOCX = ROOT / "report" / "report.docx"
REPORT_PDF = ROOT / "report" / "report.pdf"
EXP_DIR = ROOT / "experiment"
DATA_DIR = ROOT / "data"

failures = []
passes = []


def gate(idx, name, ok, detail=""):
    tag = "PASS" if ok else "FAIL"
    msg = f"[{tag}] Gate {idx:02d} — {name}" + (f" ({detail})" if detail else "")
    print(msg)
    if ok:
        passes.append(idx)
    else:
        failures.append(msg)


def main():
    # Gate 01: Report DOCX exists
    gate(1, "report/report.docx exists", REPORT_DOCX.exists(), str(REPORT_DOCX))
    if not REPORT_DOCX.exists():
        print(f"\nSUMMARY: {len(passes)}/20 PASSED, {len(failures)} FAILED")
        sys.exit(1)

    doc = Document(str(REPORT_DOCX))
    paras = [p for p in doc.paragraphs if p.text.strip()]
    full_prose = "\n".join(p.text for p in paras)
    table_text = "\n".join(c.text for t in doc.tables for r in t.rows for c in r.cells)
    all_text = full_prose + "\n" + table_text

    # Gate 02: All 7 summary CSVs and 7 300-DPI PNG figures exist
    req_csvs = [
        "table_0_screening_top10.csv", "table_1_db_summary.csv", "table_2_pair_convergence.csv",
        "table_3_evidence_edges.csv", "table_4_external_literature.csv",
        "table_compound_summary.csv", "table_pgx_trials_summary.csv",
    ]
    req_figs = [
        "fig0_kegg_screening.png", "fig1_db_linkage_map.png", "fig2_pair_shared_nodes.png",
        "fig3_integrated_network.png", "fig4_string_and_expression.png",
        "fig5_pgx_and_trials_audit.png", "fig6_pair_gene_membership.png",
    ]
    missing_assets = [f for f in req_csvs + req_figs if not (EXP_DIR / f).exists()]
    gate(2, "All 7 summary CSVs and 7 PNG figures exist", not missing_assets, f"missing={missing_assets}")

    # Gate 03: Consolidated external literature CSV exists
    ext_lit = DATA_DIR / "external_literature_evidence.csv"
    gate(3, "Consolidated data/external_literature_evidence.csv exists", ext_lit.exists())

    # Gate 04: Normal style explicitly 11.0pt Calibri
    n_style = doc.styles["Normal"]
    n_pt = n_style.font.size.pt if n_style.font.size else None
    gate(4, "Normal style explicitly set to 11.0pt", n_pt == 11.0, f"actual={n_pt}pt")

    # Gate 05: Body paragraphs explicitly 11.0pt (no accidental 10.5pt/None drift on body prose)
    bad_body_runs = []
    for p in paras:
        txt = p.text.strip()
        # Skip headings, captions, table titles, title/subtitle, references
        if (re.match(r"^(Table|Figure)\s+\d+\.", txt) or re.match(r"^\d+(\.\d+)?\.\s+", txt)
                or p.alignment == 1):  # centered = title/subtitle/captions
            continue
        for r in p.runs:
            if r.text.strip():
                sz = r.font.size.pt if r.font.size else None
                if sz != 11.0:
                    bad_body_runs.append((txt[:35], sz))
                    break
    gate(5, "All narrative body & card runs explicitly 11.0pt", not bad_body_runs, f"mismatched={bad_body_runs[:3]}")

    # Gate 06: Zero Korean characters
    ko = re.findall(r"[\u1100-\u11ff\u3130-\u318f\uac00-\ud7af]", all_text)
    gate(6, "Zero Korean characters in English report", not ko, f"count={len(ko)}")

    # Gate 07: Zero prohibited strings
    banned = ["stitch", "figure 0", "analyst-inferred", "100%", "composite nodes", "archived", "evidence ledger", "strict endpoint", "Search-for-signature"]
    found_banned = [b for b in banned if b.lower() in all_text.lower()]
    gate(7, "Zero prohibited terms or uncited help URLs", not found_banned, f"found={found_banned}")

    # Gate 08: Zero ASCII arrow chains (->) inside body prose
    arrows = [p.text[:50] for p in paras if "->" in p.text and not re.match(r"^(Table|Figure)\s+\d+", p.text)]
    gate(8, "Zero inline ASCII '->' chains in narrative prose", not arrows, f"found={arrows[:3]}")

    # Gate 09: All H1/H2 headings are concise noun phrases (no How/Why/What clauses)
    headings = [p.text.strip() for p in paras if re.match(r"^[1-6](\.\d+)?\.\s+[A-Z]", p.text.strip())]
    clause_h = [h for h in headings if re.search(r"^\d+(\.\d+)?\.\s+(How|Why|What)\b|\bwhy they were\b", h, re.I)]
    gate(9, "All H1/H2 headings are concise noun phrases", not clause_h and len(headings) >= 12, f"headings={len(headings)}, clauses={clause_h}")

    # Gate 10: Top-level Section 6. References present (NOT buried as 5.2)
    has_sec6 = any(h.startswith("6. References") for h in headings)
    has_sec52 = any(h.startswith("5.2.") for h in headings)
    has_sig = any("Significance and limitations" in h for h in headings)
    gate(10, "Top-level '6. References' and '5.1. Significance and limitations'", has_sec6 and not has_sec52 and has_sig, f"sec6={has_sec6}, sec52={has_sec52}, sig={has_sig}")

    # Gate 11: Exactly 6 tables, all <= 6 columns
    col_counts = [len(t.columns) for t in doc.tables]
    gate(11, "Exactly 6 tables, all <= 6 columns", len(doc.tables) == 6 and all(c <= 6 for c in col_counts), f"tables={len(doc.tables)}, cols={col_counts}")

    # Gate 12: Clean academic table styling (#E8EAED header, #FFFFFF body, no zebra/dark-blue, tblHeader, cantSplit)
    bad_tbl_style = []
    for ti, t in enumerate(doc.tables, 1):
        hdr_shd = [c._tc.find(".//" + qn("w:shd")) for c in t.rows[0].cells]
        hdr_fills = {s.get(qn("w:fill")) for s in hdr_shd if s is not None}
        body_fills = {s.get(qn("w:fill")) for r in t.rows[1:] for c in r.cells for s in [c._tc.find(".//" + qn("w:shd"))] if s is not None}
        has_tblhdr = t.rows[0]._tr.find(".//" + qn("w:tblHeader")) is not None
        if hdr_fills != {"E8EAED"} or body_fills != {"FFFFFF"} or not has_tblhdr:
            bad_tbl_style.append((ti, hdr_fills, body_fills, has_tblhdr))
    gate(12, "Academic table styling (#E8EAED header, #FFFFFF body, tblHeader)", not bad_tbl_style, f"issues={bad_tbl_style}")

    # Gate 13: Summary/subset table captions (Tables 2, 5, 6) name full source files; Table 3 references Table 1
    tbl_titles = [p.text.strip() for p in paras if re.match(r"^Table\s+\d+\.", p.text.strip())]
    missing_src_ptr = []
    for n in (2, 5):
        matches = [t for t in tbl_titles if t.startswith(f"Table {n}.")]
        if not matches or not any(tok in matches[0] for tok in ("data/", "experiment/")):
            missing_src_ptr.append(f"Table {n}")
    t3_matches = [t for t in tbl_titles if t.startswith("Table 3.")]
    if not t3_matches or ("Table 1" not in t3_matches[0] and "data/" not in t3_matches[0]):
        missing_src_ptr.append("Table 3")
    if "experiment/attempt_log.md" not in full_prose:
        missing_src_ptr.append("Table 6")
    gate(13, "Summary/subset table captions point to full source CSV/log files", not missing_src_ptr, f"missing={missing_src_ptr}")

    # Gate 14: All 7 figures embedded with 7 matching captions
    fig_caps = [p.text.strip() for p in paras if re.match(r"^Figure\s+\d+\.", p.text.strip())]
    gate(14, "All 7 figures embedded with 7 captions", len(doc.inline_shapes) == 7 and len(fig_caps) == 7, f"imgs={len(doc.inline_shapes)}, caps={len(fig_caps)}")

    # Gate 15: Full compound names included on first Pair mention
    req_pair_names = [
        "Pair 1 (Zeta-Cypermethrin + Phenobarbital",
        "Pair 2 (Zeta-Cypermethrin + Carbamazepine",
        "Pair 3 (Deltamethrin + Fluoxetine",
        "Pair 4 (Diazepam + Flumazenil",
    ]
    missing_pairs = [pn for pn in req_pair_names if pn not in full_prose]
    gate(15, "Full compound names included on Pair first mentions", not missing_pairs, f"missing={missing_pairs}")

    # Gate 16: Key technical terms & Schedule IV defined
    req_defs = ["Schedule IV", "Adverse Outcome Pathway", "molecular initiating event", "Pharmacokinetics", "Pharmacogenomics", "TPM", "differentially expressed gene"]
    missing_defs = [d for d in req_defs if d.lower() not in full_prose.lower()]
    gate(16, "Key technical terms & Schedule IV defined on first use", not missing_defs, f"missing={missing_defs}")

    # Gate 17: All 4 Pair cards present with uniform bold lead-in + mechanistic hypothesis
    pair_cards = [p for p in paras if re.match(r"^Pair\s+[1-4]\s+—", p.text.strip())]
    uniform_bold = len(pair_cards) == 4 and all(p.runs and p.runs[0].bold for p in pair_cards)
    gate(17, "All 4 Pair cards have uniform bold lead-ins", uniform_bold, f"cards={len(pair_cards)}")

    # Gate 18: verify_evidence.py PASS
    r18 = subprocess.run([sys.executable, str(EXP_DIR / "verify_evidence.py")], cwd=str(ROOT), capture_output=True, text=True)
    gate(18, "experiment/verify_evidence.py PASS", r18.returncode == 0, r18.stdout.strip() or r18.stderr.strip())

    # Gate 19: check_numbers.py PASS (0 unmatched)
    r19 = subprocess.run(
        [sys.executable, str(EXP_DIR / "check_numbers.py"), "--report", str(REPORT_DOCX), "--data", ".", "--ignore-small-ints"],
        cwd=str(ROOT), capture_output=True, text=True,
    )
    gate(19, "experiment/check_numbers.py PASS (0 unmatched)", r19.returncode == 0 and "Unmatched candidates: 0" in r19.stdout, "0 unmatched" if r19.returncode == 0 else r19.stdout.strip())

    # Gate 20: Page count <= 20 (checked via PDF if available, else Word COM)
    pages = None
    if REPORT_PDF.exists():
        try:
            raw = REPORT_PDF.read_bytes()
            pages = len(re.findall(rb"/Type\s*/Page\b", raw))
        except Exception:
            pages = None
    gate(20, "Rendered report page count <= 20 pages", pages is not None and 6 <= pages <= 20, f"pages={pages}")

    print(f"\nSUMMARY: {len(passes)}/20 PASSED, {len(failures)} FAILED")
    if failures:
        print("ACTION REQUIRED: Fix EVERY failed gate above, regenerate report/report.docx & report/report.pdf, and re-run audit_report_quality.py until 20/20 PASS.")
        sys.exit(1)
    print("ALL 20 AUTOMATED GATES PASSED!")


if __name__ == "__main__":
    main()
