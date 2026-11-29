## Section 6: Public Health Impact, Psychiatric Disease Convergence, and Individual Pharmacogenomic Susceptibility

### 6.1 Mixture-Aware Risk Assessment: From LD~50~ to Kinetic-Dynamic Models

Traditional regulatory toxicology anchors risk characterization on single-chemical no-observed-adverse-effect levels (NOAELs) and LD~50~ benchmarks, implicitly assuming dose-additivity and neglecting metabolic interaction. The convergent genomic data synthesized above — spanning **290 shared genes for Deltamethrin + PBO**, **13 for Permethrin + Prallethrin**, and **3,644 for Chlorpyrifos + Deltamethrin** — collectively refute the single-chemical paradigm. Mixture exposure fundamentally alters both the *topology* and *magnitude* of the transcriptomic response beyond what either constituent alone predicts. Three structural shifts are required in public health risk assessment:

| Dimension | Single-Chemical LD~50~ Model | Mixture + Pharmacogenomic Model |
|-----------|-------------------------------|----------------------------------|
| Dose metric | External administered dose | Internal target-tissue concentration (ADME-corrected) |
| Interaction assumption | Additivity (independent action) | Kinetic synergy (PBO) / competitive antagonism (Permethrin-Prallethrin) / dual ionic mechanism (Chlorpyrifos-Deltamethrin) |
| Susceptibility handling | Population-average, no stratification | Genotype-stratified thresholds via CYP2C19, CYP3A4, ABCB1 polymorphisms |
| Endpoint scope | Acute mortality / apical toxicity | Transcriptomic convergence + psychiatric comorbidity signatures + chronic neuroplasticity |

The **PBO-synergized Deltamethrin** scenario is mechanistically distinct from the **Permethrin-Prallethrin competitive clearance** scenario: the former operates through *time-extended* exposure (PBO locks CYP/efflux capacity, raising the Area Under the Curve [AUC] of deltamethrin at neural tissue), while the latter operates through *dose-rate-limited saturation* of shared CYP2C19/CYP3A4 clearance capacity, producing non-linear internal dose accumulation at co-exposure ratios near 1:1. Risk assessors must therefore parameterize synergy not as a single scalar factor but as a **bivariate function** of both the metabolic inhibitor/inhibitor dose ratio and the genetic capacity of the individual's CYP enzyme pool.

### 6.2 Psychiatric Disease Convergence: Organophosphate/Pyrethroid Signature Overlap with MDD

A convergent transcriptomic signature of **six genes** — `FANCF`, `GIMAP4`, `CSRNP1`, `LFNG`, `NFKBIZ`, and `PYGO2` — emerges at the intersection of organophosphate/pyrethroid co-exposure and the **GSE251778 Major Depressive Disorder (MDD) Signature**. These six genes span functionally coherent pathways directly relevant to the neurobiological substrate of depressive illness:

**Convergence Gene Set — Functional Annotation**

| Gene Symbol | Primary Function | Relevance to Toxicant-Stress Axis |
|-------------|------------------|------------------------------------|
| **`FANCF`** | Fanconi anemia complementation group F; DNA interstrand crosslink repair | Genotoxic stress response; chromosomal instability from pesticide-induced ROS/DNA adduct burden |
| **`GIMAP4`** | GTPase of the immunity-associated protein family; lymphocyte apoptosis and T-cell survival | Immune dysregulation + neuroinflammation in depression; links pesticide immunotoxicity to mood circuit homeostasis |
| **`CSRNP1`** (Axud/CRS harbinger) | Transcriptional regulator; Fos/AP-1 pathway modulator; axodendritic arborization | BDNF-adjacent plasticity pathway; Axud directly regulates synaptic remodeling in hippocampus |
| **`LFNG`** (Lunatic fringe) | Notch signaling modulator; neurogenesis and cortical patterning | Notch pathway perturbation in adult neurogenesis; links developmental + adult neurotoxic exposure to mood circuit remodeling |
| **`NFKBIZ`** (IκBζ) | NF-κB pathway regulator; innate immune gene induction | NF-κB-driven neuroinflammation; chronic cytokine elevation (IL-1β, TNF-α) in depression and pesticide-induced microglial priming |
| **`PYGO2`** | Pygopus homolog 2; Wnt/β-catenin transcriptional co-activator | Wnt signaling in adult hippocampal neurogenesis and neuroplasticity; convergence with deltamethrin/chlorpyrifos Wnt-pathway transcriptomal shifts |

**Mechanistic synthesis.** Organophosphate and pyrethroid exposures are established to induce microglial priming, elevate central pro-inflammatory cytokines, and reduce hippocampal BDNF expression — three of the most replicated peripheral and central biomarkers in MDD. The GSE251778 signature captures a subtle but robust convergence at the level of *neuroimmune-gene regulatory architecture*: the shared transcriptional footprint of neurotoxicant stress and MDD is not merely a non-specific inflammatory response but involves the wiring of specific neuroplasticity- and cell-cycle-regulated genes (`FANCF`, `PYGO2`, `LFNG`) alongside immune homeostasis genes (`GIMAP4`, `NFKBIZ`, `CSRNP1`).

**Clinical implication.** Individuals with chronic or high-frequency occupational pesticide exposure may carry a latent vulnerability to depressive episodes that is mechanistically grounded in the *duration-dependent* accumulation of the six-gene signature convergence, well below acute toxicity thresholds. This argues for psychiatric screening as a component of occupational exposure monitoring in agricultural and vector-control worker populations, independent of overt neurological symptoms.

