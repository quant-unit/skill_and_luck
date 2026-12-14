"""Do size and value premia outside the U.S. fade, or do they stay? See prereg_premium_lifespan.md.

    python3 code/gop/test_premium_lifespan.py --selftest    simulated data only
    python3 code/gop/test_premium_lifespan.py               the test itself, run once

Nothing is downloaded by this script. NumPy only.
"""
import argparse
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

REGIONS = {"Europe": "Europe_25_Portfolios_ME_BE-ME", "Japan": "Japan_25_Portfolios_ME_BE-ME",
           "Asia Pacific without Japan": "Asia_Pacific_ex_Japan_25_Portfolios_ME_BE-ME"}
MC = 120                                     # months used for the covariance
LIVES = (5, math.inf, 10)                    # half-lives in years; inf means permanent; 10 is secondary
PILOT = 4.0                                  # S^2 used to calibrate the height of the curve


def curve(R):
    """Surviving squared Sharpe ratio at lags 13-60 and 121-240. Same as products() in
    premium_lifespan.py, but fast."""
    n, N = R.shape
    t = np.arange(MC, n)
    zero = np.zeros((1, N))
    C1 = np.vstack([zero, np.cumsum(R, 0)])
    C2 = np.concatenate([np.zeros((1, N, N)), np.cumsum(R[:, :, None] * R[:, None, :], 0)])
    m = (C1[t] - C1[t - MC]) / MC
    A = np.linalg.inv(C2[t] - C2[t - MC] - MC * m[:, :, None] * m[:, None, :])
    y = np.einsum("tij,tj->ti", A, R[t])
    W = R[t[:, None] - np.arange(13, 61)]
    u = math.sqrt(MC / (MC - 1)) * (W - m[:, None, :])
    uA = u @ A
    z = np.einsum("tli,ti->tl", W, y)
    z += np.einsum("tli,tli->tl", W, uA) * np.einsum("tli,ti->tl", u, y) / (1 - np.einsum("tli,tli->tl", u, uA))
    early = 12 * (MC - N - 3) * z.mean()
    s = t[t >= 240]
    far = (C1[s - 120] - C1[s - 240]) / 120
    late = 12 * (MC - N - 2) * np.einsum("ti,ti->t", far, y[s - MC]).mean()
    return early, late


def drift(rng, n, N, S2, life):
    if math.isinf(life):
        th = rng.standard_normal(N)
        return np.tile(math.sqrt(S2 / 12) * th / np.linalg.norm(th), (n, 1))
    phi, sd = math.exp(-math.log(2) / life / 12), math.sqrt(S2 / 12 / N)
    e, th = rng.standard_normal((n, N)), np.empty((n, N))
    th[0] = e[0]
    for t in range(1, n):
        th[t] = phi * th[t - 1] + math.sqrt(1 - phi**2) * e[t]
    return sd * th


def worlds(rng, data, S2, life, k):
    """k artificial histories: every month gets a random sign, the same in all regions, which removes
    all premia but keeps volatility and the links between regions. Then premia are added."""
    n = len(data[0])
    L = [np.linalg.cholesky(np.cov(R.T)) for R in data]
    out = np.empty((k, 2))
    for i in range(k):
        e = rng.choice((-1.0, 1.0), (n, 1))
        out[i] = np.mean([curve(e * R + (drift(rng, n, R.shape[1], S2, life) @ l.T if S2 else 0))
                          for R, l in zip(data, L)], 0)
    return out


def test(data, rng, k=1000, pilot=400, lives=LIVES):
    early, late = np.mean([curve(R) for R in data], 0)
    share = lambda x: (1 + x.sum()) / (1 + len(x))
    res = {"early": early, "late": late, "alive": share(worlds(rng, data, 0, 5, k)[:, 0] >= early)}
    for life in lives:
        if early <= 0:
            res[life] = math.nan
            continue
        height = worlds(rng, data, PILOT, life, pilot)[:, 0].mean() / PILOT
        Z = worlds(rng, data, early / height, life, k)
        res[life] = share(Z[:, 1] <= late) if math.isinf(life) else share(Z[:, 1] >= late)
    return res


