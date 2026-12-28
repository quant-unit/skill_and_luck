"""
Numerical checks of the equilibrium with optimizing investors (Appendix C).

Dividend dD/D = mu_D dt + sigma dB, logarithmic investors, some of whom may not hold
more than the fraction phi of wealth in the stock. Everything below follows from
the active share w, whose dynamics are given in Proposition C.1.

Run one part by name or all of them:

    VECLIB_MAXIMUM_THREADS=1 python3 code/sdf/check_app_equilibrium.py [values paths optimality trade solvency cost]

    values      closed-form replication costs against quadrature over the exact law of w_T
    paths       the explicit market value against an Euler scheme for the original equations
    optimality  expected log wealth of the equilibrium decisions against alternatives
    trade       gain and largest loss of the short-market, long-replica position
    solvency    probability that the position becomes insolvent when added to growth-optimal wealth
    cost        growth cost of the constraint in the steady state

Output: data/sdf/results/app_equilibrium_<part>.txt
"""
import sys
from math import erfc, exp, log, pi, sqrt
from pathlib import Path

import numpy as np

from check_sec5_theorems import chain

OUT = Path(__file__).resolve().parents[2] / "data" / "sdf" / "results"
LINES, FAIL = [], []
SIG, W0 = 0.16, 0.3


def say(s=""):
    print(s, flush=True)
    LINES.append(s)


def check(ok, s):
    say(f"  [{'ok' if ok else 'FAIL'}] {s}")
    if not ok:
        FAIL.append(s)


def lcdf(x):
    """Logarithm of the standard normal distribution function, also far in the left tail."""
    if x > -35:
        return log(erfc(-x / sqrt(2)) / 2)
    return -x * x / 2 - log(-x * sqrt(2 * pi)) - 1 / x ** 2


GRID = np.linspace(-60, 40, 1000001)
TABLE = np.array([lcdf(x) for x in GRID])


def G(w, v, k):
    """Probability that a Brownian motion with drift k/2 from y = -log(1-w) stays positive up to v."""
    y, r = -log(1 - w), sqrt(v)
    return exp(lcdf((k * v / 2 + y) / r)) - exp(-k * y + lcdf((k * v / 2 - y) / r))


def G_array(w, v, k):
    """The same for arrays, by interpolation in the table (relative error below 1e-8)."""
    y, r = -np.log1p(-w), np.sqrt(v)
    return (np.exp(np.interp((k * v / 2 + y) / r, GRID, TABLE))
            - np.exp(-k * y + np.interp((k * v / 2 - y) / r, GRID, TABLE)))


def law(s, T, n=400001):
    """Exact density of y_T = -log(1-w_T) without flow: y is a Brownian motion with
    volatility s and drift s^2/2, conditioned to stay positive (h-transform with h = w)."""
    y0, sd = -np.log(1 - W0), s * np.sqrt(T)
    pdf = lambda x, m: np.exp(-((x - m) / sd) ** 2 / 2) / (sd * sqrt(2 * pi))
    m = y0 + s * s * T / 2
    y = np.linspace(1e-9, m + 12 * sd, n)
    killed = pdf(y, m) - np.exp(-y0) * pdf(y, -y0 + s * s * T / 2)
    return y, killed * -np.expm1(-y) / W0


def integral(f, y):
    return float(np.sum((f[1:] + f[:-1]) / 2) * (y[1] - y[0]))


def values():
    say("values: closed forms against quadrature over the law of w_T")
    worst = 0.0
    for phi in (0.0, 0.6):
        s = (1 - phi) * SIG
        for T in (1, 5, 10, 30):
            y, p = law(s, T)
            w = -np.expm1(-y)
            Vm = np.exp(phi * SIG ** 2 * T / 2) * ((1 - W0) * np.exp(y)) ** (1 / (1 - phi))
            Z = W0 / (w * Vm)
            Vp = Vm * np.exp(-y) / (1 - W0)
            q = [integral(p, y), integral(p * Z * Vm, y), integral(p * Z * Vp, y), integral(p * Z, y)]
            c = [1.0, G(W0, s * s * T, 1), G(W0, s * s * T, -1), G(W0, s * s * T, 1 - 2 / (1 - phi))]
            worst = max(worst, max(abs(a - b) for a, b in zip(q, c)))
            say(f"  phi={phi:.1f} T={T:2d}: market {c[1]:.4f}, constrained strategy {c[2]:.4f}, money account {c[3]:.4f}")
    check(worst < 1e-6, f"largest difference between closed form and quadrature {worst:.1e}")


