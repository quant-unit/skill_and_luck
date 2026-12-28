#!/usr/bin/env python3
"""Numerical checks for output/pdf/flow_clearing/gap_speed_theorem.tex (numpy only, about a minute in all).

1 bound     Poisson-clock bound g_k(w0)/P(N_T>=k) of Step 2 against the closed form G_1 (constant gap)
2 lyapunov  drift inequality of Step 5 for random admissible (Theta, nu, market volatility)
3 demand    logit and probit passive demand: partial integrals and E[V^m_T/V^a_T] by truncation level

Run: python3 code/flow_clearing/check_gap_speed.py {bound|lyapunov|demand}
     ... demand {logit|probit} 3001 4200   (settings behind the table in the note)
"""
import math
import sys
import numpy as np

SIG = 0.16
trap = getattr(np, "trapezoid", None) or np.trapz


def ncdf(z):
    return 0.5 * math.erfc(-z / math.sqrt(2.0))


def solve(lo, up, u, dts):
    """Implicit steps (I - dt L)u_new = u, absorbing left end, u = 1 at the right end."""
    n = len(u)
    for dt in dts:
        a, c = -dt * lo[1:-1], -dt * up[1:-1]
        B, r = 1 - a - c, u[1:-1].copy()
        r[-1] -= c[-1]
        cp, rp = np.empty(n - 2), np.empty(n - 2)
        cp[0], rp[0] = c[0] / B[0], r[0] / B[0]
        for i in range(1, n - 2):
            m = B[i] - a[i] * cp[i - 1]
            cp[i], rp[i] = c[i] / m, (r[i] - a[i] * rp[i - 1]) / m
        s = rp
        for i in range(n - 4, -1, -1):
            s[i] -= cp[i] * s[i + 1]
        u[1:-1], u[0], u[-1] = s, 0.0, 1.0
    return u


def coeffs(theta, h):
    """Exponentially fitted generator 0.5 Theta^2 (u_yy - u_y) in the coordinate log w."""
    D = 0.5 * theta**2
    return D / h**2 * np.exp(h / 2), D / h**2 * np.exp(-h / 2)


def bound():
    T = 30.0
    y = np.linspace(-14, -1e-4, 2501)
    w = np.exp(y)
    for name, s in (("constant gap 6.4%", 0 * w + 0.064), ("gap 0.16 sqrt(w)", 0.16 * np.sqrt(w))):
        lo, up = coeffs((1 / w - 1) * s, y[1] - y[0])
        for k, frac in ((50, 0.75), (200, 0.85), (600, 0.90)):
            g = solve(lo, up, np.ones(len(y)), np.full(k, frac * T / k))   # g_k = (1 - L/lambda)^{-k} 1
            lam_T = k / frac
            logpmf = np.arange(k) * math.log(lam_T) - lam_T - np.array([math.lgamma(j + 1) for j in range(k)])
            tail = 1 - np.exp(logpmf).sum()
            out = [float(np.interp(math.log(x), y, g)) / tail for x in (0.1, 0.3)]
            print(f"{name}: k={k:3d}, bound at w0=10%,30%: {out[0]:.4f} {out[1]:.4f}")
        if "constant" in name:
            v = 0.064**2 * T
            for x in (0.1, 0.3):
                Y = -math.log(1 - x)
                print(f"   exact G_1({x}) = {ncdf((v/2+Y)/v**.5) - (1-x)*ncdf((v/2-Y)/v**.5):.4f}")


def demand_curve(kind, npts=400001):
    """Clearing w/(1-w) = eps(b)/(b/sig^2 - 1); returns y=-log w and Theta=(b-sig^2)/sig."""
    b = np.linspace(SIG**2 * (1 + 1e-7), 24.0 if kind == "logit" else 2.6, npts)
    if kind == "logit":                              # p(5%) = 0.6, slope 4.8 at 5%
        ell = np.logaddexp(0.0, math.log(1.5) + 20 * (b - 0.05))
    else:                                            # probit matched to the same level and slope at 5%
        beta = 4.8 / (math.exp(-0.2533471**2 / 2) / math.sqrt(2 * math.pi))
        z = 0.2533471 + beta * (b - 0.05)
        ell = -np.log(np.array([0.5 * math.erfc(t / math.sqrt(2)) for t in z]))
    y = np.logaddexp(0.0, np.log(b / SIG**2 - 1) + ell)
    return y, (b - SIG**2) / SIG


