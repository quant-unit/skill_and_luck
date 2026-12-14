# Research log: GOP paper

One entry per experiment or analysis: the question, how to repeat it, the result, where the
paper uses it, and what went wrong. Add new entries at the end. Do not rewrite old ones; add a
dated correction instead. Outputs are in `data/gop/results/`, sources in `data/gop/README.md`.

All runs: Python 3.11.4, NumPy 2.4.0, macOS. Random seeds are fixed in the scripts.

## What is still open

1. **The learning-cost formula fails on real data** (entry 8). A version with changing premia exists
   (entry 11), but it does not forecast one half of the data from the other any better. A version with
   changing covariances (entry 14) gets the average level right on new data, but not the value of long
   windows (entry 15). Missing: a version in which covariances and premia both change.
2. **The levered industry row of Table B.2** does not reproduce its first printed numbers (entry 7).
   The cause is unknown because the original code is lost.
3. **No equilibrium in which many investors buy imperfect signals and reveal them by trading.**
   Propositions C.8 and C.9 treat the two halves separately.
4. **Read only in part or from abstracts:** Fleming, Kirby and Ostdiek (2001) from the abstract. MacKinlay (1995)
   only through Chernov et al. (2026). Proofs of Chernov et al. not checked (entry 16). What was read of the
   other papers is in entry 17.
5. **The flat U.S. curve was not confirmed abroad** (entry 13). Outside the U.S. the last 1 to 5 years say
   little about future premia, but the returns of 5 to 20 years ago do. We do not know why.
6. **Not tested:** predictions 2 to 4 in Appendix C.6. All Sharpe ratios in entry 8 are before costs.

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

## 11. How long do premia live? Formula, estimator, U.S. data (2026-12-13 and 14)

- **Question:** Did the formula fail in entry 8 because premia change? And how long do they last?
- **Repeat:** `python3 code/gop/premium_lifespan.py --us` (about seven minutes).
- **Output:** `premium_lifespan.txt`. Sections A and B use simulated data, C to E the U.S. files, F
  simulated data.
- **The curve:** gamma(L) is the squared Sharpe ratio still alive after L months. It equals the average
  return of holding portfolios in proportion to their returns L months ago, weighted with the
  inverse of a recent covariance matrix. Permanent premia give a flat line.
- **The formula:** with a window of T years, F^2 = E(N,M) A^2 / (v N/T + G). A is the average of the
  curve over the window, G its average over all pairs of months in the window, v corrects for old
  covariances. A flat curve and v = 1 give back the formula of entry 8. We set v = 1 and did not
  measure it.
- **Simulated data:** The formula is within 0.07 of the simulated Sharpe ratios (drifting premia,
  constant covariances). The estimator is right on average when covariances are constant. With
  slow swings in volatility it reads about a quarter too low against an investor who knows them.
  Its reported standard errors are too small for long-lived premia (0.35 reported, 0.57 true).
- **U.S. data, EXPLORATORY** (the same returns as in entry 8):

| Lags in months | 2-12 | 13-60 | 61-120 | 121-240 | 241-480 |
|---|---|---|---|---|---|
| 25 size/value | 4.5 | 2.1 | 2.3 | 2.1 | 2.2 |
| Same, without the smallest fifth | 2.4 | 0.9 | 1.0 | 0.5 | 1.3 |
| 49 industries | 10.7 | 0.3 | -0.5 | 0.1 | 0.6 |

  - **Size and value:** a burst in the first year, then a flat line out to 40 years. If all premia had a
    single half-life of 20 years or less, so flat a line would appear in at most 2% of simulated
    worlds. With 40 years it is 2 to 5%. A mix of permanent and fading premia is not ruled out.
  - **Industries:** a strong burst in the first year (momentum), then nothing we can see.
  - **What this says about entry 8:** For size and value, slowly fading premia are *not* a good
    explanation. With recent covariances the squared Sharpe ratio is 2.1, with one covariance matrix
    for the whole century 0.8. The covariances change, and the old formula misses that.
- **The new formula does not forecast better.** It looks good when the curve comes from the same
  months, but that is partly circular: A is itself an average return. With the curve from the
  other half of the months, the average miss is 0.26. The old formula, given the same half, misses by
  0.21. We keep the curve and do not claim that the new formula repairs the old one.
