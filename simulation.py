"""
simulation.py — Dynamic AD/AS model with Okun's Law (Mankiw Ch. 17 + Ch. 2)
ECON 2204 Final Project, Alexandra Correia

Question: If tariffs push up import prices, should the Fed raise rates or
look through the shock?

This script implements ONLY the six equations in MODEL.md:

  [D]  Demand:                Y_t   = Ybar - alpha*(r_t - rho) + eps_t
  [F]  Fisher equation:       r_t   = i_t - E_t[pi_{t+1}]
  [PC] Phillips curve:        pi_t  = E_{t-1}[pi_t] + phi*(Y_t - Ybar) + v_t
  [AE] Adaptive expectations: E_t[pi_{t+1}] = pi_t
  [TR] Taylor rule:           i_t   = pi_t + rho + theta_pi*(pi_t - pi*) + theta_Y*(Y_t - Ybar)
  [OK] Okun's law:            u_t   = u_n - beta*(Y_t - Ybar)/Ybar*100

How to run (from this folder, in Terminal):
    python3 simulation.py

Outputs:
    output/baseline_path.csv  -> teaching baseline (pi_0 = pi* = 2, u_n = 4.4)
    output/data_results.csv   -> same baseline rule, but pi_0 and u_n set from FRED data
    output/data_results_noshock.csv, output/data_tariff_effect.csv -> no-shock run, tariff effect
    output/data_results_2025tariff.csv, output/data_tariff_effect_2025tariff.csv
                              -> 2024 FRED start with the Yale central 2025 shock (v = 0.77)
    output/fred_comparison.csv -> 2025 data run vs. actual FRED data, 2024-2026,
                              with observation counts (2026 is a partial year)
    output/shock_sensitivity.csv -> all four scenarios at v = 0.55, 0.77, 1.0, 1.05
    output/loss_weight_robustness.csv -> total loss at lambda = 0.25 (main) and 1,
                              and the lambda at which each rule ties with Hawkish
    output/scenario_paths.csv, output/scenario_summary.csv -> all four rules, v = 1
    output/scenario_responses.png -> response chart (inflation, output gap, r, u)
    output/checks.csv         -> result of every automated check, prediction claim
                              and falsification condition in this run
"""

import pandas as pd

# =============================================================================
# CONFIGURATION BLOCK: every number the model uses is set here, and only here.
# Values come from the parameter table in MODEL.md.
# =============================================================================

# --- Parameters that are the same in every scenario ---
Y_BAR    = 100.0   # Ybar : potential output (index)
PI_STAR  = 2.0     # pi*  : inflation target (%)
RHO      = 2.0     # rho  : natural real interest rate (%)
ALPHA    = 1.0     # alpha: sensitivity of demand to the real rate
PHI      = 0.25    # phi  : Phillips-curve slope
U_N      = 4.4     # u_n  : natural rate of unemployment (%), FRED NROU
BETA     = 0.5     # beta : Okun coefficient (Chapter 2 Supplements)
T        = 30      # number of periods (years) simulated after period 0

# --- Shocks ---
SHOCK_PERIOD   = 1     # the tariff hits in period 1 only
DEMAND_SHOCK   = 0.0   # eps_t: no demand shock in any period

# --- Initial conditions for the teaching baseline (period 0 = before the shock) ---
# Only pi_0 carries into period 1 (through [AE]). Period-0 output, interest
# rates and unemployment are then computed from [D], [TR], [F] and [OK].
PI_0 = PI_STAR     # inflation in period 0 (%): starts exactly at target

# --- FRED data initialization (data-initialized run only) ---
# Raw CSVs live in data/ exactly as downloaded from FRED (never edited).
# To download one by hand: fred.stlouisfed.org -> search the series ID ->
# "Download" -> CSV -> save it into data/ as <SERIES_ID>.csv
DATA_REFERENCE_YEAR = 2024   # period 0 = 2024, the last full year before the 2025 tariffs
FRED_SERIES = {
    # role in model                ID          FRED units                       transformation
    "pi_0 (inflation)":          "PCEPI",    # index 2017=100, monthly, SA    -> % change in annual average vs prior year
    "u_n (natural unemployment)": "NROU",    # percent, quarterly (CBO)        -> average of the 4 quarters
    "u (actual, comparison)":     "UNRATE",  # percent, monthly, SA            -> annual average
    "i (actual, comparison)":     "FEDFUNDS",# percent, monthly                -> annual average
    "Y (real GDP, comparison)":   "GDPC1",   # bil. chained 2017 $, quarterly  -> gap = (GDPC1-GDPPOT)/GDPPOT*100, avg
    "Ybar (potential, comparison)": "GDPPOT",# bil. chained 2017 $, quarterly (CBO)
}
COMPARISON_YEARS = [2024, 2025, 2026]   # 2025 data run vs. actual FRED data (2026 is a partial year)

# --- Scenario inputs (from MODEL.md "Scenario rules") ---
# look_through=True means: in the shock period the Fed raises i one-for-one
# with inflation (i = pi + rho, i.e. theta_pi = theta_Y = 0 for that period only),
# then follows the normal Taylor rule. (MODEL.md, look-through rule, approved 9 Dec 2026)
SCENARIOS = {
    "Baseline":     {"theta_pi": 0.5, "theta_Y": 0.5, "tariff_shock": 1.0, "look_through": False},
    "Hawkish Fed":  {"theta_pi": 1.0, "theta_Y": 0.1, "tariff_shock": 1.0, "look_through": False},
    "Dovish Fed":   {"theta_pi": 0.1, "theta_Y": 1.0, "tariff_shock": 1.0, "look_through": False},
    "Look-Through": {"theta_pi": 0.5, "theta_Y": 0.5, "tariff_shock": 1.0, "look_through": True},
}

# --- Tariff shock sizes from data (MODEL.md "Tariff shock size", approved 13 Dec 2026) ---
# Short-run price-level effect of the 2025 tariffs, The Budget Lab at Yale,
# "Tariff Retro" (April 2026), Figure 1: data/TBL-Data-Tariff-Retro-202604.xlsx
YALE_SHOCK_LOWER   = 0.55   # 40% core-goods pass-through (0.5516)
YALE_SHOCK_CENTRAL = 0.77   # 56% core-goods pass-through (0.77224)
YALE_SHOCK_UPPER   = 1.05   # 76% core-goods pass-through (1.04804)
SENSITIVITY_SHOCKS = [YALE_SHOCK_LOWER, YALE_SHOCK_CENTRAL, 1.0, YALE_SHOCK_UPPER]

