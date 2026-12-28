"""Independent checks for the Flow-Clearing Asset Pricing review, draft e0be29a.
Run python3 output/pdf/flow_clearing/checks.py with NumPy. No files are modified.
The block intervals are exploratory percentile intervals, conditional on the
chosen factors and asset menus. They do not address specification search.
"""
import csv
import math
from pathlib import Path
import numpy as np

DATA = Path(__file__).resolve().parents[3] / "data"
EMP = DATA / "sdf" / "empirical"
RAW = DATA / "gop" / "raw"


def monthly(name):
    """First (value-weighted) monthly block of a French file."""
    path = EMP / (name + ".csv") if name == "Developed_3_Factors" else RAW / name / (name + ".csv")
    values = {}
    with path.open() as f:
        for row in csv.reader(f):
            if row and row[0].strip().isdigit() and len(row[0].strip()) == 6:
                values[int(row[0])] = np.array(row[1:], dtype=float) / 100
            elif values:
                break
    return values


def dealers():
    rows = {}
    with (EMP / "hkm_monthly.csv").open() as f:
        for row in csv.DictReader(f):
            # Follow the draft's first-row convention for January 2025.
            rows.setdefault(int(row["yyyymm"]), [float(row[key]) for key in
                ("intermediary_capital_ratio", "intermediary_capital_risk_factor",
                 "intermediary_value_weighted_investment_return")])
    dates = sorted(rows)
    assert len(dates) == 665
    return dates, np.array([rows[d] for d in dates]).T


def fit(E, F):
    """OLS with a first-pass constant. Cross-sectional prices are annual."""
    x = F - F.mean(0)
    y = E.mean(0) * 12
    cov = 12 * x.T @ x / (len(x) - 1)
    betas = np.linalg.solve(x.T @ x, x.T @ E).T
    price = np.linalg.lstsq(betas, y, rcond=None)[0]
    return price, cov, betas, y


def split(E, F, lag):
    low = lag <= np.median(lag)
    return np.array([fit(E[m], F[m])[0][1] for m in (low, ~low)])


def cross_section(dates, w, factor, market, global_sample):
    panels = [monthly("25_Portfolios_5x5")]
    if global_sample:
        market = monthly("Developed_3_Factors")
        panels += [monthly(region + "_25_Portfolios_ME_BE-ME")
                   for region in ("Europe", "Japan", "Asia_Pacific_ex_Japan")]
    ix = np.flatnonzero(np.array(dates) >= (199007 if global_sample else 197001))
    raw = np.array([np.concatenate([panel[dates[t]] for panel in panels]) for t in ix])
    assert raw.min() > -0.90
    mkt = np.array([market[dates[t]] for t in ix])
    E = raw - mkt[:, 3:4]
    F = np.column_stack((mkt[:, 0], factor[ix]))
    price, cov, betas, y = fit(E, F)
    corr = cov[0, 1] / np.sqrt(cov[0, 0] * cov[1, 1])
    print("Global 100" if global_sample else "US 25", "months", len(E))
    print("  annual beta prices", price, "annual factor covariance", cov,
          "correlation", corr, "covariance slopes", np.linalg.solve(cov, price))
    for label, rhs in (("OLS beta prices", betas @ price),
                       ("unit covariance slopes", betas @ cov @ np.ones(2))):
        print(" ", label, "centered R2", 1 - ((y - rhs)**2).mean() / y.var(),
              "mean error", (y-rhs).mean(), "sd of errors", (y-rhs).std())
    keep = ix > 0
    E, F, lag = E[keep], F[keep], w[ix[keep] - 1]
    point = split(E, F, lag)
    print("  median low, high, difference (pp)", 100 * point, 100 * (point[0]-point[1]))
    for mask in (lag <= np.median(lag), lag > np.median(lag)):
        p, v, _, _ = fit(E[mask], F[mask])
        print("  state variance, price/variance, covariance slopes", v[1,1], p[1]/v[1,1],
              np.linalg.solve(v, p))
    n = len(lag)
    for block in (12, 24, 60):
        # Recompute the median, betas and prices on jointly sampled calendar blocks.
        rng = np.random.default_rng(20261228 + block)
        delta = np.empty(5000)
        for j in range(len(delta)):
            starts = rng.integers(0, n, size=(math.ceil(n / block), 1))
            idx = ((starts + np.arange(block)) % n).ravel()[:n]
            lo, hi = split(E[idx], F[idx], lag[idx])
            delta[j] = lo - hi
        print("  block", block, "95% percentile interval (pp)", np.percentile(100*delta,[2.5,97.5]))


def flows(dates, w, returns, market):
    m = np.array([market[d] for d in dates])
    prev = w[:-1]
    trough = prev <= np.quantile(prev, .1)
    for name, base in (("equity market", m[:, 0] + m[:, 3]), ("bill sensitivity", m[:, 3])):
        flow = np.log1p(returns[1:]) - np.log1p(base[1:]) - np.diff(np.log(w))
        H = -12 * flow[trough].mean() / (1 / np.median(prev[trough]) - 1)
        pointwise = -12 * flow / (1 / prev - 1)
        print(name, "D1 H, max monthly annualized, D1 months above H", H, pointwise.max(),
              (pointwise[trough] > H).sum(), "of", trough.sum())
        required = (-12 * flow.cumsum() / (1/prev - 1).cumsum()).max()
        print("  min H for observed prefixes from month 1, left-point integration", required)
        if name == "equity market":
            for h in (H, required, .10):
                v = .06**2 * 30
                k = 1 + 2*h/.06**2
                y = -math.log1p(-w.mean())
                missing = (math.erfc((k*v/2+y)/math.sqrt(2*v))
                           + math.exp(-k*y)*math.erfc((y-k*v/2)/math.sqrt(2*v)))/2
                print("  illustrative H, 30-year shortfall floor", h, missing)
    series = []
    for name in ("mf_eq_lvl","etf_eq_lvl","mf_eq_flow_nsa","etf_eq_flow"):
        with (EMP / ("fred_" + name + ".csv")).open() as f:
            series.append({d:float(v) for d,v in list(csv.reader(f))[1:]
                           if v not in ("",".") and d >= "2005-01-01"})
    dates_z = sorted(set.intersection(*(set(s) for s in series)))
    a, p, fa, fp = np.array([[s[d] for d in dates_z] for s in series])
    def growth(v, f, end):
        return np.log((v[1:]-end*f[1:])/(v[:-1]+(1-end)*f[1:]))
    for end in (0,1):
        relative = growth(a, fa, end) - growth(a+p, fa+fp, end)
        print("Z.1 implied annual relative growth, flows at", "end" if end else "start", 4*relative.mean())


