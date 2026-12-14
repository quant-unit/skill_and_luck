# Review brief: "Unbeatable Is Not Optimal" (Appendix C of the GOP paper)

Written on 2026-12-14 by the model that did the work (Claude Opus 5.5), for another model that is asked to assess
it. Treat every statement below as a claim by the author, not as a fact. GOP = growth-optimal portfolio. Labels such as
C.4 mean propositions; sections are called "Section C.4". The proofs are only in the appendix, so a full review needs
the PDF or the repository.

## 1. Your task

Please judge, in this order:

1. **Correctness.** Are Propositions C.1 to C.9 right as stated? Try to break C.5, C.6 and C.9 first.
2. **Substance.** Is the main message more than a restatement of "weak-form efficiency is not strong-form efficiency"?
3. **Novelty.** Are the two results and the one step we claim as new (section 4) already known? Name the paper and theorem.
4. **Evidence.** Were the three tests designed and reported fairly? Do the conclusions go beyond them?
5. **Wording.** Does any sentence in the appendix claim more than is shown?

For each problem, give the place, why it is wrong, a counterexample or source, and how serious it is: fatal, must be
fixed, or minor. Say what you checked yourself and what you did not. "I found no error" is a useful answer only
with a list of what you tried.

## 2. What to look at

| What | Where |
|---|---|
| The appendix | `tex/gop/appendix_unbeatable.tex`; PDF pages 81 to 95 of `tex/gop/main.pdf` |
| Research log, 17 entries with failures and corrections | `code/gop/LOG.md` |
| Scripts, plans and outputs | `code/gop/`, `data/gop/results/`; overview in `README.md` |
| Data sources and checksums | `data/gop/README.md` (raw files are not in git) |

**Scope.** Appendix C (first version in commit `30fdf50`), and commits `bc29e03` to `6ebf3be`. The theory of Appendix B
(`appendix_identification.tex`) existed before. I corrected its empirical section and added citations and caveats. Its
closed forms were checked numerically. Treat its proofs as unreviewed.

## 3. The argument

**Model.** N independent sources of risk with returns dY = theta dt + dW. Each premium theta_i is an Ornstein-Uhlenbeck
process with reversion rate kappa and variance S^2/N. Volatilities are known and constant. Trading is
continuous and free. Investors have log utility. The GOP of someone who knows theta grows at S^2/2 above the
portfolio that holds all commonly known premia.

| Result | Statement |
|---|---|
| C.1, C.2 | The growth that a portfolio gives up equals the relative entropy between truth and the belief it implies. This caps the power of any test against it |
| C.3 | Data give a lower bound on the GOP's growth. An upper bound needs the number of sources |
| **C.4** | With g the best growth from past prices and h the rest: **h = sqrt(N kappa g)** |
| C.5 | Linear price pressure from learning investors lowers g and leaves h unchanged. In the limit of unlimited learning capital, g is zero and returns have the law of a market without premia |
| **C.6** | If all supply and demand depend on the public record alone and returns load on all its components, h_t = E\|theta_t - m_t\|^2 / 2 is the same in every equilibrium (m = posterior mean) |
| C.7 | An explicit equilibrium with price levels. Learning raises volatility, h stays the same |
| C.8 | Informed traders with positions of rho times the noise cut the variance of the hidden premium by 1 + rho^2 |
| **C.9** | Signals with k times the precision of returns cost gamma k a year. Nobody buys any if gamma >= g0 / sqrt(1 + 2 S^2/(N kappa)), where g0 is g without price pressure, so all of h can stay hidden |

**Main example.** N = 3,000, half-life five years, g = 1% a year. Then h = 204% a year, S = 2.02, and 0.5% of the GOP's extra
growth can be attained from prices.

This check needs no repository. It prints h twice, the slope in C.9 twice, and simulated values of g and h:

