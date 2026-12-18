#!/usr/bin/env python3
"""
Unknown-direction detection horizons for a shared drift error
(proposed rows for tab:detection, sec3_pricing.tex; drafted 2026-12-18, not in the tex).

Setting (as in Panel A of tab:detection)
  n stocks with independent residuals, residual volatility sigma = 30% a year.
  A shared drift error of mu = 1 pp a year sits on k of them (k = n: dense), with
  arbitrary signs. Forecast residuals are observed for T years with known covariance;
  the sufficient statistic is the sample mean, so evidence accrues in calendar time.
  Standardized per-stock statistics: t_i = sqrt(T) e_bar_i / sigma ~ N(theta_i, 1), with
  theta_i = sqrt(T) c on affected stocks, c = mu / sigma = 1/30, and 0 elsewhere.
  kappa^2 = k c^2 (prop:apt_clock with alpha_i = mu, psi_i = sigma^2).

Tests
  Oracle (direction and location known): Z = sum_A s_i t_i / sqrt(k) ~ N(sqrt(T) kappa, 1).
  Dense omnibus (chi^2, GRS-type with known Sigma): Q = sum_i t_i^2 ~ chi^2_n(T kappa^2).
     This is T times DNX's uncorrected S*^2 estimator (their eq. 21; mean n/T + kappa^2).
  Sparse (max-|t|): M = max_i |t_i|.

Conventions
  A (as Panel B of tab:detection): E[stat] - null mean = 2 x null standard deviation.
     For the oracle this is E Z_T = 2, i.e. T = 4 / kappa^2, the Panel A column.
  B (robustness): a 5%-size test rejects with probability 50%
     (oracle one-sided, chi^2 and max tests at their exact 5% critical values).

Closed forms (convention A)
  Oracle:  T = 4 / kappa^2.
  Chi^2:   lambda / sqrt(2n) = 2  =>  T = 2 sqrt(2n) / kappa^2, slower than the oracle by sqrt(n/2)
           whatever k. Dense (kappa^2 = n c^2): T = 2 sqrt(2) / (c^2 sqrt(n)), falling like n^{-1/2}.
  Max:     no closed form; for k = 1 and large n, T ~ 2 log(n) / c^2 grows with the universe.

Exploitation (added 2026-12-18, LOG entry 16)
  Da-Nagel-Xiu (2024), Corollary 2: the best Sharpe ratio any learner with T years of data can
  reach is S_OPT = sqrt(N E[psi(z)^2]), psi the posterior mean of s_i = alpha_i / sigma_i.
  Three-point prior (share rho = k/n of stocks at +-c, rest 0), t-ratio z, theta = sqrt(T) c:
    psi(z) = c g(z),  g(z) = rho e^{-theta^2/2} sinh(theta z) / [(1-rho) + rho e^{-theta^2/2} cosh(theta z)]
    S_OPT / kappa = sqrt(E[g(z)^2] / rho),  kappa = S* = sqrt(k) c.
  Dense (rho = 1): g = tanh(theta z). The learner knows the prior (rho, c) but not which stocks
  or signs; DNX Theorem 4 shows an empirical-Bayes rule attains S_OPT asymptotically.

Output: data/superintelligence/results/detection_unknown.txt
Requires only NumPy and the standard library (no SciPy). Fixed seed.
"""

from __future__ import annotations

import math
from pathlib import Path
from statistics import NormalDist

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
OUT_DIR = ROOT / "data" / "superintelligence" / "results"
OUT_DIR.mkdir(parents=True, exist_ok=True)

LINES: list[str] = []
ND = NormalDist()
SIGMA, MU = 0.30, 0.01
C2 = (MU / SIGMA) ** 2  # per-stock squared Sharpe of the error, 1/900
NS = (100, 500, 3000)
SIZE, POWER = 0.05, 0.50


def log(msg: str = "") -> None:
    LINES.append(msg)
    print(msg)


# ------------------------------------------------------------------------------
# Distribution functions without SciPy
# ------------------------------------------------------------------------------
def reg_gamma_q(a: float, x: float) -> float:
    """Upper regularized incomplete gamma Q(a, x) (Numerical Recipes: series / Lentz)."""
    if x <= 0.0:
        return 1.0
    log_pref = -x + a * math.log(x) - math.lgamma(a)
    if x < a + 1.0:
        term = total = 1.0 / a
        ap = a
        for _ in range(100_000):
            ap += 1.0
            term *= x / ap
            total += term
            if abs(term) < abs(total) * 1e-15:
                break
        return 1.0 - total * math.exp(log_pref)
    tiny = 1e-300
    b = x + 1.0 - a
    cc = 1.0 / tiny
    d = 1.0 / b
    h = d
    for i in range(1, 100_000):
        an = -i * (i - a)
        b += 2.0
        d = an * d + b
        d = tiny if abs(d) < tiny else d
        cc = b + an / cc
        cc = tiny if abs(cc) < tiny else cc
        d = 1.0 / d
        delta = d * cc
        h *= delta
        if abs(delta - 1.0) < 1e-15:
            break
    return math.exp(log_pref) * h


