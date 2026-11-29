# Section 3: PPT Benchmark Case — Competitive Metabolic Clearance (Prallethrin + Permethrin)

## 3.1 Case Designation and Data Integration Context

Pair 2 (Benchmark) constitutes the second pesticide co-exposure pair in the toxicogenomic mining pipeline, positioned as a **Type I pyrethroid vs. Type I pyrethroid** competitive clearance exemplar. The pair comprises **Permethrin** (CID 19812, CAS 52645-53-1) and **Prallethrin** (CID 17539, CAS 29985-68-4), both classified as Type I pyrethroids lacking the α-cyano substituent characteristic of Type II variants. This structural homology is the mechanistic prelude: two electronically and sterically similar esters competing for identical hepatic Phase I biotransformation routes.

The integration methodology for this case proceeds via a **chemical-first CTD/PubChem mining strategy**, given the limited transcriptional footprint of Prallethrin in publicly deposited transcriptomic archives. Permethrin's annotated gene set (2,264 genes, drawn from CTD curated chemical-gene interactions and PubChem bioactivity assertions) provides the permissive target universe; Prallethrin's far smaller set (15 genes) reflects sparse database coverage rather than a biologically trivial interactome, a caveat explicitly carried forward in analysis.

**Join keys applied:**
- NCBI Entrez GeneID (primary key for CTD gene-chemical assertions)
- PubChem CID (chemical identity anchor for PUG REST/PVG view reconciliation)
- UniProt accession (used secondarily for CYP isoform mapping)

---

## 3.2 Overlap Topology: 13 Shared Genes

From the database join, the intersection yields **13 shared genes** between Permethrin (2,264) and Prallethrin (15):

| Metric | Value |
|---|---|
| Permethrin total genes (CTD + PubChem curated) | 2,264 |
| Prallethrin total genes | 15 |
| **Intersection (shared chemical genes)** | **13** |
| Shared metabolic genes | 0 |
| Shared metabolic examples | *none documented* |
| Shared neural genes | 1 |
| Shared neural example | **ACHE** (Acetylcholinesterase, ENSG00000126337) |
| Shared stress-response genes | 0 |
| Shared stress examples | *none documented* |

**Intersection statistics.** The Jaccard index of the gene-set overlap is computationally negligible:

$$
J = \frac{|G_{\text{Perm}} \cap G_{\text{Pra}}|}{|G_{\text{Perm}} \cup G_{\text{Pra}}|} = \frac{13}{2264 + 15 - 13} \approx \frac{13}{2266} \approx 5.74 \times 10^{-3}
$$

The extremely low Jaccard coefficient is expected and narratively informative: the two pyrethroids' annotated interactomes occupy nearly disjoint subspaces except for a few anchor target genes.

**Functional annotation of the 13 shared genes.**

Of the 13 shared genes, only **ACHE** — acetylcholinesterase — is flagged as a *neural-domain* gene in the manifest. This is a noteworthy quirk: pyrethroids do not directly inhibit AChE as their primary mechanism (unlike organophosphates), but ACHE appears in both chemical-gene interaction compendia, likely via secondary neurotoxicity cascades or assay artifacts in high-throughput cytotoxicity screens. The absence of any curated shared metabolic CYP isoform in the direct intersection (shared_metabolic_count = 0) requires mechanistic interpretation beyond the strict database record.

---

## 3.3 Mechanistic Hypothesis: Isoform Substrate Competition at CYP2C19 and CYP3A4

*Note: This subsection presents a computational mechanistic hypothesis inferred from chemical structure homology and known hepatic clearance pathways, explicitly distinguished from empirically curated CTD documentation.*

Although the CTD curation does not currently record any shared CYP isoform in the 13-gene intersection, the **pharmacokinetic basis for competitive clearance** is drawn from well-established hepatic metabolism of Type I pyrethroids:

1. **Primary clearance route.** Pyrethroids, including Permethrin and Prallethrin, undergo extensive hepatic oxidation via **CYP2C19** and **CYP3A4** (with secondary contributions from CYP2C9, CYP1A2, and CYP3A5 in polymorphic variation). The metabolic sequence proceeds via ester hydrolysis (carboxylesterases) followed by CYP-mediated oxidation of the acid moiety to phenoxybenzoic acid metabolites.

2. **Substrate competition model.** Co-administration of two structurally similar Type I pyrethroids predicts **saturation of the CYP2C19/CYP3A4 bottleneck**, producing:
   - Non-linear, supra-additive elevation of systemic exposure (AUC) for at least one of the congeners
   - Competitive inhibition kinetics where the lower-Km pyrethroid species effectively shields the higher-Km species from metabolic clearance
   - Delayed elimination half-life of the competing pyrethroid, prolonging its target residence time on voltage-gated sodium channels (Nav1).

3. **Contrast with Case C-024 (Deltamethrin + PBO).** The mechanistic distinction between the two benchmark cases is sharp:
   - **Case C-024 (PBO synergy):** PBO is a *mechanism-based (suicide) inhibitor* of multiple CYP isoforms (CYP1A1, CYP1B1, CYP2B6, CYP3A4) and CYP-mediated efflux transporters (ABCB1, ABCC2), causing near-irreversible inactivation of the clearance machinery. This is **enzyme inactivation**, not substrate competition.
   - **Pair 2 (Prallethrin + Permethrin):** Here, both agents are *substrates* for the same CYP isoforms. No suicide inactivation occurs; instead, **isoform occupancy competition** reduces clearance throughput. The kinetic difference is critical: PBO produces a prolonged window of CYP inactivity regardless of substrate identity, whereas substrate competition is reversible and concentration-dependent.

