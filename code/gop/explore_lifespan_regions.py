"""Why is the curve outside the U.S. low at 1-5 years and high at 10-20 years? EXPLORATORY, written
after the result of test_premium_lifespan.py was known. It cannot change that verdict.

    python3 code/gop/explore_lifespan_regions.py
"""
import math
import os
import pathlib
import sys

for v in ("OMP_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ.setdefault(v, "1")
import multiprocessing as mp

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import premium_lifespan as p
import test_learning_cost as c
import test_premium_lifespan as t

NAMES = ("13-60", "61-120", "121-240", "13-60 judged 2000-2010", "13-60 judged from July 2010",
         "61-120 judged from July 2010")


def stats(R):
    X = p.products(R, t.MC)
    m = lambda b, lo, hi=None: np.nanmean(X[lo:hi, b])
    return np.array([m(2, 0), m(3, 0), m(4, 0), m(2, 0, 240), m(2, 240), m(3, 240)])


def history(args):
    seed, data, S2 = args
    rng = np.random.default_rng([30, seed, int(100 * S2)])
    n = len(data[0])
    e = rng.choice((-1.0, 1.0), (n, 1))
    return np.mean([stats(e * R + (t.drift(rng, n, R.shape[1], S2, math.inf) @ np.linalg.cholesky(np.cov(R.T)).T if S2 else 0))
                    for R in data], 0)


def main(k=1000):
    U = t.load(c.RAW)
    us, _ = c.universes(c.RAW, 199007)
    print("A. SAME MONTHS, DIFFERENT LAGS")
    for nm, R in {**U, "U.S. (25 size/value, for comparison)": us["25 size/value"]}.items():
        print(f"   {nm}: " + " | ".join(f"{a}: {x:+.2f}" for a, x in zip(NAMES, stats(R))))
    with mp.get_context("spawn").Pool() as pool:
        for nm, data in (("three regions", list(U.values())), ("without the smallest fifth", [R[:, 5:] for R in U.values()])):
            run = lambda S2: np.array(pool.map(history, [(s, data, S2) for s in range(k)], chunksize=10))
            obs = np.mean([stats(R) for R in data], 0)
            Z = run(0)
            print(f"B. LUCK? {nm}, share of {k} histories without premia that reach the observed value")
            print("   " + " | ".join(f"{a}: {x:+.2f} (p={(1 + np.sum(z >= x)) / (1 + k):.3f})" for a, x, z in zip(NAMES, obs, Z.T)))
            if obs[0] + obs[2] <= 0 or nm != "three regions":
                continue
            print("C. COULD A FLAT LINE LOOK LIKE THIS? permanent premia of different size, share of histories")
            for S2 in (0.5, 1.0, 1.5, 2.0, 3.0):
                Y = run(S2)
                print(f"   S^2={S2}: mean {Y[:,0].mean():.2f} and {Y[:,2].mean():.2f} | 13-60 as low as observed {np.mean(Y[:,0] <= obs[0]):.3f}"
                      f" | 121-240 as high {np.mean(Y[:,2] >= obs[2]):.3f} | rises as much as observed {np.mean(Y[:,2] - Y[:,0] >= obs[2] - obs[0]):.3f}", flush=True)


if __name__ == "__main__":
    main()
