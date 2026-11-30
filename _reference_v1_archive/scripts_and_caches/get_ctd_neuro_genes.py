import requests
import json
from collections import Counter

session = requests.Session()

disease_inputs = [
    # Axis 1: DNT & Cognition
    ("Cognitive Disorders", "DNT_Cognition"),
    ("Neurodevelopmental Disorders", "DNT_Cognition"),
    ("Attention Deficit Disorder with Hyperactivity", "DNT_Cognition"),
    # Axis 2: Seizures, Tremors & Direct Neurotoxicity
    ("Neurotoxicity Syndromes", "Excitotoxicity_Acute"),
    ("Seizures", "Excitotoxicity_Acute"),
    ("Tremor", "Excitotoxicity_Acute"),
    # Axis 3: Neurodegeneration
    ("Parkinson Disease", "Neurodegeneration"),
    ("Alzheimer Disease", "Neurodegeneration")
]

disease_genes = {}
for dname, axis in disease_inputs:
    params = {
        'inputType': 'disease',
        'inputTerms': dname,
        'report': 'genes_curated',
        'format': 'json'
    }
    try:
        r = session.get('http://ctdbase.org/tools/batchQuery.go', params=params, timeout=15)
        if r.status_code == 200:
            data = r.json()
            print(f"[{axis}] {dname}: {len(data)} curated gene records")
            for item in data:
                gsym = item.get('GeneSymbol')
                ev = item.get('DirectEvidence', '')
                if gsym:
                    if gsym not in disease_genes:
                        disease_genes[gsym] = {'axes': set(), 'count': 0, 'diseases': set(), 'mechanisms': set()}
                    disease_genes[gsym]['axes'].add(axis)
                    disease_genes[gsym]['diseases'].add(dname)
                    disease_genes[gsym]['count'] += 1
                    if ev:
                        disease_genes[gsym]['mechanisms'].add(ev)
    except Exception as e:
        print(f"Error querying {dname}: {e}")

print(f"\nTotal unique disease-linked genes: {len(disease_genes)}")
# Sort genes by number of axes covered, then by count
sorted_genes = sorted(disease_genes.items(), key=lambda x: (len(x[1]['axes']), x[1]['count']), reverse=True)
print("\nTop 30 multi-axis Neurotoxicity genes in CTD:")
for g, info in sorted_genes[:30]:
    print(f"  {g} (Axes: {len(info['axes'])}, Records: {info['count']}) -> {list(info['axes'])} | {list(info['diseases'])[:3]}")

# Save to json
out_data = {g: {'axes': list(info['axes']), 'count': info['count'], 'diseases': list(info['diseases'])} for g, info in sorted_genes}
with open('ctd_neuro_disease_genes.json', 'w', encoding='utf-8') as f:
    json.dump(out_data, f, ensure_ascii=False, indent=2)
