#!/usr/bin/env python3
"""
Checks for the theorem "Conditions behind the Classical SDF" (Section 2.7) of
"Beyond the Stochastic Discount Factor".

  costs      part (a): no kernel reproduces two-sided execution costs; survival haircuts
  spanning   part (c): a unique positive SDF in an incomplete market
  estimation part (d): no estimator recovers the kernel unless N/T -> 0; comparison with
             Marchand (1993), Pav (2014), Kan-Wang-Zheng (2024) and Da-Nagel-Xiu (2025)
  wealth     part (e): state prices and the distribution of wealth

Part (b) is an equivalence with a proof and no numbers.
Writes data/sdf/results/sec2_conditions.txt. Needs NumPy only, runs in seconds.
"""

from __future__ import annotations

import math
from pathlib import Path

import numpy as np

RES_DIR = Path(__file__).resolve().parents[2] / "data" / "sdf" / "results"
LINES: list[str] = []
FAILED: list[str] = []


def log(msg: str = "") -> None:
    print(msg)
    LINES.append(msg)


def check(ok: bool, msg: str) -> None:
    log(f"  [{'ok' if ok else 'FAIL'}] {msg}")
    if not ok:
        FAILED.append(msg)


# ---------------------------------------------------------------------------
def costs() -> None:
    log("== (a) execution costs ==")
    rng = np.random.default_rng(1)
    laws = {
        "quadratic": lambda x: 0.5 * 0.3 * x**2,
        "3/2-power": lambda x: (2 / 3) * 0.2 * abs(x) ** 1.5,
        "bid-ask 1%/3%": lambda x: 0.03 * max(x, 0) + 0.01 * max(-x, 0),
    }
    for name, cost in laws.items():
        worst = math.inf
        for _ in range(20000):
            theta = rng.normal() * 3
            u = rng.normal() * 0.5          # E[M Y] - p for an arbitrary kernel
            err = max(abs(cost(theta) - theta * u), abs(cost(-theta) + theta * u))
            worst = min(worst, err / (0.5 * (cost(theta) + cost(-theta))))
        check(worst >= 1 - 1e-12, f"{name}: smallest worst error / average cost of the pair = {worst:.4f}, theory >= 1")
    lend, borrow = 1.0325, 1.0400
    log(f"  funding 1.0325/1.0400: half the gap = {5e3 * (1 / lend - 1 / borrow):.1f} bp per unit")

    log("== (a) survival haircut, value per unit of claim at scale c ==")
    # two-period example of Section 2.3 (check_monograph.py): probability 1/2, floor 90, haircut 25%
    x2 = np.array([[160.0, 110.0], [105.0, 70.0]])
    m = np.array([0.75, 1.20])
    v1 = 0.5 * (x2 @ m)
    lin = float(0.5 * (m @ v1))
    vals = []
    for c in (0.5, 0.9, 1.0, 1.1, 1.2, 5.0):
        vals.append(float(0.5 * (m @ (v1 * (1 - 0.25 * (c * v1 < 90.0))))))
        log(f"  c = {c:4.2f}: {vals[-1]:9.4f}   (linear {lin:.4f})")
    check(vals[-1] == lin and vals[0] < lin, "not proportional to the claim, linear value only for large claims")


# ---------------------------------------------------------------------------
def spanning() -> None:
    log("== (c) M = 1, X = h-perp, h standard normal: positive SDFs are 1 + t h ==")
    for n in (5, 20, 80, 200):
        h, _ = np.polynomial.hermite_e.hermegauss(n)
        log(f"  {n:3d} Gauss-Hermite states: price range of h is (-{1 / h.max():.4f}, {1 / h.max():.4f})")
    log("  the range shrinks to the single price 0 as the support of h becomes unbounded")


# ---------------------------------------------------------------------------
def bound(theta: float, n: int, t: int, draws: int, rng: np.random.Generator) -> tuple[float, float]:
    """Mean squared correlation of the sample mean, the best any estimator can guarantee."""
    a = (math.sqrt(t) * theta + rng.normal(size=draws)) ** 2
    x = a / (a + rng.chisquare(n - 1, size=draws))
    return float(x.mean()), float(x.std() / math.sqrt(draws))


def closed_form(theta: float, n: int, t: int) -> float:
    """Upper bound on the best guaranteed value, by the covariance argument of Marchand (1993, Theorem 3.1)."""
    return (1 + t * theta**2) / (n + t * theta**2)


