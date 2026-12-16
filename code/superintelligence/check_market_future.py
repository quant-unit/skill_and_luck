"""Check the formulas and numbers of Appendix B, "The Superintelligent Capital Market".

Run from the top folder:  python3 code/superintelligence/check_market_future.py
Output quoted in the paper: data/superintelligence/results/appendix_b.txt

Uses the Market class of check_superintelligence.py (same folder). Rates are decimals
unless printed in percent or bp. Seeds are fixed.
"""

import numpy as np

from check_superintelligence import Market, check, squared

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


def consensus_and_loss(count=500):
    """B.1: the consensus forecast is pinned by clearing.
    B.2: decision loss = hedge term + (tau_bar/2) * mean squared individual error."""
    rng = np.random.default_rng(20261216)
    for _ in range(count):
        market, groups = random_market(rng)
        errors = rng.normal(0, 0.02, (len(market.p), len(market.market)))
        out = market.solve(errors, groups)
        s, tau, cov = market.s, market.tau, market.cov
        consensus = market.p @ out["f"]
        check(consensus, cov @ (market.market - s @ market.hedge) / (s @ tau))
        # The same consensus for any common shift of all errors.
        shifted = market.solve(errors + rng.normal(0, 0.02, len(market.market)), groups)
        check(market.p @ shifted["f"], consensus)
        mse = market.p @ np.einsum("jk,jk->j", errors, np.linalg.solve(cov, errors.T).T)
        hedge_term = (s / tau) @ squared(out["target"] - market.hedge, cov) / 2
        check(out["L"], hedge_term + (s @ tau) * mse / 2)
    print(f"B.1/B.2  consensus pinned and loss = mean squared error: {count} markets passed.")


def independent_models(paths=200_000):
    """Errors e_j = c + u_j with K independent model-specific parts u_j.
    Individual mean squared error does not depend on K; that of the consensus falls as 1/K."""
    rng = np.random.default_rng(1)
    inv = np.linalg.inv(COV)
    common, specific = 0.005, 0.01
    lines = []
    for k in (1, 2, 5, 10):
        c = rng.normal(0, common, (paths, 1, 2))
        u = rng.normal(0, specific, (paths, k, 2))
        e = c + u
        individual = np.einsum("pkj,ji,pki->pk", e, inv, e).mean()
        mean = e.mean(axis=1)
        consensus = np.einsum("pj,ji,pi->p", mean, inv, mean).mean()
        exact_ind = (common**2 + specific**2) * np.trace(inv)
        exact_con = (common**2 + specific**2 / k) * np.trace(inv)
        assert abs(individual / exact_ind - 1) < 0.01
        assert abs(consensus / exact_con - 1) < 0.01
        lines.append(f"  K={k:2d}: individual {individual:.5f} (exact {exact_ind:.5f}), "
                     f"consensus {consensus:.5f} (exact {exact_con:.5f})")
    print("B.2  squared Sharpe errors with K independent models:")
    print("\n".join(lines))


def statistical_floor(paths=200_000):
    """B.2: a common Gaussian prior and common data give a common posterior error with
    E ||e||^2_{Sigma^{-1}} = tr(Sigma^{-1} V_T), V_T = (Omega^{-1} + T Sigma^{-1})^{-1}."""
    rng = np.random.default_rng(2)
    inv = np.linalg.inv(COV)
    years = 50
    omega = 0.02**2 * np.eye(2)
    v = np.linalg.inv(np.linalg.inv(omega) + years * inv)
    mu = rng.multivariate_normal(np.zeros(2), omega, paths)
    mean_return = mu + rng.multivariate_normal(np.zeros(2), COV / years, paths)
    posterior = mean_return @ (v @ (years * inv)).T   # prior mean zero
    err = posterior - mu
    simulated = np.einsum("pj,ji,pi->p", err, inv, err).mean()
    exact = np.trace(inv @ v)
    assert abs(simulated / exact - 1) < 0.01
    diffuse = np.trace(inv @ COV / years)
    check(diffuse, 2 / years)
    # Case C: the 1 pp error on a market with 15% volatility is one standard error
    # of a sample mean after 225 years; the diffuse-prior expected size N/T matches
    # kappa^2 = 1/225 after 450 years.
    market_vol = np.sqrt(HALF @ COV @ HALF)
    check(market_vol, 0.15)
    check(market_vol / np.sqrt(225), 0.01)
    e = np.full(2, 0.01)
    kappa2 = e @ inv @ e
    check(kappa2, 1 / 225)
    check(2 / kappa2, 450)
    print(f"B.2  posterior floor: simulated {simulated:.6f}, exact {exact:.6f}; "
          f"diffuse prior after {years} years: {diffuse:.4f} = N/T.")
    print(f"     Case C: market vol {market_vol:.2f}, kappa^2 = 1/{1 / kappa2:.0f}, "
          f"one s.e. after 225 years, N/kappa^2 = {2 / kappa2:.0f} years.")


