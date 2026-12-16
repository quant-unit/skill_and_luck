"""Check the formulas and numbers of Appendix B, "The Superintelligent Capital Market".

Run from the top folder:  python3 code/superintelligence/check_market_future.py
Output quoted in the paper: data/superintelligence/results/appendix_b.txt

Uses the Market class of check_superintelligence.py (same folder). Rates are decimals
unless printed in percent or bp. Seeds are fixed.
"""

from math import erfc

import numpy as np

from check_superintelligence import Market, check, squared

SIGMA = np.array([[0.15, 0.10], [0.15, -0.10]])
COV = SIGMA @ SIGMA.T
HALF = np.array([0.5, 0.5])
D = np.array([0.3, -0.3])
CASE_C_ERROR = np.full(2, 0.01)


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
        # Give all clients the weighted average forecast instead. Check the
        # actual utility gain against the dispersion of the original errors.
        pooled = market.solve(np.broadcast_to(market.p @ errors, errors.shape), groups)
        check(pooled["mu"], out["mu"])
        check(pooled["w"][:, 0], np.einsum("j,ijk->ik", market.p, out["w"]))
        check(pooled["U"] - out["U"], (s @ tau) * (mse - out["bias"]) / 2)
    print(f"B.1/B.2  consensus, loss and private gain from pooling: {count} markets passed.")


def independent_models(paths=200_000):
    """Errors e_j = c + u_j with K independent model-specific parts u_j.
    Individual mean squared error does not depend on K; that of the consensus falls as 1/K."""
    rng = np.random.default_rng(1)
    inv = np.linalg.inv(COV)
    common, specific = 0.005, 0.01
    print(f"B.2  squared Sharpe errors and pooling gain (tau=1, common SD {common:.1%}, specific SD {specific:.0%}):")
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
        gain = (1 - 1 / k) * specific**2 * np.trace(inv) / 2
        check(gain, (exact_ind - exact_con) / 2)
        print(f"  K={k:2d}: individual {individual:.5f} (exact {exact_ind:.5f}), "
              f"consensus {consensus:.5f} (exact {exact_con:.5f}), "
              f"reduction {1 - exact_con / exact_ind:.0%}, pooling gain {gain * 1e4:.1f} bp/year")
        if k == 10:
            check(1 - exact_con / exact_ind, 0.72)
            check(gain, 0.00325)
            assert abs((individual - consensus) / (2 * gain) - 1) < 0.01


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
    e = CASE_C_ERROR
    kappa2 = e @ inv @ e
    check(kappa2, 1 / 225)
    check(2 / kappa2, 450)
    print(f"B.2  posterior floor: simulated {simulated:.6f}, exact {exact:.6f}; "
          f"diffuse prior after {years} years: {diffuse:.4f} = N/T.")
    print(f"     Case C: market vol {market_vol:.2f}, kappa^2 = 1/{1 / kappa2:.0f}, "
          f"one s.e. after 225 years, N/kappa^2 = {2 / kappa2:.0f} years.")


def consensus_statistic(kappa, x0, years, nodes):
    """Expected consensus statistic under B.3. Integrate over time and the
    normal distribution of log wealth odds at each date."""
    u, time_weights = np.polynomial.legendre.leggauss(nodes)
    z, normal_weights = np.polynomial.hermite_e.hermegauss(nodes)
    t = years * (1 + u[:, None]) / 2
    ell = np.log(x0 / (1 - x0)) + kappa**2 * t / 2 + kappa * np.sqrt(t) * z
    biased_share = (1 / (1 + np.exp(ell))) @ (normal_weights / np.sqrt(2 * np.pi))
    return kappa * np.sqrt(years) * (time_weights @ biased_share) / 2


