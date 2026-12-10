# MODEL.md — Approved Model Specification

**Author:** Alexandra Correia · ECON 2204 (Honors Macro) Final Project
**Source:** Macro Final Project Proposal, 4 December 2026 (transcribed verbatim; economics unchanged)

## Policy question

If new tariffs push up import prices, should the Fed raise rates to combat inflation, or look through the shock?

## Model

Dynamic AD/AS (Mankiw Ch. 17) extended with Okun's Law (Mankiw Ch. 2).

### Table 1: Equations

| Equation name | Equation |
|---|---|
| Demand for goods and services | Yₜ = Ȳ − α(rₜ − ρ) + εₜ |
| Fisher equation | rₜ = iₜ − Eₜπₜ₊₁ |
| Phillips curve | πₜ = Eₜ₋₁πₜ + φ(Yₜ − Ȳ) + υₜ |
| Adaptive expectations | Eₜπₜ₊₁ = πₜ |
| Taylor rule | iₜ = πₜ + ρ + θπ(πₜ − π*) + θY(Yₜ − Ȳ) |
| Okun's law | uₜ = uⁿ − β(Yₜ − Ȳ)/Ȳ × 100 |

### Table 2: Variables & Parameters

| Endogenous variables | Exogenous variables | Parameters |
|---|---|---|
| Yₜ | Ȳₜ | α |
| rₜ | π*ₜ | ρ |
| iₜ | εₜ | φ |
| πₜ | υₜ | θπ |
| Eₜπₜ₊₁ | | θY |
| uₜ | | uⁿ |

### Mechanism

The model that I will be using is the Dynamic Aggregate Supply/Aggregate Demand (DAD/DAS) Model from Mankiw ch. 17. I will extend the model using Okun's Law from ch. 2 so that I can observe changes in the unemployment rate. The mechanism begins with the tariff, which increases import prices and enters as an adverse supply shock (υₜ > 0) in the Phillips curve. Increased import and input costs translate into a higher inflation rate πₜ. Then, the Fed reacts to higher inflation by raising the nominal interest rate iₜ above its steady-state level (π*ₜ + ρ) through the Taylor Rule, where the value of θπ tells us how much iₜ increases in response to inflation and θY tells us how much iₜ decreases due to reduced output. Then, iₜ enters into the Fisher equation, which gives us the real interest rate rₜ. Because the Taylor Rule raises iₜ by more than the increase in inflation, rₜ will increase above ρ. A higher real interest rate will reduce spending, so rₜ enters into the demand for goods/services equation and decreases output Yₜ below its natural level. Finally, Yₜ enters into Okun's law, which tells us that the unemployment rate uₜ will rise above the natural rate of unemployment if Yₜ falls below its natural level. All equations are solved simultaneously and feed into each other. For example, the output gap will feed back into the Phillips curve and partially offset the initial rise in inflation. Also, adaptive expectations (Eₜπₜ₊₁) carry the impact of the shock into the next period because Eₜπₜ₊₁ = πₜ. As time goes on, the output gap brings down overall inflation (and thus expected inflation for the next period). As inflation falls, the Fed will decrease iₜ (Taylor Rule), which brings rₜ back toward ρ and brings output and unemployment back toward their natural levels.

## Parameter values

| Symbol | Name | Baseline | Hawkish | Dovish | Look-through | Units | Source / reason |
|---|---|---|---|---|---|---|---|
| Ȳ | Potential output | 100 | 100 | 100 | 100 | Index | Mankiw Ch. 17 convention (normalization) |
| π* | Inflation target | 2 | 2 | 2 | 2 | % | Mankiw Ch. 17; Fed's actual 2% target |
| ρ | Natural real interest rate | 2 | 2 | 2 | 2 | % | Mankiw Ch. 17 baseline value |
| α | Sensitivity of demand to real rate | 1 | 1 | 1 | 1 | — | Mankiw Ch. 17 baseline value |
| φ | Phillips-curve slope | 0.25 | 0.25 | 0.25 | 0.25 | — | Mankiw Ch. 17 baseline value |
| θπ | Taylor-rule weight on inflation | 0.5 | 1 | 0.1 | 0.5 | — | Taylor Rule baseline; Hawkish/dovish: Mankiw Ch. 17 example |
| θY | Taylor-rule weight on output | 0.5 | 0.1 | 1 | 0.5 | — | As above |
| uⁿ | Natural rate of unemployment | 4.4 | 4.4 | 4.4 | 4.4 | % | FRED, NROU |
| υ | Tariff shock size (period 1) | 1 | 1 | 1 | 1 | pp | Assumed, varied in sensitivity analysis |
| T | # periods simulated | 30 | 30 | 30 | 30 | years | Within the assignment's 20–50 range, long enough to show change |
| β | Okun coefficient | 0.5 | 0.5 | 0.5 | 0.5 | — | ***NOTE: I couldn't find this in the slides, so I looked on investopedia. I'll find the real citation for my final draft |