def verdict(r):
    if not r["alive"] < 0.05:
        return "NOT ALIVE"
    if r[math.inf] < 0.05:
        return "FADES"
    return "LASTS" if r[5] < 0.05 else "UNDECIDED"


def one(args):
    """One invented data set of three linked regions, then the whole test."""
    seed, S2, life, k, pilot = args
    rng = np.random.default_rng([15, seed, int(10 * S2), 0 if math.isinf(life) else life])
    n, N = 436, 25
    both = rng.standard_normal((n, N))
    vol = np.exp(0.5 * np.sin(np.arange(n) / 25))[:, None]          # common swings in volatility
    data = [vol * (both + rng.standard_normal((n, N))) / math.sqrt(2) + drift(rng, n, N, S2, life) for _ in range(3)]
    return verdict(test(data, rng, k, pilot, LIVES[:2]))


def selftest():
    print("SELF-TEST ON INVENTED DATA (no real returns)")
    rng = np.random.default_rng(16)
    R = p.world(rng, 25, 436, 2, 5, 0.4)
    slow = np.nanmean(p.products(R, MC)[:, [2, 4]], 0)
    assert np.allclose(slow, curve(R)), (slow, curve(R))
    Q = rng.standard_normal((25, 25)) / 5 + np.eye(25)
    assert np.allclose(curve(R @ Q), curve(R))
    print("   fast code equals slow code, and repackaging the portfolios changes nothing: OK")
    names = ("NOT ALIVE", "UNDECIDED", "FADES", "LASTS")
    print("   share of 120 invented data sets with each verdict: " + " | ".join(names))
    with mp.get_context("spawn").Pool() as pool:
        for S2, life in ((0, 5), (1, 5), (2, 5), (3, 5), (2, 10), (1, math.inf), (2, math.inf), (3, math.inf)):
            v = pool.map(one, [(s, S2, life, 199, 100) for s in range(120)], chunksize=2)
            print(f"   S^2={S2}, half-life {life}: " + " | ".join(f"{np.mean([x == m for x in v]):.0%}" for m in names), flush=True)


def load(data):
    d, f, _ = c.load(data, c.FILES["factors"], None)
    out = {}
    for nm, stem in REGIONS.items():
        e, r, _ = c.load(data, stem, "Value Weight")
        both = np.intersect1d(d, e)
        r, rf = r[np.isin(e, both)], f[np.isin(d, both), 3] / 100
        ok = (r > -99).all(0)
        out[nm] = r[:, ok] / 100 - rf[:, None]
        print(f"   {nm}: {ok.sum()} of {len(ok)} portfolios have complete data from {both[0]} to {both[-1]}")
    assert len({len(R) for R in out.values()}) == 1
    return out


def report(nm, data, seed):
    r = test(data, np.random.default_rng(seed))
    print(f"   {nm}: {r['early']:+.2f} at lags 13-60, {r['late']:+.2f} at lags 121-240 | p-values: no premia {r['alive']:.3f}, "
          f"half-life 5 years {r[5]:.3f}, 10 years {r[10]:.3f}, permanent {r[math.inf]:.3f} | {verdict(r)}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default=c.RAW)
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        selftest()
    else:
        U = load(a.data)
        print("PRIMARY TEST")
        report("three regions", list(U.values()), 17)
        print("SECONDARY (not decisive)")
        for nm, R in U.items():
            report(nm, [R], 18)
        if all(R.shape[1] == 25 for R in U.values()):
            report("three regions without the smallest fifth", [R[:, 5:] for R in U.values()], 19)
        for nm, R in U.items():
            X = p.products(R, MC)[:, :5]
            print(f"   {nm}, whole curve: " + " | ".join(f"{a}-{b}: {m:+.2f} ({s:.2f})" for (a, b), (m, s) in zip(p.BANDS, p.summary(X))))
