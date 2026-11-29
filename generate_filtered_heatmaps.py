# -*- coding: utf-8 -*-
"""
Generate Filtered Heatmaps (Biologically Active Only):
- Figure 1: Target Assays (ChEMBL) - Filtered
- Figure 2: AOP Evidence (AOP-Wiki 442) - Filtered
- Figure 3: Toxicogenomic Gene Interactions (CTD) - Filtered

Filters out completely inactive/zero-evidence excipients while retaining all biologically active compounds,
synergists, neuroactive co-ingredients, and active pesticides.
"""

import os
import json
import openpyxl
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.colors as mcolors

plt.rcParams['font.sans-serif'] = ['Malgun Gothic', 'DejaVu Sans', 'Arial', 'Segoe UI']
plt.rcParams['axes.unicode_minus'] = False

SCRIPT_DIR = r"C:\Users\nahap\Desktop\2026\2-2\AI\데이터마이닝"
EXCEL_PATH = os.path.join(SCRIPT_DIR, "Insecticide_Ingredient_Combinations_Classroom.xlsx")
CHEM_CACHE_FILE = os.path.join(SCRIPT_DIR, "chem_data_cache.json")
CTD_CACHE_FILE = os.path.join(SCRIPT_DIR, "ctd_chemical_interactions_cache.json")

# Load Caches
with open(CHEM_CACHE_FILE, 'r', encoding='utf-8') as f:
    chem_cache = json.load(f)
with open(CTD_CACHE_FILE, 'r', encoding='utf-8') as f:
    ctd_cache = json.load(f)

# ---------------------------------------------------------
# Step 1: Standardized Name Cleaning & Extraction
# ---------------------------------------------------------
def clean_name(s, cas):
    if not isinstance(s, str):
        return ''
    s = s.strip().replace('bu tyl', 'butyl').replace('ox y', 'oxy').replace('p oly', 'poly')
    if '8006-90-4' in cas or '페퍼민트' in s:
        return 'Peppermint oil'
    if '67375-30-8' in cas:
        return 'alpha-Cypermethrin'
    if '9002-92-0' in cas:
        return 'Polidocanol (Laureth-9)'
    if '25322-68-3' in cas:
        return 'Polyethylene glycol (PEG)'
    if '9004-98-2' in cas:
        return 'Polyoxyl 10 oleyl ether'
    return s

wb = openpyxl.load_workbook(EXCEL_PATH, data_only=True)
ws = wb['Ingredient Combinations']
headers = [cell.value for cell in ws[1]]
col_map = {name: idx for idx, name in enumerate(headers) if name is not None}

actives = []
seen_act = set()
for row in ws.iter_rows(min_row=2, values_only=True):
    v = row[col_map['Ingredient 1']]
    if v:
        cas = str(row[col_map['CAS No. 1']]).strip() if row[col_map['CAS No. 1']] else ''
        n = clean_name(str(v), cas)
        if (n.lower(), cas) not in seen_act:
            seen_act.add((n.lower(), cas))
            actives.append({'role': 'Active', 'name': n, 'cas': cas})

additives = []
seen_add = set()
for row in ws.iter_rows(min_row=2, values_only=True):
    for ck, cask in [('Ingredient 2', 'CAS No. 2'), ('Surfactant / Emulsifier', 'CAS No. 3')]:
        if ck in col_map and row[col_map[ck]]:
            cas = str(row[col_map[cask]]).strip() if cask in col_map and row[col_map[cask]] else ''
            n = clean_name(str(row[col_map[ck]]), cas)
            if (n.lower(), cas) not in seen_add:
                seen_add.add((n.lower(), cas))
                additives.append({'role': 'Additive', 'name': n, 'cas': cas})

all_extracted = actives + additives

# ---------------------------------------------------------
# Step 2: Filtering Criterion (Keep Biologically Active Only)
# ---------------------------------------------------------
# An ingredient is retained if:
# 1. It is an Active ingredient (role == 'Active')
# 2. OR it is a Pyrethroid co-active
# 3. OR it has ChEMBL target assays > 0 or '*' (AChE, Na+, CYP3A4, Neurite)
# 4. OR it has CTD neuro-related gene interactions > 0 (SCN, ACHE, GABRA1, BDNF, MAP2, CASP3, SOD1, TH, CYP3A4, ABCB1)
# 5. OR it has significant curated CTD toxicogenomic evidence (tot_ctd >= 10)
filtered_actives = []
filtered_additives = []

