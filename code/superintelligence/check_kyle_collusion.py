#!/usr/bin/env python3
"""
Static collusion benchmark in the Kyle-monoculture model (prop:kyle_mono, sec5_reflexivity.tex),
stage 1 of the Dou-Goldstein-Ji (2025) conjecture (drafted 2026-12-18, LOG entry 16; not in the tex).

Model (as prop:kyle_mono): N risk-neutral managers, signals y_j = s + c + eps_j,
sigma_y^2 = sigma_s^2 + sigma_c^2 + sigma_eps^2, a = sigma_s^2 / sigma_y^2 (E[s|y_j] = a y_j),
rho_y = (sigma_s^2 + sigma_c^2) / sigma_y^2. Noise trading u ~ N(0, sigma_u^2). Linear strategies
q_j = beta y_j; competitive risk-neutral market maker, P = lambda Q, Q = sum_j q_j + u.

Write m = (N-1) rho_y, R = 1 + m, D = 2 + m.
  Nash (prop:kyle_mono):  lambda beta = a / D,      lambda_K = a sqrt(N) sigma_y / (sigma_u D).
  Tacit cartel:           lambda beta = a / (2R),   lambda_C = a sqrt(N) sigma_y / (2 sigma_u sqrt(R)).
     Each manager still trades on its own signal (no communication); the common beta maximizes
     joint profit taking lambda as given (the Kyle-monopolist analogue: no commitment), and the
     market maker's lambda is consistent with beta.
  In both, total informed profit = lambda sigma_u^2 and price informativeness R^2 = N lambda beta.
  One-shot deviation by one manager against the cartel at lambda_C:
     lambda_C beta_d = a D / (4R).
  With x = D / (2 sqrt(R)) >= 1 (x = 1 iff rho_y = 0):
     pi_N / pi_C = 1 / x,   pi_d / pi_C = x^2.
  Perfect-monitoring grim trigger (Friedman): collusion is sustainable iff
     delta >= delta* = (pi_d - pi_C) / (pi_d - pi_N) = x (x + 1) / (x^2 + x + 1) = 1 - 1/(x^2 + x + 1).
  Everything depends on (N, rho_y) only through m = (N-1) rho_y: a market of N managers with signal
  correlation rho_y has the collusion incentives of N_eff = 1 + (N-1) rho_y managers sharing one signal.

General symmetric signals (added after reading Foster-Viswanathan 1996): everything above holds for
any exchangeable signals with Var(y_j) = sigma_y^2, Corr(y_i, y_j) = rho, Cov(y_j, v) = b sigma_y^2
(a -> b). In prop:kyle_mono's structure rho_y >= a > 0, so rho_y -> 0 is degenerate (signals carry
no information); in Foster-Viswanathan's structure (v = sum of the signals) rho = 0 is a genuine
case with x = 1. Total cartel profit = (sigma_u / 2) sd(E[v | all signals]): the tacit cartel,
without communication, earns exactly what one informed monopolist seeing all N signals would earn.

Monitoring noise (the first half of the conjecture): the part of the others' orders that manager j
cannot predict from y_j has variance beta^2 (N-1) sigma_y^2 (1 - rho_y)(1 + (N-1) rho_y); it adds to
noise trading sigma_u^2 in the price a colluder uses to monitor.

Output: data/superintelligence/results/kyle_collusion.txt
NumPy only. Fixed seed.
"""

from __future__ import annotations

import math
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
OUT_DIR = ROOT / "data" / "superintelligence" / "results"
OUT_DIR.mkdir(parents=True, exist_ok=True)

LINES: list[str] = []


def log(msg: str = "") -> None:
    LINES.append(msg)
    print(msg)


def params(sc2: float, se2: float, ss2: float = 1.0) -> tuple[float, float, float]:
    vy = ss2 + sc2 + se2
    return vy, ss2 / vy, (ss2 + sc2) / vy  # sigma_y^2, a, rho_y


def solve(N: int, sc2: float, se2: float, su2: float = 1.0) -> dict[str, float]:
    vy, a, ry = params(sc2, se2)
    return solve_general(N, vy, a, ry, su2)


