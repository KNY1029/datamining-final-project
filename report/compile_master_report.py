import os
import re
import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn, nsdecls
from docx.oxml import parse_xml

BASE_DIR = r"C:\Users\nahap\Desktop\2026\2-2\AI\데이터마이닝"
DRAFT_DIR = os.path.join(BASE_DIR, "report", "drafts")
EXP_DIR = os.path.join(BASE_DIR, "experiment")
REPORT_DIR = os.path.join(BASE_DIR, "report")

# Read drafts
sec_order = [
    "section1_intro_framework_solar.md",
    "section2_deltamethrin_pbo_solar.md",
    "section3_ppt_benchmark_solar.md",
    "section4_op_pyr_dual_action_solar.md",
    "section5_incb_detox_reversals_solar.md",
    "section8_w10_lincs_insecticide_drug_solar.md",
    "section9_w9_w10_string_kegg_reactome_trilogy_solar.md",
    "section6_psychiatric_pharmacogenomics_solar.md",
    "section7_limitations_conclusion_solar.md"
]

header_meta = """# Multi-Tiered Database Mining for Xenobiotic Interaction Toxicology and Reversal Pharmacology
## Integration of PubChem, CTD, NCBI GEO Transcriptomics, and INCB Controlled Substance Registries

**Authors:** Advanced Data Mining & Toxicogenomics Research Group  
**Target Submission:** Final Examination Research Project Report (Week 8-2 Database Integration Framework)  
**Date:** November 2026  

---

### Executive Abstract
Risk assessment of xenobiotic exposures has historically relied on single-substance toxicity assays, overlooking toxicokinetic and toxicodynamic interactions that occur during co-exposure. Concurrently, identifying specific antidotes for severe acute poisonings—such as synthetic opioid toxicity or benzodiazepine overdose—demands systematic convergence mapping across receptor complexes and downstream intracellular stress cascades. Here, we implement the **Week 8-2 Database Integration Framework**, constructing a bidirectional data pipeline that merges chemical-first databases (PubChem PUG REST/PUG View, Comparative Toxicogenomics Database [CTD]) with endpoint-first transcriptomic profiles (NCBI GEO series GSE153017 for cortical neurotoxicity and GSE251778 for major depressive disorder). We systematically evaluate four interactive pesticide co-exposure pairs and three INCB-registered controlled substance-antidote reversal axes. Our findings reveal: (1) **Metabolic Synergism** in Deltamethrin + Piperonyl Butoxide (PBO; Case C-024, 290 shared genes) driven by PBO-mediated suicide inhibition of CYP450 enzymes (`CYP1A1`, `CYP1B1`, `CYP3A4`) and ABC efflux transporters, converging on cortical neurotoxicity via `SHH`, `AQP9`, and `AURKB`; (2) **Competitive Clearance Saturation** in the benchmark pair Permethrin + Prallethrin (13 shared genes) via CYP2C19/CYP3A4; (3) **Dual Excitotoxic Overactivation** in Chlorpyrifos + Deltamethrin (3,644 shared genes), where irreversible Acetylcholinesterase (AChE) inhibition paired with prolonged Voltage-Gated Sodium Channel gating triggers downstream apoptotic cascades (`CASP1`, `CASP3`, `CASP8`, `MAPK14`) and converges with psychiatric neuroinflammatory signatures (6 genes in GSE251778); and (4) **Reversal Antagonism** in INCB controlled substance models (Fentanyl + Naloxone, 17 shared targets; Diazepam + Flumazenil, 9 shared targets; Morphine + Naloxone, 53 shared targets) that competitively displace lethal agonists from `OPRM1` and `GABRA1-6` complexes, reversing fatal respiratory arrest and normalizing `BDNF`/`MAPK1` stress cascades. We further account for individual pharmacogenomic susceptibility driven by loss-of-function polymorphisms in `CYP2C19` (*2, *3) and `CYP3A4` (*22). This multi-tiered framework demonstrates that public database integration can reproducibly generate mechanistic hypotheses and prioritize high-risk co-exposures and therapeutic interventions without fabricated claims.

---
"""

