# Manuscript materials

Code and aggregate outputs behind the figures, tables and data-quality results
reported in the A4/LEARN OMOP manuscript. Nothing here contains participant-level
data; the A4/LEARN source files and the OMOP output must be obtained and built
separately (see the top-level README).

| Item | Where | Produced by |
|---|---|---|
| Figure 1 (framework), Figure 2 (longitudinal findings) | `figures/` | `make_figures.py` |
| Table 4 (analytic concordance) | `../analyses/results/table4_analytic_concordance.csv` | `../analyses/a4_omop_analyses.ipynb`, formatted by `make_table4.py` |
| Baseline concordance (52 statistics, Lin's CCC) | `../analyses/results/table1_concordance_*.csv` | `../analyses/a4_etl_validation.ipynb` |
| Data Quality Dashboard results | `dqd/` | `dqd/run_dqd.R` (DQD 2.9.1) |

## Reproducing

1. Build `OMOP_Output/` with the ETL (`python run_etl.py`).
2. `pip install -r analyses/requirements.txt`
3. Run `analyses/a4_omop_analyses.ipynb` and `analyses/a4_etl_validation.ipynb` from the
   `analyses/` folder; outputs are written to `analyses/results/`.
4. `python manuscript/make_figures.py` (reads `analyses/results/`, writes `manuscript/figures/`)
5. `python manuscript/make_table4.py analyses/results Table4.docx`

## Data Quality Dashboard

`dqd/run_dqd.R` reads the connection from environment variables (`PGHOST`,
`PGTARGET_DB`, `PGUSER`, `PGPASSWORD`, `DATABASECONNECTOR_JAR_FOLDER`, `DQD_OUT`).
`dqd/dqd_a4_learn_2026-11-26.json` is the full result (local file paths removed)
and can be opened with `DataQualityDashboard::viewDqDashboard()`;
`dqd/failed_checks_summary.csv` lists the 60 failed checks.