def solve_general(N: int, vy: float, a: float, ry: float, su2: float = 1.0) -> dict[str, float]:
    """Exchangeable signals: Var(y) = vy, Corr = ry, Cov(y, v) = a vy."""
    m = (N - 1) * ry
    R, D = 1.0 + m, 2.0 + m
    lam_K = a * math.sqrt(N * vy) / (math.sqrt(su2) * D)
    lam_C = a * math.sqrt(N * vy) / (2.0 * math.sqrt(su2) * math.sqrt(R))
    beta_K = a / (D * lam_K)
    beta_C = a / (2.0 * R * lam_C)
    beta_d = a * D / (4.0 * R * lam_C)

    def pi(beta_own: float, beta_oth: float, lam: float) -> float:
        # E[q_j (s - lam (q_j + beta_oth sum_{l != j} y_l + u))]
        return vy * (beta_own * a - lam * beta_own ** 2 - lam * beta_own * beta_oth * (N - 1) * ry)

    x = D / (2.0 * math.sqrt(R))
    mon_noise = beta_C ** 2 * (N - 1) * vy * (1.0 - ry) * (1.0 + (N - 1) * ry)
    return dict(vy=vy, a=a, ry=ry, m=m, R=R, D=D, lam_K=lam_K, lam_C=lam_C, beta_K=beta_K,
                beta_C=beta_C, beta_d=beta_d, pi_N=pi(beta_K, beta_K, lam_K), pi_C=pi(beta_C, beta_C, lam_C),
                pi_d=pi(beta_d, beta_C, lam_C), x=x, delta=x * (x + 1.0) / (x * x + x + 1.0),
                r2_N=N * lam_K * beta_K, r2_C=N * lam_C * beta_C, mon_share=mon_noise / (mon_noise + su2),
                su2=su2, N=N)


def checks(rng: np.random.Generator) -> None:
    log("Checks")
    for N, sc2, se2 in ((2, 0.25, 0.01), (5, 0.125, 0.135), (9, 0.0, 1.0), (3, 0.0, 0.0)):
        r = solve(N, sc2, se2)
        vy, a, ry, su2 = r["vy"], r["a"], r["ry"], r["su2"]
        # closed-form profit identities
        assert abs(r["pi_N"] - r["lam_K"] * su2 / N) < 1e-12 and abs(r["pi_C"] - r["lam_C"] * su2 / N) < 1e-12
        assert abs(r["pi_N"] / r["pi_C"] - 1.0 / r["x"]) < 1e-12 and abs(r["pi_d"] / r["pi_C"] - r["x"] ** 2) < 1e-12
        # tacit cartel = informed monopolist seeing all N signals: N pi_C = (sigma_u/2) sd(E[s | ybar])
        sd_post = 1.0 / math.sqrt(1.0 + sc2 + se2 / N)
        assert abs(N * r["pi_C"] - 0.5 * math.sqrt(su2) * sd_post) < 1e-12
        dstar = (r["pi_d"] - r["pi_C"]) / (r["pi_d"] - r["pi_N"]) if r["x"] > 1 + 1e-12 else float("nan")
        if not math.isnan(dstar):
            assert abs(dstar - r["delta"]) < 1e-12
        # best responses on a grid
        grid = np.linspace(0.0, 4.0, 400_001) * max(r["beta_C"], r["beta_K"], r["beta_d"])
        own = lambda b, bo, lam: vy * (b * a - lam * b * b - lam * b * bo * (N - 1) * ry)
        bK = grid[np.argmax(own(grid, r["beta_K"], r["lam_K"]))]
        bd = grid[np.argmax(own(grid, r["beta_C"], r["lam_C"]))]
        joint = lambda b, lam: N * vy * (b * a - lam * b * b * (1 + (N - 1) * ry))
        bC = grid[np.argmax(joint(grid, r["lam_C"]))]
        tol = 2e-5 * grid[-1]
        assert abs(bK - r["beta_K"]) < tol and abs(bd - r["beta_d"]) < tol and abs(bC - r["beta_C"]) < tol
        # market-maker consistency: lambda = Cov(s, Q) / Var(Q)
        for lam, b in ((r["lam_K"], r["beta_K"]), (r["lam_C"], r["beta_C"])):
            cov = N * b * a * vy
            var = N * b * b * vy * (1 + (N - 1) * ry) + su2
            assert abs(lam - cov / var) < 1e-12
        # Monte Carlo profits
        reps = 400_000
        s = rng.standard_normal(reps)
        c = rng.standard_normal(reps) * math.sqrt(sc2)
        eps = rng.standard_normal((reps, N)) * math.sqrt(se2)
        y = (s + c)[:, None] + eps
        u = rng.standard_normal(reps) * math.sqrt(su2)
        out = []
        for label, b_own, b_oth, lam, ref in (("Nash", r["beta_K"], r["beta_K"], r["lam_K"], r["pi_N"]),
                                              ("cartel", r["beta_C"], r["beta_C"], r["lam_C"], r["pi_C"]),
                                              ("deviation", r["beta_d"], r["beta_C"], r["lam_C"], r["pi_d"])):
            q = np.full_like(y, b_oth) * y
            q[:, 0] = b_own * y[:, 0]
            P = lam * (q.sum(axis=1) + u)
            prof = float(np.mean(q[:, 0] * (s - P)))
            se = float(np.std(q[:, 0] * (s - P))) / math.sqrt(reps)
            assert abs(prof - ref) < 4.5 * se + 1e-9, (N, label, prof, ref, se)
            out.append(f"{label} {prof:.4f} vs {ref:.4f}")
        log(f"  N={N}, rho_y={ry:.3f}: Monte Carlo (400,000 draws) " + "; ".join(out))
    log("  Asserted: profit identities, delta* formula, best responses on a grid, lambda = Cov(s,Q)/Var(Q),")
    log("  cartel profit = monopolist seeing all N signals.")
    log("")


