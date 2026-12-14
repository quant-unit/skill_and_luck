"""Does hindsight expose hidden premia once competition has removed what investors know?

Prop. C.5 says no: returns have the same law as without any premium. Martin and Nagel (2022) say yes, almost
surely. Their investors update once per long period, ours all the time. Here investors update every d years.
After full competition a source pays theta - m, where m is the belief at the last update.
Test with hindsight: sum of squared returns against its law without premia (noise variance known), 5% level.
Simulation only, no data. Used in LOG.md, entry 17. Run: python3 code/gop/check_discrete_updating.py
"""
import math
import numpy as np

rng = np.random.default_rng(17)
Z95 = 1.6449


def rejection(N, S2, T, d, sims=400):
    """Constant premia theta ~ N(0, S2/N) in N sources, history of T years, beliefs updated every d years."""
    v, n, hits = S2 / N, round(T / d), 0
    for _ in range(sims):
        th = rng.normal(0, math.sqrt(v), N)
        y, stat = np.zeros(N), 0.0
        for k in range(n):
            m = v * y / (1 + v * k * d)                       # posterior mean at the last update
            x = th * d + math.sqrt(d) * rng.standard_normal(N)
            stat += np.sum((x - m * d) ** 2) / d
            y += x
        hits += (stat - N * n) / math.sqrt(2 * N * n) > Z95
    return hits / sims


def shift(N, kappa, g, T, d):
    """Shift, in standard deviations, of the best possible test between hidden premia and none.

    Within a period between updates, a source pays theta - belief, with covariance K over time. Periods are
    independent, the signal is weak and N is large, so the likelihood ratio is normal and its shift is
    sqrt(N * periods / 2 * double integral of K^2)."""
    h = math.sqrt(N * kappa * g)
    v, P = 2 * (g + h) / N, 2 * h / N
    m = 2000
    s = (np.arange(m) + 0.5) * d / m
    a, b = np.meshgrid(s, s)
    K = v * np.exp(-kappa * abs(a - b)) - (v - P) * np.exp(-kappa * (a + b))
    return math.sqrt(N * (T / d) / 2 * np.sum(K**2) * (d / m) ** 2)


def power(s):
    return 0.5 * math.erfc((Z95 - s) / math.sqrt(2))


def simulate(N, kappa, g, T, d, dt, sims, premia=True):
    """Full simulation: drifting premia, investors filter all returns but act on beliefs every d years."""
    h = math.sqrt(N * kappa * g)
    v = 2 * (g + h) / N * premia
    rho, q = math.exp(-kappa * dt), v * (1 - math.exp(-2 * kappa * dt))
    P = v                                                       # steady state of the discrete filter
    for _ in range(20000):
        P = rho**2 * P / (1 + P * dt) + q
    gain, n = P / (1 + P * dt), round(d / dt)
    t = np.arange(n) * dt
    h0 = 2 * h / N                                              # weights of the best test, as in shift()
    v0 = 2 * (g + h) / N
    K = v0 * np.exp(-kappa * abs(t[:, None] - t[None, :])) - (v0 - h0) * np.exp(-kappa * (t[:, None] + t[None, :]))
    periods, hits = round(T / d), 0
    mean, sd = N * periods * np.trace(K), math.sqrt(2 * N * periods * np.sum(K**2))
    for _ in range(sims):
        m = math.sqrt(max(v - P, 0)) * rng.standard_normal(N)   # belief, then truth around it
        th, stat = m + math.sqrt(P) * rng.standard_normal(N), 0.0
        for _ in range(periods):
            belief, x = m.copy(), np.empty((n, N))
            for j in range(n):
                w = math.sqrt(dt) * rng.standard_normal(N)
                x[j] = ((th - belief * rho**j) * dt + w) / math.sqrt(dt)
                m = rho * (m + gain * (th * dt + w - m * dt))
                th = rho * th + math.sqrt(q) * rng.standard_normal(N)
            stat += np.sum(x * (K @ x))
        hits += (stat - mean) / sd > Z95
    return hits / sims


print("Constant premia, 500 sources, S^2 = 10, 50 years: how often does hindsight find the premia?")
for d in (50, 10, 5, 1, 0.25):
    print(f"   update every {d:>5} years: {rejection(500, 10., 50., d):.0%}")
print("No premia at all (should be 5%):", f"{rejection(500, 0., 50., 1):.0%}")

row4 = dict(N=3000, kappa=math.log(2) / 5, g=0.01)
print("Fourth row of Table C.1 (3,000 sources, half-life five years), best possible test over 100 years:")
for name, d in (("ten years", 10), ("year", 1), ("month", 1 / 12), ("day", 1 / 252)):
    s = shift(T=100, d=d, **row4)
    print(f"   update every {name:10s}: shift {s:.2f} s.d., found in {power(s):.1%} of histories; "
          f"years until 80% are found: {100 * ((Z95 + 0.8416) / s) ** 2:,.0f}")
print("Check by full simulation, 1,000 histories:")
print(f"   every ten years: {simulate(T=100, d=10, dt=0.5, sims=1000, **row4):.1%}"
      f",  every year: {simulate(T=100, d=1, dt=0.25, sims=1000, **row4):.1%}"
      f",  no premia: {simulate(T=100, d=10, dt=0.5, sims=1000, premia=False, **row4):.1%}")
