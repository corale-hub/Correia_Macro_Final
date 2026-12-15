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
| υ | Tariff shock size (period 1) | 1 | 1 | 1 | 1 | pp | Normalization near the top of the Yale Budget Lab range (0.55–1.05); varied in sensitivity analysis (see Tariff shock size below) |
| T | # periods simulated | 30 | 30 | 30 | 30 | years | Within the assignment's 20–50 range, long enough to show change |
| β | Okun coefficient | 0.5 | 0.5 | 0.5 | 0.5 | — | Chapter 2 Supplements |

## Scenario rules

| # | Scenario | θπ | θY | υ₁ (tariff shock, pp) | What changes |
|---|---|---|---|---|---|
| 1 | Baseline | 0.5 | 0.5 | 1.0 | Baseline |
| 2 | Hawkish Fed | 1.0 | 0.1 | 1.0 | Fed is very responsive to heightened inflation, paying less attention to changes in output |
| 3 | Dovish Fed | 0.1 | 1.0 | 1.0 | Fed is concerned with changes in output, is more tolerant of inflation |
| 4 | Look-Through | 0.5 | 0.5 | 1.0 | Fed does not respond to supply shock |

*Note (13 Dec 2026): the shock column was labeled uₜ in the proposal, a transcription slip; uₜ is the unemployment rate. The values are the tariff shock υ in period 1.*

### Look-through rule (approved 9 December 2026)

In the shock period (period 1), the Fed raises iₜ one-for-one with inflation and does not respond to the inflation or output gaps:

iₜ = πₜ + ρ  (θπ = θY = 0 in period 1 only)

From period 2 on, the Fed follows the baseline Taylor rule (θπ = 0.5, θY = 0.5).

## Outputs

| Graph: response to tariff under each rule | x-axis: Time (30 years) | y-axis: Inflation, output gap, real interest rate, unemployment rate (all in %) — lines for each |

Saved as `output/scenario_responses.png` (time paths in `output/scenario_paths.csv`).

**Table: summary of results by scenario** (saved as `output/scenario_summary.csv`)
- Rows: scenario
- Columns: peak inflation, largest output gap, peak unemployment, inflation half-life, cumulative output loss over 30 years, cumulative excess inflation over 30 years, total loss

### Inflation half-life (approved 13 December 2026)

Replaces "years for inflation to return to steady-state". In this model inflation never exactly reaches π* again (the gap shrinks by a fixed share each year), so any "back to target" year depends on an arbitrary tolerance.

**Definition:** the first year t ≥ 1 in which the tariff's extra inflation is at most half the shock size: πₜ − π̂ₜ ≤ ½υ, where π̂ₜ is the no-shock path (π* for runs that start at steady state; the no-shock data run for the FRED-initialized runs).

- Counted from the shock year, so Look-Through's one-year delay shows up (10 years vs. Baseline's 9).
- Measured relative to υ, so it is the same at every shock size.
- If it falls after year T, it is extrapolated at the model's constant yearly decay rate (exact from period 2 on); checked against a 400-year run.

### Total loss (revised 13 December 2026; first approved 9 December 2026)

Total loss = Σₜ [ (πₜ − π*)² + (uₜ − uⁿ)² ], summed over periods 1–T

Equal weight on the two parts of the Fed's dual mandate: a 1 pp inflation miss is as costly as a 1 pp unemployment gap. By Okun's law, uₜ − uⁿ = −β(Yₜ − Ȳ)/Ȳ × 100, so in output-gap terms this is the same as

Total loss = Σₜ [ (πₜ − π*)² + λ · ((Yₜ − Ȳ)/Ȳ × 100)² ] with λ = β² = 0.25

| Symbol | Name | Value | Meaning / source |
|---|---|---|---|
| λ | Weight on output gap in loss | β² = 0.25 | Derived from Okun's law (β = 0.5, Chapter 2 Supplements) and equal weight on inflation and unemployment gaps. Form follows Yellen (2012), footnote 11 (see below) |

**Source:** Janet L. Yellen, "The Economic Outlook and Monetary Policy," speech at the Money Marketeers of New York University, New York, April 11, 2012 (https://www.federalreserve.gov/newsevents/speech/yellen20120411a.htm), footnote 11. Her loss function sums the squared deviation of unemployment from its normal rate and the squared deviation of PCE inflation from 2 percent, with no extra weight on either. Differences from this model: she discounts the unemployment term and adds a third term (the squared quarterly change in the federal funds rate) to damp rate movements; both are left out here. The speech ties this to the Fed's "balanced approach" to its dual mandate but does not define that phrase as equal weights. In footnote 15 she uses an Okun coefficient of 2.3 (output gap ≈ 2.3 × unemployment gap), i.e. β ≈ 0.43 and λ ≈ 0.19 in this model's terms; the ranking is the same at that value. This model uses the textbook convention for the Okun coefficient.

**Robustness:** λ = 1 (the value approved on 9 Dec 2026: a 1 pp inflation miss is as costly as a 1% output gap) is kept as a robustness check, saved to `output/loss_weight_robustness.csv`. The ranking of scenarios is the same at λ = 0.25 and λ = 1; Baseline and Hawkish tie only at λ ≈ 3.75 (saved in the same file as `lambda_tie_with_hawkish`, with the tie points for the other rules: Look-Through 4.73, Dovish 11.97).

*Change history: λ was 1 until 13 Dec 2026. It was changed after comparing λ values, because the Fed's mandate is stated in terms of unemployment, not the output gap, and β is already in the model. The ranking of scenarios did not change.*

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

## Tariff shock size (approved 13 December 2026)

υ is the tariff's one-time effect on the price level in period 1 (2025), in percentage points of PCE inflation.

**Source:** The Budget Lab at Yale, "Tariff Retro: Blog Figures & Data" (April 2026), Figure 1, "Decomposing the April 2 Price Estimate". The raw file is `data/TBL-Data-Tariff-Retro-202604.xlsx` (unedited). These are short-run price-level effects of the 2025 tariffs (effective tariff rate 14.77%, +12.37 pp over baseline):

| Yale case | Core-goods pass-through | Price-level effect (%) | Used as |
|---|---|---|---|
| Full pass-through (March 2026 model) | 100% | 1.379 | — (reference) |
| Upper | 76% | 1.048 | υ = 1.05 (sensitivity) |
| **Central** | **56%** | **0.772** | **υ = 0.77 (2025 data run, sensitivity)** |
| Lower | 40% | 0.552 | υ = 0.55 (sensitivity) |

Reference lines in Yale's notes: Cavallo et al. 1.0% (upper), Dvorkin et al. 0.5% (lower).

**How it is used:**
- **Main results:** υ = 1 (unchanged from the proposal and PREDICTION.md). This is near Yale's upper case, so it is a somewhat large shock.
- **2025 data run:** the 2024 FRED starting point with υ = 0.77 (Yale central). Saved to `output/data_results_2025tariff.csv`, with its tariff effect (minus the no-shock run) in `output/data_tariff_effect_2025tariff.csv`.
- **Sensitivity:** all four scenarios at υ = 0.55, 0.77, 1.0 and 1.05, from the teaching steady state. Summary table saved to `output/shock_sensitivity.csv`.

**Caveats:** a single shock in 2025 treats the tariff as a one-time, permanent rise in the price level. Later changes (the February 2026 Supreme Court ruling, Section 122 tariffs) and effects through demand or retaliation (ε) are not modeled.

