"""Build manuscript Table 4 (Word) from the notebook exports.
usage: make_table4.py <results_dir> <out.docx>"""
import sys, pandas as pd
from docx import Document
from docx.shared import Pt, Inches
from docx.enum.section import WD_ORIENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
res, out = sys.argv[1], sys.argv[2]
t = pd.read_csv(f'{res}/table4_analytic_concordance.csv')
c = pd.read_csv(f'{res}/table1_concordance_summary.csv').iloc[0]
M = '−'
def num(v, d): return f'{v:.{d}f}'.replace('-', M)
def est(r, d, pct=False):
    s = num(r.omop, d) + ('%' if pct else '')
    if pd.notna(r.omop_lo): s += f' ({num(r.omop_lo, d)} to {num(r.omop_hi, d)})'
    return s
def pub(r, d, pct=False):
    if pd.isna(r.published): return 'Not reported'
    s = num(r.published, 0 if pct else d) + ('%' if pct else '')
    if isinstance(r.published_ci, str) and r.published_ci: s += f' ({r.published_ci.replace("-", M)})'
    return s
def diff(r, d):
    if pd.isna(r.published): return '—'
    v = round(r.omop - r.published, d)
    return num(0, d) if v == 0 else ('+' if v > 0 else '') + num(v, d)
rows = [('Baseline characteristics', f'{int(c.n_statistics)} summary statistics, both arms',
         f"Lin's CCC {c.lins_ccc:.2f}", 'Reference', f'Largest, {c.max_abs_diff:.1f}', 'Sperling 2023ᵃ')]
fn = {'CDR-Global > 0 at week 240': 'ᵇ', 'PACC': 'ᶜ', 'Amyloid PET': 'ᵈ', 'Secondary endpoint': 'ᵉ'}
for r in t.itertuples():
    pct = '%' in r.measure
    d = 2 if ('AUROC' in r.measure or 'Spearman' in r.measure or r.analysis in ('PACC', 'Secondary endpoint')) else 1
    meas = r.measure.replace(', modeled %', '').replace(', Kaplan-Meier % by week 240', ', Kaplan–Meier').replace(', treatment difference', '')
    name = {'Secondary endpoint': 'Secondary endpoints, treatment difference', 'PACC': 'PACC, treatment difference',
            'CDR-Global progression': 'CDR-Global progression by week 240'}.get(r.analysis, r.analysis)
    meas = {'Treatment difference at week 240': 'Week 240'}.get(meas, meas)
    src = (r.source if isinstance(r.source, str) else '—') + fn.get(r.analysis, '')
    rows.append((name, meas, est(r, d, pct), pub(r, d, pct), diff(r, d), src))
doc = Document(); sec = doc.sections[0]; sec.orientation = WD_ORIENT.LANDSCAPE
sec.page_width, sec.page_height = sec.page_height, sec.page_width
for m in ('left_margin', 'right_margin', 'top_margin', 'bottom_margin'): setattr(sec, m, Inches(0.8))
st = doc.styles['Normal']; st.font.name = 'Times New Roman'; st.font.size = Pt(10)
st.element.rPr.rFonts.set(qn('w:eastAsia'), 'Times New Roman')
p = doc.add_paragraph(); p.add_run('Table 4. ').bold = True
p.add_run('Analytical concordance between OMOP-derived estimates and published A4/LEARN findings')
hdr = ['Analysis', 'Measure', 'OMOP estimate (95% CI)', 'Published estimate (95% CI)', 'Difference', 'Source']
tb = doc.add_table(rows=1, cols=6); tb.style = 'Table Grid'
for i, h in enumerate(hdr):
    cell = tb.rows[0].cells[i]; cell.text = ''; cell.paragraphs[0].add_run(h).bold = True
prev = None
for row in rows:
    cells = tb.add_row().cells
    for i, v in enumerate(row): cells[i].text = '' if (i == 0 and v == prev) else v
    prev = row[0]
for row in tb.rows:
    for w, cell in zip((2.1, 2.5, 1.8, 1.8, 0.9, 1.2), row.cells):
        cell.width = Inches(w)
        for para in cell.paragraphs:
            para.paragraph_format.space_after = Pt(0)
            for run in para.runs: run.font.size = Pt(9)
notes = ("OMOP estimates use all randomized participants (578 solanezumab, 591 placebo) unless noted; published estimates use the modified intention-to-treat population. "
 "Difference is the OMOP estimate minus the published estimate. Intervals for OMOP AUROCs are from 2,000 bootstrap resamples and for Spearman correlations from the Fisher transformation. "
 "ᵃ Comparison of percentages and means for 26 baseline characteristics in each arm; the largest absolute difference is in percentage points or native units. "
 "ᵇ Generalized estimating equation model of a non-zero CDR-Global score at each visit, fitted within each tertile. "
 "ᶜ Spline mixed model approximating the published constrained longitudinal analysis. "
 "ᵈ Observed mean change among participants with a follow-up scan at week 220 or later; published values are model estimates. "
 "ᵉ Unadjusted differences in change from baseline (solanezumab minus placebo) among participants assessed at the week-240 visit; published values are from adjusted longitudinal models. "
 "AUROC, area under the receiver operating characteristic curve; CCC, concordance correlation coefficient; CDR, Clinical Dementia Rating; CDR-SB, CDR Sum of Boxes; CFI, Cognitive Function Index; "
 "ADL, activities of daily living; CL, Centiloids; CSF, cerebrospinal fluid; PACC, Preclinical Alzheimer Cognitive Composite; PET, positron emission tomography.")
q = doc.add_paragraph(notes); q.runs[0].font.size = Pt(8.5)
doc.save(out)
for r in rows: print(' | '.join(r))
