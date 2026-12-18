#!/usr/bin/env python3
"""
What fund-alpha comovement can and cannot detect (Chen, Sialm & Xu 2026 full read, 2026-12-19,
LOG entry 26; not in the tex).

Chen, Sialm & Xu find that monthly alphas of AI hedge funds (rolling 24-month loadings on the
Fung-Hsieh seven factors or the AQR factors) have an average pairwise correlation of 0.021 within an
HFR strategy, against 0.124 for non-AI funds (0.077 vs 0.110 with AQR alphas).

Model. Mean-variance funds hold active positions a_i = tau Sigma^{-1}(e_i - e_bar), where e_i is fund i's
drift error and e_bar the consensus error in prices. AI funds: e_i = c + u_i (u_i independent, covariance
Psi). Consensus: e_bar = phi c + (1 - phi) e_H. Write d = c - e_bar = (1 - phi)(c - e_H), the AI funds'
common departure from the consensus. Benchmark factors are portfolios F (n x k); a fund's alpha is the
residual of its active return on the factor returns. With P = Sigma^{-1} - F (F' Sigma F)^{-1} F' (so that
P Sigma P = P), residual positions are tau P (d + u_i) and, in expectation over u,
    corr(alpha_i, alpha_j) = d' P d / (d' P d + tr(P Psi)).
Consequences:
  (1) Only the departure d counts. A common error that the consensus shares (c = e_H part) is in prices,
      not in positions, and creates no alpha comovement however large rho = |c|^2/(|c|^2 + psi) is.
  (2) phi -> 1 gives d -> 0: a full monoculture is invisible.
  (3) The part of d spanned by the benchmark factors is removed by P: errors proportional to betas under
      a market factor; under multi-factor benchmarks every common tilt along a factor.
  (4) A uniform error e*1 held by AI funds alone becomes the tilt Sigma^{-1} 1 (global minimum variance,
      a low-risk tilt). Under a market factor it is visible only through dispersion in betas; a
      low-risk ("Defensive") factor absorbs it. A uniform error shared with the consensus is case (1).

Output: data/superintelligence/results/alpha_comovement.txt
NumPy only. Fixed seed.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
OUT_DIR = ROOT / "data" / "superintelligence" / "results"
LINES: list[str] = []
N = 200       # assets
TAU = 0.5


def log(msg: str = "") -> None:
    LINES.append(msg)
    print(msg)


def market(rng):
    """One-factor covariance (monthly), dispersed betas, value weights."""
    beta = rng.uniform(0.4, 1.6, N)
    Sigma = 0.0020 * np.outer(beta, beta) + np.diag(rng.uniform(0.002, 0.008, N))
    m = rng.uniform(0.5, 1.5, N)
    m /= m.sum()
    return Sigma, m


def projector(Sigma, F):
    Si = np.linalg.inv(Sigma)
    if F is None:
        return Si
    G = F.T @ Sigma @ F
    return Si - F @ np.linalg.solve(G, F.T)


def corr_closed(d, P, Psi):
    q = d @ P @ d
    return q / (q + np.trace(P @ Psi))


def corr_mc(rng, d, Sigma, F, Psi_sd, n_funds=12, T=6000):
    """Simulated funds and returns; alphas = OLS residuals of active returns on factor returns."""
    Si = np.linalg.inv(Sigma)
    L = np.linalg.cholesky(Sigma)
    R = (L @ rng.standard_normal((N, T))).T                 # demeaned returns suffice for correlations
    A = np.array([TAU * Si @ (d + Psi_sd * rng.standard_normal(N)) for _ in range(n_funds)])
    act = R @ A.T                                            # T x funds
    if F is not None:
        X = R @ F
        X = np.column_stack([np.ones(T), X])
        act = act - X @ np.linalg.lstsq(X, act, rcond=None)[0]
    C = np.corrcoef(act.T)
    return C[np.triu_indices(n_funds, 1)].mean()


def main() -> None:
    rng = np.random.default_rng(26)
    Sigma, m = market(rng)
    beta = Sigma @ m / (m @ Sigma @ m)
    gmv = np.linalg.solve(Sigma, np.ones(N))
    F_mkt = m[:, None]
    F_mkt_def = np.column_stack([m, gmv / gmv.sum()])
    Si = np.linalg.inv(Sigma)
    sig2 = 1e-6 * N                                          # total error variance scale (|e|^2 in Sigma^{-1} units)

    def scaled(v, target):
        return v * np.sqrt(target / (v @ Si @ v))

    log("Fund-alpha comovement and shared errors")
    log("=" * 88)
    log(f"{N} assets, one-factor covariance with betas 0.4-1.6; positions tau Sigma^-1 (e_i - e_bar).")
    log("corr(alpha_i, alpha_j) = d'Pd/(d'Pd + tr(P Psi)), d = (1 - phi)(c - e_H) = common departure from consensus.")
    log("")

    # Checks: closed form vs Monte Carlo, P Sigma P = P
    log("Checks (closed form vs simulated funds and returns, 12 funds, 6,000 months)")
    psi_sd = np.sqrt(0.5 * sig2 / np.trace(Si))             # Psi = psi_sd^2 I with tr(Si Psi) = 0.5 sig2
    Psi = psi_sd ** 2 * np.eye(N)
    for F, name in ((None, "no factor"), (F_mkt, "market"), (F_mkt_def, "market + low-risk")):
        P = projector(Sigma, F)
        assert np.allclose(P @ Sigma @ P, P, atol=1e-6 * np.abs(P).max())
        d = scaled(rng.standard_normal(N), 0.3 * sig2)
        cf, mc = corr_closed(d, P, Psi), corr_mc(rng, d, Sigma, F, psi_sd)
        log(f"  {name:>18s}: closed form {cf:.3f}, simulation {mc:.3f}")
        assert abs(cf - mc) < 0.03
    log("  P Sigma P = P holds for every benchmark.")
    log("")

    log("A. Blind spots (12 AI funds, phi = 0.01, idiosyncratic error psi = 0.5, common error |c|^2 = 0.5)")
    P0, P1, P2 = projector(Sigma, None), projector(Sigma, F_mkt), projector(Sigma, F_mkt_def)
    phi = 0.01
    cases = []
    eH_zero = np.zeros(N)
    c_rand = scaled(rng.standard_normal(N), 0.5 * sig2)
    cases.append(("AI-only common error, generic direction", c_rand, eH_zero))
    cases.append(("common error fully shared with consensus", c_rand, c_rand))
    c_beta = scaled(beta.copy(), 0.5 * sig2)
    cases.append(("AI-only error proportional to beta", c_beta, eH_zero))
    c_unif = scaled(np.ones(N), 0.5 * sig2)
    cases.append(("AI-only uniform error e*1", c_unif, eH_zero))
    cases.append(("uniform error shared with consensus", c_unif, c_unif))
    log(f"  {'case':>42s} {'no factor':>10s} {'market':>8s} {'mkt + low-risk':>15s}")
    for name, c, eH in cases:
        d = (1 - phi) * (c - eH)
        vals = [corr_closed(d, P, Psi) for P in (P0, P1, P2)]
        log(f"  {name:>42s} {vals[0]:10.3f} {vals[1]:8.3f} {vals[2]:15.3f}")
    log("")

    log("B. Alpha correlation implied by the common-error share rho and the share s of the common error that")
    log("   the consensus also carries (isotropic errors, no factor, phi = 0.01; c = k + c_AI, e_H = k, |k|^2 = s|c|^2)")
    shares = (0.0, 0.5, 0.9, 0.98, 1.0)
    log("  " + f"{'rho':>5s} | " + " ".join(f"s = {s:<5.2f}" for s in shares))
    for rho in (0.2, 0.5, 0.8):
        row = []
        for s in shares:
            q = (1 - phi) ** 2 * (1 - s) * rho
            row.append(q / (q + (1 - rho)))
        log("  " + f"{rho:5.2f} | " + " ".join(f"{v:9.3f}" for v in row))
    log("  Observed: 0.021 (AI, FH alpha), 0.077 (AI, AQR alpha), 0.124 / 0.110 (non-AI).")
    log("  Matching 0.021 without trading noise or factor absorption needs s = "
        + ", ".join(f"{1 - 0.021 * (1 - r) / ((1 - 0.021) * (1 - phi) ** 2 * r):.2f} at rho = {r}" for r in (0.2, 0.5, 0.8))
        + ";")
    log("  trading noise, different instruments and the factor adjustment all lower the alpha correlation,")
    log("  so a lower s suffices in practice.")
    log("")

    log("C. Adoption: the departure shrinks with (1 - phi) (rho = 0.5, s = 0)")
    log("  " + "  ".join(f"phi = {p:.2f}: {((1 - p) ** 2 * 0.5) / ((1 - p) ** 2 * 0.5 + 0.5):.3f}" for p in (0.01, 0.5, 0.9, 0.99)))
    log("")
    log("Reading")
    log("  - Alpha comovement measures the AI funds' common departure from the consensus outside the span of")
    log("    the benchmark factors, relative to their idiosyncratic errors. It does not measure rho: a large")
    log("    common error that the consensus shares (for example from shared history, prop:char_floor) is in")
    log("    prices and creates no comovement. So Chen-Sialm-Xu's 0.021 and the rho of 0.5-0.8 from Kim and")
    log("    Goel are not in conflict, quite apart from the different models.")
    log("  - Errors spanned by the benchmark factors are removed: proportional to betas under CAPM; along")
    log("    trend, momentum, carry, value and defensive factors under the AQR model. A uniform error held by")
    log("    AI funds alone is a low-risk tilt that a defensive factor absorbs; one shared with the consensus")
    log("    creates no positions at all.")
    log("  - As phi -> 1 the departure vanishes: alpha comovement cannot see the monoculture it is meant to detect.")
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    out = OUT_DIR / "alpha_comovement.txt"
    out.write_text("\n".join(LINES) + "\n")
    print(f"\nWritten: {out}")


if __name__ == "__main__":
    main()