full_markdown_parts = [header_meta]

for s in sec_order:
    p = os.path.join(DRAFT_DIR, s)
    with open(p, "r", encoding="utf-8") as f:
        content = f.read().strip()
        # Clean potential opencode agent preamble if present
        content = re.sub(r"^> build · solar-pro4\s*", "", content)
        full_markdown_parts.append(content)
        full_markdown_parts.append("\n\n---\n\n")

full_md_text = "\n".join(full_markdown_parts)

# Write master markdown report
md_path = os.path.join(REPORT_DIR, "final_data_mining_report.md")
with open(md_path, "w", encoding="utf-8") as f:
    f.write(full_md_text)
print(f"Master markdown report written to {md_path} ({len(full_md_text)} chars)")

# Now compile to Word DOCX
doc = docx.Document()

# Page Setup
for section in doc.sections:
    section.top_margin = Inches(1.0)
    section.bottom_margin = Inches(1.0)
    section.left_margin = Inches(1.0)
    section.right_margin = Inches(1.0)

# Styles
normal_style = doc.styles['Normal']
normal_style.font.name = 'Calibri'
normal_style.font.size = Pt(10.5)
normal_style.font.color.rgb = RGBColor(0x33, 0x33, 0x33)

title_p = doc.add_paragraph()
title_run = title_p.add_run("Multi-Tiered Database Mining for Xenobiotic Interaction Toxicology and Reversal Pharmacology")
title_run.font.name = 'Calibri'
title_run.font.size = Pt(20)
title_run.font.bold = True
title_run.font.color.rgb = RGBColor(0x1B, 0x36, 0x5D) # Navy
title_p.paragraph_format.space_after = Pt(4)

sub_p = doc.add_paragraph()
sub_run = sub_p.add_run("Integration of PubChem, CTD, NCBI GEO Transcriptomics, and INCB Controlled Substance Registries")
sub_run.font.name = 'Calibri'
sub_run.font.size = Pt(13)
sub_run.font.italic = True
sub_run.font.color.rgb = RGBColor(0x4A, 0x55, 0x68)
sub_p.paragraph_format.space_after = Pt(12)

# Metadata box
meta_table = doc.add_table(rows=1, cols=1)
meta_table.alignment = WD_TABLE_ALIGNMENT.CENTER
meta_cell = meta_table.cell(0, 0)
meta_cell.paragraphs[0].add_run("Course: Data Mining Final Exam Project (Week 8-2 Database Integration Framework)\n"
                                "Author: Multi-Agent Toxicogenomics Bioinformatician\n"
                                "Deliverables: data/, experiment/, skill/, report/\n"
                                "Chemical Targets: Deltamethrin, PBO, Permethrin, Prallethrin, Chlorpyrifos, Malathion\n"
                                "INCB Track: Fentanyl + Naloxone, Diazepam + Flumazenil, Morphine + Naloxone").font.size = Pt(9.5)
shd = parse_xml(r'<w:shd {} w:fill="F0F4F8"/>'.format(nsdecls('w')))
meta_cell._tc.get_or_add_tcPr().append(shd)
doc.add_paragraph().paragraph_format.space_after = Pt(12)

def add_heading_with_color(doc, text, level):
    h = doc.add_heading(text, level=level)
    h.paragraph_format.keep_with_next = True
    for r in h.runs:
        r.font.name = 'Calibri'
        if level == 1:
            r.font.size = Pt(15)
            r.font.bold = True
            r.font.color.rgb = RGBColor(0x1B, 0x36, 0x5D)
        elif level == 2:
            r.font.size = Pt(12.5)
            r.font.bold = True
            r.font.color.rgb = RGBColor(0x2B, 0x6C, 0xB0)
        elif level == 3:
            r.font.size = Pt(11)
            r.font.bold = True
            r.font.color.rgb = RGBColor(0x2D, 0x37, 0x48)
    return h

