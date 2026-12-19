"""Check pair-specific evidence semantics, independently of report number occurrence."""
import csv
import re
from collections import defaultdict
from pathlib import Path
from docx import Document

ROOT = Path(__file__).resolve().parents[1]


def read(path):
    with path.open(encoding='utf-8-sig', newline='') as handle:
        return list(csv.DictReader(handle))


def main():
    for path in (ROOT / 'data').glob('*.csv'):
        for line, row in enumerate(read(path), 2):
            assert all(row.get(k, '').strip() for k in ('db_name', 'record_id', 'source_url', 'retrieved')), (path.name, line)
    genes, pgx = defaultdict(set), defaultdict(set)
    for row in read(ROOT / 'data/ctd_chemical_genes.csv'):
        if row['evidence_status'] == 'OBSERVED':
            genes[row['compound']].add(row['gene_symbol'].upper())
    for row in read(ROOT / 'data/clinpgx_variants.csv'):
        if row['evidence_status'] == 'OBSERVED':
            pgx[row['compound']].add(row['gene_symbol'].upper())
    psych = {r['gene_symbol'].upper() for r in read(ROOT / 'data/ctd_psychiatric_genes.csv') if r['evidence_status'] == 'OBSERVED'}
    pairs = read(ROOT / 'experiment/table_2_pair_convergence.csv')
    kegg = read(ROOT / 'data/kegg_pathways.csv')
    metabolism = {r['gene_symbol'].upper() for r in kegg if r['evidence_status'] == 'OBSERVED' and r['pathway_group'] == 'Drug_Metabolism'}
    synaptic = {r['gene_symbol'].upper() for r in kegg if r['evidence_status'] == 'OBSERVED' and r['pathway_group'] == 'Synaptic_Neuro'}
    for row in pairs:
        a, b = row['compound_a'], row['compound_b']
        shared = genes[a] & genes[b]
        assert int(row['ctd_human_shared']) == len(shared), row['pair_id']
        assert int(row['kegg_metab_shared']) == len(shared & metabolism), row['pair_id']
        assert int(row['kegg_neuro_shared']) == len(shared & synaptic), row['pair_id']
        assert int(row['psychiatric_nodes']) == len(shared & psych), row['pair_id']
        assert int(row['pgx_gene_count']) == len(pgx[a] | pgx[b]), row['pair_id']
    screen = sorted((r for r in read(ROOT / 'data/step1_ctd_screening_120pairs.csv') if r['drug'] != 'Quetiapine'), key=lambda r: (int(r['kegg_sum']), int(r['ctd_shared_genes'])), reverse=True)
    chosen, seen = [], set()
    for rank, row in enumerate(screen, 1):
        assert int(row['kegg_sum']) == int(row['kegg_metab']) + int(row['kegg_neuro'])
        if row['drug'] not in seen:
            chosen.append((rank, row))
            seen.add(row['drug'])
        if len(chosen) == 3:
            break
    for pair, (rank, screened) in zip(pairs, chosen):
        assert (pair['compound_a'], pair['compound_b']) == (screened['insecticide'], screened['drug'])
        assert int(pair['kegg_metab_shared']) == int(screened['kegg_metab'])
        assert int(pair['kegg_neuro_shared']) == int(screened['kegg_neuro'])
    report = Document(ROOT / 'report/report.docx')
    text = '\n'.join([p.text for p in report.paragraphs] + [c.text for t in report.tables for r in t.rows for c in r.cells])
    assert len(report.tables) == 6 and all(len(t.columns) <= 6 for t in report.tables)
    assert len(report.inline_shapes) == 8
    assert not re.search(r'[\u1100-\u11ff\u3130-\u318f\uac00-\ud7af]', text)
    assert not any(s in text.lower() for s in ('stitch', 'figure 0', 'analyst-inferred', '100%', 'composite nodes'))
    assert 'KEGG Rank #3 / CTD #1' in text and (
        'SSRI x Pyrethroid; KEGG Rank #5' in text
        or 'SSRI × Pyrethroid; KEGG Rank #5' in text
    )
    assert 'indoor residual spraying' in text and 'vector-control' in text
    print('PASS: provenance, CTD intersections, shared psychiatric genes, PGx context, candidate selection, report structure and wording')


if __name__ == '__main__':
    main()
