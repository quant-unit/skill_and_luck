# Research log: superintelligence paper

One entry per experiment or analysis: the question, how to repeat it, the result, where the
paper uses it, and what went wrong. Add new entries at the end. Do not rewrite old ones; add a
dated correction instead. Outputs are in `data/superintelligence/results/`.

All runs: Python 3.11, NumPy, macOS. Random seeds are fixed in the scripts.

## What is still open (as of 2026-12-22)

1. **Pre-submission full-PDF source checks (secondary / classic citations):**
   - Classic papers (`Campbell1991`, `CampbellShiller1988`, `Shiller1981`, `Ross1976`,
     `ChamberlainRothschild1983`, `Kyle1985`, `HoldenSubrahmanyam1992`, `Hayek1945`,
     `Hayashi1982`, `Shiller1993`, `BasakCuoco1998`, `KimOmberg1996`, `Nagao1973`) are cited
     for standard textbook results; `Hirshleifer1971` was read on pp. 563–571 of a scan.
   - The complexity/reflexivity secondary citations added in entry 7 (`Hsieh1991`,
     `FilimonovSornette2012`, `HardimanBercotBouchaud2013`, `HeemeijerEtAl2009`,
     `DanielssonValenzuelaZer2018`, `KhandaniLo2011`, `DanielssonShinZigrand2004`,
     `ThurnerFarmerGeanakoplos2012`, `GenslerBailey2020`, `DanielssonMacraeUthemann2022`)
     were verified via Crossref and published abstracts/summaries (entry 9), not full local
     PDFs; check against full PDFs before external journal submission.
   - All newly added 2025–2026 core papers and `Back1992`/`Breugem2026` have been verified
     against local PDFs (entries 3, 6, 18–29, 33).
2. **Scope caveats documented in the monograph:**
   - The `GabaixKoijen2021` mapping in Section 5.4 (`C = D => 1/M`) is our own derivation
     against their December 2023 Proposition 7.
   - Proposition 3.6's foresight valuation effect (Figure 3b) holds the safe rate and risk
     tolerance fixed; see Section 7 Open Problem 3.
   - Appendix C's endogenous-rate closure omits `Maresca2026`'s perpetual-youth human-wealth
     evaporation channel (left as a future extension; Section C.2).
   - Substantive research frontiers are collected in Section 7 (*Six Open Problems*).
3. **Superseded pre-rewrite entries (entries 0–8):** kept below as an immutable audit trail;
   old `appendix_stock.tex` / `appendix_market.tex` / `appendix_feedback.tex` were merged into
   the unified monograph in entry 9 (2026-12-18).

## 0. Body of the paper (before this log)

- **Repeat:** `python3 code/superintelligence/check_superintelligence.py`.
- **Output:** `table_1.txt`. Table 1, the assignment losses and 500 generated markets.

## 1. Appendix A, the superintelligent capital market (2026-12-16)

- **Question:** What changes when the market, not one portfolio, is run by superintelligent
  systems? Which assumptions of the body would such a market relax?
- **Repeat:** `python3 code/superintelligence/check_market_future.py` (about 7 seconds).
- **Output:** `appendix_a.txt`.
- **Results:**
  - The consensus forecast equals Sigma(m - hbar)/taubar in every equilibrium (500 markets).
  - Decision loss = hedge term + (taubar/2) x mean squared individual error (500 markets).
    With K independent models (common error 0.5 pp, model-specific 1 pp per stock), the
    consensus squared error falls by 72% at K = 10; individual errors do not change.
  - Posterior floor tr(Sigma^-1 V_T) confirmed by simulation (200,000 draws). Case C's error is
    one standard error of a 225-year mean; diffuse prior reaches kappa^2 = 1/225 after 450 years.
  - Selection clock: log-odds drift kappa^2/2, vol kappa, confirmed by simulating the clearing
    market (20,000 paths, 600 years, quarterly steps). Table A.2 from closed forms.
  - AI capital example: premia 1.95% / 2.55%, GOP (0.35, 0.65).
  - New zero-net-supply contract: premium 0, 18 bp gain each, tracking error 6% -> 8.49%.
  - Gordon illustration: P/D 25 -> 33.3, later buyer loses 25% of the price.
  - Hidden risk tolerance: premium 3.00% pooled vs 2.25% disclosed (500 refinements).
  - Growth vs hedger 18 bp a year; 4% payout gap doubles the odds every 17.3 years.
- **Used in:** `tex/superintelligence/appendix_market.tex`, all numbers.
- **Wrong turn:** the first version of the gain check for the new contract had an algebra slip
  in the test itself (missing tau mu^2 / (2 v^2)); fixed before the output was saved.
- **Correction (2026-12-16):** this appendix became Appendix B when the stock-pricing appendix
  was put first. Labels, script output tags and the output file were renamed: the output is
  now `appendix_b.txt`, and Sections, Propositions and Tables A.x above read B.x.

## 2. Appendix A, superintelligent stock pricing (2026-12-16)

- **Question:** How would a market run by superintelligent systems price a single long-lived
  stock? What moves its price, which mispricings survive, how risky is it for later buyers and
  how does its price respond to demand?
- **Repeat:** `python3 code/superintelligence/check_stock_pricing.py` (a few seconds).
- **Output:** `appendix_a.txt`.
- **Results (tags in the output name the propositions):**
  - A.1: in a six-stock Campbell-Shiller economy with persistent human states (risk aversion,
    one hedge portfolio) and a persistent shared growth error, the return surprise equals
    cash-flow news minus discount-rate news to 1e-9 over 4,000 years. Discount-rate news
    computed by brute force from model forecasts equals revisions of clearing premia and has
    rank 2; cash-flow news has rank 6. The true conditional mean surprise equals -ebar in three
    states (Monte Carlo, 400,000 draws each).
  - A.2: kappa^2 = residual term + factor term holds in 500 random factor models. Table A.1:
    a 1 pp error is detected after 3,600 years in one stock (30% residual vol), 900 years in the
    market premium, 7.2 years when spread over 500 independent stocks. Hidden for 50 years
    with N = 500: 0.38 pp per stock vs 4.24 pp for the market, ratio 11.2.
  - A.3: CAPM alpha = -cov(R_k, residual hedge return)/taubar - (ebar_k - beta_k ebar_M) in
    500 markets; AI capital of Section B.4 has alpha -30 bp, the rest +30 bp.
  - A.4: with h years of foresight, E[R] = R and the conditional variance formula hold in random
    states (2,000,000 draws each, h = 0, 1, 5, 10); on the expected path variance falls by
    rho^(2h). Table A.2: volatility factors; at fixed r = 2% and tau = 0.75, the market premium
    falls from 3.00% to 2.16% and P/D rises from 25 to 31.6 with h = 5.
  - A.5: revelation before trading costs each side of the B.4 wage contract 18 bp a year.
  - A.6: market multiplier 0.75 without inelastic demand; a multiplier of 5 needs beta_H = 0.85.
    Stock with 0.03% weight: M_k/M = 0.0015, a 10% flow moves its price 0.075% when M = 5.
    In an exact 40-stock Gordon market with endogenous weights, the market multiplier matches
    the formula and the stock multiplier is 5% below first order.
  - A.7: a 1 pp growth error raises P/D 25 -> 33.3, 50 -> 100, 80 -> 400; no finite price at
    P/D >= 100; kappa = 1/15 for every P/D at 15% volatility.
- **Used in:** `tex/superintelligence/appendix_stock.tex`, all numbers.
- **Wrong turns:** (1) a test of the selection time compared against a rounded constant;
  replaced by the exact 450 log 2. (2) The elasticity check first set risk tolerance from the
  factor variance alone, ignoring the residual variance in the equal-weighted market; the
  premium came out 3.3% instead of 3%. Fixed before any output was saved.

## 3. Literature check of Appendices A and B (2026-12-16)

- **Question:** Do the 11 papers downloaded to `literature/superintelligence/` confirm the
  claims of Appendices A and B? Does the selection clock (Proposition B.3) explain the gap
  between Yan (2008) and Fedyk, Heyerdahl-Larsen and Walden (2013)?
- **Read in the original (text extracted from the PDFs):** Fedyk et al. (2013, Sections 2-3),
  Yan (2008, Section 4), Gabaix and Koijen (SSRN version of December 23, 2023: Sections 2-3,
  Propositions 3 and 7, Appendix F.3), Greenwood and Sammon (2025), Vuolteenaho (2002),
  Allen, Morris and Shin (2006), Martin and Nagel (2022), Petajisto (2009),
  Haddad, Huebner and Loualiche (2025), Koijen and Yogo (working paper of 2018; the
  paper cites the JPE version of 2019), Ai (2010),
  Dugast and Foucault (2018), Bai, Philippon and Savov (2016). Bibliographic data and DOIs
  checked on Crossref.
- **Repeat:** both scripts, as in entries 1 and 2. New functions:
  `published_calibrations()` in `check_market_future.py` and the Gabaix-Koijen lines in
  `elasticity()` of `check_stock_pricing.py`.
- **Results:**
  - Every claim of A and B that cites these papers matches the text.
  - B.3: Fedyk et al.'s transfer index equals kappa^2 = d'R^-1 d for their covariance
    k_N sigma^2 (I + 11') and their long-short error (their eqs. for even and odd N, checked
    to 1e-9). With consumption log-odds ell/gamma and gamma = 6, the clock gives 1,706.5,
    568.8, 16.9 and 3.4 years to a 90% share for N = 1, 2, 100, 500 (published 1,706, 569,
    17, 3.4) and E[h_25] = 3.25 with a 3.7% consumption share after 25 years (published).
    Error per tree 0.124 Sharpe units; with 30% instead of 3.2% idiosyncratic volatility
    the N = 100 case takes 1,483 years. Yan: kappa = 0.139, gamma = 3, expected consumption
    share halves after 403 years (Gauss-Hermite, 120 nodes), median path 344 years; Yan
    reports almost 400 for the expected wealth share, which differs from the consumption
    share when gamma is not 1; the match is approximate.
  - A.6: Gabaix-Koijen Proposition 7 with C = D gives elasticity 1.333 = 1/M0. With their
    C/W_E = 0.8 and pi = 4%: elasticity 20, multiplier 0.05; a multiplier of 5 then needs
    99% inelastic demand (aggregate elasticity = equity-weighted average, their eq. 6).
    Index buying changed from 10% to 7.5% of shares (Greenwood-Sammon: trackers buy 7-8%):
    price effect 0.056% instead of 0.075%.
- **Used in:** `appendix_market.tex` Section B.3; `appendix_stock.tex` Sections A.2
  (Koijen-Yogo), A.4 (Bai-Philippon-Savov), A.5 (Gabaix-Koijen, Petajisto,
  Greenwood-Sammon, Haddad-Huebner-Loualiche) and A.8 (Ai and Veronesi, Dugast-Foucault,
  new question on strategic systems).
- **Wrong turns:** the DOI first noted for Veronesi (2000), 10.1111/0022-1082.00221, belongs to
  Gomes (2000); Crossref gives 10.1111/0022-1082.00227. Fixed before the bib entry was written.

## 4. What return spreads leave out (2026-12-16)

- Can all expected return spreads be right when relative prices are wrong?
  Repeat with `python3 code/superintelligence/check_stock_pricing.py`.
  The output is in `data/superintelligence/results/appendix_a.txt`.
