import os, sys, re, json, time
from concurrent.futures import ThreadPoolExecutor
import pandas as pd
import requests

CACHE_FILE = 'chem_data_cache.json'
session = requests.Session()
adapter = requests.adapters.HTTPAdapter(pool_connections=20, pool_maxsize=20, max_retries=1)
session.mount('https://', adapter)
session.mount('http://', adapter)

def load_cache():
    if os.path.exists(CACHE_FILE):
        try:
            with open(CACHE_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception:
            return {}
    return {}

def save_cache(cache):
    with open(CACHE_FILE, 'w', encoding='utf-8') as f:
        json.dump(cache, f, ensure_ascii=False, indent=2)

def clean_name(s):
    if not isinstance(s, str): return ''
    s = s.strip()
    s = s.replace('bu tyl', 'butyl').replace('ox y', 'oxy').replace('p oly', 'poly')
    return s

def clean_cas(s):
    if not isinstance(s, str): return ''
    return s.strip()

def resolve_single(item):
    role, name, cas = item
    key = f"{name}___{cas}"
    
    res = {
        'role': role,
        'name': name,
        'cas': cas,
        'cid': None,
        'inchikey': None,
        'smiles': None,
        'chembl_id': 'ID?',
        'status': 'ID?'
    }
    
    # Check for obvious non-identifiable / polymer / unknown
    if '확인' in cas or 'unknown' in cas.lower() or 'none' in cas.lower():
        return key, res

    # 1. PubChem query
    pub_data = None
    if '-' in cas and len(cas.split('-')) == 3:
        url = f'https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/name/{cas}/property/CanonicalSMILES,ConnectivitySMILES,InChIKey,Title/JSON'
        try:
            r = session.get(url, timeout=4)
            if r.status_code == 200:
                pub_data = r.json().get('PropertyTable', {}).get('Properties', [{}])[0]
        except Exception:
            pass

    if not pub_data:
        clean_n = name.replace('α-', 'alpha-').replace('ω-', 'omega-')
        if '페퍼민트' in clean_n:
            clean_n = 'peppermint oil'
        url = f'https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/name/{clean_n}/property/CanonicalSMILES,ConnectivitySMILES,InChIKey,Title/JSON'
        try:
            r = session.get(url, timeout=4)
            if r.status_code == 200:
                pub_data = r.json().get('PropertyTable', {}).get('Properties', [{}])[0]
        except Exception:
            pass

    if not pub_data and ('PBO' in name or cas == '18693'):
        url = 'https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/name/piperonyl%20butoxide/property/CanonicalSMILES,ConnectivitySMILES,InChIKey,Title/JSON'
        try:
            r = session.get(url, timeout=4)
            if r.status_code == 200:
                pub_data = r.json().get('PropertyTable', {}).get('Properties', [{}])[0]
        except Exception:
            pass

    if pub_data:
        res['cid'] = pub_data.get('CID')
        res['inchikey'] = pub_data.get('InChIKey')
        res['smiles'] = pub_data.get('ConnectivitySMILES') or pub_data.get('CanonicalSMILES')

    # 2. ChEMBL query
    chembl_id = None
    if res['inchikey']:
        try:
            url = f"https://www.ebi.ac.uk/chembl/api/data/molecule?molecule_structures__standard_inchi_key={res['inchikey']}&format=json"
            r = session.get(url, timeout=4)
            if r.status_code == 200 and r.json().get('molecules'):
                chembl_id = r.json()['molecules'][0]['molecule_chembl_id']
            else:
                conn_key = res['inchikey'].split('-')[0]
                url2 = f"https://www.ebi.ac.uk/chembl/api/data/molecule?molecule_structures__standard_inchi_key__startswith={conn_key}&format=json"
                r2 = session.get(url2, timeout=4)
                if r2.status_code == 200 and r2.json().get('molecules'):
                    chembl_id = r2.json()['molecules'][0]['molecule_chembl_id']
        except Exception:
            pass

    if not chembl_id and res['name']:
        try:
            clean_n = name.replace('α-', 'alpha-').replace('d-Phenothrin', 'Phenothrin')
            url = f"https://www.ebi.ac.uk/chembl/api/data/molecule?pref_name__iexact={clean_n}&format=json"
            r = session.get(url, timeout=4)
            if r.status_code == 200 and r.json().get('molecules'):
                chembl_id = r.json()['molecules'][0]['molecule_chembl_id']
        except Exception:
            pass

    if chembl_id:
        res['chembl_id'] = chembl_id
        res['status'] = 'IDENTIFIED'
    else:
        res['chembl_id'] = 'ID?'
        res['status'] = 'ID?'

    return key, res

def resolve_all_parallel(items, cache):
    to_query = []
    results = {}
    for item in items:
        role, name, cas = item
        key = f"{name}___{cas}"
        if key in cache:
            results[key] = cache[key]
        else:
            to_query.append(item)
            
    if to_query:
        print(f"Querying {len(to_query)} compounds in parallel...")
        with ThreadPoolExecutor(max_workers=8) as executor:
            for key, res in executor.map(resolve_single, to_query):
                cache[key] = res
                results[key] = res
                print(f" -> {res['name']}: ChEMBL {res['chembl_id']}")
        save_cache(cache)
    return results
