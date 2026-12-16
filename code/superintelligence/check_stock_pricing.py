"""Check the formulas and numbers of Appendix A, "Superintelligent Stock Pricing".

Run from the top folder:  python3 code/superintelligence/check_stock_pricing.py
Output quoted in the paper: data/superintelligence/results/appendix_a.txt

Uses check() from check_superintelligence.py (same folder). Rates are decimals unless
printed in percent or bp. One period is one year. Seeds are fixed.
"""

import numpy as np

from check_superintelligence import check

SIGMA = np.array([[0.15, 0.10], [0.15, -0.10]])
COV = SIGMA @ SIGMA.T
HALF = np.array([0.5, 0.5])
D = np.array([0.3, -0.3])
LN2 = np.log(2)


# ----------------------------------------------------------------------------------
# Proposition A.1  Sources of discount-rate news
# ----------------------------------------------------------------------------------
class LinearEconomy:
    """Campbell-Shiller economy in deviations from the steady state.

    Model state X = (xhat_1..xhat_N, y, b): the common model's forecast of next-year
    dividend growth for each stock, aggregate risk aversion y = 1/tau_bar and the
    intensity b of aggregate hedging demand, hbar/tau_bar = b * H. Under the model
    all three follow AR(1) laws. The clearing log premium is c = (Sigma m) y - (Sigma H) b.
    Truth: xhat = x + xi * ell, with a shared error xi that the model believes is zero.
    """

    def __init__(self, rng, n=6):
        self.n = n
        loadings = rng.uniform(0.6, 1.4, (n, 1))
        self.cov = 0.15**2 * loadings @ loadings.T + np.diag(rng.uniform(0.2, 0.4, n)**2)
        self.m = rng.dirichlet(np.ones(n))
        self.H = rng.normal(0, 0.3, n)
        self.rho = rng.uniform(0.94, 0.98, n)      # heterogeneous durations
        self.phi_x, self.phi_y, self.phi_b, self.phi_xi = 0.5, 0.9, 0.8, 0.98
        self.sd_x, self.sd_y, self.sd_b, self.sd_xi, self.sd_eta = 0.02, 0.1, 0.05, 0.005, 0.1
        self.ell = np.ones(n)
        self.sm = self.cov @ self.m
        self.sh = self.cov @ self.H
        k = n + 2
        self.Phi = np.zeros((k, k))
        self.Phi[:n, :n] = self.phi_x * np.eye(n)
        self.Phi[n, n], self.Phi[n + 1, n + 1] = self.phi_y, self.phi_b
        # pd_k = a_k' X
        self.a = np.zeros((n, k))
        self.a[:, :n] = np.diag(1 / (1 - self.rho * self.phi_x))
        self.a[:, n] = -self.sm / (1 - self.rho * self.phi_y)
        self.a[:, n + 1] = self.sh / (1 - self.rho * self.phi_b)
        self.sel = np.zeros((n, k))                 # model forecast of growth: sel @ X
        self.sel[:, :n] = np.eye(n)
        self.clear = np.zeros((n, k))               # clearing premium: clear @ X
        self.clear[:, n], self.clear[:, n + 1] = self.sm, -self.sh

    def simulate(self, rng, years):
        n = self.n
        x = np.zeros((years + 1, n))
        xi = np.zeros(years + 1)
        y = np.zeros(years + 1)
        b = np.zeros(years + 1)
        growth = np.zeros((years + 1, n))
        for t in range(years):
            growth[t + 1] = x[t] + self.sd_eta * rng.standard_normal(n)
            x[t + 1] = self.phi_x * x[t] + self.sd_x * rng.standard_normal(n)
            xi[t + 1] = self.phi_xi * xi[t] + self.sd_xi * rng.standard_normal()
            y[t + 1] = self.phi_y * y[t] + self.sd_y * rng.standard_normal()
            b[t + 1] = self.phi_b * b[t] + self.sd_b * rng.standard_normal()
        X = np.column_stack([x + xi[:, None] * self.ell, y, b])
        pd = X @ self.a.T
        ret = self.rho * pd[1:] + growth[1:] - pd[:-1]
        return X, xi, growth, pd, ret

    def expected_return(self, X, j):
        """Model forecast at the date of X of the log return from date+j to date+j+1."""
        P = np.linalg.matrix_power(self.Phi, j)
        Pn = P @ self.Phi
        return X @ (self.rho[:, None] * self.a @ Pn + self.sel @ P - self.a @ P).T

    def news(self, X, growth, horizon=600):
        """Brute-force cash-flow and discount-rate news from model forecasts."""
        cf = growth[1:] - X[:-1] @ self.sel.T            # j = 0 term
        dr = np.zeros_like(cf)
        dr_clear = np.zeros_like(cf)
        P = np.eye(self.Phi.shape[0])                    # Phi^(j-1)
        for j in range(1, horizon):
            w = self.rho**j
            cf += w * (X[1:] @ (self.sel @ P).T - X[:-1] @ (self.sel @ P @ self.Phi).T)
            dr += w * (self.expected_return(X[1:], j - 1) - self.expected_return(X[:-1], j))
            dr_clear += w * (X[1:] @ (self.clear @ P).T - X[:-1] @ (self.clear @ P @ self.Phi).T)
            P = P @ self.Phi
        return cf, dr, dr_clear