- In Proposition A.7, hold required returns fixed and overstate dividend growth by one
  percentage point on each stock. For equal current dividends and unbiased multiples of
  25 and 50, the price ratio rises from 2 to 3. Repricing directly from the yields
  verifies the relative price formula for all pairs of the three example stocks.
  At constant multiples all spread forecast errors are zero. The value-weighted
  portfolio retains the full 100 bp error. A correction changes the multiples.
- In Section A.3, the expected test statistic reaches two after 7.2 years for 500
  independent residuals in a known direction. This qualifies the interpretation in
  entry 2. Discovery and correction can take longer. The wealth comparison assumes
  an informed entrant. The test bound and factor decomposition pass in 500 markets.
  With the covariance of case C the optimal test uses the market. Its expected statistic
  reaches two after 900 years.
- Section A.2 distinguishes agreement from the assumption of fixed risk and supply.
  In the six-stock example the market and hedge span discount-rate news at equal
  durations. Unequal durations can invalidate that hedge even at rank two.

## 5. Can the better forecaster lose the market? (2026-12-16)

- Repeat with `python3 code/superintelligence/check_market_future.py`. Results are in
  `data/superintelligence/results/appendix_b.txt`. The paper uses these results in
  `tex/superintelligence/appendix_market.tex`. Concentration is now Section B.8,
  and ownership and payouts are Section B.9.
- B.2 distinguishes assigning one manager per account from pooling forecasts within
  an account. With ten models, the consensus squared error falls 72% relative to one.
  At unit risk tolerance, pooling adds 32.5 bp per year to the expected client
  objective before fees. The individual loss comparison in entry 1 held assignment
  to one manager fixed. Clearing and the utility gain were checked in 500 markets.
- In B.3 the persistent error belongs to the biased mandate. Its expected statistic
  reaches two after 900 years in case C. With an informed entrant starting at 1%,
  the changing consensus has an expected statistic of 1.86506 at that date.
  Integrating over dates and normal log odds agrees with the simulation of 20,000
  paths over 900 years at quarterly steps (1.86322). Neither horizon dates discovery.
- In B.7 disclosure raises effective risk tolerance from 0.75 to 1 in both examples.
  The premium falls from 3% to 2.25% with no hedges but rises from 0.75% to 1.125%
  when the cautious client wants the market as a hedge. The script checks category
  optimality and clearing before and after 500 refinements.
- Proposition B.6 and Table B.3 combine the selection clock and constant payouts.
  Across 500 generated markets, the net log-odds drift equals half the squared
  Sharpe error minus the extra payout rate. A gap of 25 bp reverses the 22.2 bp
  advantage. At 4%, median informed wealth odds halve in 18.3 years. The break-even
  error at 15% volatility is 4.24 percentage points, also the threshold in A.3
  for an expected statistic of two over 50 years. These are fixed-mandate results
  with no other flows. The calculation leaves changes in legal ownership open.

## 6. Second literature verification pass and 2026 working-paper upgrades (2026-12-16)

- **Question:** Do the 13 previously abstract-only Appendix A/B sources confirm the paper's
  claims in full text, and what do the full 2026 working papers of Dou et al. (SSRN 5866104,
  December 14, 2026) and Li (November 29, 2026) add?
- **Read in the original (text extracted from local PDFs in `literature/superintelligence/`):**
  McLean and Pontiff (2016, p. 5: 97 predictors, 26% lower out-of-sample, 58% lower
  post-publication), Cochrane (2011, pp. 1047 and 1054: all price-dividend variation
  corresponds to discount-rate variation), Greenwood and Shleifer (2014, p. 714: strong
  negative correlation with model-based expected returns), van Binsbergen, Brandt and Koijen
  (2012, p. 1597: higher expected returns, volatilities and Sharpe ratios on short-term
  dividend strips), Farboodi, Matray, Veldkamp and Venkateswaran (NBER Working Paper 26927,
  April 2020; cited in the 2022 RFS edition: rising informativeness mainly in large growth
  firms), Calvano et al. (2020, p. 3267: Q-learning supracompetitive pricing without
  communication), Veronesi (2000, Proposition 3(a), p. 817: higher uncertainty lowers the
  risk premium when gamma > 1), Bond, Edmans and Goldstein (2012, pp. 339-341: managers and
  capital providers learning from prices), Ball and Mankiw (2007, p. 524: no risk-sharing
  trades with generations not yet born), Lewellen and Shanken (2002, p. 1113: apparent
  predictability that rational investors can neither perceive nor exploit), Jung and Shiller
  (2005, p. 221: Samuelson's micro-efficient / macro-inefficient dictum), Shleifer (1986,
  p. 579 and Table I p. 582: 2.79% announcement abnormal return tied to index-fund buying),
  Athanasoulis and Shiller (2000, pp. 301-304: market designers choosing optimal macro
  contracts), Dou, Goldstein, Li and Yang (December 14, 2026, SSRN 5866104, Propositions 1
  and 3-6, Lemma 3), and Li (November 29, 2026, Proposition 6 and Sections 6-7).
- **Results and updates:**
  - All 13 previously abstract-only claims matched the primary PDFs without correction.
  - `DouEtAl2026` updated from July 2026 NBER SI slides to the December 14, 2026 working
    paper (`main.tex` Section 1.1: Proposition 1 algorithmic herding to informed REE;
    `appendix_market.tex` Section B.2: Propositions 3-5 private-information limits and
    Lemma 3 / Proposition 6 training-sophistication loss; Section B.8: contrast between
    atomistic herding and concentrated strategic restraint).
  - `Li2026` extended to `appendix_stock.tex` Section A.5 (Proposition 6 and Sections 6-7:
    learning from prices cuts uninformed elasticity by 60.6% at the median informative stock;
    technology advance makes aggregate demand less elastic for 46.5% of stocks) and
    `appendix_market.tex` Section B.4 (Section 7 counterfactual: +4.4 pp informativeness in
    the smallest quintile versus +2.3 pp in the largest).
  - Two additional working papers filed in `literature/superintelligence/` (Massa, Zhang
    and Zhou 2024; Qin and Zhu 2025) were reviewed and left uncited to keep scope tight.

## 7. Appendix C, feedback and fragility (2026-12-17)

- **Question:** Does the paper need complexity or chaos? The main text holds risk and supply
  fixed and treats forecast errors as inputs, so it closes the loop from forecasts to expected
  returns but not the loop from prices back to forecasts and risk estimates. What changes when
  that second loop is open?
- **Repeat:** `python3 code/superintelligence/check_feedback.py` (about 2 seconds).
- **Output:** `appendix_c.txt`.
- **Results:**
  - C.1: if every manager uses the same wrong covariance matrix Sigma_hat, holdings keep the
    client component, the consensus is Sigma_hat (m - hbar)/taubar, and the drift and loss
    equal those of a correct-Sigma market with mean error ebar + z, z = (Sigma - Sigma_hat)
    (m - hbar)/taubar. Checked against the Market class and a direct loss calculation in 500
    generated markets. With common forecasts, holdings do not depend on the common model.
  - Case C_Sigma: Sigma_hat = 5/9 Sigma in case B gives z = 1% per stock, 22.2 bp loss,
    true drift = stated forecast = 1.25%, weights 80/20, perceived market volatility 11.18%
    (true 15%). A log-variance test reaches E[z] = 2 after 27 returns (simulated; the
    asymptotic 23.2 ignores the -1/N bias of the log sample variance), against 900 years for
    the mean error of case C.
  - C.2: with loop gain G = phi psi, an echo-blind learning rule gives AR(1) returns
    (variance 1/(1-G^2), long-run response 1/(1-G)); an echo-aware rule gives MA(1) returns
    (variance 1+G^2, autocorrelation at most 1/2, response 1+G); N managers who each correct
    only their own footprint give the closed forms with G_N = G(1-1/N). Simulated over 400,000
    periods and by impulse response. Table C.1: at G = 0.9, volatility ratio 2.29 / 1.83
    (N = 10) / 1.35, long-run response 10 / 5.74 / 1.90.
  - C.3: a share phi revising covariance by (1+x) moves the clearing forecast to
    c(1+x)/(1+x-phi x) (500 markets). With Pi = 25 and a 3% premium, a persistent 10% rise in
    perceived variance lowers the market 7.5% to first order (7.2% exact Gordon); half the
    capital: 3.75% (3.5%). Pi c = 0.75 = M(1 - beta_H) with M = 5, beta_H = 0.85.
- **Used in:** `tex/superintelligence/appendix_feedback.tex`, all numbers; `main.tex`
  Sections 1 (extensions paragraph, fifth literature strand), 3.2 (shared covariance
  paragraph), 7.3 (risk forecasts in the archive, adoption experiment) and 8.
- **Wrong turns:** (1) a first sketch of the risk-model loop with an EWMA estimator and a
  within-period fixed point gave a fold (no clearing price beyond a threshold shock), but its
  calibration depended on treating transitory revisions as permanent; dropped, and the loop
  is stated as a conjecture. (2) A first version of C.2 claimed that an echo-aware model
  causes no amplification; wrong, its own justified revision still moves the price (response
  1 + G). (3) The detection count was first quoted as 23 returns from the asymptotic formula;
  the simulation gives 27.
- **Layout:** the contents page overflowed with Appendix C; line spacing of the contents
  reduced from 12.3 pt to 11.6 pt (font unchanged) to keep it on one page.

## 8. Section C.4 rewritten: the boundary of predictability (2026-12-17)

- **Question:** Chris objected that weak evidence for chaos says little, because individual
  stock returns are barely predictable at almost any horizon. Can a superintelligent system
  pick the better stocks, how well can it forecast one stock over Y years, and what is left to
  predict once everyone has it?
- **Repeat:** `python3 code/superintelligence/check_feedback.py` (new functions
  `perfect_forecasts()` and `sharpe_ceiling()`). Output appended to `appendix_c.txt`.
- **Results:**
  - C.4: with exact expected returns, equal betas and 30% residual volatility, the stock with
    a 2 pp higher expected return earns more with probability 51.9% / 54.2% / 55.9% / 60.2%
    over 1 / 5 / 10 / 30 years (5 pp: 54.7% / 60.4% / 64.5% / 74.1%). With a 3 pp
    cross-sectional sd of expected returns, the correlation of exact expected returns with
    realized returns is 0.10 / 0.22 / 0.30 / 0.48. Simulated with a common shock that cancels
    (400,000 pairs; 200 cross-sections of 2,000 stocks). Table C.2.
  - C.5: with correct forecasts, max Sharpe^2 = market Sharpe^2 + ||u||^2_Sigma / taubar^2,
    u the Sigma-orthogonal part of m - hbar; with a mean error, max Sharpe^2 =
    ||(m - hbar)/taubar - Sigma^-1 ebar||^2_Sigma. 500 markets. B.4 AI capital: 0.150 -> 0.153.
    At market Sharpe 0.2 and taubar 0.75 (Table A.2), a max Sharpe of 2.2 / 5.0 / 7.4 needs
    ||u|| = 1.64 / 3.75 / 5.55, i.e. an orthogonal aggregate hedge with 164% / 375% / 555%
    annual volatility per dollar of wealth.
- **Sources read for this entry (local PDFs, abstracts unless stated):** Chernov, Kelly,
  Malamud and Schwab (October 28, 2026; pp. 32-33: maximal Sharpe ratio 7.4 for all US stocks
  1963-2025, 5.0 above the 20th NYSE percentile, 7.6 micro / 4.9 small / 3.6 large / 2.2 mega,
  broad decline after 2004; abstract: existing benchmarks 1.0-4.0), Chen, Kelly and Malamud
  (December 16, 2025: finite samples make ML understate true predictability), Didisheim, Ke,
  Kelly and Malamud (November 16, 2026: many-factor models dominate out of sample; earlier
  title "Complexity in Factor Pricing Models"). Kelly, Malamud and Zhou (2024) copied from the
  GOP bibliography. DOIs from Crossref (NBER 35988, SSRN 5909844, NBER 33012).
