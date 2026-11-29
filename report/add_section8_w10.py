import os
import sys
import json

sys.stdout.reconfigure(encoding='utf-8')

BASE_DIR = r"C:\Users\nahap\Desktop\2026\2-2\AI\데이터마이닝"
EXP_DIR = os.path.join(BASE_DIR, "experiment")
SKILL_DIR = os.path.join(BASE_DIR, "skill")
DRAFT_DIR = os.path.join(BASE_DIR, "report", "drafts")
DRAFT_KO_DIR = os.path.join(BASE_DIR, "report", "drafts_ko")

# 1. Update skill/data_manifest.json
with open(os.path.join(SKILL_DIR, "data_manifest.json"), "r", encoding="utf-8") as f:
    manifest = json.load(f)

with open(os.path.join(EXP_DIR, "w10_lincs_integration_summary.json"), "r", encoding="utf-8") as f:
    w10_data = json.load(f)

manifest["w10_lincs_and_insecticide_drug_integration"] = w10_data
manifest["database_sources"]["lincs_db"] = "NIH Common Fund LINCS (iLINCS L1000, CMap, DrugMatrix, Enrichr, Connected Signatures)"

with open(os.path.join(SKILL_DIR, "data_manifest.json"), "w", encoding="utf-8") as f:
    json.dump(manifest, f, ensure_ascii=False, indent=2)

