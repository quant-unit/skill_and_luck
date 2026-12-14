# Test plan: do size and value premia outside the U.S. fade, or do they stay?

Written on 2026-12-14, before the three regional files were downloaded.
Code: `code/gop/test_premium_lifespan.py`. Output: `data/gop/results/premium_lifespan_test.txt`.

## What was known beforehand

- The U.S. result that suggested this test (`LOG.md`, entry 11): among 25 size/value portfolios, the
  squared Sharpe ratio still alive is 2.1 at lags of 13-60 months and still 2.1 at 121-240 months.
  It was found while exploring, so it needs new data.
- It is common knowledge that value stocks beat growth stocks in many countries after 1990, and that
  the value premium was weak in the 2010s. So "premia are alive" would be no surprise. The open
  question is whether the curve stays flat.
- We have not used any regional return in this project, and have not looked at the files.

## Prediction

Let gamma(L) be the squared Sharpe ratio still alive after L months. For size and value portfolios
outside the U.S. the curve is above zero at 13-60 months and higher at 121-240 months than a
half-life of five years allows.

## Data

Kenneth French's library, monthly, value-weighted returns in U.S. dollars, July 1990 to the last month:

1. `Europe_25_Portfolios_ME_BE-ME_CSV.zip`
2. `Japan_25_Portfolios_ME_BE-ME_CSV.zip`
3. `Asia_Pacific_ex_Japan_25_Portfolios_ME_BE-ME_CSV.zip`

The T-bill comes from `F-F_Research_Data_Factors`, which we already have. North America is left out
because it is mostly the U.S. market. A portfolio with any missing month is dropped.

## Design

- gamma is estimated with the covariance matrix of the last 120 months, corrected for estimation error.
- "Early" is the average over lags 13-60, "late" over lags 121-240. Both are averaged over the three
  regions with equal weight. The first year is left out because momentum is a separate, known effect.
- **Is anything alive?** Every month gets a random sign, the same in all regions. This removes all premia
  but keeps the volatility of every month and the links between regions. p-value: share of 1,000 such
  histories with an early value at least as high as the real one.
- **Does it fade?** To the same sign-flipped histories we add premia with a half-life of 5 years, or
  premia that last forever. Their size is set so that the early value matches the real one on average.
  - Five years, p-value: share of histories with a late value at least as high as the real one.
  - Forever, p-value: share of histories with a late value at least as low as the real one.

## Decision, fixed now (all p-values one-sided at 5%)

| Verdict | Rule |
|---|---|
| **Lasts** (prediction supported) | alive; half-life of 5 years rejected; permanent not rejected |
| **Fades** (prediction wrong) | alive; permanent rejected |
| **Not alive** (prediction wrong) | the early value could be luck |
| **Undecided** | alive; neither rejected |

The primary test is run once.

## Secondary checks (reported, not decisive)

1. Each region on its own.
2. Without the smallest fifth of stocks.
3. The whole curve, including the first year.
4. The same test against a half-life of 10 years. It has too little power to be decisive.

## Power, from invented data only

Three linked regions (correlation 0.5 in the noise) with common swings in volatility, 436 months,
120 data sets per row:

| Truth: S^2 at the start | Half-life | Not alive | Undecided | Fades | Lasts |
|---|---|---|---|---|---|
| 0 (nothing) | | 95% | 2% | 3% | 0% |
| 1 | 5 years | 58% | 18% | 22% | 1% |
| 2 | 5 years | 28% | 21% | 47% | 4% |
| 3 | 5 years | 7% | 22% | 67% | 4% |
| 2 | 10 years | 18% | 19% | 52% | 11% |
| 1 | forever | 46% | 25% | 13% | 16% |
| 2 (as in the U.S.) | forever | 4% | 11% | 8% | **78%** |
| 3 | forever | 0% | 2% | 8% | 91% |

"Lasts" is rarely wrong (at most 4% if the half-life is 5 years). "Fades" is less safe: it appears in 8 to
13% of data sets with permanent premia, because the height of the curve has to be estimated.

The design was chosen on U.S. and invented data (`explore_lifespan_design.py`,
`premium_lifespan_design.txt`). Six broad portfolios instead of 25 gain nothing. Judging the late
value alone beats judging late minus early.

## What this test cannot show

- "Lasts" means longer than a half-life of about five years, not forever. With 36 years of data, even
  ten years is told apart from "forever" only about half the time.
- If the premia are half as large as in the U.S., the test will usually end "not alive" or "undecided".
- The regions are not independent of the U.S. or of each other. Their stock markets move together.
- Premia that are large but fully competed away leave no trace in returns (Appendix C, Proposition
  on competition). "Not alive" would not prove that nothing is hidden.
- Trading costs are ignored.

Anything beyond this list is exploratory and will be labelled as such.