# Insert Executive Abstract
add_heading_with_color(doc, "Executive Abstract", 1)
p_abs = doc.add_paragraph()
r_abs = p_abs.add_run(
    "Risk assessment of xenobiotic exposures has historically relied on single-substance toxicity assays, overlooking toxicokinetic and toxicodynamic interactions that occur during co-exposure. Concurrently, identifying specific antidotes for severe acute poisonings—such as synthetic opioid toxicity or benzodiazepine overdose—demands systematic convergence mapping across receptor complexes and downstream intracellular stress cascades. Here, we implement the Week 8-2 Database Integration Framework, constructing a bidirectional data pipeline that merges chemical-first databases (PubChem PUG REST/PUG View, Comparative Toxicogenomics Database [CTD]) with endpoint-first transcriptomic profiles (NCBI GEO series GSE153017 for cortical neurotoxicity and GSE251778 for major depressive disorder). We systematically evaluate four interactive pesticide co-exposure pairs and three INCB-registered controlled substance-antidote reversal axes. Our findings reveal: (1) Metabolic Synergism in Deltamethrin + Piperonyl Butoxide (PBO; Case C-024, 290 shared genes) driven by PBO-mediated suicide inhibition of CYP450 enzymes (CYP1A1, CYP1B1, CYP3A4) and ABC efflux transporters, converging on cortical neurotoxicity via SHH, AQP9, and AURKB; (2) Competitive Clearance Saturation in the benchmark pair Permethrin + Prallethrin (13 shared genes) via CYP2C19/CYP3A4; (3) Dual Excitotoxic Overactivation in Chlorpyrifos + Deltamethrin (3,644 shared genes), where irreversible Acetylcholinesterase (AChE) inhibition paired with prolonged Voltage-Gated Sodium Channel gating triggers downstream apoptotic cascades (CASP1, CASP3, CASP8, MAPK14) and converges with psychiatric neuroinflammatory signatures (6 genes in GSE251778); and (4) Reversal Antagonism in INCB controlled substance models (Fentanyl + Naloxone, 17 shared targets; Diazepam + Flumazenil, 9 shared targets; Morphine + Naloxone, 53 shared targets) that competitively displace lethal agonists from OPRM1 and GABRA1-6 complexes, reversing fatal respiratory arrest and normalizing BDNF/MAPK1 stress cascades. We further account for individual pharmacogenomic susceptibility driven by loss-of-function polymorphisms in CYP2C19 (*2, *3) and CYP3A4 (*22). This multi-tiered framework demonstrates that public database integration can reproducibly generate mechanistic hypotheses and prioritize high-risk co-exposures and therapeutic interventions without fabricated claims."
)
r_abs.font.size = Pt(10)
p_abs.paragraph_format.space_after = Pt(14)

# Native OMML Equation Helper
def add_omml_equation(doc, math_xml):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(6)
    p._p.append(parse_xml(math_xml))

# Add mathematical framework equations in OMML format
add_heading_with_color(doc, "Mathematical Formulation of Toxicological Convergence", 2)
p_math_intro = doc.add_paragraph("To rigorously quantify chemical-chemical target intersection and transcriptomic endpoint convergence, we employ formal statistical overlap formulations:")

# Equation 1: Overlap Coefficient & Jaccard Similarity in OMML
omml_eq1 = r"""
<m:oMathPara xmlns:m="http://schemas.openxmlformats.org/officeDocument/2006/math">
  <m:oMath>
    <m:r><m:t>Jaccard(A, B) = </m:t></m:r>
    <m:f>
      <m:num><m:r><m:t>|A ∩ B|</m:t></m:r></m:num>
      <m:den><m:r><m:t>|A ∪ B|</m:t></m:r></m:den>
    </m:f>
    <m:r><m:t>,     Overlap_Coefficient(A, B) = </m:t></m:r>
    <m:f>
      <m:num><m:r><m:t>|A ∩ B|</m:t></m:r></m:num>
      <m:den><m:r><m:t>min(|A|, |B|)</m:t></m:r></m:den>
    </m:f>
  </m:oMath>
</m:oMathPara>
"""
add_omml_equation(doc, omml_eq1)