def discount_rate_news():
    rng = np.random.default_rng(101)
    econ = LinearEconomy(rng)
    X, xi, growth, pd, ret = econ.simulate(rng, 4000)
    # The model's expected return equals the clearing premium at every date.
    check(econ.expected_return(X[:-1], 0), X[:-1] @ econ.clear.T)
    cf, dr, dr_clear = econ.news(X, growth)
    surprise = ret - econ.expected_return(X[:-1], 0)
    assert np.max(np.abs(surprise - (cf - dr))) < 1e-9
    assert np.max(np.abs(dr - dr_clear)) < 1e-9
    sv_dr = np.linalg.svd(dr, compute_uv=False)
    sv_cf = np.linalg.svd(cf, compute_uv=False)
    rank_dr = int(np.sum(sv_dr > 1e-9 * sv_dr[0]))
    rank_cf = int(np.sum(sv_cf > 1e-9 * sv_cf[0]))
    check(rank_dr, 2)
    check(rank_cf, econ.n)
    # A portfolio orthogonal to Sigma m and Sigma H hedges both shocks for
    # equal durations. For unequal durations the news still has rank two.
    y, b = X[:, -2:].T
    dy = y[1:] - econ.phi_y * y[:-1]
    db = b[1:] - econ.phi_b * b[:-1]

    def discounted_news(rho):
        return (np.outer(dy, econ.sm * rho / (1 - rho * econ.phi_y))
                - np.outer(db, econ.sh * rho / (1 - rho * econ.phi_b)))

    basis, _ = np.linalg.qr(np.column_stack([econ.sm, econ.sh]), mode="complete")
    hedges = basis[:, 2:]
    check(discounted_news(econ.rho), dr)
    check(discounted_news(econ.rho.mean()) @ hedges, 0)
    assert np.linalg.norm(dr @ hedges) > 1e-9
    # Shared-error news is cash-flow news: dr does not move with xi at all.
    dxi = xi[1:] - econ.phi_xi * xi[:-1]
    assert abs(np.corrcoef(dxi, dr[:, 0])[0, 1]) < 0.05
    # Under the true law, E_t[surprise] = -ebar_t with
    # ebar_t = xi_t * ell * (1 - rho phi_xi) / (1 - rho phi_x). Check by Monte Carlo.
    ebar_factor = (1 - econ.rho * econ.phi_xi) / (1 - econ.rho * econ.phi_x)
    draws = 400_000
    for state in range(3):
        x0 = rng.normal(0, 0.02, econ.n)
        xi0 = rng.normal(0, 0.03)
        y0, b0 = rng.normal(0, 0.2), rng.normal(0, 0.1)
        X0 = np.concatenate([x0 + xi0 * econ.ell, [y0, b0]])
        eta = econ.sd_eta * rng.standard_normal((draws, econ.n))
        x1 = econ.phi_x * x0 + econ.sd_x * rng.standard_normal((draws, econ.n))
        xi1 = econ.phi_xi * xi0 + econ.sd_xi * rng.standard_normal((draws, 1))
        y1 = econ.phi_y * y0 + econ.sd_y * rng.standard_normal((draws, 1))
        b1 = econ.phi_b * b0 + econ.sd_b * rng.standard_normal((draws, 1))
        X1 = np.column_stack([x1 + xi1 * econ.ell, y1, b1])
        r1 = econ.rho * (X1 @ econ.a.T) + (x0 + eta) - X0 @ econ.a.T
        simulated = r1.mean(axis=0)
        exact = X0 @ econ.clear.T - xi0 * econ.ell * ebar_factor
        se = r1.std(axis=0) / np.sqrt(draws)
        assert np.all(np.abs(simulated - exact) < 4.5 * se)
    print(f"Prop A.1  {econ.n} stocks, 4000 years: surprise = CF news - DR news (max error < 1e-9); "
          f"DR news = revisions of clearing premia; rank of DR news {rank_dr}, of CF news "
          f"{rank_cf}; true mean surprise = -ebar in 3 states (Monte Carlo, {draws} draws).")
    print("     Portfolios orthogonal to the market and hedge: zero DR news at equal durations,"
          " nonzero exposure in the heterogeneous example.")