- **Used in:** `appendix_feedback.tex` Section C.4 (replaces "Why not chaos?"), Appendix C
  introduction and open questions 7-8; `main.tex` extensions paragraph and the paradox-of-skill
  paragraph of Section 5.3.
- **Wrong turn:** the first calibration of the required hedge used a market Sharpe ratio of
  0.4 with taubar = 0.75, which the model does not allow (no hedges: Sharpe = 0.15/0.75 = 0.2).
  The paper uses 0.2, consistent with Table A.2.

## 9. Monograph rewrite: six-section arc, four layers, four forces (2026-12-18)

- **Question:** Restructure *On the Superintelligent Portfolio* from a short static body plus
  three bolted-on appendices into a unified, ambitious Tausch Capital Labs monograph organized
  around the arc: Introduction -> Framework & Definitions -> Superintelligent Asset Pricing ->
  The Superintelligent Portfolio -> Reflexivity, Feedback & Fragility -> The Superintelligent
  Capital Market -> Conclusion & Five Open Problems, with Appendices A (proofs and constraints)
  and B (empirical audit protocol).
- **Structural changes in `tex/superintelligence/`:**
  - Updated `\labsPaper{otsip}{2026-12-18}` (preserving `otsip` slug) and subtitle
    *Forecast Convergence, Human Agency, Monoculture, and Reflexivity*.
  - Modularized into `main.tex`, `sec1_intro.tex` through `sec7_conclusion.tex`,
    `app_proofs.tex`, and `app_audit.tex`; removed superseded `appendix_stock.tex`,
    `appendix_market.tex`, and `appendix_feedback.tex` (preserved in git history at `bf1ce7c`).
  - Added formal four-knob Definition 2.1 (superintelligent investment system) and
    Definition 2.2 (three superintelligent portfolios: `w_i*(phi)`, `pi^G`, `m*(phi)`),
    four-layer architecture (Figure 1, separating manager-layer `p_j` from model-layer `phi`),
    and four forces (epistemic compression = alignment + foresight, human agency & governance,
    algorithmic monoculture, and reflexivity).
  - Shifted baseline numerical calibration from `tau = 1` to `tau = 0.5` (`gamma = 2`,
    market premium `4.50%`, `S_M = 0.30`) to eliminate confusion with logarithmic utility
    (retaining `tau = 1` explicitly in the wealth-selection clock).
  - Demoted single-stock hit rates (formerly Prop C.4) to Remark 3.3, merged Section 6
    volatility timing with multi-year foresight (Section 3.4), dropped the contrived
    adviser-swap example and standalone Section 4 walkthrough, moved short-sale limits to
    Appendix A.5, and moved the synthetic-mandate audit protocol to Appendix B.
  - Added 7 vector TikZ/pgfplots figures fed directly from `data/superintelligence/results/fig_*.dat`.
- **New theory & verification (`python3 code/superintelligence/check_monograph.py` -> `data/superintelligence/results/monograph.txt`):**
  - **Theorem 2.3 / Prop A.1 (unified clearing with `Sigma_hat` and hedge-proxy error `eta_i`):**
    500 random markets; max clearing error `2.22e-14`, max loss-decomposition error `1.07e-14`.
    Separates `z_tot = e_bar + z_Sigma + Sigma_hat eta_bar / tau_bar` from
    `z_port = e_bar + (Sigma - Sigma_hat)(m - h_hat_bar) / tau_bar` plus cross term `eta_bar' z_port`.
  - **Proposition 3.4 (primitive characteristic-learning floor & structural breaks):**
    `n=20, p=5, T=40`: exact `0.122215` vs MC `0.122447`; post-break (`p=5`, `sd_break=2 pp`,
    `vol=15%`, `T_pre = inf`): `kappa_rms = 0.286` (5 yr), `0.275` (10 yr), `0.256` (20 yr),
    `0.217` (50 yr).
  - **Section 3.3 / Table 2B (scalar vs. Nagao 1973 matrix covariance detection):**
    Scalar `E[z]=2`: `alpha=7/9` (`13.23%` vs `15%`) needs `135` obs (`126.7` asymp); `alpha=5/9`
    needs `27` obs. Unknown-direction rank-1 Nagao (`alpha=7/9`): `514` (`n=10`), `4,924` (`n=100`),
    `24,524` (`n=500`). Unknown single-pair correlation `r=0.4`: `130` (`n=10`), `1,255` (`n=100`),
    `6,255` (`n=500`); MC verify at `n=10, N=130`: `E[z]=1.993` vs exact `1.998`.
  - **Theorem 3.7 (endogenous-weight multi-asset Gordon equilibrium, Fig. 3):**
    `n`-stock Jacobian verified against 4-stock central finite differences (`9.78e-10`). Two-stock
    calibration (`Pi_1^0=25, Pi_2^0=50, m_2=66.67%, tau=0.5, r=2%, v=0.0325, rho=5/13, Delta=0.04`):
    damping `0.60`, `P_2/P_1 = 2.429` at `e=1 pp` (vs `3.000` fixed-`c`), survives `e=2 pp`
    (`P_2/P_1 = 3.500, m_2=77.78%`), and hits simultaneous value-and-growth blow-up at
    `e_max = 3.00%`, `m_2^crit = 11/12 = 91.67%` (diversification contagion).
  - **Proposition 4.1 (adoption phase transition & Kleinberg-Raghavan pricing paradox, Fig. 4):**
    `S_M=0.30, kappa_H=2.0, ||b||=6%, tau=0.5`: hedge share rises from `0.36%` (`phi=0`) to
    `59.02%` (`phi=0.95`) and `97.30%` (`phi=0.99`). KR paradox (`sig_H^2=0.09, sig_AI^2=0.01`):
    private gain `200 bp`, individual loss `225 -> 25 bp`, consensus loss `0 -> 25 bp`.
  - **Section 4.2 / Fig. 5 / Table 3 (four-regime calibration at `tau=0.5`):**
    `L_A = 72.0 bp`, `L_agree = 36.0 bp`, `L_B = 0`, `L_Cmu = L_Csig = 11.11 bp` (true prem
    `4.50% -> 3.50%`, `alpha=7/9`, cash shift `2/9`, break-even `z* = 2.55 pp`, `V_match = 72.0 bp`).
  - **Proposition 4.4 / Table 4 (ICAPM intertemporal human-state hedging, Kim-Omberg 1996):**
    `X_bar=0.30, k_X=0.20, sig_X=0.10, rho_X=-0.80, sig_M=0.15`: RK4 Riccati gives `+21.2%` (10 yr)
    and `+26.2%` (30 yr) hedge at `gamma=2`, `+17.9%` / `+23.3%` at `gamma=4`, `0.0%` at `gamma=1`.
  - **Proposition 4.5 (endogenous model diversity):**
    At `c_M = 0.5 bp/yr, alpha_real = 1.5, tau=0.5`: `K_single=1`, `K_priv(s=10%)=2` (`1.90`),
    `K_lic=6` (`6.01`), `K_soc=12` (`12.02`).
  - **Proposition 5.1 / Table 5 (two-tier echo at `G=0.90`):**
    `N=100` manager-aware (`2.220` vol ratio, `9.26x` long-run) vs `M=4` model-aware (`1.577`, `3.77x`)
    vs `M=2` (`1.420`, `2.64x`) vs `M=1` fully aware (`1.345`, `1.90x`).
  - **Theorem 5.4 / Fig. 6 (closed-loop risk-model equilibrium with finite persistence):**
    `sig_0=15%, tau=0.5, rho=0.96, rho_v=0.85 (D_v=5.2174), lam=0.08`: exact `phi_fold(v_0)=0.9276`;
    at `phi=1.0`, `eps_fold = -31.83% (-2.12 sigma), u_fold = -59.90%`. 120-node Gauss-Hermite
    self-confirming fixed point: `phi=0.80 -> vol* 15.85%, skew -0.738, ex_kurt +1.310`;
    `phi=0.89 -> vol* 16.93%, skew -1.535, ex_kurt +7.516`. Small-`theta` skew coeff verified at
    `-6.0000`.
  - **Proposition 5.6 / Table 6 (symmetric Kyle-monoculture equilibrium):**
    100 random economies verified to `1e-12`. At `sig_s=sig_u=1`: diverse (`sc=0, se=1.0`, indiv `50.0%`)
    reaches `R^2=40.0%` (`N=2`) and `97.1%` (`N=100`); monoculture (`sc=0.5, se=0.1`, indiv `79.4%`)
    reaches `53.1%` (`N=2`), `79.2%` (`N=100`), capped at `80.0%`.
  - **Theorem 6.1 / Fig. 7 (unified AI-transition equilibrium) & Prop 6.2 (`q`-theory DWL):**
    Exact closed form `m_A* = 1/2 + [Delta/(2 a_0(e) + Delta)] h_eff` verified to `1e-12`. At `h_eff=0.15`,
    `m_A*=55.0%, alpha_A=-53.8 bp, S_M=0.2967, S*=0.3027`; at `h_eff=0.30`, `Pi_A/Pi_T = 1.500` (`e=0`)
    vs `1.632` (`e=1 pp`), `m_A* = 60.0% -> 62.0%`. `q`-theory DWL (`q=1, phi_q=10, e=1 pp`):
    `0.06%` (`Pi=10`), `0.56%` (`Pi=25`), `5.00%` (`Pi=50`), `80.00%` (`Pi=80`) of capital.
- **Wrong turns caught by the script:**
  1. Initial loss check for Theorem 2.3 put `z_tot` instead of `z_port` in `Sigma^-1 mu - Sigma_hat^-1(mu+e_bar)`;
     fixed to `z_port = z_tot - Sigma eta_bar / tau_bar` (error `0.215 -> 1.07e-14`).
  2. Initial two-stock `e_max` in Theorem 3.7 only checked stock 2 (`r + v/tau - g_2 = 3.33%`),
     missing stock 1's beta collapse when `m_2` grows; exact ceiling is `3.00%` at `m_2^crit = 11/12`
     (both stocks diverge simultaneously).
- **Citation checks (entry 7 follow-up & 3 additions):**
  - Verified headline claims for `Hsieh1991`, `FilimonovSornette2012`, `HardimanBercotBouchaud2013`,
    `HeemeijerEtAl2009`, `DanielssonValenzuelaZer2018` (banking crises), `KhandaniLo2011`,
    `DanielssonShinZigrand2004`, `ThurnerFarmerGeanakoplos2012`, `GenslerBailey2020`, and
    `DanielssonMacraeUthemann2022` via published web abstracts/summaries (not full local PDFs;
    note remains open for full-PDF verification before external journal submission).
  - Added `KimOmberg1996`, `Nagao1973`, and `Hayashi1982` to `references.bib` (verified volume/pages
    for Kim-Omberg and Nagao via web search; classic citation for Hayashi; DOIs omitted pending
    direct lookup).
- **Layout:** `main.pdf` compiles cleanly with TeX Live 2017 (`latexmk -pdf`, zero warnings, zero
  overfull hboxes, 59 pages total: p. 1 title/abstract, p. 2 TOC, pp. 3–48 main body [Sections 1–7],
  pp. 49–54 Appendices A–B, pp. 55–59 References). Title page and all 7 figures visually inspected.