4. **Expected metabolic gene absence in the intersection.** The manifest confirms zero shared metabolic genes. This absence is mechanistically consistent if the curated CTD interactions for each chemical were derived from independent in vitro assay systems (different cell lines, concentrations, and exposure durations) that did not overlap — a curation artifact, not a biological negation of the shared CYP clearance pathway. Computational prediction (e.g., in silico CYP substrate profiling) would be required to explicitly assert CYP2C19/CYP3A4 as shared clearance hubs; this lies outside the scope of the present empirical database analysis.

---

## 3.4 Differential Gene-Expression Convergence: Absence of GEO Endpoint Overlap

A key feature of Pair 2 is the **complete absence of convergent GEO transcriptomic signature overlap**:

| GEO Dataset | Convergence Gene Count | Convergent Genes |
|---|---|---|
| GSE153017 (cortical neurotoxicity signature) | 0 | — |
| GSE251778 (major depressive disorder signature) | 0 | — |

**Interpretation of null convergence.** The zero-count result with both GSE datasets is an *expected finding* given the architecture of the empirical data:

- **Prallethrin's transcriptional footprint is sparsely represented in GEO.** Prallethrin has only 15 annotated interaction genes in the CTD/PubChem compendium, and it is highly unlikely that any GEO study has specifically profiled Prallethrin-treated vs. control transcriptomes with sufficient depth to register in the curation pipeline. The absence of a prallethrin-specific GEO signature means the intersection against GSE153017 and GSE251778 can only operate through Permethrin's 2,264-gene set, which — despite its size — does not intersect either GEO signature at the curated threshold.

- **Permethrin's GEO footprint.** While Permethrin has a larger gene set and has been profiled in several surfactant and toxicological transcriptomic studies, the curated overlap with GSE153017 (cortical neurotoxicity, primarily designed around organophosphate and glutamate excitotoxicity models) or GSE251778 (psychiatric/depression signature) is not registered in the manifest. This absence does not falsify a potential neurotoxic interaction; it reflects the specific curated thresholds and database coverage.

The absence of GEO convergence distinguishes Pair 2 from Case C-024 (3 convergent genes with GSE153017) and the OP-PYR dual case (19 + 6 convergent genes). The benchmark case thus serves as a **negative control pattern**: where biological plausibility of interaction is high (substrate competition), but database annotation depth is insufficient to yield multi-endpoint convergence, the analysis must robustly report the null.

---

## 3.5 Summary Table — Pair 2 (Benchmark)

| Parameter | Value |
|---|---|
| **Pair ID** | Pair 2 (Benchmark) |
| **Chemical 1** | Permethrin (CID 19812; CAS 52645-53-1) |
| **Chemical 2** | Prallethrin (CID 17539; CAS 29985-68-4) |
| **Mechanism type** | Type I + Type I Pyrethroid — Isoform Substrate Competition |
| **Permethrin gene count** | 2,264 |
| **Prallethrin gene count** | 15 |
| **Shared chemical genes** | 13 |
| **Shared metabolic genes** | 0 |
| **Shared neural genes** | 1 (ACHE) |
| **Shared stress genes** | 0 |
| **GSE153017 convergence** | 0 |
| **GSE251778 convergence** | 0 |
| **Mechanism hypothesis (computational)** | Competitive saturation of CYP2C19/CYP3A4 hepatic clearance; non-linear toxicokinetics expected |
| **Contrast with C-024** | Substrate competition (reversible, concentration-dependent) vs. suicide CYP inactivation by PBO (irreversible) |
| **Expected GEO convergence** | Null — sparse Prallethrin transcriptomic footprint and no curated Permethrin signature overlap with the selected GEO endpoints |

---

## 3.6 Analytical Caveats

1. **Database depth asymmetry.** Prallethrin's 15 annotated genes almost certainly underrepresent its true biological interactome. Reporting the 13-gene intersection as a definitive biological signature of competitive clearance would be misleading; the intersection is a *lower bound constrained by curation asymmetry*.
2. **CYP isoform mapping.** The absence of shared metabolic CYP genes in the manifest is a curated-data observation, not an experimental negation. The CYP2C19/CYP3A4 competitive saturation model is a structurally grounded computational hypothesis requiring in vitro validation (e.g., human liver microsome co-incubation with both pyrethroids and isoform-specific inhibitors).
3. **GSE dataset specificity.** GSE153017 is a cortical neurotoxicity model; GSE251778 is a psychiatric transcriptomic dataset. Neither is a targeted pyrethroid co-exposure transcriptional profiling study, so a null convergence result cannot be interpreted as evidence of absent biological interaction — only as a limitation of the current annotation bridge.

---

## 3.7 Concluding Statement for Section 3

Pair 2 (Prallethrin + Permethrin) exemplifies a **metabolic competition archetype** in pyrethroid toxicology: two Type I congeners occupying the same hepatic CYP clearance niche, predicted to slow each other's elimination and elevate systemic exposure. The 13-gene intersection provides a thin but real molecular bridge; the ACHE neural anchor hints at downstream neurotoxicity overlap without resolving into a convergent GEO signature. The null GEO convergence at both GSE153017 and GSE251778 is the expected data outcome and is reported as such — a transparent documentation of the boundary between mechanistic plausibility and empirical database representation. This benchmark case also serves as a conceptual counterpoint to the C-024 synergy case: substrate competition is mechanistically distinct from suicide inhibition, and the toxicokinetic consequences are correspondingly different in reversibility and concentration-dependence.
