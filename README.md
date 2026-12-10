# Honors Macro Final Project

**Alexandra Correia** · ECON 2204 · Fall 2026

**The project:** an economic model built with Claude AI code, using the Dynamic AD/AS model + Okun's Law to answer the research question: *If new tariffs push up import prices, should the Fed raise rates to combat inflation, or look through the shock?*

## Folder contents

| File / folder | What it is |
|---|---|
| `Macro project proposal (1).docx` | Original written proposal (4 Dec 2026): question, model, prediction, simulation design |
| `MODEL.md` | Approved equations, variables, parameter values and scenario rules. Also the approved look-through rule, the total-loss weight (λ = 1), and the FRED data initialization |
| `PREDICTION.md` | Theoretical prediction and falsification condition, dated 4 Dec 2026, written before any simulation |
| `simulation.py` | The single Python script with parameters, model equations, sanity checks, scenarios and the data-initialized runs |
| `AI_LOG.md` | Running log of dates, prompts, checks performed, and errors caught and fixed |
| `data/` | Original FRED CSV downloads, untouched and read-only: `PCEPI`, `NROU`, `UNRATE`, `FEDFUNDS`, `GDPC1`, `GDPPOT` |
| `output/` | Generated result tables (see below); charts will go here too |
| `README.md` | This file |
| `README.pages` | Earlier version of this README |

### Output files

| File | Contents |
|---|---|
| `output/baseline_path.csv` | Teaching baseline: starts at steady state (π₀ = 2%, uⁿ = 4.4%), tariff shock υ = 1 in period 1 |
| `output/data_results.csv` | Same rule and shock, but π₀ and uⁿ set from 2024 FRED data (period 0 = 2024) |
| `output/data_results_noshock.csv` | Same 2024 starting point, no tariff |
| `output/data_tariff_effect.csv` | Tariff effect = data run minus no-shock run |

## How to run

Requires Python 3 with pandas, matplotlib and numpy (`python3 -m pip install pandas matplotlib numpy`). From this folder in Terminal:

```
python3 simulation.py
```

It prints the baseline path and summary table, the sanity checks (zero-shock stability, Period-1 values to check by calculator, directions after a small shock), and the data-initialized and no-shock runs, then saves the CSVs to `output/`. All parameters are in the configuration block at the top of `simulation.py`.

## Status (9 Dec 2026)

- **Done:**
  - Model specification and prediction recorded.
  - Baseline simulation runs, and all sanity checks pass.
  - FRED data initialization and the no-shock comparison run are working.
- **Next:**
  - Run and compare all four scenarios (Baseline, Hawkish, Dovish, Look-Through).
  - Make the charts.
  - Write the policy note.
- **Open items:**
  - Confirm the ±0.1 pp "back to target" tolerance.
  - Relabel the shock column in the MODEL.md scenario table (`uₜ` → υ).
  - Add a citation for the Okun coefficient β.
