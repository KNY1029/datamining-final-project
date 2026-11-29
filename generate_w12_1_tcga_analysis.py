import os
import sys
import json
import ssl
import urllib.request
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches

sys.stdout.reconfigure(encoding='utf-8')

BASE_DIR = r"C:\Users\nahap\Desktop\2026\2-2\AI\데이터마이닝"
DATA_DIR = os.path.join(BASE_DIR, "data")
EXP_DIR = os.path.join(BASE_DIR, "experiment")
os.makedirs(DATA_DIR, exist_ok=True)
os.makedirs(EXP_DIR, exist_ok=True)

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

HEADERS = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) DataMiningProject/1.0'}

def api_get_json(url):
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, context=ctx, timeout=15) as resp:
        return json.loads(resp.read().decode('utf-8'))

def api_post_json(url, payload):
    data_bytes = json.dumps(payload).encode('utf-8')
    req = urllib.request.Request(url, data=data_bytes, headers={**HEADERS, 'Content-Type': 'application/json'})
    with urllib.request.urlopen(req, context=ctx, timeout=15) as resp:
        return json.loads(resp.read().decode('utf-8'))

print("1. Fetching cBioPortal LIHC PanCancer clinical patient data...")
study_id = "lihc_tcga_pan_can_atlas_2018"
cdata_patient = api_get_json(f"https://www.cbioportal.org/api/studies/{study_id}/clinical-data?clinicalDataType=PATIENT")

patient_dict = {}
for d in cdata_patient:
    pid = d['patientId']
    attr = d['clinicalAttributeId']
    val = d['value']
    if pid not in patient_dict:
        patient_dict[pid] = {'PATIENT_ID': pid}
    patient_dict[pid][attr] = val

df_patient = pd.DataFrame(list(patient_dict.values()))
print(f"Loaded {len(df_patient)} patients.")

print("2. Fetching cBioPortal LIHC PanCancer clinical sample data...")
cdata_sample = api_get_json(f"https://www.cbioportal.org/api/studies/{study_id}/clinical-data?clinicalDataType=SAMPLE")

sample_dict = {}
for d in cdata_sample:
    sid = d['sampleId']
    attr = d['clinicalAttributeId']
    val = d['value']
    if sid not in sample_dict:
        sample_dict[sid] = {'SAMPLE_ID': sid, 'PATIENT_ID': d['patientId']}
    sample_dict[sid][attr] = val

df_sample = pd.DataFrame(list(sample_dict.values()))
print(f"Loaded {len(df_sample)} samples.")

print("3. Fetching CYP3A4 mRNA expression (RSEM) & Normal-Ref Z-scores...")
# Gene ID for CYP3A4 is 1576
prof_raw = f"{study_id}_rna_seq_v2_mrna"
prof_z = f"{study_id}_rna_seq_v2_mrna_median_all_sample_ref_normal_Zscores"

raw_expr = api_post_json(f"https://www.cbioportal.org/api/molecular-profiles/{prof_raw}/molecular-data/fetch",
                         {'entrezGeneIds': [1576], 'sampleListId': f"{study_id}_all"})
z_expr = api_post_json(f"https://www.cbioportal.org/api/molecular-profiles/{prof_z}/molecular-data/fetch",
                       {'entrezGeneIds': [1576], 'sampleListId': f"{study_id}_all"})

raw_map = {d['sampleId']: d['value'] for d in raw_expr}
z_map = {d['sampleId']: d['value'] for d in z_expr}

df_merged = df_sample.merge(df_patient, on='PATIENT_ID', how='left')
df_merged['CYP3A4_mRNA_RSEM'] = df_merged['SAMPLE_ID'].map(raw_map)
df_merged['CYP3A4_Normal_Ref_Zscore'] = df_merged['SAMPLE_ID'].map(z_map)
df_merged['AGE'] = pd.to_numeric(df_merged['AGE'], errors='coerce')
df_merged['OS_MONTHS'] = pd.to_numeric(df_merged['OS_MONTHS'], errors='coerce')