def euler(phi, nu, T, n, M, seed, record=None):
    """Euler scheme in logs for w and for the wealth of several strategies."""
    rng = np.random.default_rng(seed)
    s, dt = (1 - phi) * SIG, T / n
    lw = np.full(M, np.log(W0))
    rules = record or {}
    lv = {k: np.zeros(M) for k in rules}
    lm = np.zeros(M)
    for _ in range(n):
        w = np.exp(lw)
        a = 1 + (1 - phi) * (1 / w - 1)
        dB = np.sqrt(dt) * rng.standard_normal(M)
        th = (1 / w - 1) * s
        lm += (SIG ** 2 * a - SIG ** 2 / 2) * dt + SIG * dB
        for k, rule in rules.items():
            x = rule(a, w)
            lv[k] += (SIG ** 2 * a * x - SIG ** 2 * x * x / 2) * dt + SIG * x * dB
        lw = np.minimum(lw + (th * th / 2 - nu) * dt + th * dB, -1e-9)
    return np.exp(lw), lm, lv


def paths():
    say("paths: explicit market value against an Euler scheme with steps that shrink with w")
    T, M = 5.0, 4000
    for phi in (0.0, 0.6):
        s, err = (1 - phi) * SIG, []
        for h in (0.02, 0.005):
            rng = np.random.default_rng(3)
            lw, lm, t = np.full(M, np.log(W0)), np.zeros(M), np.zeros(M)
            on = np.arange(M)
            while on.size:
                w = np.exp(lw[on])
                dt = np.minimum(np.minimum(h, h * (w / s) ** 2), T - t[on])
                a, th = 1 + (1 - phi) * (1 / w - 1), (1 / w - 1) * s
                dB = np.sqrt(dt) * rng.standard_normal(on.size)
                lm[on] += (SIG ** 2 * a - SIG ** 2 / 2) * dt + SIG * dB
                lw[on] = np.minimum(lw[on] + th * th / 2 * dt + th * dB, -1e-9)
                t[on] += dt
                on = on[t[on] < T - 1e-12]
            exact = phi * SIG ** 2 * T / 2 + np.log((1 - W0) / (1 - np.exp(lw))) / (1 - phi)
            err.append(np.sqrt(np.mean((lm - exact) ** 2)))
        say(f"  phi={phi:.1f}: root mean square error of log V^m {err[0]:.5f} (h=0.02), {err[1]:.5f} (h=0.005)")
        check(err[1] < 0.01 and err[1] < 0.7 * err[0], "error is small and falls with the step")


def optimality():
    say("optimality: mean log wealth after ten years (phi=0.6, nu=2%), relative to the equilibrium decision")
    phi = 0.6
    un = {"a": lambda a, w: a, "0.5a": lambda a, w: 0.5 * a, "0.8a": lambda a, w: 0.8 * a,
          "1.2a": lambda a, w: 1.2 * a, "1": lambda a, w: np.ones_like(a), "min(a,3)": lambda a, w: np.minimum(a, 3)}
    co = {"phi": lambda a, w: np.full_like(a, phi), "0": lambda a, w: np.zeros_like(a),
          "phi-0.2": lambda a, w: np.full_like(a, phi - 0.2), "phi-1/a": lambda a, w: phi - 1 / a}
    _, _, lv = euler(phi, 0.02, 10.0, 2500, 60000, 5, {**{"u " + k: r for k, r in un.items()}, **{"c " + k: r for k, r in co.items()}})
    for best, group in (("u a", "u "), ("c phi", "c ")):
        for k in lv:
            if k.startswith(group) and k != best:
                d = lv[k] - lv[best]
                z = d.mean() / (d.std() / np.sqrt(d.size))
                check(z < -3, f"{'unconstrained' if group == 'u ' else 'constrained'}, weight {k[2:]}: {d.mean():+.4f} (z = {z:.0f})")