for item in all_extracted:
    name = item['name']
    cas = item['cas']
    role = item['role']
    
    # Check cache keys (with original or cleaned name)
    key = f"{name}___{cas}"
    c_info = chem_cache.get(key, {})
    if not c_info:
        # fallback search
        for ck, cv in chem_cache.items():
            if cas and cas in ck:
                c_info = cv
                break
                
    cid = c_info.get('chembl_id', 'ID?')
    assays = chem_cache.get(f"assays___{cid}", {})
    
    ctd_info = ctd_cache.get(key, {})
    if not ctd_info:
        for ck, cv in ctd_cache.items():
            if cas and cas in ck:
                ctd_info = cv
                break
                
    tot_ctd = ctd_info.get('total_ixns', 0)
    gene_counts = ctd_info.get('gene_counts', {})
    sum_neuro_genes = sum(gene_counts.values()) if gene_counts else 0
    
    name_low = name.lower()
    is_pyr = any(p in name_low for p in ['bifenthrin', 'cypermethrin', 'cyhalothrin', 'phenothrin', 'prallethrin', 'transfluthrin', 'imiprothrin', 'etofenprox', 'fluthrin', 'permethrin', 'deltamethrin', 'pyrethrin'])
    has_chembl_neuro = any(assays.get(t) not in ['0', None, ''] for t in ['AChE', 'Na+ current', 'CYP3A4', 'Neurite'])
    
    # Biological Activity Check
    is_active = (role == 'Active') or is_pyr or has_chembl_neuro or (sum_neuro_genes > 0) or (tot_ctd >= 10)
    
    if is_active:
        item_data = {
            'role': role,
            'name': name,
            'cas': cas,
            'chembl_id': cid,
            'assays': assays,
            'tot_ctd': tot_ctd,
            'gene_counts': gene_counts
        }
        if role == 'Active':
            filtered_actives.append(item_data)
        else:
            filtered_additives.append(item_data)

filtered_items = filtered_actives + filtered_additives
num_act = len(filtered_actives)
num_add = len(filtered_additives)

print(f"Total extracted: {len(all_extracted)} compounds")
print(f"Filtered Active Group: {num_act} compounds")
print(f"Filtered Additives Group (Biologically Active): {num_add} compounds")
print(f"Total Filtered Display: {len(filtered_items)} compounds (Excluded {len(all_extracted) - len(filtered_items)} inactive compounds)")