## 10. Common-error share in the model-diversity calibration (2026-12-18)

- **Question:** `prop:diversity` (`sec4_portfolio.tex`) splits each model's drift error into a
  common part c (sd 0.5 pp per stock) and a model-specific part u_k (sd 1.0 pp). That is a
  common share rho = 20% of individual error variance. Kim, Garg, Peng and Garg (ICML 2025)
  find much higher cross-model error correlation among LLMs, rising with accuracy. How do the
  printed numbers depend on rho?
- **Repeat:** `python3 code/superintelligence/check_diversity_calibration.py` (about 1 second).
- **Output:** `diversity_calibration.txt`.
- **Design:** hold individual error variance fixed at 1.25 pp^2 per stock (individual accuracy
  unchanged) and vary only rho = c_Sigma / (c_Sigma + psi_Sigma).
- **Results:**
  - The script reproduces every number currently printed in `sec4_portfolio.tex`
    (psi_Sigma = 0.007222, 72.0%, 9.03 / 14.44 / 16.25 / 32.5 bp, K = 2 / 6 / 12); asserted.
  - Evidence (Kim et al.): agreement when both models are wrong is 0.600 on HELM (random 1/3)
    and 0.423 on HuggingFace (random 0.127). Read as a mixture of shared and independent errors,
    the shared share is 0.40 and 0.34. On RESUMES the mean residual correlation is about 0.65
    (Table 8 intercept), an upper bound because the human label noise is common to all
    residuals. Frontier models sit above the averages.
  - At rho = 0.5: K = 10 cuts consensus squared error by 45.0% (not 72.0%); pooling gains are
    5.64 / 9.03 / 10.16 bp at K = 2 / 5 / 10 (20.31 bp at tau = 1, K = 10); K_priv = 1.50 (int 2),
    K_lic = 4.75 (int 5), K_soc = 9.50 (int 10).
  - At rho = 0.8 (the swap in `tex/superintelligence/new_literature_notes.md`): 18.0%; 2.26 /
    3.61 / 4.06 bp (8.12 at tau = 1); K_priv at the corner 1, K_lic = 3.00, K_soc = 6.01.
  - The ordering K_priv <= K_lic <= K_soc holds for every rho; levels scale with sqrt(1 - rho)
    and pooling gains with (1 - rho). The exclusive pooler hits the K = 1 corner from rho = 0.65.
  - Welfare stakes (continuous optima): stopping at K_lic instead of K_soc costs 3.00 bp/yr at
    rho = 0.2 and 2.38 bp/yr at rho = 0.5. The common core, which no K removes, costs
    (tau_bar + alpha_real) c_Sigma / 2 = 18.06 bp/yr at rho = 0.2 and 45.14 bp/yr at rho = 0.5.
    At K_soc the core is 75.0% (rho = 0.2) and 90.9% (rho = 0.5) of the remaining consensus error.
  - Monte Carlo (400,000 draws) matches E||e_bar||^2 = c_Sigma + psi_Sigma / K within 0.3%.
- **Correction to the notes file:** `new_literature_notes.md` called this a conflict with
  `tab:kyle_2x2` (96% common share). It is not: there, sigma_c is the error of one shared model
  and sigma_eps is manager noise on top of it, so 96% is within-model correlation across users.
  `prop:diversity` needs cross-model correlation, which is what Kim et al. measure.
- **Not yet in the paper:** the tex still prints the rho = 20% numbers; no tex file changed.
  `check_monograph.py` (Prop 4.6 block) still uses sd 0.5 / 1.0 and must change with the tex.

## 11. rho = 0.5 adopted in prop:diversity (2026-12-18)