# --- Summary-table settings ---
# Total loss = sum[(pi - pi*)^2 + (u - u_n)^2]: equal weight on inflation and
# unemployment misses (MODEL.md, approved 13 Dec 2026). By Okun's law,
# (u - u_n) = -beta*gap%, so in output-gap terms lambda = beta^2 = 0.25.
OUTPUT_WEIGHT    = BETA**2   # lambda (was 1.0 until 13 Dec 2026; kept as a robustness check)
LAMBDA_ROBUSTNESS = [BETA**2, 1.0]   # loss weights compared in the robustness table

# --- Sanity-check settings ---
SMALL_SHOCK = 0.1        # size of the "small shock" used in sanity check 3 (pp)


# =============================================================================
# THE MODEL
# =============================================================================

def solve_one_period(pi_prev, theta_pi, theta_Y, v, eps, u_n=U_N):
    """
    Solve all six equations at once for a single period.

    Step A: substitute the Taylor rule [TR] and adaptive expectations [AE]
            into the Fisher equation [F]. Because E_t[pi_{t+1}] = pi_t,
                r_t = i_t - pi_t = rho + theta_pi*(pi_t - pi*) + theta_Y*(Y_t - Ybar)
    Step B: put that r_t into demand [D] and the Phillips curve [PC]
            (with E_{t-1}[pi_t] = pi_{t-1} from [AE]). That leaves two
            equations in two unknowns (pi_t and Y_t), which solve to:
                pi_t = [(1 + a*thY)*(pi_prev + v) + phi*(eps + a*thPi*pi*)]
                       / (1 + a*thY + a*phi*thPi)
    Step C: get every other variable from its own equation.
    """
    a = ALPHA

    # Step B: inflation, from [D] + [PC] + [TR] + [F] + [AE] combined
    pi = ((1 + a * theta_Y) * (pi_prev + v) + PHI * (eps + a * theta_pi * PI_STAR)) \
         / (1 + a * theta_Y + a * PHI * theta_pi)

    # Step C: output gap from [D] with [TR] and [F] substituted in:
    #   (Y - Ybar)(1 + a*thY) = eps - a*thPi*(pi - pi*)
    gap = (eps - a * theta_pi * (pi - PI_STAR)) / (1 + a * theta_Y)
    Y = Y_BAR + gap

    expected_pi_next = pi                                              # [AE]
    i = pi + RHO + theta_pi * (pi - PI_STAR) + theta_Y * (Y - Y_BAR)   # [TR]
    r = i - expected_pi_next                                           # [F]
    u = u_n - BETA * (Y - Y_BAR) / Y_BAR * 100                         # [OK]

    # Check that the solution satisfies every original equation (within rounding).
    residuals = {
        "[D]":  Y - (Y_BAR - ALPHA * (r - RHO) + eps),
        "[PC]": pi - (pi_prev + PHI * (Y - Y_BAR) + v),
    }
    for name, res in residuals.items():
        assert abs(res) < 1e-9, f"Equation {name} not satisfied (residual {res})"

    return {"pi": pi, "E_pi_next": expected_pi_next, "Y": Y,
            "gap_pct": (Y - Y_BAR) / Y_BAR * 100, "i": i, "r": r, "u": u}


def period_zero(pi_0, theta_pi, theta_Y, u_n):
    """Period-0 values implied by starting inflation pi_0 (no shock in period 0).
    With pi_0 = pi* this is exactly the steady state."""
    gap = (DEMAND_SHOCK - ALPHA * theta_pi * (pi_0 - PI_STAR)) / (1 + ALPHA * theta_Y)  # [D]+[TR]+[F]
    Y = Y_BAR + gap
    i = pi_0 + RHO + theta_pi * (pi_0 - PI_STAR) + theta_Y * (Y - Y_BAR)                # [TR]
    r = i - pi_0                                                                        # [F] with [AE]
    u = u_n - BETA * (Y - Y_BAR) / Y_BAR * 100                                          # [OK]
    return {"period": 0, "pi": pi_0, "E_pi_next": pi_0, "Y": Y,
            "gap_pct": (Y - Y_BAR) / Y_BAR * 100, "i": i, "r": r, "u": u, "v": 0.0}


def simulate(theta_pi, theta_Y, tariff_shock, periods=T, look_through=False,
             pi_0=PI_0, u_n=U_N):
    """Run the model from period 0 through `periods`."""
    rows = [period_zero(pi_0, theta_pi, theta_Y, u_n)]

    for t in range(1, periods + 1):
        v = tariff_shock if t == SHOCK_PERIOD else 0.0   # supply shock v_t
        pi_prev = rows[-1]["pi"]                          # E_{t-1}[pi_t] = pi_{t-1}  [AE]
        if look_through and t == SHOCK_PERIOD:
            # Look-through: i_t = pi_t + rho in the shock period  [TR with thetas = 0]
            row = solve_one_period(pi_prev, 0.0, 0.0, v, DEMAND_SHOCK, u_n)
        else:
            row = solve_one_period(pi_prev, theta_pi, theta_Y, v, DEMAND_SHOCK, u_n)
        rows.append({"period": t, **row, "v": v})

    return pd.DataFrame(rows).set_index("period")


def inflation_half_life(after, no_shock_pi=None):
    """Half-life (MODEL.md, approved 13 Dec 2026): the first year t >= 1 in which
    the tariff's extra inflation is at most half the shock size v.
    The tariff's extra inflation is pi_t minus the no-shock path (pi* when the run
    starts at steady state). If that year is after the last simulated period, it is
    extrapolated at the constant yearly decay rate the model has from period 2 on."""
    import math
    shock = after["v"].sum()
    if shock == 0:
        return "n/a (no shock)"
    base = PI_STAR if no_shock_pi is None else no_shock_pi.loc[after.index]
    extra = after["pi"] - base
    half = 0.5 * shock
    hit = extra[extra <= half + 1e-12]
    if not hit.empty:
        return int(hit.index.min())
    last, prev = extra.iloc[-1], extra.iloc[-2]
    keep = last / prev                                   # share of the gap kept each year
    return int(after.index[-1] + math.ceil(math.log(half / last) / math.log(keep) - 1e-12))


def summarize(path, no_shock_pi=None):
    """Summary statistics listed in MODEL.md (periods 1..T).
    no_shock_pi: inflation path of the matching no-shock run, for runs that do not
    start at steady state (used only for the half-life)."""
    after = path.loc[1:]
    excess_pi = after["pi"] - PI_STAR

    return {
        "Peak inflation (%)":                  after["pi"].max(),
        "Largest output gap (% of Ybar)":      after["gap_pct"].min(),
        "Peak unemployment (%)":               after["u"].max(),
        "Inflation half-life (years)":         inflation_half_life(after, no_shock_pi),
        f"Cumulative output loss, {T} yrs (%-yrs)": -after["gap_pct"].sum(),
        f"Cumulative excess inflation, {T} yrs (pp-yrs)": excess_pi.sum(),
        "Total loss":                          (excess_pi**2 + OUTPUT_WEIGHT * after["gap_pct"]**2).sum(),
    }