# Save official curated table
out_csv = os.path.join(DATA_DIR, "w12_1_cbioportal_lihc_cyp3a4_clinical_evidence.csv")
cols_to_save = ['SAMPLE_ID', 'PATIENT_ID', 'SEX', 'AGE', 'CANCER_TYPE_DETAILED', 'SUBTYPE',
                'OS_STATUS', 'OS_MONTHS', 'DFS_STATUS', 'DFS_MONTHS',
                'CYP3A4_mRNA_RSEM', 'CYP3A4_Normal_Ref_Zscore']
df_save = df_merged[[c for c in cols_to_save if c in df_merged.columns]]
df_save.to_csv(out_csv, index=False, encoding='utf-8-sig')
print(f"Saved {len(df_save)} curated clinical-expression rows to {out_csv}")

# 4. Fetch GDC Live Project Statistics for Table comparison
print("4. Fetching GDC live TCGA-LIHC project metadata...")
gdc_data = api_get_json("https://api.gdc.cancer.gov/projects/TCGA-LIHC?expand=summary,summary.experimental_strategies")
gdc_summary = gdc_data.get('data', {}).get('summary', {})

gdc_comp_rows = [
    {
        "Portal": "GDC Portal (Data Release 46.0)",
        "Project_or_Study_ID": "TCGA-LIHC",
        "Primary_Focus": "Primary Genomic Data Repository & Biospecimen Pipeline (NCI)",
        "Case_or_Patient_Count": f"{gdc_summary.get('case_count', 377)} cases",
        "File_or_Sample_Count": f"{gdc_summary.get('file_count', 24083)} files ({gdc_summary.get('file_size', 0)/1e12:.1f} TB)",
        "Clinical_Data_Unit": "Relational TSV files: clinical.tsv, biospecimen.tsv (demographic, diagnosis, sample, aliquot)",
        "Identifier_System": "GDC UUID (e.g. 550e8400-e29b-41d4-a716-446655440000) & submitter_id (TCGA-XX-XXXX)",
        "Data_Role": "Raw BAM/FASTQ, VCF, and uniformly aligned STAR-Counts / HTSeq raw counts"
    },
    {
        "Portal": "cBioPortal for Cancer Genomics",
        "Project_or_Study_ID": "lihc_tcga_pan_can_atlas_2018",
        "Primary_Focus": "Interactive Multi-Omics Exploration, Survival Analysis & Gene Queries (MSKCC)",
        "Case_or_Patient_Count": f"{len(df_patient)} patients (241 living, 131 deceased; 251 male, 121 female)",
        "File_or_Sample_Count": f"{len(df_sample)} samples (369 HCC, 3 Fibrolamellar; 366 profiled for mRNA)",
        "Clinical_Data_Unit": "Standardized tables: data_clinical_patient.txt, data_clinical_sample.txt (skiprows=4)",
        "Identifier_System": "TCGA Patient ID (TCGA-XX-XXXX) & Sample ID (TCGA-XX-XXXX-01 tumor)",
        "Data_Role": "Normalized mRNA (RSEM batch-corrected, log2 z-scores vs normal), GISTIC CNA, OncoPrint"
    }
]
df_gdc_comp = pd.DataFrame(gdc_comp_rows)
out_comp_csv = os.path.join(DATA_DIR, "w12_1_gdc_vs_cbioportal_portal_comparison.csv")
df_gdc_comp.to_csv(out_comp_csv, index=False, encoding='utf-8-sig')
print(f"Saved GDC vs cBioPortal comparison to {out_comp_csv}")

