"""Build manuscript Figures 1 and 2.

Figure 1 is a schematic. Figure 2 is drawn from the aggregate CSVs that
analyses/a4_omop_analyses.ipynb writes to analyses/results/.

usage: python manuscript/make_figures.py [results_dir] [output_dir]
"""
import sys
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.patches import FancyBboxPatch

REPO = Path(__file__).resolve().parent.parent
RESULTS = Path(sys.argv[1]) if len(sys.argv) > 1 else REPO / 'analyses' / 'results'
OUT = Path(sys.argv[2]) if len(sys.argv) > 2 else REPO / 'manuscript' / 'figures'

INK, SUB, GRID, LINE = '#191919', '#666666', '#e6e6e6', '#b8b8b8'
BLUE, ORANGE, AQUA = '#257de0', '#f47230', '#00b894'
plt.rcParams.update({
    'font.family': 'Arial', 'font.size': 9, 'axes.edgecolor': LINE, 'axes.linewidth': 0.8,
    'xtick.color': SUB, 'ytick.color': SUB, 'axes.labelcolor': INK, 'text.color': INK,
    'pdf.fonttype': 42, 'svg.fonttype': 'none'})


def save(fig, name):
    for ext in ('png', 'pdf'):
        fig.savefig(OUT / f'{name}.{ext}', dpi=300, facecolor='white')
    plt.close(fig)


# ── Figure 1: framework schematic ────────────────────────────────────────────
def box_height(n_lines):
    return 0.066 + 0.031 * n_lines


def box(ax, x, top, width, title, lines, fill='#ffffff', edge=LINE):
    """Titled box whose top edge sits at `top`; height follows the number of lines."""
    height = box_height(len(lines))
    y = top - height
    ax.add_patch(FancyBboxPatch((x, y), width, height, boxstyle='round,pad=0,rounding_size=0.012',
                                fc=fill, ec=edge, lw=0.9))
    ax.text(x + 0.012, top - 0.022, title, fontsize=9, fontweight='bold', va='top', color=INK)
    for i, line in enumerate(lines):
        ax.text(x + 0.012, top - 0.058 - 0.031 * i, line, fontsize=7.6, va='top',
                color=INK if line.startswith('•') else SUB)