def demand(kinds=("logit", "probit"), n=3001, nt=350):
    for kind in kinds:
        yc, Th = demand_curve(kind)
        print(f"\n{kind}: partial integrals of dy/Theta^2 from w=50% down to w=e^-Y")
        for Y in (25, 50, 100, 200, 390):
            m = (yc >= math.log(2)) & (yc <= Y)
            print(f"   Y={Y:3d}: {trap(1 / Th[m]**2, yc[m]):7.3f}", end="")
        print()
        for Y in (25, 100, 390):
            y = -np.linspace(Y, 1e-3, n)
            lo, up = coeffs(np.interp(-y, yc, Th), y[1] - y[0])
            u = solve(lo, up, np.ones(len(y)), np.diff(np.r_[0, np.geomspace(1e-5, 30, nt)]))
            print(f"   n={n}, nt={nt}, survival to 30y above w=e^-{Y}: ", [round(float(np.interp(math.log(x), y, u)), 4) for x in (.05, .1, .3)])


def lyapunov():
    rng = np.random.default_rng(0)
    y = np.linspace(math.log(2), 40, 2_000_001)
    dy = y[1] - y[0]
    cell = np.floor(y - math.log(2)).astype(int)
    frac = (y - math.log(2)) % 1.0
    osc = np.where(frac < 0.5 ** np.minimum(cell + 1, 12), 0.2 ** np.minimum(cell + 1, 9), 25.0 + y**3)
    for name, Lam in (("linear gap", (0.32 * (1 - np.exp(-y)) / (1 + 2 * np.exp(-y)))**2),
                      ("Theta^2 = y", y.copy()), ("oscillating", osc), ("uniform gap (fails)", (np.exp(y) - 1)**2 * 0.064**2)):
        mass = np.bincount(cell, weights=2 / Lam) * dy
        rho = np.minimum(1.0, 1.0 / mass)[cell] * 2 / Lam
        e = np.exp(2 * (y - y[0]))
        psi1 = np.r_[0, np.cumsum(.5 * (rho[1:] * e[1:] + rho[:-1] * e[:-1])) * dy] / e
        psi = np.r_[0, np.cumsum(.5 * (psi1[1:] + psi1[:-1])) * dy]
        nubar, mbar, worst = 0.02, 0.2, -1e9
        C = 1 + (nubar + mbar**2 / 2) * 2 / (1 - math.exp(-2))
        for _ in range(40):
            th = np.sqrt(Lam) * rng.random(len(y))
            nu = nubar - rng.exponential(0.05, len(y))
            cross = mbar * th * (2 * rng.random(len(y)) - 1) * rng.integers(0, 2, len(y))
            worst = max(worst, float(np.max(psi1 * (nu + .5 * th**2 + cross) + .5 * (rho - 2 * psi1) * th**2)))
        print(f"{name:22s} max psi' = {psi1.max():.3f} (bound {2/(1-math.exp(-2)):.3f}); max drift = {worst:.3f} <= C = {C:.3f}; "
              f"psi(10,20,40) = {np.interp([10, 20, 39.9], y, psi).round(3)}")


if __name__ == "__main__":
    if sys.argv[1] == "demand" and len(sys.argv) == 5:      # demand {logit|probit} {grid points} {time steps}
        demand((sys.argv[2],), int(sys.argv[3]), int(sys.argv[4]))
    else:
        {"bound": bound, "lyapunov": lyapunov, "demand": demand}[sys.argv[1]]()