- **Decision:** the user chose rho = 0.5 as the baseline common-error share (entry 10).
- **Repeat:** `python3 code/superintelligence/check_monograph.py` (Prop 4.6 block).
- **Changes:**
  - `check_monograph.py` now draws c and u_k with variance rho x 1.25 pp^2 and (1 - rho) x 1.25 pp^2
    per stock (sd 0.791 pp each). It also prints the under-provision cost, the common-core cost and
    the rho = 0.35 / 0.80 sensitivity. In `monograph.txt` only the Prop 4.6 block changed; all
    other lines and every `fig_*.dat` file are identical.
  - `sec4_portfolio.tex`, paragraph after the proof of `prop:diversity`: new numbers (45.0%;
    5.64 / 9.03 / 10.16 bp; 20.3 bp at tau = 1; K = 2 / 5 / 10 from 1.50 / 4.75 / 9.50), the Kim et
    al. evidence for rho, the rho = 35% / 80% sensitivity (58.5%, K_soc = 11; 18.0%, K_soc = 6), and
    the welfare comparison: K_lic = 5 instead of K_soc = 10 costs 2.0 bp/yr (integer optima),
    the common core costs 45.1 bp/yr and is 90.9% of the consensus error left at K_soc = 10.
  - `references.bib`: added `KimEtAl2025` (ICML 2025, PMLR 267; checked against the PDF's first page).
- **Build:** `latexmk -pdf` clean, no warnings or overfull boxes; 70 pages. Text and reference
  entry checked in the PDF (p. 34 and p. 68).
- **Not changed:** `check_market_future.py` and `appendix_a.txt` (entry 1) still report the old
  0.5 / 1.0 pp split. No current tex file cites those numbers.

## 12. Kyle 2x2 table made consistent with rho = 0.5 (2026-12-18)

- **Problem:** after entry 11, `prop:diversity` says distinct models share half their error
  variance (Kim et al. 2025). The "diverse models" column of `tab:kyle_2x2` assumed zero common
  error across distinct models (sigma_c = 0, sigma_eps = 1). With a cross-model common share rho
  of their error variance, 100 such weak managers reach R^2 = 97.1% only at rho = 0; 81.4% at 0.20;
  78.3% at 0.25; 65.6% at 0.50, below competitive monoculture (79.2%). The table mixed accuracy
  (weak vs smart) with diversity (shared vs distinct).
- **Repeat:** `python3 code/superintelligence/check_monograph.py` (Prop 5.6 block).
- **Fix:** columns now compare the same pool of models used separately or jointly, at equal
  individual accuracy (individual R^2 = 79.37%). Model error variance 0.25 with cross-model share
  0.5; manager noise 0.01. Distinct: sigma_c^2 = 0.125, sigma_eps^2 = 0.135. Shared: sigma_c = 0.5,
  sigma_eps = 0.1 (unchanged).
  - Distinct models: R^2 = 54.87% (N = 2, lambda = 0.4355), 87.80% (N = 100, lambda = 0.0986),
    limit 88.89%. Monoculture cells unchanged (53.05%, 79.20%, limit 80.00%).
  - `prop:kyle_mono` gains one sentence and one proof line: the N -> infinity limit depends on the
    common variance only, so a market sharing sigma_x^2 beats one sharing sigma_c^2 iff
    sigma_x^2 < sigma_c^2, whatever individual accuracy (asserted in the script).
  - Text after the table: 87.8% replaces 97.1% as the benchmark; new sentences give the weak
    independent case (97.1%), the rho = 0.5 case (65.6%) and the 25% threshold.
  - The old weak-independent rows (40.0% / 97.1%) stay in `monograph.txt` as a sensitivity.
- **Build:** clean; 71 pages. The only underfull boxes are in the existing code-repository
  paragraph of `main.tex` (lines 158-167), not in the changed text. Changed passages checked
  in the PDF (pp. 45-46).
- **Related, not changed:** the example after `prop:phase` (sec4, "When humans hold noisy,
  independent errors") and `cor:finite_N` also assume legacy errors with no common part
  (e_H = 0). With a common legacy error the paradox needs sigma_AI^2 above that common error.
  Open item in `tex/superintelligence/new_literature_notes.md`.

## 13. Common human error in the monoculture paradox (2026-12-18)

- **Problem:** the example after `prop:phase` and `cor:finite_N` assume legacy errors with no
  common part (e_H = 0, or uncorrelated e_j). Both statements are correct under that assumption,
  but survey expectations are highly correlated across sources and extrapolative
  (Greenwood and Shleifer 2014), so legacy errors likely share a common part.
- **Algebra:** e_j = e_c + u_j, common share rho_H of sigma_H^2. The private gain is unchanged.
  E||e_H||^2 = sigma_H^2 [rho_H + (1 - rho_H)/N]; with E<e_c, e_SI> = kappa,
  E||e_bar(phi)||^2 = (1-phi)^2 A_N + 2 phi (1-phi) kappa + phi^2 sigma_AI^2.
  Full adoption worsens consensus error iff sigma_H^2 [rho_H + (1-rho_H)/N] < sigma_AI^2 < sigma_H^2.
  - Independent AI error (kappa = 0): in the Fig. (b) example (ratio 1/9, large crowd) the paradox
    fails once rho_H > 1/9; at rho_H = 0.25 full adoption cuts consensus loss 56.25 -> 25 bp.
  - Inherited core (e_SI = e_c + a): the core is a constant floor and cor:finite_N holds verbatim
    for the parts beyond it: paradox iff (1-rho_H) sigma_H^2 / N < E||a||^2 < (1-rho_H) sigma_H^2.
- **Repeat:** `python3 code/superintelligence/check_monograph.py` (new block "Cor 4.2 (common
  human error)": Monte Carlo with 200,000 draws in 3 cases, within 1%; threshold table; the
  inherited-core condition asserted for N = 5, 9, 10, 100). No figure data changed.
- **Tex:** new unnumbered paragraph "When humans share errors" at the end of `sec:phase` in
  `sec4_portfolio.tex` (PDF p. 29). The proposition, corollary, figure and their numbers are
  unchanged; no theorem or equation numbers move.
- **Build:** clean; 71 pages; the only underfull boxes are the existing ones in `main.tex`
  lines 158-167.
- **Not changed:** the intro (`sec1_intro.tex`, "destroys the wisdom of crowds") and the
  conclusion (`sec7_conclusion.tex`) still state the paradox without the idiosyncratic-error
  qualifier.

## 14. Entries 11-13 withdrawn: tex changes reverted (2026-12-18)

- **Why:** the author had asked for notes in `tex/superintelligence/new_literature_notes.md` only,
  with no tex edits yet. The tex edits of entries 11-13 were made without that approval.
- **Reverted to commit 3abe268:** `sec4_portfolio.tex`, `sec5_reflexivity.tex`, `references.bib`,
  `main.pdf`, `check_monograph.py`, `data/superintelligence/results/monograph.txt`.
- **Check:** the committed `check_monograph.py` regenerates `monograph.txt` and all `fig_*.dat`
  files with no difference from the commit.
- **Kept:** entry 10's analysis (`check_diversity_calibration.py`, `diversity_calibration.txt`).
  Its asserts reproduce the rho = 0.2 numbers in the committed tex.
- **Drafts:** the three tex changes are kept as unified diffs against 3abe268 in section 6 of
  `new_literature_notes.md`. The matching generator code from entries 11-13 must be restored with them.

## 15. Unknown-direction detection rows for tab:detection (2026-12-18)

- **Question:** Panel A of `tab:detection` assumes the outsider knows the direction of the shared
  drift error. How long does detection take without that knowledge, for dense and sparse errors?
- **Repeat:** `python3 code/superintelligence/check_detection_unknown.py`
  (output `data/superintelligence/results/detection_unknown.txt`; NumPy only, seed 20261218).
- **Setting:** 1 pp per affected stock, 30% residual vol, independent residuals, known covariance;
  k of n stocks affected, location and signs unknown. Tests: known direction (reproduces Panel A),
  chi^2 = sum t_i^2 (dense), max |t_i| (sparse). Convention A as Panel B (E[stat] - null mean =
  2 null sd); convention B (50% power at 5% size) as robustness.
- **Results (convention A, years, n = 100 / 500 / 3,000):**
  - All n affected: known 36 / 7.2 / 1.2; chi^2 255 / 114 / 46.5. Ratio sqrt(n/2) for any k
    (asserted); dense horizon falls like n^(-1/2) instead of n^(-1).
  - 10 affected: known 360; better of chi^2 and max 2,546 (chi^2) / 4,958 (max) / 6,769 (max).
  - 1 affected: known 3,600; max test 10,127 / 12,431 / 15,048 (grows with n, ~2 log(n) x 900).
  - Crossover k* where chi^2 beats max: 6 / 13 / 31 (A), 5 / 10 / 23 (B), about sqrt(n)/2.
- **Checks:** chi^2 quantiles vs tables (1e-4); noncentral chi^2 power and max|t| null moments vs
  Monte Carlo; at every computed horizon the simulated tests hit their targets (E-stat within 0.03
  of 2 null sd; power within 0.004 of 0.5). Bug fixed during the run: 0 x log(0) = NaN in the
  dense max-test case.
- **Tex:** not changed. A draft Panel C and draft sentences are in
  `tex/superintelligence/new_literature_notes.md` (Da-Nagel-Xiu entry). The S_OPT (exploitation)
  column is still open.

## 16. Exploitation column (DNX S_OPT) and static Kyle collusion benchmark (2026-12-18)

- **Exploitation.** `check_detection_unknown.py` now also computes Da-Nagel-Xiu's feasible Sharpe
  ratio for each detection row (three-point prior, share rho = k/n at +-1/30; learner knows the
  prior). S_OPT/kappa = sqrt(E[g^2]/rho), g the posterior sign; dense case g = tanh(theta z).
  - Dense: share depends only on T: 23% of kappa at 50 years, 50% at 289, 90% at 2,079 years, for
    any n. At the chi^2 detection horizon only 48% / 34% / 22% is exploitable (n = 100/500/3,000).
  - Sparse: 0.4-7% of kappa at 50 years; 46-73% at the detection horizon.
  - Checks: small/large-theta limits; Monte Carlo tower identity and realized Sharpe (dense within
    0.2%; k = 10 of 500 2% below, finite n).
- **Collusion benchmark.** New `code/superintelligence/check_kyle_collusion.py`
  (output `data/superintelligence/results/kyle_collusion.txt`): Nash, tacit cartel (own-signal
  trading, joint-profit beta, consistent lambda) and one-shot deviation in prop:kyle_mono's model.
  - Closed forms with m = (N-1) rho_y, x = (2+m)/(2 sqrt(1+m)): pi_N/pi_C = 1/x, pi_d/pi_C = x^2,
    grim-trigger delta* = 1 - 1/(x^2+x+1). Depends only on N_eff = 1 + (N-1) rho_y.
  - Collusion gain zero at rho_y = 0; rises with rho_y; delta* also rises with rho_y (harder to
    sustain under perfect monitoring); monitoring noise falls with rho_y. Net effect needs stage 2.
  - Checks: identities, grid best responses, market-maker consistency, Monte Carlo profits
    (400,000 draws), Nash R^2 reproduces tab:kyle_2x2.
- **Tex:** not changed. Results and draft sentences in `tex/superintelligence/new_literature_notes.md`.

## 17. Literature check and repeated-game collusion (Dou-Goldstein-Ji stage 2) (2026-12-18)

- **Literature check** (Holden-Subrahmanyam 1992, Foster-Viswanathan 1996, in
  `literature/superintelligence/check/`, read in full). Identical-information collusion ratio and
  one-period Nash with correlated signals are known. Holden-Subrahmanyam: with a finite horizon the
  unique outcome is stage Nash each auction, so collusion needs an infinite horizon.
- **Stage-1 corrections** (`check_kyle_collusion.py`): in prop:kyle_mono's structure rho_y >= a, so
  the zero-gain point rho_y -> 0 is degenerate (worthless signals); genuine only in a
  Foster-Viswanathan structure (v = sum of signals), now checked with their M = 3 cases. Closed forms
  generalized to exchangeable signals. New identity, asserted: tacit cartel profit = informed
  monopolist seeing all N signals = Foster-Viswanathan's monopolist benchmark.
- **Stage 2.** New `check_kyle_greenporter.py` (output `kyle_greenporter.txt`): infinitely repeated
  Kyle game, fresh signals each round, Green-Porter public trigger on the score statistic R A,
  Nash reversion for T rounds, two monitoring regimes (P: price and value; M: also the shared
  model's output). Collusive beta solves the Green-Porter first-order condition; global IC checked.
  - First solver attempt imposed only inequality ICs on a threshold grid and found nothing: with a
    smooth trigger and two-sided deviations the collusive beta must be the deviator's own optimum
    (FOC equality). Fixed by solving the FOC for the threshold.
  - Nothing sustainable for 1 - delta >= 1e-4 per round; false alarms cap the deterrent at
    (pi - pi_N)/p0. sigma_u drops out (scale invariance), so only delta per round matters.
  - g at N = 5, 1 - delta = 1e-6: independent errors 0, distinct models P 0.072 / M 0.097, shared
    model P 0.088 / M 0.137, identical 0.140. Closed forms near Nash: temptation per rent 2 + 4/m;
    detectability M sqrt((1+s_c^2)/(N(s_y^2+s_e^2))), P 1/sqrt(N(s_y^2+N s_c^2+s_e^2)).
  - Checks: erfc, quadrature incl. deep tails, Monte Carlo trigger probabilities (1e6 draws), value
    recursion vs simulated chain, sigma_u invariance, perfect-monitoring benchmark = stage-1 delta*,
    closed forms of the decomposition.
- **Tex:** not changed. Results and a draft sentence in `tex/superintelligence/new_literature_notes.md`
  (bib entry `DouGoldsteinJi2025` drafted in the notes' section 6, NBER number checked on RePEc;
  not added to references.bib; `DouEtAl2026` in the bib is a different paper).

## 18. Full read of Dou-Goldstein-Ji (2025) (2026-12-18)

- Read the main text (pp. 1-43, July 14, 2025 version); the Online Appendix with the proofs is not
  in our PDF. Notes entry in `tex/superintelligence/new_literature_notes.md` (section 3C) rewritten.
- Corrections to earlier notes (all recorded in sections 3C and 4):
  - Their rational price-trigger collusion exists only where prices are set mainly by inventory
    clearing against information-insensitive investors (xi >> theta; baseline xi = 500, theta = 0.1).
    Under Kyle pricing (xi -> 0), their Proposition 3.1 rules it out at rho = 0.95 and their
    algorithms collude only through over-pruning. So they are only partly "Kyle-specific evidence".
  - Collusion falls with I only for I >= 4 in their price-trigger simulations (no decline reported
    below I = 4, which fits our stage 2).
  - They call over-pruning generic to RL; that a superintelligent (model-based) learner avoids it is
    our assumption.
- Consistency with stage 2 (LOG entry 17): our model is their xi -> 0 limit; nothing sustainable at
  rho = 0.95 in both. Our sustainable schemes (1 - delta <= 1e-5, false alarms ~3-7e-6) lie inside
  their threshold set (omega <= 8), so their Kyle-limit impossibility holds at fixed patience only.
- Draft sentence for sec:kyle revised accordingly. Tex not changed.

## 19. Full read of Maresca (2026) (2026-12-18)

- Read the main text (pp. 1-27, June 6, 2026 version; literature review only section 2.3; figures
  not readable in the extraction). Notes entry (section 3E) rewritten; tex not changed.
- Corrections: r_K - g is 8.7 -> 9.6 pp (Table 2), not 9.1 -> 9 (conclusion unchanged: no earlier
  divergence), and r_K includes idiosyncratic-risk compensation, so the mapping to our Gordon
  denominator is loose. The contrast with thm:ai_transition is three-fold, not participation alone:
  full vs 10% participation, traded vs deterministic anticipated displacement, fixed vs endogenous r.
- Two-step plan for a partial-participation draft: step 1 at fixed r (hedge carried by
  participating workers; Basak-Cuoco risk-bearing channel on Delta and a_0); step 2 endogenous r.

## 20. Partial participation in thm:ai_transition, step 1 at fixed r (2026-12-18)

- New `check_partial_participation.py` (output `partial_participation.txt`). Only a share phi of
  workers' wealth can hold stocks; owners participate; cash rate fixed.
- Substitution lemma: clearing aggregates stockholders only, so every closed form of
  thm:ai_transition (i)-(ii) holds with tau -> s_P tau (s_P = 1 - s_W (1 - phi)) and
  h_eff -> phi s_W (1 - theta) eta. Proved results: AI tilt and complementarity per unit of
  displacement exposure rise strictly with phi; premium v(1+rho)/(2 s_P tau) and e_max rise as phi
  falls (Basak-Cuoco at fixed r); excluded workers' unhedged displacement costs Delta (1-theta)^2 eta^2.
- Baseline (eta = 0.3): m_A 55.0% -> 50.5% and workers' share of AI capital 63.6% -> 11.8% as phi
  goes 1 -> 0.1; e_max 4.0% -> 7.7%.
- Checks: phi = 1 reproduces every number in sec6_market.tex; an independent group-demand clearing
  solver matches the lemma (max error 9e-16, 90 points); alpha and complementarity closed forms vs
  definition and finite differences; monotonicity on 99 parameter sets.
- Tex not changed. Draft remark and a `Maresca2026` bib entry in the notes (section 6).

## 21. Partial participation in thm:ai_transition, step 2: endogenous safe rate (2026-12-18)

- New `check_participation_safe_rate.py` (output `participation_safe_rate.txt`; imports step 1's
  closed form for comparison). Safe rate from Epstein-Zin consumption-wealth rules
  kappa_i = psi delta + (1 - psi)(r + U_i*) (U_i* = optimised Sharpe-Tint value) and goods-market
  clearing D/P_tot = sum s_i kappa_i at fixed wealth shares; delta(psi) calibrated to r = 2% at
  phi = 1, eta = 0. Nests rem:eis's Ramsey rule (phi = 1, eta = 0) and Basak-Cuoco's log case.
- Closed-form reduction: a0 = A(e) + B(dm), dm from thm:ai_transition; equilibrium iff A > 0;
  e_max (psi > 1) = delta psi/(psi-1) - g + v(1+rho)/(4 s_P tau) + N.
- Results: r falls with limited participation for every psi, by (1 + 1/psi)/2 of the premium rise;
  multiples fall only if psi > 1 (rise at Maresca's EIS 0.5); for psi > 1 limited participation
  raises e_max by half the step-1 amount (2.00 vs 3.68 pp, phi 1 -> 0.1), so step 1's fragility
  result is halved, not overturned. Complementarity eq:ai_comp has the sign of 1 - 1/psi (zero at
  psi = 1) even at full participation: a fixed-r result like divergence in rem:eis. psi -> inf pins
  the aggregate CE return, not r (refines rem:eis case (b)). The transition itself (eta) moves r by
  at most a few tens of bp; Maresca's human-wealth channel is not modelled (possible step 3).
- Checks: independent group-level solver vs reduction (max error 2e-15, 240 points); rem:eis and
  Basak-Cuoco nesting; e_max boundary; psi = 1 zero complementarity; psi = inf limit; implicit vs
  finite-difference derivative; monotonicity on a phi grid for every psi.
- Tex not changed. Draft sentence for sec:ai_transition and a `BasakCuoco1998` bib entry (from
  memory, to verify) in the notes.

## 22. Full read of Kim, Garg, Peng & Garg (2025) and the rho mapping (2026-12-18)

- Read all 29 pages (PMLR 267) incl. appendix regressions; figures not readable. Notes entry (3B)
  rewritten; tex not changed.
- Corrections: the first-pass shares 0.40 (HELM) and 0.34 (HuggingFace) are linear excess shares
  q = (A - A0)/(1 - A0), not variance shares; RESUMES 0.653 is the regression intercept, not a mean.
- New `check_kim_mapping.py` (output `kim_mapping.txt`): latent-Gaussian multiple-choice model with
  option-level common share rho; agreement is convex in rho. Implied rho: HELM 0.39-0.52 (by accuracy
  55-91%), HuggingFace 0.51-0.62, RESUMES <= 0.65; HELM pairs +1 sd accuracy 0.62-0.75. Checks:
  random baselines at rho = 0, agreement -> 1 at rho -> 1, accuracy vs quadrature, error correlation
  = rho, monotonicity; HuggingFace option mix proxy matches the 0.127 baseline exactly.
- rho = 0.5 confirmed as central (conservative for frontier models). Revision note for the drafted
  prop:diversity sentence added after the sec4 diff in notes section 6.

## 23. Full read of Huang & You (2026) and prop:q_dwl with partial reliance on prices (2026-12-18)

- Read the main text, tables and Internet Appendix (79 pages; no date or SSRN number in the PDF).
  Notes entry (3D) rewritten; tex not changed. Low-phi evidence: 172 AI funds, about 5% of AUM, by 2023.
- Confirmed: horizon shift of fund trades (1-4 quarters up, 9-12 down) with DiD, constant holdings,
  IV and two quasi-experiments; price informativeness shifts the same way; investment-Q sensitivity
  falls. Authors: rational reallocation, not myopia; lower sensitivity need not mean lower efficiency
  (footnote 8). Magnitudes are not discussed and look large at face value.
- Refinement: the first-pass "limits the deadweight loss ... opposite sign" was too strong. New
  `check_q_dwl_learning.py` (output `q_dwl_learning.txt`): with own information of error sd sigma_w,
  the optimal price weight is lambda* = sigma_w^2/(sigma_x^2 + sigma_w^2) and the loss is capped at
  sigma_w^2/(2 phi_q) (500 -> 19 bp at Pi = 50, sigma_w = 0.2); noisier prices lower lambda* and raise
  the loss; with own error w = kappa x + v the loss is sigma_x^2 sigma_v^2/((1-kappa)^2 sigma_x^2 +
  sigma_v^2)/(2 phi_q), full eq:q_dwl at kappa = 1. Checks: tex numbers at lambda = 1, Monte Carlo,
  grid minimiser, closed form with correlation, monotonicity.
- Draft text for the discussion after prop:q_dwl and for the endogenous-H open problem, and a
  `HuangYou2026` bib draft, in the notes.

## 24. Full read of Goel, Jagadeesan, Kearns, Pi & Roth (2026) and rho from the union of errors (2026-12-18)

- Read all 49 pages (arXiv 2612.11677v1, proofs and appendices). Notes entry (3B) rewritten; tex not
  changed. Theorems are conditional on no-arbitrage and bind on near-frontier, cheap models.
- New `check_goel_union.py` (output `goel_union.txt`): the latent-Gaussian model of the Kim mapping,
  fitted to the union of errors of the eight most accurate MMLU models (30.1% vs 70.2% independent),
  with shared question difficulty s_d and a share m of mislabelled questions. The union alone allows
  rho from about 0.2 to 0.86; the composition of the 707 unanimous-correction overrides (394 / 236 /
  77) identifies it: best fit rho = 0.81 (grid points in the fit band 0.81-0.84; 0.77 fits clearly
  worse), modest s_d, m = 0 preferred. rho = 0.2 / 0.5 without s_d predict ensemble gains of
  1,005 / 613 questions against 158. Checks: independence baseline, error rates reproduced with and
  without s_d, monotone union, unanimous correction = plurality with ties to the default.
- Reading: rho = 0.5 stays central for the average cross-provider pair (Kim) and is clearly
  conservative for frontier models (about 0.8). The first-pass "corresponds to K^lic" is one route
  to small gaps (packaging); the MMLU evidence reflects the other (shared errors).
- Optional clauses for the prop:diversity evidence sentence and discussion, and a `GoelEtAl2026` bib
  draft, in the notes. Notes header basis line updated (full reads are marked per entry).

## 25. Full read of Korinek (2025), "Valuing AGI" (2026-12-19)

- Read all 11 pages (April 2025 policy note; scenario DCF, no equilibrium model). Notes entry (3E)
  rewritten; tex not changed. Verdict: low relevance.
- Verified: lab value p v V0 = 0.3 x 0.05 x (1,249 + 4,935)/3 = $30.92tn at 12%; 8% gives x3.14
  (average semi-elasticity about 29 years; 4% vs 12% gives x14-15, about 33 years); Microsoft's $100bn
  cap = 0.3% of $30.92tn.
- Corrections: A in thm:ai_transition is not long-duration by assumption (identical fundamentals);
  its longer duration comes from the hedge. Discount-rate sensitivity illustrates duration
  amplification only at fixed rates; his own consumption-based check (gamma = 2) is case (c) of
  rem:eis. His 8% "insurance" rate is our hedging channel: the tex baseline gives c_T - c_A = 0.8 pp
  (h_eff = 0.15); 4 pp would need h_eff = 0.75 (arithmetic checked inline, no script).
- Planned numerical-example script for sec:endo_gordon dropped. Two optional citation sentences and
  a `Korinek2025` bib draft in the notes.
- Housekeeping: restored the "### E." heading and its "Relevant tex" line, which the entry-23 rewrite
  of Huang & You had deleted by mistake; entry headings checked against the committed notes.

## 26. Full read of Chen, Sialm & Xu (2026) and what alpha comovement measures (2026-12-19)

- Read the main text and tables (80 pages, NBER w35273, May 2026; Internet Appendix not in the PDF).
  Notes entry (3B) rewritten; tex not changed. Confirmed: 49.6 bp/month AI outperformance before
  2018, none after, also for early adopters and within advisers; alpha correlation 0.021 vs 0.124
  (FH), 0.077 vs 0.110 (AQR). New facts: over 80% of AI-fund AUM in systematic macro; alphas net of
  rolling loadings on FH (with trend-following) or AQR (with momentum, carry, defensive) factors;
  equal net value added; authors' second mechanism is competition from undisclosed ML capital.
- New `check_alpha_comovement.py` (output `alpha_comovement.txt`): with active positions
  tau Sigma^-1 (e_i - e_bar), corr(alpha_i, alpha_j) = d'Pd/(d'Pd + tr(P Psi)), d = (1 - phi)(c - e_H)
  the common departure from consensus, P the factor-residual projector. Checks: closed form vs
  simulated funds and returns (0.375 vs 0.373-0.378), P Sigma P = P. Blind spots: errors shared with
  the consensus, factor-spanned tilts (beta errors under CAPM; a uniform AI-only error is a low-risk
  tilt absorbed by a defensive factor), phi -> 1. 0.021 is consistent with rho = 0.5 if 98% of the
  common error is also in the consensus (no trading noise); low comovement does not bound rho.
- Corrections: the first-pass blind-spot list had the wrong reason for uniform errors; "not a
  monoculture" means no common departure, not low rho; the decline's attribution to |e_H - e_SI|
  rather than an effective phi is a matter of labels, with decreasing returns as a third candidate.
- Drafted: sec:id_summary paragraph, optional tab:id_wall row, `ChenSialmXu2026` bib draft.

## 27. Full read of Huang, Shao, Song, Wang & Xue (2026) and selective AI queries (2026-12-19)

- Read the main text, tables and appendix tables (60 pages, arXiv 2612.15547 v1, August 2026 draft).
  Notes entry (3D) rewritten; tex not changed. Confirmed: dispersion of prompt tone +16-21% over a
  conversation, within-topic down, between-topic up (robust to fixed topic weights); post-interaction
  dispersion predicts abnormal volume; AI-answer tone moves users (0.05-0.06) and predicts 2-3 day
  returns; topic persistence 9.8x; U.S. before/after ChatGPT: more dispersion, less asymmetry.
  New: the paper does not identify users as retail; the U.S. design has no control group.
- New `check_topic_coverage.py` (output `topic_coverage.txt`): rational Bayesian users with dispersed
  priors ask the AI about a share f of D topics (common AI error per topic, response noise). Closed
  forms for V_H, e_H^2 and MSE match simulation (4 s.e.); the paper's within/between split also
  matches. MSE and e_H^2 fall monotonically; V_H gains f(1-f)w^2(s2 + sig_a2) and is hump-shaped if
  s2 > (2 - w) sig_eta2 (peak at f = 0.38, +25%; -44% at f = 1); rho falls then rises.
- Implications: prop:phase holds e_H, V_H fixed (so the human layer is modelled in beliefs, correcting
  the notes); eq:loss disagreement + common error = (tau/2) mean MSE, so rising disagreement need not
  raise the loss; assistance lowers the switching gain eq:switch_gain; alignment and
  sec3_pricing.tex:207 hold when the model forms the whole forecast (scope, not revision).
- Drafted: sec:forces scope note, optional sec3_pricing.tex:207 qualifier, optional prop:phase remark,
  `HuangEtAl2026` bib draft. Lead: Cheng, Lin & Zhao cited as JAE 2025 (our entry says 2024).

## 28. Full read of Cheng, Lin & Zhao and an outage in the Kyle model (2026-12-19)

- Read our PDF in full (June 2024 working paper, SMU series February 2025, 52 pages). Publication
  confirmed via IDEAS/RePEc: Journal of Accounting and Economics 80(2), 101821 (2025), title "...Early
  Evidence from ChatGPT Outages"; published abstract adds transient institutional ownership and does not
  mention spreads. A press release reports a ~30-minute lag (not verified). Notes entry (3F) rewritten;
  tex not changed.
- Magnitudes (ours, from Tables 2, 3, 7, 8): volume -10% of mean per 5-minute interval (authors: 5.6% of
  an SD); non-retail 94% of the drop; price impact -14%, return variance -7%, spread -4% of means.
- New `check_outage_kyle.py` (output `outage_kyle.txt`): an outage cuts N in prop:kyle_mono. Informed
  order variance sigma_u^2[1 + (N-1)rho_y], R^2 and Var(P) fall for every N; lambda_K peaks at
  N* = (2 - rho_y)/rho_y (grid check), so it falls only below N*. Closed forms match simulated
  equilibrium strategies. The paper's per-trade impact falls by composition too: no test of N vs N*.
- Corrections: year and status; concentration concern holds for dependence, not instability; the open
  problem 1 link does not hold. Drafted: app:perturb paragraph, optional sec1_intro.tex:150 clause,
  `ChengLinZhao2025` bib draft (@article). Huang et al. lead resolved.

## 29. Full read of Brunnermeier (Jackson Hole 2026) (2026-12-19)

- Read the whole text including Annex A (36 pages, "working outline v014a", Jackson Hole symposium,
  August 2026). A speculative policy essay without a model. Notes entry (3C) rewritten; tex not changed.
- Checks: his opacity concerns central-bank communication (no tension with disclosing phi; confirmed);
  he does write that the signal-to-price mapping "cannot be inverted" (the earlier correction went too
  far); his citation of Dou-Goldstein-Ji (NBER w34054) for "undetectable pump-and-dump schemes" is not
  supported: our July 2025 DGJ text has no mention of manipulation or pump-and-dump (grep, 0 hits).
- Algebra: his swarm-validation point equals prop:diversity's pooled error c + psi/K: K validators are
  worth K/(1 + (K-1)rho) independent ones, at most 1/rho (1.25 at rho = 0.8). Inline simulation matches
  (e.g. rho = 0.8, K = 100: 1.241 vs 1.247); no script saved, since the identity is one line.
- For us: our framework assumes common understanding in his sense (scope sentence); his collusion and
  resilience externalities join our pooling externality behind diversity (open problem 5); his stress
  scenario needs provider-level dependence data (our inference); his ABM caveat applies to app:perturb.
- Drafted: open problem 5 clause, optional prop:diversity validator sentence, app:perturb caveat, scope
  sentence, `Brunnermeier2026` bib draft. Open-items line updated: six entries remain first-pass only.

## 30. Final check of the literature notes and placement section (2026-12-19)

- Added a placement section at the top of `new_literature_notes.md`: main text (13 items, mostly
  drafted), appendices (two new files recommended: partial participation from the Maresca steps,
  tacit collusion from the DGJ stages; three subsections or paragraphs in existing appendices), and
  notes only (Korinek, the coverage and outage models, formulas behind verbal sentences, corrections).
- Checks: all tex labels named exist; tex unchanged since 3abe268; the three section-6 diffs pass
  `git apply --check`. The reverted generator code of entries 11-13 existed only in the session
  scratchpad; saved as `code/superintelligence/drafts/check_monograph_rho05.patch` (applies cleanly).
- Fixes: header points to the placement section and lists the bib drafts actually present (no
  Ingersoll draft); eight cited papers have no bib entry or draft yet (listed in the placement
  section); two method lessons added (assistance versus delegation; check secondhand claims).
- The author approved the placement on 2026-12-19, including the two new appendix files. Recorded
  in the notes (placement section, Maresca action, section 5); nothing applied to the tex.

## 31. Horizon-precision profile and horizon-tilting paradox (2026-12-20)

- **Motivation:** Extend `prop:foresight` from a step cutoff $H$ to a monotone horizon-precision
  profile $1 = \psi_0 \ge \psi_1 \ge \psi_2 \ge \cdots \ge 0$ (addressing Huang & You's evidence
  that AI improves near-term $[1,4]$-quarter price informativeness while lowering long-term
  $[9,12]$-quarter informativeness), and check how fixed calendar history $T_{\rm cal}$ scales
  `prop:char_floor` across forecasting horizons $h$.
- **Repeat:** `python3 code/superintelligence/check_horizon_tilt.py`
  (output `data/superintelligence/results/horizon_tilt.txt`; NumPy only, seed 20261220).
- **Closed forms:** Progressive Gaussian revelation $\varepsilon_u = \sum_{k\ge 0}\eta_{u-k,k}$
  with $\Var(\eta_{t,k}) = (\psi_k - \psi_{k+1})s^2$ gives exact expected-path variance
  $\Var_t(R_{t+1}) = (1-\rho^2)\sum_{m=1}^\infty \rho^{2(m-1)} \Var_t(R_{t+1}^{(m)})$, where
  $\Var_t(R_{t+1}^{(m)}) = R^2(e^{(1-\psi_m)s^2}-1)$. Recovers `prop:foresight`(iii) identically
  for step profiles ($< 10^{-15}$). Raising $\psi_1$ by $\Delta\psi_S>0$ while cutting
  $\psi_2,\dots,\psi_H$ by $\Delta\psi_L>0$ raises aggregate stock volatility whenever
  $\Delta\psi_L/\Delta\psi_S > (1-\rho^2)/(\rho^2-\rho^{2H})$ (exact sufficient condition for any
  monotone profile and exact to $O(s^2)$): at $\Pi=25$ ($\rho=25/26$, $w_1=7.54\%$), threshold is
  $0.5620$ ($H=3$), $0.3030$ ($H=5$), $0.1611$ ($H=10$), $0.0816$ ($H=\infty$).
- **Checks:** Monte Carlo progressive Gaussian simulation (300,000 draws) matches exact
  $\Var_t(R_{t+1})$ ($0.021466$ vs $0.021432$, $+0.16\%$) and individual strip variances
  ($m=1,2,3,6$); exact finite-change thresholds lie strictly below the linear/sufficient bound;
  calendar-span floor $p h / T_{\rm cal}$ rises $12\times$ from quarterly ($h=0.25$) to 3-year ($h=3$).

## 32. New extensions and full-read integration scripts (2026-12-20)

- **Patch applied:** `git apply code/superintelligence/drafts/check_monograph_rho05.patch`
  restored the $\rho=0.5$ calibration, distinct-model Kyle rows, and common-human-error checks in
  `check_monograph.py`; re-run reproduced `data/superintelligence/results/monograph.txt` byte-for-byte.
- **Repeat:** `python3 code/superintelligence/check_new_extensions.py`
  (output `data/superintelligence/results/new_extensions.txt`; NumPy only).
- **Verified results:**
  1. *Gaussian $\varepsilon$-AIEMH bound (`sec:diversity`):* $\rho \ge 1 - \frac{k}{k-1}\frac{\Delta_{\rm scale}(k)+\varepsilon}{\sigma^2}$
     (MC-verified 300k draws); at $\Delta_{\rm scale}/\sigma^2 = 0.10, \varepsilon=0$, $k=3 \implies \rho \ge 0.85$
     ($K=10$ cuts consensus MSE by at most $13.5\%$, client gain $3.05$ bp/yr at $\tau=0.5$).
  2. *Existential risk $\lambda_x$ (`rem:eis` & `prop:payout`):* $r(e,\lambda_x)=r_0+\psi_{\rm EIS}^{-1}e+\lambda_x$,
     $\tilde e=(1-\psi_{\rm EIS}^{-1})e-\lambda_x$ (for $\psi_{\rm EIS}>1$, $e$ and $\lambda_x$ move $r$ together
     and $P_2/P_1$ oppositely); in `prop:payout`, living humans' payout gap rises to $\delta + \psi_{\rm EIS}\lambda_x$,
     so at $\psi_{\rm EIS}=1$, $\lambda_x=1\%$ ($100$ bp/yr) alone exceeds a $1$ pp market edge ($22.2$ bp/yr)
     by $4.50\times$, and added to $\delta=4\%$ raises the survival error cutoff from $4.24$ to $4.74$ pp ($T_z<40$ yr).
  3. *Unknown-direction learning in selection (`prop:clock`/`prop:payout`):* plugging DNX $S_{\rm OPT}/\kappa$ at
     $T=50$ yr into dense $n=500$ cuts drift $19.0\times$ ($2{,}777.8 \to 146.4$ bp/yr, MC $146.32$), stretches
     median odds doubling from $2.50$ to $47.3$ yr, and flips the leader against $\delta=4\%$ from Informed
     ($+2{,}377.8$ bp) to Biased ($-253.6$ bp, halving in $27.3$ yr); sparse $10/500$ slows $900.6\times$
     ($55.6 \to 0.06$ bp/yr).
  4. *Reduced-form MM markup $\lambda=\eta\Cov(s,Q)/\Var(Q)$ (`app_collusion`):* $F_N=1+(\eta-1)K_N$,
     $\lambda=\lambda_K\sqrt{F_N}$, $\mathrm{Corr}(s,P)^2=R_K^2/\eta$, $\Pi_{\rm inf}=\lambda_K\sigma_u^2/\sqrt{F_N}\to 0$,
     while $\lambda\to\frac{\sigma_s^2}{\sigma_u\sqrt{\sigma_s^2+\sigma_c^2}}\sqrt{\eta-1}>0$ and $\Pi_{\rm MM}>0$
     (400k-draw MC and best-response verified; at $\eta=1.5$ monoculture, $N=2\to 100$ lifts $\Pi_{\rm MM}$
     $0.399 \to 0.623$, limit $0.632$, capping $R^2$ at $52.8\%$, limit $53.3\%$).
  5. *Active-tilt covariance (`eq:w_phi`, Chen-Sialm-Xu):* verified $(w_{\rm AI}-m)^\top\Sigma(w_H-m) = -\bar\tau^2\phi(1-\phi)\dual{e_{\rm SI}-e_H}^2 < 0$.

## 33. Diversity welfare fix, noisy-REE price learning, and funding cap (2026-12-22)

- **Motivation:** Three targeted upgrades to the monograph: (1) fix the social-welfare objective and
  exclusive-pooler price impact in `prop:diversity`; (2) clarify price learning in `thm:clearing`
  (`rem:price_learning`) and solve the exact CARA-Gaussian noisy REE counterpart of `prop:phase`(iii);
  and (3) derive the model-free one-round and multi-round caps on trading profits available to fund
  costly evidence (`rem:funding_cap` in `sec:kyle`, bridged to `sec:private` and Open Problem 3).
- **Repeat:** `python3 code/superintelligence/check_upgrades.py` (output
  `data/superintelligence/results/upgrades.txt`) and `python3 code/superintelligence/check_monograph.py`
  (updated `check_model_diversity()`). NumPy only.
- **Verified results:**
  1. *Model diversity (`prop:diversity`, `sec4_portfolio.tex`):* Under universal pooling ($F=0$),
     every client's portfolio $w_i$ is invariant to $K$, so $\E[\bar U]$ is invariant to $K$
     (verified 200k MC in 3-asset heterogeneous markets) while $\E[L]=\tfrac{\bar\tau}{2}(c_\Sigma+\psi_\Sigma/K)$
     is a private oracle benchmark rather than a social portfolio loss. Maximizing true social
     welfare $\E[\bar U]-\tfrac{1}{2}\alpha_{\rm real}\E[\dual{\bar e}^2]-K c_M$ gives
     $K^{\rm soc}=\max\{1,\sqrt{\alpha_{\rm real}\psi_\Sigma/(2 c_M)}\}$ (dropping $\bar\tau$),
     so non-rival licensing under-provides when $\alpha_{\rm real}>\bar\tau$ and over-provides when
     $\alpha_{\rm real}<\bar\tau$ (at $\alpha_{\rm real}=0$, $K^{\rm soc}=1<K^{\rm lic}=5$, wasting
     $2.00$ bp/yr while charging up to $9.03$ bp/yr for zero gain in $\E[\bar U]$). An exclusive
     pooler with risk-tolerance share $\omega_i=s_i\tau_i/\bar\tau$ internalizes clearing price
     impact, giving $K^{\rm priv}(s_i)=\max\{1,\sqrt{s_i\tau_i(1-\omega_i^2)\psi_\Sigma/(2 c_M)}\}$
     (verified by 200k MC). Baseline ($\rho_c=0.50, \alpha_{\rm real}=1.5, c_M=0.5$ bp):
     $K^{\rm priv}(10\%)=1.49$ (int 2), $K^{\rm lic}=4.75$ (int 5), $K^{\rm soc}=8.23$ (int 8);
     under-provision cost $1.04$ bp/yr; shared-core real cost $\alpha_{\rm real}c_\Sigma/2=33.85$ bp/yr
     ($88.9\%$ of remaining consensus error at $K^{\rm soc}=8$); sensitivity $K^{\rm soc}=9$ ($\rho_c=0.35$)
     and $5$ ($\rho_c=0.80$).
  2. *Noisy-REE price learning (`rem:price_learning`, `sec:phase`, `app:ree_proof`):* Exact linear CARA-Gaussian noisy
     REE with shared AI signal ($\sigma_{\rm AI}^2$) vs independent legacy signals ($\sigma_H^2>\sigma_{\rm AI}^2$),
     $\nu=\sigma_{\rm AI}^2/\sigma_H^2$, $\xi=(\gamma^2\sigma_H^2\sigma_x^2)^{-1}$ (300k MC check of fixed
     point and 50,000-economy sweep): under pure-signal full REE (both read prices), full adoption
     occurs iff $\xi\le 1-\nu$ with $V_P(1)/V_P(0)=\nu(\xi+\nu)\le \nu<1$, and otherwise halts at the unique
     interior $\phi_{\rm eq}$ solving $\nu=(1-\phi^2\xi)/[1+\phi(1-\phi)\xi]^2$ with exact identity
     $V_P(\phi_{\rm eq})/V_P(0)=1-\phi_{\rm eq}^2\xi<1$ (max error $<10^{-15}$). Conversely, when AI
     reads prices but legacy does not (or bundled hedge tailoring/fees tip adoption to $\phi=1$),
     $V_P(1)>V_P(0)$ iff $\xi>(1-\nu^2)/\nu$ ($\gamma^2\sigma_x^2(\sigma_H^4-\sigma_{\rm AI}^4)<\sigma_{\rm AI}^2$):
     at $\sigma_H^2=0.09, \sigma_{\rm AI}^2=0.01, \gamma=2$ (normalized payoff units), threshold $\sigma_x<0.5590$ (at $\sigma_x=0.20$,
     full REE stops at $\phi_{\rm eq}=0.028$ cutting price-signal noise $5.6\%$, while tipped $\phi=1$ inflates
     price-signal noise $7.73\times$). Full proof placed in `app_proofs.tex` (`app:ree_proof`).
  3. *Model-free funding cap (`rem:funding_cap` in `sec:kyle`, `sec:private`, `app:coll_funding`):* 1-round Bessel bound
     $|\Pi_{\rm inf}|\le \sigma_x\sigma_\theta\sqrt{R^2(1-R^2)}\le \tfrac{1}{2}\sigma_x\sigma_\theta$
     verified across 20,000 non-Gaussian nonlinear markets (attained identically in $N$-trader perfect-signal
     Kyle); CARA-Gaussian REE spending bound $\tfrac{1}{2}\sigma_x\sigma_\theta\sqrt{R^2(1-R^2)}\le\tfrac{1}{4}\sigma_x\sigma_\theta$
     verified across 50,000 economies (Grossman-Stiglitz and Verrecchia); multi-round Cauchy-Schwarz
     bound $|\Pi_{\rm total}|\le \sigma_x\sigma_\theta\sqrt{R_K^2}\le \sigma_x\sigma_\theta$ verified
     against discrete $K$-period Kyle ($K=1\dots 1000$, converging to $R^2=1$ and $\Pi=\sigma_x\sigma_\theta$,
     Back 1992). Unit- and $R^2$-consistent comparison with `prop:q_dwl` ($\Pi_0=25, \phi_q=10, q=1$, permanent
     $e=1$ pp $\implies \sigma_\theta=25\%$): at $\sigma_x=10\%$, cap is $125$ bp (1-round, $R^2=0.5$) and
     $176.8$--$250$ bp (multi-round, $R^2=0.5$ to $1.0$) vs $15.6$ bp ($R^2=0.5$) to $31.25$ bp ($R^2=1.0$)
     linearized DWL avoided; matched-$R^2$ underpayment requires $\sigma_x<1.25\%$ (1-round at $R^2=0.5$ or
     multi-round at $R^2=1.0$) or $<0.88\%$ (multi-round at $R^2=0.5$). Full proofs placed in `app_collusion.tex`
     (`app:coll_funding`). New citations verified from PDFs/databases: `Verrecchia1982`,
     `AdmatiPfleiderer1991`, `Back1992`, `Breugem2026`.
- **Correction caught in editorial review (2026-12-22):** the initial `check_upgrades.py` compared the
  full-revelation ($R^2=1$) multi-round cap ($\sigma_x\sigma_\theta$) against half-revealed ($R^2=0.5$)
  DWL ($15.6$ bp) to get $0.625\%$; fixed to match $R^2$ consistently on both sides ($1.25\%$ at
  $R^2=1$, $0.88\%$ at $R^2=0.5$). Also centered $\tilde P = P - \E[\theta]$ in the Bessel proof and
  dropped the implicit $\E[c]=0$ assumption in `prop:diversity`'s proof.

## 34. Auxiliary scripts and documentation cleanup (2026-12-22)

- **Updated:** `check_diversity_calibration.py` and `data/superintelligence/results/diversity_calibration.txt`
  updated to the corrected `prop:diversity` social-welfare objective ($K^{\rm soc}=\sqrt{\alpha_{\rm real}\psi_\Sigma/(2c_M)}$),
  exclusive-pooler GE factor $\sqrt{1-\omega_i^2}$, baseline $\rho_c=50\%$, and pure-exchange waste; all
  current `sec4_portfolio.tex` numbers asserted.
- **Documentation & repo hygiene:** updated `README.md` with the complete `superintelligence` script table;
  refreshed the top `## What is still open` summary in this log; removed obsolete
  `code/superintelligence/drafts/check_monograph_rho05.patch` (already applied in entry 32 and superseded
  in entry 33); moved `tex/superintelligence/new_literature_notes.md` to
  `methods_paper/superintelligence_literature_notes.md` with a dated integration status banner.

## 35. Semi-intelligent participants (2026-12-23)

- **Question (CT):** What happens to market participants who only have a good but second-best
  system? How much do they lose, to whom, and could they tell? Before this entry the monograph
  treated them only as the legacy side of `prop:phase`.
- **Repeat:** `python3 code/superintelligence/check_semi_intelligent.py` (about 5 seconds).
- **Output:** `semi_intelligent.txt`, `fig_semi.dat`.
- **Place in the paper:** Section 4.7 (`sec:semi`: `prop:semi_bar`, `cor:semi_bar_N`, `fig:semi`,
  `tab:semi`); proofs and the price-learning version in Appendix E (`app_semi.tex`,
  `prop:app_semi_ree`).
- **Results:**
  1. *The bar:* a system beats the forecast-free portfolio (own hedge plus risk-scaled residual
     market) iff its error norm is below the consensus error norm:
     U_j - U_ff = (tau/2)(|e_bar|^2 - |e_j|^2). 3,000 random markets, max error 2e-15.
  2. *Constant gap, rotating incidence:* the gap to an exact system is tau kappa^2/2 at every phi
     (225 bp at kappa = 0.30, tau = 0.5). The AI premium falls as (1-phi)^2; the semi-intelligent
     loss rises to the whole gap. The transfer to AI clients peaks at phi = 1/2; beyond phi = 2/3
     most of the loss is uncompensated risk.
  3. *Fading evidence:* the information ratio of the tilt is -(1-phi) kappa: 55 years to |t| = 2 at
     phi = 0.10, 4,444 years at phi = 0.90.
  4. *The shared system can fall below the bar as well:* above it iff
     phi < (sigma_H^2/N - sigma_AI^2)/(sigma_H^2/N + sigma_AI^2), i.e. 0.80 at N = 1, 0.64 at N = 2,
     never from N = 9.
  5. *Self-aware investors who read prices:* the certainty-equivalent gap falls strictly in phi
     (502 -> 322 -> 155 bp in the example), confirmed by simulation at three values of phi.
- **Consequence for an existing result:** by (4), the shared system never beats the forecast-free
  portfolio anywhere in the paradox region of `cor:finite_N`. Full adoption in `prop:phase`(iii)
  therefore needs clients who choose among forecasting systems only, or a bundled benefit such as
  tailored hedges. Section 4.7 says so; the wording of Section 4.1 is unchanged.
- **Assumptions to keep in mind:** price-taking clients, common true covariance, no trading costs or
  short-sale limits; semi-intelligent clients in `prop:semi_bar` do not learn from prices.
- **Sources:** `Odean1998` Proposition 4 read in the journal version. `KacperczykNosalStevens2019`
  read in the February 2015 draft and `BondGarcia2022` in the September 2020 draft, so check both
  against the published versions. `DeSimoneEtAl2026` numbers checked in the arXiv HTML text.
  `MilgromStokey1982` is cited for its standard result; only the bibliographic data were checked.

## 36. The monoculture paradox when clients can index (2026-12-23)

- **Correction to entry 35:** its "Consequence for an existing result" was too strong. Indexing
  changes who adopts the shared system, not what happens to consensus pricing. The paradox survives.
- **Question:** Does `prop:phase`(iii) survive when clients can index as well as choose between
  legacy managers and the shared system?
- **Repeat:** `python3 code/superintelligence/check_semi_intelligent.py` (part F; the whole script
  now takes about 8 seconds).
- **Output:** `semi_intelligent.txt`, part F.
- **Place in the paper:** Section 4.1 (paragraph "When clients can also index"), Section 4.7
  (paragraph on the shared system), derivation in Appendix E.3 (`app:semi_index`).
- **Results:**
  1. Index holders own the market in aggregate, so the consensus error depends on active wealth only
     (2,000 random markets, index shares 0-99%, max error 2e-15).
  2. If clients switch gradually toward better options, legacy managers disappear at a constant rate
     relative to the shared system, and the consensus error tends to sigma_AI^2 whatever share is
     indexed. At N = 20 and shares 80/10/10 (legacy/AI/index) the market ends at 0/42/58 with a
     consensus loss of 25 bp, against 11.25 bp under legacy managers alone. All six starting points
     (N = 20 and 100) end at 25 bp, including one where the shared system ends with 5% of wealth.
  3. The shared system's shortfall against the index is at most (tau/2) sigma_AI^2 = 25 bp for any N,
     so a hedge gap above 5% volatility that only it closes restores full adoption (36 bp at 6%).
- **Open:** results 2 and 3 assume gradual, proportional switching. If all clients index at once,
  active wealth is zero and the model does not pin down the price error (Grossman-Stiglitz).

## 37. Correction: monoculture and collusion in Appendix D (2026-12-23)

- **What was wrong:** the second lesson after `prop:app_gp` compared a shared model in Regime M with
  distinct models in Regime P and called this "like for like". That changes the model and the
  monitoring at once. It also called the shared model in Regime M "the only regime" sustaining
  collusion at N = 2 or 9, which contradicts `tab:coll_summary`, and presented the fall in R^2 from
  66.5% to 59.5% as an effect of monoculture. It is the effect of collusion within the shared model.
- **Corrected reading (N = 5, 1 - delta = 1e-6):** at fixed monitoring a shared model raises g by about
  a fifth (P: 0.072 -> 0.088) or two fifths (M: 0.097 -> 0.137). Observing the model output raises g
  from 0.088 to 0.137 under a shared model. Only both together nearly double it (0.072 -> 0.137).
  At N = 2 only the shared model sustains collusion (P 0.018, M 0.041); at N = 9 only Regime M does
  (distinct 0.038, shared 0.065).
- **Unchanged:** script, output `kyle_greenporter.txt`, `tab:coll_summary`, `prop:app_gp`, and the
  Section 5 paragraph, which already requires that colluders observe the shared model's output.
