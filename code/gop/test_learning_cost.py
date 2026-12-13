"""Test of prediction 1 in Appendix C, following prereg_learning_cost.md in this folder.

    python3 -I code/gop/test_learning_cost.py --selftest    simulated data only
    python3 -I code/gop/test_learning_cost.py               the test itself

Reads the four files from Kenneth French's library in data/gop/raw (sources and
checksums in data/gop/README.md). NumPy only. Nothing is downloaded by this script.
"""
import argparse
import math
import pathlib

import numpy as np

RAW = pathlib.Path(__file__).resolve().parents[2] / "data" / "gop" / "raw"
WINDOWS = (5, 10, 20, 40)
LEVEL = 0.05 / 6
FILES = {
    "factors": "F-F_Research_Data_Factors",
    "25 size/value": "25_Portfolios_5x5",
    "49 industries": "49_Industry_Portfolios",
    "100 size/value": "100_Portfolios_10x10",
}


# ---------------------------------------------------------------- theory
def s2_unbiased(R):
    """Unbiased monthly squared Sharpe ratio of the tangency portfolio."""
    M, N = R.shape
    mu = R.mean(0)
    X = R - mu
    t2 = mu @ np.linalg.solve(X.T @ X / M, mu)
    return max(((M - N - 2) * t2 - N) / M, 0.0)


def predicted(s2, N, T):
    M = 12 * T
    eff = (M - N - 1) * (M - N - 4) / ((M - 2) * (M - N - 2))
    return math.sqrt(12 * s2 * eff * s2 / (s2 + N / M)) if s2 > 0 else 0.0


# ---------------------------------------------------------------- strategy
def sharpe(x):
    return math.sqrt(12) * x.mean() / x.std(ddof=1)


def plug_in(R, T, start, mkt=None):
    """Out-of-sample returns of inv(Sigma_hat) mu_hat from rolling windows."""
    M, (n, N) = 12 * T, R.shape
    t = np.arange(start, n)
    c1 = np.vstack([np.zeros(N), np.cumsum(R, 0)])
    mu = (c1[t] - c1[t - M]) / M
    if mkt is not None:
        cm = np.concatenate([[0], np.cumsum(mkt)])
        cmm = np.concatenate([[0], np.cumsum(mkt**2)])
        crm = np.vstack([np.zeros(N), np.cumsum(R * mkt[:, None], 0)])
        mm = (cm[t] - cm[t - M]) / M
        vm = (cmm[t] - cmm[t - M]) / M - mm**2
        beta = ((crm[t] - crm[t - M]) / M - mu * mm[:, None]) / vm[:, None]
    out = np.empty(len(t))
    S = R[start - M:start].T @ R[start - M:start]
    for i, k in enumerate(t):
        if i:
            S += np.outer(R[k - 1], R[k - 1]) - np.outer(R[k - 1 - M], R[k - 1 - M])
        C = S / M - np.outer(mu[i], mu[i])
        if mkt is None:
            out[i] = np.linalg.solve(C, mu[i]) @ R[k]
        else:
            b = beta[i]
            w = np.linalg.solve(C - vm[i] * np.outer(b, b) + 1e-12 * np.eye(N), mu[i] - b * mm[i])
            out[i] = w @ (R[k] - b * mkt[k])
    return out


def plug_in_batch(R, T, start):
    """plug_in for many simulated worlds at once; R has shape (worlds, months, N)."""
    M, (W, n, N) = 12 * T, R.shape
    out = np.empty((W, n - start))
    S = np.einsum("wti,wtj->wij", R[:, start - M:start], R[:, start - M:start])
    m = R[:, start - M:start].sum(1)
    for i, k in enumerate(range(start, n)):
        if i:
            a, b = R[:, k - 1], R[:, k - 1 - M]
            S += a[:, :, None] * a[:, None, :] - b[:, :, None] * b[:, None, :]
            m += a - b
        mu = m / M
        w = np.linalg.solve(S / M - mu[:, :, None] * mu[:, None, :], mu[:, :, None])[:, :, 0]
        out[:, i] = np.einsum("wi,wi->w", w, R[:, k])
    return out


def gaps(F, P):
    return float(np.mean(F - P)), float((F[-1] - F[0]) - (P[-1] - P[0]))