```python
import numpy as np
N, kappa, g = 3000, np.log(2) / 5, 0.01
h = np.sqrt(N * kappa * g)                      # C.4
v = 2 * (g + h) / N                             # variance of each premium
P = kappa * (np.sqrt(1 + 2 * v / kappa) - 1)    # steady state of the filter: 2 kappa (v - P) = P^2
print("h", h, "=", N * P / 2)
hk = lambda k: N * v / (1 + np.sqrt(1 + 2 * (1 + k) * v / kappa))
print("slope", (hk(0) - hk(1e-4)) / 1e-4, "=", g / np.sqrt(1 + 2 * v / kappa))
rng, dt = np.random.default_rng(1), 0.05
th, m, gs, hs = rng.normal(0, np.sqrt(v), N), np.zeros(N), [], []
for t in range(40000):
    dX = th * dt + np.sqrt(dt) * rng.standard_normal(N)
    if t > 2000: gs.append(0.5 * np.sum(m**2)); hs.append(0.5 * np.sum((th - m)**2))
    m += -kappa * m * dt + P * (dX - m * dt)
    th += -kappa * th * dt + np.sqrt(2 * kappa * v * dt) * rng.standard_normal(N)
print("simulated g", np.mean(gs), "h", np.mean(hs))
```

## 4. What we claim as new, and what we do not

| Claim | Status |
|---|---|
| The formula h = sqrt(N kappa g) (C.4) | Claimed as new, provisional |
| The condition under which nobody buys information (C.9) | Claimed as new, provisional |
| Trading on public information leaves that information unchanged, so h is the same in every such equilibrium (C.5, C.6) | Claimed as a new economic step, provisional |
| The mathematical core of C.6 | Not ours: Ankirchner, Dereich and Imkeller (2006), Theorems 5.11 and 5.13, for one asset |
| "Same tape" (C.5) | Precedent for order flow: Back (1992), Theorem 3 |
| Unpredictable returns although the truth would predict them | Close: Martin and Nagel (2022) |
| Volatility from learning (C.7) | Not ours: Wang (1993); Chen, Kelly and Malamud (2025) |
| A floor but no ceiling (C.3) | Same point in Chernov, Kelly, Malamud and Schwab (2026), who credit MacKinlay (1995) |

The search was limited. We read these papers only in part and checked few of their proofs (log, entries 16 and 17).

## 5. The three tests: all failed by their own rules

Each plan and its code were fixed before the test was run (how far this can be proved: section 6, point 7). Returns are monthly, before trading costs.

| Test | Prediction | Result |
|---|---|---|
| 1. Cost of learning, U.S. from 1926 | Sharpe ratios of rolling-window investors follow a formula with constant premia and covariances | **Rejected.** 25 size/value portfolios: 0.86 realized, 0.46 predicted. Two other sets inside their bands |
| 2. Life of premia: Europe, Japan, Asia Pacific without Japan | Size and value premia last, as an exploratory U.S. curve suggested | **Failed.** 0.52 at lags of 13 to 60 months (p = 0.063, limit 0.05), yet 2.11 at 121 to 240 months. Unexplained |
| 3. Formula with changing covariances, three new U.S. sets | Realized Sharpe ratios follow the new formula | **Failed** by the rule of the plan, in one of two parts. Average gap -0.15 (band +-0.30). Gain from long windows off by -0.24 (band +-0.19, p = 0.005) |

**None of them tests the main claim** that hidden growth survives competition. Predictions 2 to 4 of Section C.6 are untested.

## 6. Where I would attack

Ordered by how much I think is at stake.

1. **The price of information in C.9 is in units of growth,** so it is proportional to wealth. Real data cost a fixed sum. In the
   main example the limit is 0.99% of wealth a year: 0.99 million for an investor with 100 million, 99 million for one with 10
   billion. Large investors could therefore pass it, but they also move prices, which C.9 excludes. The
   appendix does not discuss this.
2. **C.6 may assume its conclusion.** That all supply and demand depend on the public record does most of the work.
   Is anything left beyond "public trades reveal nothing new"?
