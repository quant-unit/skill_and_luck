"""Design study for test_premium_lifespan.py. Uses U.S. returns we already know and invented data,
never the three regions.

    python3 code/gop/explore_lifespan_design.py

1. How much of the surviving squared Sharpe ratio do 6 or 4 broad portfolios keep, against 25?
2. How often would each design tell permanent premia from premia with a half-life of 5 or 10 years?
3. The same when the height of the curve must be estimated from the data, with false alarms.
"""
import math
import multiprocessing as mp
import os
import pathlib
import sys

for v in ("OMP_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ.setdefault(v, "1")
import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import premium_lifespan as p
import test_learning_cost as c
import test_premium_lifespan as t

GRID = (0.25, 0.5, 1.0, 2.0, 3.0, 4.5)


def broad(R, sizes, values):
    """Average a 5x5 set into fewer portfolios. Columns run through value within size."""
    G = R.reshape(len(R), 5, 5)
    return np.stack([G[:, s][:, :, v].mean((1, 2)) for s in sizes for v in values], 1)


DESIGNS = {
    "25 portfolios": lambda R: R,
    "20, without the smallest fifth": lambda R: R[:, 5:],
    "6 (2 size, 3 value)": lambda R: broad(R, ([0, 1, 2], [3, 4]), ([0], [1, 2, 3], [4])),
    "6, without the smallest fifth": lambda R: broad(R, ([1, 2], [3, 4]), ([0], [1, 2, 3], [4])),
    "4 (2 size, 2 value)": lambda R: broad(R, ([0, 1, 2], [3, 4]), ([0, 1], [3, 4])),
}


def draw(args):
    """Average over three linked regions: value at lags 13-60 and 121-240."""
    seed, N, S2, life = args
    rng = np.random.default_rng([20, seed, N, int(100 * S2), 0 if math.isinf(life) else life])
    n = 436
    both = rng.standard_normal((n, N))
    vol = np.exp(0.5 * np.sin(np.arange(n) / 25))[:, None]
    return np.mean([t.curve(vol * (both + rng.standard_normal((n, N))) / math.sqrt(2)
                            + t.drift(rng, n, N, S2, life)) for _ in range(3)], 0)


def main():
    U, _ = c.universes(c.RAW, 192607)
    R = U["25 size/value"]
    print("1. U.S. DATA (already used, exploratory): surviving squared Sharpe ratio, standard errors in brackets")
    for nm, f in DESIGNS.items():
        for lbl, Y in (("since 1926", f(R)), ("since July 1990", f(R[768:]))):
            z = p.summary(p.products(Y)[:, 1:5])
            print(f"   {nm}, {lbl}: " + " | ".join(f"{a}-{b}: {m:+.2f} ({s:.2f})" for (a, b), (m, s) in zip(p.BANDS[1:5], z)))
    print("2. POWER (three linked regions, 436 months, 600 invented data sets per cell)")
    print("   Statistic A: late minus early. Statistic B: late alone. Limits assume the height of the curve is known.")
    k = 600
    with mp.get_context("spawn").Pool() as pool:
        for N in (25, 6, 4):
            Z = {}
            for life in (5, 10, math.inf):
                for S2 in GRID:
                    Z[life, S2] = np.array(pool.map(draw, [(s, N, S2, life) for s in range(k)], chunksize=10))
            for S2 in GRID:
                X, out = Z[math.inf, S2], []
                for life in (5, 10):
                    # the fading world with the same average height at lags 13-60
                    h = np.interp(X[:, 0].mean(), [Z[life, s][:, 0].mean() for s in GRID], GRID)
                    Y = np.array(pool.map(draw, [(s + 10**6, N, h, life) for s in range(k)], chunksize=10))
                    a = np.mean(X[:, 1] - X[:, 0] > np.quantile(Y[:, 1] - Y[:, 0], 0.95))
                    b = np.mean(X[:, 1] > np.quantile(Y[:, 1], 0.95))
                    out.append(f"half-life {life}: A {a:.0%}, B {b:.0%}")
                print(f"   N={N:2d}, permanent S^2={S2}: early {X[:,0].mean():.2f} (s.d. {X[:,0].std():.2f}), "
                      f"late {X[:,1].mean():.2f} ({X[:,1].std():.2f}) | told apart from " + "; ".join(out), flush=True)


def feasible(k=1500):
    print(f"3. POWER AND FALSE ALARMS WHEN THE HEIGHT IS ESTIMATED ({k} invented data sets per cell)")
    print("   'Found' means: early value too high for luck, and a half-life of H rejected, both at 5%.")
    grid = (0.25, 0.5, 1.0, 2.0, 3.0, 4.5, 7.0)
    with mp.get_context("spawn").Pool() as pool:
        for N, show in ((25, (1.0, 2.0, 3.0)), (6, (0.5, 1.0, 2.0))):
            go = lambda S2, life: np.array(pool.map(draw, [(s, N, S2, life) for s in range(k)], chunksize=10))
            alive = np.quantile(go(0, 5)[:, 0], 0.95)
            for H in (5, 10):
                Y = {S2: go(S2, H) for S2 in grid}
                fit = {x: y[: k // 2] for x, y in Y.items()}           # limits from one half of the draws
                height = [y[:, 0].mean() for y in fit.values()]
                stat = {"late minus early": lambda z: z[:, 1] - z[:, 0], "late alone": lambda z: z[:, 1]}
                for nm, g in stat.items():
                    lim = [np.quantile(g(y), 0.95) for y in fit.values()]
                    hit = lambda z: np.mean((z[:, 0] > alive) & (g(z) > np.interp(z[:, 0], height, lim)))
                    print(f"   N={N:2d}, H={H:2d}, {nm}: found if premia are permanent "
                          + ", ".join(f"{hit(go(x, math.inf)):.0%} (S^2={x:g})" for x in show)
                          + " | false alarms if H is true " + ", ".join(f"{hit(Y[x][k // 2:]):.1%}" for x in show), flush=True)


if __name__ == "__main__":
    main()
    feasible()