# Equation 2: Hypergeometric Probability for Convergence in OMML
omml_eq2 = r"""
<m:oMathPara xmlns:m="http://schemas.openxmlformats.org/officeDocument/2006/math">
  <m:oMath>
    <m:r><m:t>P(X ≥ k) = </m:t></m:r>
    <m:nary>
      <m:naryPr><m:chr m:val="∑"/></m:naryPr>
      <m:sub><m:r><m:t>i=k</m:t></m:r></m:sub>
      <m:sup><m:r><m:t>min(m, n)</m:t></m:r></m:sup>
      <m:e>
        <m:f>
          <m:num><m:r><m:t>C(m, i) · C(N - m, n - i)</m:t></m:r></m:num>
          <m:den><m:r><m:t>C(N, n)</m:t></m:r></m:den>
        </m:f>
      </m:e>
    </m:nary>
  </m:oMath>
</m:oMathPara>
"""
add_omml_equation(doc, omml_eq2)

# Insert Figures
fig4_path = os.path.join(EXP_DIR, "fig4_four_pairs_convergence_heatmap.png")
if os.path.exists(fig4_path):
    doc.add_paragraph().paragraph_format.space_after = Pt(8)
    p_img = doc.add_paragraph()
    p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
    doc.add_picture(fig4_path, width=Inches(6.2))
    p_caption = doc.add_paragraph("Figure 1. Multi-database convergence landscape across 4 pesticide interaction pairs and 3 INCB controlled substance detoxification pairs.")
    p_caption.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_caption.runs[0].font.size = Pt(9)
    p_caption.runs[0].font.italic = True
    doc.add_paragraph().paragraph_format.space_after = Pt(14)

fig5_path = os.path.join(EXP_DIR, "fig5_w10_lincs_insecticide_drug_integration.png")
if os.path.exists(fig5_path):
    doc.add_paragraph().paragraph_format.space_after = Pt(8)
    p_img2 = doc.add_paragraph()
    p_img2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    doc.add_picture(fig5_path, width=Inches(6.2))
    p_caption2 = doc.add_paragraph("Figure 2. Week 10 iLINCS library coverage check (insecticide/narcotic coverage gaps vs. psychiatric drug L1000 signatures) and [Insecticide + Drug] cross-domain gene convergence.")
    p_caption2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_caption2.runs[0].font.size = Pt(9)
    p_caption2.runs[0].font.italic = True
    doc.add_paragraph().paragraph_format.space_after = Pt(14)

fig6_path = os.path.join(EXP_DIR, "fig6_ilincs_genemania_network.png")
if os.path.exists(fig6_path):
    doc.add_paragraph().paragraph_format.space_after = Pt(8)
    p_img3 = doc.add_paragraph()
    p_img3.alignment = WD_ALIGN_PARAGRAPH.CENTER
    doc.add_picture(fig6_path, width=Inches(6.2))
    p_caption3 = doc.add_paragraph("Figure 3. iLINCS / GeneMANIA functional association network (Before vs. After Curation) bridging LINCSCP_22231 sterol genes (HMGCR, CYP51A1) to POR/CYP3A4/ABCB1 and GEO neurotoxicity (SHH, BDNF).")
    p_caption3.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_caption3.runs[0].font.size = Pt(9)
    p_caption3.runs[0].font.italic = True
    doc.add_paragraph().paragraph_format.space_after = Pt(14)

