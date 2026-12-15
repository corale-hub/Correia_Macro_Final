# Honors Macro Final Project

**Alexandra Correia** · ECON 2204 · Fall 2026

**The project:** an economic model built with Claude AI code, using the Dynamic AD/AS model + Okun's Law to answer the research question: *If new tariffs push up import prices, should the Fed raise rates to combat inflation, or look through the shock?*

## Folder contents

| File / folder | What it is |
|---|---|
| `Macro project proposal (1).docx` | Original written proposal (4 Dec 2026): question, model, prediction, simulation design |
| `MODEL.md` | Approved equations, variables, parameter values and scenario rules. Also the approved look-through rule, the total loss (equal weight on inflation and unemployment gaps, so λ = β² = 0.25), the FRED data initialization, and the tariff shock sizes from the Yale Budget Lab |
| `PARAMETERS.md` | Parameter table (value and source for every entry), initial conditions, horizon, units, and full data documentation (series, source, retrieval date, transformations). Also shared as a Claude Doc: https://claude.ai/artifact/XEacL8K29HaC5SvYamJDMb |
| `PREDICTION.md` | Theoretical prediction and falsification condition, dated 4 Dec 2026, written before any simulation |
| `simulation.py` | The single Python script with parameters, model equations, sanity checks, scenarios and the data-initialized runs |
| `AI_LOG.md` | Running log of dates, prompts, checks performed, and errors caught and fixed |
| `data/` | Original downloads, untouched and read-only. FRED CSVs: `PCEPI`, `NROU`, `UNRATE`, `FEDFUNDS`, `GDPC1`, `GDPPOT`. Yale Budget Lab "Tariff Retro" workbook (April 2026): `TBL-Data-Tariff-Retro-202604.xlsx`, the source for the tariff shock sizes |
| `output/` | Generated result tables and the response chart (see below). Rebuilt each time `simulation.py` runs |
| `README.md` | This file |
| `.gitignore` | Keeps `.venv/`, `.DS_Store` and `__pycache__/` (Python's cache folder, also present here) out of git |

### Output files

| File | Contents |
|---|---|
| `output/baseline_path.csv` | Teaching baseline: starts at steady state (π₀ = 2%, uⁿ = 4.4%), tariff shock υ = 1 in period 1 |
| `output/data_results.csv` | Same rule and shock, but π₀ and uⁿ set from 2024 FRED data (period 0 = 2024) |
| `output/data_results_noshock.csv` | Same 2024 starting point, no tariff |
| `output/data_tariff_effect.csv` | Tariff effect = data run minus no-shock run |
| `output/data_results_2025tariff.csv` | 2024 FRED start with Yale's central 2025 tariff shock, υ = 0.77 |
| `output/data_tariff_effect_2025tariff.csv` | Tariff effect of the υ = 0.77 run (minus the no-shock run) |
| `output/fred_comparison.csv` | The 2025 data run (υ = 0.77) next to actual FRED data for 2024–2026: PCE inflation, UNRATE, FEDFUNDS and the CBO output gap (GDPC1 vs GDPPOT). Each row gives the observation count, flags partial years and names any missing months. 2026 is partial, and October 2025 unemployment is blank in FRED |
| `output/shock_sensitivity.csv` | Summary table for all four scenarios at υ = 0.55, 0.77, 1.0 and 1.05 |
| `output/scenario_summary.csv` | **Main results:** summary table for all four rules (υ = 1, steady-state start) |
| `output/scenario_paths.csv` | Year-by-year paths for all four rules |
| `output/scenario_responses.png` | Chart: inflation, output gap, real rate and unemployment under each rule |
| `output/loss_weight_robustness.csv` | Total loss for each scenario at λ = 0.25 (main) and λ = 1 (robustness), split into inflation and output-gap parts, plus `lambda_tie_with_hawkish`: the λ at which each rule's total loss equals Hawkish's. Hawkish has the lowest loss for every λ below 3.75, where Baseline overtakes it |
| `output/checks.csv` | Result of every automated check (14, PASS/FAIL), every claim in `PREDICTION.md` (14, MATCHES/DIFFERS) and every falsification condition (3, TRUE/FALSE) from the latest run, with the measured value and the pass criterion where there is one. The period-1 values in sanity check 2 are for checking by calculator and are not recorded |

## How to run

Requires Python 3 with pandas, matplotlib and numpy (`python3 -m pip install pandas matplotlib numpy`). From this folder in Terminal:

```
python3 simulation.py
```

It prints the baseline path and summary table, the sanity checks (zero-shock stability, Period-1 values to check by calculator, directions after a small shock), the data-initialized and no-shock runs, the 2025 run with the Yale shock, its comparison with actual FRED data for 2024–2026, the shock-size sensitivity table, the loss-weight robustness table, and the four-scenario analysis (with a check of every claim in PREDICTION.md and the response chart), then saves the CSVs to `output/`, including `output/checks.csv`, a record of every check result. All parameters are in the configuration block at the top of `simulation.py`.

## Status (13 Dec 2026)

- **Done:**
  - Model specification and prediction recorded.
  - Baseline simulation runs, and all sanity checks pass.
  - FRED data initialization and the no-shock comparison run are working.
  - Total loss now weights inflation and unemployment gaps equally (λ = β² = 0.25); λ = 1 kept as a robustness check.
  - Four-scenario analysis and response chart done. All 14 claims in PREDICTION.md match, and no falsification condition is met.
  - Summary table reports the inflation half-life instead of a "back to target" year.
  - Tariff shock sizes sourced from the Yale Budget Lab; 2025 run (υ = 0.77) and shock-size sensitivity added. The loss ranking is the same at every shock size.
  - Parameter table written (`PARAMETERS.md`, also as a Claude Doc): every value with a source or reason, plus initial conditions, horizon, units and data documentation.
  - FRED comparison of the 2025 data run with actual 2024–2026 data added (14 Dec 2026), with observation counts for partial years.
- **Next:**
  - Write the policy note.
- **To confirm:** the course's citation format, the exact Yale Budget Lab web page for the workbook, and the Taylor (1993) citation against the class slides.
- **Open model items:** none. (The ±0.1 pp tolerance was replaced by the inflation half-life on 13 Dec 2026.)
