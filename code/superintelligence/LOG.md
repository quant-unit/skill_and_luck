# Research log: superintelligence paper

One entry per experiment or analysis: the question, how to repeat it, the result, where the
paper uses it, and what went wrong. Add new entries at the end. Do not rewrite old ones; add a
dated correction instead. Outputs are in `data/superintelligence/results/`.

All runs: Python 3.11, NumPy, macOS. Random seeds are fixed in the scripts.

## What is still open

1. **Appendices A and B are first drafts (2026-12-16).** Their open questions are listed in
   Sections A.8 and B.10.
2. **Not checked:** whether the selection clock (Proposition B.3) explains the gap between
   Yan (2008, about 400 years) and Fedyk, Heyerdahl-Larsen and Walden (2013, about 25 years).
   Only the abstract of the latter was read.
3. **Sources read only from abstracts or bibliographic records:** Fedyk et al. (2013),
   Farboodi et al. (2022), Athanasoulis and Shiller (2000), Calvano et al. (2020),
   Bond, Edmans and Goldstein (2012), Vuolteenaho (2002), McLean and Pontiff (2016),
   Greenwood and Sammon (2025), van Binsbergen, Brandt and Koijen (2012), Cochrane (2011),
   Shleifer (1986), Lewellen and Shanken (2002), Greenwood and Shleifer (2014),
   Allen, Morris and Shin (2006), Jung and Shiller (2005), Ball and Mankiw (2007).
   Gabaix and Koijen (2021) only from the NBER page and summaries (multiplier about 5); no
   journal version was found. Campbell (1991), Campbell and Shiller (1988), Shiller (1981),
   Ross (1976) and Chamberlain and Rothschild (1983) are cited for standard results only.
   Hirshleifer (1971) was read on pp. 563-571 of a scan. Martin and Nagel (2022) was read in
   the abstract and the statements of Propositions 1, 2 and 4 (PDF in
   `literature/superintelligence/`).
4. **Proposition A.4 valuation effect** (Table A.2, Panel B) holds the cash rate and risk
   tolerance fixed. It is not a general-equilibrium result; see open question 2 of Section A.8.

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