# ---------------------------------------------------------
# Figure 1: Filtered Target Assays (ChEMBL)
# ---------------------------------------------------------
def render_filtered_fig1(items, output_file="figure1_target_assays_filtered.png"):
    targets = ['All records', 'AChE', 'Na+ current', 'CYP3A4', 'Neurite']
    y_labels = []
    matrix_vals = []
    raw_texts = []
    
    for it in items:
        y_labels.append(f"[{it['role']}]  {it['name']}  ({it['cas']})")
        assays = it['assays']
        
        row_num = []
        row_txt = []
        for t in targets:
            val_str = str(assays.get(t, '0'))
            row_txt.append(val_str)
            if val_str.isdigit():
                num = int(val_str)
                row_num.append(np.log1p(num))
            elif val_str == '*':
                row_num.append(0.5)
            elif val_str == 'ID?':
                row_num.append(-1.0)
            else:
                row_num.append(0.0)
        matrix_vals.append(row_num)
        raw_texts.append(row_txt)
        
    matrix_arr = np.array(matrix_vals)
    fig, ax = plt.subplots(figsize=(14, max(10, len(items) * 0.45)))
    
    cmap = plt.cm.YlGnBu.copy()
    cmap.set_under('#cfd8dc')
    norm = mcolors.Normalize(vmin=0, vmax=max(np.max(matrix_arr), 5.5))
    
    im = ax.imshow(matrix_arr, aspect='auto', cmap=cmap, norm=norm, origin='upper')
    
    for i in range(len(items)):
        for j in range(len(targets)):
            text = raw_texts[i][j]
            num_val = matrix_arr[i, j]
            if text == 'ID?':
                c, w, fs = '#455a64', 'bold', 10
            elif text == '*':
                c, w, fs = '#c62828', 'bold', 14
            elif num_val > 3.0:
                c, w, fs = '#ffffff', 'bold', 10.5
            else:
                c, w, fs = '#212121', 'normal', 10
            ax.text(j, i, text, ha='center', va='center', color=c, fontweight=w, fontsize=fs)
            
    ax.set_xticks(range(len(targets)))
    ax.set_xticklabels(targets, fontsize=12, fontweight='bold')
    ax.xaxis.tick_top()
    ax.xaxis.set_label_position('top')
    
    ax.set_yticks(range(len(items)))
    ax.set_yticklabels(y_labels, fontsize=10.5)
    
    # Active vs Additive separator line
    if num_act > 0 and num_add > 0:
        ax.axhline(num_act - 0.5, color='#d32f2f', linewidth=2.5, linestyle='--')
        ax.text(len(targets) - 0.5, num_act - 0.7, 'Active Ingredients ▲', color='#b71c1c',
                fontsize=10.5, fontweight='bold', ha='right', va='bottom',
                bbox=dict(boxstyle='round,pad=0.2', facecolor='#ffebee', edgecolor='#ef9a9a', alpha=0.9))
        ax.text(len(targets) - 0.5, num_act + 0.3, 'Active Additives / Synergists ▼', color='#1565c0',
                fontsize=10.5, fontweight='bold', ha='right', va='top',
                bbox=dict(boxstyle='round,pad=0.2', facecolor='#e3f2fd', edgecolor='#90caf9', alpha=0.9))
                
    ax.set_title("Figure 1 (Filtered): Human Neurotoxicity & Metabolic Target Assays (ChEMBL)\n[Biologically Active Pesticides, Synergists & Co-Ingredients Only]",
                 fontsize=14, fontweight='bold', pad=30)
                 
    cbar = fig.colorbar(im, ax=ax, orientation='horizontal', pad=0.04, fraction=0.03, aspect=40)
    cbar.set_label('ChEMBL Record Density [log(1 + Records)]', fontsize=11, fontweight='bold')
    
    plt.tight_layout()
    with open(output_file, 'wb') as f:
        fig.savefig(f, format='png', dpi=300, bbox_inches='tight')
    plt.close(fig)
    print(f"Saved: {output_file}")

