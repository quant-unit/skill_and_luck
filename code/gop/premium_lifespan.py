"""How long do premia live? Formula, estimator, and both checked on simulated data.

    python3 code/gop/premium_lifespan.py            simulated data only
    python3 code/gop/premium_lifespan.py --us       also the U.S. portfolios (EXPLORATORY) and the
                                                    power of a new test on three untouched regions

Curve.   gamma(L) = 12 * E[ r_{t-L}' Sigma_t^{-1} r_t ] (monthly returns) is the squared annual
         Sharpe ratio that is still alive after L months. Constant premia give a flat line at S^2.
Formula. An investor with a window of M months and n = N/T (T = M/12) has
             F^2 = E(N,M) * A^2 / (v n + G),
         A = mean of gamma(1..M), G = mean of gamma(|i-j|) over pairs in the window,
         v = E tr(Sigma_t^{-1} Sigma_window)/N, which is 1 if covariances do not change.
         With gamma = S^2 and v = 1 this is the formula that failed in entry 8 of LOG.md.
CAUTION. A is, by construction, the average return of the window strategy. A curve measured on some
         data can therefore not be tested on the same data. Only its shape, or new data, can.
"""
import argparse
import math
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import test_learning_cost as c

BANDS = ((1, 1), (2, 12), (13, 60), (61, 120), (121, 240), (241, 480))


def formula(gamma, N, T, v=1.0):
    """gamma: function of the lag in months."""
    M = 12 * T
    g = np.array([gamma(L) for L in range(M + 1)])
    A = g[1:].mean()
    G = (2 * np.sum((M - np.arange(1, M)) * g[1:M]) + M * g[0]) / M**2
    eff = (M - N - 1) * (M - N - 4) / ((M - 2) * (M - N - 2))
    return math.sqrt(eff) * A / math.sqrt(v * N / T + G)


def products(R, Mc=120):
    """x[t, b]: r_t against the average of r_{t-j} over lags j in band b, whitened with the
    centred covariance of the Mc months before t. A lagged month inside that window is taken out
    of the covariance (leave-one-out), so every lag is measured without bias. Annual units."""
    n, N = R.shape
    X = np.full((n, len(BANDS)), np.nan)
    for t in range(Mc, n):
        W = R[t - Mc:t]
        D = W - W.mean(0)
        Ai = np.linalg.inv(D.T @ D)
        y = Ai @ R[t]
        z = (R[max(0, t - 480):t] @ y)[::-1]          # lag 1 first
        u = math.sqrt(Mc / (Mc - 1)) * D               # removing month j subtracts u_j u_j'
        uA = u @ Ai
        fix = np.einsum("ij,ij->i", W, uA) * (u @ y) / (1 - np.einsum("ij,ij->i", u, uA))
        z[:Mc] = (z[:Mc] + fix[::-1]) * (Mc - N - 3)
        z[Mc:] *= Mc - N - 2
        for b, (lo, hi) in enumerate(BANDS):
            if t >= hi:
                X[t, b] = 12 * z[lo - 1:hi].mean()
    return X


def summary(X, lags=36):
    """Mean and Newey-West standard error of each band."""
    out = []
    for x in X.T:
        x = x[~np.isnan(x)]
        e = x - x.mean()
        s = e @ e / len(e) + 2 * sum((1 - k / (lags + 1)) * (e[k:] @ e[:-k]) / len(e) for k in range(1, lags + 1))
        out.append((x.mean(), math.sqrt(max(s, 0) / len(e))))
    return out


def world(rng, N, n, S, hl, vol=0.0):
    """Monthly returns. Premia drift with half-life hl (years). vol: size of slow swings in the
    log volatility of each asset (half-life three years), with the premium per asset unchanged."""
    phi, sd = math.exp(-math.log(2) / hl / 12), S / math.sqrt(12 * N)
    pv = math.exp(-math.log(2) / 36)
    th, lv = sd * rng.standard_normal(N), vol * rng.standard_normal(N)
    if hl > 1e5:                                      # permanent premia: exactly S in every world
        th *= S / math.sqrt(12) / (np.linalg.norm(th) or 1)
    R = np.empty((n, N))
    for t in range(n):
        R[t] = th + np.exp(lv - vol**2) * rng.standard_normal(N)
        th = phi * th + sd * math.sqrt(1 - phi**2) * rng.standard_normal(N)
        lv = pv * lv + vol * math.sqrt(1 - pv**2) * rng.standard_normal(N)
    return R