# ----------------------------------------------------------------------------------
# Propositions A.2-A.3  Micro-efficient, macro-inefficient?
# ----------------------------------------------------------------------------------
def samuelson(count=500):
    rng = np.random.default_rng(102)
    for _ in range(count):
        n, f = rng.integers(5, 60), rng.integers(1, 4)
        B = rng.normal(1, 0.5, (n, f))
        L = rng.normal(0, 0.1, (f, f))
        Omega = L @ L.T + 0.01 * np.eye(f)
        psi = rng.uniform(0.1, 0.5, n)**2
        Sigma = B @ Omega @ B.T + np.diag(psi)
        e = rng.normal(0, 0.02, n)
        G = B.T @ (B / psi[:, None])
        lam = np.linalg.solve(G, B.T @ (e / psi))
        alpha = e - B @ lam
        check(B.T @ (alpha / psi), np.zeros(f))
        optimal = np.linalg.solve(Sigma, e)
        kappa2 = e @ optimal
        # Expected z per sqrt(year) for a prespecified forecast-error portfolio.
        check(optimal @ e / np.sqrt(optimal @ Sigma @ optimal), np.sqrt(kappa2))
        assert (alpha @ e)**2 <= (alpha @ Sigma @ alpha) * kappa2 + 1e-14
        factor = lam @ np.linalg.solve(Omega + np.linalg.inv(G), lam)
        resid = alpha @ (alpha / psi)
        check(kappa2, resid + factor)
        assert factor <= lam @ np.linalg.solve(Omega, lam) + 1e-15
    # Table: a 1 pp shared error, by where it sits.
    rows = [("one stock, 30% residual risk", (0.01 / 0.30)**2),
            ("market premium, 15% volatility (case C)", (0.01 / 0.15)**2),
            ("long-short factor, 10% volatility", (0.01 / 0.10)**2),
            ("100 stocks, independent", 100 * (0.01 / 0.30)**2),
            ("500 stocks, independent", 500 * (0.01 / 0.30)**2),
            ("3000 stocks, independent", 3000 * (0.01 / 0.30)**2)]
    print(f"Prop A.2  test bound and kappa^2 = residual + factor term: {count} factor models passed.")
    print("     1 pp error in                                  kappa  median odds x2   E[z]=2 (years)")
    for name, k2 in rows:
        print(f"     {name:42s} {np.sqrt(k2):8.3f} {LN2 / (k2 / 2):15.1f} {4 / k2:13.1f}")
    check(LN2 / ((0.01 / 0.15)**2 / 2), 450 * LN2)
    n, T = 500, 50
    stock = 0.30 * 2 / np.sqrt(n * T)
    market = 0.15 * 2 / np.sqrt(T)
    print(f"     Known direction, E[z]=2 at {T} years: RMS residual error per stock {100 * stock:.2f} pp "
          f"(N={n}), market error {100 * market:.2f} pp; ratio {market / stock:.1f} "
          f"= sqrt(N) * 0.15/0.30.")
    check(market / stock, np.sqrt(n) * 0.5)