def figure1():
    fig = plt.figure(figsize=(10, 6.3))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis('off')
    cols, width, header_y = [0.025, 0.272, 0.519, 0.766], 0.209, 0.93
    tint = dict(fill='#f3f8fe', edge='#9cc4f2')

    for x, title in zip(cols, ['1  Source data', '2  ETL pipeline', '3  Standardized data', '4  Validation']):
        ax.text(x, header_y, title, fontsize=10.5, fontweight='bold', color=INK)
        ax.plot([x, x + width], [header_y - 0.022] * 2, color=BLUE, lw=2, solid_capstyle='butt')

    box(ax, cols[0], 0.87, width, 'A4 trial and LEARN study',
        ['6,945 participants', '50 source files:', '• 27 raw case report files',
         '• 6 derived analysis files', '• 17 external lab and', '   imaging result files'])
    box(ax, cols[0], 0.56, width, 'Imaging metadata',
        ['DICOM-derived acquisition', 'metadata (JSON sidecars)', 'for MRI, PET and retinal', 'series'])
    box(ax, cols[0], 0.32, width, 'Reference material',
        ['Data dictionaries', 'Methods documents', 'OHDSI Athena vocabularies'])

    box(ax, cols[1], 0.87, width, 'Concept mapping',
        ['• Standard OMOP concepts', '• CDISC item concepts', '• A4/LEARN custom concepts',
         'Reviewed by clinical experts'])
    box(ax, cols[1], 0.62, width, 'Temporal reconstruction',
        ['Synthetic consent date', 'per participant; event dates', 'from relative study days;',
         'intervals preserved'])
    box(ax, cols[1], 0.37, width, 'Record linkage',
        ['• Participant identifier', '• Visit code (exact match)', '• Imaging procedure → series',
         '   → derived feature', 'Units mapped to UCUM'])

    box(ax, cols[2], 0.87, width, 'OMOP CDM v5.4',
        ['PERSON', 'OBSERVATION_PERIOD', 'VISIT_OCCURRENCE', 'DRUG_EXPOSURE', 'MEASUREMENT',
         'OBSERVATION', 'CONDITION_OCCURRENCE', 'PROCEDURE_OCCURRENCE', 'DEATH'], **tint)
    box(ax, cols[2], 0.43, width, 'MI-CDM extension', ['IMAGE_OCCURRENCE', 'IMAGE_FEATURE'], **tint)
    box(ax, cols[2], 0.22, width, 'A4_LEARN vocabulary', ['Custom concept registry'])

    top = 0.87
    for title, lines in [
            ('Structural conformance', ['OHDSI Data Quality Dashboard']),
            ('Source-to-target completeness', ['Eligible source records', 'retained in the CDM']),
            ('Terminology coverage', ['Standard, CDISC and', 'custom concept shares']),
            ('Field-level fidelity', ['Values, dates and links', 'checked against source']),
            ('Analytical concordance', ['OMOP-derived results vs', 'published A4/LEARN findings'])]:
        box(ax, cols[3], top, width, title, lines)
        top -= box_height(len(lines)) + 0.027

    for left, right in zip(cols[:-1], cols[1:]):
        ax.annotate('', xy=(right - 0.008, 0.50), xytext=(left + width + 0.008, 0.50),
                    arrowprops=dict(arrowstyle='-|>', color='#8a8a8a', lw=1.1, shrinkA=0, shrinkB=0,
                                    mutation_scale=11))
    ax.text(0.025, 0.045,
            'CDM, Common Data Model; MI-CDM, Medical Imaging CDM; OHDSI, Observational Health Data '
            'Sciences and Informatics; UCUM, Unified Code for Units of Measure.', fontsize=7, color=SUB)
    save(fig, 'Figure1_framework')


# ── Figure 2: longitudinal findings ──────────────────────────────────────────
def style(ax):
    for side in ('top', 'right'):
        ax.spines[side].set_visible(False)
    ax.grid(axis='y', color=GRID, lw=0.8)
    ax.grid(axis='x', visible=False)
    ax.set_axisbelow(True)
    ax.tick_params(length=3, width=0.8)