def chi2_sf(x: float, df: float) -> float:
    return reg_gamma_q(df / 2.0, x / 2.0)


def chi2_ppf(p: float, df: float) -> float:
    lo, hi = 0.0, df + 40.0 * math.sqrt(2.0 * df) + 100.0
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if 1.0 - chi2_sf(mid, df) < p:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def ncx2_sf(x: float, df: float, lam: float) -> float:
    """Noncentral chi^2 survival function as a Poisson mixture of central chi^2."""
    if lam == 0.0:
        return chi2_sf(x, df)
    h = lam / 2.0
    j_lo = max(0, int(h - 12.0 * math.sqrt(h) - 10))
    j_hi = int(h + 12.0 * math.sqrt(h) + 10)
    total = 0.0
    for j in range(j_lo, j_hi + 1):
        w = math.exp(-h + j * math.log(h) - math.lgamma(j + 1.0)) if h > 0 else float(j == 0)
        total += w * chi2_sf(x, df + 2.0 * j)
    return total


def bisect(f, lo: float, hi: float, iters: int = 200) -> float:
    flo = f(lo)
    for _ in range(iters):
        mid = 0.5 * (lo + hi)
        fm = f(mid)
        if (fm > 0) == (flo > 0):
            lo, flo = mid, fm
        else:
            hi = mid
    return 0.5 * (lo + hi)


# Max-|t| statistic: F(x) = (2 Phi(x) - 1)^(n-k) * [Phi(x - th) - Phi(-x - th)]^k
_erfc = np.frompyfunc(math.erfc, 1, 1)
GRID = np.linspace(0.0, 40.0, 40_001)


def _log_p_abs_le(x: np.ndarray, th: float) -> np.ndarray:
    """log P(|N(th,1)| <= x) on a grid."""
    p = 0.5 * (_erfc((th - x) / math.sqrt(2.0)).astype(float) - _erfc((x + th) / math.sqrt(2.0)).astype(float))
    with np.errstate(divide="ignore"):
        return np.log(np.clip(p, 0.0, 1.0))


LOG_NULL = _log_p_abs_le(GRID, 0.0)


def max_moments(n: int, k: int, th: float) -> tuple[float, float]:
    log_f = np.zeros_like(GRID)
    if n > k:
        log_f = log_f + (n - k) * LOG_NULL
    if k > 0:
        log_f = log_f + k * _log_p_abs_le(GRID, th)
    surv = 1.0 - np.exp(log_f)
    m1 = float(np.trapezoid(surv, GRID))
    m2 = float(np.trapezoid(2.0 * GRID * surv, GRID))
    return m1, math.sqrt(max(m2 - m1 * m1, 0.0))


def p_abs_le(x: float, th: float) -> float:
    return ND.cdf(x - th) - ND.cdf(-x - th)


def max_crit(n: int, size: float = SIZE) -> float:
    return ND.inv_cdf((1.0 + (1.0 - size) ** (1.0 / n)) / 2.0)


def max_power(n: int, k: int, th: float, crit: float) -> float:
    return 1.0 - (p_abs_le(crit, 0.0) ** (n - k)) * (p_abs_le(crit, th) ** k)


# ------------------------------------------------------------------------------
# Years to detection for each test and convention
# ------------------------------------------------------------------------------
def years_oracle(k: int, conv: str) -> float:
    kappa2 = k * C2
    if conv == "A":
        return 4.0 / kappa2
    z = ND.inv_cdf(1.0 - SIZE) + ND.inv_cdf(POWER)  # one-sided, sign known
    return z * z / kappa2


LAM_B: dict[int, float] = {}


def years_chi2(n: int, k: int, conv: str) -> float:
    kappa2 = k * C2
    if conv == "A":
        return 2.0 * math.sqrt(2.0 * n) / kappa2
    if n not in LAM_B:
        crit = chi2_ppf(1.0 - SIZE, n)
        LAM_B[n] = bisect(lambda lam: ncx2_sf(crit, n, lam) - POWER, 0.0, 50.0 * math.sqrt(n) + 100.0, iters=80)
    return LAM_B[n] / kappa2