def selection_clock(paths=20_000, years=600, steps_per_year=4):
    """B.3: two log-growth mandates, informed (e=0) and biased (e), no flows, fixed m and Sigma.
    The log-odds of the informed wealth share is Brownian with drift kappa^2/2 and vol kappa."""
    rng = np.random.default_rng(3)
    inv = np.linalg.inv(COV)
    e = np.full(2, 0.01)
    kappa2 = e @ inv @ e

    # Exact drift and variance of d log(W_I/W_B) for random clearing drifts.
    for _ in range(200):
        mu = rng.normal(0.03, 0.02, 2)
        w_i, w_b = inv @ mu, inv @ (mu + e)
        drift = (w_i - w_b) @ mu - (w_i @ COV @ w_i - w_b @ COV @ w_b) / 2
        var = (w_i - w_b) @ COV @ (w_i - w_b)
        check(drift, kappa2 / 2)
        check(var, kappa2)

    # Simulate the market with clearing drift mu_t = Sigma m - (1 - x_t) e.
    dt = 1 / steps_per_year
    x0 = 0.01
    log_odds = np.full(paths, np.log(x0 / (1 - x0)))
    start = log_odds.copy()
    for _ in range(years * steps_per_year):
        x = 1 / (1 + np.exp(-log_odds))
        mu = COV @ HALF - (1 - x)[:, None] * e
        w_i = mu @ inv
        w_b = (mu + e) @ inv
        shock = rng.normal(0, np.sqrt(dt), (paths, 2)) @ SIGMA.T
        g_i = np.einsum("pk,pk->p", w_i, mu) - np.einsum("pk,kl,pl->p", w_i, COV, w_i) / 2
        g_b = np.einsum("pk,pk->p", w_b, mu) - np.einsum("pk,kl,pl->p", w_b, COV, w_b) / 2
        log_odds += (g_i - g_b) * dt + np.einsum("pk,pk->p", w_i - w_b, shock)
    change = log_odds - start
    mean_se = change.std() / np.sqrt(paths)
    assert abs(change.mean() - kappa2 / 2 * years) < 4 * mean_se
    assert abs(change.std() / np.sqrt(kappa2 * years) - 1) < 0.02
    print(f"B.3  selection clock: simulated mean log-odds change over {years} years "
          f"{change.mean():.4f} (exact {kappa2 / 2 * years:.4f}), sd {change.std():.4f} "
          f"(exact {np.sqrt(kappa2 * years):.4f}).")

    rows = []
    print("     kappa   drift bp   odds double   1% to 50%   detect: returns   detect: wealth  (years)")
    for kappa in (1 / 15, 0.1, 0.2, 0.5):
        k2 = kappa**2
        row = [kappa, 1e4 * k2 / 2, 2 * np.log(2) / k2, 2 * np.log(99) / k2, 4 / k2, 16 / k2]
        rows.append(row)
        print("     " + "  ".join(f"{v:10.4f}" if i == 0 else f"{v:10.1f}" for i, v in enumerate(row)))
    check(rows[0][1], 1e4 / 450)
    return rows