def fv_check(rng: np.random.Generator) -> None:
    """Foster-Viswanathan (1996) structure: M = 3 signals, v = sum of signals, Var(v) = 1."""
    log("Foster-Viswanathan (1996) structure, one period (M = 3, v = s_1 + s_2 + s_3, Var(v) = 1)")
    for label, lam0, om0 in (("independent", 1.0 / 3.0, 0.0), ("low correlation", 0.244445, 0.044444),
                             ("negative correlation", 0.777778, -0.222222)):
        M = 3
        vy, ry = lam0, om0 / lam0
        b = (lam0 + (M - 1) * om0) / lam0  # Cov(s_i, v) / Var(s_i)
        r = solve_general(M, vy, b, ry)
        # cartel total profit = (sigma_u / 2) sd(E[v | signals]); here E[v | signals] = v, sd 1
        assert abs(M * r["pi_C"] - 0.5) < 1e-5, (label, M * r["pi_C"])
        # Monte Carlo of Nash profit
        cov = np.full((M, M), om0) + np.eye(M) * (lam0 - om0)
        S = rng.multivariate_normal(np.zeros(M), cov, size=400_000)
        v = S.sum(axis=1)
        u = rng.standard_normal(400_000)
        q = r["beta_K"] * S
        prof = float(np.mean(q[:, 0] * (v - r["lam_K"] * (q.sum(axis=1) + u))))
        assert abs(prof / r["pi_N"] - 1.0) < 0.02, (label, prof, r["pi_N"])
        log(f"  {label:21s} rho = {ry:+.4f}: x = pi_C/pi_N = {r['x']:.4f}, total cartel profit "
            f"{M * r['pi_C']:.4f} = monopolist knowing v (0.5000); Nash MC {prof:.4f} vs {r['pi_N']:.4f}")
    log("  Independent pieces: Nash = cartel = monopolist (x = 1). Negative correlation also gives x > 1:")
    log("  then Nash traders under-trade relative to the cartel.")
    log("")