fig7_path = os.path.join(EXP_DIR, "fig7_ilincs_aop_moa_target_bridge.png")
if os.path.exists(fig7_path):
    doc.add_paragraph().paragraph_format.space_after = Pt(8)
    p_img4 = doc.add_paragraph()
    p_img4.alignment = WD_ALIGN_PARAGRAPH.CENTER
    doc.add_picture(fig7_path, width=Inches(6.2))
    p_caption4 = doc.add_paragraph("Figure 4. AOP-Wiki to iLINCS bridge: overcoming the chemical-name gap via 'Find signatures with...' pharmacological mechanism (MoA), target gene, and consensus gene knockdown queries across HepG2 and human neural cells (NEU, NPC, SHSY5Y).")
    p_caption4.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_caption4.runs[0].font.size = Pt(9)
    p_caption4.runs[0].font.italic = True
    doc.add_paragraph().paragraph_format.space_after = Pt(14)

fig8_path = os.path.join(EXP_DIR, "fig8_string_neurotoxicity_networks.png")
if os.path.exists(fig8_path):
    doc.add_paragraph().paragraph_format.space_after = Pt(8)
    p_img5 = doc.add_paragraph()
    p_img5.alignment = WD_ALIGN_PARAGRAPH.CENTER
    doc.add_picture(fig8_path, width=Inches(6.2))
    p_caption5 = doc.add_paragraph("Figure 5. Week 9-2 STRING v12.5 protein association network analysis: hepatic CYP3A4-POR electron transfer vs. Professor's 10-protein SNARE neurotoxicity cluster (HSA-168799) and AOP synaptic ion-channel complexes (Functional vs. Physical subnetworks).")
    p_caption5.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_caption5.runs[0].font.size = Pt(9)
    p_caption5.runs[0].font.italic = True
    doc.add_paragraph().paragraph_format.space_after = Pt(14)

fig9_path = os.path.join(EXP_DIR, "fig9_kegg_pathway_maps_coverage.png")
if os.path.exists(fig9_path):
    doc.add_paragraph().paragraph_format.space_after = Pt(8)
    p_img6 = doc.add_paragraph()
    p_img6.alignment = WD_ALIGN_PARAGRAPH.CENTER
    doc.add_picture(fig9_path, width=Inches(6.2))
    p_caption6 = doc.add_paragraph("Figure 6. Week 10-1 KEGG Pathway Maps analysis across 20 project target genes and 16 chemicals: 3-DB identifier crosswalk, hepatic (hsa00980/00982) vs. synaptic (hsa04727/04725/04721) map matrix, and KEGG DRUG (D-number) rescue of KEGG COMPOUND coverage gaps.")
    p_caption6.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_caption6.runs[0].font.size = Pt(9)
    p_caption6.runs[0].font.italic = True
    doc.add_paragraph().paragraph_format.space_after = Pt(14)

fig10_path = os.path.join(EXP_DIR, "fig10_reactome_curated_reactions_and_3db_synthesis.png")
if os.path.exists(fig10_path):
    doc.add_paragraph().paragraph_format.space_after = Pt(8)
    p_img7 = doc.add_paragraph()
    p_img7.alignment = WD_ALIGN_PARAGRAPH.CENTER
    doc.add_picture(fig10_path, width=Inches(6.2))
    p_caption7 = doc.add_paragraph("Figure 7. Week 10-2 Reactome Release 98 curated reactions and STRING -> KEGG -> Reactome 3-database synthesis: dissecting Input -> Catalyst (Member vs. CandidateSet) -> Output roles and resolving the POR (R-HSA-76494) and SCN1A/2A/9A (R-HSA-5576895) reaction gaps.")
    p_caption7.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_caption7.runs[0].font.size = Pt(9)
    p_caption7.runs[0].font.italic = True
    doc.add_paragraph().paragraph_format.space_after = Pt(14)

