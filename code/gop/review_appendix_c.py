"""Finite-capital identification and retrospective checks for Appendix C.

Run python3 -B code/gop/review_appendix_c.py with the original local CSVs.
These are retrospective checks. The final sensitivity analysis reuses the
original Test 3 simulator. No data are downloaded or written.
"""
import csv
import math
import multiprocessing

import test_changing_covariances as test3
import test_learning_cost as test1
import test_premium_lifespan as test2
import numpy as np


def identification():
    """Check Theorem C.5 from the joint state (theta, m) before taking innovations."""
    n, kappa, g = 3000, math.log(2)/5, .01
    p = math.sqrt(4*kappa*g/n)
    print("C.5: fixed return law, N =", n, "kappa =", kappa, "p =", p)
    for c in (0., 1., 9., 99.):
        P = (1+c)*p
        v = P + P**2/(2*kappa)
        state = np.array([[v, v-P], [v-P, v-P]])
        A = np.array([[-kappa, 0.], [P, -kappa-P]])
        D = np.diag([math.sqrt(2*kappa*v), P])
        np.testing.assert_allclose(A@state + state@A.T, -D@D.T, atol=1e-14)
        L = np.array([1., -c/(1+c)])  # full return drift L @ (theta,m)
        public = n/2 * (v-P)/(1+c)**2
        hidden = n/2 * (L @ state @ L) - public
        np.testing.assert_allclose([public, hidden], [g, (1+c)*math.sqrt(n*kappa*g)])
        # Covariance density for positive lags, including the response to return noise.
        for lag in (0.01, 1., 10.):
            decay = math.exp(-P*lag)
            transition = math.exp(-kappa*lag)*np.array([[1., 0.], [1-decay, decay]])
            cov = L @ transition @ (state @ L + D[:, 1])
            recovered = kappa * (math.sqrt(1 + 2*cov*math.exp(kappa*lag)/kappa) - 1)
            np.testing.assert_allclose(recovered, p, rtol=1e-10)
        print(f"  c={c:g} v={v:.10f} g={public:.6%} h={hidden:.6%}")
        if c == 0:
            def value(k):
                return n/2*(P - 2*v/(1+math.sqrt(1+2*(1+k)*v/kappa)))
            slope = g/math.sqrt(1+2*v/kappa)
            np.testing.assert_allclose(value(1e-5)/1e-5, slope, rtol=1e-6)
            assert value(1) < .00985 < slope
            print(f"  V'(0)={slope:.7%}, V(1)={value(1):.7%}")
            print(f"  same v at c=1: g={public/4:.6%}, h={hidden:.6%}")


