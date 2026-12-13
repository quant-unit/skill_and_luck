# Research log: GOP paper

One entry per experiment or analysis: the question, how to repeat it, the result, where the
paper uses it, and what went wrong. Add new entries at the end. Do not rewrite old ones; add a
dated correction instead. Outputs are in `data/gop/results/`, sources in `data/gop/README.md`.

All runs: Python 3.11.4, NumPy 2.4.0, macOS. Random seeds are fixed in the scripts.

## What is still open

1. **The learning-cost formula fails on real data** (entry 8). A version with changing volatilities,
   correlations and premia is missing.
2. **The levered industry row of Table B.2** does not reproduce its first printed numbers (entry 7).
   The cause is unknown because the original code is lost.
3. **No equilibrium in which many investors buy imperfect signals and reveal them by trading.**
   Propositions C.8 and C.9 treat the two halves separately.
4. **Not read:** Didisheim et al. (NBER w33012, access refused), so not cited. Wang (1993) was
   cited from its abstract only.
5. **Not tested:** predictions 2 to 4 in Appendix C.6. All Sharpe ratios in entry 8 are before costs.

## 1. Appendix B, theory (2026-12-13)

- **Question:** How much of the GOP's growth can an investor earn who must learn it from one history?
- **Repeat:** `python3 code/gop/check_gop_identification.py`, parts `table_b1` and `verify_theorems`.
- **Output:** `appendix_b.txt`.
- **Result:** Closed forms hold. With S = 0.5 and 50 sources, 3% of the premium after 50 years.
- **Correction, same day:** The script claimed to cover Table B.1 but did not compute its columns
  for unknown S. The original code was never saved. `table_b1` was written afterwards and
  reproduces all 24 entries.

## 2. Appendix B, a century of U.S. returns (Table B.2, 2026-12-13)

- **Question:** Which portfolios do the data since 1926 rule out as growth-optimal?
- **Repeat:** the same script, part `run_empirical_refutation`. Needs four files. Daily factors and
  momentum are not in `raw/` yet; the script downloads them.
- **Result:** Cash is ruled out in 1961, the 60/40 blend in 2019. The unlevered market never is.
- **What can be repeated:**

| Rows of Table B.2 | Status |
|---|---|
| Monthly market leverage, no costs | Reproduced exactly |
| Monthly market leverage, with costs | Reproduced, with small differences (below) |
| Daily market leverage, 1/N across 49 industries, FF3+Mom | Code exists, not rerun since the first download was lost |
| Shrinkage on 10 industries (two rows), FF3 alone, FF5+Mom | **No code was saved** |
| Curves in Figure B.2 | **No code was saved** |

- **Differences with costs of 10 and 50 bp:** against cash, end 3,402 and maximum 3,570
  (printed: 3,406 and 3,565). Against 60/40, end 42.9 (42.5). Against 2.5x, end 0.5 (0.6) and
  peak in June 1932 (May 1932). The cause is probably a slightly different way of charging costs
  in the lost code. No date of refutation and no conclusion changes.
- **Cautions added to the text:** hindsight (cash survives a choice among 178 alternatives, the
  60/40 blend and 2.5x do not survive three) and power (entry 3).

## 3. Appendix C, theory and simulations (2026-12-13)

- **Question:** If nobody can beat the market, is the market the GOP?
- **Repeat:** `python3 code/gop/check_gop_unbeatable.py`, no data needed, about one minute.
- **Output:** `appendix_c.txt`.

| Part | Checks | Used in |
|---|---|---|
| 1 | Power of the test: 62% and 36% in 100 years, 14% and 1% in 36 years | C.1, Figure C.1(a), caution in B.7 |
| 2 | The level an honest upper bound must reach | C.2 |
| 3 | Hidden growth h = sqrt(N kappa g) | C.3, Table C.1 |
| 4 | Competition removes only what prices reveal | C.4 |
| 5 | Formula against published Sharpe ratios (entry 4) | C.6 |
| 6 | Full equilibrium (entry 5) | C.5, Table C.2 |

