import json
import urllib.request
import pandas as pd
import numpy as np

# 1. Map assay groups to tissues
url = 'https://www.ebi.ac.uk/gxa/json/experiments/E-MTAB-513'
res = urllib.request.urlopen(url)
data = json.loads(res.read().decode('utf-8'))

tissue_map = {}
for col in data['columnHeaders']:
    g_id = col['assayGroupId']
    tissue = col['factorValue']
    tissue_map[g_id] = tissue

print("Tissues found:", list(tissue_map.values()))

# 2. Load our neuro genes
with open('ctd_neuro_disease_genes.json', 'r') as f:
    neuro_genes = json.load(f)

# The gene names from CTD (e.g., "ACHE", "DRD2")
target_gene_names = set(neuro_genes.keys())

# 3. Read E-MTAB-513.tsv and extract median TPM
# The format of the file is Gene ID, Gene Name, g6, g10...
# Values are min,q1,median,q3,max or just a single value? Let's check
results = []

with open('E-MTAB-513.tsv', 'r') as f:
    header = f.readline().strip().split('\t')
    # find which indices correspond to our columns
    col_to_tissue = {i: tissue_map[header[i]] for i in range(2, len(header)) if header[i] in tissue_map}
    
    for line in f:
        parts = line.strip().split('\t')
        if len(parts) < 2:
            continue
        gene_name = parts[1]
        
        if gene_name in target_gene_names:
            row_data = {'Gene': gene_name}
            for i, col_idx in enumerate(col_to_tissue.keys()):
                tissue = col_to_tissue[col_idx]
                val_str = parts[col_idx]
                # parse median
                if ',' in val_str:
                    vals = [float(v) for v in val_str.split(',')]
                    median_val = vals[2] # 0:min, 1:q1, 2:median, 3:q3, 4:max
                elif val_str == '':
                    median_val = 0.0
                else:
                    median_val = float(val_str)
                row_data[tissue] = median_val
            results.append(row_data)

df = pd.DataFrame(results)
# Average duplicates if any
df = df.groupby('Gene').mean().reset_index()

# Filter out genes that have very low expression everywhere (e.g., max across tissues < 1 TPM)
df['max_expr'] = df.drop(columns=['Gene']).max(axis=1)
df = df[df['max_expr'] >= 1.0].drop(columns=['max_expr'])

df.to_csv('neuro_genes_human_tissues.csv', index=False)
print(f"Extracted data for {len(df)} genes across {len(tissue_map)} tissues.")
print(df.head())