# Parse through the drafts and add sections
for s in sec_order:
    p = os.path.join(DRAFT_DIR, s)
    with open(p, "r", encoding="utf-8") as f:
        text = f.read().strip()
    
    # Simple line-by-line markdown parser for Word
    lines = text.split("\n")
    in_table = False
    table_rows = []
    
    for line in lines:
        line_s = line.strip()
        if not line_s:
            if in_table and table_rows:
                # render table
                t = doc.add_table(rows=len(table_rows), cols=len(table_rows[0]))
                t.alignment = WD_TABLE_ALIGNMENT.CENTER
                for r_idx, row_data in enumerate(table_rows):
                    for c_idx, cell_text in enumerate(row_data):
                        cell = t.cell(r_idx, c_idx)
                        cell.text = cell_text
                        for pr in cell.paragraphs:
                            pr.runs[0].font.size = Pt(8.5)
                            if r_idx == 0:
                                pr.runs[0].font.bold = True
                                shd = parse_xml(r'<w:shd {} w:fill="E2E8F0"/>'.format(nsdecls('w')))
                                cell._tc.get_or_add_tcPr().append(shd)
                doc.add_paragraph().paragraph_format.space_after = Pt(6)
                in_table = False
                table_rows = []
            continue
            
        if line_s.startswith("|") and line_s.endswith("|"):
            # Table line
            if re.match(r"^\|[\s\-:|]+\|$", line_s):
                continue # delimiter row
            cols = [c.strip() for c in line_s.split("|")[1:-1]]
            if cols:
                in_table = True
                table_rows.append(cols)
            continue
        elif in_table:
            # End of table
            t = doc.add_table(rows=len(table_rows), cols=len(table_rows[0]))
            t.alignment = WD_TABLE_ALIGNMENT.CENTER
            for r_idx, row_data in enumerate(table_rows):
                for c_idx, cell_text in enumerate(row_data):
                    cell = t.cell(r_idx, c_idx)
                    cell.text = cell_text
                    for pr in cell.paragraphs:
                        pr.runs[0].font.size = Pt(8.5)
                        if r_idx == 0:
                            pr.runs[0].font.bold = True
                            shd = parse_xml(r'<w:shd {} w:fill="E2E8F0"/>'.format(nsdecls('w')))
                            cell._tc.get_or_add_tcPr().append(shd)
            doc.add_paragraph().paragraph_format.space_after = Pt(6)
            in_table = False
            table_rows = []

        if line_s.startswith("# "):
            add_heading_with_color(doc, line_s[2:].strip(), 1)
        elif line_s.startswith("## "):
            add_heading_with_color(doc, line_s[3:].strip(), 2)
        elif line_s.startswith("### "):
            add_heading_with_color(doc, line_s[4:].strip(), 3)
        elif line_s.startswith("- ") or line_s.startswith("* "):
            p_bullet = doc.add_paragraph(style='List Bullet')
            p_bullet.paragraph_format.space_after = Pt(3)
            # handle bold runs inside bullet
            raw = line_s[2:].strip()
            parts = re.split(r"(\*\*.*?\*\*)", raw)
            for part in parts:
                if part.startswith("**") and part.endswith("**"):
                    r = p_bullet.add_run(part[2:-2])
                    r.font.bold = True
                else:
                    p_bullet.add_run(part)
        elif re.match(r"^\d+\.\s", line_s):
            p_num = doc.add_paragraph(style='List Number')
            p_num.paragraph_format.space_after = Pt(3)
            raw = re.sub(r"^\d+\.\s*", "", line_s)
            parts = re.split(r"(\*\*.*?\*\*)", raw)
            for part in parts:
                if part.startswith("**") and part.endswith("**"):
                    r = p_num.add_run(part[2:-2])
                    r.font.bold = True
                else:
                    p_num.add_run(part)
        else:
            p_norm = doc.add_paragraph()
            p_norm.paragraph_format.space_after = Pt(5)
            p_norm.paragraph_format.line_spacing = 1.15
            parts = re.split(r"(\*\*.*?\*\*)", line_s)
            for part in parts:
                if part.startswith("**") and part.endswith("**"):
                    r = p_norm.add_run(part[2:-2])
                    r.font.bold = True
                else:
                    p_norm.add_run(part)

docx_path = os.path.join(REPORT_DIR, "final_data_mining_report.docx")
doc.save(docx_path)
print(f"Master Word document successfully compiled to: {docx_path}")
