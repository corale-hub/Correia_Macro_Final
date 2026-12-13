# PARAMETERS.md — Parameters, Initial Conditions, Horizon, Units and Data

**Author:** Alexandra Correia · ECON 2204 (Honors Macro) Final Project
**Last updated:** 13 December 2026. Every value matches the configuration block of `simulation.py` and the approved specification in `MODEL.md`.

## 1. Units and timing

| Item | Unit / convention |
|---|---|
| Period | 1 year. Period 0 is the year before the shock; the tariff hits in period 1 |
| πₜ, π*, Eₜπₜ₊₁ | Percent per year |
| iₜ, rₜ, ρ | Percent per year |
| uₜ, uⁿ | Percent of the labor force |
| Yₜ, Ȳ | Index, Ȳ = 100 |
| Output gap | (Yₜ − Ȳ)/Ȳ × 100, percent of potential output. Because Ȳ = 100, a 1-unit fall in Y is a 1% gap |
| υₜ, εₜ | Percentage points (pp) added to inflation (υ) or to demand (ε) in the period they occur |
| Cumulative output loss | %-years: sum over periods 1–T of the negative output gap |
| Cumulative excess inflation | pp-years: sum over periods 1–T of πₜ − π* |
| Total loss | Sum over periods 1–T of squared pp (inflation) and squared pp (unemployment) |
| Inflation half-life | Years after the shock until the tariff's extra inflation is ≤ ½υ |

## 2. Parameters

Scenario-specific values are listed per scenario; all others are the same in every scenario.

