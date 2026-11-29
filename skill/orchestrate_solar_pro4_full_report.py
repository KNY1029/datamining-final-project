import os
import json
import subprocess
import sys

BASE_DIR = r"C:\Users\nahap\Desktop\2026\2-2\AI\데이터마이닝"
SKILL_FILE = os.path.join(BASE_DIR, "skill", "SKILL.md")
MANIFEST_FILE = os.path.join(BASE_DIR, "skill", "data_manifest.json")
DRAFT_DIR = os.path.join(BASE_DIR, "report", "drafts")
os.makedirs(DRAFT_DIR, exist_ok=True)
OPENCODE_EXE = r"C:\Users\nahap\AppData\Roaming\npm\opencode.cmd"

with open(SKILL_FILE, "r", encoding="utf-8") as f:
    skill_guidelines = f.read()

with open(MANIFEST_FILE, "r", encoding="utf-8") as f:
    manifest_data = json.load(f)

def run_solar_pro4(section_name, prompt_text):
    print(f"--> Invoking Solar Pro 4 for: {section_name}")
    proc = subprocess.Popen(
        [OPENCODE_EXE, "run", "--standalone", "-m", "upstage/solar-pro4"],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        encoding="utf-8"
    )
    stdout, stderr = proc.communicate(input=prompt_text)
    if proc.returncode != 0:
        print(f"Error calling Solar Pro 4 for {section_name}: {stderr}")
    return stdout

# Section 1
prompt_sec1 = f"""{skill_guidelines}

Task: Write "Section 1: Introduction and Week 8-2 Multi-Database Integration Framework" for our final project report.
Context:
- Integrating Chemical-first approach (PubChem PUG REST/PUG View, CTD) with Endpoint-first approach (NCBI GEO transcriptomics GSE153017, GSE251778).
- Database cross-referencing keys: NCBI Entrez GeneID, UniProt ID, PubChem CID, and CAS numbers.
- Objectives: Evaluate multi-compound synergistic toxicity (pesticides) vs. therapeutic detoxification/reversal (INCB controlled substances).
- Structure: Clear academic exposition, workflow rationale, and integration table.
Keep it rigorous, dense, and fully academic.
"""

# Section 3
prompt_sec3 = f"""{skill_guidelines}

Authoritative Data Manifest for PPT Benchmark:
{json.dumps(manifest_data['pesticide_pairs'][1], indent=2)}

Task: Write "Section 3: PPT Benchmark Case — Competitive Metabolic Clearance (Prallethrin + Permethrin)".
Context:
- Permethrin (2,264 genes) and Prallethrin (15 genes) intersect at 13 shared genes.
- Biological mechanism: Both are Type I pyrethroids sharing hepatic clearance pathways via CYP2C19 and CYP3A4. Competitive inhibition at these enzymes slows down clearance and elevates systemic exposure.
- Contrast with Case C-024 (suicide inhibition by PBO) vs. this case (isoform substrate competition).
- Include a markdown summary table and discuss lack of GEO direct convergence as an expected finding.
"""

# Section 4
prompt_sec4 = f"""{skill_guidelines}

Authoritative Data Manifest for Dual Neural Excitation:
Pair 3 (Chlorpyrifos + Deltamethrin):
{json.dumps(manifest_data['pesticide_pairs'][2], indent=2)}
Pair 4 (Malathion + Permethrin):
{json.dumps(manifest_data['pesticide_pairs'][3], indent=2)}

Task: Write "Section 4: Organophosphate-Pyrethroid Dual Action — Receptor and Channel Synergy".
Context:
- Chlorpyrifos + Deltamethrin: 3,644 shared genes (41 metabolic, 54 neural, 34 stress genes). 19 convergent genes with GSE153017 neurotoxicity and 6 convergent genes with GSE251778.
- Malathion + Permethrin: 185 shared genes (10 metabolic, 3 neural, 12 stress genes, 1 GSE153017 gene: EPS8L1).
- Biochemical synergy: OP irreversible inhibition of Acetylcholinesterase (AChE) causes acetylcholine accumulation, while Pyrethroids prolong Voltage-Gated Sodium Channel (SCN10A, SCNN1A) activation. The resulting continuous neural depolarization leads to massive excitotoxicity, calcium influx, and apoptosis (CASP1, CASP3, CASP8).
- Include comprehensive comparative tables.
"""