### 6.3 Individual Pharmacogenomic Susceptibility: CYP2C19 and CYP3A4 Polymorphisms

The heterogeneity of neurological outcomes at identical pesticide exposure doses — from asymptomatic through tremor, paresthesia, cognitive slowing, to severe acute neurotoxicity — is substantially explained by germline variation in the metabolic enzymes that govern the toxicokinetics of pyrethroids and organophosphates. Two loci dominate:

**CYP2C19 Poor-Metabolizer Variants**

- **CYP2C19\*2** (rs4244285, c.681G>A, splice defect): ~15–20% of East Asian and ~2–5% of European populations; homozygous or compound heterozygous individuals have near-complete loss of CYP2C19 catalytic function.
- **CYP2C19\*3** (rs498689, c.636G>A, premature stop codon): prevalent in East Asian populations; reinforces poor-metabolizer phenotype.

CYP2C19 is a primary oxidative clearance pathway for several pyrethroids (including deltamethrin 4-hydroxylation and cyclopropane alcohol oxidation). Poor metabolizers have **elevated deltamethrin AUC** at any given external dose, extending the window of sodium-channel perturbation in peripheral and central nerve terminals. In the context of PBO co-exposure — where CYP capacity is already chemically inhibited — poor metabolizers experience near-total absence of metabolic clearance, compounding the synergistic elevation of neurotoxic potential.

**CYP3A4\*22 (rs55785313, reduced expression)**

- The CYP3A4\*22 allele (intronic/regulatory variant) reduces hepatic CYP3A4 expression approximately 20–40%, with downstream effects on clearance of CYP3A4-dependent pyrethroids and organophosphates (e.g., chlorpyrifos-oxon formation and detoxification pathways).
- CYP3A4\*22 carriers have **slower deltamethrin/intermediate clearance**, especially under CYP1A1/1B1/2B6 saturation by PBO; the redundancy that normally protects CYP3A4-competent individuals is diminished.

**Integrated susceptibility model.** The risk of severe neurotoxic outcome under pyrethroid-organophosphate mixture exposure can be conceptualized as a function of three independent variables:

```
Risk_severity ∝ (External_Dose_X + External_Dose_Y) × (
    1 / (CYP2C19_activity × CYP3A4_activity × CYP1A1_activity × ... )
) × (PBO_inhibition_factor) × (neural_sensitivity_coefficient)
```

Where:
- `CYP2C19_activity` is low/absent in \*2/\*3 carriers;
- `CYP3A4_activity` is reduced in \*22 heterozygotes;
- `PBO_inhibition_factor` ≈ 1 (no PBO) to ≫1 (PBO presence) — reflecting the multiplicative rather than additive interaction;
- `neural_sensitivity_coefficient` reflects voltage-gated channel genetic background (e.g., `SCN4A`, `SCN10A` variants) not yet systematically characterized in pesticide-exposed population cohorts.

**Clinical translation.** Pre-emptive pharmacogenomic genotyping for CYP2C19\*2/\*3 and CYP3A4\*22 should be incorporated into occupational health surveillance programs for pesticide applicators, particularly in populations with high allele frequencies (East/Southeast Asian ancestry populations for CYP2C19 PM variants; broader populations for CYP3A4\*22). Such stratification allows **differential exposure limits**: poor metabolizers should be assigned lower permissible exposure units or excluded from high-intensity mixture applications involving PBO-containing formulations.

### 6.4 Public Health Recommendations

1. **Shift from single-chemical to mixture-based health-based guidance values (HBGVs)**. Regulatory reference values for pyrethroid- and organophosphate-class co-exposures should incorporate kinetic interaction multipliers (PBO synergy factor; CYP saturation function), not merely sum of individual margins-of-exposure.

2. **Integrate psychiatric comorbidity surveillance** into occupational longitudinal cohorts, using the GSE251778 six-gene convergence signature as a candidate molecular marker of neuroinflammation-mediated depression vulnerability, with validation in prospective exposure cohorts.

3. **Adopt CYP2C19/CYP3A4 genotype-stratified exposure management protocols** for pesticide workers, recognizing that the same external exposure produces orders-of-magnitude differences in internal dose depending on metabolic genotype, especially under PBO-containing formulations.

4. **Expand the neurotoxicant-MDD mechanistic evidence base** to include **GSE251778-anchored prospective studies** in pesticide-exposed populations, testing whether the six-gene convergence signature (FANCF, GIMAP4, CSRNP1, LFNG, NFKBIZ, PYGO2) is detectable in peripheral blood prior to clinical depressive episode onset, opening a window for pre-symptomatic intervention.

### 6.5 Epistemological Boundaries (Section-Specific)

- The psychiatric convergence analysis (Section 6.2) relies on the **GSE251778 MDD transcriptomic signature**; the six-gene convergence (`FANCF`, `GIMAP4`, `CSRNP1`, `LFNG`, `NFKBIZ`, `PYGO2`) is a *computational overlap* derived from curated database annotations and does not yet have direct in vivo demonstration of causality between pesticide exposure and depressive episode onset in humans. Causality remains plausible but unproven.
- Pharmacogenomic susceptibility data (Section 6.3) are derived from population allele frequency databases and in vitro CYP metabolic phenotype studies; **prospective cohort data linking specific CYP genotypes to differential pesticide neurotoxicity outcomes in humans remain sparse** and are a priority for future investigation.
- The quantitative risk severity model in Equation 6.3 is a **conceptual framework** for prioritizing research; the specific kinetic coefficients require empirically determined in vivo human pharmacokinetic parameters that are currently limited.
