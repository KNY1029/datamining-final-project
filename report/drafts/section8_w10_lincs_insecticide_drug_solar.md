# Section 8: Week 10 LINCS Integration and Cross-Domain [Insecticide + Drug] Co-Exposure Analysis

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