def check():
    rng = np.random.default_rng(12)
    N, n, use = 25, 1204, (5, 10, 20, 40)
    print("A. FORMULA AGAINST SIMULATION (N=25, 150 worlds, monthly, covariance estimated)")
    for S, hl in ((1, 5), (2, 5), (2, 20), (2, 50)):
        F = []
        for _ in range(150):
            R = world(rng, N, n, S, hl)
            F.append([c.sharpe(c.plug_in(R, T, 480)) for T in use])
        g = lambda L: S * S * math.exp(-math.log(2) * L / 12 / hl)
        print(f"   S={S}, half-life {hl:2d}: simulated " + " ".join(f"{f:.2f}" for f in np.mean(F, 0))
              + " | formula " + " ".join(f"{formula(g, N, T):.2f}" for T in use)
              + " | old formula with the same S " + " ".join(f"{c.predicted(S*S/12, N, T):.2f}" for T in use))
    print("B. ESTIMATOR AGAINST THE TRUTH (N=25, 1,204 months, 150 worlds; mean, s.d., average s.e.)")
    for S, hl, vol in ((0, 5, 0.0), (2, 5, 0.0), (2, 1e6, 0.0), (0, 5, 0.4), (2, 5, 0.4)):
        Z = np.array([summary(products(world(rng, N, n, S, hl, vol))) for _ in range(150)])
        jen = math.exp(4 * vol**2)                    # if today's volatility were known
        true = [S * S * jen * np.mean([math.exp(-math.log(2) * L / 12 / hl) for L in range(a, b + 1)]) for a, b in BANDS]
        print(f"   S={S}, half-life {hl:g}, volatility swings {vol}:")
        for (a, b), m, s, se, q in zip(BANDS, Z[:, :, 0].mean(0), Z[:, :, 0].std(0), Z[:, :, 1].mean(0), true):
            print(f"      lags {a:3d}-{b:3d}: {m:+.2f} (true {q:.2f}), s.d. {s:.2f}, reported s.e. {se:.2f}")


def lifespans(N, n, early, late, label, vol=0.0, worlds=200):
    """Which half-lives are compatible with a curve that has not fallen at lags 241-480?
    S is set so that the simulated curve has the observed height at lags 13-60."""
    rng = np.random.default_rng(13)
    print(f"   {label}: observed {early:+.2f} at lags 13-60 and {late:+.2f} at lags 241-480 (volatility swings {vol})")
    for hl in (5, 10, 20, 40, 1e6):
        unit = np.mean([math.exp(-math.log(2) * L / 12 / hl) for L in range(13, 61)]) * (math.exp(2 * vol**2) if vol else 1)
        Z = np.array([summary(products(world(rng, N, n, math.sqrt(early / unit), hl, vol)))for _ in range(worlds)])[:, :, 0]
        d = Z[:, 5] - Z[:, 2]
        print(f"      half-life {hl:>9g} years: simulated {Z[:,2].mean():.2f} -> {Z[:,5].mean():.2f}; "
              f"share of worlds that fall as little as observed {np.mean(d >= late - early):.3f}")


def investor(R, T, Mc=120, start=480):
    """Returns of the investor the formula describes: mean from T years, covariance from Mc months."""
    M, out = 12 * T, []
    for t in range(start, len(R)):
        w = np.linalg.solve(np.cov(R[t - Mc:t].T), R[t - M:t].mean(0))
        out.append(w @ R[t])
    return np.array(out)