# Section 5
prompt_sec5 = f"""{skill_guidelines}

Authoritative Data Manifest for INCB Controlled Substances:
{json.dumps(manifest_data['incb_detoxification_pairs'], indent=2)}

Task: Write "Section 5: INCB Controlled Substances Track — Mechanisms of Detoxification and Antidote Reversal".
Context:
- Yellow List & Green List compounds mapped to PubChem identifiers.
- Pair 1: Fentanyl (114 genes) + Naloxone (86 genes) -> 17 shared targets. Naloxone is a competitive antagonist at the mu-opioid receptor (OPRM1), displacing fentanyl, preventing respiratory arrest, and normalizing BDNF/MAPK1 stress pathways.
- Pair 2: Diazepam (85 genes) + Flumazenil (9 genes) -> 9 shared targets. Flumazenil competitively dislodges diazepam from the GABA-A receptor complex (GABRA1, GABRA4, GABRA6, GABRB1-3, GABRG2), reversing central nervous system depression.
- Pair 3: Morphine (491 genes) + Naloxone (86 genes) -> 53 shared targets (OPRM1, OPRK1, ABCB1, AKT1, BAX, BCL2).
- Distinguish therapeutic antagonism (detoxification) from toxic synergy. Include a detailed summary table.
"""

# Section 6
prompt_sec6 = f"""{skill_guidelines}

Authoritative Data Manifest for Psychiatric & Susceptibility:
GSE251778 MDD Convergence: {json.dumps(manifest_data['pesticide_pairs'][2]['convergence_gse251778_genes'], indent=2)}

Task: Write "Section 6: Public Health Impact, Psychiatric Disease Convergence, and Individual Pharmacogenomic Susceptibility".
Context:
- Psychiatric co-morbidity (Extra Credit 20 pts): Organophosphate/pyrethroid convergence with Major Depressive Disorder (GSE251778 signature: FANCF, GIMAP4, CSRNP1, LFNG, NFKBIZ, PYGO2). Chronic neuroinflammation and neuroplasticity impairment.
- Individual Susceptibility: Genetic polymorphisms in Cytochrome P450s (CYP2C19 *2, *3 loss-of-function; CYP3A4 *22 reduced expression) explain why certain individuals suffer severe neurotoxicity while others experience mild symptoms at identical pesticide exposure doses.
- Discuss how public health risk assessment must shift from single-chemical LD50 values to mixture and pharmacogenomic models.
"""

# Section 7
prompt_sec7 = f"""{skill_guidelines}

Task: Write "Section 7: Methodological Limitations, Negative Findings, and Concluding Remarks".
Context:
- Negative findings & Gaps: CTD database curation bias towards highly studied compounds (Chlorpyrifos, Deltamethrin) vs. sparse data for newer compounds (Prallethrin); lack of direct in vitro bioassay data in PubChem for specific metabolite intermediates; absence of GSE251778 convergence for C-024.
- Methodological limitations: Distinguish public database association from causal proof; in silico predictions require targeted laboratory validation.
- Final concluding synthesis: The multi-database integration framework successfully bridges chemical pharmacology and clinical endpoints.
"""

sections = [
    ("section1_intro_framework", prompt_sec1),
    ("section3_ppt_benchmark", prompt_sec3),
    ("section4_op_pyr_dual_action", prompt_sec4),
    ("section5_incb_detox_reversals", prompt_sec5),
    ("section6_psychiatric_pharmacogenomics", prompt_sec6),
    ("section7_limitations_conclusion", prompt_sec7),
]

for sec_name, prompt in sections:
    draft = run_solar_pro4(sec_name, prompt)
    fpath = os.path.join(DRAFT_DIR, f"{sec_name}_solar.md")
    with open(fpath, "w", encoding="utf-8") as f:
        f.write(draft)
    print(f"Saved {sec_name} ({len(draft)} chars)")

print("All Solar Pro 4 report sections successfully drafted!")