def simulate(s2, N, n, start, windows, worlds, seed=1, kappa=None):
    """Level gap, length gap, oracle gap in worlds with |theta|^2 = s2 (monthly).

    By affine invariance Sigma = I and theta along one axis lose no generality.
    With kappa (per year) premia drift around zero instead (power analysis only).
    """
    rng = np.random.default_rng(seed)
    res, raw = [], []
    batch = max(1, min(worlds, int(4e7 / (n * N))))
    done = 0
    while done < worlds:
        b = min(batch, worlds - done)
        R = rng.standard_normal((b, n, N))
        if kappa is None:
            R[:, :, 0] += math.sqrt(s2)
            oracle = R[:, start:, 0]
        else:
            phi, sd = math.exp(-kappa / 12), math.sqrt(s2 / N)
            th = sd * rng.standard_normal((b, N))
            oracle = np.empty((b, n - start))
            for t in range(n):
                R[:, t] += th
                if t >= start:
                    oracle[:, t - start] = np.einsum("wi,wi->w", th, R[:, t])
                th = phi * th + sd * math.sqrt(1 - phi**2) * rng.standard_normal((b, N))
        outs = [plug_in_batch(R, T, start) for T in windows]
        for w in range(b):
            e = s2_unbiased(R[w])
            F = np.array([sharpe(o[w]) for o in outs])
            P = np.array([predicted(e, N, T) for T in windows])
            res.append((*gaps(F, P), sharpe(oracle[w]) - math.sqrt(12 * e)))
            raw.append(F)
        done += b
    return np.array(res), np.array(raw)


def evaluate(name, R, start, windows, worlds, mkt=None, level=LEVEL):
    n, N = R.shape
    use = [T for T in windows if 12 * T >= N + 24]
    if mkt is None:
        s2 = s2_unbiased(R)
    else:
        s2 = max(s2_unbiased(np.column_stack([R, mkt])) - s2_unbiased(mkt[:, None]), 0.0)
    F = np.array([sharpe(plug_in(R, T, start, mkt)) for T in use])
    P = np.array([predicted(s2, N, T) for T in use])
    lev, length = gaps(F, P)
    sim, _ = simulate(s2, N, n, start, use, worlds)
    q = lambda x, a: np.quantile(x, a)
    bl = q(sim[:, 0], [level / 2, 1 - level / 2])
    bg = q(sim[:, 1], [level / 2, 1 - level / 2])
    free = F.mean() - math.sqrt(12 * s2)
    bf = q(sim[:, 2], level)
    p2 = lambda x, v: min(1.0, 2 * min((np.sum(x <= v) + 1), (np.sum(x >= v) + 1)) / (len(x) + 1))
    print(f"\n{name}: N={N}, months={n}, judged on {n-start}, estimated S={math.sqrt(12*s2):.2f}")
    print("   window     " + "".join(f"{T:>8d}" for T in use))
    print("   realized F " + "".join(f"{x:8.2f}" for x in F))
    print("   predicted F" + "".join(f"{x:8.2f}" for x in P))
    print(f"   level gap  {lev:+.2f}  band [{bl[0]:+.2f}, {bl[1]:+.2f}]  p={p2(sim[:,0], lev):.4f}")
    print(f"   length gap {length:+.2f}  band [{bg[0]:+.2f}, {bg[1]:+.2f}]  p={p2(sim[:,1], length):.4f}")
    print(f"   'learning is free' gap {free:+.2f}, rejected below {bf:+.2f}: {'REJECTED' if free < bf else 'not rejected'}")
    bad = not (bl[0] <= lev <= bl[1]) or not (bg[0] <= length <= bg[1])
    return dict(F=F, P=P, use=use, bad=bad, free=free < bf, s2=s2)


def shuffled(name, R, start, use, F, reps=500, seed=2):
    rng = np.random.default_rng(seed)
    n, N = R.shape
    X = np.stack([R[rng.permutation(n)] for _ in range(reps)]) if n * N * reps < 6e7 else None
    rows = []
    for i in range(0, reps, 50):
        B = X[i:i + 50] if X is not None else np.stack([R[rng.permutation(n)] for _ in range(50)])
        outs = [plug_in_batch(B, T, start) for T in use]
        rows += [[sharpe(o[w]) for o in outs] for w in range(len(B))]
    Z = np.array(rows)
    print(f"   {name}, shuffled months: mean F " + " ".join(f"{z:.2f}" for z in Z.mean(0))
          + " | real " + " ".join(f"{f:.2f}" for f in F)
          + f" | share of shuffles with lower average F: {np.mean(Z.mean(1) < F.mean()):.3f}"
          + f", with smaller gain from length: {np.mean(Z[:,-1]-Z[:,0] < F[-1]-F[0]):.3f}")


