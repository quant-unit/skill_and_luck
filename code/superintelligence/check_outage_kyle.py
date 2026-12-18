#!/usr/bin/env python3
"""
A provider outage as a perturbation of prop:kyle_mono (Cheng, Lin & Zhao 2025 full read, 2026-12-19,
LOG entry 28; not in the tex).

Cheng, Lin & Zhao find that during eight ChatGPT outages in 2023, U.S. trading volume, short-run price
impact, return variance and bid-ask spreads fall. Read through prop:kyle_mono (sec5_reflexivity.tex), an
outage removes some of the N informed managers for its duration. From eq:kyle_eq and eq:kyle_r2:
  informed order-flow variance  Var(beta_K sum_j y_j) = sigma_u^2 [1 + (N-1) rho_y]   (rises in N)
  price informativeness         R^2 = N a / [2 + (N-1) rho_y]                         (rises in N)
  price variance                Var(P) = R^2 sigma_s^2                                 (rises in N)
  price impact                  lambda_K = a sqrt(N) sigma_y / (sigma_u [2 + (N-1) rho_y])
lambda_K is hump-shaped in N with its peak at N* = (2 - rho_y)/rho_y, so removing informed managers lowers
lambda_K only if N < N*. Volume, informativeness and price variance fall for every N.

Checks: Monte Carlo of the equilibrium strategies (market maker's regression of s on Q gives lambda_K;
R^2 and informed order-flow variance), and the location of the peak of lambda_K on a fine grid.

Output: data/superintelligence/results/outage_kyle.txt
NumPy only. Fixed seed.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
OUT_DIR = ROOT / "data" / "superintelligence" / "results"
LINES: list[str] = []


def log(msg: str = "") -> None:
    LINES.append(msg)
    print(msg)


def params(rho_y, a, sigma_y=1.0):
    """Signal variances from (rho_y, a) with sigma_y = 1: a = s2, rho_y = s2 + c2."""
    s2 = a * sigma_y ** 2
    c2 = rho_y * sigma_y ** 2 - s2
    e2 = sigma_y ** 2 - s2 - c2
    assert c2 >= -1e-12 and e2 >= -1e-12
    return s2, max(c2, 0.0), max(e2, 0.0)


def closed(N, rho_y, a, sigma_u=1.0, sigma_y=1.0):
    lam = a * np.sqrt(N) * sigma_y / (sigma_u * (2 + (N - 1) * rho_y))
    beta = sigma_u / (np.sqrt(N) * sigma_y)
    r2 = N * a / (2 + (N - 1) * rho_y)
    inf_var = sigma_u ** 2 * (1 + (N - 1) * rho_y)
    q_var = inf_var + sigma_u ** 2
    return dict(lam=lam, beta=beta, r2=r2, inf_var=inf_var, q_sd=np.sqrt(q_var))


def simulate(rng, N, rho_y, a, T=400_000):
    s2, c2, e2 = params(rho_y, a)
    s = rng.normal(0, np.sqrt(s2), T)
    c = rng.normal(0, np.sqrt(c2), T)
    eps = rng.normal(0, np.sqrt(e2), (T, N))
    y = s[:, None] + c[:, None] + eps
    k = closed(N, rho_y, a)
    informed = k["beta"] * y.sum(1)
    Q = informed + rng.normal(0, 1.0, T)
    lam_hat = np.cov(s, Q)[0, 1] / Q.var()
    r2_hat = (lam_hat * Q).var() / s2
    return lam_hat, r2_hat, informed.var()


def main() -> None:
    rng = np.random.default_rng(28)
    a = 0.2   # individual signal informativeness (Var(s)/Var(y))
    log("A provider outage in the Kyle-monoculture model (prop:kyle_mono)")
    log("=" * 88)
    log("sigma_s^2 + sigma_c^2 + sigma_eps^2 = sigma_y^2 = 1, sigma_u = 1, a = 0.2.")
    log("")

    log("Checks (simulated equilibrium strategies, 400,000 draws)")
    for N, rho in ((3, 0.5), (10, 0.8), (25, 0.3)):
        k = closed(N, rho, a)
        lam_hat, r2_hat, iv_hat = simulate(rng, N, rho, a)
        log(f"  N = {N:2d}, rho_y = {rho}: lambda {k['lam']:.4f} vs {lam_hat:.4f}; R^2 {k['r2']:.4f} vs {r2_hat:.4f}; "
            f"informed var {k['inf_var']:.3f} vs {iv_hat:.3f}")
        assert abs(lam_hat / k["lam"] - 1) < 0.02 and abs(r2_hat - k["r2"]) < 0.01 and abs(iv_hat / k["inf_var"] - 1) < 0.02
    for rho in (0.25, 0.5, 0.8):
        grid = np.linspace(1, 50, 490_001)
        peak = grid[np.argmax(closed(grid, rho, a)["lam"])]
        log(f"  rho_y = {rho}: grid peak of lambda_K at N = {peak:.3f}; (2 - rho_y)/rho_y = {(2 - rho) / rho:.3f}")
        assert abs(peak - (2 - rho) / rho) < 1e-3
    log("")

    log("A. An outage removes 10% of informed managers: percentage changes")
    log(f"  {'rho_y':>5s} {'N':>4s} {'N*':>5s} | {'informed order var':>18s} {'order-flow SD':>13s} "
        f"{'R^2, Var(P)':>11s} {'lambda_K':>9s}")
    for rho in (0.25, 0.5, 0.8):
        for N in (2, 5, 20, 100):
            k0, k1 = closed(N, rho, a), closed(0.9 * N, rho, a)
            def pct(key):
                return 100 * (k1[key] / k0[key] - 1)
            log(f"  {rho:5.2f} {N:4d} {(2 - rho) / rho:5.2f} | {pct('inf_var'):17.1f}% {pct('q_sd'):12.1f}% "
                f"{pct('r2'):10.1f}% {pct('lam'):8.1f}%")
    log("  (Var(P) = R^2 sigma_s^2 moves with R^2. The continuous N is a device for a 10% cut.)")
    log("")
    log("Reading")
    log("  - Lower volume, lower return variance and lower informativeness during an outage are what the model")
    log("    predicts for any N.")
    log("  - Lower price impact is predicted only if N < N* = (2 - rho_y)/rho_y: few informed managers or weakly")
    log("    correlated signals. Since Pi_inf = lambda_K sigma_u^2, above N* fewer competitors means higher informed")
    log("    profits and a higher lambda_K: with many informed managers sharing a model, an outage raises lambda_K.")
    log("  - The paper's price impact is a realized per-trade 5-minute measure, which also falls when the share of")
    log("    uninformed trades rises; it is not lambda_K. The observed fall is therefore no test of N against N*.")
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    out = OUT_DIR / "outage_kyle.txt"
    out.write_text("\n".join(LINES) + "\n")
    print(f"\nWritten: {out}")


if __name__ == "__main__":
    main()
