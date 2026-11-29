# Skill: Solar Pro 4 Scientific Report Writer for Chemical-Gene-Endpoint Mining

## Description
This skill guides Upstage Solar Pro 4 to author rigorous, concise, publication-grade academic reports synthesizing multi-database toxicogenomics data (PubChem, CTD, NCBI GEO, and INCB controlled substance registries).

## Core Directives
1. **Strict Data Fidelity**:
   - Every gene count, chemical identifier (CID, CAS, IDS code), and convergence metric must match the authoritative project manifest (`data_manifest.json` / `experiment/` tables).
   - Never hallucinate gene symbols, assay outcomes, or statistical values.

2. **Epistemological Honesty & Distinction**:
   - Clearly delineate between *empirically observed database interactions* (e.g., CTD curated chemical-gene interactions, GEO differential expression) and *computational mechanistic hypotheses*.
   - Acknowledge missing linkages or gaps (e.g., lack of direct CTD assay overlap for Prallethrin metabolic intermediates) rather than fabricating connectivity.

3. **Academic Tone & Structure**:
   - Professional scientific English.
   - Concise, dense information presentation prioritizing comparative markdown tables, mathematical formulation of overlap significance, and mechanism diagrams.
   - Maximize analytical clarity, minimize repetitive filler text.

## Section Templates

### Section 1: Introduction & Data Integration Framework
- Outline the multi-tiered integration methodology (Chemical-first via PubChem/CTD vs. Endpoint-first via GEO transcriptomics).
- Highlight the database join keys: NCBI Entrez GeneID, UniProt accession, and PubChem CID.

### Section 2: Case C-024 — Metabolic Synergism (Deltamethrin + Piperonyl Butoxide)
- Total genes: Deltamethrin (9,330) ∩ PBO (470) = 290 shared genes.
- Mechanism: PBO acts as a suicide substrate/inhibitor for Cytochrome P450s (CYP1A1, CYP1B1, CYP2B6, CYP3A4) and ABC efflux transporters (ABCB1, ABCC2), preventing deltamethrin clearance and prolonging neural sodium channel (SCN4A) gating.
- Endpoint Convergence: 3-way convergence with GSE153017 cortical neurotoxicity signature (`SHH`, `AQP9`, `AURKB`).

### Section 3: PPT Benchmark Case — Competitive Clearance (Prallethrin + Permethrin)
- Total genes: Permethrin (2,264) ∩ Prallethrin (15) = 13 shared genes.
- Mechanism: Co-exposure saturates hepatic CYP2C19 and CYP3A4 pathways, leading to non-linear toxicokinetics and competitive metabolic antagonism.

### Section 4: Dual Neural Excitation — Organophosphate + Pyrethroid (Chlorpyrifos + Deltamethrin)
- Total genes: Chlorpyrifos (6,655) ∩ Deltamethrin (9,330) = 3,644 shared genes.
- Mechanism: Chlorpyrifos irreversible phosphorylation of AChE paired with Deltamethrin-mediated continuous opening of voltage-gated sodium channels (`SCN10A`, `SCNN1A`) causes catastrophic excitotoxicity.
- Multi-Endpoint Convergence: 19 convergent genes with GSE153017 and 6 convergent genes with GSE251778.

### Section 5: INCB Controlled Substances & Detoxification/Reversal Antidotes
- **Fentanyl + Naloxone**: 17 shared targets. Naloxone functions as a pure competitive antagonist at the mu-opioid receptor (`OPRM1`, $K_i \approx 1-3\text{ nM}$), reversing fatal respiratory depression and halting downstream dysregulation of `BDNF`, `FOS`, and `MAPK1`.
- **Diazepam + Flumazenil**: 9 shared targets across the GABA-A receptor complex (`GABRA1`, `GABRA4`, `GABRA6`, `GABRB1-3`, `GABRG2`). Flumazenil competitively dislodges benzodiazepines from the allosteric binding pocket.
- **Morphine + Naloxone**: 53 shared targets (`OPRM1`, `OPRK1`, `ABCB1`, `AKT1`, `BAX`, `BCL2`).

### Section 6: Public Health, Psychiatric Link, & Pharmacogenomics Susceptibility
- Psychiatric co-morbidity: Convergence with GSE251778 major depressive disorder signature (`FANCF`, `GIMAP4`, `CSRNP1`, `LFNG`, `NFKBIZ`, `PYGO2`).
- Individual genetic variance: Polymorphisms in CYP2C19 (*2, *3 poor metabolizers) and CYP3A4 (*22) alter individual susceptibility thresholds to combined exposures.

### Section 7: Limitations & Concluding Remarks
- Public database curation biases, species-to-human translation caveats, and the necessity of targeted in vitro validation.

