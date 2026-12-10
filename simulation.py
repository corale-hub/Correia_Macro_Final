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
BETA     = 0.5     # beta : Okun coefficient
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

# --- Summary-table settings ---
RETURN_TOLERANCE = 0.1   # inflation counts as "back to target" within +/-0.1 pp (NOT yet in MODEL.md; confirm)
OUTPUT_WEIGHT    = 1.0   # lambda in total loss = sum[(pi-pi*)^2 + lambda*(gap%)^2] (MODEL.md, approved 9 Dec 2026)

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


def summarize(path):
    """Summary statistics listed in MODEL.md (periods 1..T)."""
    after = path.loc[1:]
    excess_pi = after["pi"] - PI_STAR

    # Years to return: first period after which inflation stays within tolerance
    outside = excess_pi.abs() >= RETURN_TOLERANCE
    if outside.iloc[-1]:
        years_back = f"not within {T}"
    else:
        last_outside = outside[outside].index.max() if outside.any() else 0
        years_back = int(last_outside + 1)

    return {
        "Peak inflation (%)":                  after["pi"].max(),
        "Largest output gap (% of Ybar)":      after["gap_pct"].min(),
        "Peak unemployment (%)":               after["u"].max(),
        "Years for inflation to return":       years_back,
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


# =============================================================================
# SANITY CHECKS
# =============================================================================

def check_zero_shock(theta_pi, theta_Y):
    """(1) With no shock, every variable should stay at its steady state."""
    path = simulate(theta_pi, theta_Y, tariff_shock=0.0)
    steady = {"pi": PI_STAR, "E_pi_next": PI_STAR, "Y": Y_BAR,
              "i": PI_STAR + RHO, "r": RHO, "u": U_N}
    worst = max((path[k] - val).abs().max() for k, val in steady.items())
    passed = worst < 1e-9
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
        ok = got == want
        all_ok &= ok
        print(f"  {var:<10} expected {want:<5} got {got:<9} (change {change:+.6f})  {'PASS' if ok else 'FAIL'}")
    # Bonus: does inflation head back toward target afterward?
    later = simulate(theta_pi, theta_Y, tariff_shock=SMALL_SHOCK)["pi"]
    returning = abs(later.iloc[-1] - PI_STAR) < abs(later.loc[1] - PI_STAR)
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
    p0 = data_path.loc[0]
    print("\n  Period 0: model vs. actual data (comparison only; nothing below is fed into the model)")
    print(f"    {'':<26}{'model':>10}{'actual':>10}")
    print(f"    {'Nominal rate i (%)':<26}{p0['i']:>10.3f}{d['actual_i']:>10.3f}   FEDFUNDS")
    print(f"    {'Unemployment u (%)':<26}{p0['u']:>10.3f}{d['actual_u']:>10.3f}   UNRATE")
    print(f"    {'Output gap (% of Ybar)':<26}{p0['gap_pct']:>10.3f}{d['actual_gap']:>10.3f}   GDPC1 vs GDPPOT")

    print("\n  Time path, periods 0-10:")
    print(data_path.loc[0:10, ["v", "pi", "E_pi_next", "i", "r", "Y", "gap_pct", "u"]].round(4).to_string())
    print(f"\n  Summary table (periods 1-{T}):")
    for k, val in summarize(data_path).items():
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
    clean_path = simulate(th_pi, th_Y, tariff_shock=0.0, pi_0=d["pi_0"], u_n=d["u_n"])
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