def surviving_anomalies(count=500):
    """Proposition A.3: CAPM alpha = -(1/tau) cov(R_k, residual hedge return) - (ebar_k - beta_k ebar_M)."""
    rng = np.random.default_rng(103)
    for _ in range(count):
        n = rng.integers(2, 8)
        a = rng.normal(0, 0.1, (n, n))
        cov = a @ a.T + 0.01 * np.eye(n)
        m = rng.dirichlet(np.ones(n))
        hbar = rng.normal(0, 0.2, n)
        tau = rng.uniform(0.3, 2)
        ebar = rng.normal(0, 0.01, n)
        mu = cov @ (m - hbar) / tau - ebar
        vm = m @ cov @ m
        beta = cov @ m / vm
        alpha = mu - beta * (m @ mu)
        cov_kh = cov @ hbar
        cov_mh = m @ cov @ hbar
        resid_cov = cov_kh - beta * cov_mh       # cov(R_k, H - b R_M)
        check(alpha, -resid_cov / tau - (ebar - beta * (m @ ebar)))
    hbar = D / 2
    mu = COV @ (HALF - hbar)
    beta = COV @ HALF / (HALF @ COV @ HALF)
    alpha = mu - beta * (HALF @ mu)
    check(alpha, [-0.003, 0.003])
    print(f"Prop A.3  CAPM alpha decomposition: {count} markets passed; AI capital of B.4 has "
          f"alpha {1e4 * alpha[0]:+.0f} bp, the rest {1e4 * alpha[1]:+.0f} bp, betas {beta[0]:.0f}.")


# ----------------------------------------------------------------------------------
# Propositions A.4-A.5  Foresight
# ----------------------------------------------------------------------------------
R0, RF, MU0, PD0, VOL0 = 1.05, 0.02, 0.03, 25.0, 0.15
G = PD0 * R0 / (1 + PD0)                       # G / (R0 - G) = 25
S2 = np.log1p(VOL0**2 / R0**2)                 # R0^2 (e^{s^2} - 1) = 0.15^2
TAU = VOL0**2 / MU0                            # 0.75


def gordon_price(div_known, d_h, R, h):
    """Price with dividends D_{t+1..t+h} known; d_h = D_{t+h} (= D_t if h = 0)."""
    disc = R ** -np.arange(1, h + 1)
    return div_known @ disc + R**-h * d_h * G / (R - G)


def foresight():
    rng = np.random.default_rng(104)
    g = np.log(G) - S2 / 2
    check(np.exp(g + S2 / 2), G)
    for h in (0, 1, 5, 10):
        # A random state: the known dividends off their expected path.
        d0 = 1.0
        shocks = rng.normal(0, np.sqrt(S2), h)
        known = d0 * np.exp(np.cumsum(g + shocks)) if h else np.zeros(0)
        d_h = known[-1] if h else d0
        p0 = gordon_price(known, d_h, R0, h)
        draws = 2_000_000
        eps = rng.normal(0, np.sqrt(S2), draws)
        d_new = d_h * np.exp(g + eps)
        if h:
            p1 = (known[1:] @ R0 ** -np.arange(1, h)) + R0**-h * d_new \
                 + R0**-h * d_new * G / (R0 - G)
            payoff = p1 + known[0]
        else:
            payoff = d_new + d_new * G / (R0 - G)
        ret = payoff / p0
        var_exact = (np.exp(S2) - 1) * (R0 ** (1 - h) * G * d_h / ((R0 - G) * p0))**2
        se_mean = ret.std() / np.sqrt(draws)
        assert abs(ret.mean() - R0) < 4.5 * se_mean
        assert abs(ret.var() / var_exact - 1) < 0.01
        # On the expected path the price equals PD0 * D_t and variance falls by rho^(2h).
        path = d0 * G ** np.arange(1, h + 1)
        p_trend = gordon_price(path, d0 * G**h, R0, h)
        check(p_trend, PD0 * d0)
        rho = G / R0
        var_trend = (np.exp(S2) - 1) * (R0 ** (1 - h) * G * d0 * G**h / ((R0 - G) * p_trend))**2
        check(var_trend, rho ** (2 * h) * VOL0**2)
    print("Prop A.4  foresight: E[R] = R and Var_t(R) = exact formula in random states "
          "(2,000,000 draws each, h = 0, 1, 5, 10); on the expected path Var = rho^(2h) Var_0.")
    print("     volatility factor rho^h, rho = PD/(1+PD):")
    print("       PD     h=1     h=5    h=10   exp(-5/PD)   reduction at h=5")
    for pd in (10, 25, 50):
        rho = pd / (1 + pd)
        print(f"     {pd:4d}  {rho:.3f}  {rho**5:.3f}  {rho**10:.3f}   {np.exp(-5 / pd):.3f}"
              f"              {1 - rho**5:.0%}")
    print("     market at fixed r = 2% and tau = 0.75 (no hedges), calibrated to "
          "premium 3%, vol 15%, P/D 25 at h = 0:")
    print("        h   premium   vol      P/D")
    for h in (0, 1, 5, 10, 20):
        mu = MU0
        for _ in range(500):
            R = 1 + RF + mu
            var = (G / R) ** (2 * h) * R**2 * (np.exp(S2) - 1)
            mu = var / TAU
        R = 1 + RF + mu
        var = (G / R) ** (2 * h) * R**2 * (np.exp(S2) - 1)
        check(mu, var / TAU)
        print(f"     {h:4d}   {100 * mu:5.2f}%  {100 * np.sqrt(var):5.2f}%  {G / (R - G):6.1f}")
    print(f"     limit h -> infinity: premium 0, P/D {G / (1 + RF - G):.1f}")


