#!/usr/bin/env python3
"""
Horizon-precision profile and horizon-tilting paradox (Corollary after prop:foresight)
and calendar-span scaling of the characteristic floor (prop:char_floor).

Setting: extends prop:foresight (sec3_pricing.tex). Dividend growth is
    D_{t+1} = D_t exp(g + eps_{t+1}),   eps_u ~ i.i.d. N(0, s^2),
with constant required gross return R > G = exp(g + s^2/2), multiple Pi = G/(R - G),
and discount factor rho = G/R = Pi/(1 + Pi).

Each future shock eps_u is revealed progressively via independent Gaussian news increments:
    eps_u = sum_{k=0}^inf eta_{u-k, k},   eta_{t, k} ~ N(0, (psi_k - psi_{k+1}) s^2),
where 1 = psi_0 >= psi_1 >= psi_2 >= ... >= 0 is a monotone precision profile, so at date t
the conditional variance of eps_{t+m} is (1 - psi_m) s^2.

Exact results along the expected dividend path E_t[D_{t+j}] = D_t G^j (P_t = Pi D_t):
  1. Single m-period dividend strip: Var_t(R_{t+1}^{(m)}) = R^2 (exp((1 - psi_m) s^2) - 1).
  2. Aggregate stock return:
         Var_t(R_{t+1}) = R^2 (1 - rho^2) sum_{m=1}^inf rho^{2(m-1)} (exp((1 - psi_m) s^2) - 1)
                        = (1 - rho^2) sum_{m=1}^inf rho^{2(m-1)} Var_t(R_{t+1}^{(m)}).
     Step profile (psi_1=...=psi_H=1, psi_{m>H}=0) recovers prop:foresight(iii) exactly:
         Var_t(R_{t+1}) = rho^{2H} R^2 (exp(s^2) - 1).
  3. Horizon-tilting paradox: raising psi_1 by dpsi_S > 0 while lowering psi_2,...,psi_H
     by dpsi_L > 0 strictly raises Var_t(R_{t+1}) whenever
         dpsi_L / dpsi_S > (1 - rho^2) / (rho^2 - rho^{2H})
     (exact necessary-and-sufficient condition to leading order O(s^2) and exact sufficient
     condition for any monotone profile psi_1 >= psi_2 >= ... and any s > 0).
  4. Calendar-span scaling under time-varying characteristics X_t and horizon-specific
     loadings theta_h: in contrast to constant-X i.i.d. prop:char_floor (where annualized
     loading error p / T_cal is invariant to sampling horizon h by sufficiency), estimating
     a separate h-year cross-sectional mapping Delta_h d_{t,t+h} = X_t theta_h + eps_{t,t+h}
     over a fixed calendar span T_cal has only T_cal / h non-overlapping h-year windows
     (12x fewer at h=3 yr than at h=0.25 yr), scaling its per-horizon diffuse floor as p * h / T_cal.

Output: data/superintelligence/results/horizon_tilt.txt
NumPy only.
"""

from __future__ import annotations

import math
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
OUT_DIR = ROOT / "data" / "superintelligence" / "results"
LINES: list[str] = []


def log(msg: str = "") -> None:
    LINES.append(msg)
    print(msg)


def rho_of(pi: float) -> float:
    return pi / (1.0 + pi)


def exact_var_profile(psi: np.ndarray, R: float, rho: float, s: float) -> float:
    """Exact Var_t(R_{t+1}) along expected path for psi = [psi_1, ..., psi_M] (0 beyond M)."""
    s2 = s * s
    M = len(psi)
    m = np.arange(1, M + 1)
    weights = (1.0 - rho * rho) * (rho ** (2.0 * (m - 1)))
    finite_part = np.sum(weights * (np.exp((1.0 - psi) * s2) - 1.0))
    tail_weight = rho ** (2.0 * M)
    tail_part = tail_weight * (math.exp(s2) - 1.0)
    return (R * R) * float(finite_part + tail_part)


def approx_var_profile(psi: np.ndarray, R: float, rho: float, s: float) -> float:
    """Leading-order O(s^2) variance: R^2 s^2 [1 - (1 - rho^2) sum rho^{2(m-1)} psi_m]."""
    M = len(psi)
    m = np.arange(1, M + 1)
    weights = (1.0 - rho * rho) * (rho ** (2.0 * (m - 1)))
    return (R * R) * (s * s) * (1.0 - float(np.sum(weights * psi)))


