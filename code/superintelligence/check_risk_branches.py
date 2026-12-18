"""Numerical review of Eq. (46) in the December 18, 2026 draft.

Run with python3 code/superintelligence/check_risk_branches.py. Only NumPy
is needed. No files are read or written. Restrict attention to increasing g.
The brackets below isolate the observed solutions in the paper's calibration.
They do not constitute an exhaustive root count or an economic stability test.
"""

from math import pi, sqrt

import numpy as np


SIGMA_0, TAU, LAMBDA = 0.15, 0.5, 0.08
DURATION = 0.96 / (1 - 0.96 * 0.85)
U = np.linspace(-5, 5, 5001)


def bisect(f, lo, hi):
    sign = np.sign(f(lo))
    assert sign * f(hi) < 0, (lo, hi)
    for _ in range(46):
        mid = (lo + hi) / 2
        if sign * f(mid) > 0:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def sigma_limit(phi):
    """At this return volatility min g' = 0, from Eq. (47)."""
    a = 1 - (1 - phi) * LAMBDA
    return 8 * TAU * sqrt(1 - phi) * a**1.5 / (3 * sqrt(3 * LAMBDA) * phi * DURATION)


def premium(u, phi, sigma):
    x = LAMBDA * ((u / sigma) ** 2 - 1)
    return sigma**2 / TAU * phi * x / (1 + (1 - phi) * x)


def gap(phi, sigma):
    """Find m_c from E[u] = 0, then return E[u^2] - sigma^2 and m_c.

    With increasing g, the density of u is the Gaussian density at g(u)
    times g'(u). This avoids inverting a steep response at a few shock nodes.
    For fixed sigma, increasing m_c increases u for every shock.
    """
    assert sigma <= sigma_limit(phi) + 1e-14
    den = 1 + (1 - phi) * LAMBDA * ((U / sigma) ** 2 - 1)
    gp = 1 + 2 * DURATION * phi * LAMBDA / TAU * U / den**2
    dc = premium(U, phi, sigma)
    g0 = U + DURATION * dc
    factor = gp * (U[1] - U[0]) / (sqrt(2 * pi) * SIGMA_0)
    mc = 0.0
    for _ in range(15):
        g = g0 - DURATION * mc
        w = factor * np.exp(-0.5 * (g / SIGMA_0) ** 2)
        mean = w @ U
        if abs(mean) < 1e-14:
            break
        mc -= mean / (w @ (U * g) * DURATION / SIGMA_0**2)
    assert abs(mean) < 1e-14 and abs(w.sum() - 1) < 1e-11
    assert abs(w @ dc - mc) < 1e-12
    return w @ (U**2) - sigma**2, mc


def check_in_shock_space(phi, sigma, mc):
    """Independent check by bisection on a uniform grid of Gaussian shocks."""
    z = np.linspace(-10, 10, 131073)
    eps = SIGMA_0 * z
    w = np.exp(-0.5 * z**2) * (z[1] - z[0]) / sqrt(2 * pi)
    lo, hi = np.full_like(z, -6.0), np.full_like(z, 6.0)
    for _ in range(56):
        u = (lo + hi) / 2
        below = u + DURATION * (premium(u, phi, sigma) - mc) < eps
        lo = np.where(below, u, lo)
        hi = np.where(below, hi, u)
    dc = premium(u, phi, sigma)
    assert np.max(np.abs(u + DURATION * (dc - mc) - eps)) < 1e-13
    residuals = [w @ u, w @ (u**2) - sigma**2, w @ dc - mc]
    assert max(map(abs, residuals)) < 1e-10, residuals
    return w @ (u**3) / sigma**3, w @ (u**4) / sigma**4 - 3


def turning_sigma(phi):
    """Local minimum of the centered variance gap on the two branches."""
    h = 1e-7
    return bisect(lambda s: gap(phi, s + h)[0] - gap(phi, s - h)[0],
                  0.17, sigma_limit(phi) - 2 * h)


def main():
    print("Adoption   Volatility      m_c         min g'     Skew   Excess kurtosis")
    for phi, lo, hi in [(0.80, .15, .17), (0.89, .15, .18),
                        (0.895, .17, .18), (0.895, .18, .186),
                        (0.896, .17, .179), (0.896, .179, .185)]:
        sigma = bisect(lambda s: gap(phi, s)[0], lo, hi)
        _, mc = gap(phi, sigma)
        skew, kurt = check_in_shock_space(phi, sigma, mc)
        print(f"{phi:7.3%}    {sigma:10.6%}   {mc:+.9f}   "
              f"{1 - sigma / sigma_limit(phi):.6f}  {skew:7.3f}   {kurt:7.3f}")

    edge = bisect(lambda p: gap(p, sigma_limit(p))[0], .89, .896)
    turn = bisect(lambda p: gap(p, turning_sigma(p))[0], .895, .897)
    s = turning_sigma(turn)
    print(f"Upper branch reaches min g' = 0 at adoption {edge:.6%}.")
    print(f"Branches meet near adoption {turn:.6%}, volatility {s:.6%}, "
          f"min g' = {1 - s / sigma_limit(turn):.6f}.")


if __name__ == "__main__":
    main()