# =============================================================================
# FRED DATA
# =============================================================================

def load_fred(series_id):
    """Read one FRED CSV from data/ (works for the website download format)."""
    df = pd.read_csv(f"data/{series_id}.csv")
    df.columns = ["date", "value"]                    # FRED: observation_date (or DATE), <ID>
    df["date"] = pd.to_datetime(df["date"])
    df["value"] = pd.to_numeric(df["value"], errors="coerce")   # FRED marks missing as "."
    return df.dropna().set_index("date")["value"]


def annual_mean(series, year):
    """Average of all observations in a calendar year (must be a full year)."""
    obs = series[series.index.year == year]
    return obs.mean(), len(obs)


def data_inputs(year=DATA_REFERENCE_YEAR):
    """Turn raw FRED series into model inputs (pi_0, u_n) and comparison values."""
    pce = load_fred("PCEPI")
    pce_now, n_now = annual_mean(pce, year)
    pce_before, n_before = annual_mean(pce, year - 1)
    nrou, n_nrou = annual_mean(load_fred("NROU"), year)
    unrate, n_u = annual_mean(load_fred("UNRATE"), year)
    ffr, n_i = annual_mean(load_fred("FEDFUNDS"), year)
    gdp, pot = load_fred("GDPC1"), load_fred("GDPPOT")
    gap_series = ((gdp - pot) / pot * 100).dropna()
    gap, n_gap = annual_mean(gap_series, year)

    # A year only counts if every month/quarter is present.
    counts = {"PCEPI": (n_now, 12), "PCEPI prior yr": (n_before, 12), "NROU": (n_nrou, 4),
              "UNRATE": (n_u, 12), "FEDFUNDS": (n_i, 12), "Output gap": (n_gap, 4)}
    for name, (have, need) in counts.items():
        assert have == need, f"{name}: only {have} of {need} observations in {year}"

    return {
        "pi_0": (pce_now / pce_before - 1) * 100,   # annual-average PCE inflation (%)
        "u_n": nrou,                                # CBO natural rate (%)
        "pce_avg": pce_now, "pce_avg_prior": pce_before,
        "actual_u": unrate, "actual_i": ffr, "actual_gap": gap,
    }


def fred_comparison(model_path, years):
    """Model path vs. actual FRED data, one row per year and variable.

    Uses the same transformations as data_inputs(), but allows partial years
    (the latest year is usually incomplete) and reports how many observations
    each annual value is built from. For a partial year, PCE inflation compares
    the average of the available months with the average of the SAME months a
    year earlier, so it is not distorted by seasonal timing.
    """
    pce = load_fred("PCEPI")
    gdp, pot = load_fred("GDPC1"), load_fred("GDPPOT")
    actual_series = {
        # variable                       FRED series            series                       per yr  model col
        "Unemployment (%)":            ("UNRATE",           load_fred("UNRATE"),            12, "u"),
        "Fed funds rate (%)":          ("FEDFUNDS",         load_fred("FEDFUNDS"),          12, "i"),
        "Output gap (% of potential)": ("GDPC1 vs GDPPOT", ((gdp - pot) / pot * 100).dropna(), 4, "gap_pct"),
    }

    def window(obs):
        return f"{obs.index.min():%Y-%m} to {obs.index.max():%Y-%m}" if len(obs) else "none"

    def missing(obs, year, n_exp):
        """Periods of the year with no value (blank in FRED, or not yet released)."""
        step = 12 // n_exp                               # 1 for monthly, 3 for quarterly
        expected = pd.date_range(f"{year}-01-01", periods=n_exp, freq=f"{step}MS")
        gaps = [f"{t:%Y-%m}" for t in expected if t not in obs.index]
        return " ".join(gaps) if gaps else ""

    rows = []
    for year in years:
        model_row = model_path.loc[year - DATA_REFERENCE_YEAR]

        # PCE inflation: average of available months vs. the same months one year earlier
        now = pce[pce.index.year == year]
        before = pce[(pce.index.year == year - 1) & pce.index.month.isin(now.index.month)]
        assert len(before) == len(now), f"PCEPI {year - 1}: missing months to match {year}"
        rows.append({"year": year, "variable": "Inflation (PCE, %)", "fred_series": "PCEPI",
                     "model_column": "pi", "model": model_row["pi"],
                     "actual": (now.mean() / before.mean() - 1) * 100 if len(now) else float("nan"),
                     "n_obs": len(now), "n_expected": 12, "obs_window": window(now),
                     "missing_periods": missing(now, year, 12),
                     "method": "avg PCEPI of available months vs. same months a year earlier, % change"})

        for var, (sid, series, n_exp, col) in actual_series.items():
            mean, n = annual_mean(series, year)
            rows.append({"year": year, "variable": var, "fred_series": sid, "model_column": col,
                         "model": model_row[col], "actual": mean, "n_obs": n, "n_expected": n_exp,
                         "obs_window": window(series[series.index.year == year]),
                         "missing_periods": missing(series[series.index.year == year], year, n_exp),
                         "method": "average of available observations in the year"})

    out = pd.DataFrame(rows)
    out.insert(1, "period", out["year"] - DATA_REFERENCE_YEAR)
    out["actual_minus_model"] = out["actual"] - out["model"]
    out["partial_year"] = out["n_obs"] < out["n_expected"]
    cols = ["year", "period", "variable", "fred_series", "model_column", "model", "actual",
            "actual_minus_model", "n_obs", "n_expected", "partial_year", "obs_window", "missing_periods", "method"]
    return out[cols]


# =============================================================================
# CHECK LOG: every automated check, prediction claim and falsification condition
# is recorded here as well as printed, and saved to output/checks.csv at the end.
# =============================================================================

CHECK_LOG = []


def log_check(kind, section, check, result, value=None, criterion=""):
    """Record one check. kind: 'check' (PASS/FAIL), 'prediction' (MATCHES/DIFFERS)
    or 'falsification' (TRUE/FALSE). Returns the result unchanged."""
    labels = {"check": ("PASS", "FAIL"), "prediction": ("MATCHES", "DIFFERS"),
              "falsification": ("TRUE", "FALSE")}[kind]
    CHECK_LOG.append({"type": kind, "section": section, "check": check, "value": value,
                      "criterion": criterion, "result": labels[0] if result else labels[1]})
    return result


# =============================================================================
# SANITY CHECKS
# =============================================================================