def tilt_threshold(pi: float, H: int | float) -> float:
    """Leading-order / exact-sufficient threshold |dpsi_L|/dpsi_S = (1 - rho^2)/(rho^2 - rho^{2H})."""
    rho = rho_of(pi)
    r2 = rho * rho
    if math.isinf(H):
        return (1.0 - r2) / r2
    return (1.0 - r2) / (r2 - r2 ** int(H))


def exact_finite_threshold(pi: float, H: int, dpsi_S: float, psi_base: float, s: float) -> float:
    """Exact finite-change dpsi_L such that exact_var(tilted) == exact_var(base) at baseline psi_base."""
    rho = rho_of(pi)
    s2 = s * s
    w1 = 1.0 - rho * rho
    wL = (rho * rho) - (rho ** (2 * H))
    # Change in term 1: w1 * (exp((1 - psi_base - dpsi_S) s2) - exp((1 - psi_base) s2))
    # Change in terms 2..H: wL * (exp((1 - psi_base + dpsi_L) s2) - exp((1 - psi_base) s2))
    # Set sum = 0:
    rhs = 1.0 + (w1 / wL) * (1.0 - math.exp(-dpsi_S * s2))
    dpsi_L = math.log(rhs) / s2
    return dpsi_L / dpsi_S


def monte_carlo_check(R: float = 1.05, pi: float = 25.0, s: float = 0.15, n_draws: int = 300_000) -> None:
    """Simulate progressive Gaussian dividend revelation and compare Var_t(R_{t+1}) and strip vars."""
    rng = np.random.default_rng(20261220)
    rho = rho_of(pi)
    G = rho * R
    # Non-trivial monotone profile over M = 6 years, 0 thereafter
    psi = np.array([0.85, 0.55, 0.35, 0.20, 0.10, 0.05])
    M = len(psi)
    psi_ext = np.concatenate([[1.0], psi, [0.0]])
    # Increments eta_{t+1, k} for k = 0..M (update m = k+1 = 1..M+1; m > M+1 have no news at t+1)
    v = (psi_ext[:-1] - psi_ext[1:]) * (s * s)  # length M+1, sums to s^2
    assert abs(np.sum(v) - s * s) < 1e-15

    # Draw news increments M_m = exp(eta_{t+1, m-1} - 0.5 v_m), m = 1..M+1
    Z = np.ones((n_draws, M + 1))
    running = np.ones(n_draws)
    for idx in range(M + 1):
        eta = rng.normal(0.0, math.sqrt(v[idx]), size=n_draws)
        M_step = np.exp(eta - 0.5 * v[idx])
        running = running * M_step
        Z[:, idx] = running
    # For j >= M+1, Z_j == Z_{M+1} because psi_j = 0 for j >= M+1
    # Along expected path E_t[D_{t+j}] = G^j (D_t = 1), P_t = Pi:
    # R_{t+1} = R (1 - rho) [ sum_{j=1}^M rho^{j-1} Z_j + (rho^M / (1 - rho)) Z_{M+1} ]
    j_arr = np.arange(1, M + 1)
    coeffs = (1.0 - rho) * (rho ** (j_arr - 1))
    R_next = R * (Z[:, :M] @ coeffs + (rho ** M) * Z[:, M])

    sim_mean = float(np.mean(R_next))
    sim_var = float(np.var(R_next, ddof=1))
    th_var = exact_var_profile(psi, R, rho, s)
    ap_var = approx_var_profile(psi, R, rho, s)

    assert abs(sim_mean - R) < 2e-3, (sim_mean, R)
    assert abs(sim_var / th_var - 1.0) < 0.01, (sim_var, th_var)

    # Also verify strip variances for m = 1, 2, 3, 6
    strip_errs = []
    for m in (1, 2, 3, 6):
        sim_sv = float(np.var(R * Z[:, m - 1], ddof=1))
        th_sv = R * R * (math.exp((1.0 - psi[m - 1]) * s * s) - 1.0)
        strip_errs.append((m, sim_sv, th_sv))
        assert abs(sim_sv / th_sv - 1.0) < 0.015

    # Verify step function recovers prop:foresight(iii) identically
    for H in (0, 1, 5, 10):
        step_psi = np.ones(H)
        v_step = exact_var_profile(step_psi, R, rho, s)
        v_prop = (rho ** (2 * H)) * (R * R) * (math.exp(s * s) - 1.0)
        assert abs(v_step - v_prop) < 1e-15

    log("Checks (progressive Gaussian revelation, R=1.05, Pi=25, s=0.15, 300,000 draws)")
    log(f"  E_t[R_{{t+1}}]: simulated {sim_mean:.5f} vs exact {R:.5f}")
    log(f"  Var_t(R_{{t+1}}): simulated {sim_var:.6f} vs exact {th_var:.6f} (rel diff {100*(sim_var/th_var-1):+.2f}%); O(s^2) approx {ap_var:.6f}")
    for m, sv, tv in strip_errs:
        log(f"  Strip m={m} (psi={psi[m-1]:.2f}): simulated var {sv:.6f} vs exact {tv:.6f}")
    log("  Step-profile identity (H=0,1,5,10): exact match to prop:foresight(iii) (< 1e-15).")
    log("")