def lost_insurance():
    """Proposition A.5: revelation before trading costs the gain of Proposition B.4."""
    vol, h, tau = 0.06, np.array([1.0, -1.0]), np.array([1.0, 1.0])
    s = np.array([0.5, 0.5])
    hbar = s @ h
    gain_total = vol**2 / 2 * ((s / tau) @ h**2 - hbar**2 / (s @ tau))
    unhedged = vol**2 * h**2 / (2 * tau)          # cost of bearing eta unhedged
    check(unhedged, [0.0018, 0.0018])
    check(gain_total, 0.0018)
    print(f"Prop A.5  revelation before trading: each side of the B.4 wage contract loses "
          f"{1e4 * unhedged[0]:.0f} bp a year; average {1e4 * gain_total:.0f} bp.")


# ----------------------------------------------------------------------------------
# Proposition A.6  Elastic stocks, inelastic market
# ----------------------------------------------------------------------------------
def solve_gordon_market(div, growth, shares, cov, hbar, tau, ebar, r=RF):
    mu = cov @ (shares / shares.sum() - hbar) / tau
    for _ in range(20_000):
        price = div / (r + mu - growth)
        m = shares * price / (shares * price).sum()
        new = cov @ (m - hbar) / tau - ebar
        if np.max(np.abs(new - mu)) < 1e-15:
            break
        mu = 0.5 * mu + 0.5 * new
    price = div / (r + mu - growth)
    return mu, price, shares * price / (shares * price).sum()


def elasticity():
    rng = np.random.default_rng(106)
    pd, prem = 25.0, 0.03
    M0 = pd * prem
    check(M0, 0.75)
    need = 1 - pd * prem / 5
    check(need, 0.85)
    # Gabaix and Koijen (2021, Prop. 7): frictionless elasticity zeta_r = (C/W_E)/pi.
    # Clients who consume only dividends have C/W_E = D/P = 1/pd, so zeta_r = 1/M0.
    check(1 / M0, (1 / pd) / prem)
    zeta_gk = 0.8 / 0.04                             # their calibration C/W_E = 0.8, pi = 4%
    need_gk = 1 - (1 / 5) / zeta_gk                  # elasticity = share-weighted average
    check(need_gk, 0.99)
    w, var_k, vm = 0.0003, 0.15**2 + 0.30**2, 0.15**2
    ratio = w * var_k / vm
    Mk = 5 * ratio
    flow = 0.075                                     # index trackers buy 7-8% (Greenwood-Sammon)
    print(f"Prop A.6  market multiplier D f/(1-beta_H): {M0:.2f} with no inelastic demand; "
          f"a multiplier of 5 needs beta_H = {need:.2f}.")
    print(f"     Gabaix-Koijen Prop. 7 with C = D: elasticity {1 / M0:.3f} = 1/M0; with their "
          f"C/W_E = 0.8 and pi = 4%: elasticity {zeta_gk:.0f}, multiplier {1 / zeta_gk:.2f}, "
          f"and a multiplier of 5 needs {100 * need_gk:.0f}% inelastic demand.")
    print(f"     stock with weight {100 * w:.2f}%, variance ratio {var_k / vm:.1f}: "
          f"M_k/M = {ratio:.4f}, M_k = {Mk:.4f} when M = 5; a flow of {100 * flow:.1f}% of its "
          f"shares moves its price by {100 * Mk * flow:.3f}%.")
    # Exact check with endogenous capitalization weights (Gordon prices).
    n = 40
    beta = np.ones(n)
    cov = vm * np.outer(beta, beta) + 0.30**2 * np.eye(n)
    equal = np.full(n, 1 / n)
    vm_eff = equal @ cov @ equal
    tau = vm_eff / prem                              # premium 3% with no hedges
    div = np.ones(n)
    shares = np.ones(n)
    growth = np.full(n, RF + prem - 1 / pd)          # P/D = 25 for every stock
    zero = np.zeros(n)
    mu, price, m = solve_gordon_market(div, growth, shares, cov, zero, tau, zero)
    check(price, np.full(n, pd))
    x = 1e-5
    _, p_mkt, _ = solve_gordon_market(div, growth, shares, cov, x * m, tau, zero)
    dlog = np.log(p_mkt / price)
    M_formula = pd * vm_eff / tau
    check(M_formula, M0)
    assert abs(dlog.mean() / x / M_formula - 1) < 1e-4  # no weight feedback
    k = 0
    xk = 1e-4
    bump = np.zeros(n)
    bump[k] = xk * m[k]
    _, p_k, _ = solve_gordon_market(div, growth, shares, cov, bump, tau, zero)
    Mk_exact = np.log(p_k[k] / price[k]) / xk
    Mk_first = pd * cov[k, k] * m[k] / tau
    rel = Mk_exact / Mk_first - 1
    assert -2 * Mk_first < rel < 0
    print(f"     exact Gordon market, {n} stocks of weight {100 * m[k]:.1f}%: market multiplier "
          f"{dlog.mean() / x:.4f} (formula {M_formula:.4f}); stock multiplier {Mk_exact:.5f} vs "
          f"first order {Mk_first:.5f} ({100 * rel:+.2f}%; 1/(1+M_k) would give "
          f"{100 * (1 / (1 + Mk_first) - 1):+.2f}%).")