- **Wrong turn:** The first version of the estimator was twelve times too large (annualized twice)
  and took a lagged month out of an uncentred covariance, which biased it. Both showed up on
  simulated data and were fixed before any U.S. return was used.
- **Literature** (about ten searches; not exhaustive):
  - *Alti, Johnson and Titman*, "The Performance of Characteristic-Sorted Portfolios" (April 2025 version,
    model and estimates read, https://faculty.mccombs.utexas.edu/aydogan.alti/Research/AJT.pdf).
    Closest. They estimate a half-life by maximum likelihood, one portfolio at a time, with quarterly
    U.S. returns 1963-2021. Value, investment and profitability fit both constant and drifting premia.
    Size has a half-life of 1.2 years. They do not combine portfolios and give no learning formula
    in the parts we read.
  - *Chernov, Kelly, Malamud and Schwab*, "The Hidden Sharpe Ratio" (NBER w35988, 2026, abstract and code
    description only; the paper refused access). They estimate the highest Sharpe ratio without building
    the portfolio: 7.4 for U.S. stocks, 5.0 without micro-caps. "Hidden" means hidden by regularization.
    The abstract does not mention premia that change. Read in full before we use the word "hidden" again.
  - Multiplying returns with lagged returns is old (momentum and factor momentum). New, as far as we
    found, is reading the whole curve as a surviving squared Sharpe ratio of all portfolios together.
- **Not checked:** premia that return every January, trading costs, v.

## 12. Planning a test on three other regions (2026-12-14)

- **Question:** The flat curve in entry 11 was found while exploring. Does it hold in Europe, Japan and
  Asia Pacific without Japan? Can 36 years of data tell us?
- **Repeat:** `python3 code/gop/explore_lifespan_design.py` (five minutes) and
  `python3 code/gop/test_premium_lifespan.py --selftest` (about half an hour).
- **Output:** `premium_lifespan_design.txt`, `premium_lifespan_selftest.txt`.
- **First design, dropped:** It compared late minus early values and wanted to reject half-lives of both
  5 and 10 years. With permanent premia as large as in the U.S. it would have said "lasts" in only 32%
  of invented data sets. Section F of `premium_lifespan.txt` had looked better (86 to 100%) because it
  treats the regions as independent and the height of the curve as known.
- **Six broad portfolios instead of 25:** no gain. Less noise, but also a smaller signal (1.2 instead of
  2.1 in the U.S.).
- **Chosen design:** 25 portfolios, late value alone, five years as the decisive half-life.
  Self-test: if premia are permanent it says "lasts" in 78% of invented data sets at U.S. size (S^2 = 2),
  in 16% at half that size. If the half-life is 5 years it says so in 1 to 4%. "Fades" is less safe:
  8 to 13% wrong when premia are permanent. Against ten years the design finds a difference only
  53% of the time, so that is a secondary check.
- **Status:** plan and code frozen before the download, checksums in `premium_lifespan_frozen.sha256`.
  The three files (about 100 KB each) are not downloaded.

## 13. Result of the test on three other regions (2026-12-14)

- **Output:** `premium_lifespan_test.txt`, one run with the frozen plan and code (checksums still match,
  plan committed before the download as `002d6d5`).
- **Verdict by the rule in the plan: not alive. The prediction failed.** At lags of 13-60 months the
  surviving squared Sharpe ratio is 0.52. Luck alone reaches that in 6.3% of histories; the limit was 5%.
- **The shape is not what anyone predicted:** 0.52 at 13-60 months, but 2.11 at 121-240 months. The plan
  had no verdict for a curve that rises, because it assumed that premia can only stay or fade.
- **By region:** Asia Pacific without Japan 1.4 and 3.7 (alone it would say "lasts"), Europe 0.5 and 1.6,
  Japan -0.4 and 1.1 (both "not alive"). Without the smallest fifth of stocks -0.3 and 0.4: nothing found.
- **How to read it:** With permanent premia as large as in the U.S., the test says "not alive" only 4% of
  the time. With premia half as large, 46%. So premia of U.S. size are unlikely, smaller ones are not.
- **Exploratory, after the result was known** (`explore_lifespan_regions.py`,
  `premium_lifespan_regions_exploratory.txt`). These checks were chosen after seeing the numbers, so their
  p-values are too optimistic:
  - The late value is not luck: none of 1,000 histories without premia reaches 2.11. The same holds for
    lags of 61-120 months (1.72).
  - It is not only a matter of different months. Judged from July 2010 on, the last 1 to 5 years say nothing
    (-0.1), while 5 to 10 years ago says 1.9.
  - A flat line rarely looks like this. Permanent premia of any size we tried rise this much in
    0.1 to 5% of histories.
  - From 2000 to 2010 the recent past did help (1.5). After that it did not.
- **A guess, not tested:** permanent premia plus swings over several years. If value does badly for some
  years and then recovers, the recent past misleads and the distant past does not.
- **Lesson for the next plan:** include a verdict for "none of our models fits".
- **Consequence:** the claim "size and value premia do not fade" rests on U.S. data alone and was found by
  exploring. It should not go into the paper as a result without this failure next to it.
- **In the paper since the same day:** two paragraphs in Appendix C.7 (the U.S. curve and this failed test), a
  remark there that the half-lives of Table C.1 get no support from the U.S. size and value premia, and
  the last paragraph of C.8. Alti, Johnson and Titman are now cited (April 2025 version, partly read).

## 14. A formula with changing covariances (2026-12-14)

- **Question:** Entry 8 found that two thirds of the surplus come from recent covariances. Does the formula
  hold if covariances change and premia stay constant?
- **Repeat:** `python3 code/gop/changing_covariances.py --us` (about four minutes).
- **Output:** `changing_covariances.txt`. Section A uses invented data, B to E real returns.
- **The formula:** F = sqrt(12) a / sqrt(b + v N/(M E)). a is the squared Sharpe ratio that the window's
  covariances promise, b the risk actually taken for it, v how far today's risk exceeds the window's.
  Constant covariances give back the old formula. It needs no time order of premia and fits nothing
  to the investor's returns, but it uses the real path of risk, which the old one does not.
- **Invented data:** within 0.05 of the simulated Sharpe ratios. The old formula misses by up to 0.40.
- **Known returns, EXPLORATORY** (Sharpe ratios for windows of 5, 10, 20, 40 years):

| | 5 | 10 | 20 | 40 | average gap |
|---|---|---|---|---|---|
| 25 size/value, realized | 0.68 | 0.91 | 0.90 | 0.95 | |
| new formula | 0.67 | 0.76 | 0.91 | 0.93 | +0.04 |
| old formula | 0.25 | 0.40 | 0.54 | 0.66 | +0.40 |

  - All seven sets lie inside the new formula's bands: 25 size/value with and without the smallest fifth,
    49 industries, 100 size/value, Europe, Japan, Asia Pacific. The bands are wide (about +-0.3).
  - Shuffled months: realized 0.28 to 0.63, new formula 0.29 to 0.63.
  - **The test could have failed:** premia that drift with a half-life of 5 years would be rejected in 74 to
    100% of histories, premia that rise and fall with risk in 47%.
- **What drives it:** correlations and relative risks, not the overall level of volatility. Adjusting only
  the level moves the 25 portfolios from 0.42-0.80 to 0.48-0.80. Letting everything change gives 0.68-0.95.
- **What it does not do:** it does not forecast better. With premia from the other half of the months the
  miss is 0.22 against 0.23 for the old formula (U.S.), and 0.40 against 0.46 (three regions). The noise in the
  premia dominates both.
- **Literature** (two searches): closed forms for learning investors assume constant covariances as far as we
  found (Kan and Zhou and successors). That changing covariances have value is known as volatility timing
  (Fleming, Kirby and Ostdiek 2001, abstract only).
- **Next:** a frozen test on three U.S. sets this project has never used: size and momentum, size and
  short-term reversal, size and long-term reversal. Plan `prereg_changing_covariances.md`, self-test
  `changing_covariances_selftest.txt` (2.5 minutes), checksums `changing_covariances_frozen.sha256`. If the formula
  is true, the plan says "supported" in 91 to 96% of histories for S^2 of 1 or more. Files not downloaded.

## 15. Result of the test of the formula with changing covariances (2026-12-14)

- **Output:** `changing_covariances_test.txt`, one run with the frozen plan and code (checksums still match,
  plan committed before the download as `dd49a1c`).
- **Verdict by the rule in the plan: failed.** The average gap of the new formula is fine (-0.15, band -0.30 to
  +0.30). But long windows do worse than it says: 40 years against 5 years is off by -0.24, the band is
  -0.19 to +0.19 (p = 0.005).
- **The old formula is clearly rejected on new data too:** gap +0.37, band -0.13 to +0.17 (p = 0.001).

| Sharpe ratio, windows of 5, 10, 20, 40 years | Realized | New formula | Old formula |
|---|---|---|---|
| size and momentum | 1.07 1.25 1.22 1.14 | 0.88 1.15 1.28 1.24 | 0.35 0.53 0.70 0.84 |
| size and short-term reversal | 0.99 1.19 1.13 0.89 | 1.19 1.39 1.45 1.52 | 0.49 0.73 0.93 1.08 |
| size and long-term reversal | 0.38 0.53 0.49 0.61 | 0.52 0.61 0.68 0.73 | 0.11 0.17 0.25 0.32 |

- **On its own (not decisive):** short-term reversal fails on both counts. Momentum and long-term reversal
  would be called "supported".
- **Dropped portfolios:** one of 25 for momentum and four of 25 for long-term reversal had a missing month.
  So the check without the smallest fifth was not run, as coded in the plan.
- **Exploratory, after the result was known** (`explore_changing_covariances_failure.py`,
  `changing_covariances_failure_exploratory.txt`, half a minute). The plan had named weaker premia in recent
  decades as a possible reason to fail.
  - The squared Sharpe ratio of short-term reversal falls from 6.3 (1961-1990) to 0.7 (1991-2026), that of
    momentum from 4.9 to 1.4. Changing risk alone would give falls to 2.6 and 2.2. Such large falls appear
    in 1.2% and 1.3% of histories with constant premia. Size/value shows no fall.
  - If each era has its own premia, the new formula would miss the average by -0.14 (observed -0.15)
    and the length by -0.14 (observed -0.24, s.d. 0.09). So a break after 1990 explains the average gap
    and roughly half of the length gap.
- **Lesson about entry 11:** the curve by lag does not show this break. For short-term reversal it is flat from
  year 2 to year 40 although the premium collapsed, because it averages over all months. "The curve is flat"
  does not mean "the premium is still there". The flat line for size/value must be read with the same care,
  although its squared Sharpe ratio did not fall after 1990.
- **What stands after three frozen tests:** constant risk is wrong (rejected twice). Changing risk explains the
  level of what learners earn, on known and on new data. Constant premia are wrong for portfolios
  sorted by recent returns.
- **In the paper since the same day:** Appendix C.7 has the new formula, Table C.4 with this test, and the
  warning about flat lines. C.8 now says that a formula with changing risk *and* premia is missing. Open
  question 7 in the main text has one sentence on it.

## 16. Is hidden growth already in "The Hidden Sharpe Ratio"? (2026-12-14)

- **Question:** Does the paper of Chernov, Kelly, Malamud and Schwab (NBER w35988, version of October 28, 2026)
  already contain our argument about hidden growth?
- **Read:** main text in full (pages 1-43) and the simulation design (pages 187-191). The proofs in the
  appendices were searched for key terms, not checked. The file is in `literature/superintelligence/`, not in
  `literature/gop/`. Also "Limits To (Machine) Learning" by Chen, Kelly and Malamud (arXiv 2512.12735v1, which
  Appendix B already cites): Section 4.2 and the conclusion read directly, the rest only in part.
- **Answer: no, but one of our conclusions is partly theirs.**

| Claim | Theirs | Ours |
|---|---|---|
| What "hidden" means | hidden from regularized estimators, in low-variance directions, with finite data | hidden from everyone who sees only prices, even with infinite data |
| Premia | constant within a window | drifting |
| Competition, equilibrium, value of information | not treated | Props. C.5 to C.9 |
| Unit | Sharpe ratio | log growth |
| Data give a floor, a ceiling needs an assumption | yes (pp. 8, 22), and they credit the idea to MacKinlay (1995) | yes (Prop. C.3, C.8) |
| Learners fall short even with more data | yes, at a fixed ratio of portfolios to months (Prop. 4) | yes, at fixed S^2 T/N (Appendix B) |

- **What their method can see:** only premia that leave a trace in returns. In the limit of full competition
  (Prop. C.5, part 3) returns have the same law with and without hidden growth, so their estimate, like any
  other, would be the same in both cases. Their 7.4 is therefore neither evidence for our hidden growth nor
  against it. It is also before trading costs; without micro-caps it is 5.0.
- **A weak spot in our own text:** C.2 and C.8 say that a ceiling is an assumption about breadth. That is
  incomplete. The proposition takes covariances as known and premia as constant. Under these conditions, and
  with the number of sources given, a ceiling is quite tight (`check_ceiling.py`, no data, `ceiling_check.txt`):
  5,000 sources, 63 years and a true Sharpe ratio of 7.4 give a median 95% ceiling of 7.7. For a true value of 0
  with 3,000 sources it is 1.5. So there are three separate reasons why data give no ceiling: unknown breadth
  (ours), unknown covariances when portfolios outnumber months (theirs), and premia that competition has
  removed from prices (ours). The text should name all three.
- **Excess volatility from learning:** Chen, Kelly and Malamud (Prop. 7) show that prices move more than
  dividends justify when agents learn a constant coefficient from many signals. Our Prop. C.7 has volatility
  rising with learning about a drifting one. Cite them there; we claim no novelty for it.
- **A thought, not a result:** their rolling 20-year estimates (7 to 11) lie above the full-sample one (7.4).
  Drifting premia would do that: with a half-life of 10 years, the 20-year mean keeps 66% of S^2 and the 63-year
  mean 35%. But premia that fell over time, or the different ratio of portfolios to months, would do it too.
- **Do not use:** our old formula gives 3.1 to 3.7 for S = 7.4, 5,000 sources and windows of 20 to 30 years, close
  to the 3.7 they quote from Didisheim et al. We did not check that paper's window, and the old formula has
  failed twice on real data.
- **In the paper since the same day:** "Status of the results" says how their "hidden" differs from ours. C.2 names
  the three reasons, cites Chernov et al. and MacKinlay, and gives the simulated ceilings. Prop. C.3 no longer
  says that there is no bound from above, but that such a bound depends on the number of sources; C.4 and C.8
  follow. C.5 cites Chen et al. for volatility from learning.

## 17. Six papers read against Appendix C (2026-12-14)

- **Question:** Which of our claims in Appendix C are already in the literature?
- **Files:** all in `literature/superintelligence/` (saved there by the user). Names: `0503013v2` Ankirchner et al.,
  `rfs%2F5.3.387` Back, `2298057` Wang, `2605.09136v1` Breugem, `4388526` Didisheim et al. (version of
  November 16, 2026), `Martin_market_efficiency...` Martin and Nagel.
- **Read:** Ankirchner et al.: Sections 0-2, 5, 6 (not the convergence proofs in 3-4). Back: pages 387-390, 394-396, 402
  (a scan). Wang: pages 249-270. Breugem: pages 1-10 and 19-29. Martin and Nagel: Sections 1-3.3 and 8.
  Didisheim et al.: introduction, Section 3.7.3, Appendix A.6.4.

| Our claim | Already there? |
|---|---|
| h over time equals the mutual information I(theta; X) (Prop. C.6, part 3) | **Yes**, for one asset: Ankirchner, Dereich and Imkeller (2006), Theorem 5.13 |
| h does not depend on the price process (Prop. C.6) | **The core is there:** Theorem 5.11 and Remark 5.10. The extra log utility depends only on the two information sets |
| Public trading leaves the public information set as it is, so h is the same in every such equilibrium | Not found. This is the economic step, and it is ours |
| "An efficient market and an empty one print the same tape" (C.4) | **For order flow, yes:** Back (1992), p. 390 and Theorem 3. Insider and noise orders together look to market makers like noise alone |
| Unbeatable is not optimal | **Close:** Martin and Nagel (2022), Props. 4 and 6. Nobody can predict returns in real time, although the truth would predict them. No growth, no size, constant coefficients |
| Learning makes prices react more than one for one to cash-flow news (Prop. C.7) | **Yes:** Wang (1993), pp. 264-265. Recomputed: uninformed 7.45, informed 6.76 for his parameters without supply shocks |
| h = sqrt(N kappa g) (Prop. C.4) | Not found |
| Nobody buys information if the first unit costs more than about g (Prop. C.9) | Not found. Breugem (2026) has a positive value of a first signal, but no such threshold |

- **A condition that our text does not state.** Martin and Nagel find that a test with hindsight exposes the premia almost
  surely. Prop. C.5 says that no test can. Both are right: their investors update once per long period
  (they suggest a decade), ours all the time. `check_discrete_updating.py`, output `discrete_updating.txt`:
  - 500 sources, S^2 = 10, 50 years: hindsight finds the premia in 100% of histories if investors update every
    10 years, 42% if every year, 21% if every quarter. Without premia 4%.
  - Fourth row of Table C.1, 100 years, best possible test: 31% if every ten years, 13% every year, 7% every
    month, 5% every day. A test with 80% power would need about 460, 2,400, 27,000 and 560,000 years.
    Full simulation with 1,000 histories: 33% and 14% for the first two, 5.1% without premia.
  - **Correction, same day:** the first version of the script gave 51% for ten years. It used the shift
    P sqrt(N T d/2), which ignores that premia drift back between updates. The other three figures did not change.
  - For short intervals d the shift of the test is about P sqrt(N T d/2). It grows with T. So "even with infinite
    data" holds only for continuous updating. The test assumes that the noise variance is known exactly,
    which favours it. Back (p. 390) makes the same remark about Kyle's model in discrete time.
- **For the open equilibrium question:** Breugem shows, for a one-period bet with two outcomes, that prices reveal private
  signals only in part if investors have log or other CRRA utility, even without noise traders. Marked by the
  author as preliminary. Whether it holds in our market with normal returns is open: there, log investors
  hold positions linear in their beliefs, which may bring full revelation back.
- **Long windows, second source:** Didisheim et al., Figure IA.15 (read off by eye): out-of-sample Sharpe ratios of
  1.7, 2.6, 2.9 and 3.35 for windows of 1, 5, 10 and 30 years. Their calibration with constant premia gives
  1.6, 2.6, 3.0 and 3.7. Long windows do worse than constant premia say, the direction of our entry 15. Weak
  evidence: the same U.S. stocks, and their line takes the best penalty while the data points have a fixed one.
- **Correction to entry 16:** their window is 30 years, but with up to 360,000 factors, not 5,000. The match between our old
  formula and their Sharpe ratio is a coincidence of the number we put in.
- **Changed in the paper, same day:** the prior results are named in "Status of the results", at Props. C.5 to C.8 and at
  Prop. B.1. We now claim two new results (C.4, C.9) and one new step (public trading leaves the public
  information set as it is), no longer three new results. C.2 and C.4 state the condition on updating, with the
  figures above.

## 18. What the return law identifies at finite capital (2026-12-14)

**Question.** Could a researcher who sees normalized returns recover the advantage of knowing the drift,
given the number of sources and their common reversion speed? Investors know the parameters and start
with the stationary public estimate. The researcher sees neither the estimate nor the parameters governing
premium size and price pressure.

**Result.** In Theorem C.5, the law identifies p = P/(1+c) by adjacent-increment covariance. Holding p
fixed and varying c over finite nonnegative values gives exactly the interval from sqrt(N kappa g) upwards
when g is positive. Finite c and zero g imply zero gap. Taking c to infinity first gives a separate model
with Brownian public returns. At fixed latent variance, changing capital alone leaves the gap fixed.

**Reproduction.** Run from the repository root with the archived CSVs in place.

```sh
python3 -B code/gop/check_gop_unbeatable.py > data/gop/results/appendix_c.txt
python3 -B code/gop/check_discrete_updating.py > data/gop/results/discrete_updating.txt
python3 -B code/gop/review_appendix_c.py > data/gop/results/review_checks.txt
```

- The last script checks covariance at three lags directly from the two-dimensional state and the
  shared return shock at c = 0, 1, 9 and 99. In row four, c = 0 and 1 admit identical return laws with
  annual gaps of 2.03933 and 4.07867 nats. Raising c to 1 without changing the state variance instead
  cuts g from 1% to 0.25%. The proof establishes equality of path laws.
- Corrections to entry 17. The uncrowded relation follows from published growth rates. C.6 requires
  a fixed observation structure and spanning of the estimation error. C.9 is a marginal test for a
  specified signal and charge. The divisible cutoff is 0.99029% per year versus 0.98081% for one
  whole unit. The paper cites the filtering, feedback and information acquisition precedents.
- The updating script uses a weak-signal approximation. Numerical inversion of Gaussian likelihood-ratio
  distributions on grids of 64, 128 and 256 points gives powers of 31.10%, 12.69%, 6.77% and 5.35%
  on the finest grid for the four intervals. The first two commands above changed output labels only.
- **Retrospective checks for Section C.7.** Rebuilding the rolling windows reproduces the excess payoff
  paths. The first 480 months select the same complete columns as full histories on all six U.S. panels.
  The raw five-year rule on 25 size/value portfolios loses at least 100% in 163 months including the
  risk-free return. The original regional signs give 62 exceedances out of 1,000. A fresh seed gives
  1,490 out of 20,000, again above the decision threshold.
- **Secondary check omitted in entry 15.** Drop original columns 1–5 before selecting complete histories.
  This leaves 19, 20 and 18 portfolios. The original secondary simulator with 1,000 draws gives a level
  gap of -0.04 (p = 0.691), a length gap of -0.14 (p = 0.096), and a constant-risk gap of +0.22
  (p = 0.004). This variant meets the plan's support criterion. The primary result still fails on length.
  All three frozen plans and scripts retain their original checksums.

**Open questions.** How could pressure be measured separately from returns? How would informed orders
change the public record if many buyers subscribed? The rolling tests do not address either question.

## 19. Section C.7 shortened, stream counts corrected (2026-12-14)

**Section C.7.** The text is about a third shorter. Both tables, all three verdicts and the failures stay in the
paper. No calculation changed. The design details that left the paper are kept here:

- **Constant-risk formula.** For a fresh return independent of the window, Var(w'r) = E[w' Sigma w] + Var(w' mu).
  Optimized quadratic growth uses only the first term, so the formula omits the second when read as an
  arithmetic Sharpe ratio. The simulated payoffs include both.
- **Design of test 1.** Windows need M >= N + 24. S^2 is the bias-corrected full-sample estimate, cut off at zero,
  which loses exact unbiasedness. Bands come from 2,000 Gaussian histories that re-estimate S. Each of the six
  comparisons uses 5%/6. Complete histories are selected with all months; the first 480 months select the
  same columns on all six U.S. panels (entry 18).
- **Losses of at least 100%.** With the T-bill return added, the 25 size/value portfolios lose at least everything in
  163, 68, 32 and 8 of 724 months for windows of 5, 10, 20 and 40 years. Other panels are in
  `review_checks.txt`.
- **Order of months.** The true order gives a higher average for the 25 portfolios than all 500 shuffles. The
  surplus persists with a year between estimation and investment, which does not exclude every stale-price effect.
- **Persistence estimator.** The inverse covariance uses the preceding 120 months, omits the lagged month when it
  lies inside the window and is multiplied by n_w - N - 2 for the n_w months left. Long lags can cover other
  calendar periods than short ones. The statistic can be negative.
- **Regional test.** The reference distribution flips one random sign per month across all regions. An exact
  randomization test would need invariance to these flips, which is stronger than zero conditional means. At
  lags 121-240 the five-year model gave an upper-tail p of 0.001 and the permanent model a lower-tail p of 1.000.
- **Changing-risk formula.** Even for independent Gaussian months, Cov(mean, r_j - mean) = (Sigma_j - average Sigma)/M.
  So the estimated mean and covariance need not be independent, and the scatter is in general not Wishart.
  mu mu' is proxied by the full-sample mean product minus Sigma/n, Sigma_t by the product of demeaned returns,
  and b is floored at zero. The formula omits variation in conditional mean payoffs.
- **Design of test 3.** Each of 2,000 histories adds fitted constant means to centered shocks with one random sign per
  month for all three panels. For the constant-risk formula the months are shuffled as well. The
  changing-risk bands use 2.5% each, the constant-risk comparison 5%.
- **Eras.** Simulated histories with separate means for 1931-1960, 1961-1990 and 1991-2026 give average gaps of -0.14
  for both level and length (entry 15). This shows one possible pattern, not the cause.

**Overview table of the survey (Table 1).** Stream 1 said 7 core studies and listed 8, all of them in Appendix A. With 8
the counts would add up to 83. No list of the original assignment exists. We assigned all 82 studies by
topic and by the section that discusses them. This confirms every other count except stream 6, which has 17
studies, not 18. The studies that are counted but not named in the table are listed in a comment above it
in `main.tex`. Three named anchors are not among the 82 (Karatzas and Kardaras 2021, Ruf 2013, Fergusson
and Platen 2023); the caption now says so.