# 2. Write English Section 8
sec8_en = """# Section 8: Week 10 LINCS Integration and Cross-Domain [Insecticide + Drug] Co-Exposure Analysis

## 8.1 Rationale for Expanding Target Scope: Overcoming the LINCS Coverage Gap

A central methodological finding from Week 9 and Week 10 is that large-scale transcriptomic perturbation compendia are **not exhaustive across chemical classes** (*Large ≠ Complete*). When all 14 classroom insecticide workbook ingredients (including Permethrin, Deltamethrin, Prallethrin, and the synergist Piperonyl Butoxide [PBO]) are queried across all 11 libraries in the **iLINCS portal** (`ilincs.org`), they return **0 signatures** across LINCS L1000, Connectivity Map (CMap), and DrugMatrix. Within our multi-database framework, this absence must be logged rigorously as a **coverage gap**, never misinterpreted as "no biological effect."

Conversely, expanding the final-project scope to encompass **psychiatric medications and INCB-controlled substances** unlocks rich human cellular perturbation profiles in LINCS L1000 while enabling a clinically realistic co-exposure question: *What happens when an individual undergoing psychiatric or sedative pharmacotherapy is co-exposed to household pyrethroid/PBO insecticides?* In such **[Insecticide + Drug]** pairs, the insecticide side is anchored by PubChem BioAssay, CTD, and GEO (`GSE153017`), whereas the drug side contributes direct human transcriptomic signatures from **LINCS L1000**, pathway enrichment via **Enrichr**, and knockdown concordance via **iLINCS Connected Signatures** (Table 8.1).

| Chemical Group | Compound Name | LINCS L1000 Signatures | CMap Signatures | DrugMatrix (Rat) | Database Coverage Status & Analytical Role |
| :--- | :--- | :---: | :---: | :---: | :--- |
| **Workbook Insecticides (14)** | Permethrin, Deltamethrin, Prallethrin, PBO, etc. | 0 | 0 | 0 | **Coverage Gap** (Log gap; rely on CTD, PubChem, GEO) |
| **Antipsychotic** | **Haloperidol** | **15** | 3 | 10 | **Covered** (W10 Exemplar: `LINCSCP_22231` in HepG2) |
| **Antipsychotic** | **Clozapine** | **37** | 0 | 5 | **Covered** (Broad cellular perturbation coverage) |
| **Antipsychotic** | **Chlorpromazine** | **32** | 3 | 11 | **Covered** (L1000 + CMap + DrugMatrix) |
| **Antipsychotic** | **Risperidone** | **37** | 0 | 7 | **Covered** (L1000 + DrugMatrix) |
| **Antidepressant (SSRI)** | **Fluoxetine** | **33** | 1 | 15 | **Covered** (Potent CYP2D6/CYP2C19 inhibitor) |
| **Sedative (INCB Green List)** | **Diazepam** | **11** | 0 | 12 | **Covered** (Dual INCB + LINCS L1000 coverage) |
| **Narcotic (INCB Yellow/Green)** | Morphine, Cocaine, Methamphetamine | 0 | 0 | 0 | **Coverage Gap in L1000** (Rely on CTD + PubChem) |
| **Anesthetic** | Ketamine | 0 | 0 | 3 | **Partial** (Covered in rat DrugMatrix only) |

## 8.2 Analysis of the Exemplar LINCS L1000 Signature (`LINCSCP_22231`: Haloperidol in HepG2)

Following the Week 10 protocol, we examine the exemplar L1000 signature **`LINCSCP_22231`**, which profiles **Haloperidol (10 µM, 6 h)** in **HepG2 human hepatocellular carcinoma cells**. Choosing a hepatic cell line is mechanistically strategic because the liver is the primary site of xenobiotic metabolism where insecticides (Deltamethrin, Permethrin, PBO) collide with psychiatric drugs.

1. **Landmark Gene Architecture & Unmeasured Target Caveat**:
   - The L1000 assay directly measures **978 landmark genes** and computationally infers 11,350 additional genes.
   - Crucially, canonical xenobiotic-metabolizing enzymes and neuroreceptors—specifically **`CYP3A4`, `CYP2D6`, `CYP1A1`, `DRD2`, `HTR2A`, `SCN1A`, and `POR`**—are **not included among the 978 directly measured landmark genes** in `LINCSCP_22231`. A missing row in the 978-gene table means *not measured*, never *unchanged*.
2. **Differential Expression (`p < 0.01` Filter)**:
   - Sorting all 978 measured genes by p-value (`p < 0.01`) yields **14 significantly altered genes** (**9 up-regulated**, **5 down-regulated**, ending with `PAK6` at exact downloaded `p = 0.0099`, displayed as `0.010` on the web table).
   - High-magnitude fold changes lacking statistical support (e.g., `ADRB2` with log2FC `+5.40` but `p = 0.12`) are excluded by the `p < 0.01` filter.
   - The 9 up-regulated genes are dominated by rate-limiting cholesterol and lipid biosynthesis enzymes: **`HMGCR`, `HMGCS1`, `FDFT1`, and `ACAT2`**.
3. **Enrichr Pathway Enrichment & Connected Knockdown Signatures**:
   - Submitting the 9 up-regulated genes to **Enrichr** confirms extreme enrichment in sterol and lipid metabolic pathways across three independent libraries (Table 8.2).
   - Querying **iLINCS Connected Signatures** against consensus gene knockdown (CGS) profiles identifies **270 connected knockdown signatures**, where 4 of the top 5 matches occur in the same **HepG2** cell line (`|concordance| <= 0.24`), illustrating that concordant signatures reflect shared cellular response states rather than proof of an identical primary target.

| Enrichr Pathway Library | Top Enriched Pathway / Term | Gene Hits | Adjusted p-value (Benjamini–Hochberg) |
| :--- | :--- | :---: | :---: |
| **WikiPathways 2024** | Mevalonate Arm of Cholesterol Biosynthesis | 4 / 9 | **5.1e-10** |
| **Reactome 2024** | Cholesterol Biosynthesis | 4 / 9 | **7.9e-9** |
| **Reactome 2024** | Activation of Gene Expression by SREBP | 4 / 9 | **2.6e-8** |
| **GO Biological Process 2025** | Cholesterol Biosynthetic Process | 3 / 9 | **4.5e-6** |

## 8.3 Multi-Database Synthesis of Six [Insecticide + Drug] Co-Exposure Pairs

By integrating CTD curated chemical-gene interactions, GEO transcriptomic signatures (`GSE153017` and `GSE251778`), and the Week 10 LINCS `LINCSCP_22231` sterol-biosynthesis axis, we evaluate six high-priority **[Insecticide + Drug]** co-exposure pairs (Table 8.3):

| Pair ID | Insecticide Component | Psychiatric / INCB Drug | Shared CTD Genes | Shared Metabolic & Transporter Axis | Shared Neural & Receptor Axis | LINCS Sterol Axis Overlap |
| :--- | :--- | :--- | :---: | :--- | :--- | :--- |
| **Pair ID-1** | **Deltamethrin** (9,330) | **Haloperidol** (1,388) | **601** | **12** (`CYP3A4`, `CYP2D6`, `ABCB1`, `ABCC1`, `ABCG2`, `ACAT1`) | **22** (`DRD1`, `DRD2`, `BDNF`, `ACHE`, `CACNA1A`, `CACNA1G`) | **`HMGCR`, `HMGCS1`, `FASN`, `MSMO1`** |
| **Pair ID-2** | **Piperonyl butoxide** (470) | **Haloperidol** (1,388) | **46** | **2** (`GSTM1`, `GSTP1` + PBO suicide inhibition of `CYP3A4`) | **3** (`ACHE`, `GRIN2C`, `TH`) | Indirect via HepG2 `CYP3A4` blockade |
| **Pair ID-3** | **Deltamethrin** (9,330) | **Diazepam** (85) | **54** | **4** (`CYP2C19`, `CYP3A4`, `CYP2B1`, `CYP2B2`) | **10** (`GABRA1`, `GABRA2`, `GABRA4`, `GABRA5`, `GABBR1`, `BDNF`) | Covered by 11 Diazepam L1000 sigs |
| **Pair ID-4** | **Piperonyl butoxide** (470) | **Diazepam** (85) | **13** | **3** (`CYP2B1`, `CYP2B10`, `CYP2B2` + `CYP3A4`/`2C19` inhibition) | **0** (Purely toxicokinetic metabolic interaction) | Hepatic clearance delay |
| **Pair ID-5** | **Permethrin** (2,264) | **Fluoxetine** (497) | **108** | **9** (`CYP2C19`, `CYP3A4`, `CYP2C6`, `ABCC4`) | **8** (`HTR4`, `SLC6A2`, `SLC6A3`, `BDNF`, `ACHE`, `CACNA1G`) | **`HMGCR`, `HMGCS1`** |
| **Pair ID-6** | **Deltamethrin** (9,330) | **Clozapine** (796) | **494** | **19** (`ABCB1`, `ABCG2`, `ALDH1A1`, `CYP1A2`, `CYP3A4`) | **26** (`DRD1`, `DRD2`, `DRD4`, `BDNF`, `COMT`, `CACNA1A`) | **`FASN`, `HMGCR`, `HMGCS1`** |

### Key Mechanistic Hypotheses for [Insecticide + Drug] Co-Exposures
1. **Deltamethrin / PBO + Haloperidol (`Pair ID-1 & ID-2`, 601 & 46 shared genes)**:
   - **Hepatic Toxicokinetic & Lipid Collision**: Haloperidol relies on `CYP3A4` and `CYP2D6` for hepatic clearance and `ABCB1` (P-gp) for blood-brain barrier efflux. Co-exposure with PBO (a mechanism-based suicide inhibitor of `CYP3A4`) and Deltamethrin (sharing `CYP3A4`, `CYP2D6`, and `ABCB1`) impairs Haloperidol clearance. Simultaneously, both Deltamethrin (in CTD) and Haloperidol (in `LINCSCP_22231`, `p < 0.01`) perturb **`HMGCR` and `HMGCS1`**, pointing to convergent SREBP-mediated cholesterol/lipid dysregulation in hepatocytes.
   - **Central Toxicodynamic Convergence**: Elevated brain levels of both compounds converge on dopaminergic and calcium-signaling targets (`DRD1`, `DRD2`, `TH`, `CACNA1A`, `CACNA1G`, `BDNF`), increasing the risk of extrapyramidal motor neurotoxicity.
2. **Deltamethrin / PBO + Diazepam (`Pair ID-3 & ID-4`, 54 & 13 shared genes)**:
   - **Metabolic Bottleneck**: Diazepam (an INCB Green List Schedule IV benzodiazepine with 11 L1000 signatures) is N-demethylated by **`CYP2C19` and `CYP3A4`**. Both enzymes are shared with Deltamethrin and inhibited by PBO, creating a high risk of prolonged benzodiazepine sedation and central respiratory depression, especially in `CYP2C19 *2/*3` poor metabolizers.
   - **Direct Receptor Complex Intersection**: Deltamethrin and Diazepam intersect across four subunits of the GABA-A receptor complex (**`GABRA1`, `GABRA2`, `GABRA4`, `GABRA5`**) plus `GABBR1`, linking pyrethroid-induced picrotoxin-like GABA-A antagonism with benzodiazepine allosteric modulation.
3. **Permethrin + Fluoxetine (`Pair ID-5`, 108 shared genes) & Deltamethrin + Clozapine (`Pair ID-6`, 494 shared genes)**:
   - Fluoxetine is a potent clinical inhibitor of `CYP2D6`, `CYP2C19`, and `CYP3A4`. When a patient taking Fluoxetine or Clozapine is exposed to Permethrin or Deltamethrin, mutual competition at **`CYP2C19`, `CYP3A4`, and `ABCB1`/`ABCC4`** slows pyrethroid detoxification while converging on monoamine transporters (`SLC6A2`, `SLC6A3`), serotonin/dopamine receptors (`HTR4`, `DRD1/2/4`), and hepatic sterol synthesis (`HMGCR`, `HMGCS1`).

## 8.4 Epistemological Discipline: Five Mandatory LINCS Inference Limits ("DO NOT CLAIM")

In strict compliance with Week 10 Slide 16, our report enforces five epistemological boundaries when interpreting LINCS data alongside CTD and GEO:
- **Do Not Claim `0 signatures → "no effect"`**: The absence of all 14 insecticides and narcotics in LINCS L1000 reflects library selection bias toward therapeutic small molecules, not biological inertness.
- **Do Not Claim `HepG2 liver cancer cells → "brain effect"`**: Cholesterol biosynthesis upregulation (`HMGCR`, `HMGCS1`) in `LINCSCP_22231` is an observed 6-hour hepatocellular response; neural effects must be supported separately by brain-derived datasets (`GSE153017`) or `NeuroLINCS`.
- **Do Not Claim `Single-drug signature → "mixture synergy"`**: `LINCSCP_22231` measures Haloperidol alone (`10 µM`). Proving synergistic interaction requires matched `A-only`, `B-only`, and `A+B` experimental designs against an explicit null model (e.g., Bliss independence or Loewe additivity).
- **Do Not Claim `Similar signature → "same mechanism"`**: Modest knockdown concordance (`|concordance| <= 0.24` in HepG2) generates testable hypotheses, not proof of identical molecular targets.
- **Do Not Claim `Gene not in 978 → "gene unchanged"`**: Because `CYP3A4`, `CYP2D6`, `DRD2`, and `SCN1A` are absent from the 978 L1000 landmark probes, their transcriptional status in `LINCSCP_22231` is unmeasured rather than unperturbed.

## 8.5 iLINCS GeneMANIA Functional Network Curation: From Raw Default Hairball (Before) to Pruned Mechanistic Bridge Graph (After)

A critical challenge identified in Section 8.2 is that L1000 directly measures only 978 landmark genes, leaving canonical xenobiotic enzymes (`CYP3A4`, `CYP2C19`, `CYP2D6`, `POR`) and neurotoxicity targets (`DRD2`, `GABRA1`, `SCN4A`, `SHH`) unmeasured in `LINCSCP_22231`. While iLINCS provides a direct one-click export to **GeneMANIA** for network analysis, **using the raw default GeneMANIA output as-is produces an uninformative and cluttered graph (Figure 6, Panel A)** for three methodological reasons:
1. **The "Sterol Echo Chamber" Problem**: Submitting only the 9 L1000 up-regulated genes (`HMGCR`, `HMGCS1`, `FDFT1`, `ACAT2`, etc.) causes GeneMANIA's default algorithm to pull in 20 additional generic cholesterol enzymes, forming an isolated sterol cluster with zero connection to pesticide/drug detoxification (`CYP3A4`, `CYP2C19`) or neurotoxicity (`SHH`, `BDNF`).
2. **The Unfiltered "Hairball" Problem**: Even when external genes are dumped in, default settings display all **160 unpruned edges** simultaneously across a circular layout, burying true physical enzyme complexes beneath weak generic co-expression and text-mining noise.
3. **Missing Obligatory ER Bridge Hubs**: Without actively searching for and adding intermediate endoplasmic reticulum (ER) redox and sterol-sensing cofactors (**`POR`, `CYB5A`, `SREBF2`, `INSIG1`**), the physical link between L1000 sterol enzymes and xenobiotic CYPs remains hidden.

To transform the raw output into an interpretable, publication-grade mechanistic network (**Figure 6, Panel B & Panel C**), we applied a **4-Step Iterative Network Curation Workflow**:
- **Step 1 (Targeted Query Expansion)**: We combined 7 measured L1000 sterol seeds (`HMGCR`, `HMGCS1`, `SQLE`, `CYP51A1`, `DHCR7`, `FDFT1`, `ACAT2`) with **4 manually added ER bridge hubs (`POR`, `CYB5A`, `SREBF2`, `INSIG1`)**, **4 unmeasured CYP/efflux targets (`CYP3A4`, `CYP2C19`, `CYP2D6`, `ABCB1`)**, and **6 neural/GEO endpoints (`SHH`, `BDNF`, `DRD2`, `GABRA1`, `SCN4A`, `ACHE`)**.
- **Step 2 (Evidence-Based Edge Pruning)**: Out of **160 raw edges** (`data/w10_genemania_functional_network_edges.csv`), we pruned weak generic intra-cluster noise and peripheral clutter (`AQP9`, `AURKB`, `SLC6A4`), retaining **58 high-confidence curated edges** (`experiment/w10_genemania_curated_pruned_edges.csv`) anchored by **Physical Interactions (PPI)**, **Co-expression**, **Pathway**, and **Shared Protein Domains** (Table 8.4).
- **Step 3 (4-Tier Causal Layout)**: Nodes were organized into four functional tiers from left to right (Tier 1: Measured L1000 Seeds → Tier 2: Added ER Bridge Hubs → Tier 3: Unmeasured CYPs/Efflux → Tier 4: Neural/GEO Endpoints) with explicit score callouts.

| Bridge Gene A (Tier / Module) | Bridge Gene B (Tier / Module) | Network Score | GeneMANIA Evidence Categories | Mechanistic Significance of the Curated Bridge |
| :--- | :--- | :---: | :--- | :--- |
| **`POR`** (Tier 2: Added ER Bridge) | **`CYP3A4`** (Tier 3: Added CYP Target) | **0.998** | **Physical Interaction + Pathway** | Obligatory ER electron transfer complex inhibited by PBO and shared by Haloperidol/Diazepam |
| **`POR`** (Tier 2: Added ER Bridge) | **`CYP2C19`** (Tier 3: Added CYP Target) | **0.996** | **Physical Interaction + Pathway** | Obligatory ER electron transfer to primary Diazepam / Fluoxetine / Pyrethroid clearance enzyme |
| **`HMGCR`** (Tier 1: L1000 Sterol) | **`INSIG1`** (Tier 2: Added ER Bridge) | **0.995** | **Physical Interaction + Co-expression** | Sterol-sensing ER membrane complex regulating `HMGCR` degradation and `SREBF2` cleavage |
| **`CYP51A1`** (Tier 1: L1000 Sterol) | **`POR`** (Tier 2: Added ER Bridge) | **0.934** | **Co-expression + Physical Interaction** | `POR` donates electrons to both L1000 sterol `CYP51A1` and xenobiotic `CYP3A4`/`2C19`/`2D6` |
| **`CYB5A`** (Tier 2: Added ER Bridge) | **`CYP3A4`** (Tier 3: Added CYP Target) | **0.892** | **Physical Interaction (Redox Co-factor)** | Secondary ER electron donor coupling lipid desaturation/sterols to `CYP3A4` catalysis |
| **`SHH`** (Tier 4: GEO `GSE153017`) | **`BDNF`** (Tier 4: Neural Target) | **0.745** | **Pathway / Functional Association** | Links pyrethroid+PBO cortical morphogen (`SHH`) to drug/opioid synaptic neurotrophin (`BDNF`) |
| **`HMGCR`** (Tier 1: L1000 Sterol) | **`CYP3A4`** (Tier 3: Added CYP Target) | **0.628** | **Functional / Hepatic ER Association** | Connects top `LINCSCP_22231` up-regulated gene (`HMGCR`) to primary PBO/drug enzyme (`CYP3A4`) |
| **`SQLE`** (Tier 1: L1000 Sterol) | **`POR`** (Tier 2: Added ER Bridge) | **0.585** | **Co-expression** | Squalene epoxidase is co-expressed with P450 oxidoreductase (`POR`) in hepatocytes |
| **`SHH`** (Tier 4: GEO `GSE153017`) | **`DHCR7`** (Tier 1: L1000 Sterol) | **0.541** | **Pathway / Biochemical Modification** | `SHH` morphogen activation requires covalent cholesterol attachment (`HMGCR`→`DHCR7` axis) |
| **`CYP51A1`** (Tier 1: L1000 Sterol) | **`CYP2C19`** (Tier 3: Added CYP Target) | **0.538** | **Shared Protein Domain (CYP450)** | Evolutionary P450 heme-thiolate domain shared between sterol and pesticide/diazepam CYPs |
| **`HMGCR`** (Tier 1: L1000 Sterol) | **`POR`** (Tier 2: Added ER Bridge) | **0.468** | **Co-expression** | Rate-limiting cholesterol enzyme co-fluctuates transcriptionally with `POR` |
| **`HMGCR`** (Tier 1: L1000 Sterol) | **`ABCB1`** (Tier 3: Added Efflux Target) | **0.440** | **Co-expression + Physical Interaction** | Membrane cholesterol (`HMGCR`) directly modulates P-gp (`ABCB1`) efflux transporter activity |

### Three Key Biological Insights Revealed by Curation of the GeneMANIA Network
1. **The `POR` / `CYB5A` / `INSIG1` Endoplasmic Reticulum Redox Bottleneck**:
   - Curating the network with **`POR`** and **`CYB5A`** reveals why hepatic cholesterol synthesis (`LINCSCP_22231`) and xenobiotic metabolism collide: `CYP51A1`, `SQLE`, and `HMGCR` are tightly **co-expressed** (`0.468–0.934`) and **physically coupled** to **`POR`**, which is simultaneously the obligatory electron donor for **`CYP3A4` (`0.998`)**, **`CYP2C19` (`0.996`)**, and **`CYP2D6`**. When PBO or pyrethroids inhibit `CYP3A4`/`CYP2C19` on the same ER membrane, both xenobiotic clearance and hepatic sterol homeostasis compete for the `POR`/`CYB5A` redox hub.
2. **The `HMGCR`–`ABCB1` Membrane Efflux Coupling (`score = 0.440`, Co-expression & Physical Interaction)**:
   - Adding **`ABCB1`** exposes a direct **Co-expression and Physical Interaction** link with **`HMGCR`**. Because P-gp (`ABCB1`) catalytic efflux depends on membrane cholesterol microdomains, drug-induced `HMGCR` perturbation and PBO/pyrethroid-mediated `ABCB1` inhibition converge on the same blood-brain barrier and biliary efflux pump.
3. **The Cholesterol (`HMGCR`/`DHCR7`) → Sonic Hedgehog (`SHH`) → `BDNF` Neurotoxicity Bridge**:
   - Adding the GEO `GSE153017` hub **`SHH`** links it directly to the L1000 sterol enzyme **`DHCR7` (`score = 0.541`)** and the neural plasticity hub **`BDNF` (`score = 0.745`)**, reflecting the biochemical requirement that `SHH` must be covalently modified by cholesterol to execute neural repair signaling.

## 8.6 AOP-Wiki to iLINCS Bridge: Searching 'Find Signatures With' by Pharmacological Action, Mechanism (MoA), and Target Gene

Even when exact chemical-name searches (`Permethrin`, `Deltamethrin`, `Prallethrin`, `PBO`) return `0` signatures in iLINCS, **iLINCS Signatures Search (`Find signatures with...`)** supports querying by **Pharmacological Action / Mechanism of Action (`integratedMoas`)**, **Target Gene (`GeneTargets`)**, and **Consensus Gene Knockdown (`LIB_6`)**. By mapping the **Molecular Initiating Events (MIEs)** and **Key Events (KEs)** established earlier in **AOP-Wiki** (**AOP 442**: VGSC binding → Na+ channel gating disruption → developmental neurotransmission; **AOP 10**: GABA-A chloride channel blockade; **AOP 16**: Acetylcholinesterase inhibition; and **Metabolic Synergism**: CYP450 / P-gp efflux blockade) directly into iLINCS mechanism and target searches, we recover hundreds of human hepatic (`HEPG2`) and neuronal (`NEU`, `NPC`, `SHSY5Y`) transcriptomic signatures (`data/w10_ilincs_aop_moa_target_signatures.csv`, Table 8.5):

| AOP-Wiki Pathway & Causal Event | Unmatched Chemical Class (0 by Name) | iLINCS Search Mode & Query Term | Total iLINCS Signatures | Hepatic (`HEPG2`) & Neural (`NEU`/`NPC`/`SHSY5Y`) | Representative Exemplar Signatures Retrieved |
| :--- | :--- | :--- | :---: | :---: | :--- |
| **AOP 442 MIE 1353 & KE 1977** (VGSC Binding & Na+ Gating) | Pyrethroids (`Permethrin`, `Deltamethrin`, `Prallethrin`) | **MoA**: `sodium channel` / **Target**: `SCN` | **654** (MoA) / **861** (Target) | `HEPG2`: 11 / `NEU`+`NPC`: 16 | `LINCSCP_260163` (`Carbamazepine`, `NEU`), `LINCSCP_262049` (`Mexiletine`, `NPC`), `LINCSKD_17083` (`SCN9A` KD, `HEPG2`) |
| **AOP 10 MIE** (GABA-A Receptor / Cl- Channel Blockade) | Type II Pyrethroid (`Deltamethrin`) + `Diazepam` | **MoA**: `GABA` / **Target**: `GABRA` | **520** (MoA) / **464** (Target) | `HEPG2`: 18 / `NEU`+`NPC`: 20 | **`LINCSCP_262037` (`Fipronil` insecticide, `NPC`)**, **`LINCSCP_219075` (`Fipronil`, `HEPG2`)**, `LINCSCP_40970` (`NEU`) |
| **AOP 16 MIE 12** (Acetylcholinesterase Inhibition) | Organophosphates (`Malathion`, `Chlorpyrifos`) | **MoA**: `cholinesterase` / **Target**: `ACHE` | **345** (MoA) / **292** (Target) | `HEPG2`: 3 / `NEU`+`NPC`: 10 | **`LINCSCP_262156` (`Temefos` OP insecticide, `NPC`)**, **`LINCSCP_11448` (`Carbofuran`)**, `LINCSCP_258668` (`NEU`) |
| **Metabolic Synergism MIE** (Cytochrome P450 Inhibition) | Synergist (`Piperonyl butoxide [PBO]`) | **MoA**: `Cytochrome P450` / **Target**: `CYP` | **903** (MoA) / **802** (Target) | `HEPG2`: 22 / `NEU`+`NPC`: 36 | **`LINCSCP_21541` (`HEPG2`, targets `ABCB1+CYP3A4+CYP51A1`)**, `LINCSCP_22551` (`HEPG2`, `CYP2C19+CYP3A4`) |
| **ER Redox & Efflux Hubs** (`POR`, `ABCB1`, `HMGCR`, `SHH`, `BDNF`) | Shared Metabolic & Cortical Neurotoxicity Hubs | **Consensus Gene Knockdown (`LIB_6`)** | **45** KD sigs (`8 POR`, `9 ABCB1`, `12 HMGCR`, `11 SHH`, `2 BDNF`) | Direct `HEPG2` & `SHSY5Y` Knockdowns | **`LINCSKD_16728` (`POR` KD, `HEPG2`)**, **`LINCSKD_14540` (`ABCB1` KD, `HEPG2`)**, **`LINCSKD_29282` (`BDNF` KD, `SHSY5Y`)** |
"""