- **Wrong turn:** We first expected competition to compress the hidden premium to about
  (4 N kappa g)^(1/4). That is false: hidden growth does not change at all.

## 4. Comparison with Da, Nagel and Xiu (2024)

- **Question:** Does the formula explain the gap between feasible and infeasible Sharpe ratios?
- **Source:** NBER working paper 33070, page 40 of the PDF: infeasible Sharpe ratio 4.81 on average,
  2,833 stocks, windows of 60 months, feasible 0.62 to 0.82. The PDF is not in `literature/gop/`.
- **Result:** The formula predicts 0.95 without free parameters. The best strategy reaches 0.82.
- **Limits:** One published number, known before we applied the formula. Not a test.
- **Correction:** Earlier drafts of this comparison used 0.5 and 3 from press summaries.

## 5. Full equilibrium (2026-12-13)

- **Question:** Does hidden growth survive when price levels and volatility react to learning?
- **Repeat:** part 6 of `check_gop_unbeatable.py`.
- **Result:** Yes, exactly, if all trading uses public information (Proposition C.6). No, once
  informed traders move prices (C.8): hidden growth halves when their positions equal the noise.
- **Found on the way:** With informed traders, more price-based capital can raise or lower hidden
  growth, depending on how persistent the noise is. Exact invariance fails there.
- **Limits:** Investors are myopic, capital is fixed and parameters are known.

## 6. Test of the learning-cost formula (2026-12-13)

- **Question:** Do achievable Sharpe ratios depend on the number of assets and the length of
  history as the formula says?
- **Plan:** `prereg_learning_cost.md`. **Code:** `test_learning_cost.py`.
- **Order of events:**
  1. Plan and code written. Self-test on simulated data: `learning_cost_selftest.txt`.
  2. Dry run on invented files in the library's format. One of three universes was rejected although
     the invented data obey the formula. Cause: 40 simulated worlds instead of 2,000. With 2,000 it passed.
  3. False-alarm rate measured: 0.8% to 2.7% per universe, target 1.7%
     (`check_learning_cost_false_alarms.py`, `learning_cost_false_alarms.txt`).
  4. Plan and code frozen at 22:19 UTC: `learning_cost_frozen.sha256`.
  5. Four files downloaded, test run once: `learning_cost.txt`.
- **Result:** see entry 8.
- **Known weakness:** If the best Sharpe ratio is near 1, passing the test means little.

## 7. Table B.2 and Figure B.2 rebuilt (2026-12-13)

- **Question:** Can the rest of Table B.2 and Figure B.2 be repeated? Corrects entry 2.
- **Repeat:** `python3 code/gop/check_gop_identification.py`. All six files are now in `raw/`.
- **Output:** `appendix_b.txt`, `figure_b2.csv`, `industry_shrinkage_variants.txt`.
- **Rebuilt from the text of the paper, first attempt, no tuning:** the rows for FF3, FF5+Mom and
  10 industries, and the curves of Figure B.2.

| Part | Printed | Now |
|---|---|---|
| Figure B.2, 463 points | | all match |
| FF3+Mom (seven rows), 1/N (two rows), leverage without costs | | all match |
| FF5+Mom since 2016 | end 0.9, max 2.0 | match |
| 10 industries, long only | end 0.6, max 1.8, peak May 1932 | match, peak June 1932 |
| FF3 alone | end 2.0, max 3.8 | end **2.6**, max 3.8 |
| Cash, monthly, 10/50 bp | end 3,406, max 3,565 | end **3,402**, max **3,570** |
| Cash, daily, 10/50 bp | end 4,547, max 4,771 | end **4,528**, max **4,946** |
| 60/40, monthly, 10/50 bp | end 42.5 | end **42.9** |
| 2.5x, monthly, 10/50 bp | end 0.6, peak May 1932 | end **0.5**, peak **June 1932** |
| **10 industries, levered** | end 0.8, max 5.0, never refuted | end **15.0**, max **23.9**, **refuted June 2014** |