def read_months(stem, first):
    """Read the first monthly block directly, checking for gaps in dates."""
    rows = []
    with (test1.RAW / stem / (stem + ".csv")).open(encoding="latin1") as source:
        for row in csv.reader(source):
            if row and row[0].strip().isdigit() and len(row[0].strip()) == 6:
                if int(row[0]) >= first:
                    rows.append(list(map(float, row)))
            elif rows:
                break
    data = np.array(rows)
    dates = data[:, 0].astype(int)
    assert (np.diff(12 * (dates // 100) + dates % 100) == 1).all()
    return dates, data[:, 1:]


def panel(stem, first, drop=0):
    dates, returns = read_months(stem, first)
    factor_dates, factors = read_months(test1.FILES["factors"], first)
    np.testing.assert_array_equal(dates, factor_dates)
    rf = factors[:, 3] / 100
    # Preserve the original column labels when removing size quintile one.
    returns = returns[:, drop:]
    valid = (returns > -99).all(0)
    cutoff = min(480, len(returns))
    np.testing.assert_array_equal(valid, (returns[:cutoff] > -99).all(0))
    print(stem, "removed columns (1-based)", np.flatnonzero(~valid) + 1 + drop)
    return returns[:, valid] / 100 - rf[:, None], rf, dates


def windows(stem, first):
    """Rebuild each window from scratch and check the whole excess return path."""
    r, rf, dates = panel(stem, first)
    n, dim = r.shape
    m = r.mean(axis=0)
    raw = m @ np.linalg.solve(np.cov(r.T, bias=True), m)
    s = max(0, ((n - dim - 2) * raw - dim) / n)
    for window in (60, 120, 240, 480):
        if window < dim + 24:
            continue
        out = []
        for i in range(480, n):
            train = r[i-window:i]
            w = np.linalg.solve(np.cov(train.T, bias=True), train.mean(0))
            out.append(w @ r[i])
        x = np.array(out)
        np.testing.assert_allclose(x, test1.plug_in(r, window // 12, 480), atol=1e-8)
        sharpe = x.mean() / x.std(ddof=1) * math.sqrt(12)
        df = window - dim
        eff = (df - 1) * (df - 4) / ((window - 2) * (df - 2))
        pred = math.sqrt(12 * eff * s**2 / (s + dim / window))
        total = x + rf[480:]
        print(window, "observed, constant risk", round(sharpe, 5), round(pred, 5),
              "loss >= 100%", int((total <= -1).sum()), "worst",
              dates[480 + np.argmin(total)], round(total.min(), 5))


def early(returns, signs):
    """Test 2 early statistic for many random sign vectors shared by regions.

    With X the unsigned window, multiplying rows by signs preserves X'X.
    Start from its inverse, remove the lagged row and centre the other rows
    by two rank-one updates. Compute both updates in QR coordinates.
    """
    window, dim = 120, returns.shape[1]
    result = np.zeros(len(signs))
    lags = slice(window - 60, window - 12)
    for t in range(window, len(returns)):
        q, u = np.linalg.qr(returns[t-window:t])
        b = np.linalg.solve(u.T, returns[t])
        rows = q[lags]
        leverage = np.sum(rows**2, axis=1)
        z = rows @ b
        d = 1 - leverage
        for start in range(0, len(signs), 1000):
            group = slice(start, start + 1000)
            s = signs[group, t-window:t]
            sj = s[:, lags]
            p = s @ q
            h = p @ rows.T
            a = (p @ b)[:, None]
            den = window - (p*p).sum(1)[:, None] - (h-sj)**2 / d
            y = z/d + (h - sj*leverage)/d * (a + (h-sj)*z/d) / den
            result[group] += signs[group, t] * np.mean(sj*y, axis=1)
    return 12 * (window - dim - 3) * result / (len(returns) - window)


def regional_check():
    data = [panel(stem, 199007)[0] for stem in test2.REGIONS.values()]
    for seed, worlds in [(17, 1000), (14637, 20000)]:
        rng = np.random.default_rng(seed)
        n = len(data[0])
        signs = np.vstack((np.ones(n), rng.choice((-1., 1.), size=(worlds, n))))
        estimates = []
        for r in data:
            u = early(r, signs)
            expected = [test2.curve(s[:, None]*r)[0] for s in signs[:4]]
            np.testing.assert_allclose(u[:4], expected, atol=1e-8)
            estimates.append(u)
        a = np.mean(estimates, axis=0)
        print("early", a[0], "seed", seed, "draws", worlds,
              "exceedances", (a[1:] >= a[0]).sum(), "p", (a >= a[0]).mean())


def tail_function(weights, dof):
    """Numerically invert the characteristic function of a centered chi-square sum."""
    sd = math.sqrt(2 * dof * (weights @ weights))
    t = np.arange(.01, 12, .02)
    u = (2/sd) * np.outer(t, weights)
    log_phi = -.25*dof*np.log1p(u*u).sum(1) + .5j*dof*(np.arctan(u)-u).sum(1)
    kernel = (.02/np.pi) * np.exp(log_phi) / t

    def tail(x):
        return .5 + (kernel * np.exp(-1j*t*x/sd)).imag.sum()

    return sd, tail


def power(interval, nodes):
    """Likelihood-ratio power for a discretized Gaussian covariance operator."""
    n, kappa, g = 3000, math.log(2)/5, .01
    h = math.sqrt(n*kappa*g)
    v = 2*(g+h)/n
    t = (np.arange(nodes)+.5)*interval/nodes
    kernel = v*np.exp(-kappa*np.abs(t[:, None]-t)) - (2*g/n)*np.exp(-kappa*(t[:, None]+t))
    ev = np.linalg.eigvalsh(kernel*interval/nodes)
    dof = n * round(100/interval)
    weights = ev/(1+ev)
    sd, null = tail_function(weights, dof)
    _, alternative = tail_function(ev, dof)
    low, high = 0., 5*sd
    for _ in range(55):
        cutoff = (low+high)/2
        if null(cutoff) > .05:
            low = cutoff
        else:
            high = cutoff
    return float(alternative(cutoff - dof*(ev @ weights)))


if __name__ == "__main__":
    identification()
    for interval in [10, 1, 1/12, 1/252]:
        print("interval", interval, "power", [power(interval, m) for m in (64, 128, 256)])
    for name, stem in test1.FILES.items():
        if name != "factors":
            windows(stem, 192607)
    for stem in test3.SETS.values():
        windows(stem, 193101)
    regional_check()
    reduced = [panel(stem, test3.FIRST, drop=5)[0] for stem in test3.SETS.values()]
    print("omitting the original first quintile", [x.shape for x in reduced])
    with multiprocessing.get_context("spawn").Pool(4) as pool:
        test3.report(pool, "retrospective sensitivity check", reduced, 1000)
