# Reader-level and evidence review

## Scope

Review the existing report and its revised wording for a second-year undergraduate who has taken the course. Retain the candidate pairs, source values, counter-evidence and scientific limits. Use the course instructions as the reporting standard, with a maximum of 20 pages including references and displays.

The review used the local `docx`, `scientific-writing`, `humanizer` and `scientific-visualization` guidance. It checks evidence fidelity, plain language, paragraph structure, explanatory captions and truthful display of missing values. It does not claim journal certification, independent expert review or a validated numerical reading-level score.

## Changes

- Define shared genes, pathways, nodes/edges, activity measures and units, expression signatures, AOP/MIE/KE/AO, PK/PD, induction/inhibition, phenoconversion, PGx levels, RNA/TPM and adjusted p-values at their first relevant use.
- Explain the consequence for each pair, including opposing pharmacological effects and uncertainty about metabolism, without converting overlap into measured synergy.
- Separate blood, precursor-cell and adult-brain evidence; keep assay target subtypes and binding sites distinct.
- Use subsection word guides in the skill to control explanatory depth. These exclude captions, table cells and references and do not impose a fixed overall page target.
- Retain structured comparisons in seven tables and six figures. Explain unfamiliar measures rather than repeat complete table contents in prose.
- Represent missing STRING physical scores as missing, without a zero marker or connecting segment. Display positive study counts as points on the logarithmic axis and zero counts as text only. Explain both conventions in captions.

## Verification

- Rebuild the analysis and the DOCX, then run `check_numbers.py` and `verify_evidence.py`.
- Export through Word and inspect the rendered PDF, including table continuations and figure captions. Record the measured page count in the completion message rather than assuming it from the word guides.
- Recheck all five literature PMIDs against the NCBI PubMed XML endpoint. The returned titles and journals correspond to the cited topics. This metadata check does not replace checking every scientific proposition against full source text.
- Regenerate the Korean report and skill mirrors outside the GitHub repository.

## Remaining final-generation requirement

This is a revision of the report generator and writing instructions. An independent Solar Pro 4 run with verified runtime settings is still required before describing the submission as the final model-generated reproduction.
