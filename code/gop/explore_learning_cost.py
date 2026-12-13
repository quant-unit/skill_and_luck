"""EXPLORATORY: why did the 25 size/value portfolios beat the formula?

Written after the result of test_learning_cost.py was known, so nothing here is a test.
Output: data/gop/results/learning_cost_exploratory.txt. See entry 8 in code/gop/LOG.md.
"""
import math
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import test_learning_cost as c


def returns(R, T, start, skip=0, mean="rolling", cov="rolling"):
    """Plug-in returns. skip: months between estimation and holding.
    mean/cov = 'full' uses the whole sample (hindsight, for diagnosis only)."""
    M, (n, N) = 12 * T, R.shape
    mf, Cf = R.mean(0), np.cov(R.T, bias=True)
    out = []
    for k in range(start, n):
        X = R[max(0, k - M - skip):k - skip]
        m = X.mean(0)
        C = np.cov(X.T, bias=True) if cov == "rolling" else Cf
        out.append(np.linalg.solve(C, m if mean == "rolling" else mf) @ R[k])
    return np.array(out)


def line(nm, R, start, use, sel=None, **kw):
    N = R.shape[1]
    s2 = c.s2_unbiased(R)
    F = []
    for T in use:
        x = returns(R, T, start, **kw)
        F.append(c.sharpe(x if sel is None else x[sel]))
    print(f"   {nm:46s} S={math.sqrt(12*s2):.2f} | realized " + " ".join(f"{f:5.2f}" for f in F)
          + " | formula " + " ".join(f"{c.predicted(s2, N, T):5.2f}" for T in use))


U, mkt = c.universes(c.RAW, 192607)
A, I = U["25 size/value"], U["49 industries"]
use, s = (5, 10, 20, 40), 480
print("windows of 5, 10, 20 and 40 years; judged on July 1966 to October 2026")
line("25 size/value, as in the test", A, s, use)
print(" 1. Means or covariances? ('full sample' uses hindsight)")
line("rolling means, full-sample covariance", A, s, use, cov="full")
line("full-sample means, rolling covariance", A, s, use, mean="full")
print(" 2. One era?")
h = 354
line("judged on 1966-1995", A, s, use, sel=slice(0, h))
line("judged on 1996-2026", A, s, use, sel=slice(h, None))
print(" 3. Stale prices or tiny stocks?")
for k in (1, 3, 12):
    line(f"estimates end {k} month(s) before holding", A, s, use, skip=k)
line("without the smallest fifth (20 portfolios)", A[:, 5:], s, use)
line("without the two smallest fifths (15 portfolios)", A[:, 10:], s, use)
line("largest fifth only (5 portfolios)", A[:, 20:], s, use)
print(" 4. Autocorrelation of monthly returns, average across portfolios")
ac = lambda R, L: np.mean([np.corrcoef(R[L:, j], R[:-L, j])[0, 1] for j in range(R.shape[1])])
H = A - np.outer(mkt, np.linalg.lstsq(mkt[:, None], A, rcond=None)[0][0])
HI = I - np.outer(mkt, np.linalg.lstsq(mkt[:, None], I, rcond=None)[0][0])
for nm, R in (("25 size/value, market removed", H), ("49 industries, market removed", HI)):
    print(f"   {nm:46s} lag 1: {ac(R, 1):+.3f}, lags 2-12: {np.mean([ac(R, L) for L in range(2, 13)]):+.3f}"
          f"   (s.e. of one value about {1/math.sqrt(len(R)):.3f})")
print(" 5. Simulated markets in which premia drift (N=25, constant covariance, 100 worlds each)")
print("    The formula gets the S that a full sample would estimate, as in the test.")
for S in (1.0, 1.5, 2.0):
    for hl in (5, 20, 50):
        sim, raw = c.simulate(S * S / 12, 25, 1204, 480, use, 100, seed=5, kappa=math.log(2) / hl)
        print(f"   true S={S}, half-life {hl:2d} years: realized " + " ".join(f"{f:5.2f}" for f in raw.mean(0))
              + f" | level gap {sim[:, 0].mean():+.2f}, length gap {sim[:, 1].mean():+.2f}"
              + f" | worlds with a level gap of at least +0.40: {np.mean(sim[:, 0] >= .40):.0%}")