def check_zero_shock(theta_pi, theta_Y):
    """(1) With no shock, every variable should stay at its steady state."""
    path = simulate(theta_pi, theta_Y, tariff_shock=0.0)
    steady = {"pi": PI_STAR, "E_pi_next": PI_STAR, "Y": Y_BAR,
              "i": PI_STAR + RHO, "r": RHO, "u": U_N}
    worst = max((path[k] - val).abs().max() for k, val in steady.items())
    passed = log_check("check", "Sanity check 1", "Zero-shock run stays at steady state",
                       worst < 1e-9, worst, "largest deviation < 1e-9")
    print("\nSANITY CHECK 1: zero-shock equilibrium stability")
    print(f"  Steady state: pi={PI_STAR}, Y={Y_BAR}, i={PI_STAR + RHO}, r={RHO}, u={U_N}")
    print(f"  Largest deviation over {T} periods: {worst:.2e}  ->  {'PASS' if passed else 'FAIL'}")
    return passed


def show_period_one(theta_pi, theta_Y, v):
    """(2) Period-1 values, with the numbers plugged in so you can check by calculator."""
    a, pi_prev = ALPHA, PI_0
    num = (1 + a * theta_Y) * (pi_prev + v) + PHI * (DEMAND_SHOCK + a * theta_pi * PI_STAR)
    den = 1 + a * theta_Y + a * PHI * theta_pi
    p1 = solve_one_period(pi_prev, theta_pi, theta_Y, v, DEMAND_SHOCK)

    print("\nSANITY CHECK 2: Period-1 values (check on a calculator)")
    print(f"  Inputs: pi_0={pi_prev}, v_1={v}, eps_1={DEMAND_SHOCK}, alpha={a}, phi={PHI},"
          f" theta_pi={theta_pi}, theta_Y={theta_Y}")
    print(f"  pi_1  = [(1 + {a}*{theta_Y})*({pi_prev} + {v}) + {PHI}*({DEMAND_SHOCK} + {a}*{theta_pi}*{PI_STAR})]"
          f" / (1 + {a}*{theta_Y} + {a}*{PHI}*{theta_pi})")
    print(f"        = {num:.6f} / {den:.6f} = {p1['pi']:.6f} %")
    print(f"  Y_1 - Ybar = ({DEMAND_SHOCK} - {a}*{theta_pi}*({p1['pi']:.6f} - {PI_STAR})) / (1 + {a}*{theta_Y})"
          f" = {p1['Y'] - Y_BAR:.6f}")
    print(f"  Y_1   = {Y_BAR} + ({p1['Y'] - Y_BAR:.6f}) = {p1['Y']:.6f}")
    print(f"  E_1[pi_2] = pi_1 = {p1['E_pi_next']:.6f} %                                [AE]")
    print(f"  i_1   = {p1['pi']:.6f} + {RHO} + {theta_pi}*({p1['pi']:.6f} - {PI_STAR})"
          f" + {theta_Y}*({p1['Y'] - Y_BAR:.6f}) = {p1['i']:.6f} %     [TR]")
    print(f"  r_1   = {p1['i']:.6f} - {p1['E_pi_next']:.6f} = {p1['r']:.6f} %                    [F]")
    print(f"  u_1   = {U_N} - {BETA}*({p1['Y'] - Y_BAR:.6f})/{Y_BAR}*100 = {p1['u']:.6f} %         [OK]")
    print(f"  Cross-check [D]:  {Y_BAR} - {a}*({p1['r']:.6f} - {RHO}) + {DEMAND_SHOCK}"
          f" = {Y_BAR - a * (p1['r'] - RHO) + DEMAND_SHOCK:.6f}  (should equal Y_1)")
    print(f"  Cross-check [PC]: {pi_prev} + {PHI}*({p1['Y'] - Y_BAR:.6f}) + {v}"
          f" = {pi_prev + PHI * (p1['Y'] - Y_BAR) + v:.6f}  (should equal pi_1)")


def check_directions(theta_pi, theta_Y):
    """(3) After a small adverse supply shock, does each variable move the way theory says?"""
    p1 = simulate(theta_pi, theta_Y, tariff_shock=SMALL_SHOCK, periods=1).loc[1]
    # Expected period-1 direction under the Taylor rule (theta_pi > 0):
    expected = {"pi": ("up", PI_STAR), "E_pi_next": ("up", PI_STAR), "i": ("up", PI_STAR + RHO),
                "r": ("up", RHO), "Y": ("down", Y_BAR), "u": ("up", U_N)}
    print(f"\nSANITY CHECK 3: directions after a small tariff shock (v_1 = {SMALL_SHOCK})")
    all_ok = True
    for var, (want, ss) in expected.items():
        change = p1[var] - ss
        got = "up" if change > 1e-12 else "down" if change < -1e-12 else "no change"
        ok = log_check("check", "Sanity check 3", f"{var} moves {want} after a small tariff shock",
                       got == want, change, f"change in period 1 is {want}")
        all_ok &= ok
        print(f"  {var:<10} expected {want:<5} got {got:<9} (change {change:+.6f})  {'PASS' if ok else 'FAIL'}")
    # Bonus: does inflation head back toward target afterward?
    later = simulate(theta_pi, theta_Y, tariff_shock=SMALL_SHOCK)["pi"]
    returning = log_check("check", "Sanity check 3", f"pi moves back toward target by period {T}",
                          abs(later.iloc[-1] - PI_STAR) < abs(later.loc[1] - PI_STAR),
                          later.iloc[-1] - PI_STAR, "|pi_T - pi*| < |pi_1 - pi*|")
    all_ok &= returning
    print(f"  pi moves back toward target by period {T}: {'PASS' if returning else 'FAIL'}")
    return all_ok


# =============================================================================
# RUN THE BASELINE
# =============================================================================

