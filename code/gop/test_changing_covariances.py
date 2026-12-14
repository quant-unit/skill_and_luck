"""Does the formula with changing covariances hold on returns we never used?
See prereg_changing_covariances.md.

    python3 code/gop/test_changing_covariances.py --selftest    known returns and invented premia only
    python3 code/gop/test_changing_covariances.py               the test itself, run once

Nothing is downloaded by this script. NumPy only.
"""
import argparse
import math
import multiprocessing as mp
import os
import pathlib
import sys

for _v in ("OMP_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import changing_covariances as k
import test_learning_cost as c
import test_premium_lifespan as t

SETS = {"size and momentum": "25_Portfolios_ME_Prior_12_2",
        "size and short-term reversal": "25_Portfolios_ME_Prior_1_0",
        "size and long-term reversal": "25_Portfolios_ME_Prior_60_13"}
FIRST, START, WINDOWS = 193101, 480, (5, 10, 20, 40)


def gaps(data):
    """Average over the sets of: realized minus predicted, averaged over windows; and the same for the
    longest minus the shortest window. First for the new formula, then for the old one."""
    Z = np.mean([k.gap(R, START, WINDOWS) for R in data], 0)
    new, old = Z[:, 0] - Z[:, 1], Z[:, 0] - Z[:, 2]
    return np.array([new.mean(), new[-1] - new[0], old.mean(), old[-1] - old[0]])


def history(args):
    """Months get a random sign, the same in all sets, then premia are added.
    'risk kept': constant premia, real path of risk (the new formula's world).
    'risk mixed': the same with shuffled months, so risk does not change over time (the old one's).
    'with risk': premia rise and fall with risk. A number: premia drift with that half-life in years."""
    seed, data, kind, S2 = args
    rng = np.random.default_rng([50, seed, 0 if S2 is None else int(100 * S2)])
    n = len(data[0])
    e, order, out = rng.choice((-1.0, 1.0), (n, 1)), rng.permutation(n), []
    for R in data:
        m, V = R.mean(0), np.cov(R.T)
        x = R - m
        s2 = c.s2_unbiased(R) if S2 is None else S2 / 12
        prem = m * math.sqrt(s2 / (m @ np.linalg.solve(V, m)))
        if kind == "risk mixed":
            x = x[order]
        elif kind == "with risk":
            q = np.einsum("ti,ti->t", x, np.linalg.solve(V, x.T).T)
            q = np.convolve(np.pad(q, 12, mode="edge"), np.ones(25) / 25, "valid")
            prem = prem * (q / q.mean())[:, None]
        elif kind != "risk kept":
            prem = t.drift(rng, n, len(m), 12 * s2, kind) @ np.linalg.cholesky(V).T
        out.append(prem + e * x)
    return gaps(out)


def bands(pool, data, worlds, S2=None):
    run = lambda kind: np.array(pool.map(history, [(s, data, kind, S2) for s in range(worlds)], chunksize=5))
    A, B = run("risk kept"), run("risk mixed")
    return A, B, np.quantile(A[:, :2], (0.0125, 0.9875), 0), np.quantile(B[:, 2], (0.025, 0.975))


def verdict(g, new, old):
    if ((g[:2] < new[0]) | (g[:2] > new[1])).any():
        return "FAILED"
    return "SUPPORTED" if g[2] < old[0] or g[2] > old[1] else "UNDECIDED"


def selftest(worlds=400):
    print("SELF-TEST: risk from the known 25 size/value portfolios, premia invented. One set instead of three.")
    U, _ = c.universes(c.RAW, FIRST)
    data, names = [U["25 size/value"]], ("FAILED", "UNDECIDED", "SUPPORTED")
    print(f"   share of {worlds} histories with each verdict: " + " | ".join(names))
    with mp.get_context("spawn").Pool() as pool:
        for S2 in (0.5, 1.0, 2.0, 4.0):
            _, _, new, old = bands(pool, data, 1000, S2)
            print(f"   S^2={S2}: new formula's bands [{new[0,0]:+.2f}, {new[1,0]:+.2f}] and [{new[0,1]:+.2f}, {new[1,1]:+.2f}], "
                  f"old formula's band [{old[0]:+.2f}, {old[1]:+.2f}]")
            for lbl, kind in (("premia constant, risk changes", "risk kept"), ("premia and risk constant", "risk mixed"),
                              ("premia rise and fall with risk", "with risk"), ("premia drift, half-life 5 years", 5),
                              ("premia drift, half-life 20 years", 20)):
                G = pool.map(history, [(s + 10**6, data, kind, S2) for s in range(worlds)], chunksize=5)
                v = [verdict(g, new, old) for g in G]
                print(f"      {lbl}: " + " | ".join(f"{np.mean([x == m for x in v]):.0%}" for m in names), flush=True)


def load(data):
    d, f, _ = c.load(data, c.FILES["factors"], None)
    rf, out = f[d >= FIRST, 3] / 100, {}
    for nm, stem in SETS.items():
        e, r, _ = c.load(data, stem, "Value Weight")
        assert np.array_equal(e[e >= FIRST], d[d >= FIRST]), nm
        r = r[e >= FIRST]
        ok = (r > -99).all(0)
        out[nm] = r[:, ok] / 100 - rf[:, None]
        print(f"   {nm}: {ok.sum()} of {len(ok)} portfolios have complete data from {FIRST} to {e[-1]}")
    return out


def report(pool, nm, data, worlds):
    g = gaps(data)
    A, B, new, old = bands(pool, data, worlds)
    p = lambda x, z: min(1.0, 2 * (1 + min(np.sum(z >= x), np.sum(z <= x))) / (1 + len(z)))
    print(f"   {nm}: {verdict(g, new, old)}")
    print(f"      new formula: gap {g[0]:+.2f}, band [{new[0,0]:+.2f}, {new[1,0]:+.2f}], p={p(g[0], A[:,0]):.3f}"
          f" | longest minus shortest {g[1]:+.2f}, band [{new[0,1]:+.2f}, {new[1,1]:+.2f}], p={p(g[1], A[:,1]):.3f}")
    print(f"      old formula: gap {g[2]:+.2f}, band [{old[0]:+.2f}, {old[1]:+.2f}], p={p(g[2], B[:,2]):.3f}", flush=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default=c.RAW)
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        selftest()
    else:
        U = load(a.data)
        for nm, R in U.items():
            Z = k.gap(R, START, WINDOWS)
            f = lambda j: " ".join(f"{x:+.2f}" for x in Z[:, j])
            print(f"   {nm}: S^2={12*c.s2_unbiased(R):.2f} | realized {f(0)} | new {f(1)} | old {f(2)} | v {f(5)}")
        with mp.get_context("spawn").Pool() as pool:
            print("PRIMARY TEST")
            report(pool, "three sets together", list(U.values()), 2000)
            print("SECONDARY (not decisive)")
            for nm, R in U.items():
                report(pool, nm, [R], 1000)
            if all(R.shape[1] == 25 for R in U.values()):
                report(pool, "three sets without the smallest fifth", [R[:, 5:] for R in U.values()], 1000)