- **The levered industry row is not robust.** We ran the rule as described and eleven other
  readings (`explore_industry_shrinkage.py`). None gives the printed numbers. The peak without
  costs lies between 4.6 and 65. With costs of 10 and 50 bp the rule as described peaks at 6.0 and
  never refutes the market; one of the twelve readings does. So "never refutes" holds net of costs
  for the rule as described, not in general. After twelve tries a peak would have to reach 240.
- **The text of B.7 left out two facts:** on daily data, leverage of 2.5x is *not* ruled out
  (peak 12 to 16, set up to 2.61 to 2.74). With the highest costs, the 60/40 blend is ruled out in
  2024 (monthly) and 2025 (daily), not by 2019.
- **Corrected in the paper the same day**, with Chris's approval: the numbers above, a second line for
  the levered industry row with costs, its sensitivity, and the two missing facts.

## 8. Result of the learning-cost test (2026-12-13)

- **Output:** `learning_cost.txt`, one run with the frozen plan and code (checksums still match).
- **Verdict by the rule in the plan: rejected.** For the 25 size/value portfolios the learner earns
  a Sharpe ratio of 0.86 on average, the formula allows 0.46. Gap +0.40, band -0.23 to +0.23.
- **The other two sets pass:** 49 industries -0.04, 100 size/value +0.22 (just inside, band to +0.24).
  All three length gaps pass.
- **Secondary checks:** From July 1963, both size/value sets reject. Hedged against the market, the
  25 reject and the 100 sit at the edge of the band. After shuffling the months the formula fits,
  and the true order beats all 500 shuffles.
- **The direction was a surprise.** The plan expected that weaker premia after publication could
  make the formula fail, which would have meant *lower* Sharpe ratios. They are higher.
- **Exploratory, after the result was known** (`explore_learning_cost.py`,
  `learning_cost_exploratory.txt`):
  - About two thirds of the surplus goes away with full-sample instead of recent covariances.
  - Without the smallest fifth of stocks the surplus falls from 0.40 to 0.14.
  - Not the reason: stale prices (a one-year delay changes little) or one era (1966-1995 and
    1996-2026 both show it).
  - Simulated markets with drifting premia also beat the formula, by 0.1 to 0.4 on average.
- **Consequences in the paper:** new Section C.7 and Table C.3; a caveat at the comparison with Da,
  Nagel and Xiu; open question 7 in the main text mentions the failure.
- **What it does not show:** It neither confirms nor refutes the claim that hidden growth survives
  competition. Trading costs are ignored, and small stocks are expensive to trade.

## 9. Numbers quoted in the text of B.7 (2026-12-13)

- **Question:** Do the Sharpe ratios and Kelly weights in lessons 3 and 4 hold? No script printed them.
- **Repeat:** `check_gop_identification.py`, block "Numbers quoted in the text of B.7".
- **Result:** All Sharpe ratios and weights match. One date was wrong: the full-sample Kelly weights
  do worst in January 2001, not in "the 1932 momentum crash". They go bankrupt in 1937, 1980, 1987,
  2001 and 2009, and in no month of 1932. Corrected in the paper.

## 10. Feasibility: can we measure how long premia live? (2026-12-13)

- **Question:** The formula failed because it assumes that nothing changes. Can the data say how fast
  premia change, even if they cannot say what the premia are?
- **Idea:** Multiply (whitened) returns of one month with those L months later and average. This
  estimates how much of the squared Sharpe ratio survives L months.
- **Repeat:** `python3 code/gop/explore_premium_lifespan.py`, simulated data only.
- **Output:** `premium_lifespan_feasibility.txt`.
- **Result:** Works for 25 portfolios over 100 years if the true Sharpe ratio is near 2: with a
  half-life of five years, the estimate falls from 3.7 (s.d. 0.7) in the first year to 0.5 (0.4) after ten.
  Marginal near 1. Hopeless for 2,800 single stocks over 50 years (s.d. 3 to 7, signal 4).
- **Limits:** Covariances are known and constant here, but changing ones caused about two thirds of
  the surplus in entry 8. By Proposition C.5, full competition erases the trace in returns, so a
  curve at zero would not prove that nothing is hidden.
- **Not done:** no literature search on this estimator, no real data.
