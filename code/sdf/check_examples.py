#!/usr/bin/env python3
"""
Checks of the examples and counterexamples that delimit the theorems of
"Beyond the Stochastic Discount Factor" in Sections 2, 4, 6 and 7 and in
Appendix D. Run one part by name or all of them:

    VECLIB_MAXIMUM_THREADS=1 python3 code/sdf/check_examples.py [financing support calibration nesting seeds]

  financing    Section 2: capacity with and without financing, one and two periods
  support      Theorem 4.2 and Remark 4.3: threshold for full support, saddle laws
  calibration  Theorem 6.3(b): largest shift of an unspanned price at a given divergence
  nesting      Theorem 7.1: exact replication cost at every size; a claim that cannot be replicated
  seeds        clearing simulation of Appendix D (Table 6) with twenty other seeds

Writes data/sdf/results/examples_<part>.txt. Needs NumPy only; `seeds` takes about
20 seconds, the others a second or two.
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np

OUT = Path(__file__).resolve().parents[2] / "data" / "sdf" / "results"
FAILED: list[str] = []


class Log:
    def __init__(self, part: str) -> None:
        self.f = open(OUT / f"examples_{part}.txt", "w")

    def __call__(self, msg: str = "") -> None:
        print(msg, flush=True)
        self.f.write(msg + "\n")

    def check(self, ok: bool, msg: str) -> None:
        self(f"  [{'ok' if ok else 'FAIL'}] {msg}")
        if not ok:
            FAILED.append(msg)


# ---------------------------------------------------------------------------
def financing() -> None:
    log = Log("financing")
    x = np.linspace(-3, 3, 600001)
    # one date: sure payoff 2 at price 1, cost x^2/2 paid today
    today = -x - x**2 / 2
    log(f"one period, nothing else traded: capacity {abs(today[x >= -1e-9].max()):.4f}")
    log.check(abs(today[x >= -1e-9].max()) < 1e-12, "zero")
    borrow = today + 2 * x                       # borrows the payoff at a zero rate
    log(f"one period with borrowing at zero interest: capacity {borrow.max():.6f} at x = {x[borrow.argmax()]:.3f}")
    log.check(abs(borrow.max() - .5) < 1e-9, "1/2")
    # two dates: price 1, then 2, cost x^2/2 at both dates
    first, second = -x - x**2 / 2, 2 * x - x**2 / 2
    total = first + second
    log(f"two periods with cash: capacity {total.max():.6f} at x = {x[total.argmax()]:.3f}")
    log.check(abs(total.max() - .25) < 1e-9, "1/4")
    ok = second >= -1e-12
    log(f"two periods, every date finances itself: capacity {abs(first[ok].max()):.6f}")
    log.check(abs(first[ok].max()) < 1e-12, "zero")


# ---------------------------------------------------------------------------
def kl(q: np.ndarray, p: np.ndarray) -> float:
    k = q > 0
    return float(np.sum(q[k] * np.log(q[k] / p[k])))


def worst_law(f: np.ndarray, p0: np.ndarray, eps: float) -> np.ndarray:
    """Law in the KL ball that minimizes the mean of f."""
    low = p0 * (f <= f.min() + 1e-14)
    if kl(low / low.sum(), p0) <= eps:
        return low / low.sum()
    lo, hi = 1e-9, 1e9
    for _ in range(300):
        m = math.sqrt(lo * hi)
        q = p0 * np.exp(-m * (f - f.min()))
        q /= q.sum()
        lo, hi = (m, hi) if kl(q, p0) < eps else (lo, m)
    return q


def support() -> None:
    log = Log("support")
    p0, y = np.full(4, .25), np.array([-1., 0, 0, 1])    # Y - R_f p_0
    log(f"threshold min -log(1-P0) = {-math.log(3/4):.4f}; min -log P0 = {math.log(4):.4f}")
    th = np.linspace(-.999, .999, 3997)
    for eps in (.05, .25, .7, 1.2):
        g = np.array([(q := worst_law(np.log1p(t * y), p0, eps)) @ np.log1p(t * y) for t in th])
        log.check(abs(th[g.argmax()]) < 1e-12 and np.sort(g)[-2] < g.max(), f"eps = {eps}: robust optimum at a hedge of {abs(th[g.argmax()]):.3f}")
    mid = np.array([0, .5, .5, 0])
    log.check(kl(mid, p0) < .7, f"law on the two middle states: divergence {kl(mid, p0):.4f} < 0.7")
    vals = np.log1p(np.outer(th, y)) @ mid
    log.check(np.ptp(vals) == 0, "every hedge has the same growth rate under it")
    # it minimizes the convex function sup_theta over the ball: the value of the game is zero
    rng = np.random.default_rng(3)
    sup = []
    for _ in range(3000):
        q = rng.dirichlet(np.full(4, .5))
        if kl(q, p0) <= .7:
            sup.append((np.log1p(np.outer(th, y)) @ q).max())
    log.check(min(sup) >= 0, f"sup over hedges under {len(sup)} random laws of the ball is at least {min(sup):.1e}, and zero under the middle law")
    tri = np.array([0, 1, 1, 1]) / 3
    g = np.log1p(np.outer(1 - np.logspace(-1, -8, 8), y)) @ tri
    log.check(bool(np.all(np.diff(g) > 0)), f"law on the last three states (divergence {kl(tri, p0):.4f}): growth rises to {g[-1]:.6f} = log(2)/3 at the open end of the hedges")
    for q0 in (.01, .1, .4):
        p = np.array([q0, *np.full(3, (1 - q0) / 3)])
        cond = p * np.array([0, 1, 1, 1])
        log.check(abs(kl(cond / cond.sum(), p) + math.log(1 - q0)) < 1e-14, f"state with probability {q0}: conditioning on the others costs -log(1-p)")


# ---------------------------------------------------------------------------
def calibration() -> None:
    log = Log("calibration")
    rng = np.random.default_rng(7)

    def extreme(p, h, u, d, sign):
        """Largest mean of sign*u over laws with the mean of h under p and divergence at most d."""
        c, lo, hi = p @ h, 0., 1.
        def tilt(b):
            a = 0.
            for _ in range(100):
                v = b * sign * u + a * h
                q = p * np.exp(v - v.max())
                q /= q.sum()
                m = q @ h
                a -= (m - c) / (q @ (h - m) ** 2)
                if abs(m - c) < 1e-15:
                    break
            return q
        while kl(tilt(hi), p) < d:
            hi *= 2
        for _ in range(80):
            b = (lo + hi) / 2
            lo, hi = (b, hi) if kl(tilt(b), p) < d else (lo, b)
        return tilt(lo) @ u

    for case in range(3):
        n = 12
        p, h, u = rng.dirichlet(np.full(n, 2.)), rng.normal(size=n), rng.normal(size=n)
        hc, uc = h - p @ h, u - p @ u
        res = uc - (p @ (uc * hc)) / (p @ hc**2) * hc
        sig = math.sqrt(p @ res**2)
        r = []
        for d in (1e-2, 1e-4, 1e-6):
            up, down = extreme(p, h, u, d, 1) - p @ u, p @ u - extreme(p, h, u, d, -1)
            r.append(max(up, down) / (sig * math.sqrt(2 * d)))
            log(f"  law {case}, d = {d:.0e}: largest shift up {up:.6f}, down {down:.6f}, sigma sqrt(2d) = {sig * math.sqrt(2 * d):.6f}")
        log.check(abs(r[-1] - 1) < 2e-3 and abs(r[-1] - 1) < abs(r[0] - 1), f"ratio to the first-order bound {r[0]:.4f}, {r[1]:.4f}, {r[2]:.4f}")
    # rare event of probability .1 independent of the calibrated coin, budget .02
    p = np.kron([.5, .5], [.9, .1])
    coin, rare = np.kron([1., 0], [1, 1]), np.kron([1., 1], [0, 1.])
    hi, lo = extreme(p, coin, rare, .02, 1), extreme(p, coin, rare, .02, -1)
    mid = (hi + lo) / 2
    log(f"  rare event, d = .02: prices in [{lo:.4f}, {hi:.4f}]; worst error {max(hi-.1, .1-lo):.4f} at the minimum-entropy price .1, {hi-mid:.4f} at {mid:.4f}")
    log.check(hi - .1 > .1 - lo, "the minimum-entropy price is not in the middle of the range")


# ---------------------------------------------------------------------------
def nesting() -> None:
    log = Log("nesting")
    # complete market with three states: the ask equals the replication cost at every size
    P, Y = np.array([.3, .45, .25]), np.array([[.8, 1.05, 1.3], [1.2, .9, 1.1]])
    R, W0 = 1.02, 1.
    # prices from a positive kernel with E[M] = 1/R
    M = np.array([1.3, .9, .82])
    M /= R * (P @ M)
    p, X = Y @ (P * M), np.array([.4, 0, 1.])
    Z = Y - R * p[:, None]

    def growth(W, H):
        """max over hedges of E log(W R + theta Z - H), Newton with a line search from the replicating hedge."""
        th = np.linalg.solve(np.vstack([Z, np.ones(3)]).T, H)[:2]
        w = W * R + th @ Z - H
        if w.min() <= 0:
            return -math.inf
        for _ in range(200):
            g, Hs = Z @ (P / w), (Z * (P / w**2)) @ Z.T
            st, t = np.linalg.solve(Hs, g), 1.
            while (new := W * R + (th + t * st) @ Z - H).min() <= 0 or P @ np.log(new) < P @ np.log(w) - 1e-15:
                t /= 2
                if t < 1e-14:
                    break
            th, w = th + t * st, W * R + (th + t * st) @ Z - H
            if np.abs(g).max() < 1e-13:
                break
        return float(P @ np.log(w))

    base = growth(W0, 0 * X)
    for q in (.01, .5, 3.):
        out = []
        for s in (1, -1):
            lo, hi = -10., 10.
            for _ in range(80):
                c = (lo + hi) / 2
                lo, hi = (lo, c) if growth(W0 + c, s * q * X) >= base else (c, hi)
            out.append(s * hi / q)
        log(f"  q = {q}: ask {out[0]:.10f}, bid {out[1]:.10f}, E[MX] = {P @ (M * X):.10f}")
        log.check(max(abs(o - P @ (M * X)) for o in out) < 1e-8, "equal at this size")
    # stock driven by B1 without drift, claim 1{B2_T > 0}: SDFs exp(-a B2_T - a^2 T/2) all price the stock
    x, wt = np.polynomial.hermite_e.hermegauss(120)
    wt /= wt.sum()
    vals = {a: .5 * (1 + math.erf(-a / math.sqrt(2))) for a in (0., -1., -2., -4.)}
    grid = np.linspace(0, 12, 200001)
    for a, v in vals.items():
        num = np.trapezoid(np.exp(-a * grid - a * a / 2 - grid**2 / 2) / math.sqrt(2 * math.pi), grid)
        log(f"  independent claim, T = 1, loading {a:+.0f} on the second factor: value {num:.6f} (closed form {v:.6f})")
        log.check(abs(num - v) < 1e-6, "agree")
    log.check(vals[-4.] > .9999, "GOP value 1/2, supremum over SDFs and superreplication cost 1")


# ---------------------------------------------------------------------------
def seeds() -> None:
    """Economy of check_monograph.py (Appendix D), solved for all seeds at once."""
    log = Log("seeds")
    T, burn = 5000, 200
    all_seeds = [20261228, *range(1, 21)]
    draws = np.stack([np.random.default_rng(s).standard_normal((T, 2)) for s in all_seeds], axis=2)
    gD, sD, R = .04 / 12, .06 / math.sqrt(12), math.exp(.02 / 12)
    ph1, vs, ph2, ze, wc, Lh, Ll = .68, 240., 1.8, 2., .25, 3., .35
    out = {}
    for compress in (True, False):
        S = len(all_seeds)
        D = np.ones(S)
        P = vs * D
        W = P / (.72 * ph1 + .28 * ph2)
        n1, n2 = .72 * W * ph1 / P, .28 * W * ph2 / P
        b1, b2, u = .72 * W - n1 * P, .28 * W - n2 * P, np.zeros(S)
        r = np.empty((T, S))
        clipped = 0
        for t in range(T):
            D = D * np.exp(gD + sD * draws[t, 0])
            u = .88 * u + .024 * draws[t, 1]
            f1 = np.clip(ph1 + u, .45, .90)
            clipped += np.sum(f1 != ph1 + u)

            def excess(p):
                W1, W2 = np.maximum(1e-6, n1 * (p + D) + b1 * R), np.maximum(1e-6, n2 * (p + D) + b2 * R)
                w = W2 / (W1 + W2)
                cap = np.full(S, Lh)
                if compress:
                    cap = np.where(w >= wc, Lh, Ll + (Lh - Ll) * (np.maximum(0, (w - .14) / (wc - .14))) ** 2.2)
                f2 = np.minimum(np.maximum(ph2 + ze * (vs * D / p - 1), 0), cap)
                return W1 * f1 + W2 * f2 - p, W1, W2, f2

            lo, hi = .15 * vs * D, 5 * vs * D
            while (bad := excess(lo)[0] < 0).any():
                lo = np.where(bad, .5 * lo, lo)
            while (bad := excess(hi)[0] > 0).any():
                hi = np.where(bad, 1.5 * hi, hi)
            for _ in range(48):
                m = .5 * (lo + hi)
                pos = excess(m)[0] > 0
                lo, hi = np.where(pos, m, lo), np.where(pos, hi, m)
            new = .5 * (lo + hi)
            _, W1, W2, f2 = excess(new)
            r[t] = np.log((new + D) / P)
            n1, n2 = W1 * f1 / new, W2 * f2 / new
            b1, b2, tot = W1 - n1 * new, W2 - n2 * new, W1 + W2
            b1 = b1 + .019 / 12 * tot - .032 / 12 * W1
            b2 = b2 + .0095 / 12 * tot - .048 / 12 * W2
            P = new
        x = r[burn:] - r[burn:].mean(0)
        sd = x.std(0)
        a = np.abs(r[burn:])
        ac = np.array([np.corrcoef(a[:-1, i], a[1:, i])[0, 1] for i in range(S)])
        out[compress] = sd * math.sqrt(12), (x**4).mean(0) / sd**4 - 3, ac
        lab = "compressing cap" if compress else "fixed cap"
        v, k, c = out[compress]
        log(f"  {lab}: seed of Table 6: volatility {v[0]:.2%}, excess kurtosis {k[0]:.3f}, autocorrelation of |r| {c[0]:.3f}")
        log(f"  {lab}: 20 other seeds: volatility {v[1:].min():.2%} to {v[1:].max():.2%}, kurtosis {k[1:].min():.2f} to {k[1:].max():.2f} "
            f"(median {np.median(k[1:]):.2f}), autocorrelation {c[1:].min():.3f} to {c[1:].max():.3f}; passive weight clipped in {clipped} months")
    log.check(abs(out[True][0][0] - .1618) < 1e-4 and abs(out[True][1][0] - 2.629) < 1e-3, "the seed of the table reproduces the table")
    log.check(bool(np.all(out[True][1] > out[False][1])), "excess kurtosis larger with the compressing cap for every seed")
    log.check(bool(np.all(out[True][2] > out[False][2])), "volatility clustering stronger with the compressing cap for every seed")


PARTS = dict(financing=financing, support=support, calibration=calibration, nesting=nesting, seeds=seeds)
if __name__ == "__main__":
    for name in sys.argv[1:] or PARTS:
        PARTS[name]()
    print("ALL CHECKS PASSED" if not FAILED else "FAILED: " + "; ".join(FAILED))
    sys.exit(bool(FAILED))
