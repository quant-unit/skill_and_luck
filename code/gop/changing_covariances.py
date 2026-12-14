"""The learning-cost formula when volatilities and correlations change but premia do not.

    python3 code/gop/changing_covariances.py         invented data only
    python3 code/gop/changing_covariances.py --us    also the U.S. portfolios (EXPLORATORY)

Monthly returns r_t have constant premia mu and covariance Sigma_t. An investor estimates both from
the last M months and holds w = G m, with m the mean and G the (unbiased) inverse covariance of the
window. Given the path of covariances, and up to terms of order S^2/M,

    F = sqrt(12) * a / sqrt(b + v N / (M E)),        E = E(N, M) as before,
    a = mean of mu' G_t mu                squared Sharpe ratio promised by the window's covariances
    b = mean of mu' G_t Sigma_t G_t mu    risk actually taken for it (contains the cost 1/E)
    v = mean of tr(G_t Sigma_t) / N       how far today's risk exceeds the window's risk.

With constant Sigma: a = S^2, b = S^2 / E, v = 1, and the old formula returns. If covariances change,
a exceeds S^2 (months of low risk count more) and v exceeds 1 (the window is out of date).
a, b and v need no time order of premia: mu comes from all months, corrected for its own noise.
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
import test_learning_cost as c


def cost(N, M):
    return (M - N - 1) * (M - N - 4) / ((M - 2) * (M - N - 2))


def parts(R, T, start, prem=None, judge=slice(None)):
    """Realized returns of the investor and the inputs (a, b, v). prem: months that give mu
    (default all). judge: which of the months from start on are used."""
    M, (n, N) = 12 * T, R.shape
    t = np.arange(start, n)[judge]
    P = R if prem is None else R[prem]
    mu, V = P.mean(0), np.cov(P.T) / len(P)
    C1 = np.vstack([np.zeros((1, N)), np.cumsum(R, 0)])
    C2 = np.concatenate([np.zeros((1, N, N)), np.cumsum(R[:, :, None] * R[:, None, :], 0)])
    m = (C1[t] - C1[t - M]) / M
    G = (M - N - 2) * np.linalg.inv(C2[t] - C2[t - M] - M * m[:, :, None] * m[:, None, :])
    ret = np.einsum("ti,tij,tj->t", m, G, R[t])
    x = R[t] - R.mean(0)
    y = np.einsum("tij,tj->ti", G, x)
    Q = np.outer(mu, mu) - V                                   # unbiased for mu mu'
    a = np.einsum("ij,ij->", G.mean(0), Q)
    b = np.einsum("ti,ij,tj->t", y, Q, y).mean()
    v = np.einsum("ti,ti->t", x, y).mean() / N
    return ret, (a, b, v)


def new(abv, N, T):
    a, b, v = abv
    M = 12 * T
    return math.sqrt(12) * a / math.sqrt(max(b, 0) + v * N / (M * cost(N, M)))


def world(rng, n, N, S, common, own, half=3):
    """Constant premia; log volatility swings with a half-life in years: one swing shared by all
    sources (common) and one per source (own), which also moves the correlations of portfolios."""
    th = rng.standard_normal(N)
    th *= S / math.sqrt(12) / np.linalg.norm(th)
    phi = math.exp(-math.log(2) / 12 / half)
    e = rng.standard_normal((n, N + 1))
    l = np.empty_like(e)
    l[0] = e[0]
    for t in range(1, n):
        l[t] = phi * l[t - 1] + math.sqrt(1 - phi**2) * e[t]
    return th + np.exp(common * l[:, :1] + own * l[:, 1:] - common**2 - own**2) * rng.standard_normal((n, N))


def one(args):
    seed, N, S, common, own, use = args
    R = world(np.random.default_rng([40, seed]), 1204, N, S, common, own)
    s2, out = c.s2_unbiased(R), []
    for T in use:
        r, abv = parts(R, T, 480)
        out.append((c.sharpe(r), new(abv, N, T), c.predicted(s2, N, T), abv[0] * 12, abv[2]))
    return out


def check(pool, k=400):
    print(f"A. INVENTED DATA: 1,204 months, constant premia, judged from month 480 on, {k} worlds per row")
    R = world(np.random.default_rng(1), 1204, 25, 1, 0.3, 0.3)
    assert np.allclose(c.sharpe(parts(R, 10, 480)[0]), c.sharpe(c.plug_in(R, 10, 480)))
    print("   same investor as in test_learning_cost.py: OK")
    for N, use in ((25, (5, 10, 20, 40)), (40, (10, 20, 40))):
        for S in (0.6, 0.9, 1.5):
            for common, own in ((0, 0), (0.5, 0), (0, 0.4), (0.4, 0.4)):
                Z = np.array(pool.map(one, [(s, N, S, common, own, use) for s in range(k)], chunksize=5))
                f = lambda j: " ".join(f"{x:.2f}" for x in Z[:, :, j].mean(0))
                print(f"   N={N}, S={S}, swings common {common} own {own}: simulated {f(0)} | new {f(1)} | old {f(2)}"
                      f" | a/S^2 {Z[:,:,3].mean(0)[1]/S**2:.2f}, v {Z[:,:,4].mean(0)[1]:.2f}", flush=True)


def history(args):
    """The formula's own world with the real path of risk: constant premia, every month's surprise
    gets a random sign (the same for all portfolios)."""
    seed, R, start, use = args
    rng = np.random.default_rng([41, seed])
    m = R.mean(0)
    raw = m @ np.linalg.solve(np.cov(R.T), m)
    W = m * math.sqrt(c.s2_unbiased(R) / raw) + rng.choice((-1.0, 1.0), (len(R), 1)) * (R - m)
    return gap(W, start, use)


def gap(R, start, use):
    N, s2, out = R.shape[1], c.s2_unbiased(R), []
    for T in use:
        r, abv = parts(R, T, start)
        out.append((c.sharpe(r), new(abv, N, T), c.predicted(s2, N, T), 12 * abv[0], 12 * abv[1], abv[2]))
    return np.array(out)


def halves(R, start, use):
    """Average miss when all inputs come from the other half of the judged months."""
    N, n = R.shape[1], len(R)
    mid, miss = (n - start) // 2, []
    for here, other, months in ((slice(0, mid), slice(mid, None), slice(start + mid, n)),
                                (slice(mid, None), slice(0, mid), slice(start, start + mid))):
        s2 = c.s2_unbiased(R[months])
        F = [c.sharpe(parts(R, T, start, judge=here)[0]) for T in use]
        A = [new(parts(R, T, start, prem=months, judge=other)[1], N, T) for T in use]
        B = [c.predicted(s2, N, T) for T in use]
        miss.append((np.abs(np.subtract(F, A)).mean(), np.abs(np.subtract(F, B)).mean()))
    return np.mean(miss, 0)


def us(pool, k=1000):
    import test_premium_lifespan as t
    U, _ = c.universes(c.RAW, 192607)
    sets = {nm: (R, 480, [T for T in c.WINDOWS if 12 * T >= R.shape[1] + 24]) for nm, R in U.items()}
    sets["25 size/value without the smallest fifth"] = (U["25 size/value"][:, 5:], 480, list(c.WINDOWS))
    sets.update({nm: (R, 240, [5, 10, 20]) for nm, R in t.load(c.RAW).items()})
    print(f"B. REAL RETURNS, EXPLORATORY: all of them were used before (LOG.md, entries 8 and 13). {k} histories")
    print("   Gap: realized minus predicted, averaged over windows. Band: 95% of histories with constant premia")
    print("   and the real path of risk. Miss: average error when all inputs come from the other half.")
    total = []
    for nm, (R, start, use) in sets.items():
        o = gap(R, start, use)
        Z = np.array(pool.map(history, [(s, R, start, use) for s in range(k)], chunksize=5))
        f = lambda j: " ".join(f"{x:+.2f}" for x in o[:, j])
        print(f"   {nm} (N={R.shape[1]}, S^2={12*c.s2_unbiased(R):.2f}), windows {use}")
        print(f"      realized {f(0)} | new {f(1)} | old {f(2)} | a {f(3)} | b {f(4)} | v {f(5)}")
        for j, lbl in ((1, "new"), (2, "old")):
            g, z = (o[:, 0] - o[:, j]), (Z[:, :, 0] - Z[:, :, j])
            lo, hi = np.quantile(z.mean(1), (0.025, 0.975))
            l, zl = g[-1] - g[0], z[:, -1] - z[:, 0]
            pv = lambda x, y: min(1, 2 * min(np.mean(y >= x), np.mean(y <= x)))
            print(f"      {lbl}: gap {g.mean():+.2f}, band [{lo:+.2f}, {hi:+.2f}], p={pv(g.mean(), z.mean(1)):.3f}"
                  f" | longest minus shortest window {l:+.2f}, p={pv(l, zl):.3f}")
        h = halves(R, start, use)
        total.append(h)
        print(f"      miss from the other half: new {h[0]:.2f}, old {h[1]:.2f}", flush=True)
    total = np.array(total)
    print(f"   average miss from the other half, four U.S. sets: new {total[:4,0].mean():.2f}, old {total[:4,1].mean():.2f};"
          f" three regions: new {total[4:,0].mean():.2f}, old {total[4:,1].mean():.2f}")


def rival(args):
    """Histories with the real path of risk in which premia are not constant."""
    seed, R, start, use, kind, S2 = args
    rng = np.random.default_rng([42, seed, int(100 * S2)])
    n, m, V = len(R), R.mean(0), np.cov(R.T)
    x, raw = R - m, m @ np.linalg.solve(V, m)
    if kind == "shuffled":
        return gap(R[rng.permutation(n)], start, use)
    if kind == "risk":                                         # premia rise and fall with risk
        q = np.einsum("ti,ti->t", x, np.linalg.solve(V, x.T).T)
        q = np.convolve(np.pad(q, 12, mode="edge"), np.ones(25) / 25, "valid")
        prem = m * math.sqrt(S2 / 12 / raw) * (q / q.mean())[:, None]
    else:                                                      # premia drift, half-life in years
        import test_premium_lifespan as t
        prem = t.drift(rng, n, R.shape[1], S2, kind) @ np.linalg.cholesky(V).T
    return gap(rng.choice((-1.0, 1.0), (n, 1)) * x + prem, start, use)


def scrutinize(pool, k=600):
    U, _ = c.universes(c.RAW, 192607)
    R, start, use = U["25 size/value"], 480, list(c.WINDOWS)
    S2 = 12 * c.s2_unbiased(R)
    print(f"C. COULD THE NEW FORMULA HAVE FAILED? 25 size/value portfolios, {k} histories per row")
    print("   Rejected: average gap or longest-minus-shortest gap outside its band, 2.5% each.")
    g = lambda Z: np.stack([(Z[:, :, 0] - Z[:, :, 1]).mean(1),
                            (Z[:, -1, 0] - Z[:, -1, 1]) - (Z[:, 0, 0] - Z[:, 0, 1])], 1)
    N0 = g(np.array(pool.map(history, [(s + 5000, R, start, use) for s in range(1000)], chunksize=5)))
    lo, hi = np.quantile(N0, 0.0125, 0), np.quantile(N0, 0.9875, 0)
    rows = [("premia constant (formula true)", None, S2), ("premia rise and fall with risk", "risk", S2),
            ("premia drift, half-life 5 years", 5, S2), ("premia drift, half-life 5 years, S^2=2", 5, 2.0),
            ("premia drift, half-life 20 years, S^2=2", 20, 2.0)]
    for nm, kind, q in rows:
        jobs = [(s, R, start, use) if kind is None else (s, R, start, use, kind, q) for s in range(k)]
        Z = np.array(pool.map(history if kind is None else rival, jobs, chunksize=5))
        d = g(Z)
        print(f"   {nm}: rejected {np.mean(((d < lo) | (d > hi)).any(1)):.0%} | realized "
              + " ".join(f"{x:.2f}" for x in Z[:, :, 0].mean(0)) + " | new " + " ".join(f"{x:.2f}" for x in Z[:, :, 1].mean(0)), flush=True)
    Z = np.array(pool.map(rival, [(s, R, start, use, "shuffled", 0) for s in range(k)], chunksize=5))
    print("D. SHUFFLED MONTHS: realized " + " ".join(f"{x:.2f}" for x in Z[:, :, 0].mean(0)) + " | new "
          + " ".join(f"{x:.2f}" for x in Z[:, :, 1].mean(0)) + " | old " + " ".join(f"{x:.2f}" for x in Z[:, :, 2].mean(0)))
    print("E. VOLATILITY OR CORRELATIONS? Sharpe ratio realized with rolling means and three kinds of covariance")
    print("   (shape of the full sample uses hindsight)")
    for nm in ("25 size/value", "49 industries", "100 size/value"):
        R = U[nm]
        N, n, t = R.shape[1], len(R), np.arange(480, len(R))
        x = R - R.mean(0)
        P = np.linalg.inv(np.cov(R.T))
        q = np.concatenate([[0], np.cumsum(np.einsum("ti,ij,tj->t", x, P, x) / N)])
        C1 = np.vstack([np.zeros((1, N)), np.cumsum(R, 0)])
        for T in [T for T in c.WINDOWS if 12 * T >= N + 24]:
            M = 12 * T
            fix = np.einsum("ti,ij,tj->t", (C1[t] - C1[t - M]) / M, P, R[t])
            print(f"   {nm}, T={T}: constant {c.sharpe(fix):.2f} | overall volatility changes {c.sharpe(fix / ((q[t] - q[t - M]) / M)):.2f}"
                  f" | everything changes {c.sharpe(parts(R, T, 480)[0]):.2f}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--us", action="store_true")
    a_ = ap.parse_args()
    with mp.get_context("spawn").Pool() as pool:
        check(pool)
        if a_.us:
            us(pool)
            scrutinize(pool)