def published_calibrations():
    """B.3: Yan (2008) and Fedyk, Heyerdahl-Larsen and Walden (2013) on the clock.

    Both papers use power utility with the same risk aversion gamma for both investors.
    The log-odds of consumption shares are then ell/gamma, with ell the log likelihood
    ratio, which is the ell of Proposition B.3. Fedyk et al. (Section 3.1): N Lucas trees
    with dividend covariance k_N sigma^2 (I + 11'), k_N = N/(N+1); the irrational
    investor overstates the growth rate g by the fraction q for half of the trees and
    understates it for the other half. Yan (Section 4): one tree, error of half the
    Sharpe ratio 0.277, gamma = 3, expected wealth share halves in "almost 400 years".
    """
    g, q, sig, gam = 0.02, 0.2, 0.03218, 6
    published = {1: 1706, 2: 569, 100: 17, 500: 3.4}      # years to a 90% share (their Fig. 1)
    print("B.3  published calibrations on the clock: Fedyk et al. (gamma = 6, from 50% to 90%)")
    print("        N   kappa^2 = d'R^-1 d   their K   years   published")
    for n, pub in published.items():
        cov = n / (n + 1) * sig**2 * (np.eye(n) + np.ones((n, n)))
        d = np.where(np.arange(n) < max(n // 2, 1), q * g, -q * g)
        k2 = d @ np.linalg.solve(cov, d)
        their = (g / sig)**2 * q**2 * ((n + 1) if n % 2 == 0 else (n + 1 - 1 / n))  # eqs. (20)-(21)
        check(k2, their)
        years = gam * np.log(9) / (k2 / 2)
        assert abs(years / pub - 1) < 0.01
        print(f"     {n:4d}   {k2:18.5f}   {their:7.5f}   {years:6.1f}   {pub}")
        if n == 100:
            h25 = k2 * 25 / (2 * gam)
            check(round(h25, 2), 3.25)                      # their E[h_25], p. 1194
            share25 = 1 / (1 + np.exp(h25))
            idio = sig * np.sqrt(n / (n + 1))
            slow = years * (0.30 / idio)**2
            per_tree = q * g / sig
    print(f"     N = 100: E[h_25] = {h25:.2f}, irrational consumption share after 25 years "
          f"{100 * share25:.1f}% (published 3.7%); error per tree {per_tree:.3f} in Sharpe units; "
          f"with 30% instead of {100 * idio:.1f}% idiosyncratic volatility: {slow:,.0f} years.")

    k2 = (0.5 * 0.277)**2
    gam = 3
    nodes, weights = np.polynomial.hermite_e.hermegauss(120)
    weights = weights / weights.sum()

    def share(t):                                           # expected share of the biased investor
        h = k2 * t / (2 * gam) + np.sqrt(k2 * t) / gam * nodes
        return weights @ (1 / (1 + np.exp(h)))

    lo, hi = 1.0, 2000.0
    for _ in range(80):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if share(mid) > 0.25 else (lo, mid)
    median = gam * np.log(3) / (k2 / 2)
    assert abs(lo / 400 - 1) < 0.05
    print(f"     Yan: error {np.sqrt(k2):.3f} in Sharpe units, gamma = 3: expected consumption share "
          f"halves after {lo:.0f} years (median path {median:.0f}); Yan reports almost 400 years.")


def ai_capital():
    """B.4: workers hedge displacement by holding the stock of AI capital."""
    s = np.array([0.5, 0.5])
    hedges = np.array([D, np.zeros(2)])           # workers, owners
    market = Market(COV, HALF, s, np.ones(1), np.ones(2), hedges)
    out = market.solve(np.zeros((1, 2)), np.arange(2))
    check(out["mu"], [0.0195, 0.0255])
    check(out["gop"], [0.35, 0.65])
    check(out["w"][:, 0, :], [[0.65, 0.35], [0.35, 0.65]])
    # A transfer that fully offsets displacement removes the hedging demand.
    insured = Market(COV, HALF, s, np.ones(1), np.ones(2), np.zeros((2, 2)))
    check(insured.solve(np.zeros((1, 2)), np.arange(2))["mu"], [0.0225, 0.0225])
    # A transfer indexed to AI output overshoots: workers now underweight AI capital.
    taxed = Market(COV, HALF, s, np.ones(1), np.ones(2), np.array([-D, np.zeros(2)]))
    check(taxed.solve(np.zeros((1, 2)), np.arange(2))["mu"], [0.0255, 0.0195])
    print("B.4  AI capital: premia 1.95% / 2.55%, GOP (0.35, 0.65), "
          "workers hold (0.65, 0.35), owners (0.35, 0.65).")


def new_markets(count=500):
    """B.5: a zero-net-supply security on a shock eta orthogonal to Z.
    Demand h_eta + tau mu_eta / vol^2; clearing mu_eta = -vol^2 * hbar_eta / tau_bar."""
    rng = np.random.default_rng(4)
    for _ in range(count):
        k = 6
        s = rng.dirichlet(np.ones(k))
        tau = rng.uniform(0.2, 2, k)
        h_eta = rng.normal(0, 0.5, k)
        vol = rng.uniform(0.05, 0.3)
        mu_eta = -vol**2 * (s @ h_eta) / (s @ tau)
        w_eta = h_eta + tau * mu_eta / vol**2
        check(s @ w_eta, 0)
        # Gain relative to bearing the orthogonal risk unhedged (w_eta = 0).
        gain = w_eta * mu_eta - vol**2 * ((w_eta - h_eta)**2 - h_eta**2) / (2 * tau)
        check(gain, h_eta * mu_eta + tau * mu_eta**2 / (2 * vol**2)
              + vol**2 * h_eta**2 / (2 * tau))
        # Aggregate gain: what is shared minus what aggregate risk still costs.
        check(s @ gain, vol**2 * ((s / tau) @ h_eta**2 - (s @ h_eta)**2 / (s @ tau)) / 2)
        if abs(s @ h_eta) < 1e-15:
            check(mu_eta, 0)
    # Worked example: worker and plan, opposite orthogonal wage risk of 6% volatility.
    vol, h = 0.06, np.array([1.0, -1.0])
    s = np.array([0.5, 0.5])
    mu_eta = -vol**2 * (s @ h)
    check(mu_eta, 0)
    gain = vol**2 * h**2 / 2
    check(gain, [0.0018, 0.0018])
    between_b = 0.06**2
    between_full = between_b + s @ (vol * h)**2
    check(np.sqrt(between_full), np.sqrt(0.0072))
    print(f"B.5  new market: premium 0, gain {1e4 * gain[0]:.0f} bp each, root mean squared "
          f"tracking error vs all supply {100 * np.sqrt(between_full):.2f}% (was 6%).")


def price_level():
    """B.6: Gordon illustration of who pays for a shared error of z = 1 pp."""
    spread, z = 0.04, 0.01
    before, after = 1 / spread, 1 / (spread - z)
    check(before, 25)
    check(after, 100 / 3)
    rise = after / before - 1
    buyer_loss = 1 - before / after
    check(rise, 1 / 3)
    check(buyer_loss, 0.25)
    check(buyer_loss, z / spread)
    print(f"B.6  Gordon: price-dividend ratio {before:.1f} -> {after:.2f} (+{100 * rise:.1f}%); "
          f"a later buyer overpays {100 * buyer_loss:.0f}% of the price.")


def hidden_tolerance(count=500):
    """B.7: one portfolio for a category with hidden tolerances acts with the harmonic mean.
    Refining categories raises aggregate effective tolerance and lowers the premium."""
    rng = np.random.default_rng(5)
    for _ in range(count):
        n = rng.integers(2, 6)
        a = rng.normal(0, 0.1, (n, n))
        cov = a @ a.T + 0.01 * np.eye(n)
        k = 8
        s = rng.dirichlet(np.ones(k))
        tau = rng.uniform(0.2, 2, k)
        h = rng.normal(0, 0.15, (k, n))
        mu_hat = rng.normal(0.03, 0.02, n)
        old = np.arange(k) // 4
        new = np.arange(k) // 2

        def effective(groups):
            total = 0.0
            for g in np.unique(groups):
                c = groups == g
                sc = s[c] / s[c].sum()
                t_c = 1 / (sc @ (1 / tau[c]))
                w = t_c * (sc / tau[c]) @ h[c] + t_c * np.linalg.solve(cov, mu_hat)
                # First-order condition of the wealth-weighted category objective.
                grad = mu_hat - ((sc / tau[c])[:, None] * ((w - h[c]) @ cov)).sum(axis=0)
                check(grad, 0)
                total += s[c].sum() * t_c
            return total

        t_old, t_new = effective(old), effective(new)
        assert t_old <= t_new + 1e-14 <= s @ tau + 2e-14
    tau = np.array([0.5, 1.5])
    harmonic = 1 / np.mean(1 / tau)
    check(harmonic, 0.75)
    pooled = COV @ HALF / harmonic
    separate = COV @ HALF / tau.mean()
    check(pooled, [0.03, 0.03])
    check(separate, [0.0225, 0.0225])
    print(f"B.7  hidden tolerance: harmonic mean {harmonic:.2f}, premium "
          f"{100 * pooled[0]:.2f}% pooled vs {100 * separate[0]:.2f}% after disclosure; "
          f"{count} refinements passed.")


def payout_drift():
    """B.8: drift of log financial wealth ratios without flows, and with a payout rate."""
    inv = np.linalg.inv(COV)
    mu = COV @ HALF
    growth = inv @ mu
    hedger = D + inv @ mu
    g = lambda w: w @ mu - w @ COV @ w / 2
    check(g(growth) - g(hedger), 0.0018)
    payout = 0.04
    check(np.log(2) / payout, 17.328679513998633)
    print(f"B.8  growth vs hedger: {1e4 * (g(growth) - g(hedger)):.0f} bp a year; "
          f"a {100 * payout:.0f}% payout gap doubles the odds every {np.log(2) / payout:.1f} years.")


if __name__ == "__main__":
    consensus_and_loss()
    independent_models()
    statistical_floor()
    selection_clock()
    published_calibrations()
    ai_capital()
    new_markets()
    price_level()
    hidden_tolerance()
    payout_drift()