# ---------------------------------------------------------------- data
def load(data, stem, marker):
    path = pathlib.Path(data) / stem / f"{stem}.csv"
    dates, rows, head, on = [], [], None, marker is None
    last = None
    for line in path.read_text("latin1").splitlines():
        s = line.strip()
        if not on:
            on = marker.lower() in s.lower()
            continue
        parts = [c.strip() for c in s.split(",")]
        if len(parts[0]) == 6 and parts[0].isdigit():
            head = head or last
            dates.append(int(parts[0]))
            rows.append([float(c) for c in parts[1:] if c])
        elif dates:
            break
        elif s:
            last = parts
    return np.array(dates), np.array(rows), head


def universes(data, first):
    d, f, _ = load(data, FILES["factors"], None)
    keep = d >= first
    d, mkt, rf = d[keep], f[keep, 0] / 100, f[keep, 3] / 100
    out = {}
    for name in ("25 size/value", "49 industries", "100 size/value"):
        e, r, _ = load(data, FILES[name], "Value Weight")
        assert np.array_equal(e[e >= first], d), name
        r = r[e >= first]
        ok = (r > -99).all(0)
        out[name] = r[:, ok] / 100 - rf[:, None]
        print(f"   {name}: {ok.sum()} of {len(ok)} portfolios have complete data from {first} to {d[-1]}")
    return out, mkt


def selftest():
    print("SELF-TEST ON SIMULATED DATA (no real returns)")
    n, start = 1204, 480
    rng = np.random.default_rng(0)
    N = 25
    Q = rng.standard_normal((N, N)) / 5 + np.eye(N)
    R = rng.standard_normal((n, N))
    R[:, 0] += math.sqrt(1 / 12)
    a = [plug_in(R, T, start) for T in WINDOWS]
    b = [plug_in(R @ Q, T, start) for T in WINDOWS]
    c = [plug_in_batch(R[None], T, start)[0] for T in WINDOWS]
    assert max(np.abs(x - y).max() for x, y in zip(a, b)) < 1e-8
    assert max(np.abs(x - y).max() for x, y in zip(a, c)) < 1e-8
    print("   affine invariance and batch code: OK")
    for N in (25, 49, 80):
        use = [T for T in WINDOWS if 12 * T >= N + 24]
        sim, raw = simulate(1 / 12, N, n, start, use, 300)
        print(f"   N={N}, S=1: formula " + " ".join(f"{predicted(1/12, N, T):.2f}" for T in use)
              + " | simulated mean " + " ".join(f"{x:.2f}" for x in raw.mean(0)))
        lo, hi = (np.quantile(sim[:, i], LEVEL / 2) for i in (0, 1)), (np.quantile(sim[:, i], 1 - LEVEL / 2) for i in (0, 1))
        lo, hi = list(lo), list(hi)
        print(f"      bands: level [{lo[0]:+.2f}, {hi[0]:+.2f}], length [{lo[1]:+.2f}, {hi[1]:+.2f}]")
        for S, hl in ((1, 5), (3, 5), (3, 20)):
            alt, araw = simulate(S * S / 12, N, n, start, use, 60, seed=9, kappa=math.log(2) / hl)
            pw = np.mean((alt[:, 0] < lo[0]) | (alt[:, 0] > hi[0]) | (alt[:, 1] < lo[1]) | (alt[:, 1] > hi[1]))
            print(f"      if premia drift (S={S}, half-life {hl}y): mean F "
                  + " ".join(f"{x:.2f}" for x in araw.mean(0)) + f" | chance of rejecting the formula {pw:.0%}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default=RAW)
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--worlds", type=int, default=2000)
    args = ap.parse_args()
    if args.selftest:
        selftest()
    else:
        print("PRIMARY TEST")
        U, mkt = universes(args.data, 192607)
        res = {k: evaluate(k, R, 480, WINDOWS, args.worlds) for k, R in U.items()}
        bad, free = [k for k, r in res.items() if r["bad"]], sum(r["free"] for r in res.values())
        verdict = "REJECTED (" + ", ".join(bad) + ")" if bad else "SUPPORTED" if free >= 2 else "INCONCLUSIVE"
        print(f"\nVERDICT ON THE FORMULA: {verdict}; 'learning is free' rejected in {free} of 3 universes")
        print("\nSECONDARY 3: SHUFFLED MONTHS")
        for k, R in U.items():
            shuffled(k, R, 480, res[k]["use"], res[k]["F"])
        print("\nSECONDARY 2: HEDGED AGAINST THE MARKET")
        for k, R in U.items():
            evaluate(k, R, 480, WINDOWS, args.worlds // 2, mkt=mkt)
        print("\nSECONDARY 1: FROM JULY 1963")
        V, _ = universes(args.data, 196307)
        for k, R in V.items():
            evaluate(k, R, 240, WINDOWS[:3], args.worlds // 2)
