"""FEASIBILITY, simulated data only: can the life span of premia be measured although the
premia themselves cannot?

gamma(L) = E[theta_t . theta_{t+L}] is the squared Sharpe ratio that is still alive after L
months. For whitened monthly returns r it is estimated by 144 * mean_t r_t . r_{t+L}.
Covariances are known and constant here. Output: data/gop/results/premium_lifespan_feasibility.txt.
See entry 10 in code/gop/LOG.md.
"""
import math, numpy as np
rng = np.random.default_rng(4)
BANDS = ((1, 12), (13, 60), (61, 120), (121, 240))
def curve(r):
    c = np.vstack([np.zeros(r.shape[1]), np.cumsum(r, 0)]); n = len(r); out = []
    for a, b in BANDS:
        t = np.arange(b, n)                         # r_t against the sum of r_{t-b}..r_{t-a}
        out.append(144 * np.einsum("ij,ij->", r[t], c[t - a + 1] - c[t - b]) / len(t) / (b - a + 1))
    return out
def world(N, n, S, hl):
    phi = 1.0 if hl is None else math.exp(-math.log(2) / hl / 12); sd = S / math.sqrt(N)
    th = sd * rng.standard_normal(N); r = rng.standard_normal((n, N)) / 1.0
    for t in range(n):
        r[t] += th / math.sqrt(12)
        if hl is not None: th = phi * th + sd * math.sqrt(1 - phi**2) * rng.standard_normal(N)
    return r / math.sqrt(12)                        # so that 144 * r.r' has mean theta.theta'
for nm, N, n, W in (("25 portfolios, 100 years", 25, 1204, 300), ("2,800 stocks, 50 years", 2800, 600, 40)):
    print(nm)
    for S, hl in ((0, None), (1, None), (1, 5), (2, None), (2, 5), (2, 20)):
        if N == 25 or S in (0, 2):
            X = np.array([curve(world(N, n, S, hl)) for _ in range(W)])
            tr = [S * S * (1 if hl is None else np.mean([math.exp(-math.log(2) / hl * L / 12) for L in range(a, b + 1)])) for a, b in BANDS]
            print(f"  S={S} half-life {hl}: " + " | ".join(f"lags {a}-{b}: {m:+.2f} (true {q:.2f}, s.d. {s:.2f})" for (a, b), m, q, s in zip(BANDS, X.mean(0), tr, X.std(0))))