def us():
    U, mkt = c.universes(c.RAW, 192607)
    fmt = lambda X: " | ".join(f"{a}-{b}: {m:+.2f} ({s:.2f})" for (a, b), (m, s) in zip(BANDS, summary(X)))
    print("C. U.S. PORTFOLIOS, EXPLORATORY (these returns were already used in entry 8 of LOG.md)")
    sets = {"25 size/value": U["25 size/value"], "25 size/value without the smallest fifth": U["25 size/value"][:, 5:],
            "49 industries": U["49 industries"], "100 size/value": U["100 size/value"], "market alone": mkt[:, None]}
    for nm, R in sets.items():
        for Mc in (120, 240):
            if Mc >= R.shape[1] + 40:
                print(f"   {nm}, covariance from {Mc} months: {fmt(products(R, Mc))}")
    R = sets["25 size/value"]
    X, h = products(R), len(R) // 2
    print(f"   25 size/value, months up to {h}: {fmt(X[:h])}")
    print(f"   25 size/value, later months: {fmt(X[h:])}")
    print("D. WHICH LIFESPANS DOES THE FLAT LINE RULE OUT? (simulated, 200 worlds)")
    for nm in ("25 size/value", "25 size/value without the smallest fifth"):
        R = sets[nm]
        z = summary(products(R))
        for vol in (0.0, 0.4):
            lifespans(R.shape[1], len(R), z[2][0], z[5][0], nm, vol)
    print("E. OLD AND NEW FORMULA AGAINST THE U.S. DATA (windows of 5, 10, 20, 40 years)")
    print("   'same months': the curve and the returns come from the same months, so this is partly circular.")
    print("   'other half': the curve comes from the other half of the judged months.")
    miss = {"old": [], "new": []}
    for nm in ("25 size/value", "25 size/value without the smallest fifth", "49 industries"):
        R = sets[nm]
        N, X = R.shape[1], products(R)[480:]
        F = {T: investor(R, T) for T in (5, 10, 20, 40)}
        m = len(X) // 2
        E = (120 - N - 1) * (120 - N - 4) / ((120 - 2) * (120 - N - 2))

        def new(Y, T):
            g = np.nanmean(Y, 0)
            curve = lambda L: g[1] if L <= 12 else g[next(b for b, (lo, hi) in enumerate(BANDS) if L <= hi)]
            M = 12 * T                               # formula() uses E(N, M); this investor has E(N, 120)
            own = (M - N - 1) * (M - N - 4) / ((M - 2) * (M - N - 2))
            return formula(curve, N, T) * math.sqrt(E / own)

        row = lambda f: " ".join(f"{f(T):+.2f}" for T in (5, 10, 20, 40))
        s2 = c.s2_unbiased(R)
        print(f"   {nm}: realized {row(lambda T: c.sharpe(F[T]))} | old formula {row(lambda T: c.predicted(s2, N, T))}"
              f" | new, same months {row(lambda T: new(X, T))}")
        for half, here, other in (("first", slice(0, m), slice(m, None)), ("second", slice(m, None), slice(0, m))):
            so = c.s2_unbiased(R[480:][other])
            f, o, w = (np.array([g(T) for T in (5, 10, 20, 40)]) for g in
                       (lambda T: c.sharpe(F[T][here]), lambda T: c.predicted(so, N, T), lambda T: new(X[other], T)))
            miss["old"].append(np.abs(f - o).mean())
            miss["new"].append(np.abs(f - w).mean())
            show = lambda x: " ".join(f"{v:+.2f}" for v in x)
            print(f"      {half} half realized {show(f)} | from the other half: old {show(o)}, new {show(w)}"
                  f" | average miss: old {miss['old'][-1]:.2f}, new {miss['new'][-1]:.2f}")
    print(f"   average miss over all six rows: old {np.mean(miss['old']):.2f}, new {np.mean(miss['new']):.2f}")


def power(n=436, S2=2.1, worlds=600):
    """Could regions with data since July 1990 decide it? 25 portfolios each, regions independent."""
    rng = np.random.default_rng(14)
    print(f"F. POWER OF A NEW TEST ON UNTOUCHED REGIONS ({n} months, S^2 = {S2} at lags 13-60, level 5%)")
    Z = {}
    for nm, hl in (("nothing", None), ("half-life 5", 5), ("half-life 10", 10), ("permanent", 1e6)):
        unit = 1 if hl is None else np.mean([math.exp(-math.log(2) * L / 12 / hl) for L in range(13, 61)])
        S = 0 if hl is None else math.sqrt(S2 / unit)
        Z[nm] = np.array([np.nanmean(products(world(rng, 25, n, S, hl or 5))[:, [2, 4]], 0) for _ in range(worlds)])
    for k in (1, 3):
        P = {nm: z.reshape(-1, k, 2).mean(1) for nm, z in Z.items()}
        early = np.mean(P["permanent"][:, 0] > np.quantile(P["nothing"][:, 0], 0.95))
        late = {h: np.mean(P["permanent"][:, 1] > np.quantile(P[h][:, 1], 0.95)) for h in ("nothing", "half-life 5", "half-life 10")}
        print(f"   {k} region(s): premia alive at lags 13-60 found in {early:.0%}; permanent premia told apart at lags 121-240 from "
              + ", ".join(f"{h} in {v:.0%}" for h, v in late.items()))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--us", action="store_true")
    a = ap.parse_args()
    check()
    if a.us:
        us()
        power()