def main() -> None:
    log("Horizon-precision profile, horizon-tilting paradox, and char-floor horizon scaling")
    log("=" * 92)
    monte_carlo_check()

    # Baseline calibration from sec3_pricing.tex fig:foresight: r=2%, prem=3%, R=1.05, Pi=25, vol=15%
    R0 = 1.05
    vol0 = 0.15
    s0 = math.sqrt(math.log(1.0 + (vol0 / R0) ** 2))  # ~0.14213 so R0*sqrt(exp(s0^2)-1) = 0.15 exactly
    assert abs(R0 * math.sqrt(math.exp(s0 * s0) - 1.0) - vol0) < 1e-15

    log("A. Geometric strip weights w_m = (1 - rho^2) rho^{2(m-1)} and tilting thresholds")
    log("   Threshold = (1 - rho^2)/(rho^2 - rho^{2H}): if |dpsi_L|/dpsi_S > threshold,")
    log("   raising psi_1 by dpsi_S while cutting psi_2..psi_H by dpsi_L RAISES aggregate stock vol.")
    log(f"  {'Pi':>4s} {'rho':>7s} {'w_1':>7s} {'H=2':>8s} {'H=3':>8s} {'H=5':>8s} {'H=10':>8s} {'H=inf':>8s}")
    for pi in (10.0, 25.0, 50.0, 100.0):
        rho = rho_of(pi)
        w1 = 1.0 - rho * rho
        vals = [tilt_threshold(pi, H) for H in (2, 3, 5, 10, math.inf)]
        log(f"  {pi:4.0f} {rho:7.4f} {100*w1:6.2f}% " + " ".join(f"{v:8.4f}" for v in vals))
    log("  Exact finite-change thresholds at Pi=25, s=0.1421, psi_base=0.50, dpsi_S=0.20:")
    for H in (2, 3, 5, 10):
        th_lin = tilt_threshold(25.0, H)
        th_ex = exact_finite_threshold(25.0, H, 0.20, 0.50, s0)
        assert th_ex < th_lin  # convexity makes the paradox slightly easier for finite shifts
        log(f"    H={H:2d}: leading-order/sufficient {th_lin:.4f}, exact finite-change {th_ex:.4f}")
    log("")

    # Concrete numerical illustration at baseline (Pi=25, r=2%, tau_bar=0.75, H=0 prem=3%, vol=15%)
    log("B. Numerical illustration at baseline (Pi=25, R=1.05, H=0 vol=15.00%, prem=3.00%, tau_bar=0.75)")
    rho25 = rho_of(25.0)
    tau_bar = 0.75
    r_cash = 0.02
    g_base = math.log(rho25 * R0) - 0.5 * s0 * s0

    def clearing_eq(psi: np.ndarray) -> tuple[float, float, float]:
        """Solve fixed-rate clearing mu = Var_t(R_{t+1})/tau_bar for (vol, prem, Pi)."""
        G = math.exp(g_base + 0.5 * s0 * s0)
        mu = 0.03
        for _ in range(200):
            R = 1.0 + r_cash + mu
            rho = G / R
            var = exact_var_profile(psi, R, rho, s0)
            mu_new = var / tau_bar
            if abs(mu_new - mu) < 1e-13:
                mu = mu_new
                break
            mu = 0.5 * mu + 0.5 * mu_new
        R = 1.0 + r_cash + mu
        rho = G / R
        pi_eq = rho / (1.0 - rho)
        return math.sqrt(exact_var_profile(psi, R, rho, s0)), mu, pi_eq

    # Compare a baseline profile (psi_1=0.30, psi_2=psi_3=0.20, psi_4=psi_5=0.10) vs short-termist tilt
    # (+0.20 at year 1, -0.15 at years 2-3, -0.05 at years 4-5)
    psi_pre = np.array([0.30, 0.20, 0.20, 0.10, 0.10])
    psi_tilt = np.array([0.50, 0.05, 0.05, 0.05, 0.05])
    # Also pure 3-year tilt around flat 0.25: +0.20 at year 1, -0.15 at years 2-3 (ratio 0.75 > 0.5620)
    psi_flat = np.array([0.25, 0.25, 0.25])
    psi_flat_tilt = np.array([0.45, 0.10, 0.10])
    for label, p_vec in [
        ("Zero foresight (psi=0)", np.zeros(1)),
        ("Pre-AI 3y flat (0.25, 0.25, 0.25)", psi_flat),
        ("Tilted 3y (+0.20 y1, -0.15 y2-3)", psi_flat_tilt),
        ("Pre-AI 5y (0.30, 0.20, 0.20, 0.10, 0.10)", psi_pre),
        ("Tilted 5y (0.50, 0.05, 0.05, 0.05, 0.05)", psi_tilt),
    ]:
        v_fix = math.sqrt(exact_var_profile(p_vec, R0, rho25, s0))
        v_eq, prem_eq, pi_eq = clearing_eq(p_vec)
        log(f"  {label:<42s} fixed-Pi vol={100*v_fix:5.2f}% | eq vol={100*v_eq:5.2f}%, prem={100*prem_eq:4.2f}%, Pi={pi_eq:5.2f}")
    assert exact_var_profile(psi_flat_tilt, R0, rho25, s0) > exact_var_profile(psi_flat, R0, rho25, s0)
    assert exact_var_profile(psi_tilt, R0, rho25, s0) > exact_var_profile(psi_pre, R0, rho25, s0)
    log("")

    # C. Horizon scaling: constant-X i.i.d. invariance vs time-varying X_t with horizon-specific theta_h
    log("C. Horizon scaling over fixed calendar span T_cal = 50 yr")
    # First verify that in constant-X i.i.d. prop:char_floor, quarterly vs 3-year aggregation gives
    # identical annualized loading MSE = p / T_cal (Merton 1980 sufficiency).
    rng_h = np.random.default_rng(20261225)
    T_cal = 50.0
    n_q = int(T_cal * 4)
    p_sim = 5
    n_rep = 20_000
    # Orthogonal unit-variance quarterly shocks: quarterly var = 0.25, annual var = 1
    dq = rng_h.normal(0.0, 0.5, size=(n_rep, n_q, p_sim))
    # Annualized estimator from quarterly data vs 3-year non-overlapping blocks (16 full blocks = 48 yr)
    n_q48 = 48 * 4
    est_q = np.mean(dq[:, :n_q48, :], axis=1) * 4.0
    d3y = dq[:, :n_q48, :].reshape(n_rep, 16, 12, p_sim).sum(axis=2)
    est_3y = np.mean(d3y, axis=1) / 3.0
    mse_q = float(np.mean(np.sum(est_q ** 2, axis=1)))
    mse_3y = float(np.mean(np.sum(est_3y ** 2, axis=1)))
    assert abs(mse_q - mse_3y) < 1e-12
    assert abs(mse_q - p_sim / 48.0) < 0.005
    log(f"   Constant-X i.i.d. check (p={p_sim}, 48 yr, 20k draws): annualized MSE = {mse_q:.5f} (quarterly) "
        f"vs {mse_3y:.5f} (3-yr blocks) vs exact p/T_cal = {p_sim/48.0:.5f} (horizon-invariant).")
    log("   Time-varying X_t with horizon-specific theta_h: non-overlapping h-year cross-sections")
    log("   yield T_eff = T_cal / h windows (per-horizon diffuse floor p * h / T_cal):")
    for p in (5, 10, 20):
        row = []
        for h in (0.25, 1.0, 3.0, 5.0):
            fl = p * h / T_cal
            row.append(f"h={h:4.2f}y: {fl:5.2f}")
        log(f"  p={p:2d}: " + " | ".join(row))
    log("  With time-varying characteristics and horizon-specific mappings theta_h, moving from")
    log("  quarterly (h=0.25 yr) to 3-year (h=3 yr) windows cuts non-overlapping observations 12x.")

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    out = OUT_DIR / "horizon_tilt.txt"
    out.write_text("\n".join(LINES) + "\n")
    print(f"\nWritten: {out}")


if __name__ == "__main__":
    main()
