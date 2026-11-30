import openpyxl
import requests
import json
import time

excel_path = r"C:\Users\nahap\Desktop\2026\2-2\AI\데이터마이닝\Insecticide_Ingredient_Combinations_Classroom.xlsx"
wb = openpyxl.load_workbook(excel_path, data_only=True)
ws = wb['Ingredient Combinations']

headers = [cell.value for cell in ws[1]]
col_map = {name: idx for idx, name in enumerate(headers) if name is not None}

def clean_name(s):
    if not isinstance(s, str):
        return ''
    s = s.strip()
    s = s.replace('bu tyl', 'butyl').replace('ox y', 'oxy').replace('p oly', 'poly')
    return s

def clean_cas(s):
    if not isinstance(s, str):
        return ''
    return s.strip()

# Extract unique ingredients with their roles
actives = []
seen_act = set()
for row in ws.iter_rows(min_row=2, values_only=True):
    val = row[col_map['Ingredient 1']]
    if val:
        name = clean_name(str(val))
        cas = clean_cas(str(row[col_map['CAS No. 1']])) if row[col_map['CAS No. 1']] else ''
        if (name.lower(), cas) not in seen_act:
            seen_act.add((name.lower(), cas))
            actives.append({'role': 'Active', 'name': name, 'cas': cas})

additives = []
seen_add = set()
for row in ws.iter_rows(min_row=2, values_only=True):
    for col_k, cas_k in [('Ingredient 2', 'CAS No. 2'), ('Surfactant / Emulsifier', 'CAS No. 3')]:
        if col_k in col_map and row[col_map[col_k]]:
            name = clean_name(str(row[col_map[col_k]]))
            cas = clean_cas(str(row[col_map[cas_k]])) if cas_k in col_map and row[col_map[cas_k]] else ''
            if (name.lower(), cas) not in seen_add:
                seen_add.add((name.lower(), cas))
                additives.append({'role': 'Additive', 'name': name, 'cas': cas})

all_items = actives + additives
print(f"Total extracted items: {len(all_items)} (Actives: {len(actives)}, Additives: {len(additives)})")

session = requests.Session()

# Search CTD for chemical-gene interactions for each chemical
# CTD chemical search terms
CTD_TERM_MAPPING = {
    'Bifenthrin': 'Bifenthrin',
    'Cyphenothrin': 'cyphenothrin',
    'd-Phenothrin': 'phenothrin',
    'Deltamethrin': 'deltamethrin',
    'Etofenprox': 'etofenprox',
    'Imiprothrin': 'imiprothrin',
    'Lambda-cyhalothrin': 'cyhalothrin',
    'Metofluthrin': 'metofluthrin',
    'Permethrin': 'permethrin',
    'Prallethrin': 'prallethrin',
    'Pyrethrins': 'pyrethrins',
    'Transfluthrin': 'transfluthrin',
    'Zeta-Cypermethrin': 'cypermethrin',
    'α-Cypermethrin': 'cypermethrin',
    'Piperonyl butoxide (PBO)': 'piperonyl butoxide',
    'PBO': 'piperonyl butoxide',
    'Sodium dodecyl sulfate': 'sodium dodecyl sulfate',
    'Bis(2-ethylhexyl) maleate': 'bis(2-ethylhexyl) maleate',
    'Polyoxyethylene octylphenylether': 'octoxynol',
    'Polyoxyethylene sorbitan monooleate': 'polysorbate 80',
    'Polyethylene glycol': 'polyethylene glycol',
    'α-Hydro-ω-hydroxypoly(oxy-1,2-ethanediyl)': 'polyethylene glycol',
    '페퍼민트오일': 'peppermint oil',
    'Ethoxylated castor oil': 'polyoxyl 35 castor oil',
    'α-Dodecyl-ω-hydroxy-poly(oxy-1,2-ethanediyl)': 'polidocanol',
    'Calcium dodecylbenzenesulfonate': 'dodecylbenzenesulfonic acid',
    '(Z)-9-octadecenoic acid': 'oleic acid'
}

ctd_chem_results = {}
for item in all_items:
    name = item['name']
    cas = item['cas']
    role = item['role']
    key = f"{name}___{cas}"
    
    term = CTD_TERM_MAPPING.get(name)
    if not term:
        # Try cleaning
        clean_n = name.replace('α-', 'alpha-').replace('ω-', 'omega-')
        term = clean_n
        
    params = {
        'inputType': 'chem',
        'inputTerms': term,
        'report': 'cgixns',
        'format': 'json'
    }
    
    try:
        r = session.get('http://ctdbase.org/tools/batchQuery.go', params=params, timeout=12)
        if r.status_code == 200:
            data = r.json()
            # Count gene interactions
            gene_counts = {}
            for row in data:
                gsym = row.get('GeneSymbol')
                if gsym:
                    gene_counts[gsym] = gene_counts.get(gsym, 0) + 1
            print(f"[{role}] {name} (CTD term: {term}) -> {len(data)} interactions across {len(gene_counts)} genes")
            ctd_chem_results[key] = {
                'role': role,
                'name': name,
                'cas': cas,
                'ctd_term': term,
                'total_ixns': len(data),
                'unique_genes': len(gene_counts),
                'gene_counts': gene_counts
            }
        else:
            print(f"[{role}] {name} (CTD term: {term}) -> Status {r.status_code}")
            ctd_chem_results[key] = {'role': role, 'name': name, 'cas': cas, 'total_ixns': 0, 'unique_genes': 0, 'gene_counts': {}}
    except Exception as e:
        print(f"Error querying {name}: {e}")
        ctd_chem_results[key] = {'role': role, 'name': name, 'cas': cas, 'total_ixns': 0, 'unique_genes': 0, 'gene_counts': {}}
    time.sleep(0.2)

with open('ctd_chemical_interactions_cache.json', 'w', encoding='utf-8') as f:
    json.dump(ctd_chem_results, f, ensure_ascii=False, indent=2)
print("\nSaved all CTD chemical interaction profiles to ctd_chemical_interactions_cache.json!")
