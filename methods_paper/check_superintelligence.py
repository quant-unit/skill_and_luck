"""Reproduce the two-stock example and check the paper's conditional identities.

Run with Python 3 and NumPy. Rates are decimals unless printed in percent or bp.
The last axis indexes assets. Account arrays have shape (clients, managers, assets).
"""

from dataclasses import dataclass

import numpy as np
from numpy.testing import assert_allclose


def check(value, target):
    assert_allclose(value, target, atol=1e-12, rtol=1e-10)


def squared(x, matrix):
    return ((x @ matrix) * x).sum(axis=-1)


def within_group(weights, group):
    """Row i assigns the conditional wealth weights of client i's category."""
    mask = group[:, None] == group
    return mask * weights / (mask @ weights)[:, None]


@dataclass
class Market:
    cov: np.ndarray
    market: np.ndarray
    s: np.ndarray
    p: np.ndarray
    tau: np.ndarray
    hedge: np.ndarray

    def solve(self, errors, categories):
        s, p, tau, cov = self.s, self.p, self.tau, self.cov
        pair = s[:, None] * p
        target = within_group(s, categories) @ self.hedge
        mean_error = p @ errors
        mu = cov @ (self.market - s @ target) / (s @ tau) - mean_error
        forecasts = mu + errors
        gop = np.linalg.solve(cov, mu)
        check((s @ tau) * (gop - self.market),
              (1 - s @ tau) * self.market - s @ self.hedge
              - (s @ tau) * np.linalg.solve(cov, mean_error))
        risky = np.linalg.solve(cov, forecasts.T).T
        w = target[:, None, :] + tau[:, None, None] * risky
        check(np.einsum("ij,ijk->k", pair, w), self.market)
        client_mean = np.einsum("j,ijk->ik", p, w)
        within = np.sum(pair * squared(w - client_mean[:, None, :], cov))
        between = s @ squared(client_mean - self.market, cov)
        total = np.sum(pair * squared(w - self.market, cov))
        check(total, within + between)

        # Evaluate both objectives directly, separately from their decompositions.
        growth = np.sum(pair * (w @ mu - squared(w, cov) / 2))
        market_growth = self.market @ mu - squared(self.market, cov) / 2
        check(market_growth - growth, total / 2)

        def utility(portfolios):
            risk = squared(portfolios - self.hedge[:, None, :], cov)
            return portfolios @ mu - risk / (2 * tau[:, None])

        informed = self.hedge + tau[:, None] * gop
        u = np.sum(pair * utility(w))
        loss = s @ utility(informed[:, None, :])[:, 0] - u
        bias = mean_error @ np.linalg.solve(cov, mean_error)
        check(2 * loss, (s @ tau) * (within / (s @ tau**2) + bias)
              + (s / tau) @ squared(target - self.hedge, cov))
        return dict(mu=mu, f=forecasts, w=w, target=target, F=within, B=between,
                    D=total, g=growth, U=u, L=loss, bias=bias, gop=gop)

    def matching(self, w, old_group):
        # Average over all possible reassignments within each old category.
        draws = within_group(self.s, old_group)
        differences = w[None, :, :, :] - self.hedge[:, None, None, :]
        risk = squared(differences, self.cov)
        random = np.einsum("ik,ikj,j->i", draws, risk, self.p)
        own = squared(w - self.hedge[:, None, :], self.cov) @ self.p
        return (self.s / self.tau) @ (random - own) / 2