### Section 9: Week 9-2 & Week 10-1/10-2 Three-Database Trilogy (STRING v12.5 → KEGG Pathway Maps → Reactome Release 98)
- **Repository Data Lean Rule**: In strict compliance with submission criteria, never commit full multi-gigabyte database dumps to GitHub; only include lightweight, reproducible curated CSV/JSON tables in `data/` (`w9_2_string_official_evidence_rows.csv`, `w10_1_kegg_official_evidence_rows.csv`, `w10_1_kegg_chemical_coverage.csv`, `w10_2_reactome_official_evidence_rows.csv`, `w10_2_reactome_chemical_coverage.csv`). Do not use or mention frozen legacy databases such as STITCH.
- **Exact 3-Database Identifier Crosswalk (`Other DBs` Rule, W10-1 Slide 6)**:
  - Always join targets across STRING, KEGG, and Reactome using verified database identifiers rather than text gene names:
    - `CYP3A4`: `KEGG hsa:1576` $\leftrightarrow$ `STRING 9606.ENSP00000498939` $\leftrightarrow$ `Reactome UniProt P08684` (`R-HSA-52639`)
    - `POR`: `KEGG hsa:5447` $\leftrightarrow$ `STRING 9606.ENSP00000389194` $\leftrightarrow$ `Reactome UniProt P16435` (`R-HSA-59988`)
    - `GABRA1`: `KEGG hsa:2554` $\leftrightarrow$ `STRING 9606.ENSP00000377265` $\leftrightarrow$ `Reactome UniProt P14867` (`R-HSA-975262`)
    - `SNAP25`: `KEGG hsa:6616` $\leftrightarrow$ `STRING 9606.ENSP00000254976` $\leftrightarrow$ `Reactome UniProt P60880` (`R-HSA-5244501`)
    - `SCN1A`: `KEGG hsa:6323` $\leftrightarrow$ `STRING 9606.ENSP00000303540` $\leftrightarrow$ `Reactome UniProt P35498` (`R-HSA-443378`)
- **Database 1 — STRING v12.5 (`w9-2`, Protein Association Networks)**:
  - **Hepatic Baseline**: `CYP3A4–POR` (`combined_score = 0.979`, strongest channel `gene_fusion = 0.899`; `physical_score = 0.597`).
  - **Professor's Neurotoxicity Session (`taskId=bQYuNNG69LC9`)**: 10-protein SNARE exocytosis complex (`SNAP25`, `STX1A`, `STX1B`, `VAMP1`, `VAMP2`, `SYT1`, `SYT2`, `SV2A`, `SV2B`, `SV2C`; 21 edges, `avg_local_clustering = 0.859`, PPI enrichment $p < 1.0 \times 10^{-16}$) enriched in Reactome `HSA-168799: Neurotoxicity of clostridium toxins` ($p = 1.02 \times 10^{-17}$).
  - **AOP Neurotoxicity Complexes**: Voltage-gated $\text{Na}^+$ channel complex (`SCN1A–SCN2A` `0.999`, `SCN1A–ANK3` `0.846` physical `0.800`), GABA-A chloride channel pentamer (`GABRA1–GABRB2` `0.999` physical `0.986`, `GABRA1–GABRG2` `0.999` physical `0.999`), Cholinergic turnover (`ACHE–CHAT` `0.987`), and Developmental Morphogen receptors (`SHH–PTCH1` `0.999` physical `0.999`, `BDNF–NTRK2` `0.999` physical `0.952`).
- **Database 2 — KEGG Pathway Maps (`w10-1`, Process & Chemical Map Context)**:
  - **Hepatic vs. Synaptic Pathway Mapping**: `CYP3A4` (`hsa:1576`) is drawn on 10 human maps (`hsa00980` *Metabolism of xenobiotics by cytochrome P450* with `benzo[a]pyrene`, `naphthalene`, `NNK`; `hsa00982` *Drug metabolism*). Neurotoxicity targets map to `hsa04727` (*GABAergic synapse*: `GABRA1`/`GABRB2`/`GABRG2`), `hsa04725` (*Cholinergic synapse*: `ACHE`/`CHAT`), `hsa04721` (*Synaptic vesicle cycle*: `SNAP25`/`STX1A`/`VAMP2`), `hsa04728` (*Dopaminergic synapse*: `DRD2`/`SCN1A`), and `hsa04340` (*Hedgehog signaling*: `SHH`).
  - **Two Critical KEGG Coverage Gaps & `KEGG DRUG` Rescue**:
    1. *Cofactor Gap*: `POR` (`hsa:5447`) is classified under `09190 Not Included in Pathway` (`0` KEGG pathway maps) because static KEGG diagrams omit the electron-transfer reductase from CYP arrows.
    2. *Chemical vs. Drug Gap*: `Prallethrin` (`C18510`) and `PBO` (`C18880`) have `0` pathway maps in `KEGG COMPOUND` (a database coverage gap, NOT proof of no metabolism). However, `KEGG DRUG` (`D`-numbers) explicitly records target/metabolism links for registered agents: `PBO` (`D08378` $\rightarrow$ `Enzyme: CYP2C8`), `Permethrin` (`D00500` $\rightarrow$ `Target: GABR [hsa04727]`), `Haloperidol` (`D00136` $\rightarrow$ `Target: DRD2 [hsa04728]`, `Enzyme: CYP2D6, CYP3A4`), `Diazepam` (`D00293` $\rightarrow$ `Target: GABR [hsa04727]`, `Enzyme: CYP2C19, CYP3A4`), and `Fentanyl` (`D00320` $\rightarrow$ `Target: OPRM1`, `Enzyme: CYP3A4`).