def trade():
    say("trade: one unit of (short market, long replica, cash), phi=0")
    rng = np.random.default_rng(7)
    s, T, M = SIG, 10.0, 100000
    # y/s is the norm of a three-dimensional Brownian motion with a drift of length s/2 (Rogers and Pitman),
    # so the scheme is exact at its dates. The dates are weekly and denser when w is small.
    r0, mu = -np.log(1 - W0) / s, s / 2
    c = r0 * mu
    u = np.log(np.exp(-c) + rng.random(M) * 2 * np.sinh(c)) / c        # cosine with density prop. to exp(c u)
    X = r0 * np.vstack([u, np.sqrt(1 - u * u), np.zeros(M)])
    delta = 1 - G(W0, s * s * T, 1)
    worst, t, on, last, wT = 0.0, np.zeros(M), np.arange(M), np.zeros(M), np.zeros(M)
    while on.size:
        dt = np.minimum(np.minimum(1 / 50, 0.05 * (X[:, on] ** 2).sum(0)), T - t[on])
        X[:, on] += np.sqrt(dt) * rng.standard_normal((3, on.size))
        X[0, on] += mu * dt
        t[on] += dt
        w = -np.expm1(-s * np.sqrt((X[:, on] ** 2).sum(0)))
        left = T - t[on]
        end = left < 1e-12
        Vm = (1 - W0) / (1 - w)
        Va = w * Vm / W0
        rep = W0 * Va + (1 - W0) * np.where(end, 1.0, G_array(w, s * s * np.where(end, 1.0, left), -1))
        gain = delta + rep - Vm
        worst = min(worst, (rep - Vm).min())
        last[on[end]], wT[on[end]] = gain[end], w[end]
        on = on[~end]
    check(np.allclose(last, delta), f"the gain after ten years is {delta:.4f} on every path")
    check(worst >= -(1 - W0) - 1e-9, f"largest loss before that {-worst:.4f}, bound {1 - W0:.4f}")
    m, z = (W0 / wT).mean(), (W0 / wT).std() / np.sqrt(M)
    check(abs(m - G(W0, s * s * T, 1)) < 4 * z, f"mean of w_0/w_T {m:.4f}, closed form {G(W0, s * s * T, 1):.4f}")


def solvency():
    say("solvency: probability that growth-optimal wealth plus eps units of the trade becomes negative before T = 10, checked at every instant")
    rng = np.random.default_rng(8)
    s, T = SIG, 10.0
    delta = 1 - G(W0, s * s * T, 1)
    # The position is negative when y is below a boundary b(t) that falls to zero at T.
    # With density w_0/w removed, y is a Brownian motion with drift 1/2 in the time s^2 t, and a path that meets
    # the boundary at b has the physical mass (1-exp(-b))/w_0. Between dates the crossing probability of a
    # Brownian bridge is used, so the result does not depend on how often solvency is checked.
    y0, V, M = -log(1 - W0), s * s * T, 150000
    for e in (1.0, 0.1, 0.01):
        est = []
        for n in (150, 600):
            u = V * (1 - (1 - np.linspace(0, 1, n + 1)) ** 2)
            lo, hi = np.full(n, 1e-12), np.full(n, 1.0)
            left = V - u[:-1]
            for _ in range(60):
                b = (lo + hi) / 2
                w = -np.expm1(-b)
                Vm = np.exp(b - y0)
                neg = w * Vm / W0 + e * (delta - Vm + W0 * w * Vm / W0 + (1 - W0) * G_array(w, left, -1)) < 0
                lo, hi = np.where(neg, b, lo), np.where(neg, hi, b)
            b = np.append((lo + hi) / 2, 0.0)
            y, on, mass = np.full(M, y0), np.ones(M, bool), np.zeros(M)
            for i in range(n):
                dt = u[i + 1] - u[i]
                z = y + dt / 2 + sqrt(dt) * rng.standard_normal(M)
                c = np.exp(-2 * np.maximum(y - b[i], 0) * np.maximum(z - b[i + 1], 0) / dt)
                hit = on & (rng.random(M) < c)
                mass[hit] = -np.expm1(-(b[i] + b[i + 1]) / 2) / W0
                on &= ~hit
                y = z
            est.append((mass.mean(), mass.std() / sqrt(M)))
        check(abs(est[0][0] - est[1][0]) < 4 * (est[0][1] + est[1][1]) + 1e-5,
              f"eps={e}: insolvent before T with probability {est[1][0]:.5f} (s.e. {est[1][1]:.5f}), with a quarter of the dates {est[0][0]:.5f}")


def cost():
    say("cost: growth forgone by constrained investors in the steady state")
    for phi, nu in ((0.6, 0.02), (0.0, 0.02)):
        s = (1 - phi) * SIG
        r = chain(s, nu)
        w, p = r[1], r[-1]
        th = (1 / w - 1) * s
        direct = float(p @ (0.5 * (th + s) ** 2))
        formula = nu + s * float(p @ th) + s * s / 2
        say(f"  phi={phi:.1f}, nu={nu:.2f}: {100 * direct:.2f}% a year, by the formula {100 * formula:.2f}%")
        check(abs(direct - formula) < 2e-4, "the two agree")


if __name__ == "__main__":
    parts = {f.__name__: f for f in (values, paths, optimality, trade, solvency, cost)}
    for name in sys.argv[1:] or parts:
        LINES.clear()
        parts[name]()
        (OUT / f"app_equilibrium_{name}.txt").write_text("\n".join(LINES) + "\n")
    print("all checks passed" if not FAIL else f"{len(FAIL)} FAILED")
    raise SystemExit(bool(FAIL))