def generator(n, upper, s, nu):
    """Backward transition operator for Proposition B.1 using a reversible chain.
    At interior points the two jump rates match local drift and variance.
    Compute the matrix exponential by diagonalizing the symmetric conjugate.
    """
    h = 1/n
    w = np.arange(1, round(upper*n)+1) * h
    var = (s*(1-w))**2
    mu = var/w - nu*w
    up = (var/h + mu)/(2*h)
    down = (var/h - mu)/(2*h)
    down[0] = up[-1] = 0
    assert min(up.min(), down.min()) >= 0
    logp = np.r_[0, np.cumsum(np.log(up[:-1]/down[1:]))]
    p = np.exp(logp-logp.max())
    root = np.sqrt(p/p.sum())
    off = np.sqrt(up[:-1]*down[1:])
    eig, V = np.linalg.eigh(np.diag(-up-down) + np.diag(off, 1) + np.diag(off, -1))
    return w, root, eig, V


def tree(n, upper=.9):
    nu = .02
    w, root, eig, V = generator(n, upper, .064, nu)
    initial = np.array([.2,.3,.5])
    pos = np.rint(initial*n).astype(int)-1
    terminal = V.T @ (root[:,None]*np.column_stack((1/w, np.log(w))))
    ans = []
    for t in (5, 10, 30, 100):
        inv, logw = ((V[pos] @ (np.exp(t*eig)[:,None]*terminal))/root[pos,None]).T
        kl = (np.log(inv)+logw)/t
        loss = nu - np.log(initial*inv)/t
        drift = (logw - np.log(initial))/t
        assert np.allclose(kl+loss, nu+drift)
        ans.append(100*np.column_stack((kl,loss,drift)))
    return np.array(ans)


def matched_gap(target, nu):
    """Match only the stationary mean share using the density in Appendix B."""
    w = np.arange(1,100000)/100000
    left, right = 0., .1
    for _ in range(45):
        s = (left+right)/2
        p = (w/(1-w))**2 * np.exp(-2*nu/s**2 * (np.log1p(-w)+w/(1-w)))
        if (p @ w)/p.sum() > target:
            right = s
        else:
            left = s
    return s


def hill_experiment(w_data, n, upper, s, nu=.02, draws=10000):
    """Simulate monthly samples under the full-Kelly stationary tree."""
    w, root, eig, V = generator(n, upper, s, nu)
    trans = ((V * np.exp(eig/12)) @ V.T) * root[None,:] / root[:,None]
    # Remove roundoff in tiny entries and check invariance after normalization.
    trans = np.maximum(trans, 0)
    trans /= trans.sum(1, keepdims=True)
    assert abs(root**2 @ trans - root**2).sum() < 1e-10
    rng = np.random.default_rng(42)
    rows = np.empty((len(w_data), draws), dtype=int)
    rows[0] = rng.choice(len(w), p=root**2, size=draws)
    cdf = trans.cumsum(axis=1)
    cdf[:,-1] = 1.
    # A different integer offset for each row enables one batched binary search.
    flat = (cdf + np.arange(len(w))[:, None]).ravel()
    for i in range(1,len(rows)):
        u = rows[i-1] + rng.random(draws)
        rows[i] = np.searchsorted(flat, u, side="right") % len(w)
    sim = np.sort(w[rows], axis=0)
    raw = np.sort(w_data)
    print("Stationary tree, s, nu, grid spacing, stationary mean", s, nu, 1/n, root**2 @ w)
    for k in (133, 66, 33):
        obs = k / np.log(raw[k]/raw[:k]).sum()
        hill = k / np.log(sim[k]/sim[:k]).sum(0)
        print("  k, observed, simulation quantiles (2.5/50/97.5), fraction >= observed",
              k, obs, np.percentile(hill, [2.5,50,97.5]), (hill >= obs).mean())


if __name__ == "__main__":
    np.set_printoptions(precision=6, suppress=True)
    time, (share, shock, dlr) = dealers()
    us = monthly("F-F_Research_Data_Factors")
    flows(time, share, dlr, us)
    for use_global in (False, True):
        cross_section(time, share, shock, us, use_global)
    fine = tree(1200)
    print("Tree rates in %/year. Rows for w0=.20, .30, .50. Columns KL, log shortfall, share drift.")
    for T, block in zip([5,10,30,100], fine):
        print("T =", T, block)
    print("Max change in pp, n=600 vs n=1200", np.max(abs(fine-tree(600))))
    print("Max change in pp, upper=.90 vs .92", np.max(abs(fine-tree(1200,.92))))
    gap = matched_gap(share.mean(), .02)
    for scale in (1, 2):
        hill_experiment(share, 600*scale, .86, .064)
        hill_experiment(share, 2400*scale, .25, gap)