def sample_kernel(theta: float, n: int, t: int) -> float:
    """Exact mean squared correlation of the sample kernel, t > n (Kan, Wang and Zheng 2024, Lemma 1)."""
    x, b = t * theta**2 / 2, (n + 2) / 2
    k = np.arange(1, int(x + 40 * math.sqrt(x) + 400))
    logs = np.concatenate([[0.0], np.cumsum(math.log(x) - np.log(k))]) - x
    # 1F1(1; b; -x) = exp(-x) 1F1(b - 1; b; x)
    f = float((np.exp(logs) * (b - 1) / (b - 1 + np.concatenate([[0], k]))).sum())
    return (t - n + 1 - (n - 1) * (t - n) / n * f) / t


def normal_alphas(theta: float, n: int, t: int) -> float:
    """(feasible / maximal Sharpe ratio)^2 of Da, Nagel and Xiu (Corollary 1) for s_i ~ N(0, theta^2 / n)."""
    v = theta**2 / n + 1 / t
    a = np.linspace(-10, 10, 200001) * math.sqrt(v)
    logp = -a**2 / (2 * v) - 0.5 * math.log(2 * math.pi * v)
    psi = a + np.gradient(logp, a) / t
    return float(n * np.trapezoid(psi**2 * np.exp(logp), a) / theta**2)


def corr2(b: np.ndarray, mu: np.ndarray) -> float:
    nb = float(b @ b)
    return 0.0 if nb == 0 else float((b @ mu) ** 2 / (nb * (mu @ mu)))


def estimation() -> None:
    rng = np.random.default_rng(2)
    theta = 0.5
    log("== (d) best guaranteed squared correlation, theta^2 = 0.25 ==")
    worst, gap = -math.inf, 0.0
    for n, t in ((65, 120), (105, 120), (650, 1200), (2600, 4800), (100, 10000), (100, 100000), (500, 600)):
        g, se = bound(theta, n, t, 400000, rng)
        c = n / t
        lim = theta**2 / (theta**2 + c)
        pav = t * theta**2 / (n - 1 + t * theta**2)
        log(f"  N={n:5d} T={t:6d} N/T={c:.4f}: exact {g:.4f} (se {se:.4f})  closed form {closed_form(theta, n, t):.4f}"
            f"  limit {lim:.4f}  Pav {pav:.4f}  sample kernel {sample_kernel(theta, n, t):.4f}, limit {lim * (1 - c):.4f}")
        worst = max(worst, g - closed_form(theta, n, t) - 3 * se)
        gap = max(gap, abs(normal_alphas(theta, n, t) - lim))
    for th2, n, t in ((0.05, 5, 60), (0.05, 2, 20), (1.0, 500, 600), (4.0, 2, 10), (1.0, 300, 100)):
        g, se = bound(math.sqrt(th2), n, t, 400000, rng)
        worst = max(worst, g - closed_form(math.sqrt(th2), n, t) - 3 * se)
    check(worst <= 0, "exact bound <= (1 + T theta^2) / (N + T theta^2) in all twelve cases")
    check(gap < 1e-6, "Da-Nagel-Xiu bound with normal signal-to-noise ratios = theta^2 / (theta^2 + N/T)")

    n, t, reps = 65, 120, 4000
    g, _ = bound(theta, n, t, 400000, rng)
    names = ("mean, known cov", "sample kernel", "ridge 0.5", "ridge 5", "soft threshold", "10 largest")

    def run(draw_mu) -> np.ndarray:
        out = np.zeros((reps, len(names)))
        for r in range(reps):
            mu = draw_mu()
            x = mu + rng.normal(size=(t, n))
            m = x.mean(0)
            s = np.cov(x.T)
            soft = np.sign(m) * np.maximum(np.abs(m) - 1.5 / math.sqrt(t), 0)
            top = np.where(np.abs(m) >= np.sort(np.abs(m))[-10], m, 0)
            ests = (m, np.linalg.solve(s, m), np.linalg.solve(s + 0.5 * np.eye(n), m),
                    np.linalg.solve(s + 5 * np.eye(n), m), soft, top)
            out[r] = [corr2(b, mu) for b in ests]
        return out

    def sphere() -> np.ndarray:
        z = rng.normal(size=n)
        return theta * z / np.linalg.norm(z)

    def sparse() -> np.ndarray:
        mu = np.zeros(n)
        mu[rng.choice(n, 2, replace=False)] = theta / math.sqrt(2)
        return mu

    avg, spr = run(sphere), run(sparse)
    top = max(avg[:, j].mean() - 3 * avg[:, j].std() / math.sqrt(reps) for j in range(len(names)))
    check(top <= g, "no estimator beats the bound on average over all directions")
    log(f"  N=65, T=120, {reps} samples; bound {g:.4f}")
    for j, name in enumerate(names):
        log(f"    {name:16s} average over all directions {avg[:, j].mean():.4f} (se {avg[:, j].std() / math.sqrt(reps):.4f})"
            f"   if only two means differ from zero {spr[:, j].mean():.4f}")

    se = avg[:, 1].std() / math.sqrt(reps)
    check(abs(avg[:, 1].mean() - sample_kernel(theta, n, t)) < 4 * se,
          f"sample kernel: simulated mean agrees with Kan, Wang and Zheng ({sample_kernel(theta, n, t):.4f})")

    # E[s^2] for the angle of the posterior: at least 1/N (the sample mean is optimal), increasing in kappa (closed form)
    grid = np.linspace(-1, 1, 200001)[1:-1]
    low, step = math.inf, math.inf
    for dim in (3, 10, 65):
        vals = []
        for kappa in (0.0, 0.1, 0.3, 1.0, 3.0, 10.0, 30.0, 60.0):
            logw = kappa * (grid - 1) + 0.5 * (dim - 3) * np.log1p(-grid**2)
            w = np.exp(logw - logw.max())
            vals.append(float((w * grid**2).sum() / w.sum()))
        low, step = min(low, vals[0] * dim), min(step, float(np.diff(vals).min()))
    check(low > 1 - 1e-4, f"smallest N E[s^2] over posteriors = {low:.5f}, theory >= 1")
    check(step > 0, "E[s^2] increases with the length of the sample mean")