def selection_clock(paths=20_000, years=900, steps_per_year=4):
    """B.3: two log-growth mandates, informed (e=0) and biased (e), no flows, fixed m and Sigma.
    The log-odds of the informed wealth share is Brownian with drift kappa^2/2 and vol kappa."""
    rng = np.random.default_rng(3)
    inv = np.linalg.inv(COV)
    e = CASE_C_ERROR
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
    residual = np.zeros(paths)
    direction = inv @ e
    consensus = COV @ HALF
    for _ in range(years * steps_per_year):
        x = 1 / (1 + np.exp(-log_odds))
        mu = consensus - (1 - x)[:, None] * e
        w_i = mu @ inv
        w_b = (mu + e) @ inv
        shock = rng.normal(0, np.sqrt(dt), (paths, 2)) @ SIGMA.T
        residual += np.einsum("ij,j->i", (consensus - mu) * dt - shock, direction)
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

    kappa = np.sqrt(kappa2)
    z_con = residual / (kappa * np.sqrt(years))
    expected = consensus_statistic(kappa, x0, years, 96)
    assert abs(expected - consensus_statistic(kappa, x0, years, 48)) < 1e-8
    assert abs(z_con.mean() - expected) < 4 * z_con.std() / np.sqrt(paths)
    assert 0 < expected < kappa * np.sqrt(years)
    print(f"     Initial informed share {x0:.0%}, T={years}: biased forecast E[z]={kappa * np.sqrt(years):.2f}; "
          f"consensus E[z]={expected:.5f} (simulated {z_con.mean():.5f}).")
    rows = []
    print("     kappa   drift bp   median odds x2   1% to 50%   E[z]=2: forecast / wealth (years)")
    for kappa in (1 / 15, 0.1, 0.2, 0.5):
        k2 = kappa**2
        row = [kappa, 1e4 * k2 / 2, 2 * np.log(2) / k2, 2 * np.log(99) / k2, 4 / k2, 16 / k2]
        rows.append(row)
        print(f"    {kappa:6.4f} {row[1]:10.1f} {row[2]:16.1f} {row[3]:11.1f}"
              f" {row[4]:17.1f} {row[5]:10.1f}")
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
    print(f"     N = 100: E[h_25] = {h25:.2f}, median biased consumption share after 25 years "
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
    print("     Full insurance: 2.25% / 2.25%; overinsurance: 2.55% / 1.95%.")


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


def category_equilibrium(cov, m, s, tau, h, groups):
    """Clear the market when each category must share a portfolio (B.7)."""
    weights, tolerances, hedges = [], [], []
    for group in np.unique(groups):
        idx = groups == group
        weights.append(s[idx].sum())
        local = s[idx] / weights[-1]
        tolerance = 1 / (local @ (1 / tau[idx]))
        tolerances.append(tolerance)
        hedges.append(tolerance * (local / tau[idx]) @ h[idx])
    effective_tau = np.dot(weights, tolerances)
    effective_hedge = np.dot(weights, hedges)
    mu = cov @ (m - effective_hedge) / effective_tau

    # Solve the category first-order conditions directly at the clearing drift.
    supply = np.zeros_like(m)
    for group in np.unique(groups):
        idx = groups == group
        precision = s[idx] / tau[idx]
        rhs = s[idx].sum() * mu + cov @ (precision @ h[idx])
        w = np.linalg.solve(precision.sum() * cov, rhs)
        check(s[idx].sum() * mu, (precision[:, None] * ((w - h[idx]) @ cov)).sum(axis=0))
        supply += s[idx].sum() * w
    check(supply, m)
    return effective_tau, effective_hedge, mu


def hidden_tolerance(count=500):
    """B.7: refinement raises effective tolerance weakly. Premia can move either way."""
    rng = np.random.default_rng(5)
    for _ in range(count):
        n = rng.integers(2, 6)
        a = rng.normal(0, 0.1, (n, n))
        cov = a @ a.T + 0.01 * np.eye(n)
        k = 8
        m = rng.dirichlet(np.ones(n))
        s = rng.dirichlet(np.ones(k))
        tau = rng.uniform(0.2, 2, k)
        h = rng.normal(0, 0.15, (k, n))
        old = category_equilibrium(cov, m, s, tau, h, np.arange(k) // 4)
        new = category_equilibrium(cov, m, s, tau, h, np.arange(k) // 2)
        assert old[0] <= new[0] + 1e-14 <= s @ tau + 2e-14

    print(f"B.7  category optimality, clearing and effective tolerance: {count} refinements passed.")
    tau = np.array([0.5, 1.5])
    for hedge, expected in [(0, [0.03, 0.0225]), (1, [0.0075, 0.01125])]:
        h = np.array([hedge * HALF, np.zeros(2)])
        pooled = category_equilibrium(COV, HALF, HALF, tau, h, np.zeros(2))
        disclosed = category_equilibrium(COV, HALF, HALF, tau, h, np.arange(2))
        check([pooled[0], disclosed[0]], [0.75, 1])
        check(pooled[1], 0.75 * hedge * HALF)
        check(disclosed[1], 0.5 * hedge * HALF)
        rates = [HALF @ pooled[2], HALF @ disclosed[2]]
        check(rates, expected)
        if hedge == 0:
            risky = tau[:, None] * np.linalg.solve(COV, disclosed[2])
            check(risky.sum(axis=1), [0.5, 1.5])
        print(f"     h1={hedge}*m, h2=0: tolerance {pooled[0]:.2f} -> {disclosed[0]:.2f}; "
              f"aggregate hedge {pooled[1].sum():.2f}m -> {disclosed[1].sum():.2f}m; "
              f"premium {rates[0]:.3%} -> {rates[1]:.3%}.")


def payout_drift(count=500):
    """B.9: compare the log wealth processes net of payouts with Proposition B.6."""
    rng = np.random.default_rng(6)
    for _ in range(count):
        n = rng.integers(2, 7)
        a = rng.normal(0, 0.1, (n, n))
        cov = a @ a.T + 0.01 * np.eye(n)
        e = rng.normal(0, 0.02, n)
        k2 = e @ np.linalg.solve(cov, e)
        m = rng.dirichlet(np.ones(n))
        x = rng.uniform()
        mu = cov @ m - (1 - x) * e
        w_i, w_b = np.linalg.solve(cov, np.column_stack([mu, mu + e])).T
        check(x * w_i + (1 - x) * w_b, m)
        check(x * mu + (1 - x) * (mu + e) - mu, (1 - x) * e)
        growth_i = w_i @ mu - (w_i @ cov @ w_i) / 2
        growth_b = w_b @ mu - (w_b @ cov @ w_b) / 2
        check((w_i - w_b) @ cov @ (w_i - w_b), k2)
        for c_i, c_b in [rng.uniform(0, 0.05, 2), (k2 / 2, 0)]:
            check((growth_i - c_i) - (growth_b - c_b), k2 / 2 - (c_i - c_b))

    # Case C. Compare median wealth odds, not expected wealth or first-passage times.
    k2 = CASE_C_ERROR @ np.linalg.solve(COV, CASE_C_ERROR)
    advantage = k2 / 2
    print(f"B.9  selection with payouts: {count} markets passed; gross advantage {1e4 * advantage:.3f} bp.")
    horizon = 50
    for gap in (0, advantage, 0.0025, 0.04):
        drift = advantage - gap
        z = drift * np.sqrt(horizon / k2)
        prob = erfc(-z / np.sqrt(2)) / 2
        if gap > 0:
            assert (4 / k2 < 2 / gap) == (drift > 0)
        if drift == 0:
            outcome = "unchanged"
            check(prob, 0.5)
        else:
            years = np.log(2) / abs(drift)
            check(np.exp(drift * years), 2 if drift > 0 else 0.5)
            outcome = ("double" if drift > 0 else "halve") + f" in {years:,.1f} years"
        print(f"     payout gap {1e4 * gap:7.3f} bp, net log-odds drift {1e4 * drift:+7.1f} bp, "
              f"median odds {outcome}; P(share rises after {horizon} years)={prob:.4%}.")
    check(advantage, 1 / 450)
    assert 0 < advantage < 0.0025
    vol = np.sqrt(HALF @ COV @ HALF)
    gap = 0.04
    threshold = vol * np.sqrt(2 * gap)
    check(2 / gap, horizon)
    check(threshold * np.sqrt(horizon) / vol, 2)
    mu = COV @ HALF
    gop = np.linalg.solve(COV, mu)
    hedger = gop + D
    cost = (gop - hedger) @ mu + (hedger @ COV @ hedger - gop @ COV @ gop) / 2
    check(cost, D @ COV @ D / 2)
    check(cost, 0.0018)
    print(f"     {gap:.0%} payout gap: identical portfolios halve informed odds in {np.log(2) / gap:.1f} years; "
          f"break-even error at {vol:.0%} volatility {100 * threshold:.2f} pp, "
          f"E[z]=2 after {2 / gap:.0f} years. Hedge cost {1e4 * cost:.0f} bp/year.")

    # Limit as the informed wealth share goes to one or zero. The same
    # consensus obtains at every intermediate share, checked above.
    consensus = HALF @ COV @ HALF
    biased_limit = consensus - HALF @ CASE_C_ERROR
    check([consensus, biased_limit], [0.0225, 0.0125])
    print(f"     Consensus market premium {consensus:.2%}; limiting true premium "
          f"{consensus:.2%} under informed dominance, {biased_limit:.2%} under biased dominance.")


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