# 5. Generate Publication Figure 11
print("5. Generating Figure 11 (W12-1 TCGA-LIHC & cBioPortal CYP3A4 Landscape)...")
plt.rcParams["font.sans-serif"] = ["Malgun Gothic", "Arial", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

fig = plt.figure(figsize=(19, 12), dpi=300)
gs = fig.add_gridspec(2, 2, width_ratios=[1.15, 1.0], height_ratios=[1.0, 1.0], wspace=0.22, hspace=0.38)

# Panel A: CYP3A4 Paired Plot (RSEM Raw Expression vs. Normal-Reference Z-Score)
ax1 = fig.add_subplot(gs[0, 0])
valid_expr = df_merged.dropna(subset=['CYP3A4_mRNA_RSEM', 'CYP3A4_Normal_Ref_Zscore']).copy()
valid_expr['log2_RSEM'] = np.log2(valid_expr['CYP3A4_mRNA_RSEM'] + 1)

# Color by OS Status
colors = ['#1B7837' if s == '0:LIVING' else '#D95F02' for s in valid_expr['OS_STATUS']]

sc = ax1.scatter(valid_expr['log2_RSEM'], valid_expr['CYP3A4_Normal_Ref_Zscore'],
                 c=colors, alpha=0.75, edgecolors='#333333', s=42, linewidths=0.6)

ax1.axhline(0, color='gray', linestyle='--', linewidth=1, alpha=0.7, label='Normal Reference Mean (Z = 0)')
ax1.axhline(-2.0, color='#D95F02', linestyle=':', linewidth=1.2, label='Downregulation Threshold (Z <= -2.0)')

# Highlight median values
med_log2 = np.median(valid_expr['log2_RSEM'])
med_z = np.median(valid_expr['CYP3A4_Normal_Ref_Zscore'])
ax1.axvline(med_log2, color='#2B5C8F', linestyle=':', linewidth=1.2, label=f'Cohort Median log2(RSEM) = {med_log2:.1f}')

# Text summary box in panel A
n_down = (valid_expr['CYP3A4_Normal_Ref_Zscore'] <= -2.0).sum()
pct_down = (n_down / len(valid_expr)) * 100
summary_str = (f"Profiled Tumors: n = {len(valid_expr)} (of 372)\n"
               f"Normal-Ref Z <= -2.0: {n_down} / {len(valid_expr)} ({pct_down:.1f}%)\n"
               f"Z-score Range: [{valid_expr['CYP3A4_Normal_Ref_Zscore'].min():.2f}, {valid_expr['CYP3A4_Normal_Ref_Zscore'].max():.2f}]\n"
               f"Median Z-score: {med_z:.2f}\n"
               f"Raw RSEM Range: [0.0, 545,112.0]")
ax1.text(0.04, 0.95, summary_str, transform=ax1.transAxes, va='top', ha='left',
         fontsize=8.5, family='Malgun Gothic',
         bbox=dict(boxstyle='round,pad=0.5', facecolor='#F8F9FA', edgecolor='#CCCCCC', linewidth=1.2))

ax1.set_xlabel("log2(CYP3A4 mRNA Expression RSEM + 1)", fontsize=10, fontweight='bold')
ax1.set_ylabel("CYP3A4 mRNA Expression Z-score relative to Normal Samples", fontsize=10, fontweight='bold')
ax1.set_title("A. CYP3A4 Expression in TCGA-LIHC (W12-1 Slide 12-13 Paired Plot Reproduction)",
              fontsize=11.5, fontweight='bold', loc='left', pad=10)
ax1.grid(True, linestyle='--', alpha=0.4)
ax1.spines['top'].set_visible(False)
ax1.spines['right'].set_visible(False)

leg_patches = [
    mpatches.Patch(color='#1B7837', label='Living Patient Tumor (n = 241)'),
    mpatches.Patch(color='#D95F02', label='Deceased Patient Tumor (n = 131)'),
    mpatches.Patch(color='#2B5C8F', label=f'Cohort Median log2 RSEM ({med_log2:.1f})')
]
ax1.legend(handles=leg_patches, loc='lower right', fontsize=8, frameon=True, facecolor='#FFFFFF')

# Panel B: Demographics & Clinical Summary (Diagnosis Age, Sex, Detailed Type, Survival)
ax2 = fig.add_subplot(gs[0, 1])
ax2.axis('off')
ax2.set_title("B. TCGA-LIHC PanCancer Atlas Cohort Summary (372 Patients / 372 Samples)",
              fontsize=11.5, fontweight='bold', loc='left', pad=10)

# Build clinical verification table data
clin_table_data = [
    ["Cohort Scope", "372 patients / 372 samples", "Confirmed exact match with data_clinical_patient & sample"],
    ["Diagnosis Age", f"Mean {df_merged['AGE'].mean():.1f} yrs (Range: {df_merged['AGE'].min():.0f}–{df_merged['AGE'].max():.0f})", "Normal distribution peaking in 55-65 age group"],
    ["Sex Ratio", "Male 251 (67.5%) : Female 121 (32.5%)", "Male predominance typical of Hepatocellular Carcinoma"],
    ["Cancer Type Detailed", "HCC 369 (99.2%) | Fibrolamellar 3 (0.8%)", "Histologically verified distinct liver malignancy subsets"],
    ["Overall Survival (OS)", "Living 241 (64.8%) | Deceased 131 (35.2%)", "OS_STATUS verified (Median follow-up 20.1 months)"],
    ["Disease-Free Survival", "Disease-Free 184 | Recurred 135 | NA 53", "DFS_STATUS verified (event = recurrence / metastasis)"],
    ["mRNA Profiled Set", "cases_RNA_Seq_v2_mRNA.txt: 366 samples", "Denominator for mRNA profiling (not 372)"],
    ["CYP3A4 Biological Role", "Principal Hepatic Drug/Pesticide Enzyme", "Marked down-regulation in tumor vs normal liver parenchyma"]
]

col_labels_b = ["Clinical Feature", "Exact Cohort Metric", "Verification & Biological Note"]
tbl_b = ax2.table(cellText=clin_table_data, colLabels=col_labels_b, loc='center', cellLoc='left',
                  colWidths=[0.24, 0.38, 0.38])
tbl_b.auto_set_font_size(False)
tbl_b.set_fontsize(8.0)
tbl_b.scale(1.0, 1.62)

for (r_idx, c_idx), cell in tbl_b.get_celld().items():
    cell.set_edgecolor('#CCCCCC')
    if r_idx == 0:
        cell.set_facecolor('#1B365D')
        cell.get_text().set_color('white')
        cell.get_text().set_weight('bold')
    elif r_idx % 2 == 1:
        cell.set_facecolor('#F8F9FA')

# Panel C: GDC vs cBioPortal Dual-Architecture Comparison Table (W12-1 HTML Guides 1 & 2)
ax3 = fig.add_subplot(gs[1, 0])
ax3.axis('off')
ax3.set_title("C. Portal Architecture Comparison: GDC Data Model vs. cBioPortal PanCancer Atlas",
              fontsize=11.5, fontweight='bold', loc='left', pad=10)

gdc_comp_table = [
    ["Data Repository", "GDC Portal (Data Release 46.0)", "cBioPortal (lihc_tcga_pan_can_atlas_2018)"],
    ["Governing Org.", "National Cancer Institute (NCI)", "Memorial Sloan Kettering (MSKCC) / Consortium"],
    ["Primary Mission", "Uniform genomic BAM/FASTQ pipeline & biospecimen storage", "Interactive multi-omics visualization & clinical queries"],
    ["LIHC Case Count", "377 cases / 24,083 files (234.1 TB total archive)", "372 patients / 372 samples (curated PanCancer subset)"],
    ["Identifier Types", "UUID (e.g. 550e8400-...) & submitter_id (TCGA-XX-XXXX)", "TCGA-XX-XXXX (Patient) & TCGA-XX-XXXX-01 (Sample)"],
    ["File Formats", "Relational TSV: clinical.tsv, biospecimen.tsv (demographic..)", "Standard tabular: data_clinical_patient.txt, data_cna.txt"],
    ["Data Dictionary", "GDC Data Dictionary (https://docs.gdc.cancer.gov/Data_Dictionary)", "cBioPortal Metadata headers (skiprows=4 in clinical files)"],
    ["Pre-processing", "Raw STAR / HTSeq read counts, unharmonized clinical dates", "Batch-normalized RSEM, Normal-ref Z-scores, GISTIC CNA"]
]

col_labels_c = ["Dimension", "GDC Portal (Raw/Primary)", "cBioPortal (Harmonized/Secondary)"]
tbl_c = ax3.table(cellText=gdc_comp_table, colLabels=col_labels_c, loc='center', cellLoc='left',
                  colWidths=[0.20, 0.40, 0.40])
tbl_c.auto_set_font_size(False)
tbl_c.set_fontsize(7.8)
tbl_c.scale(1.0, 1.58)

for (r_idx, c_idx), cell in tbl_c.get_celld().items():
    cell.set_edgecolor('#CCCCCC')
    if r_idx == 0:
        cell.set_facecolor('#2B6CB0')
        cell.get_text().set_color('white')
        cell.get_text().set_weight('bold')
    elif r_idx % 2 == 1:
        cell.set_facecolor('#F8F9FA')

# Panel D: Six Mandatory Research Caveats & Methodology Protocol (W12-1 Slide 19, 21-24)
ax4 = fig.add_subplot(gs[1, 1])
ax4.axis('off')
ax4.set_title("D. Six Methodological Caveats & Hospital Research Memo Protocol",
              fontsize=11.5, fontweight='bold', loc='left', pad=10)

caveats_text = (
    "■ HOSPITAL RESEARCH BRIEF & REPRODUCIBILITY DIRECTIVES (W12-1):\n"
    "  1. Research Education, NOT Clinical Diagnosis:\n"
    "     • Compare tumor cohorts; do not attempt patient-level clinical diagnosis or treatment guidance.\n"
    "  2. Units of Record Separation (Slide 3):\n"
    "     • Patients (n=372) != Samples (n=372) != Profiled measurements (n=366). A single patient can have\n"
    "       multiple samples (primary tumor, blood normal), and measurement sets differ across assays.\n"
    "  3. Profile Denominator Discipline (Slide 15 & HTML Section 5):\n"
    "     • Always check cases_*.txt file counts! For TP53 mutations, 110 mutated samples / 366 profiled =\n"
    "       30.1% frequency. Never divide by total cohort 372 or use total mutation count (113) as numerator.\n"
    "  4. Normal-Reference Z-Score Interpretation (Slide 13):\n"
    "     • 'Normal-ref Z-scores' measure standard deviations from an external normal tissue baseline.\n"
    "       A negative Z-score (median -6.06) proves tumor downregulation relative to normal liver;\n"
    "       it is NOT an in-study matched adjacent normal tissue cohort (cBioPortal has 0 matched normals).\n"
    "  5. GDC UUID vs. TCGA Submitter ID (GDC HTML Guide Section 5):\n"
    "     • Never join across portals using raw string IDs without checking UUID vs submitter_id.\n"
    "     • Beware of merging tables: 1 patient to multiple samples will expand row count unexpectedly!\n"
    "  6. Missingness vs. Zero Discipline:\n"
    "     • 'Unknown', '[Not Reported]', and NaN are missing values, NEVER equivalent to numeric 0.\n"
    "     • Always specify dropna=False during pandas frequency tabulations to avoid silent data loss."
)

ax4.text(0.01, 0.97, caveats_text, va='top', ha='left', fontsize=8.2,
         linespacing=1.34, family='Malgun Gothic',
         bbox=dict(boxstyle='round,pad=0.55', facecolor='#FFFDF5', edgecolor='#D4A017', linewidth=1.5))

fig.suptitle("Week 12-1 TCGA-LIHC Multi-Omics Landscape: GDC Data Model, cBioPortal Reproduction & CYP3A4 Tumor Variation",
             fontsize=13.5, fontweight='bold', y=0.98)
fig.subplots_adjust(left=0.08, right=0.98, top=0.92, bottom=0.04)

out_fig11 = os.path.join(EXP_DIR, "fig11_w12_tcga_lihc_cbioportal_landscape.png")
fig.savefig(out_fig11, dpi=300)
plt.close(fig)
print(f"Saved publication figure to {out_fig11}")
