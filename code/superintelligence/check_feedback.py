"""Check the formulas and numbers of Appendix C, "Feedback and Fragility".

Run from the top folder:  python3 code/superintelligence/check_feedback.py
Output quoted in the paper: data/superintelligence/results/appendix_c.txt

Uses the Market class of check_superintelligence.py (same folder). Rates are decimals
unless printed in percent or bp. Seeds are fixed.
"""

from math import erf

import numpy as np

from check_superintelligence import Market, check, squared, within_group

SIGMA = np.array([[0.15, 0.10], [0.15, -0.10]])
COV = SIGMA @ SIGMA.T
HALF = np.array([0.5, 0.5])
D = np.array([0.3, -0.3])


def random_market(rng, clients=12, managers=4):
    n = rng.integers(2, 7)
    m, s, p = [rng.dirichlet(np.ones(k)) for k in (n, clients, managers)]
    a = rng.normal(0, 0.1, (n, n))
    cov = a @ a.T + 0.01 * np.eye(n)
    groups = np.arange(clients) // 4
    tau = rng.uniform(0.2, 2, clients // 4)[groups]
    hedge = rng.normal(0, 0.15, (clients, n))
    return Market(cov, m, s, p, tau, hedge), groups


def solve_shared_cov(market, perceived, errors, groups):
    """Every manager optimizes with the same perceived covariance matrix.
    Clients are evaluated with the true one, market.cov."""
    s, p, tau, cov, m = market.s, market.p, market.tau, market.cov, market.market
    target = within_group(s, groups) @ market.hedge
    hbar, taubar = s @ target, s @ tau
    mean_error = p @ errors
    mu = perceived @ (m - hbar) / taubar - mean_error
    forecasts = mu + errors
    w = target[:, None, :] + tau[:, None, None] * np.linalg.solve(perceived, forecasts.T).T
    return dict(mu=mu, f=forecasts, w=w, target=target, hbar=hbar, taubar=taubar,
                mean_error=mean_error)


def shared_covariance(count=500):
    """C.1: a shared covariance error is invisible in holdings and acts at the
    decision date like the common mean error z = (Sigma - Sigma_hat)(m - hbar)/taubar."""
    rng = np.random.default_rng(20261217)
    for _ in range(count):
        market, groups = random_market(rng)
        s, p, tau, cov, m = market.s, market.p, market.tau, market.cov, market.market
        n = len(m)
        b = rng.normal(0, 0.1, (n, n))
        perceived = b @ b.T + 0.01 * np.eye(n)
        errors = rng.normal(0, 0.02, (len(p), n))
        out = solve_shared_cov(market, perceived, errors, groups)
        target, hbar, taubar, ebar = out["target"], out["hbar"], out["taubar"], out["mean_error"]
        pair = s[:, None] * p
        w = out["w"]
        # Clearing and the consensus forecast.
        check(np.einsum("ij,ijk->k", pair, w), m)
        check(p @ out["f"], perceived @ (m - hbar) / taubar)
        # Active portfolio: the client component is unchanged; the manager
        # component uses the perceived covariance matrix.
        client = target - hbar + (tau / taubar - 1)[:, None] * (m - hbar)
        manager = tau[:, None, None] * np.linalg.solve(perceived, (errors - ebar).T).T
        check(w - m, client[:, None, :] + manager)
        # Common forecasts: holdings do not depend on the common model at all.
        common = solve_shared_cov(market, perceived, np.broadcast_to(ebar, errors.shape), groups)
        check(common["w"][:, 0, :], target + (tau / taubar)[:, None] * (m - hbar))
        # True drift equals that of a correct-covariance market with mean error ebar + z.
        z = (cov - perceived) @ (m - hbar) / taubar
        reference = market.solve(errors + z, groups)
        check(out["mu"], reference["mu"])
        # Decision loss evaluated directly with the true covariance matrix.
        mu = out["mu"]
        informed = market.hedge + tau[:, None] * np.linalg.solve(cov, mu)

        def utility(portfolios):
            risk = squared(portfolios - market.hedge[:, None, :], cov)
            return portfolios @ mu - risk / (2 * tau[:, None])

        loss = s @ utility(informed[:, None, :])[:, 0] - np.sum(pair * utility(w))
        client_mean = np.einsum("j,ijk->ik", p, w)
        within = np.sum(pair * squared(w - client_mean[:, None, :], cov))
        hedge_term = (s / tau) @ squared(target - market.hedge, cov) / 2
        common_error = ebar + z
        expected = (taubar * within / (2 * (s @ tau**2)) + hedge_term
                    + taubar * common_error @ np.linalg.solve(cov, common_error) / 2)
        check(loss, expected)
    print(f"C.1  shared covariance error: clearing, holdings, drift and loss in {count} markets passed.")


def case_c_sigma(draws=200_000):
    """The two-stock example with a risk model that understates variance by 4/9."""
    hedge = np.array([D, -D])
    market = Market(COV, HALF, np.array([0.5, 0.5]), np.array([0.5, 0.5]), np.ones(2), hedge)
    groups = np.arange(2)
    perceived = (5 / 9) * COV
    out = solve_shared_cov(market, perceived, np.zeros((2, 2)), groups)
    z = (COV - perceived) @ HALF
    check(z, [0.01, 0.01])
    check(out["w"][:, 0, 0], [0.8, 0.2])
    check(out["mu"], [0.0125, 0.0125])
    check(out["f"][0], out["mu"])
    loss = z @ np.linalg.solve(COV, z) / 2
    check(loss, (0.01 / 0.15) ** 2 / 2)
    true_vol = np.sqrt(HALF @ COV @ HALF)
    seen_vol = np.sqrt(HALF @ perceived @ HALF)
    stock_vol = np.sqrt(np.diag(COV))
    print(f"C.1  case C_Sigma: Sigma_hat = 5/9 Sigma, z = {100 * z[0]:.2f}% per stock, "
          f"loss {1e4 * loss:.1f} bp, true drift = stated forecast = {out['mu'][0]:.2%}, "
          f"weights in stock 1: {out['w'][0, 0, 0]:.0%} / {out['w'][1, 0, 0]:.0%}.")
    print(f"     market volatility {true_vol:.2%} true, {seen_vol:.2%} perceived; "
          f"stock volatility {stock_vol[0]:.2%} true, {np.sqrt(5 / 9) * stock_vol[0]:.2%} perceived.")

    # Detection. Log sample variance of N independent normal returns with known
    # mean has standard deviation about sqrt(2/N).
    # The statistic is (log sample variance - log model variance) / sqrt(2/N).
    # The log of a sample variance is biased down by about 1/N, so the exact
    # count is found by simulation.
    ratio = 9 / 5
    needed = 8 / np.log(ratio) ** 2
    rng = np.random.default_rng(20261218)
    first = None
    for n in range(15, 41):
        sample = rng.chisquare(n, draws) / n      # sample variance / true variance
        stat = (np.log(sample) + np.log(ratio)) / np.sqrt(2 / n)
        if first is None and stat.mean() >= 2:
            first = (n, stat.mean())
    print(f"     variance test: E[z] = 2 after {needed:.1f} returns asymptotically; "
          f"simulated E[z] first reaches 2 at N = {first[0]} ({first[1]:.3f}). "
          f"Mean test in case C: E[z] = 2 after {4 / (0.01 / 0.15) ** 2:.0f} years.")


def echo_process(G, users, eps):
    """Simulate the rule mechanically. 'users' equal managers share the model;
    each one subtracts only its own previous price impact (users = 1: echo-aware;
    users = inf: echo-blind). Returns the return surprises for the news eps."""
    periods = len(eps)
    own = 0.0 if users == np.inf else G / users      # own footprint per unit signal
    s = np.empty(periods)
    signal = 0.0
    for t in range(periods):
        s[t] = eps[t] + G * signal                    # impact of last period's revisions
        signal = s[t] - own * signal                  # remove own footprint only
    return s


def echo_moments(G, users):
    """Closed form: the signal is AR(1) with coefficient G(1 - 1/users).
    Returns the variance ratio, lag-1 autocorrelation and long-run price response."""
    g2 = 0.0 if users == 1 else G * (1 - 1 / users)
    var = 1 + G**2 / (1 - g2**2)
    ac1 = G * (1 - g2**2 + G * g2) / (1 - g2**2 + G**2)
    return var, ac1, 1 + G / (1 - g2)


def learning_echo(periods=400_000):
    """C.2: returns under an echo-blind and an echo-aware learning rule."""
    rng = np.random.default_rng(20261219)
    for G in (0.3, 0.6, 0.9):
        for users in (1, 10, np.inf):
            s = echo_process(G, users, rng.standard_normal(periods))
            var, ac1, total = echo_moments(G, users)
            assert abs(s.var() - var) < 0.03 * var, (G, users, s.var(), var)
            assert abs(np.corrcoef(s[1:], s[:-1])[0, 1] - ac1) < 0.01, (G, users)
            impulse = np.zeros(4000)
            impulse[0] = 1.0
            check(echo_process(G, users, impulse).sum(), total)
    # The two limits in closed form.
    for G in (0.3, 0.6, 0.9):
        check(echo_moments(G, np.inf), (1 / (1 - G**2), G, 1 / (1 - G)))
        check(echo_moments(G, 1), (1 + G**2, G / (1 + G**2), 1 + G))
    print(f"C.2  echo rule: simulated variance and autocorrelation match the closed forms "
          f"(G = 0.3, 0.6, 0.9; 1, 10 and infinitely many users; {periods:,} periods).")
    print("     G     vol ratio: blind  N=10  aware    lag-1 autocorr: blind  N=10  aware"
          "    long-run response: blind   N=10  aware")
    for G in (0.3, 0.6, 0.9, 0.99):
        vb, ab, tb = echo_moments(G, np.inf)
        v10, a10, t10 = echo_moments(G, 10)
        va, aa, ta = echo_moments(G, 1)
        print(f"   {G:5.2f}    {np.sqrt(vb):15.3f} {np.sqrt(v10):5.3f} {np.sqrt(va):6.3f}"
              f"    {ab:21.3f} {a10:5.3f} {aa:6.3f}"
              f"    {tb:24.2f} {t10:6.2f} {ta:6.2f}")


def risk_revision(count=500):
    """C.3: a persistent proportional revision of a shared covariance matrix."""
    rng = np.random.default_rng(20261220)
    for _ in range(count):
        market, groups = random_market(rng)
        s, p, tau, m = market.s, market.p, market.tau, market.market
        n = len(m)
        x, phi = rng.uniform(0, 0.5), rng.uniform(0, 1)
        target = within_group(s, groups) @ market.hedge
        hbar, taubar = s @ target, s @ tau
        c = market.cov @ (m - hbar) / taubar
        # A share phi of every client's risk-tolerance-weighted wealth uses (1 + x) Sigma.
        f = c * (1 + x) / (1 + x - phi * x)
        demand = (phi / (1 + x) + 1 - phi) * taubar * np.linalg.solve(market.cov, f)
        check(demand, m - hbar)
    r, premium, g = 0.02, 0.03, 0.01
    pd = 1 / (r + premium - g)
    check(pd, 25)
    rows = []
    for phi in (1.0, 0.5):
        for x in (0.10,):
            new = premium * (1 + x) / (1 + x - phi * x)
            exact = np.log((1 / (r + new - g)) / pd)
            rows.append((phi, x, new, exact, -pd * phi * x * premium))
    check(pd * premium, 5 * (1 - 0.85))               # Pi c = M (1 - beta_H)
    print(f"C.3  shared risk revision: clearing premium c(1+x)/(1+x-phi x) in {count} markets passed.")
    for phi, x, new, exact, first in rows:
        print(f"     phi = {phi:.1f}, x = {x:.0%}: premium {premium:.2%} -> {new:.3%}, "
              f"log price change {exact:+.2%} (first order {first:+.2%}).")
    print(f"     Pi c = {pd * premium:.2f} = M (1 - beta_H) with M = 5, beta_H = 0.85.")


def normal_cdf(x):
    return 0.5 * (1 + erf(x / np.sqrt(2)))


def perfect_forecasts(draws=400_000, stocks=2_000, sections=200):
    """C.4: what an exact forecast of expected returns delivers over Y years."""
    rng = np.random.default_rng(20261221)
    sigma, spread = 0.30, 0.03
    horizons = (1, 5, 10, 30)
    rows = {}
    for gap in (0.02, 0.05):
        rows[gap] = []
        for years in horizons:
            exact = normal_cdf(gap * np.sqrt(years) / (sigma * np.sqrt(2)))
            common = rng.normal(0, 0.15 * np.sqrt(years), draws)       # cancels in the pair
            r1 = 0.05 * years + gap * years + common + sigma * np.sqrt(years) * rng.standard_normal(draws)
            r2 = 0.05 * years + common + sigma * np.sqrt(years) * rng.standard_normal(draws)
            assert abs((r1 > r2).mean() - exact) < 0.003, (gap, years)
            rows[gap].append(exact)
    corr = []
    for years in horizons:
        exact = spread * np.sqrt(years) / np.sqrt(spread**2 * years + sigma**2)
        mu = rng.normal(0.05, spread, (sections, stocks))
        common = rng.normal(0, 0.15 * np.sqrt(years), (sections, 1))
        r = mu * years + common + sigma * np.sqrt(years) * rng.standard_normal((sections, stocks))
        simulated = np.mean([np.corrcoef(a, b)[0, 1] for a, b in zip(mu, r)])
        assert abs(simulated - exact) < 0.005, (years, simulated, exact)
        corr.append(exact)
    print(f"C.4  perfect forecasts: hit rates and correlations match simulation "
          f"({draws:,} pairs; {sections} cross-sections of {stocks:,} stocks).")
    print("     horizon (years)            " + "".join(f"{y:>8d}" for y in horizons))
    for gap in rows:
        print(f"     P(win), gap {100 * gap:.0f} pp, 30% vol " + "".join(f"{100 * p:7.1f}%" for p in rows[gap]))
    print(f"     corr, sd(mu) 3 pp, 30% vol  " + "".join(f"{c:8.2f}" for c in corr))
    print(f"     years for a 1 pp standard error of one stock's mean at 30% vol: {(sigma / 0.01) ** 2:.0f}")


def sharpe_ceiling(count=500):
    """C.5: with correct forecasts the maximal Sharpe ratio exceeds the market's
    only through hedging demand orthogonal (in Sigma) to the market."""
    rng = np.random.default_rng(20261222)
    for _ in range(count):
        market, groups = random_market(rng)
        s, p, tau, cov, m = market.s, market.p, market.tau, market.cov, market.market
        n = len(m)
        target = within_group(s, groups) @ market.hedge
        hbar, taubar = s @ target, s @ tau
        mu = market.solve(np.zeros((len(p), n)), groups)["mu"]
        check(mu, cov @ (m - hbar) / taubar)
        vm = m @ cov @ m
        a = m @ cov @ (m - hbar) / vm
        u = (m - hbar) - a * m
        check(m @ cov @ u, 0)
        max_sr2 = mu @ np.linalg.solve(cov, mu)
        market_sr = (m @ mu) / np.sqrt(vm)
        check(market_sr, a * np.sqrt(vm) / taubar)
        check(max_sr2, market_sr**2 + u @ cov @ u / taubar**2)
        # With a mean error the ceiling is the Sigma-norm of (m - hbar)/taubar - Sigma^-1 ebar.
        errors = rng.normal(0, 0.02, (len(p), n))
        mu_e = market.solve(errors, groups)["mu"]
        x = (m - hbar) / taubar - np.linalg.solve(cov, p @ errors)
        check(mu_e @ np.linalg.solve(cov, mu_e), x @ cov @ x)
    # AI capital economy of Section B.4: workers (half of wealth) hedge d.
    hbar = D / 2
    mu = COV @ (HALF - hbar)
    max_sr = np.sqrt(mu @ np.linalg.solve(COV, mu))
    market_sr = HALF @ mu / np.sqrt(HALF @ COV @ HALF)
    check(HALF @ COV @ hbar, 0)
    print(f"C.5  Sharpe ceiling: identity with and without mean errors in {count} markets passed.")
    print(f"     B.4 AI capital: market Sharpe {market_sr:.3f}, maximal Sharpe {max_sr:.3f}, "
          f"orthogonal hedge ||d/2|| = {np.sqrt(hbar @ COV @ hbar):.0%}.")
    taubar, vol, premium = 0.75, 0.15, 0.03
    check(vol**2 / taubar, premium)                      # Table A.2 calibration, no hedges
    sm = premium / vol
    for target in (2.2, 5.0, 7.4):
        print(f"     maximal Sharpe {target:.1f} with market Sharpe {sm:.1f} and taubar {taubar}: "
              f"needs ||u|| = {taubar * np.sqrt(target**2 - sm**2):.2f} "
              f"({100 * taubar * np.sqrt(target**2 - sm**2):.0f}% annual volatility per dollar of wealth).")


if __name__ == "__main__":
    shared_covariance()
    case_c_sigma()
    learning_echo()
    risk_revision()
    perfect_forecasts()
    sharpe_ceiling()
