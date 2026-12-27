"""Exploratory: what happens to Theorem 5.4 (stochastic crowding-out) when Layer II feeds Layer III?

Nothing here is quoted in the paper. It backs a review answer (see LOG.md, Entry 5).

Part A. Constant opportunities, exactly as in Theorem 5.4, but both pools hold portfolios in the
        SAME market and pool 1 solves the paper's own Layer II problem (log growth, Merton-chi^2
        ambiguity a = sqrt(2 eps_bar)). Then dg and sigma_rel are no longer free. Claims:
          A1  a = 0:  dg = sigma_rel^2 / 2 exactly, so alpha = 1 - 2 nu / sigma_rel^2 < 1 for all nu > 0
          A2  E[Mel] < infinity  <=>  nu < a (S - a - p'm / S)
        S = maximum Sharpe ratio, p = passive portfolio, m = excess drifts.

Part B. Endogenous risk premium: one tree, bond in zero net supply, both pools consume the same
        fraction of wealth, passive weight phi < 1 fixed, log active pool clears the market,
        a fraction nu of active capital converts to passive per year. Claims, w = active share:
          B1  stationary for every nu > 0
          B2  density of Y = w/(1-w) is proportional to Y^2 (1+Y)^(k-2) exp(-k Y), k = 2 nu / s^2,
              s = (1-phi) sigma, so P(w < x) ~ x^3: tail index 3 whatever nu, phi and sigma are

Python 3.11 + NumPy. Run from the top folder: python3 code/sdf/explore_loop_closure.py
"""
import math
import os
from concurrent.futures import ProcessPoolExecutor
from fractions import Fraction

import numpy as np

OUT = os.path.join("data", "sdf", "results", "loop_closure_exploratory.txt")
rng = np.random.default_rng(20261227)
lines = []
M1, V1, P1 = np.array([0.08]), np.array([[0.0256]]), np.array([1.0])   # one asset: S = 0.5, sigma = 16%


def say(text=""):
    print(text)
    lines.append(text)


def digamma(x):
    r = 0.0
    while x < 8:
        r -= 1 / x
        x += 1
    f = 1 / (x * x)
    return r + math.log(x) - 0.5 / x - f * (1 / 12 - f * (1 / 120 - f / 252))


def coupled(m, Sig, p, a, nu):
    """dg, sigma_rel^2 and alpha computed from the two portfolios, not from the claimed formula."""
    kelly = np.linalg.solve(Sig, m)
    S = math.sqrt(m @ kelly)
    act = max(1 - a / S, 0) * kelly
    growth = lambda x: x @ m - 0.5 * x @ Sig @ x
    d = act - p
    dg, s2 = growth(act) - growth(p), d @ Sig @ d
    return S, dg, s2, 2 * (dg - nu) / s2


def accounts(job):
    """Part A Monte Carlo from the two wealth accounts themselves."""
    a, seed = job
    rng = np.random.default_rng(seed)
    S, dg, s2, al = coupled(M1, V1, P1, a, 0.01)
    beta = 2 * 0.01 / s2
    act = (1 - a / S) * 0.08 / 0.0256
    N, dt, T = 20000, 1 / 24, 600
    lw1, lw2, acc = np.zeros(N), np.zeros(N), []
    for i in range(int(T / dt)):
        dB = rng.normal(size=N) * math.sqrt(dt)
        y = np.exp(lw1 - lw2)
        lw1 += (act * 0.08 - 0.5 * act**2 * 0.0256) * dt + act * 0.16 * dB
        lw2 += (0.08 - 0.5 * 0.0256 + 0.01 * (1 + y)) * dt + 0.16 * dB
        if i * dt > 300 and i % 240 == 0:
            acc.append(lw1 - lw2)
    u = np.concatenate(acc)
    q = np.quantile(u, [0.002, 0.02])
    return (f"    a = {a:.2f}: mean log Y {u.mean():+.3f} (Gamma law {digamma(al)-math.log(beta):+.3f}), "
            f"left-tail exponent {math.log(10)/(q[1]-q[0]):.2f} (alpha = {al:.2f})")


def exact_tail(kap, x):
    """P(w < x) from the closed form, by quadrature in log Y."""
    g = np.linspace(-14, math.log(400 / kap + 50), 400001)
    y = np.exp(g)
    f = np.exp(3 * g + (kap - 2) * np.log1p(y) - kap * y)
    return f[y / (1 + y) < x].sum() / f.sum()


def simulate(job, N=4000, steps=150000, h=0.01, burn=0.3):
    """Two wealth accounts. Clearing sets active leverage, log demand sets the premium.
    Step size shrinks with w, so statistics are weighted by elapsed time."""
    phi, sig, nu, seed = job
    rng = np.random.default_rng(seed)
    s = (1 - phi) * sig
    W1, W2 = np.full(N, 0.3), np.full(N, 0.7)
    grid = np.array([0.02, 0.04, 0.08, 0.16])
    k = 2 * nu / s**2
    xs = grid * 3 / (k + 3) * 4
    occ, tot = np.zeros(4), 0.0
    for i in range(steps):
        w = W1 / (W1 + W2)
        th = (1 - phi * (1 - w)) / w                    # stock market clears
        prem = th * sig**2                              # log investor holds th only at this premium
        dt = np.minimum(h * w**2 / (s**2 * (1 - w)**2 + 1e-12), 0.25)
        R = prem * dt + sig * np.sqrt(dt) * rng.normal(size=N)
        W1 = W1 * np.maximum(1 + th * R, 1e-6)
        W2 = W2 * (1 + phi * R)
        move = W1 * nu * dt
        W1, W2 = W1 - move, W2 + move
        t = W1 + W2
        W1, W2 = W1 / t, W2 / t
        if i > burn * steps:
            tot += dt.sum()
            occ += [(dt * (w < x)).sum() for x in xs]
    return k, xs, occ / tot