MAX_NULL: dict[int, tuple[float, float]] = {}


def years_max(n: int, k: int, conv: str) -> float:
    if conv == "A":
        if n not in MAX_NULL:
            MAX_NULL[n] = max_moments(n, 0, 0.0)
        m0, s0 = MAX_NULL[n]
        target = m0 + 2.0 * s0
        th = bisect(lambda t: max_moments(n, k, t)[0] - target, 0.0, 30.0, iters=60)
    else:
        crit = max_crit(n)
        th = bisect(lambda t: max_power(n, k, t, crit) - POWER, 0.0, 30.0, iters=100)
    return th * th / C2


def fmt(y: float) -> str:
    if y >= 1000:
        return f"{y:,.0f}"
    if y >= 100:
        return f"{y:.0f}"
    if y >= 10:
        return f"{y:.1f}"
    return f"{y:.2f}"


# ------------------------------------------------------------------------------
# Checks
# ------------------------------------------------------------------------------
def check_tools(rng: np.random.Generator) -> None:
    log("Checks of the distribution code (no SciPy):")
    for df, ref in ((1, 3.841459), (10, 18.307038), (100, 124.342113)):
        q = chi2_ppf(0.95, df)
        assert abs(q - ref) < 1e-4, (df, q, ref)
        log(f"  chi2 0.95-quantile, df={df:3d}: {q:.6f} (table {ref:.6f})")
    # noncentral chi^2 against Monte Carlo
    for df, lam in ((10, 8.0), (500, 52.0)):
        crit = chi2_ppf(0.95, df)
        exact = ncx2_sf(crit, df, lam)
        z = rng.standard_normal((100_000, df))
        z[:, 0] += math.sqrt(lam)
        mc = float(np.mean(np.sum(z * z, axis=1) > crit))
        se = math.sqrt(exact * (1 - exact) / 100_000)
        assert abs(mc - exact) < 4 * se, (df, lam, mc, exact)
        log(f"  ncx2 power, df={df}, lambda={lam}: exact {exact:.4f}, Monte Carlo {mc:.4f} (100,000 draws)")
    # max-|t| moments under the null against Monte Carlo
    n = 500
    m0, s0 = max_moments(n, 0, 0.0)
    mx = np.max(np.abs(rng.standard_normal((40_000, n))), axis=1)
    assert abs(mx.mean() - m0) < 0.01 and abs(mx.std() - s0) < 0.01
    log(f"  max|t| null, n={n}: mean {m0:.4f} / sd {s0:.4f}; Monte Carlo {mx.mean():.4f} / {mx.std():.4f}")
    log("")


def mc_verify(rng: np.random.Generator) -> None:
    """Simulate the tests at the computed horizons."""
    log("Monte Carlo verification at the computed horizons (40,000 draws each):")
    reps = 40_000
    for n, k in ((500, 500), (500, 10), (500, 1), (100, 10)):
        for conv in ("A", "B"):
            for test in ("chi2", "max"):
                T = years_chi2(n, k, conv) if test == "chi2" else years_max(n, k, conv)
                th = math.sqrt(T * C2)
                t = rng.standard_normal((reps, n))
                t[:, :k] += th
                if test == "chi2":
                    stat = np.sum(t * t, axis=1)
                    if conv == "A":
                        z = (stat.mean() - n) / math.sqrt(2.0 * n)
                        assert abs(z - 2.0) < 0.05, (n, k, test, z)
                        out = f"E-stat shift {z:.3f} null sd (target 2)"
                    else:
                        pw = float(np.mean(stat > chi2_ppf(1 - SIZE, n)))
                        assert abs(pw - POWER) < 0.012, (n, k, test, pw)
                        out = f"power {pw:.3f} (target 0.5)"
                else:
                    stat = np.max(np.abs(t), axis=1)
                    if conv == "A":
                        m0, s0 = MAX_NULL[n] if n in MAX_NULL else max_moments(n, 0, 0.0)
                        z = (stat.mean() - m0) / s0
                        assert abs(z - 2.0) < 0.05, (n, k, test, z)
                        out = f"E-stat shift {z:.3f} null sd (target 2)"
                    else:
                        pw = float(np.mean(stat > max_crit(n)))
                        assert abs(pw - POWER) < 0.012, (n, k, test, pw)
                        out = f"power {pw:.3f} (target 0.5)"
                log(f"  n={n:4d}, k={k:3d}, conv {conv}, {test:4s}: T={fmt(T):>7s} years -> {out}")
    log("")