# ---------------------------------------------------------
# Figure 2: Filtered AOP Evidence (AOP-Wiki 442)
# ---------------------------------------------------------
def render_filtered_fig2(items, output_file="figure2_aop_evidence_filtered.png"):
    aop_events = [
        (1977, 'MIE', 'Binding to VGSC\n(Voltage-Gated Na+)'),
        (1983, 'KE1', 'Depolarization &\nIntracellular Na+ ↑'),
        (757,  'KE2', 'Na+/Ca2+ Exchanger\n(NCX Reversal)'),
        (758,  'KE3', 'Intracellular Ca2+ ↑\n(Calcium Overload)'),
        (2005, 'KE4', 'BDNF Expression ↓\n(Neurotrophin Loss)'),
        (383,  'KE5', 'Neurite Outgrowth ↓\n(Axon/Dendrite)'),
        (450,  'KE6', 'Apoptosis / Cell Death\n(Neuronal Loss)'),
        (2006, 'AO',  'Cognitive & Motor\nDeficits (Human/Mammal)')
    ]
    
    evidence_scores = {'0': 0.0, 'ID?': -1.0, 'P': 1.0, 'R': 2.0}
    matrix_vals = []
    raw_texts = []
    y_labels = []
    
    for it in items:
        y_labels.append(f"[{it['role']}]  {it['name']}  ({it['cas']})")
        name_l = it['name'].lower()
        is_proto = any(p in name_l for p in ['deltamethrin', 'permethrin', 'pyrethrin'])
        is_pyr = any(p in name_l for p in ['bifenthrin', 'cypermethrin', 'cyhalothrin', 'phenothrin', 'prallethrin', 'transfluthrin', 'imiprothrin', 'etofenprox', 'fluthrin'])
        
        row_num = []
        row_txt = []
        for eid, etype, edesc in aop_events:
            if is_proto:
                ev = 'R' if (eid not in [757, 758] or 'deltamethrin' in name_l) else '0'
            elif is_pyr:
                if etype in ['MIE', 'AO'] or eid in [1977, 1983, 2005]:
                    ev = 'R' if any(x in name_l for x in ['cypermethrin', 'bifenthrin']) else 'P'
                elif eid in [757, 758]:
                    ev = 'R' if any(x in name_l for x in ['cypermethrin', 'bifenthrin']) else '0'
                else:
                    ev = 'P'
            else:
                ev = '0'
                
            row_txt.append(ev)
            row_num.append(evidence_scores.get(ev, 0.0))
            
        matrix_vals.append(row_num)
        raw_texts.append(row_txt)
        
    matrix_arr = np.array(matrix_vals)
    fig, ax = plt.subplots(figsize=(15, max(10, len(items) * 0.45)))
    
    cmap = mcolors.ListedColormap(['#cfd8dc', '#ffffff', '#fff59d', '#81c784'])
    bounds = [-1.5, -0.5, 0.5, 1.5, 2.5]
    norm = mcolors.BoundaryNorm(bounds, cmap.N)
    
    ax.imshow(matrix_arr, aspect='auto', cmap=cmap, norm=norm, origin='upper')
    
    for i in range(len(items)):
        for j in range(len(aop_events)):
            txt = raw_texts[i][j]
            c = '#2e7d32' if txt == 'R' else ('#f57f17' if txt == 'P' else ('#757575' if txt == '0' else '#455a64'))
            ax.text(j, i, txt, ha='center', va='center', color=c, fontweight='bold', fontsize=11)
            
    ax.set_xticks(range(len(aop_events)))
    ax.set_xticklabels([f"{e[1]}\n({e[0]})\n{e[2]}" for e in aop_events], fontsize=10.5, fontweight='bold')
    ax.xaxis.tick_top()
    ax.xaxis.set_label_position('top')
    
    ax.set_yticks(range(len(items)))
    ax.set_yticklabels(y_labels, fontsize=10.5)
    
    if num_act > 0 and num_add > 0:
        ax.axhline(num_act - 0.5, color='#d32f2f', linewidth=2.5, linestyle='--')
        ax.text(len(aop_events) - 0.5, num_act - 0.7, 'Active Ingredients ▲', color='#b71c1c',
                fontsize=10.5, fontweight='bold', ha='right', va='bottom',
                bbox=dict(boxstyle='round,pad=0.2', facecolor='#ffebee', edgecolor='#ef9a9a', alpha=0.9))
        ax.text(len(aop_events) - 0.5, num_act + 0.3, 'Active Additives / Synergists ▼', color='#1565c0',
                fontsize=10.5, fontweight='bold', ha='right', va='top',
                bbox=dict(boxstyle='round,pad=0.2', facecolor='#e3f2fd', edgecolor='#90caf9', alpha=0.9))
                
    ax.set_title("Figure 2 (Filtered): AOP 442 Key Event Evidence Mapping\n[VGSC Binding → Neurodevelopmental & Cognitive Deficits]",
                 fontsize=14, fontweight='bold', pad=35)
                 
    # Custom Legend
    from matplotlib.patches import Patch
    legend_elements = [
        Patch(facecolor='#81c784', edgecolor='#2e7d32', label="R: Reference / Direct Assay Evidence"),
        Patch(facecolor='#fff59d', edgecolor='#f57f17', label="P: Class-wide / Surrogate Evidence (Pyrethroid)"),
        Patch(facecolor='#ffffff', edgecolor='#bdbdbd', label="0: No Pathway Evidence"),
        Patch(facecolor='#cfd8dc', edgecolor='#78909c', label="ID?: Identity Unresolved")
    ]
    ax.legend(handles=legend_elements, loc='upper center', bbox_to_anchor=(0.5, -0.04), ncol=4, fontsize=10.5, frameon=True)
    
    plt.tight_layout()
    with open(output_file, 'wb') as f:
        fig.savefig(f, format='png', dpi=300, bbox_inches='tight')
    plt.close(fig)
    print(f"Saved: {output_file}")