| Symbol | Name | Baseline | Hawkish | Dovish | Look-Through | Units | Source / stated reason |
|---|---|---|---|---|---|---|---|
| Ȳ | Potential output | 100 | 100 | 100 | 100 | Index | Normalization (Mankiw Ch. 17 convention). Makes the output gap read directly in % |
| π* | Inflation target | 2 | 2 | 2 | 2 | % | Mankiw Ch. 17; the Federal Reserve's 2% longer-run PCE inflation goal |
| ρ | Natural real interest rate | 2 | 2 | 2 | 2 | % | Mankiw Ch. 17 baseline value. Also the equilibrium real rate assumed in Yellen (2012), footnote 14 |
| α | Sensitivity of demand to the real rate | 1 | 1 | 1 | 1 | — | Mankiw Ch. 17 baseline value |
| φ | Phillips-curve slope | 0.25 | 0.25 | 0.25 | 0.25 | — | Mankiw Ch. 17 baseline value |
| θπ | Taylor-rule weight on inflation | 0.5 | 1.0 | 0.1 | 0.5 (0 in period 1) | — | Baseline: Taylor (1993) rule, as in Mankiw Ch. 17. Hawkish/Dovish: Mankiw Ch. 17 example. Look-Through: approved rule, 9 Dec 2026 (MODEL.md) |
| θY | Taylor-rule weight on output | 0.5 | 0.1 | 1.0 | 0.5 (0 in period 1) | — | As for θπ |
| uⁿ | Natural rate of unemployment | 4.4 | 4.4 | 4.4 | 4.4 | % | CBO estimate, FRED series NROU: 2024 average = 4.42%, rounded (see Section 5) |
| β | Okun coefficient | 0.5 | 0.5 | 0.5 | 0.5 | — | Chapter 2 Supplements. For comparison, Yellen (2012), footnote 15, uses 2.3 (output gap ≈ 2.3 × unemployment gap, i.e. β ≈ 0.43) |
| υ₁ | Tariff supply shock (period 1 only) | 1 | 1 | 1 | 1 | pp | Normalization, near the top of the Yale Budget Lab range (0.55–1.05); results scale in proportion to υ (Section 5) |
| υₜ, t ≠ 1 | Supply shock in other periods | 0 | 0 | 0 | 0 | pp | One-time tariff: a single permanent rise in the price level |
| εₜ | Demand shock | 0 | 0 | 0 | 0 | pp | Not modeled: no demand shock in any period (retaliation and confidence effects left out) |
| λ | Weight on squared output gap in total loss | 0.25 | 0.25 | 0.25 | 0.25 | — | λ = β². Equal weight on inflation and unemployment gaps (the Fed's dual mandate), following the loss function in Yellen (2012), footnote 11. λ = 1 reported as a robustness check |
| T | Periods simulated after period 0 | 30 | 30 | 30 | 30 | years | Within the assignment's 20–50 range, long enough to show each rule's adjustment |

### Sensitivity values

| Symbol | Values used | Source / stated reason |
|---|---|---|
| υ₁ | 0.55, 0.77, 1.0, 1.05 | 0.55 / 0.77 / 1.05 are the Yale Budget Lab's lower / central / upper estimates (40% / 56% / 76% pass-through); 1.0 is the main value |
| υ₁ (2025 data run) | 0.77 | Yale central estimate |
| λ | 0.25, 1 | 0.25 main (λ = β²); 1 was the value approved on 9 Dec 2026 and is kept as a robustness check |

### Settings used only for checks (no effect on results)

| Setting | Value | Reason |
|---|---|---|
| Small shock for direction check | 0.1 pp | Small enough to test directions only |
| Long horizon for long-run totals | 2,000 years | Long enough that every rule's deviations are below 10⁻⁶ |
| Long horizon for half-life check | 400 years | Confirms half-lives past year 30 (Dovish: 56) |

## 3. Initial conditions (period 0)

Only π₀ carries into period 1 (through adaptive expectations, Eₜπₜ₊₁ = πₜ). The other period-0 values are computed from the demand equation, Taylor rule, Fisher equation and Okun's law given π₀, with no shock in period 0.

| Variable | Teaching runs (all four scenarios) | 2024 data runs (Baseline rule) | Units | Source / reason |
|---|---|---|---|---|
| π₀ | 2.00 | 2.62 | % | Teaching: starts at target (steady state). Data: PCEPI, 2024 annual-average inflation (Section 5) |
| E₀π₁ | 2.00 | 2.62 | % | Equals π₀ (adaptive expectations) |
| uⁿ | 4.4 | 4.42 | % | Teaching: rounded parameter. Data: NROU, 2024 average |
| Y₀ | 100.00 | 99.79 | Index | Computed from the model given π₀ |
| Output gap₀ | 0.00 | −0.21 | % of Ȳ | Computed |
| i₀ | 4.00 | 4.83 | % | Computed (Taylor rule) |
| r₀ | 2.00 | 2.21 | % | Computed (Fisher equation) |
| u₀ | 4.40 | 4.52 | % | Computed (Okun's law) |

The teaching start is the model's steady state: with no shock, every variable stays at these values (checked automatically).

## 4. Horizon

| Run | Periods | Calendar years |
|---|---|---|
| Teaching runs (main results, sensitivity) | 0 to 30 | Not tied to dates: year 0 is the steady state, the shock hits in year 1 |
| Data runs (FRED-initialized) | 0 to 30 | Period 0 = 2024; period 1 = 2025 (tariff year); period 30 = 2054 |
| Long-run totals | 0 to 2,000 | Check only |

## 5. Data

All raw files are stored unedited and read-only in `data/`. Transformations are done in `simulation.py` (`data_inputs()`), never in the files.

### 5a. FRED series

Retrieved from FRED, Federal Reserve Bank of St. Louis (https://fred.stlouisfed.org), on **9 December 2026**, as CSV downloads saved as `data/<SERIES_ID>.csv`.

| Series ID | Title | Original source | Units | Frequency, adjustment | Last observation in file | Transformation | Value used | Role |
|---|---|---|---|---|---|---|---|---|
| PCEPI | Personal Consumption Expenditures: Chain-type Price Index | U.S. Bureau of Economic Analysis | Index 2017 = 100 | Monthly, seasonally adjusted | Oct 2026 | (average of the 12 months of 2024 ÷ average of the 12 months of 2023 − 1) × 100 = (123.6620 ÷ 120.5052 − 1) × 100 | π₀ = 2.6196% | Model input (data runs) |
| NROU | Noncyclical Rate of Unemployment | U.S. Congressional Budget Office | Percent | Quarterly, not seasonally adjusted | Q4 2036 (CBO projection) | Average of the 4 quarters of 2024 | uⁿ = 4.4199% (4.4 in teaching runs) | Model input |
| UNRATE | Unemployment Rate | U.S. Bureau of Labor Statistics | Percent | Monthly, seasonally adjusted | Nov 2026 | Average of the 12 months of 2024 | 4.025% | Comparison only |
| FEDFUNDS | Federal Funds Effective Rate | Board of Governors of the Federal Reserve System | Percent | Monthly, not seasonally adjusted | Nov 2026 | Average of the 12 months of 2024 | 5.143% | Comparison only |
| GDPC1 | Real Gross Domestic Product | U.S. Bureau of Economic Analysis | Billions of chained 2017 dollars | Quarterly, seasonally adjusted annual rate | Q3 2026 | Output gap = (GDPC1 − GDPPOT) ÷ GDPPOT × 100 each quarter, then average of the 4 quarters of 2024 | Gap = +1.488% | Comparison only |
| GDPPOT | Real Potential Gross Domestic Product | U.S. Congressional Budget Office | Billions of chained 2017 dollars | Quarterly, not seasonally adjusted | Q4 2036 (CBO projection) | Used in the output gap above | — | Comparison only |

Rules applied to every series: FRED's missing-value marker "." is dropped, and a year is used only if all of its months (12) or quarters (4) are present (checked by an assertion in the code). The reference year is 2024, the last full year before the 2025 tariffs.

### 5b. Tariff shock size

| Item | Detail |
|---|---|
| Source | The Budget Lab at Yale, "Tariff Retro: Blog Figures & Data," April 2026 |
| File | `data/TBL-Data-Tariff-Retro-202604.xlsx` |
| Retrieved | 13 December 2026, from The Budget Lab at Yale website (budgetlab.yale.edu) |
| Table used | Figure 1, "Decomposing the April 2 Price Estimate," column "SR Price Effect (%)" |
| Units | Percent change in the overall price level, short run |
| Underlying tariff measure | Effective tariff rate 14.77%, an increase of 12.37 pp over the pre-2025 baseline |
| Transformation | Rounded to two decimals: 0.5516 → 0.55 (40% pass-through), 0.77224 → 0.77 (56%), 1.04804 → 1.05 (76%). Entered as υ₁, the one-time addition to inflation in period 1 (2025). Full pass-through (1.379%) is shown for reference, not used |
| Reference points (from the file's notes) | Cavallo et al. 1.0% (upper); Dvorkin et al. 0.5% (lower) |

### 5c. Other sources cited

| Source | Used for |
|---|---|
| Mankiw, *Macroeconomics*, Ch. 17 (Dynamic AD/AS model) | Equations; Ȳ, π*, ρ, α, φ, θπ, θY |
| Chapter 2 Supplements (Okun's law) | β = 0.5 |
| Taylor, J. B. (1993), "Discretion versus Policy Rules in Practice" | Baseline Taylor-rule weights (0.5, 0.5) |
| Yellen, J. L., "The Economic Outlook and Monetary Policy," speech at the Money Marketeers of New York University, April 11, 2012, https://www.federalreserve.gov/newsevents/speech/yellen20120411a.htm | Loss-function form (footnote 11); comparison Okun coefficient (footnote 15); ρ = 2 (footnote 14) |
