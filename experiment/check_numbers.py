"""Report numeric consistency auditor (adapted from ai-drug-finals-hub/shared/scripts/check_numbers_template.py).
Supports both .md and .docx reports and verifies all reported numbers exist in data/ or experiment/ CSVs.
Run: python experiment/check_numbers.py --report report/report.docx --data .
"""
from __future__ import annotations

import argparse
import re
from pathlib import Path
from docx import Document

NUMBER_RE = re.compile(r"(?<![A-Za-z0-9_.-])(-?\d+(?:,\d{3})*(?:\.\d+)?)(?![A-Za-z0-9_.-])")


def extract_numbers(text: str) -> set[str]:
    nums: set[str] = set()
    for m in NUMBER_RE.findall(text):
        cleaned = m.replace(",", "")
        nums.add(cleaned)
        try:
            val = float(cleaned)
            nums.add(f"{val:.2f}")
            nums.add(f"{val:.1f}")
            # Report conventions include three-decimal fold changes and scientific p-values.
            nums.add(f"{val:.3f}")
            nums.add(f"{val:.2e}")
            if val.is_integer():
                nums.add(str(int(val)))
        except ValueError:
            pass
    return nums


def read_report_text(path: Path) -> str:
    if path.suffix.lower() == ".docx":
        doc = Document(path)
        parts = [p.text for p in doc.paragraphs]
        for t in doc.tables:
            for r in t.rows:
                parts.extend(c.text for c in r.cells)
        return "\n".join(parts)
    return path.read_text(encoding="utf-8")


def collect_source_numbers(root_dir: Path) -> set[str]:
    source_nums: set[str] = set()
    for sub in ("data", "experiment"):
        d = root_dir / sub
        if not d.exists():
            continue
        for ext in ("*.json", "*.csv", "*.tsv", "*.md"):
            for path in d.rglob(ext):
                try:
                    source_nums |= extract_numbers(path.read_text(encoding="utf-8", errors="ignore"))
                except OSError:
                    continue
    return source_nums


def main() -> int:
    parser = argparse.ArgumentParser(description="Verify report numbers against data/ and experiment/ CSV/JSON/MD files.")
    parser.add_argument("--report", required=True, type=Path)
    parser.add_argument("--data", default=Path("."), type=Path)
    parser.add_argument("--ignore-small-ints", action="store_true")
    args = parser.parse_args()

    report_text = read_report_text(args.report)
    source_nums = collect_source_numbers(args.data)
    report_raw = sorted(set(NUMBER_RE.findall(report_text)))
    unmatched = []
    for raw in report_raw:
        cleaned = raw.replace(",", "")
        if args.ignore_small_ints and cleaned.isdigit() and 0 <= int(cleaned) <= 20:
            continue
        if cleaned not in source_nums:
            unmatched.append(raw)

    print(f"[check_numbers] Source numbers indexed: {len(source_nums)}")
    print(f"[check_numbers] Unique numbers in report: {len(report_raw)}")
    print(f"[check_numbers] Unmatched candidates: {len(unmatched)}")
    if unmatched:
        print("  -> Review:", ", ".join(unmatched[:30]))
        return 1
    print("[check_numbers] PASS: All checked numbers matched data/ and experiment/ source files.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