# ----------------------------------------------------------------------------------
# Proposition A.7  Duration
# ----------------------------------------------------------------------------------
def duration():
    e, vol = 0.01, 0.15
    print("Prop A.7  shared growth error e = 1 pp:")
    # Equal current dividend flows of one. Reprice directly from the perceived
    # growth rates and compare with the duration formulas at fixed required returns.
    required = np.array([0.05, 0.04, 0.03])
    growth = required - 1 / np.array([25., 50., 80.])
    price = 1 / (required - growth)
    biased = 1 / (required - (growth + e))
    check(biased, [100 / 3, 100, 400])
    check(biased, price / (1 - e * price))
    check(1 - price / biased, e * price)
    print("       true P/D   market P/D   yield before/after bias   overvalued   loss at correction")
    for pd, market in zip(price, biased):
        print(f"     {pd:8.0f} {market:12.1f}        {1/pd:6.2%} / {1/market:6.2%}    "
              f"{market / pd - 1:11.0%} {1 - pd / market:18.0%}")

    # True expected returns at the biased prices, before any repricing.
    actual = 1 / biased + growth
    spread_error = np.subtract.outer(required, required) - np.subtract.outer(actual, actual)
    errors = required - actual
    check(errors, np.full(len(price), e))
    check(spread_error, np.zeros_like(spread_error))
    weights = biased / biased.sum()
    check(weights @ errors, e)
    ratios = np.divide.outer(price, price)
    biased_ratios = np.divide.outer(biased, biased)
    distortion = biased_ratios / ratios - 1
    check(distortion, e * np.subtract.outer(price, price) / (1 - e * price[:, None]))
    check([ratios[1, 0], biased_ratios[1, 0], distortion[1, 0]], [2, 3, 0.5])
    print(f"     Stocks 2 vs 1: price ratio {ratios[1, 0]:.0f} -> {biased_ratios[1, 0]:.0f} "
          f"({distortion[1, 0]:+.0%}); absolute spread forecast error {abs(spread_error[1, 0]) * 1e4:.0f} bp.")
    print(f"     Value-weighted forecast error across the three stocks: {weights @ errors * 1e4:.0f} bp.")
    # Give the first two stocks the covariance and fixed supply weights of case C.
    direction = np.linalg.solve(COV, errors[:2])
    check(direction / direction.sum(), HALF)
    check(np.array([-1., 1.]) @ errors[:2], 0)
    k2 = (e / vol)**2
    check(direction @ errors[:2], k2)
    print(f"     Case C: optimal test weights {HALF}, kappa = {np.sqrt(k2):.4f}, "
          f"E[z]=2 after {4 / k2:.0f} years.")
    print(f"     no finite price for P/D >= {1 / e:.0f}; kappa = {e / vol:.4f} for every P/D: "
          f"single-stock E[z]=2 after {4 / k2:.0f} years.")


if __name__ == "__main__":
    discount_rate_news()
    samuelson()
    surviving_anomalies()
    foresight()
    lost_insurance()
    elasticity()
    duration()
