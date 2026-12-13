# Test plan: does the cost of learning follow the formula?

Written on 2026-12-13, before any return in the four files was used for this test.
Tests prediction 1 of Appendix C ("Breadth and length") in `tex/gop/appendix_unbeatable.tex`.
Code: `code/gop/test_learning_cost.py`. Data: `data/gop/raw/`. Output: `data/gop/results/learning_cost.txt`.

## What was known beforehand

- The industry and factor files were used in Appendix B, Table B.2. Their returns are not new to this project. The two size/value files are.
- It is common knowledge that the value and size premia were weaker after their publication. This could make the formula fail, because it assumes constant premia.
- The formula was compared with one published number (Da, Nagel and Xiu 2024) before this plan was written.

## Prediction

An investor estimates means and covariances of N assets from the last M = 12T months and holds the plug-in portfolio w = inv(Sigma_hat) mu_hat. If premia are constant, the Sharpe ratio out of sample is

    F^2 = S^2 * E(N, M) * x / (1 + x),   x = S^2 T / N,
    E(N, M) = (M-N-1)(M-N-4) / ((M-2)(M-N-2)).

E(N, M) is the cost of estimating covariances from monthly data (Appendix B, Proposition "Multiplicative penalty of unknown covariance"). The formula has no free parameter. S is the true highest Sharpe ratio. It is estimated once per universe from the full sample with the unbiased estimator of Kan and Zhou (2007),

    S_month^2 = ((M0 - N - 2) theta_hat^2 - N) / M0,

and set to zero if negative.

## Data

Kenneth French's library, monthly, value-weighted returns, July 1926 to the last month available:

1. `25_Portfolios_5x5_CSV.zip` (size and book-to-market)
2. `49_Industry_Portfolios_CSV.zip`
3. `100_Portfolios_10x10_CSV.zip` (size and book-to-market)
4. `F-F_Research_Data_Factors_CSV.zip` (market and T-bill)

Returns are in excess of the T-bill. A portfolio with any missing month in the sample is dropped. N is the number that remains.

## Design

- Windows: T = 5, 10, 20 and 40 years. A window is used only if M >= N + 24.
- Weights are re-estimated every month from the last M months and applied to the next month.
- All windows of all universes are judged on the same months, starting 40 years after the first month.
- F is the annualized mean over standard deviation of the resulting returns, before trading costs.

## Primary tests

For each of the three universes:

- Level gap: average over windows of (realized F minus predicted F).
- Length gap: (F at the longest window minus F at the shortest), realized minus predicted.

The distribution of both gaps when the formula's assumptions hold is obtained from 2,000 simulated worlds with normal, independent returns, the same N, the same dates, the same windows and true S equal to its estimate. S is re-estimated in each world.

There are six tests. Each is two-sided at 5%/6 = 0.83%.

- **Rejected**: at least one of the six gaps falls outside its band.
- **Supported**: none does, and "learning is free" (F = S) is rejected in at least two of the three universes by the same simulated standard.
- **Inconclusive**: everything else.

The rival "learning is free" is judged by the average realized F minus the estimated S, compared with its simulated distribution for an investor who knows the true weights, at 0.83% one-sided.

## Secondary checks (reported, not decisive)

1. The same test on data from July 1963, with windows of 5, 10 and 20 years.
2. The same test after hedging each portfolio against the market with the beta of the estimation window. S^2 is then the difference between the squared Sharpe ratio of portfolios plus market and that of the market.
3. Shuffling the months of the actual data 500 times. This keeps fat tails and destroys every change over time. If the real order gives lower F than the shuffled ones, premia or covariances have changed over time.

## Power, from simulated data only

The self-test was run before the download. With constant premia the code reproduces the formula to within 0.01 for N = 25, 49 and 80 and S = 1. If premia drift instead, the chance that a universe rejects the formula is:

| S | Half-life of premia | N = 25 | N = 49 | N = 80 |
|---|---|---|---|---|
| 1 | 5 years | 38% | 12% | 8% |
| 3 | 5 years | 100% | 100% | 95% |
| 3 | 20 years | 100% | 98% | 87% |

False alarms: if the formula is true, a universe is rejected in 0.8% to 2.7% of simulated worlds (N = 25 and 49, S between 1 and 2; target 1.7%).

So if the estimated S is near 1, "supported" is weak evidence: the test could hardly have failed. A rejection is informative at any S.

Anything beyond this list is exploratory and will be labelled as such.
