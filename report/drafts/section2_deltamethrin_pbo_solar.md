# Section 2: Case C-024 — Metabolic Synergism of Deltamethrin and Piperonyl Butoxide

## 2.1 Quantitative Overlap Profile

The C-024 co-exposure pair (Deltamethrin + Piperonyl Butoxide, PBO) exhibits a pronounced asymmetric gene-set architecture. Deltamethrin, a Type II pyrethroid, maps to **9,330** unique genes in the reference toxicogenomics compendium, reflecting its broad neurotoxic and off-target pharmacological footprint. PBO, by contrast, annotates to only **470** genes, consistent with its narrower role as a metabolic synergist rather than a primary effector. The two sets intersect in **290 shared genes**, representing the transcriptional interface where PBO-mediated metabolic blockade amplifies deltamethrin's downstream dysregulation.

Within this shared gene set, functional stratification reveals a **metabolic axis (14 genes)** dominated by cytochrome P450 isoforms and aldehyde/phase-II detoxification enzymes, a **neural axis (4 genes)** encoding ion channels and neurotransmitter receptors, and a **stress/response axis (2 genes)** capturing oxidative and apoptotic load (Table 2.1).

**Table 2.1 — C-024 Gene-Overlap Summary**

| Metric | Count | Representative Members |
|---|---|---|
| Deltamethrin total genes | 9,330 | Broad neurotoxic/pharmacological footprint |
| PBO total genes | 470 | Metabolic synergist signature |
| Shared chemical genes | 290 | Intersection of both annotations |
| Shared metabolic genes | 14 | `CYP1A`, `CYP1B1`, `CYP17A1`, `CYP1A1`, `CYP2B2`, `CYP7B1`, `ALDH1A1`, `GSTM4` |
| Shared neural genes | 4 | `SCN4A`, `GRIN2C`, `ACHE`, `HTR6` |
| Shared stress genes | 2 | `HMOX1`, `CASP3` |
| GSE153017 cortical neurotoxicity convergence | 3 | `SHH`, `AQP9`, `AURKB` |
| GSE251778 MDD signature convergence | 0 | — |

## 2.2 Mechanism — PBO as a Suicide Substrate for CYP450 and Efflux Systems

PBO does not itself produce classical pyrethroid neurotoxicity. Instead, it potentiates deltamethrin by disabling the very clearance machinery that sequesters pyrethroid metabolites and limits systemic exposure. Biochemically, PBO functions as a **mechanism-based (suicide) inhibitor** of several cytochrome P450 isoforms central to pyrethroid oxidative metabolism, most notably `CYP1A1`, `CYP1B1`, `CYP2B6`, and `CYP3A4`. In the present manifest, the shared metabolic gene set (`CYP1A`, `CYP1B1`, `CYP1A1`, `CYP2B2`, `CYP17A1`, `CYP7B1`, `ALDH1A1`, `GSTM4`, and others) captures exactly this intersection: the enzymes whose transcription is perturbed by both compounds and whose catalytic activity is simultaneously compromised by PBO.

The consequence is a two-pronged toxicokinetic trap:

1. **Hepatic/extrahepatic CYP450 blockade** — Oxidative clearance of deltamethrin and its metabolite intermediates is slowed, extending the effective half-life of the parent pyrethroid and increasing target-tissue residence time.
2. **ABC efflux transporter interference** — PBO also impairs ATP-dependent efflux systems, including `ABCB1` and `ABCC2`, that would otherwise export pyrethroid conjugates from the central nervous system and biliary compartments. This reduces the cell's ability to extrude the toxin once it has entered neural tissue.

With clearance suppressed, deltamethrin's primary mode of action — persistent modulation of voltage-gated sodium channels — propagates with reduced metabolic counter-pressure. The shared neural gene set (`SCN4A`, `GRIN2C`, `ACHE`, `HTR6`) reflects the transcriptional targets that sustain prolonged sodium channel gating (exemplified by `SCN4A`), altered glutamatergic signaling (`GRIN2C`), and downstream cholinergic/serotonergic stress (`ACHE`, `HTR6`). In parallel, the stress axis (`HMOX1`, `CASP3`) signals that the cell is mounting an integrated oxidative and apoptotic response to sustained xenobiotic load.

Thus, PBO's mechanistic contribution is best characterized as **metabolic synergism**: it does not additively toxify tissues on its own but removes the kinetic barriers that limit deltamethrin's effective dose at the neural target.

## 2.3 Three-Way Convergence with GSE153017 Cortical Neurotoxicity

Beyond the pairwise chemical overlap, the C-024 signature converges with an independent cortical neurotoxicity transcriptomic endpoint from GEO series **GSE153017**. Three genes appear in all three data layers — deltamethrin, PBO, and the GSE153017 cortical injury phenotype:

- **`SHH` (Sonic Hedgehog)** — a morphogen and patterning signal increasingly implicated in reactive neurodegeneration and neural repair responses; its dysregulation in cortical injury contexts suggests disruption of trophic homeostasis.
- **`AQP9` (Aquaporin 9)** — a water/glycerol channel expressed in neural and glial populations; altered aquaporin expression is a recognized signature of brain edema, metabolic shifts, and inflammatory remodeling in acute neurotoxicity.
- **`AURKB` (Aurora Kinase B)** — a mitotic kinase whose aberrant expression can signal proliferative stress, cell-cycle re-entry attempts in post-mitotic neurons, or glial reactive proliferation following injury.

This three-way convergence is mechanistically coherent: PBO-driven metabolic suppression prolongs deltamethrin exposure at the sodium channel, producing sustained depolarization and calcium load that, in a cortical context, propagates into morphogen signaling disruption (`SHH`), osmotic/glial homeostasis disturbance (`AQP9`), and proliferative/mitotic stress signaling (`AURKB`). The convergence therefore anchors the C-024 signature to a **phenotypically independent neurotoxicity endpoint**, supporting the interpretation that the metabolic synergism observed in the pairwise overlap has downstream relevance to cortical injury biology.

## 2.4 Synthesis and Analytical Note

The C-024 case illustrates a canonical toxicogenomics paradigm: a **low-gene-count metabolic modifier** (PBO, 470 genes) intersects a **high-gene-count neurotoxicant** (deltamethrin, 9,330 genes) in a constrained but mechanistically decisive shared space (290 genes), and that shared space, in turn, converges with an independently derived cortical neurotoxicity signature (3 genes: `SHH`, `AQP9`, `AURKB`). None of these counts are extrapolated; they are drawn directly from the authoritative project manifest. The mechanistic narrative — suicide-substrate CYP450 inhibition, ABC efflux blockade, prolonged sodium-channel perturbation, and cortical neurotoxicity convergence — is consistent with the functional annotation of the shared gene classes without over-claiming direct assay-level evidence for every intermediate metabolite.