- **Database 3 — Reactome Release 98 (`w10-2`, Curated Biochemical Reactions & Role Dissection)**:
  - **Unit of Record = Reaction (`Input → Catalyst [Member vs. CandidateSet] → Output`)**:
    - *Worked Example (`CONTEXT ONLY`)*: `R-HSA-211948` (*CYP3A4 can N-demethylate loperamide*, reviewed `5/5`, `PMID 15365656`). Catalyst `R-HSA-3229233` separates confirmed `Member` `CYP3A4` (`P08684`) from sequence-homology `Candidates` (`CYP3A5`, `CYP3A7`, `CYP3A43`). Loperamide is context only, not a project candidate.
    - *Cofactor Resolution*: `R-HSA-76494` (*POR reduces CYP450:Fe3+ to CYP450:Fe2+*, `PMID 12381719`) under `Cytochrome P450 (R-HSA-211897)` restores the missing KEGG cofactor `POR` (`P16435`) and explains the `STRING` `CYP3A4–POR` (`0.979`) partnership.
    - *Neurotoxicity & CNS Drug Reactions*: `R-HSA-5576895` (*SCNAs:SNCBs transport Na+ from extracellular region to cytosol* in `Phase 0 - rapid depolarisation R-HSA-5576892`, filling KEGG's $\text{Na}^+$ channel reaction gap), `R-HSA-975340` (*GABR heteropentamers:GABA transport Cl-*), `R-HSA-372519` (*AcCho is hydrolyzed to Cho and acetate by ACHE*) + `R-HSA-9634834` (*ACHEIs bind ACHE*), `R-HSA-194818`/`R-HSA-5228578` (clostridial neurotoxin cleavage of `SNAP25`/`VAMP2` in `R-HSA-168799`), `R-HSA-9654054` (*DRD2 antagonist drugs bind to DRD2* for Haloperidol), and `R-HSA-9714415` (*SLC6A4 binds TCAs and SSRIs* for Fluoxetine).
    - *Mandatory Inference Limits (`DO NOT CLAIM`)*: Never transfer `R-HSA-211948` (loperamide) or `hsa00980` (`B[a]P`) steps to `prallethrin`/`PBO`; never claim `CandidateSet` homology members (`CYP3A5`) are experimentally proven for the same substrate; never equate "no entry in KEGG/Reactome" with "not metabolized in vivo"; and never claim hepatic microsome reactions or pathway membership alone prove clinical neurotoxicity or mixture synergy.

### Section 8: Week 10 LINCS Integration, GeneMANIA Curation, AOP-Wiki MoA Search & CLUE.io API Protocol
- **Context-Aware Signature Selection**: When querying a drug (e.g., Haloperidol -> `Found 15 of LINCS chemical perturbagen signatures`), always inspect **Concentration (`10 µM`)**, **Cell Line (`HEPG2`, `NEU`, `NPC`, `SHSY5Y`)**, and **Tissue (`liver`, `brain`)** to select signatures matching the biological question (`LINCSCP_22231` for hepatic CYP/sterol collision; `NEU`/`NPC`/`SHSY5Y` for neural effects).
- **AOP-Wiki Mechanism & Target Search**: When chemical-name queries return `0` signatures (14 insecticides), query iLINCS `Find signatures with...` by **Mechanism (`integratedMoas`)**, **Target (`GeneTargets`)**, and **Consensus Knockdown (`LIB_6`)** (`sodium channel`, `SCN`, `GABA`, `GABRA`, `cholinesterase`, `ACHE`, `Cytochrome P450`, `POR`, `ABCB1`).
- **GeneMANIA Network Curation**: Do not use raw default GeneMANIA outputs (isolated echo chamber / 160-edge hairball); add ER bridge hubs (`POR`, `CYB5A`, `INSIG1`, `SREBF2`) and unmeasured targets (`CYP3A4`, `ABCB1`, `SHH`) and prune to high-confidence edges.
- **CLUE.io (`clue.io`) Remote L1000 API & `.env` Security**: Load the personal `clue.io` API key strictly from `.env` (`CLUE_API_KEY` via `os.getenv`) and keep `.env` in `.gitignore` so credentials are never exposed in GitHub commits.