## Scenario rules

| # | Scenario | θπ | θY | uₜ | What changes |
|---|---|---|---|---|---|
| 1 | Baseline | 0.5 | 0.5 | 1.0 | Baseline |
| 2 | Hawkish Fed | 1.0 | 0.1 | 1.0 | Fed is very responsive to heightened inflation, paying less attention to changes in output |
| 3 | Dovish Fed | 0.1 | 1.0 | 1.0 | Fed is concerned with changes in output, is more tolerant of inflation |
| 4 | Look-Through | 0.5 | 0.5 | 1.0 | Fed does not respond to supply shock |

### Look-through rule (approved 9 December 2026)

In the shock period (period 1), the Fed raises iₜ one-for-one with inflation and does not respond to the inflation or output gaps:

iₜ = πₜ + ρ  (θπ = θY = 0 in period 1 only)

From period 2 on, the Fed follows the baseline Taylor rule (θπ = 0.5, θY = 0.5).

## Outputs

| Name | x-axis | y-axis |
|---|---|---|
| Graph: response to tariff under each rule | Time (30 years) | Inflation, output gap, real interest rate, unemployment rate (all in %) — lines for each |

**Table: summary of results by scenario**
- Rows: scenario
- Columns: peak inflation, largest output gap, peak unemployment, years for inflation to return to steady-state, cumulative output loss over 30 years, cumulative excess inflation over 30 years, total loss

### Total loss (approved 9 December 2026)

Total loss = Σₜ [ (πₜ − π*)² + λ · ((Yₜ − Ȳ)/Ȳ × 100)² ], summed over periods 1–T

| Symbol | Name | Value | Meaning |
|---|---|---|---|
| λ | Weight on output gap in loss | 1 | A 1 pp inflation miss is as costly as a 1% output gap |

## Data initialization (approved 9 December 2026)

A second run of the baseline rule, saved separately to `output/data_results.csv`. The teaching baseline (π₀ = π* = 2, uⁿ = 4.4) is unchanged in `output/baseline_path.csv`.

- **Reference year:** period 0 = 2024, the last full year before the 2025 tariffs. The tariff shock υ = 1 hits in period 1 = 2025.
- **Set from data:**

| Model value | FRED ID | FRED units | Transformation | 2024 value |
|---|---|---|---|---|
| π₀ | PCEPI | Index 2017=100, monthly, SA | (annual avg 2024 / annual avg 2023 − 1) × 100 | 2.62% |
| uⁿ | NROU | Percent, quarterly (CBO) | Average of 2024 quarters | 4.42% |

- **Comparison only (not fed into the model):**

| Variable | FRED ID | Transformation |
|---|---|---|
| i | FEDFUNDS | 2024 annual average |
| u | UNRATE | 2024 annual average |
| Output gap | GDPC1, GDPPOT | (GDPC1 − GDPPOT)/GDPPOT × 100, 2024 average |

- **Period 0:** output, interest rates and unemployment are computed from [D], [TR], [F] and [OK] given π₀. All other parameters are as above.
- **Clean (no-shock) data run:** the same 2024 starting point with υ = 0 in every period, saved to `output/data_results_noshock.csv`. The tariff effect is the shocked data run minus the no-shock data run, saved to `output/data_tariff_effect.csv`.