# ---------------------------------------------------------
# Figure 3: Filtered Toxicogenomics Heatmap (CTD)
# ---------------------------------------------------------
def render_filtered_fig3(items, output_file="figure3_ctd_toxicogenomics_filtered.png"):
    GENE_COLUMNS = [
        ('Total_Ixns', 'All Genes\n(Total CTD)'),
        ('SCN_Nav', 'SCN1A/8A\n(VGSC Na+)'),
        ('ACHE', 'ACHE\n(Cholinergic)'),
        ('GABRA1', 'GABRA1\n(GABA-A)'),
        ('BDNF', 'BDNF\n(DNT/Cognition)'),
        ('MAP2', 'MAP2\n(Neurite/Axon)'),
        ('CASP3', 'CASP3\n(Apoptosis)'),
        ('SOD1', 'SOD1\n(Oxid. Stress)'),
        ('TH', 'TH\n(Dopamine/PD)'),
        ('CYP3A4', 'CYP3A4\n(Metabolism)'),
        ('ABCB1', 'ABCB1\n(P-gp / BBB)')
    ]
    
    y_labels = []
    matrix_vals = []
    raw_texts = []
    
    for it in items:
        y_labels.append(f"[{it['role']}]  {it['name']}  ({it['cas']})")
        tot = it['tot_ctd']
        gene_c = it['gene_counts']
        
        row_num = []
        row_txt = []
        for col_id, col_name in GENE_COLUMNS:
            if col_id == 'Total_Ixns':
                cnt = tot
            else:
                cnt = gene_c.get(col_id, 0)
                
            row_txt.append(str(cnt))
            row_num.append(np.log1p(cnt) if cnt > 0 else 0.0)
            
        matrix_vals.append(row_num)
        raw_texts.append(row_txt)
        
    matrix_arr = np.array(matrix_vals)
    fig, ax = plt.subplots(figsize=(16, max(10, len(items) * 0.45)))
    
    cmap = plt.cm.YlOrRd.copy()
    norm = mcolors.Normalize(vmin=0, vmax=max(np.max(matrix_arr), 6.0))
    
    im = ax.imshow(matrix_arr, aspect='auto', cmap=cmap, norm=norm, origin='upper')
    
    for i in range(len(items)):
        for j in range(len(GENE_COLUMNS)):
            txt = raw_texts[i][j]
            num_v = matrix_arr[i, j]
            c = '#ffffff' if num_v > 3.2 else ('#b71c1c' if num_v > 0 else '#9e9e9e')
            w = 'bold' if num_v > 0 else 'normal'
            fs = 10 if num_v > 0 else 9.5
            ax.text(j, i, txt, ha='center', va='center', color=c, fontweight=w, fontsize=fs)
            
    ax.set_xticks(range(len(GENE_COLUMNS)))
    ax.set_xticklabels([col[1] for col in GENE_COLUMNS], fontsize=11, fontweight='bold', rotation=25, ha='left')
    ax.xaxis.tick_top()
    ax.xaxis.set_label_position('top')
    
    ax.set_yticks(range(len(items)))
    ax.set_yticklabels(y_labels, fontsize=10.5)
    
    if num_act > 0 and num_add > 0:
        ax.axhline(num_act - 0.5, color='#d32f2f', linewidth=2.5, linestyle='--')
        ax.text(len(GENE_COLUMNS) - 0.5, num_act - 0.7, 'Active Ingredients ▲', color='#b71c1c',
                fontsize=10.5, fontweight='bold', ha='right', va='bottom',
                bbox=dict(boxstyle='round,pad=0.2', facecolor='#ffebee', edgecolor='#ef9a9a', alpha=0.9))
        ax.text(len(GENE_COLUMNS) - 0.5, num_act + 0.3, 'Active Additives / Synergists ▼', color='#1565c0',
                fontsize=10.5, fontweight='bold', ha='right', va='top',
                bbox=dict(boxstyle='round,pad=0.2', facecolor='#e3f2fd', edgecolor='#90caf9', alpha=0.9))
                
    ax.set_title("Figure 3 (Filtered): Comparative Toxicogenomics (CTD) Curated Evidence\n[Interaction Counts with Core Neurodevelopmental & Metabolic Genes]",
                 fontsize=14, fontweight='bold', pad=45)
                 
    cbar = fig.colorbar(im, ax=ax, orientation='horizontal', pad=0.06, fraction=0.03, aspect=40)
    cbar.set_label('CTD Curated Interaction Density [log(1 + Interaction Count)]', fontsize=11, fontweight='bold')
    
    plt.tight_layout()
    with open(output_file, 'wb') as f:
        fig.savefig(f, format='png', dpi=300, bbox_inches='tight')
    plt.close(fig)
    print(f"Saved: {output_file}")

# Run All Filtered Heatmaps
render_filtered_fig1(filtered_items)
render_filtered_fig2(filtered_items)
render_filtered_fig3(filtered_items)
print("All 3 filtered heatmaps generated successfully!")
