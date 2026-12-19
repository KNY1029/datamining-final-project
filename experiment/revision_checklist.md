# Reader-comment revisions

The annotated Korean original and all 20 comment anchors were preserved outside the repository before regeneration. This checklist summarizes decisions without replacing the original annotations.

## Stage 1: wording, notation, translation and alignment

Completed:

- Remove the elementary explanation of antagonism from the summary.
- Explain CTD curation through the review of published studies, without relying on an unexplained transliteration.
- State the distinct-drug selection rule directly and remove the distracting sentence denying drug-class ranking.
- Connect stereoisomer scope to the cross-database identity check, and explain the meaning of the Schedule IV label briefly.
- Remove the nano/micromolar unit lesson; display micro as `µ` and receptor subunits as Greek letters while preserving raw database extracts.
- Describe identifier joins directly, without an implication that the analysis previously used name similarity.
- Keep the excluded draft AOP out of the main mechanistic explanation; its exclusion remains in the evidence audit and historical attempts.
- Translate the interaction and counter-evidence columns of the Korean pair table.
- Reapply vertical cell alignment and zero paragraph spacing in the Korean generator. Regeneration removes empty paragraphs in the annotated count cell; the annotated original remains archived.

## Stage 2: evidence and report structure

Pending:

- Explain zero-hit queries from verified scope and filters, distinguishing confirmed reasons from plausible explanations.
- Clarify what the evidence-edge table contributes beyond the database-linkage diagram, and explain the specific relationships.
- Check whether the three chosen mechanisms sufficiently answer the research question.
- Explain why drug-side PGx genes can provide individual-response context without being shared by both substances.
- Map the protein, tissue, PGx and trial analyses to the course guidance and retain their useful contribution.
- Evaluate moving the separate literature summary into ordinary references and removing duplicated material.
- Move execution commands and model settings out of the scientific discussion and into the skill/README, retaining only necessary data/code availability information in the report.

## Stage 3: diagrams

Pending:

- Research reproducible diagram tools and editorial layout examples, then redesign Figures 2 and 4 while retaining their information roles.
- Audit the displayed network against the archived evidence and distinguish a selected explanatory subgraph from all supported connections.

Changes are applied and verified one stage at a time. The pending stages are not claimed complete by the Stage 1 commit.