# ---------------------------------------------------------------------------
def clear(demand, w: float, supply: np.ndarray) -> float:
    """Price a of the up state (down state 1 - a) that clears a two-state, two-investor market."""
    lo, hi = 1e-9, 1 - 1e-9
    for _ in range(200):
        a = 0.5 * (lo + hi)
        q = np.array([a, 1 - a])
        total = float(q @ supply)
        x = demand(0, q, w * total) + demand(1, q, (1 - w) * total)
        lo, hi = (a, hi) if x[0] > supply[0] else (lo, a)
    return 0.5 * (lo + hi)


def wealth() -> None:
    log("== (e) price of the up state for active wealth shares .1 .3 .5 .7 .9 ==")
    shares = (0.1, 0.3, 0.5, 0.7, 0.9)
    beliefs = np.array([[0.75, 0.25], [0.25, 0.75]])
    same = np.array([0.5, 0.5])

    def log_beliefs(k, q, wk):
        return wk * beliefs[k] / q

    def crra(gammas):
        def demand(k, q, wk):
            x = (same / q) ** (1 / gammas[k])
            return wk * x / (q @ x)
        return demand

    def cara(k, q, wk):
        g = (1.0, 4.0)[k]
        x = np.log(same / q) / g
        return x + (wk - q @ x) / q.sum()

    risky = np.array([1.3, 0.8])
    cases = (("log, beliefs 3/4 and 1/4", log_beliefs, np.ones(2)),
             ("CRRA 1 and 5, same beliefs", crra((1.0, 5.0)), risky),
             ("CRRA 3 and 3, same beliefs", crra((3.0, 3.0)), risky),
             ("CARA 1 and 4, same beliefs", cara, risky))
    for name, demand, supply in cases:
        a = [clear(demand, w, supply) for w in shares]
        q = np.array([a[2], 1 - a[2]])
        tot = float(q @ supply)
        d = 1e-6
        slopes = [(demand(k, q, tot / 2 + d) - demand(k, q, tot / 2 - d)) / (2 * d) for k in (0, 1)]
        port = [demand(k, q, tot / 2) / (tot / 2) for k in (0, 1)]
        log(f"  {name}: " + " ".join(f"{v:.6f}" for v in a))
        log(f"     difference of marginal portfolios {np.abs(slopes[0] - slopes[1]).max():.6f},"
            f" of average portfolios {np.abs(port[0] - port[1]).max():.6f}")
        if demand is log_beliefs:
            check(max(abs(v - 0.25 - 0.5 * w) for v, w in zip(a, shares)) < 1e-9, "price = 1/4 + w/2")
        else:
            moves = max(a) - min(a) > 1e-9
            check(moves == (np.abs(slopes[0] - slopes[1]).max() > 1e-6), "price moves iff marginal portfolios differ")


if __name__ == "__main__":
    costs()
    spanning()
    estimation()
    wealth()
    RES_DIR.mkdir(parents=True, exist_ok=True)
    (RES_DIR / "sec2_conditions.txt").write_text("\n".join(LINES) + "\n")
    if FAILED:
        raise SystemExit(f"{len(FAILED)} checks failed")
