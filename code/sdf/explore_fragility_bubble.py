"""Exploratory: a model-free law for the active share of capital, and the dichotomy it implies.

Not quoted in the paper. See LOG.md, Entry 6.

w = share of active capital, Z = (1-w)/w = passive over active capital, nu = inflow to passive.
Active capital holds the growth-optimal portfolio (GOP). The passive portfolio is ARBITRARY and may
change over time. In a continuous market the ratio of any portfolio to the GOP is a local martingale
E_t, so    d(1/w) = Z dE/E + nu (1/w) dt    and exp(-nu t)/w_t is a local martingale. Hence
  Law         if E is a true martingale:  mean of 1/w_t = exp(nu t)/w_0, whatever prices do
  Dichotomy   a steady state with a finite mean of 1/w needs E to be a STRICT local martingale
              (the passive portfolio carries a bubble), or active capital that is not growth-optimal

T1  law in a market with random premia, volatility and correlation, and a passive pool that moves
T2  same market, active pool under-bets: the law must fail, 1/w grows more slowly
T3  clearing model of explore_loop_closure.py (steady state exists): the law must fail, and the
    mean of 1/w must settle at the closed form c/k
T4  the missing mean equals the inflow exactly: k * int y(1+y)^(k-1) exp(-ky) dy = 1

Python 3.11 + NumPy. Run from the top folder: python3 code/sdf/explore_fragility_bubble.py
"""
import math
import os
from concurrent.futures import ProcessPoolExecutor

import numpy as np

OUT = os.path.join("data", "sdf", "results", "fragility_bubble_exploratory.txt")


def random_market(job):
    """Coefficients are constant within a step, so the scheme keeps the martingale property exactly."""
    bet, nu, T, seed = job
    rng = np.random.default_rng(seed)
    N, dt, w0 = 200000, 1 / 12, 0.3
    x, v, inv = np.zeros(N), np.zeros(N), np.full(N, 1 / w0)
    for _ in range(int(T / dt)):
        e1, e2, e3 = rng.normal(size=(3, N)) * math.sqrt(dt)
        s1, s2 = 0.16 * np.exp(0.4 * np.tanh(v)), 0.22 * np.exp(-0.3 * np.tanh(v))
        rho = 0.5 * np.tanh(x + v)
        l1 = 0.30 + 0.20 * np.tanh(x)               # prices of risk of the two shocks
        l2 = 0.15 - 0.15 * np.tanh(v - x)
        p1, p2 = 0.6 + 0.3 * np.tanh(x), 0.3 - 0.3 * np.tanh(x)   # passive pool reacts to the state
        q1, q2 = p1 * s1 + p2 * s2 * rho, p2 * s2 * np.sqrt(1 - rho**2)
        a1, a2 = bet * l1, bet * l2                 # exposure of active pool, GOP if bet = 1
        logratio = ((q1 - a1) * l1 + (q2 - a2) * l2 - 0.5 * (q1**2 + q2**2 - a1**2 - a2**2)) * dt \
            + (q1 - a1) * e1 + (q2 - a2) * e2
        inv = (1 + (inv - 1) * np.exp(logratio)) * math.exp(nu * dt)
        x += -0.3 * x * dt - 0.5 * e1 + 0.3 * e3    # premia rise after losses
        v += -0.8 * v * dt - 0.9 * e1 + 0.4 * e2
    return inv.mean(), inv.std() / math.sqrt(N), math.exp(nu * T) / w0


def clearing(job):
    """Share dynamics when clearing sets the premium. Own clock per path, steps shrink near w = 0."""
    phi, sig, nu, T, seed = job
    rng = np.random.default_rng(seed)
    s, N = (1 - phi) * sig, 20000
    w, t = np.full(N, 0.3), np.zeros(N)
    while (t < T).any():
        i = np.flatnonzero(t < T)
        u = w[i]
        dt = np.minimum(np.minimum(0.01 * u**2 / (s * (1 - u))**2, 0.25), T - t[i])
        y = np.log(u / (1 - u))                     # log(w/(1-w)): drift from Ito's lemma
        b, a = s**2 * (1 - u)**2 / u - nu * u, s * (1 - u)
        y += (b / (u * (1 - u)) + 0.5 * a**2 * (2 * u - 1) / (u * (1 - u))**2) * dt \
            + a / (u * (1 - u)) * np.sqrt(dt) * rng.normal(size=len(i))
        w[i] = 1 / (1 + np.exp(-y))
        t[i] += dt
    return (1 / w).mean(), (1 / w).std() / math.sqrt(N), math.exp(nu * T) / 0.3


def integral(f, k):
    g = np.linspace(-30, math.log(60 / k + 60), 2000001)
    y = np.exp(g)
    v = f(y) * y
    return float(((v[1:] + v[:-1]) / 2).sum() * (g[1] - g[0]))


def main():
    lines = []

    def say(text=""):
        print(text)
        lines.append(text)

    j1 = [(1.0, 0.02, 10, 1), (1.0, 0.02, 30, 2), (1.0, 0.05, 20, 3)]
    j2 = [(0.7, 0.02, 30, 4), (0.5, 0.02, 30, 5)]
    j3 = [(0.6, 0.16, 0.02, T, 6 + n) for n, T in enumerate((25, 100, 200))]
    with ProcessPoolExecutor(max_workers=min(4, max(1, (os.cpu_count() or 2) // 2))) as pool:
        r3, r1, r2 = ([pool.submit(f, j) for j in js] for f, js in
                      ((clearing, j3), (random_market, j1), (random_market, j2)))
        say("T1  random premia, volatility, correlation and passive weights; active = GOP")
        for j, r in zip(j1, r1):
            m, se, law = r.result()
            say(f"    nu = {j[1]:.0%}, {j[2]:3d} years: mean of 1/w = {m:.3f} (s.e. {se:.3f}), law {law:.3f}")
        say("T2  same market, active pool bets only a fraction of the GOP")
        for j, r in zip(j2, r2):
            m, se, law = r.result()
            say(f"    fraction {j[0]:.1f}, {j[2]} years: mean of 1/w = {m:.3f} (s.e. {se:.3f}), GOP law {law:.3f}")
        phi, sig, nu = j3[0][:3]
        k = 2 * nu / ((1 - phi) * sig)**2
        c = 1 / integral(lambda y: np.exp(2 * np.log(y) + (k - 2) * np.log1p(y) - k * y), k)
        say("T3  premium set by clearing, active = GOP, steady state exists")
        for j, r in zip(j3, r3):
            m, se, law = r.result()
            say(f"    nu = {nu:.0%}, {j[3]:3d} years: mean of 1/w = {m:.3f} (s.e. {se:.3f}), law {law:.1f}, "
                f"steady state c/k = {c/k:.3f}")
    say("T4  k * integral = 1 (missing mean equals inflow)")
    say("    " + ", ".join(f"k = {k}: {k*integral(lambda y: np.exp(np.log(y)+(k-1)*np.log1p(y)-k*y), k):.8f}"
                          for k in (0.5, 2.0, 9.8)))
    with open(OUT, "w") as fh:
        fh.write("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