def example():
    s = np.array([0.5, 0.5])
    d = np.array([0.3, -0.3])
    sigma = np.array([[0.15, 0.10], [0.15, -0.10]])
    cov = sigma @ sigma.T
    market = Market(cov, s, s, s, np.ones(2), np.array([d, -d]))
    pooled, disclosed = np.zeros(2), np.arange(2)
    zero = np.zeros((2, 2))
    cases = [
        ("A", market.hedge @ cov, pooled),
        ("Agree", zero, pooled),
        ("B", zero, disclosed),
        ("C", zero + 0.01, disclosed),
    ]
    rows = []
    print("Case    Premium %   Within %   Between %   Total %   Growth gap bp   Loss bp   Match bp")
    for name, errors, group in cases:
        out = market.solve(errors, group)
        check(s @ out["f"], [0.0225, 0.0225])
        check(s @ errors, 0.01 if name == "C" else 0)
        matching = market.matching(out["w"], pooled)
        row = [100 * (s @ out["mu"]), *(100 * np.sqrt(out[k]) for k in ("F", "B", "D")),
               5000 * out["D"], 10000 * out["L"], 10000 * matching]
        rows.append(row)
        print(f"{name:6s} " + " ".join(f"{n:10.4f}" for n in row))
    check(rows, [[2.25, 6, 0, 6, 18, 36, 0], [2.25, 0, 0, 0, 0, 18, 0],
                 [2.25, 0, 6, 6, 18, 0, 36], [1.25, 0, 6, 6, 18, 200 / 9, 36]])
    b = market.solve(zero, disclosed)
    c = market.solve(zero + 0.01, disclosed)
    for field in ("w", "f"):
        check(b[field], c[field])
    check(c["gop"], 5 * s / 9)
    check(b["U"] - c["U"], 0.01)
    threshold = 0.15 * np.sqrt(2 * 0.0036)
    check(market.solve(zero + threshold, disclosed)["L"], 0.0036)

    # Section 4.1. Evaluate each client's utility under exact replication
    # of the other client's target, keeping B's prices and liabilities fixed.
    correct = b["w"]
    swapped = correct[::-1]
    check(np.einsum("i,j,ijk->k", market.s, market.p, swapped), market.market)
    check(swapped @ b["mu"], correct @ b["mu"])
    check(squared(swapped - market.market, cov), 0.06**2)
    check(squared(swapped - correct, cov), 0.12**2)

    def surplus(w):
        return w @ b["mu"] - squared(w - market.hedge[:, None, :], cov) / 2

    swap_loss = surplus(correct) - surplus(swapped)
    random_loss = market.matching(correct, pooled)
    check(swap_loss, 0.0072)
    check(swap_loss / 2, random_loss)
    print(f"Assignment losses in bp: swapped {1e4 * swap_loss.mean():.0f}, "
          f"random {1e4 * random_loss:.0f}.")

    # Section 5.1. A universal log-growth mandate with C's common error.
    growth_only = Market(cov, s, s, s, np.ones(2), np.zeros((2, 2)))
    biased = growth_only.solve(zero + 0.01, disclosed)
    check(biased["w"] - s, 0)
    check(biased["gop"], 5 * s / 9)

    # Fully invested long-only portfolios. The spread exposure is 0.20 per unit tilt.
    z = np.array([0, 0.8, 0, -0.8])
    q = np.clip(np.array([np.repeat(z.reshape(2, 2).mean(axis=1), 2), z]), -0.5, 0.5)
    check(q.mean(axis=1), 0)
    check(0.20**2 * (q**2).mean(axis=1), [0.0064, 0.005])
    check(5000 * 0.20**2 * ((q - z)**2).mean(axis=1), [32, 9])


def check_news():
    # Integrate the normalized lognormal pricing kernel against the physical law.
    nodes, weights = np.polynomial.hermite.hermgauss(40)
    weights /= np.sqrt(np.pi)
    variance = 0.04
    log_x = np.sqrt(2 * variance) * nodes
    for gamma in (0.5, 1, 2):
        sdf = np.exp(-gamma * log_x)
        sdf /= weights @ sdf
        prices = weights * sdf
        gross = np.exp(log_x) / (prices @ np.exp(log_x))
        check(weights @ gross, np.exp(gamma * variance))
        check(prices @ (gross - 1)**2, np.expm1(variance))
        check(-weights @ np.log(sdf), gamma**2 * variance / 2)


def check_changes(count=500):
    rng = np.random.default_rng(20261213)
    for _ in range(count):
        n = rng.integers(2, 8)
        m, s, p = [rng.dirichlet(np.ones(k)) for k in (n, 12, 4)]
        sigma = rng.normal(0, 0.1, (n, n))
        cov = sigma @ sigma.T + 0.01 * np.eye(n)
        old, new = np.arange(12) // 4, np.arange(12) // 2
        tau = rng.uniform(0.2, 2, 3)[old]
        market = Market(cov, m, s, p, tau, rng.normal(0, 0.15, (12, n)))
        # The funding-ratio first-order condition uses proportional liability risk.
        ell = rng.normal(0, 0.2, (12, n))
        mu = rng.normal(0, 0.03, n)
        w = (1 - tau[:, None]) * ell + tau[:, None] * np.linalg.solve(cov, mu)
        check(mu - ell @ cov - ((w - ell) @ cov) / tau[:, None], 0)
        errors, revised = rng.normal(0, 0.02, (2, 4, n))
        a = market.solve(errors, old)
        b = market.solve(revised, new)
        z = p @ (revised - errors)
        shifted = market.solve(errors + z, old)
        for field in ("w", "f"):
            check(shifted[field], a[field])
        j = a["F"] - b["F"]
        delta2 = squared(b["target"] - a["target"], cov)
        k = s @ delta2
        gain = ((s @ tau) * j / (s @ tau**2) + (s / tau) @ delta2) / 2
        check(b["B"] - a["B"], k)
        check(b["D"] - a["D"], k - j)
        check(b["g"] - a["g"], -m @ z + (j - k) / 2)
        check(b["U"] - a["U"], -m @ z + gain)
        check(b["L"] - a["L"], (s @ tau) * (b["bias"] - a["bias"]) / 2 - gain)
        check(market.matching(b["w"], old), (s / tau) @ delta2)
        check(squared(b["gop"] - m, cov) - squared(a["gop"] - m, cov),
              z @ np.linalg.solve(cov, z) - 2 * (a["gop"] - m) @ z)
    print(f"Passed the examples and {count} generated markets.")


if __name__ == "__main__":
    example()
    check_news()
    check_changes()

