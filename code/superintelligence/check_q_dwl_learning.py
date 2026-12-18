#!/usr/bin/env python3
"""
prop:q_dwl with a firm that learns from its own information as well as from the price
(Huang & You 2026 full read, 2026-12-18, LOG entry 23; not in the tex).

prop:q_dwl (sec6_market.tex): the firm invests on the market-implied q_hat = q + x, where
x = q e Pi/(1 - e Pi) is the price error from a uniform shared growth error e, and loses
DWL = x^2/(2 phi_q) per unit of capital. That is full reliance on the price (lambda = 1).

Extension. The firm also has its own signal s = q + w, w ~ (0, sigma_w^2), and knows the size (not the
sign) of price errors, sigma_x^2 = E[x^2]. It invests on q_f = lambda q_hat + (1 - lambda) s.
Expected loss per unit of capital:
    L(lambda) = [lambda^2 sigma_x^2 + (1-lambda)^2 sigma_w^2 + 2 lambda (1-lambda) cov(x, w)] / (2 phi_q).
With cov(x, w) = 0:
    lambda* = sigma_w^2/(sigma_x^2 + sigma_w^2),
    L*      = [sigma_x^2 sigma_w^2/(sigma_x^2 + sigma_w^2)] / (2 phi_q)  <  min(sigma_x^2, sigma_w^2)/(2 phi_q).
So (i) lambda = 1 gives eq:q_dwl; (ii) rational reliance caps the loss at the firm's own-information loss
sigma_w^2/(2 phi_q), whatever the duration; (iii) noisier prices lower lambda* (lower investment-q
sensitivity, the Huang-You pattern) and still raise L*; (iv) if the firm's own error is the price error
(w = x: the firm runs the model that prices its shares), L = sigma_x^2/(2 phi_q) for every lambda, so
eq:q_dwl applies in full (the tex's closing sentence). With w = kappa x + v the cap weakens as kappa -> 1.

Output: data/superintelligence/results/q_dwl_learning.txt
NumPy only. Fixed seed.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
OUT_DIR = ROOT / "data" / "superintelligence" / "results"
LINES: list[str] = []
PHI = 10.0   # phi_q in the tex example
Q = 1.0      # q_k = 1 in the tex example


def log(msg: str = "") -> None:
    LINES.append(msg)
    print(msg)


def loss(lam, sx2, sw2, cxw=0.0, phi=PHI):
    return (lam ** 2 * sx2 + (1 - lam) ** 2 * sw2 + 2 * lam * (1 - lam) * cxw) / (2 * phi)


def lam_star(sx2, sw2, cxw=0.0, clip=False):
    """Minimiser of L(lambda); unconstrained unless clip (lambda in [0, 1])."""
    den = sx2 + sw2 - 2 * cxw
    if den <= 0:
        return 1.0
    lam = (sw2 - cxw) / den
    return min(1.0, max(0.0, lam)) if clip else lam


def price_error(Pi, e=0.01, q=Q):
    return q * e * Pi / (1 - e * Pi)


def checks(rng) -> None:
    log("Checks")
    # eq:q_dwl reproduced at lambda = 1 (tex numbers: 6.2, 55.6, 500 bp; 80% of capital)
    for Pi, bp in ((10, 6.17), (25, 55.6), (50, 500.0), (80, 8000.0)):
        x = price_error(Pi)
        assert abs(1e4 * loss(1.0, x * x, 0.04) - bp) / bp < 1e-3, (Pi, 1e4 * loss(1.0, x * x, 0.04))
    log("  lambda = 1 reproduces the tex: 6.2 / 55.6 / 500 bp and 80% of capital at Pi = 10 / 25 / 50 / 80.")
    # Monte Carlo of the expected loss and of lambda*
    n = 400_000
    for sx, sw, rho in ((0.33, 0.2, 0.0), (1.0, 0.2, 0.0), (0.5, 0.3, 0.6)):
        x = sx * rng.standard_normal(n)
        w = rho * sw / sx * x + np.sqrt(sw ** 2 * (1 - rho ** 2)) * rng.standard_normal(n)
        cxw = rho * sx * sw
        for lam in (0.0, 0.3, lam_star(sx * sx, sw * sw, cxw), 1.0):
            mc = np.mean((lam * x + (1 - lam) * w) ** 2) / (2 * PHI)
            assert abs(mc / loss(lam, sx * sx, sw * sw, cxw) - 1) < 0.01
        grid = np.linspace(-3, 1, 8001)
        best = grid[np.argmin(loss(grid, sx * sx, sw * sw, cxw))]
        assert abs(best - lam_star(sx * sx, sw * sw, cxw)) < 1e-3
    # correlated own information: closed form of the unconstrained optimum
    for kappa in (0.0, 0.25, 0.5, 0.9):
        sx2, sv2 = 1.0, 0.04
        sw2, cxw = kappa ** 2 * sx2 + sv2, kappa * sx2
        ls = lam_star(sx2, sw2, cxw)
        assert abs(loss(ls, sx2, sw2, cxw) - sx2 * sv2 / ((1 - kappa) ** 2 * sx2 + sv2) / (2 * PHI)) < 1e-15
    log("  expected loss formula = Monte Carlo (400k draws, within 1%), including correlated errors;")
    log("  lambda* = grid minimiser; with w = kappa x + v the optimum loss equals")
    log("  sigma_x^2 sigma_v^2/((1 - kappa)^2 sigma_x^2 + sigma_v^2)/(2 phi).")
    # cap, monotonicity, same-model case
    sw2 = 0.04
    sx2s = np.linspace(0.001, 20.0, 4000)
    Ls = np.array([loss(lam_star(s, sw2), s, sw2) for s in sx2s])
    lams = np.array([lam_star(s, sw2) for s in sx2s])
    assert np.all(Ls < min(sw2, 1e9) / (2 * PHI)) and np.all(np.diff(Ls) > 0) and np.all(np.diff(lams) < 0)
    for s in (0.1, 1.0, 10.0):
        for lam in (0.0, 0.4, 1.0):
            assert abs(loss(lam, s, s, s) - s / (2 * PHI)) < 1e-15   # w = x
    log("  L* < sigma_w^2/(2 phi) and rises with sigma_x^2 while lambda* falls; with w = x the loss is")
    log("  sigma_x^2/(2 phi) for every lambda.")
    log("")


def main() -> None:
    rng = np.random.default_rng(23)
    log("prop:q_dwl with a firm that also uses its own information")
    log("=" * 84)
    log("Tex example: q = 1, phi_q = 10, uniform shared growth error e = 1 pp; price error x = q e Pi/(1 - e Pi).")
    log("The firm knows the size of price errors (sigma_x = x) and has its own signal with error sd sigma_w.")
    log("")
    checks(rng)
    log("A. Loss per unit of capital (bp): full reliance (eq:q_dwl) vs optimal reliance lambda*")
    log(f"  {'Pi':>4s} {'x':>6s} {'lambda=1':>9s} | " + " | ".join(f"sigma_w={sw:.1f}: lam*  L*" for sw in (0.1, 0.2, 0.4)))
    for Pi in (10, 25, 50, 80):
        x = price_error(Pi)
        cells = []
        for sw in (0.1, 0.2, 0.4):
            ls = lam_star(x * x, sw * sw)
            cells.append(f"{ls:16.3f} {1e4 * loss(ls, x * x, sw * sw):5.1f}")
        log(f"  {Pi:4d} {x:6.3f} {1e4 * loss(1.0, x * x, 0.0):9.1f} | " + " | ".join(cells))
    log("  cap sigma_w^2/(2 phi): " + ", ".join(f"sigma_w = {sw:.1f}: {1e4 * sw * sw / (2 * PHI):.1f} bp" for sw in (0.1, 0.2, 0.4)))
    log("")
    log("B. Own information correlated with the price error, w = kappa x + v (Pi = 50, sigma_v = 0.2)")
    log("  Unconstrained: the firm may lean against the price (lambda < 0) to net out the shared part;")
    log("  [0, 1]: the firm only shrinks toward its own signal.")
    log(f"  {'kappa':>6s} {'lambda*':>8s} {'L* (bp)':>8s} {'lambda in [0,1]':>16s} {'L (bp)':>7s} {'lambda=1 (bp)':>14s}")
    x = price_error(50)
    for kappa in (0.0, 0.25, 0.5, 0.75, 0.9, 1.0):
        sw2 = kappa ** 2 * x * x + 0.04
        cxw = kappa * x * x
        ls = lam_star(x * x, sw2, cxw)
        lc = lam_star(x * x, sw2, cxw, clip=True)
        log(f"  {kappa:6.2f} {ls:8.3f} {1e4 * loss(ls, x * x, sw2, cxw):8.1f} {lc:16.3f} "
            f"{1e4 * loss(lc, x * x, sw2, cxw):7.1f} {1e4 * loss(1.0, x * x, sw2, cxw):14.1f}")
    log("")
    log("Reading")
    log("  - eq:q_dwl is the full-reliance case. A firm that knows how noisy prices are and has independent")
    log("    information of its own puts weight lambda* < 1 on the price; its loss is capped at its own-")
    log("    information loss sigma_w^2/(2 phi_q), so the duration amplification of eq:q_dwl (500 bp at")
    log("    Pi = 50, 80% of capital at Pi = 80) is an upper bound.")
    log("  - Noisier prices lower lambda* (lower investment-q sensitivity, as Huang & You find) and still")
    log("    raise the loss: lower sensitivity is a symptom of lost price information, not evidence that the")
    log("    loss fell.")
    log("  - The cap needs the firm's own information to be independent of the price error. With own error")
    log("    w = kappa x + v the cap becomes sigma_v^2/((1 - kappa)^2 2 phi_q), even for a firm that knows")
    log("    kappa and leans against the price; one that only shrinks toward its own signal loses more. If")
    log("    the firm runs the model that prices its shares (kappa = 1), eq:q_dwl applies in full.")
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    out = OUT_DIR / "q_dwl_learning.txt"
    out.write_text("\n".join(LINES) + "\n")
    print(f"\nWritten: {out}")


if __name__ == "__main__":
    main()
