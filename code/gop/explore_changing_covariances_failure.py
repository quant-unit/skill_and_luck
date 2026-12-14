"""Why did long windows do worse than the new formula says? EXPLORATORY, written after the result of
test_changing_covariances.py was known. It cannot change that verdict.

    python3 code/gop/explore_changing_covariances_failure.py

A. The curve of premium_lifespan.py: how much squared Sharpe ratio is still alive after L months?
   p-value: share of histories with constant premia and the real path of risk in which the curve
   falls at least as much from lags 13-60 to lags 241-480.
B. Squared Sharpe ratio by era. p-value: share of histories with constant premia in which it falls at
   least as much from 1961-1990 to 1991-2026.
C. If every era had its own constant premia, how large would the gaps of the new formula be?
"""
import math
import multiprocessing as mp
import os
import pathlib
import sys

for _v in ("OMP_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import premium_lifespan as p
import test_changing_covariances as f
import test_learning_cost as c


ERAS = ((0, 360, "1931-1960"), (360, 720, "1961-1990"), (720, None, "1991-2026"))


def bands(R):
    """Curve by lag, then squared Sharpe ratio by era."""
    return np.concatenate([np.nanmean(p.products(R), 0), [12 * c.s2_unbiased(R[i:j]) for i, j, _ in ERAS]])


def by_era(args):
    """Gaps of the new formula when each era has its own premia, with the real path of risk."""
    seed, data = args
    rng = np.random.default_rng([61, seed])
    e, out = rng.choice((-1.0, 1.0), (len(data[0]), 1)), []
    for R in data:
        W = np.empty_like(R)
        for i, j, _ in ERAS:
            m = R[i:j].mean(0)
            s = math.sqrt(c.s2_unbiased(R[i:j]) / (m @ np.linalg.solve(np.cov(R[i:j].T), m)))
            W[i:j] = s * m + e[i:j] * (R[i:j] - m)
        out.append(W)
    return f.gaps(out)[:2]


def constant(args):
    seed, R = args
    rng = np.random.default_rng([60, seed])
    m = R.mean(0)
    s = math.sqrt(c.s2_unbiased(R) / (m @ np.linalg.solve(np.cov(R.T), m)))
    return bands(s * m + rng.choice((-1.0, 1.0), (len(R), 1)) * (R - m))


def main(k=600):
    U = f.load(c.RAW)
    known, _ = c.universes(c.RAW, f.FIRST)
    U["size and value (known)"] = known["25 size/value"]
    with mp.get_context("spawn").Pool() as pool:
        for nm, R in U.items():
            o, Z = bands(R), np.array(pool.map(constant, [(s, R) for s in range(k)], chunksize=5))
            fall, z = o[2] - o[5], Z[:, 2] - Z[:, 5]
            print(f"A. {nm}: " + " | ".join(f"{a}-{b}: {x:+.2f} (constant premia {y:.2f})" for (a, b), x, y in zip(p.BANDS[1:], o[1:], Z.mean(0)[1:])))
            print(f"      falls by {fall:+.2f} from 13-60 to 241-480, p={(1 + np.sum(z >= fall)) / (1 + k):.3f}")
            d, zd = o[7] - o[8], Z[:, 7] - Z[:, 8]
            print("B.    S^2 by era: " + " | ".join(f"{lbl}: {x:.2f} (constant premia {y:.2f})" for (_, _, lbl), x, y in zip(ERAS, o[6:], Z.mean(0)[6:]))
                  + f" | falls after 1990 by {d:+.2f}, p={(1 + np.sum(zd >= d)) / (1 + k):.3f}", flush=True)
        three = [U[nm] for nm in f.SETS]
        for lbl, data in [("three sets together", three)] + [(nm, [U[nm]]) for nm in f.SETS]:
            g, Z = f.gaps(data), np.array(pool.map(by_era, [(s, data) for s in range(k)], chunksize=5))
            print(f"C. {lbl}: average gap {g[0]:+.2f}, with premia by era {Z[:,0].mean():+.2f} (s.d. {Z[:,0].std():.2f})"
                  f" | longest minus shortest {g[1]:+.2f}, with premia by era {Z[:,1].mean():+.2f} ({Z[:,1].std():.2f})", flush=True)


if __name__ == "__main__":
    main()