3. **C.4 is two lines of algebra** from the steady state of a standard filter. It may exist elsewhere in other notation.
4. **The magnitudes are illustrations.** They need 3,000 equal and independent sources, constant volatilities and a GOP with
   202% volatility. With unequal sources the formula is only an upper bound. The U.S. size and value premia that we can see do not
   support a half-life of five years.
5. **"Same tape" holds exactly only with continuous updating.** With yearly updating, the best test finds the premia in 13% of
   100-year histories, with monthly updating in 7% (chance: 5%). We added this condition only today.
6. **Equilibria are partial.** Investors are myopic, capital is fixed and parameters are known. There is no joint equilibrium in
   which investors buy imperfect signals and reveal them by trading.
7. **Order of plan and data.** For tests 2 and 3, the plan was committed before the files were downloaded (`002d6d5`, `dd49a1c`).
   **For test 1, plan, code and result entered git in one commit** (`bc29e03`). Its order rests on the log, a checksum file and
   local file times only. No commit is signed, and all were pushed to GitHub together on 2026-12-14, after the last test.
   So no outside party can confirm the order for any of the three.
8. **Design of test 1.** S is estimated from the full sample, which includes the judged months. Portfolios with missing months
   are dropped (100 become 70, 49 become 40), which uses knowledge of the future. The bands assume normal, independent returns.
9. **Repeated use of related U.S. data.** The new formula of test 3 was derived after seeing why test 1 failed. It uses
   the actual path of covariances, so it explains and does not forecast.
10. **Related work not compared**, named from memory and not checked: Radner and Stiglitz (1984) on the low value of a first bit of
    information; Cabrales, Gossner and Serrano (2013) on entropy and the value of information for investors; Admati and
    Pfleiderer (1986) on selling information; steady-state results on learning about mean-reverting premia.

## 7. Errors already found and corrected

They show where mistakes tend to arise. The log has the details.

- We first expected competition to shrink hidden growth. It does not change it (entry 3).
- "No ceiling" was too strong. With known covariances, constant premia and a given N, a ceiling can be tight (entry 16).
- We claimed three new results. The core of one was known since 2006 (entry 17).
- "No test, even with infinite data" lacked the updating condition. A first shortcut also gave 51% instead of 31% for updating every
  ten years (entry 17).
- An estimator was twelve times too large. Simulated data exposed it before any U.S. return was used (entry 11).
- Table B.2 had rows without saved code. After rebuilding, one row changed from "never refuted" to "refuted in 2014" before
  costs, and it is not robust. Its first version is still unexplained (entry 7).

## 8. How to repeat the numbers

Python 3.11 and NumPy 2.4.0, from the top folder. Seeds are fixed. "Rerun" compares today's output with the saved one.

| Script in `code/gop/` | Covers | Data needed | Time | Saved output in `data/gop/results/` | Rerun |
|---|---|---|---|---|---|
| `check_gop_unbeatable.py` | Formulas and tables of Sections C.1 to C.6 | no | 1 min | `appendix_c.txt` | identical |
| `check_ceiling.py` | Ceilings in Section C.2 | no | 1 s | `ceiling_check.txt` | identical |
| `check_discrete_updating.py` | Updating intervals in Section C.4 | no | 45 s | `discrete_updating.txt` | identical |
| `check_gop_identification.py` | Appendix B | yes | 5 s | `appendix_b.txt` | identical |
| `test_learning_cost.py` | Test 1 | yes | 16 min | `learning_cost.txt` | identical |
| `test_premium_lifespan.py` | Test 2 | yes | 6 min | `premium_lifespan_test.txt` | identical |
| `test_changing_covariances.py` | Test 3 | yes | 3 min | `changing_covariances_test.txt` | identical |

The reruns used the same computer and the same downloaded files. They show that the numbers can be repeated, not that
they are right. The exploratory scripts (`explore_*.py`) were not rerun today.

The checksums in `data/gop/results/*_frozen.sha256` show that the plans and test code did not change after they were frozen:
`shasum -a 256 -c data/gop/results/<name>_frozen.sha256`.