# ------------------------------------------------------------------------------
# Main tables
# ------------------------------------------------------------------------------
# ------------------------------------------------------------------------------
# Exploitation: DNX feasible Sharpe ratio for the same rows
# ------------------------------------------------------------------------------
def g_post(z: np.ndarray, th: float, rho: float) -> np.ndarray:
    w = rho * math.exp(-th * th / 2.0)
    return w * np.sinh(th * z) / ((1.0 - rho) + w * np.cosh(th * z))


def sopt_ratio(th: float, rho: float) -> float:
    """S_OPT / kappa = sqrt(E[g^2] / rho), z ~ (1-rho) N(0,1) + rho/2 [N(th,1) + N(-th,1)]."""
    if th == 0.0:
        return 0.0
    z = np.linspace(-(th + 14.0), th + 14.0, 40_001)
    phi = lambda x: np.exp(-0.5 * x * x) / math.sqrt(2.0 * math.pi)
    dens = (1.0 - rho) * phi(z) + 0.5 * rho * (phi(z - th) + phi(z + th))
    eg2 = float(np.trapezoid(g_post(z, th, rho) ** 2 * dens, z))
    return math.sqrt(eg2 / rho)


def years_sopt(k: int, n: int, share: float) -> float:
    """Years of data until S_OPT reaches `share` of kappa."""
    rho = k / n
    th = bisect(lambda x: sopt_ratio(x, rho) - share, 1e-6, 30.0, iters=80)
    return th * th / C2


def exploitation(rng: np.random.Generator) -> None:
    log("Exploitation: DNX feasible Sharpe ratio S_OPT for the same rows (learner knows the prior)")
    log("-" * 90)
    # checks: dense small-theta limit S_OPT/kappa -> theta; large theta -> 1
    for th in (0.01, 0.05):
        r = sopt_ratio(th, 1.0)
        assert abs(r / th - 1.0) < 0.01, (th, r)
    assert sopt_ratio(8.0, 1.0) > 0.999 and sopt_ratio(8.0, 0.002) > 0.99
    log("  Checks: dense ratio -> theta as theta -> 0 and -> 1 for large theta (asserted).")
    # Monte Carlo: E[sum sign_i g_i] = E[sum g_i^2] (tower property) and realized Sharpe vs S_OPT
    for n, k, T in ((500, 500, 114.0), (500, 10, 4958.0), (3000, 3000, 46.5)):
        rho, th = k / n, math.sqrt(T * C2)
        reps = 4000
        aff = rng.random((reps, n)) < rho
        sgn = np.where(rng.random((reps, n)) < 0.5, 1.0, -1.0) * aff
        z = rng.standard_normal((reps, n)) + th * sgn
        g = g_post(z, th, rho)
        lhs, rhs = float(np.mean(np.sum(sgn * g, axis=1))), float(np.mean(np.sum(g * g, axis=1)))
        assert abs(lhs / rhs - 1.0) < 0.03, (n, k, lhs, rhs)
        realized = np.sum(sgn * g, axis=1) / np.sqrt(np.sum(g * g, axis=1))  # in units of c
        exact = math.sqrt(n * rho * C2) * sopt_ratio(th, rho)
        mc = float(np.mean(realized)) * math.sqrt(C2)
        log(f"  Monte Carlo n={n}, k={k}, T={T:g}: S_OPT exact {exact:.4f}, realized mean {mc:.4f} "
            f"(4,000 draws); E[sum s g]/E[sum g^2] = {lhs / rhs:.3f}")
        if k == n:
            assert abs(mc / exact - 1.0) < 0.02, (n, k, mc, exact)
    log("")
    log(f"{'affected k':>12s} {'universe n':>11s} {'kappa':>7s} {'S_OPT/kappa':>12s} {'detect (A)':>11s} "
        f"{'S_OPT/kappa':>12s} {'years to':>10s} {'years to':>10s}")
    log(f"{'':>12s} {'':>11s} {'':>7s} {'at T=50':>12s} {'years':>11s} {'at detect':>12s} {'50% kappa':>10s} "
        f"{'90% kappa':>10s}")
    for k_label in ("1", "10", "n"):
        for n in NS:
            k = n if k_label == "n" else int(k_label)
            rho = k / n
            t_det = min(years_chi2(n, k, "A"), years_max(n, k, "A"))
            r50 = sopt_ratio(math.sqrt(50.0 * C2), rho)
            rdet = sopt_ratio(math.sqrt(t_det * C2), rho)
            y50, y90 = years_sopt(k, n, 0.5), years_sopt(k, n, 0.9)
            log(f"{('all' if k == n else str(k)):>12s} {n:11d} {math.sqrt(k * C2):7.3f} {r50:12.3f} "
                f"{fmt(t_det):>11s} {rdet:12.3f} {fmt(y50):>10s} {fmt(y90):>10s}")
    log("")


