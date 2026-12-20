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
    msg = f"[{tag}] Gate {idx:02d} - {name}" + (f" ({detail})" if detail else "")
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
        "fig1_kegg_screening.png", "fig2_db_linkage_map.png", "fig3_pair_shared_nodes.png",
        "fig4_core_network.png", "fig5_expanded_network.png", "fig6_pair_gene_membership.png",
        "fig7_string_and_expression.png", "fig8_pgx_and_trials_audit.png",
    ]
    missing_assets = [f for f in req_csvs + req_figs if not (EXP_DIR / f).exists()]
    gate(2, "All 7 summary CSVs and 8 1:1-named PNG figures exist", not missing_assets, f"missing={missing_assets}")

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
        if (p.style.name.startswith("Heading") or txt.startswith(("[LIT-", "[DB-"))
                or re.match(r"^(Table|Figure)\s+\d+\.", txt) or re.match(r"^\d+(\.\d+)?\.\s+", txt)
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

    # Gate 07: Zero prohibited strings, prompt leaks, internal IDs, wrong DB counts, unrounded floats, or prose tells
    banned = [
        "stitch", "figure 0", "analyst-inferred", "100%", "composite nodes", "archived",
        "evidence ledger", "strict endpoint", "search-for-signature",
        "class ppt", "from class slides", "assignment rubric", "a2/b3/g2", "a5/b3/g2",
        "clinicalpgx.org", "top 12 genes", "per-pair roles:",
        "six core edges", "not arbitrary", "same column 1 compound order",
        "without repeating that statement", "reserved for pair",
        "this report does not claim", "reported as two genes, not one",
    ]
    found_banned = [b for b in banned if b.lower() in all_text.lower()]
    if re.search(r"\b\d+(?:\.\d+)?\s*uM\b", all_text):
        found_banned.append("ASCII uM (use µM)")
    if re.search(r"SCN9A[^.\n]{0,25}\bKi\b", all_text):
        found_banned.append("SCN9A Ki (ChEMBL assay is IC50)")
    if " IS returned" in full_prose:
        found_banned.append("ALL-CAPS 'IS returned'")
    if re.search(r"\bseven\s+(?:complementary\s+)?(?:public\s+)?(?:biomedical\s+)?database", all_text, re.I):
        found_banned.append("Wrong DB count: 'seven ... database(s)' (always 12 public databases)")
    if re.search(r"\b(?:LIT|DB)-\d+\b", all_text):
        found_banned.append("Internal reference key (LIT-xx/DB-xx)")
    if re.search(r"\d\.\d{5,}e[+-]?\d+", all_text, re.I):
        found_banned.append("Unrounded scientific float (format padj as %.2e)")
    if full_prose.count("—") > 12:
        found_banned.append(f"excessive em-dashes ({full_prose.count('—')} > 12)")
    # Generator artifacts must never surface in reader-facing text (SKILL Section 3).
    # Table 1's File column is the ONLY place file names may appear, so path checks are
    # scoped to paragraphs (prose + figure captions) plus Table 6's narrative cells.
    if "NO_MATCH" in all_text:
        found_banned.append("raw NO_MATCH (use '0 (No human assay)'/'No DB entry'/'no exact compound match')")
    t6_text = ""
    if len(doc.tables) >= 6:
        t6_text = "\n".join(c.text for r in doc.tables[5].rows for c in r.cells)
    reader_text = full_prose + "\n" + t6_text
    for pat, label in (
        (r"\b(?:data|experiment)/", "repository path in prose/caption/Table 6"),
        (r"\.csv\b", "'.csv' in prose/caption/Table 6"),
        (r"\.py\b", "'.py' in prose/caption/Table 6"),
        (r"\bSource:\s", "'Source:' trailer in caption/prose"),
        (r"legend box|lower area|panel \(d\) lower", "author-facing production note"),
        # Instructions to the report's author are not information for its reader. A reproduction
        # wrote "...are 15, so each should be named explicitly to keep them distinguishable",
        # which is the skill talking, not the analysis.
        (r"\bshould be (?:named|stated|written|reported|mentioned)\b", "authoring directive in reader-facing text"),
        (r"\bto keep (?:them|these|it) distinguishable\b", "authoring directive in reader-facing text"),
        (r"\bas (?:required|instructed) (?:by|in) (?:the )?(?:skill|spec)", "authoring directive in reader-facing text"),
    ):
        if re.search(pat, reader_text, re.I):
            found_banned.append(label)
    # A panel letter may introduce its panel only once per caption.
    for p in paras:
        txt = p.text.strip()
        if re.match(r"^Figure\s+\d+\.", txt):
            for letter in "abcd":
                if len(re.findall(rf"\({letter}\)", txt)) > 1:
                    found_banned.append(f"{txt[:9]} repeats panel label ({letter})")
    if re.search(r"\bPMID\s+\d", all_text):
        found_banned.append("PMID without colon (use 'PMID:<id>')")
    gate(7, "Zero prohibited terms, prompt leaks, wrong DB counts, or prose tells", not found_banned, f"found={found_banned}")

    # Gate 08: Zero ASCII arrow chains (->), unspaced CSV semicolons, or table cross-reference / factual consistency slips
    arrows = [p.text[:50] for p in paras if ("->" in p.text or re.search(r";[A-Za-z]", p.text)) and not re.match(r"^(Table|Figure)\s+\d+", p.text)]
    if len(doc.tables) >= 4:
        for r in doc.tables[3].rows[1:]:
            for c in r.cells:
                if re.search(r";[A-Za-z]", c.text):
                    arrows.append(f"Table4:{c.text[:35]}")
    if re.search(r"Table 3 summarizes the seven|recorded in Table 3", full_prose, re.I):
        arrows.append("Table2-misnamed-as-Table3")
    if re.search(r"Table 5 synthesizes all four", full_prose, re.I):
        arrows.append("Table4-misnamed-as-Table5")
    if re.search(r"10 core links from Table 4", full_prose, re.I):
        arrows.append("Table3-misnamed-as-Table4")
    # A run-on splice: a sentence ended without its period and the next one began anyway.
    # Restricted to sentence-opening function words, which are not sentence-internal nouns.
    # Scope to 11pt body prose: the title and subtitle carry no terminal period by design,
    # and captions are 9pt and already covered by Gate 14.
    _seen_heading = False
    for p in paras:
        t = p.text.strip()
        if p.style.name.startswith("Heading"):
            _seen_heading = True
            continue
        if not _seen_heading or re.match(r"^(Table|Figure)\s+\d+", t):
            continue
        _sz = p.runs[0].font.size.pt if (p.runs and p.runs[0].font.size) else None
        if _sz != 11.0:
            continue
        for m in re.finditer(r"[a-z]{3}\s+(The|This|These|Those|Its|Their|It)\s+[a-z]", t):
            arrows.append(f"missing sentence period near '...{t[max(0, m.start()-18):m.end()+8]}...'")
        if t and len(t.split()) > 12 and t[-1] not in ".?!:”)":
            arrows.append(f"paragraph ends without terminal punctuation: '...{t[-40:]}'")
    # A takeaway paragraph must name the section it closes, not a neighbouring one.
    _sec_now = None
    for p in paras:
        t = p.text.strip()
        hm = re.match(r"^(\d+)(?:\.\d+)?\.\s", t)
        if hm and p.style.name.startswith("Heading"):
            _sec_now = hm.group(1)
        tm = re.match(r"^Section\s+(\d+)\s+takeaway", t, re.I)
        if tm and _sec_now and tm.group(1) != _sec_now:
            arrows.append(f"'Section {tm.group(1)} takeaway' sits inside Section {_sec_now}")
    # Never claim physical binding for an edge whose physical score the data does not return.
    _ppi = DATA_DIR / "string_ppi_network.csv"
    if _ppi.exists():
        import csv as _csv2
        with open(_ppi, encoding="utf-8-sig") as _f:
            _rows = list(_csv2.DictReader(_f))
        _phys = {frozenset((r["protein_a"], r["protein_b"])) for r in _rows if r["network_type"] == "physical"}
        _func = {frozenset((r["protein_a"], r["protein_b"])) for r in _rows if r["network_type"] == "functional"}
        for _pair in _func - _phys:
            _a, _b = sorted(_pair)
            for _lbl in (f"{_a}–{_b}", f"{_b}–{_a}", f"{_a}-{_b}", f"{_b}-{_a}"):
                if re.search(r"physical binding[^.]{0,120}" + re.escape(_lbl), full_prose, re.I):
                    arrows.append(f"claims physical binding for {_lbl}, which returns no physical edge")
    if "GABRB3" not in full_prose or "GABRG2" not in full_prose:
        arrows.append("Pair4-missing-GABRB3-or-GABRG2")
    if re.search(r"only one with a verified ClinicalTrials", full_prose, re.I):
        arrows.append("False-only-one-ClinicalTrials-claim")
    if re.search(r"CYP2C19[^.\n]{0,60}appears only for Fluoxetine", full_prose, re.I):
        arrows.append("Hallucination:CYP2C19-Fluoxetine(drug-only-is-HLA-B)")
    if re.search(r"SLC6A4[^.\n]{0,45}anchor the synaptic", full_prose, re.I):
        arrows.append("Hallucination:SLC6A4-in-Fig5(plotted-gene-is-SLC6A3)")
    if re.search(r"psychiatric condition panel genes[^.\n]{0,80}expression differences", full_prose, re.I):
        arrows.append("Hallucination:GEO-confirms-CTD-panel(0-gene-overlap)")
    if re.search(r"left column of Figure 4", full_prose, re.I):
        arrows.append("Misread:Fig4-metabolic/synaptic-are-vertical-in-Col2")
    if "SCN1A–SCN2A" not in full_prose and "SCN1A-SCN2A" not in full_prose:
        arrows.append("Missing-SCN1A-SCN2A-in-Sec4.1-Fig7a-discussion")
    if len(doc.tables) >= 3:
        t3_txt = " ".join(c.text for r in doc.tables[2].rows[1:] for c in r.cells)
        if "CYP3A4 ↔ POR" not in t3_txt:
            arrows.append("Table3-E09-must-use-bidirectional-CYP3A4↔POR")
    if re.search(r"(?:AKT1[–-]BCL2|CYP2C19[–-]CYP3A4)[^.\n]{0,70}physical[^.\n]{0,25}\b0\.\d{2,3}\b", full_prose, re.I):
        arrows.append("Hallucination:numeric-physical-score-for-unreturned-STRING-edge")
    # GABRA1-GABRB2 and GABRA1-GABRG2 both score 0.999 physical (joint highest); GABRB2-GABRG2 is 0.974.
    if re.search(r"both exceed 0\.97", full_prose, re.I):
        arrows.append("Understated-GABA-A-physical:GABRA1-GABRB2-is-0.999-not-'exceeds-0.97'")
    if re.search(r"GABRB2[–-]GABRA1", all_text):
        arrows.append("Edge-order:write-GABRA1-GABRB2-consistently")
    # The Figure 4 <-> Table 3 relationship is stated once in body prose (its caption may restate it).
    body_fig4 = [p.text for p in paras
                 if not re.match(r"^(Table|Figure)\s+\d+\.", p.text.strip())
                 and re.search(r"Figure 4[^.\n]{0,160}(?:core (?:mechanistic )?links|centers on)", p.text, re.I)]
    if len(body_fig4) > 1:
        arrows.append(f"Repeated-Fig4/Table3-explanation({len(body_fig4)}x-in-body-prose)")
    if len(doc.tables) >= 5:
        t5_rows = [[c.text.strip() for c in r.cells] for r in doc.tables[4].rows[1:]]
        t5_hits = {r[0]: r[1] for r in t5_rows if len(r) >= 2}
        if any("NO_MATCH" in v for v in t5_hits.values()):
            arrows.append("Table5-ClinPGx-avoid-raw-NO_MATCH(use-No-DB-entry/No-PGx-annotations)")
        for pyr in ("Zeta-Cypermethrin", "Deltamethrin"):
            if pyr in t5_hits and "No DB entry" not in t5_hits[pyr]:
                arrows.append(f"Table5-{pyr}-needs-'0 (No DB entry)'")
        if "Flumazenil" in t5_hits and "No PGx annotations" not in t5_hits["Flumazenil"]:
            arrows.append("Table5-Flumazenil-needs-'0 (No PGx annotations)'")
    gate(8, "Zero inline '->', unspaced ';', or table cross-reference / fact slips", not arrows, f"found={arrows[:5]}")

    # Gate 09: All H1/H2 headings are concise noun phrases (no How/Why/What clauses)
    headings = [p.text.strip() for p in paras if re.match(r"^[1-6](\.\d+)?\.\s+[A-Z]", p.text.strip())]
    clause_h = [h for h in headings if re.search(r"^\d+(\.\d+)?\.\s+(How|Why|What)\b|\bwhy they were\b", h, re.I)]
    gate(9, "All H1/H2 headings are concise noun phrases", not clause_h and len(headings) >= 12, f"headings={len(headings)}, clauses={clause_h}")

    # Gate 10: Required section hierarchy (1.1, 1.2, 2.1, 3.1, 4.1, 4.2, 5.1, 6. References) & numbered 1..N references
    req_secs = ["1.1.", "1.2.", "2.1.", "3.1.", "4.1.", "4.2.", "5.1."]
    missing_secs = [s for s in req_secs if not any(h.startswith(s) for h in headings)]
    has_sec6 = any(h.startswith("6.") and "reference" in h.lower() for h in headings)
    has_sec52 = any(h.startswith("5.2.") for h in headings)
    has_sig = any("Significance and limitations" in h for h in headings)
    ref_start = next((i for i, p in enumerate(paras) if p.text.strip().startswith("6.") and "reference" in p.text.lower()), None)
    ref_paras = [p.text.strip() for p in paras[ref_start + 1:]] if ref_start is not None else []
    numbered_refs = [t for t in ref_paras if re.match(r"^\d+\.\s+", t)]
    has_bracket_tags = bool(re.search(r"\[(DB|LIT)-\d+\]", all_text))
    ok10 = (not missing_secs) and has_sec6 and (not has_sec52) and has_sig and len(numbered_refs) >= 20 and (not has_bracket_tags)
    gate(10, "Required sections (1.1-6. References) & numbered refs (no [DB/LIT] tags)", ok10,
         f"missing_secs={missing_secs}, sec6={has_sec6}, sec52={has_sec52}, sig={has_sig}, refs={len(numbered_refs)}, bracket_tags={has_bracket_tags}")

    # Gate 11: Exactly 6 tables, all <= 6 columns, matching required structural schema (no hardcoded result values)
    col_counts = [len(t.columns) for t in doc.tables]
    schema_issues = []
    if len(doc.tables) == 6:
        t_hdrs = [[c.text.strip().lower() for c in t.rows[0].cells] for t in doc.tables]
        t_rows = [len(t.rows) - 1 for t in doc.tables]
        if not (any("retrieved" in h for h in t_hdrs[0]) and t_rows[0] >= 12):
            schema_issues.append(f"T1(needs Retrieved col & >=12 rows, got {t_hdrs[0]}, rows={t_rows[0]})")
        if not (any("pubchem" in h or "chembl" in h or "cas" in h for h in t_hdrs[1]) and any("ilincs" in h for h in t_hdrs[1]) and t_rows[1] == 7):
            schema_issues.append(f"T2(needs IDs+iLINCS & 7 rows, got {t_hdrs[1]}, rows={t_rows[1]})")
        if not (any("link" in h or "edge" in h for h in t_hdrs[2]) and t_rows[2] >= 10):
            schema_issues.append(f"T3(needs 10 core Link/Edge rows, got {t_hdrs[2]}, rows={t_rows[2]})")
        if not (any("counter" in h or "gap" in h for h in t_hdrs[3]) and t_rows[3] == 4):
            schema_issues.append(f"T4(needs Counter-Evidence/Gap & 4 pair rows, got {t_hdrs[3]}, rows={t_rows[3]})")
        else:
            t4_col2_rows = [r.cells[2].text for r in doc.tables[3].rows[1:]]
            t4_col2 = " ".join(t4_col2_rows)
            if not ("terms" in t4_col2.lower() and "genes:" in t4_col2.lower()):
                schema_issues.append("T4(Col 2 must distinguish CTD term count vs gene count, e.g. '4 CTD terms (2 genes: ...)')")
            # Cross-check Table 4 CTD term counts dynamically against experiment/table_2_pair_convergence.csv
            import csv as _csv
            t2_csv = EXP_DIR / "table_2_pair_convergence.csv"
            if t2_csv.exists():
                with open(t2_csv, encoding="utf-8-sig") as _f:
                    _conv = list(_csv.DictReader(_f))
                for _i, _row in enumerate(_conv[:3]):
                    # Column is shared_condition_terms and is comma-separated (build_analysis.py).
                    # This read used to say shared_psych_diseases/";", so .get() returned "" and the
                    # check below silently never ran, letting a wrong CTD term count reach the report.
                    _dis = [d.strip() for d in _row.get("shared_condition_terms", "").split(",") if d.strip() and d.strip().lower() != "none"]
                    if _dis and f"{len(_dis)} CTD terms" not in t4_col2_rows[_i]:
                        schema_issues.append(f"T4(Pair {_i+1} Col 2 missing exact '{len(_dis)} CTD terms')")
                    # The gene count must equal the genes actually listed beside it. Requiring only
                    # the "N genes: ..." shape lets the term count be copied into the gene slot, which
                    # a reproduction did for all three pairs ("4 genes: CASP3, CYP2D6").
                    _m = re.search(r"\((\d+)\s+genes?:\s*([^)]*)\)", t4_col2_rows[_i])
                    if _m:
                        _listed = [g.strip() for g in _m.group(1 + 1).split(",") if g.strip()]
                        if int(_m.group(1)) != len(_listed):
                            schema_issues.append(
                                f"T4(Pair {_i+1} Col 2 claims {_m.group(1)} genes but lists "
                                f"{len(_listed)}: {_listed})")
        if not (any("clinpgx" in h or "pgx" in h for h in t_hdrs[4]) and any("nct" in h or "trial" in h for h in t_hdrs[4]) and t_rows[4] == 7):
            schema_issues.append(f"T5(needs PGx+Trials & 7 rows, got {t_hdrs[4]}, rows={t_rows[4]})")
        if not (any("lesson" in h for h in t_hdrs[5]) and len(t_hdrs[5]) >= 5 and t_rows[5] == 9):
            schema_issues.append(f"T6(needs 5 cols incl. Lesson Learned & exact 9 rows, got {t_hdrs[5]}, rows={t_rows[5]})")
        else:
            t6_bad = []
            for _ri, _r in enumerate(doc.tables[5].rows[1:], 1):
                _cells = [c.text.strip() for c in _r.cells]
                if _cells[1] == "#" or any("`" in c for c in _cells):
                    t6_bad.append(f"row{_ri}(header/backtick)")
                if any(len(re.findall(r"[A-Za-z]", c)) < 15 for c in _cells[1:5]):
                    t6_bad.append(f"row{_ri}(garbled/non-English)")
            if t6_bad:
                schema_issues.append(f"T6(corrupted English cells: {t6_bad[:3]})")
    gate(11, "Exactly 6 tables (<=6 cols) matching required structural schema", len(doc.tables) == 6 and all(c <= 6 for c in col_counts) and not schema_issues, f"tables={len(doc.tables)}, cols={col_counts}, schema_issues={schema_issues}")

    # Gate 12: Clean academic table styling (#E8EAED header, #FFFFFF body, tblHeader, explicit cell padding, <=8.5pt body, Col 0 bold)
    bad_tbl_style = []
    for ti, t in enumerate(doc.tables, 1):
        hdr_shd = [c._tc.find(".//" + qn("w:shd")) for c in t.rows[0].cells]
        hdr_fills = {s.get(qn("w:fill")) for s in hdr_shd if s is not None}
        body_fills = {s.get(qn("w:fill")) for r in t.rows[1:] for c in r.cells for s in [c._tc.find(".//" + qn("w:shd"))] if s is not None}
        has_tblhdr = t.rows[0]._tr.find(".//" + qn("w:tblHeader")) is not None
        hdr_keep_next = all(
            c.paragraphs[0].paragraph_format.keep_with_next is True
            for c in t.rows[0].cells if c.paragraphs
        )
        all_cantsplit = all(r._tr.find(".//" + qn("w:cantSplit")) is not None for r in t.rows)
        has_pad = (
            t._tbl.tblPr.find(qn("w:tblCellMar")) is not None
            or t.rows[0].cells[0]._tc.find(".//" + qn("w:tcMar")) is not None
        )
        col0_bold = bool(len(t.rows) > 1 and t.rows[1].cells[0].paragraphs[0].runs and t.rows[1].cells[0].paragraphs[0].runs[0].bold)
        body_fs = (
            t.rows[1].cells[0].paragraphs[0].runs[0].font.size.pt
            if (len(t.rows) > 1 and t.rows[1].cells[0].paragraphs[0].runs and t.rows[1].cells[0].paragraphs[0].runs[0].font.size)
            else None
        )
        ok_fs = body_fs is not None and body_fs <= 8.5
        if hdr_fills != {"E8EAED"} or body_fills != {"FFFFFF"} or not has_tblhdr or not hdr_keep_next or not all_cantsplit or not has_pad or not col0_bold or not ok_fs:
            bad_tbl_style.append((ti, hdr_fills, body_fills, has_tblhdr, f"hdrKeepNext={hdr_keep_next}", f"cantSplit={all_cantsplit}", f"pad={has_pad}", f"col0_bold={col0_bold}", f"fs={body_fs}"))
    gate(12, "Academic table styling (#E8EAED header, #FFFFFF body, tblHeader, hdrKeepNext, cantSplit, padding, 8pt, Col0 bold)", not bad_tbl_style, f"issues={bad_tbl_style}")

    # Gate 13: All 6 tables have clean descriptive Table 1..6 captions (no repetitive file-path parentheticals)
    tbl_titles = [p.text.strip() for p in paras if re.match(r"^Table\s+\d+\.", p.text.strip())]
    missing_caps = [f"Table {n}" for n in range(1, 7) if not any(t.startswith(f"Table {n}.") for t in tbl_titles)]
    dirty_caps = [t[:30] for t in tbl_titles if re.search(r"\.csv|attempt_log\.md|full source:", t, re.I)]
    gate(13, "All 6 tables have clean descriptive Table 1-6 captions (no file paths)", not missing_caps and not dirty_caps, f"missing={missing_caps}, dirty={dirty_caps}")

    # Gate 14: All 8 figures embedded with 8 descriptive non-bold captions ((a)/(b) for Figs 1, 3, 7, 8), no consecutive figures, Fig 2 after Sec 2
    fig_cap_paras = [p for p in paras if re.match(r"^Figure\s+\d+\.", p.text.strip())]
    bold_fig_caps = [p.text[:30] for p in fig_cap_paras if any(r.bold for r in p.runs if r.text.strip())]
    split_fig_caps = [p.text[:12] for p in fig_cap_paras if p.paragraph_format.keep_together is not True]
    short_caps = [p.text[:25] for p in fig_cap_paras if len(p.text.strip()) < 85]
    missing_ab = []
    for fn in (1, 3, 7, 8):
        matched = [p.text for p in fig_cap_paras if p.text.strip().startswith(f"Figure {fn}.")]
        if not matched or "(a)" not in matched[0] or "(b)" not in matched[0]:
            missing_ab.append(f"Figure {fn}")
    cap_idxs = [i for i, p in enumerate(paras) if re.match(r"^Figure\s+\d+\.", p.text.strip())]
    consec_figs = []
    for a_i, b_i in zip(cap_idxs, cap_idxs[1:]):
        between = [paras[k].text.strip() for k in range(a_i + 1, b_i) if paras[k].text.strip() and not re.match(r"^(Table|Figure)\s+\d+\.", paras[k].text.strip())]
        if not between:
            consec_figs.append(f"{paras[a_i].text[:8]}->{paras[b_i].text[:8]}")
    sec2_idx = next((i for i, p in enumerate(paras) if p.text.strip().startswith("2. ")), None)
    sec3_idx = next((i for i, p in enumerate(paras) if p.text.strip().startswith("3. ")), None)
    fig2_idx = next((i for i, p in enumerate(paras) if p.text.strip().startswith("Figure 2.")), None)
    tbl3_idx = next((i for i, p in enumerate(paras) if p.text.strip().startswith("Table 3.")), None)
    fig2_misplaced = (sec2_idx is not None and fig2_idx is not None and fig2_idx < sec2_idx)
    tbl3_misplaced = (sec3_idx is not None and tbl3_idx is not None and tbl3_idx < sec3_idx)
    ok14 = (len(doc.inline_shapes) == 8 and len(fig_cap_paras) == 8 and not bold_fig_caps
            and not split_fig_caps and not short_caps and not missing_ab and not consec_figs and not fig2_misplaced and not tbl3_misplaced)
    gate(14, "All 8 figures with descriptive non-bold keep_together (a)/(b) captions & placement", ok14,
         f"imgs={len(doc.inline_shapes)}, caps={len(fig_cap_paras)}, bold={bold_fig_caps}, split_cap={split_fig_caps}, short={short_caps}, missing_ab={missing_ab}, consec={consec_figs}, fig2_before_sec2={fig2_misplaced}, tbl3_before_sec3={tbl3_misplaced}")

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
    # "Defined on FIRST use" cuts both ways: a term defined a second time is redundancy, not
    # safety. Checking only for presence rewards defensive re-definition, which is how one
    # reproduction came to gloss "differentially expressed gene" twice in adjacent sections.
    # A gloss is an expansion that actually explains, so match the definitional phrasing
    # rather than every mention of the term.
    gloss_rx = {
        "Adverse Outcome Pathway": r"adverse outcome pathway \(AOP\) is\b",
        "molecular initiating event": r"molecular initiating event \(MIE\) is\b",
        "Pharmacokinetics": r"pharmacokinetics \(PK\) describes\b",
        "Pharmacogenomics": r"pharmacogenomics \(PGx\) is\b",
        "differentially expressed gene": r"differentially expressed gene \(DEG\) is\b",
        "TPM": r"TPM is a\b",
    }
    redefined = []
    for term, rx in gloss_rx.items():
        n = len(re.findall(rx, full_prose, re.I))
        if n > 1:
            redefined.append(f"{term} glossed {n}x (define once, at first use)")
    defs_ok = not missing_defs and not redefined
    gate(16, "Key technical terms & Schedule IV defined on first use", defs_ok,
         f"missing={missing_defs}, redefined={redefined}")

    # Gate 17: All 4 Pair cards (3 short paragraphs each, bold lead-in ONLY) & 5.1 cards (bold lead-in ONLY)
    pair_card_idxs = [i for i, p in enumerate(paras) if re.match(r"^Pair\s+[1-4]\b", p.text.strip()) and p.runs and p.runs[0].bold]
    bad_pair_bold = [
        paras[i].text[:35] for i in pair_card_idxs
        if not any((not r.bold) and r.text.strip() for r in paras[i].runs[1:])
    ]
    bad_pair_split = []
    for k, idx in enumerate(pair_card_idxs):
        follow = 0
        j = idx + 1
        while j < len(paras):
            tj = paras[j].text.strip()
            if j in pair_card_idxs or re.match(r"^\d+(\.\d+)?\.\s+", tj) or paras[j].style.name.startswith("Heading") or re.match(r"^(Table|Figure)\s+\d+\.", tj):
                break
            if tj:
                follow += 1
            j += 1
        if follow < 2:
            bad_pair_split.append(f"Pair {k+1}(paras={1+follow})")
    # Section 5.1 cards are located structurally -- the body paragraphs between the "5.1." heading
    # and the next heading -- never by their opening words. Pinning a gate to report wording both
    # freezes the prose and lets a correctly written reproduction fail for rephrasing a lead-in.
    _h51 = next((i for i, p in enumerate(paras)
                 if p.style.name.startswith("Heading") and re.match(r"^5\.1\.", p.text.strip())), None)
    sec51_cards = []
    if _h51 is not None:
        for p in paras[_h51 + 1:]:
            if p.style.name.startswith("Heading"):
                break
            if p.text.strip():
                sec51_cards.append(p)
    bad_51_bold = [
        p.text[:35] for p in sec51_cards
        if not (p.runs and p.runs[0].bold and any((not r.bold) and r.text.strip() for r in p.runs[1:]))
    ]
    if len(sec51_cards) != 3:
        bad_51_bold.append(f"5.1-card-count={len(sec51_cards)} (expected 3)")
    uniform_bold = len(pair_card_idxs) == 4 and not bad_pair_bold and not bad_pair_split and not bad_51_bold
    gate(17, "All 4 Pair cards (3 paras each, bold lead-in ONLY) & 5.1 cards", uniform_bold,
         f"cards={len(pair_card_idxs)}, 5.1_cards={len(sec51_cards)}, bad_pair={bad_pair_bold}, "
         f"bad_split={bad_pair_split}, bad_51={bad_51_bold}")

    # Gate 18: verify_evidence.py PASS
    r18 = subprocess.run([sys.executable, str(EXP_DIR / "verify_evidence.py")], cwd=str(ROOT), capture_output=True, text=True, encoding="utf-8", errors="replace")
    gate(18, "experiment/verify_evidence.py PASS", r18.returncode == 0, (r18.stdout or "").strip() or (r18.stderr or "").strip())

    # Gate 19: check_numbers.py PASS (0 unmatched)
    r19 = subprocess.run(
        [sys.executable, str(EXP_DIR / "check_numbers.py"), "--report", str(REPORT_DOCX), "--data", ".", "--ignore-small-ints"],
        cwd=str(ROOT), capture_output=True, text=True, encoding="utf-8", errors="replace",
    )
    gate(19, "experiment/check_numbers.py PASS (0 unmatched)", r19.returncode == 0 and "Unmatched candidates: 0" in (r19.stdout or ""), "0 unmatched" if r19.returncode == 0 else (r19.stdout or "").strip())

    # Gate 20: Page count <= 20 (auto-export PDF via DispatchEx if missing or stale so agent never wastes tool calls searching for Office)
    if (not REPORT_PDF.exists()) or (REPORT_PDF.stat().st_mtime < REPORT_DOCX.stat().st_mtime):
        try:
            import win32com.client as win32
            word = win32.DispatchEx("Word.Application")
            word.Visible = False
            word.DisplayAlerts = 0
            try:
                wdoc = word.Documents.Open(str(REPORT_DOCX.resolve()), ReadOnly=True)
                wdoc.SaveAs(str(REPORT_PDF.resolve()), FileFormat=17)
                wdoc.Close(False)
            finally:
                word.Quit()
        except Exception:
            pass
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