def main():
    jobs_a = [(0.0, 11), (0.17, 12)]
    jobs_b = [(0.6, 0.16, 0.005, 21), (0.6, 0.16, 0.02, 22), (0.3, 0.20, 0.02, 23), (0.0, 0.16, 0.05, 24)]
    pool = ProcessPoolExecutor(max_workers=min(4, max(1, (os.cpu_count() or 2) // 2)))
    fut_b = [pool.submit(simulate, j) for j in jobs_b]
    fut_a = [pool.submit(accounts, j) for j in jobs_a]
    # ---------------------------------------------------------------- Part A
    say("PART A. Theorem 5.4 with pool 1 = the paper's own Layer II investor")
    worst, wrong, below_one, n, odd = 0.0, 0, 0, 20000, []
    for _ in range(n):
        k = rng.integers(1, 7)
        L = rng.normal(size=(k, k)) * 0.15 + np.eye(k) * 0.12
        Sig = L @ L.T
        m = rng.uniform(-0.02, 0.10, k)
        p = rng.dirichlet(np.ones(k)) * rng.uniform(0, 1)
        nu = rng.uniform(1e-4, 0.04)
        S, dg, s2, al = coupled(m, Sig, p, 0.0, nu)
        worst = max(worst, abs(2 * dg / s2 - 1))
        below_one += al < 1
        if al >= 1:
            odd.append((s2, 2 * nu / s2))
        a = rng.uniform(0, S)
        S, dg, s2, al = coupled(m, Sig, p, a, nu)
        wrong += (al > 1) != (nu < a * (S - a - p @ m / S))
    say(f"A1  no ambiguity: max |2 dg/sigma_rel^2 - 1| = {worst:.1e} over {n} random markets; "
        f"alpha < 1 in {below_one}/{n}")
    if odd:
        say(f"    the {len(odd)} exceptions: sigma_rel^2 >= {min(o[0] for o in odd):.1e}, so 1 - alpha <= "
            f"{max(o[1] for o in odd):.1e}, below rounding error")
    exact = 0
    for _ in range(2000):
        F = lambda lo, hi: Fraction(int(rng.integers(lo, hi)), 1000)
        l11, l21, l22 = F(50, 400), F(-300, 300), F(50, 400)
        s11, s12, s22 = l11 * l11, l11 * l21, l21 * l21 + l22 * l22
        m_, p_ = (F(-20, 100), F(-20, 100)), (F(0, 500), F(0, 500))
        det = s11 * s22 - s12 * s12
        k_ = ((s22 * m_[0] - s12 * m_[1]) / det, (s11 * m_[1] - s12 * m_[0]) / det)
        quad = lambda x: s11 * x[0] ** 2 + 2 * s12 * x[0] * x[1] + s22 * x[1] ** 2
        gr = lambda x: x[0] * m_[0] + x[1] * m_[1] - quad(x) / 2
        exact += 2 * (gr(k_) - gr(p_)) == quad((k_[0] - p_[0], k_[1] - p_[1]))
    say(f"    exact fractions, no rounding: 2 dg = sigma_rel^2 in {exact}/2000 two-asset markets")
    say(f"A2  with ambiguity: finite-mean rule nu < a(S - a - p'm/S) misclassifies {wrong}/{n}")
    for sr in (0.14, 0.20):
        say(f"    paper's calibration dg = 3.0%, sigma_rel = {sr:.0%}: 2 dg/sigma_rel^2 = {2*0.03/sr**2:.2f} "
            f"(growth-optimal pool 1 requires 1.00)")

    say("\n    One risky asset, S = 0.50, sigma = 16%, passive all-equity (p = 1), nu = 1%:")
    say("    ambiguity a   Kelly fraction   alpha    E[Mel]     largest nu with finite mean")
    for a in (0.0, 0.05, 0.10, 0.17, 0.25, 0.30):
        S, dg, s2, al = coupled(M1, V1, P1, a, 0.01)
        say(f"    {a:8.2f}      {1-a/S:8.2f}      {al:6.2f}    {'finite  ' if al > 1 else 'infinite'}"
            f"   {max(a*(S-a-0.16), 0):7.2%}")

    say("\n    Monte Carlo from the two wealth accounts (S = 0.5, sigma = 16%, p = 1, nu = 1%):")
    for x in fut_a:
        say(x.result())
    # ------------------------------------------------------------ Part B
    say("\nPART B. Endogenous risk premium (market clearing sets it), log active pool")
    say("     phi  sigma   nu      k     P(w<x), simulated / closed form, x doubling         slope (x small)")
    for (phi, sig, nu, _), x in zip(jobs_b, fut_b):
        k, xs, mc = x.result()
        ex = np.array([exact_tail(k, v) for v in xs])
        slope_ex = math.log(exact_tail(k, xs[0] / 50) / exact_tail(k, xs[0] / 100)) / math.log(2)
        txt = "  ".join(f"{u:.4f}/{v:.4f}" for u, v in zip(mc, ex))
        say(f"    {phi:4.1f}  {sig:4.0%}  {nu:5.1%}  {k:5.1f}   {txt}   {slope_ex:.2f}")
    pool.shutdown()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as fh:
        fh.write("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