# 3. Write Korean Section 8
sec8_ko = """# 제8장: 10주차 LINCS 통합 및 [살충제 + 약물] 교차 도메인 복합 노출 분석

## 8.1 연구 대상 범위 확장의 근거: LINCS 데이터 공백(Coverage Gap)의 극복

9주차 및 10주차 분석에서 도출된 핵심 방법론적 통찰은, 대규모 전사체 교란(perturbation) 데이터베이스라 할지라도 **모든 화학물질군을 포괄하지는 않는다(대규모 ≠ 완전함, Large ≠ Complete)**는 점이다. 수업 워크북에 수록된 **14종의 살충제 성분 전체**(퍼메스린, 델타메스린, 프랄레스린 및 대사 상승제 피페로닐 부톡사이드[PBO] 포함)를 **iLINCS 포털**(`ilincs.org`)의 11개 전체 라이브러리에서 통합 검색한 결과, LINCS L1000, Connectivity Map(CMap), DrugMatrix 모두에서 **시그니처가 `0건`**으로 확인되었다. 본 다중 데이터베이스 통합 프레임워크에서 이러한 부재는 결코 “생물학적 효과 없음(no effect)”으로 오해석되어서는 안 되며, 반드시 **데이터 커버리지 공백(coverage gap)**으로 기록되어야 한다.

반면, 기말 프로젝트의 대상 범위를 **정신과 의약품 및 INCB 통제물질**로 확장하면 LINCS L1000에 축적된 인간 세포 전사체 프로파일을 즉각 활용할 수 있을 뿐만 아니라, 공중보건학적으로 매우 현실적인 복합 노출 연구 질문을 수립할 수 있다. 즉, *“정신질환 치료제(항정신병제, 항우울제, 진정제)를 복용 중인 환자가 가정용 피레스로이드/PBO 살충제에 동시에 노출될 때 어떠한 대사적·신경독성학적 상호작용이 발생하는가?”*이다. 이러한 **[살충제 + 약물]** 조합에서 살충제 측은 PubChem BioAssay, CTD, GEO(`GSE153017`)가 뒷받침하고, 약물 측은 **LINCS L1000** 인간 세포 시그니처, **Enrichr** 경로 농축 분석, 그리고 **iLINCS 연결 시그니처(Connected Signatures)**가 직접적인 전사체 근거를 제공한다(표 8.1).

| 화학물질 분류 | 물질명 (Compound Name) | LINCS L1000 시그니처 | CMap 시그니처 | DrugMatrix (쥐 조직) | 데이터베이스 커버리지 상태 및 분석적 역할 |
| :--- | :--- | :---: | :---: | :---: | :--- |
| **워크북 살충제 (14종 전체)** | Permethrin, Deltamethrin, Prallethrin, PBO 등 | 0 | 0 | 0 | **데이터 공백(Coverage Gap)** (CTD, PubChem, GEO로 보완) |
| **항정신병제(Antipsychotic)** | **Haloperidol (할로페리돌)** | **15** | 3 | 10 | **포함됨** (10주차 대표 시그니처: HepG2 `LINCSCP_22231`) |
| **항정신병제(Antipsychotic)** | **Clozapine (클로자핀)** | **37** | 0 | 5 | **포함됨** (다수 세포주 교란 프로파일 보유) |
| **항정신병제(Antipsychotic)** | **Chlorpromazine (클로르프로마진)** | **32** | 3 | 11 | **포함됨** (L1000 + CMap + DrugMatrix 모두 존재) |
| **항정신병제(Antipsychotic)** | **Risperidone (리스페리돈)** | **37** | 0 | 7 | **포함됨** (L1000 + DrugMatrix) |
| **항우울제(Antidepressant)** | **Fluoxetine (플루옥세틴)** | **33** | 1 | 15 | **포함됨** (강력한 CYP2D6/CYP2C19 억제제) |
| **진정제(INCB Green List)** | **Diazepam (디아제팜)** | **11** | 0 | 12 | **포함됨** (INCB 통제물질이자 LINCS L1000 보유) |
| **마약류(INCB Yellow/Green)** | Morphine, Cocaine, Methamphetamine | 0 | 0 | 0 | **L1000 데이터 공백** (CTD 및 PubChem으로 해독 분석) |
| **마취제(Anesthetic)** | Ketamine (케타민) | 0 | 0 | 3 | **부분 포함** (쥐 조직 DrugMatrix에서만 3건 존재) |

## 8.2 10주차 대표 LINCS L1000 시그니처(`LINCSCP_22231`: HepG2 간세포 내 Haloperidol) 정밀 분석

10주차 표준 분석 프로토콜에 따라, 인간 간암 세포주(**HepG2**)에 **Haloperidol(10 µM)을 6시간 처리**한 대표(exemplar ★) L1000 레코드인 **`LINCSCP_22231`**을 정밀 분석하였다. 간세포(HepG2) 레코드를 선택한 이유는 간이 살충제(델타메스린, 퍼메스린, PBO)와 정신과 약물의 대사 배설이 충돌하는 핵심 장기(CYP 대사 맥락)이기 때문이다.

1. **L1000 랜드마크 유전자 구조 및 미측정 유전자 주의사항**:
   - L1000 분석법은 **978개의 랜드마크(landmark) 유전자**만 직접 측정하고 나머지 11,350개 유전자는 계산적으로 추론한다.
   - 특히 본 연구의 주요 표적인 **`CYP3A4`, `CYP2D6`, `CYP1A1`, `DRD2`, `HTR2A`, `SCN1A`, `POR`는 `LINCSCP_22231`이 직접 측정하는 978개 랜드마크 유전자에 포함되어 있지 않다.** 즉, 978개 유전자 표에서 해당 유전자 행이 없는 것은 *측정되지 않음(not measured)*을 뜻하며, 결코 *발현 변화 없음(unchanged)*을 의미하지 않는다.
2. **유의미한 발현 변화 유전자 선별 (`p < 0.01` 필터)**:
   - 전체 978개 측정 유전자를 P Value 오름차순으로 정렬하여 `p < 0.01` 기준을 적용하면 **총 14개 유전자**(**증가[up] 9개**, **감소[down] 5개**; 14번째 행인 `PAK6`는 웹 화면에서 반올림되어 `0.010`으로 표시되나 실제 다운로드 값은 `p = 0.0099`)가 선별된다.
   - 변화 배수만 크고 통계적 유의성이 부족한 유전자(예: `ADRB2`, log2FC `+5.40`, `p = 0.12`)는 `p < 0.01` 필터에 의해 엄격히 배제된다.
   - 증가한 9개 유전자는 **`HMGCR`, `HMGCS1`, `FDFT1`, `ACAT2`** 등 콜레스테롤 및 지질 합성 경로의 핵심 속도조절 효소들이 주도한다.
3. **Enrichr 경로 농축 분석 및 iLINCS 연결 시그니처(Connected Signatures)**:
   - 증가한 9개 유전자를 **Enrichr**에 입력한 결과, 3개의 독립적인 경로 라이브러리 모두에서 콜레스테롤 및 메발로네이트 생합성 경로가 극도로 유의하게 농축되었다(표 8.2).
   - 또한 **iLINCS Connected Signatures**에서 합의 유전자 녹다운(CGS knockdown) 시그니처와의 부합도(concordance)를 조회한 결과 **270개의 연결된 녹다운 시그니처**가 검출되었으며, 상위 5개 중 4개가 동일한 **HepG2** 세포주에서 관찰되었다(`|concordance| <= 0.24`). 이는 유사한 전사체 시그니처가 세포주 특이적 대사 스트레스를 공유함을 시사할 뿐, 동일한 일차 표적을 증명하는 것은 아님을 보여준다.

| Enrichr 경로 라이브러리 | 최상위 농축 경로 (Top Term) | 일치 유전자 (Hits) | 보정 유의확률 (Adj. p, Benjamini–Hochberg) |
| :--- | :--- | :---: | :---: |
| **WikiPathways 2024** | Mevalonate Arm of Cholesterol Biosynthesis (콜레스테롤 생합성의 메발로네이트 경로) | 4 / 9 | **5.1e-10** |
| **Reactome 2024** | Cholesterol Biosynthesis (콜레스테롤 생합성) | 4 / 9 | **7.9e-9** |
| **Reactome 2024** | Activation of Gene Expression by SREBP (SREBP에 의한 유전자 발현 활성화) | 4 / 9 | **2.6e-8** |
| **GO Biological Process 2025** | Cholesterol Biosynthetic Process (콜레스테롤 생합성 과정) | 3 / 9 | **4.5e-6** |

## 8.3 6개 핵심 [살충제 + 약물] 교차 조합의 다중 데이터베이스 수렴성 분석

CTD의 화학물질-유전자 상호작용, GEO 전사체 시그니처(`GSE153017` 및 `GSE251778`), 그리고 10주차 LINCS `LINCSCP_22231`의 콜레스테롤 생합성 축을 결합하여, 총 6개의 **[살충제 + 약물]** 복합 노출 조합을 정량적으로 평가하였다(표 8.3).

| 조합 ID | 살충제 성분 (총 유전자) | 정신과 약물 / INCB 통제물질 (총 유전자) | 공통 CTD 유전자 수 | 공통 대사 및 수송체 축 (Metabolic/ABC) | 공통 신경 수용체 및 이온통로 축 (Neural) | LINCS 콜레스테롤 합성 축 중첩 |
| :--- | :--- | :--- | :---: | :--- | :--- | :--- |
| **Pair ID-1** | **Deltamethrin** (9,330) | **Haloperidol** (1,388) | **601** | **12개** (`CYP3A4`, `CYP2D6`, `ABCB1`, `ABCC1`, `ABCG2`, `ACAT1`) | **22개** (`DRD1`, `DRD2`, `BDNF`, `ACHE`, `CACNA1A`, `CACNA1G`) | **`HMGCR`, `HMGCS1`, `FASN`, `MSMO1`** |
| **Pair ID-2** | **Piperonyl butoxide** (470) | **Haloperidol** (1,388) | **46** | **2개** (`GSTM1`, `GSTP1` + PBO의 `CYP3A4` 자살성 억제) | **3개** (`ACHE`, `GRIN2C`, `TH`) | HepG2 내 `CYP3A4` 대사 차단 |
| **Pair ID-3** | **Deltamethrin** (9,330) | **Diazepam** (85) | **54** | **4개** (`CYP2C19`, `CYP3A4`, `CYP2B1`, `CYP2B2`) | **10개** (`GABRA1`, `GABRA2`, `GABRA4`, `GABRA5`, `GABBR1`, `BDNF`) | Diazepam L1000 11건 보유 |
| **Pair ID-4** | **Piperonyl butoxide** (470) | **Diazepam** (85) | **13** | **3개** (`CYP2B1`, `CYP2B10`, `CYP2B2` + `CYP3A4`/`2C19` 억제) | **0개** (순수 독성동태학적 대사 배설 지연) | 간 대사 배설 차단 |
| **Pair ID-5** | **Permethrin** (2,264) | **Fluoxetine** (497) | **108** | **9개** (`CYP2C19`, `CYP3A4`, `CYP2C6`, `ABCC4`) | **8개** (`HTR4`, `SLC6A2`, `SLC6A3`, `BDNF`, `ACHE`, `CACNA1G`) | **`HMGCR`, `HMGCS1`** |
| **Pair ID-6** | **Deltamethrin** (9,330) | **Clozapine** (796) | **494** | **19개** (`ABCB1`, `ABCG2`, `ALDH1A1`, `CYP1A2`, `CYP3A4`) | **26개** (`DRD1`, `DRD2`, `DRD4`, `BDNF`, `COMT`, `CACNA1A`) | **`FASN`, `HMGCR`, `HMGCS1`** |

### [살충제 + 약물] 복합 노출의 핵심 기전 가설
1. **델타메스린 / PBO + 할로페리돌 (`Pair ID-1 & ID-2`, 공통 유전자 601개 및 46개)**:
   - **간 대사 배설 충돌 및 콜레스테롤 생합성 교란**: 할로페리돌은 간의 `CYP3A4` 및 `CYP2D6`에 의해 대사되고 뇌혈관장벽의 `ABCB1`(P-gp)에 의해 수송된다. 살충제 보조제인 PBO(강력한 `CYP3A4` 자살성 억제제) 및 델타메스린(`CYP3A4`, `CYP2D6`, `ABCB1` 공유)에 동시 노출될 경우 할로페리돌의 대사 배설이 억제된다. 특히 10주차 `LINCSCP_22231`에서 할로페리돌이 증가시킨 **`HMGCR` 및 `HMGCS1`**이 CTD에서 델타메스린의 표적 유전자로도 동시에 확인되어, 간세포 내 SREBP 매개 지질/콜레스테롤 항상성 교란이 중첩됨을 보여준다.
   - **중추신경계 도파민/칼슘 축 수렴**: 두 물질은 뇌에서 `DRD1`, `DRD2`, `TH`, `CACNA1A/G`, `BDNF`에 동시 수렴하여 추체외로계 운동 장애 및 급성 신경독성 위험을 증폭시킬 수 있다.
2. **델타메스린 / PBO + 디아제팜 (`Pair ID-3 & ID-4`, 공통 유전자 54개 및 13개)**:
   - **대사 병목(Metabolic Bottleneck)**: INCB Green List 통제물질이자 iLINCS에 11건의 L1000 시그니처를 보유한 디아제팜은 **`CYP2C19` 및 `CYP3A4`**에 의해 대사된다. 델타메스린 및 PBO는 바로 이 `CYP2C19`와 `CYP3A4`를 경쟁·억제하므로, 복합 노출 시(특히 `CYP2C19 *2/*3` 대사 저하 유전형 보유자에서) 디아제팜의 반감기가 비정상적으로 연장되어 중증 진정 및 호흡억제 이상반응을 유발할 수 있다.
   - **GABA-A 수용체 복합체 직접 교차**: 두 물질은 **`GABRA1`, `GABRA2`, `GABRA4`, `GABRA5`** 및 `GABBR1`에서 직접 교차한다.
3. **퍼메스린 + 플루옥세틴 (`Pair ID-5`, 공통 유전자 108개) 및 델타메스린 + 클로자핀 (`Pair ID-6`, 공통 유전자 494개)**:
   - 항우울제 플루옥세틴은 그 자체로 강력한 `CYP2D6`, `CYP2C19`, `CYP3A4` 억제제이다. 플루옥세틴 또는 클로자핀 복용자가 피레스로이드 살충제에 노출되면 **`CYP2C19`, `CYP3A4`, `CYP1A2` 및 `ABCB1`/`ABCC4`**에서 상호 대사 저해가 발생하며, 신경계의 모노아민 수송체(`SLC6A2`, `SLC6A3`), 수용체(`HTR4`, `DRD1/2/4`), 그리고 지질 합성 축(`HMGCR`, `HMGCS1`)에서 다중 수렴이 일어난다.

## 8.4 인식론적 규율: 10주차 LINCS 해석 시 절대 주장하지 말아야 할 5대 한계 ("DO NOT CLAIM")

10주차 슬라이드 16의 지침을 엄격히 준수하여, 본 보고서는 LINCS 데이터와 CTD/GEO 데이터를 통합 해석할 때 다음 5가지 과잉 주장을 명시적으로 배제한다:
- **`시그니처 0건 → “생물학적 효과 없음”` 주장 금지**: 14종 살충제와 마약류(모르핀 등)가 LINCS L1000에서 0건인 것은 라이브러리의 화합물 선정 범위 한계(Coverage Gap)이지 독성이 없다는 뜻이 아니다.
- **`간암 세포주(HepG2) 결과 → “뇌/신경계 직접 효과”` 주장 금지**: `LINCSCP_22231`의 콜레스테롤 합성 유전자(`HMGCR`, `HMGCS1`) 증가는 간세포에서 6시간 후 관찰된 반응이며, 뇌 신경독성은 반드시 `GSE153017`이나 `NeuroLINCS` 등 신경계 데이터로 별도 검증해야 한다.
- **`단일 약물 시그니처 → “혼합물 시너지 입증”` 주장 금지**: `LINCSCP_22231`은 할로페리돌 단독 처리(`10 µM`) 결과이다. 실제 혼합물 시너지를 입증하려면 무상호작용 귀무모델(Bliss 또는 Loewe 모델) 하에서 `A 단독`, `B 단독`, `A+B 복합` 실험을 직접 비교해야 한다.
- **`유사한 시그니처 → “동일한 작용 기전”` 주장 금지**: 녹다운 시그니처와의 부합도(`|concordance| <= 0.24`)는 후속 검증을 위한 가설일 뿐 동일한 분자 표적을 증명하지 않는다.
- **`978개 측정 대상에 없는 유전자 → “유전자 변화 없음”` 주장 금지**: `CYP3A4`, `CYP2D6`, `DRD2`, `SCN1A` 등은 L1000의 978개 직접 측정 랜드마크 프로브에 포함되지 않았으므로, 변화가 없는 것이 아니라 측정되지 않은(unmeasured) 것이다.

## 8.5 iLINCS GeneMANIA 네트워크 큐레이션 및 정제: 기본 출력(Before)의 한계와 4단계 다듬기(After)를 통한 브릿지 기전 규명

8.2절에서 확인한 핵심 한계는 L1000이 978개 랜드마크 유전자만 직접 측정하기 때문에, 약물·살충제 대사의 핵심 효소(`CYP3A4`, `CYP2C19`, `CYP2D6`, `POR`)와 신경계 표적(`DRD2`, `GABRA1`, `SCN4A`, `SHH`)이 `LINCSCP_22231`의 직접 측정 목록에서 빠져 있다는 점이다. iLINCS는 선별된 유전자를 **GeneMANIA**로 보내 네트워크를 분석하는 기능을 제공하지만, **기본(default) 설정으로 출력된 그래프를 아무런 추가나 정제 없이 그대로 사용하면 분석적으로 쓸모없는 그래프가 도출된다(그림 6, Panel A [BEFORE])**. 그 이유는 다음 3가지 구조적 한계 때문이다:
1. **‘콜레스테롤 메아리 방(Sterol Echo Chamber)’ 현상**: L1000에서 유의하게 증가한 9개 유전자(`HMGCR`, `HMGCS1`, `FDFT1`, `ACAT2` 등)만 그대로 GeneMANIA에 입력하면, 알고리즘이 주변의 또 다른 콜레스테롤 합성 효소들만 자동으로 불러와 자기들끼리만 뭉친 고립된 군집을 형성하며, 정작 우리가 알고자 하는 살충제/약물 대사(`CYP3A4`, `CYP2C19`)나 신경독성(`SHH`, `BDNF`)과의 연결고리는 전혀 나타나지 않는다.
2. **필터링되지 않은 ‘털뭉치(Hairball)’ 노이즈 문제**: 외부 표적 유전자를 단순히 한꺼번에 집어넣더라도, 기본 출력 상태에서는 신뢰도가 낮은 일반 공발현 및 문헌 동시출현 간선 **160개가 한 원형 레이아웃 안에 무차별적으로 얽혀(Hairball)** 어떤 연결이 실제 물리적 효소 복합체인지 식별할 수 없다.
3. **핵심 소포체(ER) 브릿지 허브 유전자의 누락**: 콜레스테롤 합성 효소와 CYP 해독 효소를 물리적으로 매개하는 소포체 전자전달·센서 단백질(**`POR`, `CYB5A`, `SREBF2`, `INSIG1`**)을 연구자가 직접 찾아서 추가하지 않으면 두 모듈 사이의 생화학적 연결 경로가 단절된다.

따라서 본 연구는 4주차 시각화 정제(Before vs. After) 원칙을 네트워크 분석에 동일하게 적용하여, **4단계 네트워크 큐레이션 및 다듬기(Curation & Pruning) 워크플로우**를 통해 쓸모 있는 기전 브릿지 네트워크(**그림 6, Panel B & Panel C [AFTER]**)를 구축하였다:
- **1단계 (표적 검색 및 브릿지 노드 추가, Query Expansion)**: L1000 측정 콜레스테롤 유전자 7종(`HMGCR`, `HMGCS1`, `SQLE`, `CYP51A1`, `DHCR7`, `FDFT1`, `ACAT2`)에 더해, 이들을 해독 효소와 연결해 줄 **소포체 산화환원·센서 브릿지 허브 4종(`POR`, `CYB5A`, `SREBF2`, `INSIG1`)**, **미측정 CYP 대사 및 수송체 표적 4종(`CYP3A4`, `CYP2C19`, `CYP2D6`, `ABCB1`)**, 그리고 **신경 수용체 및 GEO 신경독성 종말점 6종(`SHH`, `BDNF`, `DRD2`, `GABRA1`, `SCN4A`, `ACHE`)**을 직접 탐색하여 네트워크에 추가하였다.
- **2단계 (근거 기반 간선 가지치기, Edge Pruning)**: 초기 원시 네트워크의 **160개 간선**(`data/w10_genemania_functional_network_edges.csv`) 중 주변부 노이즈(`AQP9`, `AURKB` 등)와 약한 군집 내 중복 간선을 제거하고, **물리적 단백질 상호작용(Physical Interaction)**, **고신뢰도 공발현(Co-expression)**, **생화학 경로(Pathway)**, **공통 단백질 도메인(Shared Protein Domain)** 근거가 명확한 **58개 핵심 정제 간선**(`experiment/w10_genemania_curated_pruned_edges.csv`)만 남겼다(표 8.4).
- **3단계 (4계층 인과적 레이아웃 재배치, 4-Tier Layout)**: 원형 털뭉치 구조를 탈피하여 **[Tier 1: L1000 측정 콜레스테롤 유전자] → [Tier 2: 추가된 소포체 브릿지 허브(`★POR`, `★INSIG1`, `★CYB5A`, `★SREBF2`)] → [Tier 3: 미측정 CYP 및 유출 펌프(`CYP3A4`, `CYP2C19`, `CYP2D6`, `ABCB1`)] → [Tier 4: 신경계 및 GEO 신경독성 표적(`SHH`, `BDNF`, `DRD2`, `GABRA1`)]**의 4계층 흐름도로 다듬고 핵심 연결 점수를 간선 위에 직접 표기하였다.

| 브릿지 유전자 A (계층 / 모듈) | 브릿지 유전자 B (계층 / 모듈) | 네트워크 점수 | GeneMANIA 상호작용 근거 유형 | 정제된 네트워크 브릿지의 생물학적·독성학적 의미 |
| :--- | :--- | :---: | :--- | :--- |
| **`POR`** (Tier 2: 추가된 소포체 브릿지) | **`CYP3A4`** (Tier 3: 미측정 CYP 표적) | **0.998** | **물리적 상호작용(PPI) + 경로** | PBO가 억제하고 할로페리돌/델타메스린이 경쟁하는 `CYP3A4`의 필수 전자공여 복합체 |
| **`POR`** (Tier 2: 추가된 소포체 브릿지) | **`CYP2C19`** (Tier 3: 미측정 CYP 표적) | **0.996** | **물리적 상호작용(PPI) + 경로** | 디아제팜·플루옥세틴·피레스로이드 대사 효소(`CYP2C19`)에 전자를 전달하는 필수 파트너 |
| **`HMGCR`** (Tier 1: L1000 콜레스테롤) | **`INSIG1`** (Tier 2: 추가된 소포체 브릿지) | **0.995** | **물리적 상호작용 + 공발현** | 소포체 막에서 `HMGCR` 분해와 `SREBF2` 활성화를 직접 제어하는 스테롤 감지 복합체 |
| **`CYP51A1`** (Tier 1: L1000 콜레스테롤) | **`POR`** (Tier 2: 추가된 소포체 브릿지) | **0.934** | **공발현(Co-expression) + 물리적 상호작용** | `POR`는 콜레스테롤 합성(`CYP51A1`)과 살충제/약물 대사(`CYP3A4`/`2C19`/`2D6`) 모두에 전자를 공급 |
| **`CYB5A`** (Tier 2: 추가된 소포체 브릿지) | **`CYP3A4`** (Tier 3: 미측정 CYP 표적) | **0.892** | **물리적 상호작용 (보조 전자공여체)** | 지질/스테롤 대사와 `CYP3A4` 약물 산화를 동시에 보조하는 소포체 시토크롬 b5 단백질 |
| **`SHH`** (Tier 4: GEO `GSE153017`) | **`BDNF`** (Tier 4: 신경계 표적) | **0.745** | **경로 / 기능적 상호작용** | 피레스로이드+PBO 수렴 신경독성 인자(`SHH`)와 약물/마약류 신경영양인자(`BDNF`)의 직접 연결 |
| **`HMGCR`** (Tier 1: L1000 콜레스테롤) | **`CYP3A4`** (Tier 3: 미측정 CYP 표적) | **0.628** | **기능적 / 소포체 공조** | `LINCSCP_22231` 최상위 증가 유전자(`HMGCR`)와 PBO/할로페리돌 핵심 대사효소(`CYP3A4`)의 연결 |
| **`SQLE`** (Tier 1: L1000 콜레스테롤) | **`POR`** (Tier 2: 추가된 소포체 브릿지) | **0.585** | **공발현(Co-expression)** | 스쿠알렌 에폭시화효소(`SQLE`)와 P450 산화환원효소(`POR`)가 간세포에서 함께 발현됨 |
| **`SHH`** (Tier 4: GEO `GSE153017`) | **`DHCR7`** (Tier 1: L1000 콜레스테롤) | **0.541** | **경로 / 생화학적 수식** | `SHH`(소닉 헤지호그) 단백질이 활성화되려면 콜레스테롤(`HMGCR`→`DHCR7`)의 공유결합 수식이 필수적임 |
| **`CYP51A1`** (Tier 1: L1000 콜레스테롤) | **`CYP2C19`** (Tier 3: 미측정 CYP 표적) | **0.538** | **공통 단백질 도메인 (CYP450)** | 스테롤 합성 효소와 살충제/디아제팜 대사 효소가 동일한 Cytochrome P450 헴-티올레이트 도메인을 공유 |
| **`HMGCR`** (Tier 1: L1000 콜레스테롤) | **`POR`** (Tier 2: 추가된 소포체 브릿지) | **0.468** | **공발현(Co-expression)** | 콜레스테롤 합성 속도조절 효소(`HMGCR`)가 전사체 수준에서 `POR`와 동조 발현됨 |
| **`HMGCR`** (Tier 1: L1000 콜레스테롤) | **`ABCB1`** (Tier 3: 미측정 수송체 표적) | **0.440** | **공발현 + 물리적 상호작용** | 세포막 콜레스테롤(`HMGCR`)이 약물/살충제 유출 펌프인 P-당단백질(`ABCB1`)의 수송 활성을 직접 조절함 |

### 네트워크 다듬기(Curation)를 통해 비로소 드러난 3대 핵심 연결 기전
1. **추가된 소포체 브릿지 허브(`★POR`, `★CYB5A`, `★INSIG1`)를 통한 전자 전달 병목 규명**:
   - 기본 그래프에서는 보이지 않던 **`POR`**와 **`CYB5A`**를 브릿지 노드로 추가하자, `LINCSCP_22231`에서 증가한 콜레스테롤 효소들(`CYP51A1`, `SQLE`, `HMGCR`)이 왜 살충제/약물 대사 효소(`CYP3A4`, `CYP2C19`, `CYP2D6`)와 충돌하는지가 선명하게 드러났다. 즉, 두 경로 모두 소포체 막에서 **`POR`(`PPI 0.996~0.998`, `공발현 0.934`)**와 **`CYB5A`(`PPI 0.892`)**로부터 전자를 공급받아야 작동하므로, PBO나 피레스로이드가 `CYP3A4`/`CYP2C19`를 점유·억제할 때 약물 해독과 간세포 콜레스테롤 항상성이 동일한 소포체 산화환원 허브에서 병목을 일으킨다.
2. **`HMGCR`–`ABCB1` 세포막 콜레스테롤-수송체 결합 (`score = 0.440`, 공발현 및 물리적 상호작용)**:
   - 미측정 유출 수송체인 **`ABCB1`(P-gp)**을 추가하고 노이즈를 제거한 결과, `HMGCR`과 `ABCB1` 사이의 직접적인 **공발현 및 물리적 상호작용**이 확인되었다. `ABCB1`의 약물·살충제 배출 활성은 세포막 내 콜레스테롤 미세환경에 의존하므로, 할로페리돌에 의한 콜레스테롤 합성 교란(`HMGCR`)과 PBO/델타메스린에 의한 `ABCB1` 억제가 뇌혈관장벽 및 간 담즙 배출 장벽에서 시너지적으로 작용할 수 있음을 보여준다.
3. **콜레스테롤 합성(`HMGCR`/`DHCR7`) → 소닉 헤지호그(`SHH`) → `BDNF` 신경독성 브릿지**:
   - GEO `GSE153017` 피질 신경독성 핵심 유전자인 **`SHH`(Sonic Hedgehog)**를 추가하자, 콜레스테롤 합성 효소인 **`DHCR7`(`score = 0.541`)** 및 신경가소성 인자 **`BDNF`(`score = 0.745`)**와의 직접 경로가 연결되었다. 생화학적으로 `SHH` 단백질은 C-말단에 **콜레스테롤이 공유결합**되어야만 정상적인 신경 보호 신호를 전달할 수 있으므로, 콜레스테롤 대사 교란(`LINCSCP_22231`)이 어떻게 `SHH`–`BDNF` 축의 피질 신경독성(`GSE153017`)과 이어지는지를 명확히 설명해 준다.

## 8.6 AOP-Wiki와 iLINCS의 기전 기반 연결: 화학물질명 대신 약리학적 작용·메커니즘(MoA)·표적 유전자로 시그니처 검색하기

살충제 성분명(`Permethrin`, `Deltamethrin`, `Prallethrin`, `PBO`)으로 검색했을 때는 iLINCS에서 `0건`이 반환되지만, **iLINCS의 `Signatures Search (Find signatures with...)`** 기능은 화학물질 이름뿐만 아니라 **약리학적 작용 및 메커니즘(`integratedMoas`)**, **표적 유전자(`GeneTargets`)**, 그리고 **유전자 녹다운(`LIB_6`)**을 기준으로 검색할 수 있다. 따라서 앞선 4주차 **AOP-Wiki**에서 규명한 분자개시사건(MIE) 및 핵심사건(KE)(**AOP 442**: 전압개폐 나트륨 채널[VGSC] 결합 → 게이팅 교란 → 발달 신경전달 변화; **AOP 10**: GABA-A 염소이온 채널 차단; **AOP 16**: 아세틸콜린에스테라제[AChE] 억제; **대사 상승 기전**: CYP450 및 `ABCB1` 억제)을 iLINCS의 기전·표적 검색어로 전환하면, 인간 간세포(`HEPG2`)와 인간 신경세포(`NEU` 성체 뉴런, `NPC` 신경전구세포, `SHSY5Y` 신경모세포종)에서 측정된 수백 건의 실제 전사체 시그니처를 확보할 수 있다(`data/w10_ilincs_aop_moa_target_signatures.csv`, 표 8.5):

| AOP-Wiki 독성 경로 및 핵심 단계 | 화학물질명 검색 시 공백 물질군 (Name=0) | iLINCS 검색 방식 및 쿼리 키워드 | 검출된 총 시그니처 수 | 간세포(`HEPG2`) 및 인간 신경세포(`NEU`/`NPC`/`SHSY5Y`) | 기전·표적 검색으로 발굴된 대표(Exemplar) 시그니처 |
| :--- | :--- | :--- | :---: | :---: | :--- |
| **AOP 442 MIE 1353 & KE 1977** (전압개폐 Na+ 채널 결합 및 게이팅 교란) | 피레스로이드 (`Permethrin`, `Deltamethrin`, `Prallethrin`) | **기전(MoA)**: `sodium channel` / **표적**: `SCN` | **654건**(MoA) / **861건**(표적) | `HEPG2`: 11건 / `NEU`+`NPC`: 16건 | `LINCSCP_260163` (`Carbamazepine`, 인간 뉴런 `NEU`), `LINCSCP_262049` (`Mexiletine`, 신경전구세포 `NPC`), `LINCSKD_17083` (`SCN9A` 녹다운, `HEPG2`) |
| **AOP 10 MIE** (GABA-A 수용체 / Cl- 채널 차단 및 조절) | 제2형 피레스로이드(`Deltamethrin`) + `Diazepam` | **기전(MoA)**: `GABA` / **표적**: `GABRA` | **520건**(MoA) / **464건**(표적) | `HEPG2`: 18건 / `NEU`+`NPC`: 20건 | **`LINCSCP_262037` (`Fipronil` 살충제, 신경전구세포 `NPC`)**, **`LINCSCP_219075` (`Fipronil`, 간세포 `HEPG2`)**, `LINCSCP_40970` (`GABRA1`, `NEU`) |
| **AOP 16 MIE 12** (아세틸콜린에스테라제 [AChE] 억제) | 유기인계 살충제 (`Malathion`, `Chlorpyrifos`) | **기전(MoA)**: `cholinesterase` / **표적**: `ACHE` | **345건**(MoA) / **292건**(표적) | `HEPG2`: 3건 / `NEU`+`NPC`: 10건 | **`LINCSCP_262156` (`Temefos` 유기인계 살충제, `NPC`)**, **`LINCSCP_11448` (`Carbofuran` 살충제)**, `LINCSCP_258668` (`NEU`) |
| **대사 상승(Synergism) MIE** (Cytochrome P450 대사 억제) | 대사 상승제 (`Piperonyl butoxide [PBO]`) | **기전(MoA)**: `Cytochrome P450` / **표적**: `CYP` | **903건**(MoA) / **802건**(표적) | `HEPG2`: 22건 / `NEU`+`NPC`: 36건 | **`LINCSCP_21541` (`HEPG2`, 표적이 `ABCB1+CYP3A4+CYP51A1` 3중 일치!)**, `LINCSCP_22551` (`HEPG2`, `CYP2C19+CYP3A4`) |
| **소포체 브릿지 및 신경독성 허브** (`POR`, `ABCB1`, `HMGCR`, `SHH`, `BDNF`) | GeneMANIA 핵심 브릿지 및 GEO 수렴 허브 | **합의 유전자 녹다운 (`LIB_6`)** | **45건** (`POR` 8, `ABCB1` 9, `HMGCR` 12, `SHH` 11, `BDNF` 2) | `HEPG2` 간세포 및 `SHSY5Y` 신경세포 직접 녹다운 보유 | **`LINCSKD_16728` (`POR` 녹다운, `HEPG2`)**, **`LINCSKD_14540` (`ABCB1` 녹다운, `HEPG2`)**, **`LINCSKD_29282` (`BDNF` 녹다운, `SHSY5Y`)** |
"""

with open(os.path.join(DRAFT_DIR, "section8_w10_lincs_insecticide_drug_solar.md"), "w", encoding="utf-8") as f:
    f.write(sec8_en.strip())

with open(os.path.join(DRAFT_KO_DIR, "section8_w10_lincs_insecticide_drug_solar_ko.md"), "w", encoding="utf-8") as f:
    f.write(sec8_ko.strip())

print("Saved English and Korean Section 8 drafts!")