def main() -> None:
    rng = np.random.default_rng(20261218)
    log("Unknown-direction detection of a shared drift error (1 pp per affected stock, 30% residual vol)")
    log("=" * 96)
    log("")
    check_tools(rng)

    # Panel A reproduction (oracle, convention A)
    pa = {1: 3600.0, 100: 36.0, 500: 7.2, 3000: 1.2}
    for k, ref in pa.items():
        assert abs(years_oracle(k, "A") - ref) < 1e-9
    log("Panel A reproduced (known direction, E Z_T = 2): 1 stock 3,600; 100 stocks 36; 500 stocks 7.2; "
        "3,000 stocks 1.2 years.")
    log("")

    for conv, title in (("A", "Convention A: E[stat] - null mean = 2 null sd (as in tab:detection)"),
                        ("B", "Convention B: a 5%-size test rejects with probability 50%")):
        log(title)
        log("-" * len(title))
        log(f"{'affected k':>12s} {'universe n':>11s} {'kappa':>7s} {'known':>9s} {'chi2':>10s} {'max|t|':>10s} "
            f"{'best':>10s} {'best/known':>11s}")
        for k_label in ("1", "10", "n"):
            for n in NS:
                k = n if k_label == "n" else int(k_label)
                yo, yc, ym = years_oracle(k, conv), years_chi2(n, k, conv), years_max(n, k, conv)
                best = min(yc, ym)
                tag = "chi2" if yc <= ym else "max"
                log(f"{('all' if k == n else str(k)):>12s} {n:11d} {math.sqrt(k * C2):7.3f} {fmt(yo):>9s} "
                    f"{fmt(yc):>10s} {fmt(ym):>10s} {fmt(best):>10s} {best / yo:9.1f}x ({tag})")
        log("")
        if conv == "A":
            for n in NS:
                assert abs(years_chi2(n, n, "A") / years_oracle(n, "A") - math.sqrt(n / 2.0)) < 1e-9
            log("Asserted: chi2 / known = sqrt(n/2) for every k under convention A "
                f"({', '.join(f'n={n}: {math.sqrt(n / 2):.1f}' for n in NS)}).")
        else:
            log("Convention B critical values: "
                + "; ".join(f"n={n}: chi2 {chi2_ppf(0.95, n):.1f}, max|t| {max_crit(n):.3f}, lambda* {LAM_B[n]:.2f}"
                            for n in NS))
        log("")

    # Crossover: smallest k at which the chi2 test is at least as fast as the max test
    log("Crossover: smallest number of affected stocks k* at which the chi^2 test beats the max test")
    for conv in ("A", "B"):
        parts = []
        for n in NS:
            lo, hi = 1, n
            if years_chi2(n, 1, conv) <= years_max(n, 1, conv):
                parts.append(f"n={n}: k*=1")
                continue
            while hi - lo > 1:
                mid = (lo + hi) // 2
                if years_chi2(n, mid, conv) <= years_max(n, mid, conv):
                    hi = mid
                else:
                    lo = mid
            parts.append(f"n={n}: k*={hi} (sqrt(n)={math.sqrt(n):.1f})")
        log(f"  Convention {conv}: " + "; ".join(parts))
    log("")

    mc_verify(rng)
    exploitation(rng)

    log("Reading")
    log("  - Dense error, direction unknown: detection time falls like 1/sqrt(n), not 1/n; it is slower than")
    log("    the known-direction clock by sqrt(n/2) (convention A): 7.1x at n=100, 15.8x at 500, 38.7x at 3,000.")
    log("  - Sparse error: the max test wins below the crossover k*, roughly half of sqrt(n). For a single")
    log("    stock the horizon grows with the universe searched (to leading order 2 log(n) / c^2), so more")
    log("    stocks make a lone error harder to find.")
    log("  - 'best' assumes the outsider knows which regime applies; an adaptive test (higher criticism,")
    log("    Donoho-Jin 2004) or a Bonferroni combination costs a little more.")
    log("  - Exploitation (S_OPT) is a matter of degree, not a date: a learner earns a share of kappa that")
    log("    rises with the per-stock t-ratio sqrt(T) c and falls with sparsity. See the exploitation table.")

    out = OUT_DIR / "detection_unknown.txt"
    out.write_text("\n".join(LINES) + "\n")
    print(f"\nWritten: {out}")


if __name__ == "__main__":
    main()