def main() -> None:
    rng = np.random.default_rng(20261218)
    log("Static collusion benchmark in the Kyle-monoculture model (sigma_s = sigma_u = 1)")
    log("=" * 84)
    log("")
    checks(rng)

    cases = [("independent errors (old 'diverse' column)", 0.0, 1.0),
             ("distinct models, rho = 0.5 (draft column)", 0.125, 0.135),
             ("shared model (monoculture column)", 0.25, 0.01),
             ("identical information (Dou et al. corner)", 0.0, 0.0)]
    log(f"{'signals':44s} {'N':>3s} {'rho_y':>6s} {'N_eff':>6s} {'x=pi_C/pi_N':>12s} {'pi_d/pi_C':>10s} "
        f"{'delta*':>7s} {'R2 Nash':>8s} {'R2 cartel':>10s} {'monitor':>8s}")
    log(f"{'':44s} {'':>3s} {'':>6s} {'':>6s} {'':>12s} {'':>10s} {'':>7s} {'':>8s} {'':>10s} {'noise':>8s}")
    for label, sc2, se2 in cases:
        for N in (2, 3, 5, 9):
            r = solve(N, sc2, se2)
            log(f"{label:44s} {N:3d} {r['ry']:6.3f} {1 + r['m']:6.2f} {r['x']:12.4f} {r['pi_d'] / r['pi_C']:10.4f} "
                f"{r['delta']:7.3f} {100 * r['r2_N']:7.1f}% {100 * r['r2_C']:9.1f}% {100 * r['mon_share']:7.1f}%")
        log("")
    log("Columns: N_eff = 1 + (N-1) rho_y; x = cartel/Nash profit; pi_d/pi_C = one-shot deviation gain;")
    log("delta* = critical discount factor for grim-trigger collusion under perfect monitoring;")
    log("R2 = price informativeness; monitor noise = share of others' unpredictable orders in the price")
    log("noise a colluder faces (vs noise trading), under the cartel strategy.")
    log("")
    # Limits
    r0 = solve(9, 0.0, 1e12)  # rho_y -> 0, but also a -> 0 in this structure
    assert abs(r0["x"] - 1.0) < 1e-6
    log("Limits: rho_y = 1 gives x = (N+1)/(2 sqrt(N)), the classic Kyle oligopoly-vs-monopoly ratio")
    log("(Holden-Subrahmanyam 1992, last auction; Admati-Pfleiderer 1988). rho = 0 gives x = 1, but in")
    log("prop:kyle_mono's structure rho_y >= a, so rho_y -> 0 forces a -> 0 (worthless signals). The")
    log("zero-gain point is genuine only in a Foster-Viswanathan (1996) structure, below.")
    log("")
    fv_check(rng)
    log("Reading")
    log("  - Gains from tacit collusion exist only through signal correlation: the price-impact externality")
    log("    a manager imposes on the others is proportional to rho_y. Monoculture raises the prize (x).")
    log("    The tacit cartel needs no communication: symmetric own-signal trading replicates the informed")
    log("    monopolist who sees all N signals.")
    log("  - Under perfect monitoring, the same rise makes collusion harder to sustain: delta* = 1 - 1/(x^2+x+1)")
    log("    increases with x, because the one-shot deviation gain (x^2) grows faster than the punishment loss.")
    log("    At rho_y = 1, delta* rises with N, matching Dou et al.'s finding that collusion weakens as I grows.")
    log("  - Monitoring works the other way: shared signals remove the unpredictable part of rivals' orders,")
    log("    so deviations are easier to see. With noisy monitoring (Green-Porter), the net effect of rho_y")
    log("    on sustainability is a race between these two forces; stage 2 needs that repeated game.")
    log("  - Diversity acts like fewer rivals for incentives (N_eff = 1 + (N-1) rho_y) but like more noise")
    log("    trading for monitoring.")

    out = OUT_DIR / "kyle_collusion.txt"
    out.write_text("\n".join(LINES) + "\n")
    print(f"\nWritten: {out}")


if __name__ == "__main__":
    main()