def figure2():
    curves = pd.read_csv(RESULTS / 'analysis3_cdr_gee_curves.csv')
    observed = pd.read_csv(RESULTS / 'analysis3_cdr_observed.csv')
    pacc = pd.read_csv(RESULTS / 'analysis4_pacc_by_visit.csv')
    table4 = pd.read_csv(RESULTS / 'table4_analytic_concordance.csv')

    fig, (a, b) = plt.subplots(1, 2, figsize=(10, 4.4), gridspec_kw={
        'wspace': 0.28, 'left': 0.065, 'right': 0.985, 'top': 0.86, 'bottom': 0.13})

    # Panel A: modeled probability of CDR-Global > 0 by baseline amyloid tertile
    style(a)
    tertiles = {'Low': (BLUE, '<46.1 CL'), 'Intermediate': (ORANGE, '46.1 to <77.2 CL'),
                'High': (AQUA, '≥77.2 CL')}
    cdr_rows = table4[table4['analysis'] == 'CDR-Global > 0 at week 240']
    for tertile, (color, cl_range) in tertiles.items():
        row = cdr_rows[cdr_rows['measure'].str.startswith(tertile)].iloc[0]
        published = int(row['published'])
        pub_lo, pub_hi = (int(v) for v in row['published_ci'].split(' to '))
        curve = curves[curves['tertile'] == tertile]
        points = observed[observed['tertile'] == tertile]

        a.fill_between(curve['weeks'], curve['lo'], curve['hi'], color=color, alpha=0.10, lw=0)
        a.plot(curve['weeks'], curve['prob'], color=color, lw=2, solid_capstyle='round',
               label=f"{tertile} ({cl_range}; n={int(row['n'])})")
        a.plot(points['weeks'], points['pct'], marker='o', ms=5, mfc=color, mec='white', mew=1.1,
               ls='none', zorder=4)
        a.errorbar([240], [published], yerr=[[published - pub_lo], [pub_hi - published]], fmt='none',
                   ecolor=color, elinewidth=1.6, capsize=3.5, capthick=1.6, zorder=4)
        a.plot([240], [published], marker='D', ms=7, mfc='white', mec=color, mew=2, ls='none', zorder=5)
        a.annotate(f"{row['omop']:.1f}% vs {published}%", xy=(240, published), xytext=(262, published),
                   fontsize=8, color=INK, va='center')
    a.axvline(240, color=LINE, lw=0.8, zorder=1)
    a.text(240, 57.5, 'Week 240', ha='center', fontsize=8, color=SUB, bbox=dict(fc='white', ec='none', pad=1.5))
    a.text(262, 53, 'Week 240:\nOMOP vs\npublished', fontsize=7.5, color=SUB, va='center')
    a.plot([], [], marker='D', ms=7, mfc='white', mec=SUB, mew=1.8, ls='none', label='Published estimate (95% CI)')
    a.set_xlim(0, 310)
    a.set_ylim(0, 60)
    a.set_xticks(range(0, 241, 48))
    a.spines['bottom'].set_bounds(0, 252)
    a.set_xlabel('Weeks from randomization')
    a.set_ylabel('Participants with CDR-Global > 0 (%)')
    a.legend(loc='upper left', frameon=False, fontsize=7.6, title='Baseline amyloid tertile',
             title_fontsize=8, alignment='left', handlelength=1.6, labelspacing=0.35)
    a.set_title('A  CDR-Global above zero by baseline amyloid burden', loc='left', fontsize=10,
                fontweight='bold', pad=10)

    # Panel B: mean PACC change by scheduled visit through the week-240 visit (066)
    style(b)
    pacc = pacc[pacc['viscode'] <= 66].copy()
    pacc['ci'] = 1.96 * pacc['sd'] / np.sqrt(pacc['n'])
    for arm, color in [('Placebo', BLUE), ('Solanezumab', ORANGE)]:
        d = pacc[pacc['TX'] == arm].sort_values('weeks')
        b.fill_between(d['weeks'], d['mean'] - d['ci'], d['mean'] + d['ci'], color=color, alpha=0.10, lw=0)
        b.plot(d['weeks'], d['mean'], color=color, lw=2, marker='o', ms=5.5, mec='white', mew=1.2,
               label=f"{arm} (n={int(d['n'].iloc[0])})", solid_capstyle='round')
    diff = table4[table4['analysis'] == 'PACC'].iloc[0]
    b.axhline(0, color=LINE, lw=0.8)
    b.set_xlim(-6, 262)
    b.set_xticks(range(0, 241, 48))
    b.set_ylim(-2.4, 1.0)
    b.set_xlabel('Weeks from randomization')
    b.set_ylabel('PACC change from baseline')
    b.legend(loc='upper right', frameon=False, fontsize=8, handlelength=1.6)
    b.text(4, -1.62, 'Treatment difference at week 240\n(solanezumab minus placebo)', fontsize=8,
           color=SUB, va='top', linespacing=1.3)
    b.text(4, -1.93,
           (f"OMOP        {diff['omop']:.2f} (95% CI, {diff['omop_lo']:.2f} to {diff['omop_hi']:.2f})\n"
            'Published  −0.30 (95% CI, −0.82 to 0.22)').replace('-', '−'),
           fontsize=8.5, color=INK, va='top', linespacing=1.45)
    b.set_title('B  PACC change by treatment group', loc='left', fontsize=10, fontweight='bold', pad=10)
    save(fig, 'Figure2_longitudinal')


if __name__ == '__main__':
    OUT.mkdir(parents=True, exist_ok=True)
    figure1()
    figure2()
    print(f'Figures written to {OUT}')