if __name__ == "__main__":
    base = SCENARIOS["Baseline"]
    th_pi, th_Y, shock = base["theta_pi"], base["theta_Y"], base["tariff_shock"]

    path = simulate(th_pi, th_Y, shock)

    pd.set_option("display.width", 120)
    print("=" * 78)
    print(f"BASELINE: theta_pi={th_pi}, theta_Y={th_Y}, tariff shock v_1={shock} pp")
    print("=" * 78)
    print("\nTime path, periods 0-10 (all in %, except Y which is an index):")
    print(path.loc[0:10, ["v", "pi", "E_pi_next", "i", "r", "Y", "gap_pct", "u"]].round(4).to_string())

    print("\nSummary table (periods 1-%d):" % T)
    for k, val in summarize(path).items():
        print(f"  {k:<48} {val:.4f}" if isinstance(val, float) else f"  {k:<48} {val}")

    ok1 = check_zero_shock(th_pi, th_Y)
    show_period_one(th_pi, th_Y, shock)
    ok3 = check_directions(th_pi, th_Y)

    path.to_csv("output/baseline_path.csv")
    print("\nSaved full baseline path to output/baseline_path.csv")
    print("All automated checks passed." if (ok1 and ok3) else
          "A CHECK FAILED: see above. Find the cause before changing anything.")

    # -------------------------------------------------------------------------
    # DATA-INITIALIZED RUN: same baseline rule and shock, but pi_0 and u_n
    # come from FRED for DATA_REFERENCE_YEAR. All other parameters unchanged.
    # -------------------------------------------------------------------------
    d = data_inputs()
    print("\n" + "=" * 78)
    print(f"DATA-INITIALIZED BASELINE: period 0 = {DATA_REFERENCE_YEAR}, period 1 = {DATA_REFERENCE_YEAR + 1}")
    print("=" * 78)
    print(f"  pi_0 = (avg PCEPI {DATA_REFERENCE_YEAR} / avg PCEPI {DATA_REFERENCE_YEAR - 1} - 1) * 100"
          f" = ({d['pce_avg']:.4f} / {d['pce_avg_prior']:.4f} - 1) * 100 = {d['pi_0']:.4f} %")
    print(f"  u_n  = avg NROU {DATA_REFERENCE_YEAR} = {d['u_n']:.4f} %   (MODEL.md uses {U_N})")

    data_path = simulate(th_pi, th_Y, shock, pi_0=d["pi_0"], u_n=d["u_n"])
    # Matching no-shock run (reported below); needed here for the half-life.
    clean_path = simulate(th_pi, th_Y, tariff_shock=0.0, pi_0=d["pi_0"], u_n=d["u_n"])
    p0 = data_path.loc[0]
    print("\n  Period 0: model vs. actual data (comparison only; nothing below is fed into the model)")
    print(f"    {'':<26}{'model':>10}{'actual':>10}")
    print(f"    {'Nominal rate i (%)':<26}{p0['i']:>10.3f}{d['actual_i']:>10.3f}   FEDFUNDS")
    print(f"    {'Unemployment u (%)':<26}{p0['u']:>10.3f}{d['actual_u']:>10.3f}   UNRATE")
    print(f"    {'Output gap (% of Ybar)':<26}{p0['gap_pct']:>10.3f}{d['actual_gap']:>10.3f}   GDPC1 vs GDPPOT")

    print("\n  Time path, periods 0-10:")
    print(data_path.loc[0:10, ["v", "pi", "E_pi_next", "i", "r", "Y", "gap_pct", "u"]].round(4).to_string())
    print(f"\n  Summary table (periods 1-{T}):")
    for k, val in summarize(data_path, clean_path["pi"]).items():
        print(f"    {k:<48} {val:.4f}" if isinstance(val, float) else f"    {k:<48} {val}")

    out = data_path.copy()
    out.insert(0, "year", out.index + DATA_REFERENCE_YEAR)
    out.to_csv("output/data_results.csv")
    print("\nSaved data-initialized path to output/data_results.csv (baseline_path.csv is separate)")

    # -------------------------------------------------------------------------
    # CLEAN DATA RUN WITH NO SHOCK: same 2024 starting point, tariff_shock = 0.
    # Inflation still drifts down from pi_0 to target. Subtracting this path
    # from the shocked path isolates the tariff's own effect.
    # -------------------------------------------------------------------------
    cols = ["pi", "E_pi_next", "i", "r", "Y", "gap_pct", "u"]
    tariff_effect = data_path[cols] - clean_path[cols]   # shocked minus no-shock

    print("\n" + "=" * 78)
    print(f"CLEAN DATA RUN (NO SHOCK): period 0 = {DATA_REFERENCE_YEAR}, v = 0 in every period")
    print("=" * 78)
    print("  Time path, periods 0-10:")
    print(clean_path.loc[0:10, ["v"] + cols].round(4).to_string())
    print(f"\n  Summary table (periods 1-{T}):")
    for k, val in summarize(clean_path).items():
        print(f"    {k:<48} {val:.4f}" if isinstance(val, float) else f"    {k:<48} {val}")

    print("\n  Tariff effect = shocked data run minus no-shock data run, periods 0-10:")
    print(tariff_effect.loc[0:10].round(4).to_string())
    print(f"    Cumulative output loss from the tariff, {T} yrs (%-yrs): {-tariff_effect.loc[1:, 'gap_pct'].sum():.4f}")
    print(f"    Cumulative extra inflation from the tariff, {T} yrs (pp-yrs): {tariff_effect.loc[1:, 'pi'].sum():.4f}")

    # Check: the model is linear, so the tariff's effect should not depend on the
    # starting point. It should equal the teaching baseline's deviations from steady state.
    steady = {"pi": PI_STAR, "E_pi_next": PI_STAR, "i": PI_STAR + RHO, "r": RHO,
              "Y": Y_BAR, "gap_pct": 0.0, "u": U_N}
    baseline_dev = pd.DataFrame({c: path[c] - steady[c] for c in cols})
    worst = (tariff_effect - baseline_dev).abs().max().max()
    log_check("check", "Data run", "Tariff effect matches teaching-baseline deviations",
              worst < 1e-9, worst, "largest difference < 1e-9")
    print(f"\n  CHECK: tariff effect matches teaching-baseline deviations"
          f" (largest difference {worst:.2e})  ->  {'PASS' if worst < 1e-9 else 'FAIL'}")

    clean_out = clean_path.copy()
    clean_out.insert(0, "year", clean_out.index + DATA_REFERENCE_YEAR)
    clean_out.to_csv("output/data_results_noshock.csv")
    effect_out = tariff_effect.copy()
    effect_out.insert(0, "year", effect_out.index + DATA_REFERENCE_YEAR)
    effect_out.to_csv("output/data_tariff_effect.csv")
    print("\nSaved no-shock path to output/data_results_noshock.csv")
    print("Saved tariff effect (shocked minus no-shock) to output/data_tariff_effect.csv")

    # -------------------------------------------------------------------------
    # 2025 DATA RUN: same 2024 FRED starting point and baseline rule, but the
    # tariff shock is Yale's central estimate (v = YALE_SHOCK_CENTRAL).
    # -------------------------------------------------------------------------
    yale_path = simulate(th_pi, th_Y, YALE_SHOCK_CENTRAL, pi_0=d["pi_0"], u_n=d["u_n"])
    yale_effect = yale_path[cols] - clean_path[cols]

    print("\n" + "=" * 78)
    print(f"2025 DATA RUN: period 0 = {DATA_REFERENCE_YEAR}, Yale central tariff shock v_1 = {YALE_SHOCK_CENTRAL} pp")
    print("=" * 78)
    print("  Time path, periods 0-10:")
    print(yale_path.loc[0:10, ["v"] + cols].round(4).to_string())
    print(f"\n  Summary table (periods 1-{T}):")
    for k, val in summarize(yale_path, clean_path["pi"]).items():
        print(f"    {k:<48} {val:.4f}" if isinstance(val, float) else f"    {k:<48} {val}")
    print(f"    Cumulative output loss from the tariff, {T} yrs (%-yrs): {-yale_effect.loc[1:, 'gap_pct'].sum():.4f}")
    print(f"    Cumulative extra inflation from the tariff, {T} yrs (pp-yrs): {yale_effect.loc[1:, 'pi'].sum():.4f}")

    # Check: linear model, so this effect should be exactly 0.77 x the v = 1 effect.
    worst = (yale_effect - YALE_SHOCK_CENTRAL / shock * tariff_effect).abs().max().max()
    log_check("check", "2025 run", f"2025 tariff effect = {YALE_SHOCK_CENTRAL / shock:.2f} x the v = {shock} effect",
              worst < 1e-9, worst, "largest difference < 1e-9")
    print(f"\n  CHECK: 2025 tariff effect = {YALE_SHOCK_CENTRAL / shock:.2f} x the v = {shock} effect"
          f" (largest difference {worst:.2e})  ->  {'PASS' if worst < 1e-9 else 'FAIL'}")

    for frame, name in ((yale_path, "data_results_2025tariff"), (yale_effect, "data_tariff_effect_2025tariff")):
        o = frame.copy()
        o.insert(0, "year", o.index + DATA_REFERENCE_YEAR)
        o.to_csv(f"output/{name}.csv")
    print("\nSaved 2025 data run to output/data_results_2025tariff.csv")
    print("Saved its tariff effect (minus no-shock run) to output/data_tariff_effect_2025tariff.csv")

    # -------------------------------------------------------------------------
    # FRED COMPARISON: the 2025 data run vs. what actually happened, 2024-2026.
    # Comparison only; nothing here feeds back into the model.
    # -------------------------------------------------------------------------
    fred_cmp = fred_comparison(yale_path, COMPARISON_YEARS)

    print("\n" + "=" * 78)
    print(f"FRED COMPARISON: 2025 data run (v_1 = {YALE_SHOCK_CENTRAL}) vs. actual data,"
          f" {COMPARISON_YEARS[0]}-{COMPARISON_YEARS[-1]}")
    print("=" * 78)
    show = fred_cmp[["year", "variable", "fred_series", "model", "actual", "actual_minus_model",
                     "n_obs", "n_expected", "partial_year"]]
    print(show.round(3).to_string(index=False))
    partial = fred_cmp[fred_cmp["partial_year"]]
    for _, row in partial.iterrows():
        print(f"  PARTIAL YEAR: {row['variable']} {row['year']} uses {row['n_obs']} of"
              f" {row['n_expected']} observations; missing: {row['missing_periods']}")

    # Check: the 2024 actuals must equal the values data_inputs() used for period 0
    # (pi_0 is fed in, so model and actual inflation also agree exactly in 2024).
    r24 = fred_cmp[fred_cmp["year"] == DATA_REFERENCE_YEAR].set_index("variable")["actual"]
    worst = max(abs(r24["Inflation (PCE, %)"] - d["pi_0"]), abs(r24["Unemployment (%)"] - d["actual_u"]),
                abs(r24["Fed funds rate (%)"] - d["actual_i"]), abs(r24["Output gap (% of potential)"] - d["actual_gap"]))
    log_check("check", "FRED comparison", f"{DATA_REFERENCE_YEAR} actuals match the period-0 data inputs",
              worst < 1e-9, worst, "largest difference < 1e-9")
    print(f"\n  CHECK: {DATA_REFERENCE_YEAR} actuals match the period-0 data inputs"
          f" (largest difference {worst:.2e})  ->  {'PASS' if worst < 1e-9 else 'FAIL'}")

    fred_cmp.to_csv("output/fred_comparison.csv", index=False)
    print("\nSaved FRED comparison to output/fred_comparison.csv")

    # -------------------------------------------------------------------------
    # SHOCK-SIZE SENSITIVITY: all four scenarios from the teaching steady state
    # at each shock size in SENSITIVITY_SHOCKS.
    # -------------------------------------------------------------------------
    rows = []
    for v in SENSITIVITY_SHOCKS:
        for name, sc in SCENARIOS.items():
            p = simulate(sc["theta_pi"], sc["theta_Y"], v, look_through=sc["look_through"])
            rows.append({"tariff_shock": v, "scenario": name, **summarize(p)})
    sens = pd.DataFrame(rows)

    print("\n" + "=" * 78)
    print("SHOCK-SIZE SENSITIVITY: all four scenarios, teaching steady state start")
    print("=" * 78)
    show = sens.set_index(["tariff_shock", "scenario"])
    show.columns = ["Peak pi", "Min gap", "Peak u", "Half-life", "Out loss", "Excess pi", "Total loss"]
    print(show.round(3).to_string())

    # Check: the ranking by total loss should be the same at every shock size.
    rankings = {v: tuple(g.sort_values("Total loss")["scenario"]) for v, g in sens.groupby("tariff_shock")}
    same = log_check("check", "Shock-size sensitivity", "Same ranking by total loss at every shock size",
                     len(set(rankings.values())) == 1, None, "one ranking across all shock sizes")
    print(f"\n  Ranking by total loss (lowest first): {' < '.join(next(iter(rankings.values())))}")
    print(f"  CHECK: same ranking at every shock size  ->  {'PASS' if same else 'FAIL'}")

    # Check: half-lives past year T are extrapolated. Compare with a 400-year run.
    worst = 0
    for name, sc in SCENARIOS.items():
        short = summarize(simulate(sc["theta_pi"], sc["theta_Y"], 1.0, look_through=sc["look_through"]))
        long = inflation_half_life(simulate(sc["theta_pi"], sc["theta_Y"], 1.0, periods=400,
                                            look_through=sc["look_through"]).loc[1:])
        worst = max(worst, abs(short["Inflation half-life (years)"] - long))
    log_check("check", "Shock-size sensitivity", "Half-lives match a 400-year run",
              worst == 0, worst, "largest difference = 0 years")
    print(f"  CHECK: half-lives match a 400-year run (largest difference {worst} years)"
          f"  ->  {'PASS' if worst == 0 else 'FAIL'}")

    sens.to_csv("output/shock_sensitivity.csv", index=False)
    print("\nSaved shock-size sensitivity table to output/shock_sensitivity.csv")

    # -------------------------------------------------------------------------
    # LOSS-WEIGHT ROBUSTNESS: total loss for each scenario (v = 1, teaching
    # start) under each lambda in LAMBDA_ROBUSTNESS, plus the lambda at which
    # each rule ties with Hawkish.
    # -------------------------------------------------------------------------
    parts, rows = {}, []
    for name, sc in SCENARIOS.items():
        p = simulate(sc["theta_pi"], sc["theta_Y"], 1.0, look_through=sc["look_through"])
        a = p.loc[1:]
        infl, out = ((a["pi"] - PI_STAR) ** 2).sum(), (a["gap_pct"] ** 2).sum()
        parts[name] = (infl, out)
        rows.append({"scenario": name, "inflation_part": infl, "output_gap_part": out,
                     **{f"total_loss_lambda_{lam:g}": infl + lam * out for lam in LAMBDA_ROBUSTNESS}})
    lam_table = pd.DataFrame(rows)

    # Lambda at which each rule's total loss equals Hawkish's:
    # infl_s + lam*out_s = infl_h + lam*out_h  ->  lam = (infl_s - infl_h) / (out_h - out_s).
    # Below it, Hawkish has the lower loss. Blank for Hawkish itself, or if the two never cross.
    hi, ho = parts["Hawkish Fed"]
    def tie_with_hawkish(name):
        infl, out = parts[name]
        if name == "Hawkish Fed" or out >= ho or infl <= hi:
            return float("nan")
        return (infl - hi) / (ho - out)
    lam_table["lambda_tie_with_hawkish"] = [tie_with_hawkish(n) for n in lam_table["scenario"]]

    print("\n" + "=" * 78)
    print("LOSS-WEIGHT ROBUSTNESS: v = 1, teaching steady state start")
    print("=" * 78)
    print(lam_table.set_index("scenario").round(3).to_string())
    for lam in LAMBDA_ROBUSTNESS:
        order = sorted(parts, key=lambda n: parts[n][0] + lam * parts[n][1])
        print(f"  Ranking at lambda = {lam:g}: {' < '.join(order)}")
    ties = lam_table.set_index("scenario")["lambda_tie_with_hawkish"].dropna()
    print(f"  Hawkish stops having the lowest loss at lambda = {ties.min():.2f}"
          f" (overtaken by {ties.idxmin()}; Hawkish has the lower loss below this)")

    # Check: with lambda = beta^2, the output-gap term equals the squared unemployment gap.
    base_path = simulate(th_pi, th_Y, shock).loc[1:]
    worst = ((BETA**2 * base_path["gap_pct"] ** 2) - (base_path["u"] - U_N) ** 2).abs().max()
    log_check("check", "Loss-weight robustness", "beta^2 * gap^2 equals (u - u_n)^2",
              worst < 1e-9, worst, "largest difference < 1e-9")
    print(f"  CHECK: beta^2 * gap^2 equals (u - u_n)^2 (largest difference {worst:.2e})"
          f"  ->  {'PASS' if worst < 1e-9 else 'FAIL'}")

    lam_table.to_csv("output/loss_weight_robustness.csv", index=False)
    print("\nSaved loss-weight robustness table to output/loss_weight_robustness.csv")

    # -------------------------------------------------------------------------
    # SCENARIO ANALYSIS: all four rules, v = 1, teaching steady state start.
    # Outputs listed in MODEL.md "Outputs": summary table + response chart.
    # -------------------------------------------------------------------------
    paths = {name: simulate(sc["theta_pi"], sc["theta_Y"], sc["tariff_shock"],
                            look_through=sc["look_through"])
             for name, sc in SCENARIOS.items()}
    summary = pd.DataFrame({name: summarize(p) for name, p in paths.items()}).T
    summary["Inflation half-life (years)"] = summary["Inflation half-life (years)"].astype(int)

    print("\n" + "=" * 78)
    print("SCENARIO ANALYSIS: all four rules, v = 1, teaching steady state start")
    print("=" * 78)
    print("\n  Period 1 (shock year):")
    p1 = pd.DataFrame({n: p.loc[1, ["pi", "i", "r", "gap_pct", "u"]] for n, p in paths.items()}).T
    print(p1.round(3).to_string())
    print(f"\n  Summary table (periods 1-{T}):")
    print(summary.to_string(float_format=lambda x: f"{x:.3f}"))

    # Long horizon: every rule loses the same output in the end (v/phi), so the
    # 30-year output losses differ only because slow rules are cut off.
    long_runs = {name: simulate(sc["theta_pi"], sc["theta_Y"], sc["tariff_shock"], periods=2000,
                                look_through=sc["look_through"]).loc[1:]
                 for name, sc in SCENARIOS.items()}
    long_out = {n: -p["gap_pct"].sum() for n, p in long_runs.items()}
    long_pi = {n: (p["pi"] - PI_STAR).sum() for n, p in long_runs.items()}
    print("\n  Over 2,000 years (the full effect):")
    for n in SCENARIOS:
        print(f"    {n:<14} output loss {long_out[n]:.3f} %-yrs   excess inflation {long_pi[n]:.3f} pp-yrs")
    print(f"    v / phi = {1.0 / PHI:.3f}")

    # -------------------------------------------------------------------------
    # PREDICTION CHECK: each claim in PREDICTION.md, tested against the results.
    # -------------------------------------------------------------------------
    B, H, Dv, L = (paths[n] for n in ["Baseline", "Hawkish Fed", "Dovish Fed", "Look-Through"])
    s0 = paths["Baseline"].loc[0]
    tol = 1e-9
    hl = summary["Inflation half-life (years)"]
    claims = [
        ("Inflation rises in period 1 in every scenario",
         all(p.loc[1, "pi"] > s0["pi"] for p in paths.values())),
        ("Output falls in period 1 in every scenario except Look-Through (no change there)",
         all(p.loc[1, "gap_pct"] < -tol for p in (B, H, Dv)) and abs(L.loc[1, "gap_pct"]) < tol),
        ("Nominal rate rises in period 1 by more than inflation (Baseline, Hawkish, Dovish)",
         all(p.loc[1, "i"] - s0["i"] > p.loc[1, "pi"] - s0["pi"] + tol for p in (B, H, Dv))),
        ("Nominal rate rises one-for-one with inflation under Look-Through",
         abs((L.loc[1, "i"] - s0["i"]) - (L.loc[1, "pi"] - s0["pi"])) < tol),
        ("Real rate and unemployment rise in period 1 except Look-Through (natural levels there)",
         all(p.loc[1, "r"] > RHO + tol and p.loc[1, "u"] > U_N + tol for p in (B, H, Dv))
         and abs(L.loc[1, "r"] - RHO) < tol and abs(L.loc[1, "u"] - U_N) < tol),
        ("Expected inflation equals last period's inflation in every scenario",
         all((p["E_pi_next"] - p["pi"]).abs().max() < tol for p in paths.values())),
        ("Every variable returns to steady state over time (checked at 2,000 years)",
         all(abs(p.iloc[-1]["pi"] - PI_STAR) < 1e-6 and abs(p.iloc[-1]["gap_pct"]) < 1e-6
             for p in long_runs.values())),
        ("Hawkish: largest output gap and largest rise in unemployment",
         H["gap_pct"].min() == min(p["gap_pct"].min() for p in paths.values())
         and H["u"].max() == max(p["u"].max() for p in paths.values())),
        ("Hawkish: inflation falls back fastest (shortest half-life)", hl["Hawkish Fed"] == hl.min()),
        ("Dovish: smallest output fall and smallest unemployment rise",
         Dv["gap_pct"].min() == max(p["gap_pct"].min() for p in paths.values())
         and Dv["u"].max() == min(p["u"].max() for p in paths.values())),
        ("Dovish: inflation stays above target longest (longest half-life)", hl["Dovish Fed"] == hl.max()),
        ("Look-Through: same total output loss as Baseline in the end (2,000 years)",
         abs(long_out["Look-Through"] - long_out["Baseline"]) < 1e-6),
        ("Look-Through: more total inflation than Baseline",
         long_pi["Look-Through"] > long_pi["Baseline"] + tol),
        ("Hawkish has the lowest total loss",
         summary["Total loss"].astype(float).idxmin() == "Hawkish Fed"),
    ]
    print("\n  PREDICTION CHECK (PREDICTION.md, 4 Dec 2026):")
    for text, ok in claims:
        log_check("prediction", "Prediction check (PREDICTION.md)", text, ok)
        print(f"    {'MATCHES ' if ok else 'DIFFERS '} {text}")

    # Falsification conditions (PREDICTION.md): the model disagrees with theory if ...
    spread = max(long_out.values()) - min(long_out.values())
    fals = [
        ("Hawkish does NOT have the steepest output gap and quickest return to target",
         not (claims[7][1] and claims[8][1])),
        (f"Total output loss differs largely across scenarios in the end (spread {spread:.2e} %-yrs)",
         spread > 0.01),
        ("Look-Through returns inflation to target with no extra output loss",
         long_out["Look-Through"] < long_out["Baseline"] - 0.01),
    ]
    print("\n  FALSIFICATION CONDITIONS (any TRUE would falsify the prediction):")
    for text, hit in fals:
        log_check("falsification", "Falsification conditions (PREDICTION.md)", text, hit,
                  spread if text.startswith("Total output loss") else None,
                  "TRUE would falsify the prediction")
        print(f"    {'TRUE ' if hit else 'FALSE'}  {text}")

    # Save tables
    long_paths = pd.concat([p.assign(scenario=n) for n, p in paths.items()]).reset_index()
    long_paths = long_paths[["scenario", "period"] + [c for c in long_paths.columns
                                                      if c not in ("scenario", "period")]]
    long_paths.to_csv("output/scenario_paths.csv", index=False)
    summary.index.name = "scenario"
    summary.to_csv("output/scenario_summary.csv")
    print("\nSaved all four time paths to output/scenario_paths.csv")
    print("Saved scenario summary table to output/scenario_summary.csv")

    checks = pd.DataFrame(CHECK_LOG)
    checks.to_csv("output/checks.csv", index=False)
    n = checks["type"].value_counts()
    print(f"Saved {len(checks)} check results to output/checks.csv"
          f" ({n.get('check', 0)} checks, {n.get('prediction', 0)} prediction claims,"
          f" {n.get('falsification', 0)} falsification conditions)")

    # -------------------------------------------------------------------------
    # CHART: response to the tariff under each rule (MODEL.md "Outputs").
    # -------------------------------------------------------------------------
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    COLORS = {"Baseline": "#257de0", "Hawkish Fed": "#f47230",      # fixed order,
              "Dovish Fed": "#00b894", "Look-Through": "#f2a600"}    # reference palette slots 1-4
    STYLES = {"Baseline": "-", "Hawkish Fed": "-", "Dovish Fed": "-", "Look-Through": (0, (4, 2))}
    panels = [("pi", "Inflation (%)", PI_STAR, f"dotted line: target {PI_STAR:g}%"),
              ("gap_pct", "Output gap (% of potential)", 0.0, "dotted line: potential"),
              ("r", "Real interest rate (%)", RHO, f"dotted line: natural rate {RHO:g}%"),
              ("u", "Unemployment rate (%)", U_N, f"dotted line: natural rate {U_N:g}%")]

    plt.rcParams.update({"font.size": 10, "axes.edgecolor": "#bbbbbb", "axes.labelcolor": "#191919",
                         "xtick.color": "#666666", "ytick.color": "#666666"})
    fig, axes = plt.subplots(2, 2, figsize=(11, 7.5), sharex=True)
    for ax, (col, title, ref, ref_label) in zip(axes.flat, panels):
        ax.axhline(ref, color="#999999", lw=1, ls=":", zorder=1)
        for name, p in paths.items():
            ax.plot(p.index, p[col], color=COLORS[name], lw=2, ls=STYLES[name], label=name, zorder=3)
        ax.set_title(title, loc="left", fontsize=11, color="#191919")
        ax.set_title(ref_label, loc="right", fontsize=8, color="#666666")
        ax.grid(axis="y", color="#eeeeee", lw=0.8)
        ax.spines[["top", "right"]].set_visible(False)
        ax.set_xlim(0, T)
    # Direct labels just right of the inflation panel, at each line's end, nudged apart
    ax = axes[0, 0]
    ends = sorted(((paths[n].loc[T, "pi"], n) for n in paths), reverse=True)
    span = ax.get_ylim()[1] - ax.get_ylim()[0]
    last_y = None
    for y, n in ends:
        y_lab = y if last_y is None else min(y, last_y - 0.065 * span)
        ax.annotate(n, xy=(T, y), xytext=(T + 0.6, y_lab), textcoords="data", fontsize=8,
                    color="#191919", va="center", annotation_clip=False,
                    arrowprops=dict(arrowstyle="-", color=COLORS[n], lw=1) if abs(y_lab - y) > 1e-9 else None)
        last_y = y_lab
    for ax in axes[1]:
        ax.set_xlabel("Years after the tariff (shock in year 1)")
    handles, labels = axes[0, 0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="upper center", ncol=4, frameon=False, bbox_to_anchor=(0.5, 0.955))
    fig.suptitle("Response to a 1 pp tariff shock under each Fed rule", x=0.06, ha="left",
                 fontsize=13, color="#191919", y=0.995)
    fig.text(0.06, 0.005, "Dynamic AD/AS model with Okun's law. Tariff shock υ = 1 pp in year 1; "
             "starts at steady state. Look-Through: Fed raises i one-for-one with inflation in year 1 only.",
             fontsize=8, color="#666666")
    fig.tight_layout(rect=(0, 0.02, 1, 0.93))
    fig.subplots_adjust(wspace=0.32)
    fig.savefig("output/scenario_responses.png", dpi=200)
    plt.close(fig)
    print("Saved response chart to output/scenario_responses.png")
