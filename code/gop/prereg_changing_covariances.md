# Test plan: does the learning-cost formula hold once covariances may change?

Written on 2026-12-14, before the three files were downloaded.
Code: `code/gop/test_changing_covariances.py`. Output: `data/gop/results/changing_covariances_test.txt`.

## What was known beforehand

- The old formula failed for 25 U.S. size/value portfolios (`LOG.md`, entry 8). The new one was built
  afterwards and fits them (entry 14). That is no evidence, because we knew these returns. Hence new data.
- It is common knowledge that momentum and short-term reversal earned large returns before costs, that
  momentum crashed in 1932 and 2009, and that short-term reversal became weaker in recent decades. A weaker
  premium could make the new formula fail, because it assumes constant premia.
- The three sets hold the same U.S. stocks as the size/value portfolios, sorted differently. Their risk
  changes in similar ways. So this is a test on new portfolios, not on a new market.
- We have not used returns of portfolios sorted by size and past returns in this project, and have not looked at
  the files. The momentum *factor* was used in Appendix B.

## Prediction

An investor estimates means and covariances of N portfolios from the last M = 12T months and holds the
plug-in portfolio. If premia are constant but covariances change, the Sharpe ratio out of sample is

    F = sqrt(12) a / sqrt(b + v N / (M E(N, M))),
    a = mean of mu' G_t mu,   b = mean of mu' G_t Sigma_t G_t mu,   v = mean of tr(G_t Sigma_t) / N,

where G_t is the unbiased inverse covariance matrix of the window before month t. Nothing is fitted to the
investor's returns. mu comes from all months, corrected for its estimation error. With constant
covariances this is the old formula.

## Data

Kenneth French's library, monthly, value-weighted U.S. returns, January 1931 to the last month:

1. `25_Portfolios_ME_Prior_12_2_CSV.zip` (size and momentum)
2. `25_Portfolios_ME_Prior_1_0_CSV.zip` (size and short-term reversal)
3. `25_Portfolios_ME_Prior_60_13_CSV.zip` (size and long-term reversal)

January 1931 is when the third set begins. Returns are in excess of the T-bill, which we already have. A
portfolio with any missing month is dropped.

## Design

- Windows T = 5, 10, 20, 40 years. All are judged on the same months, starting 40 years after the first.
- **Average gap:** realized minus predicted F, averaged over the windows and the three sets.
- **Length gap:** (realized minus predicted) at 40 years minus the same at 5 years, averaged over the sets.
- **Band of the new formula:** 2,000 histories with constant premia and the real path of risk. Every month's
  surprise gets a random sign, the same in all sets, so the links between the sets stay.
- **Band of the old formula:** the same histories with shuffled months, so that risk does not change over time.

## Decision, fixed now

| Verdict | Rule |
|---|---|
| **Failed** | The average gap or the length gap of the new formula lies outside its band (2.5% each, two-sided) |
| **Supported** | Both lie inside, and the average gap of the old formula lies outside the old formula's band (5%, two-sided) |
| **Undecided** | Both lie inside, and the old formula is not rejected either |

The primary test is run once.

## Secondary checks (reported, not decisive)

1. Each set on its own.
2. The three sets without the smallest fifth of stocks.

## Power

Risk from the known size/value portfolios since 1931, invented premia, one set instead of three, 400 histories
per row. Share of "supported" and "failed":

| Truth | S^2 = 0.5 | S^2 = 1 | S^2 = 2 | S^2 = 4 |
|---|---|---|---|---|
| Premia constant, risk changes: **supported** | 72% | 91% | 96% | 93% |
| the same: failed (false alarm) | 4% | 8% | 4% | 7% |
| Premia and risk constant: supported (wrong) | 6% | 6% | 6% | 4% |
| Premia rise and fall with risk: failed | 17% | 34% | 80% | 99% |
| Premia drift, half-life 5 years: failed | 35% | 84% | 100% | 100% |
| Premia drift, half-life 20 years: failed | 25% | 64% | 93% | 97% |

So both verdicts are informative if S^2 is 1 or more. At 0.5, "supported" is weak evidence against drifting
premia (30 to 52% of those histories would be called "supported" too).

## What this test cannot show

- The formula explains how much an investor loses by learning, given the real path of risk. It does not say
  how risk will change, so it is not a forecast of future Sharpe ratios.
- Trading costs are ignored. Momentum and short-term reversal are expensive to trade.
- Nothing follows for premia that competition has already erased from returns.

Anything beyond this list is exploratory and will be labelled as such.
