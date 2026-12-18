# New AI-in-finance working papers: lessons for the monograph

*Notes from 2026-12-18. No tex changes applied. Three changes are drafted in §6 as proposals (LOG entries 11–13, withdrawn in entry 14), plus a bib entry for Dou–Goldstein–Ji (LOG entry 17).*

- **Sources:** the 17 PDFs in `literature/superintelligence/new/` (full list at the end).
- **Basis:** abstracts, introductions and targeted passages, checked against the current tex. These are not full reads.
- **Tex references:** labels such as `prop:diversity` refer to the current tex files.
- **Corrections:** where a first pass in chat drew a wrong conclusion, a **Correction** line records the mistake so it isn't repeated.

---

## 1. Priorities

1. **Da–Nagel–Xiu.** *(Full read 2026-12-18; see §3A.)*
   - The projection and first term of `prop:apt_clock` are Ingersoll's (1984) Theorem 1 (confirmed against the original), so cite it and present the proposition as an application. The slogan of `sec:epistemic` is their Theorem 2 in general form; `prop:char_floor` is the shared-error version.
   - Add a sentence that detection is not correction. Dense and sparse unknown-direction rows and an S_OPT (exploitation) column are derived and scripted (draft Panel C).
2. **Raise the cross-model common-error share in `prop:diversity`.** *(Analysed 2026-12-18; see the action item in §3B.)*
   - `prop:diversity` assumes a common share of 20%. Kim et al.'s cross-model evidence points to roughly 35–65%, and higher among frontier models.
   - The 96% in `tab:kyle_2x2` is within-model correlation and needs no change. But its old "diverse" column assumed *zero* cross-model common error, which contradicts ρ = 0.5. **Fix drafted 2026-12-18, not applied** (§6): the columns would compare distinct and shared use of the same models at equal accuracy.
   - **Drafted 2026-12-18, not applied** (§6): ρ = 0.5 for `sec4_portfolio.tex` and `check_monograph.py`, plus `KimEtAl2025` for the bib. The analysis behind it (LOG entry 10) stands.
3. **Dou–Goldstein–Ji** is Kyle-specific evidence for the concentrated-monoculture cell of `tab:kyle_2x2`. Keep rational collusion separate from learning artifacts. *(Stages 1–2 done 2026-12-18. Under noisy monitoring, correlation raises sustainable collusion: it raises the rent per unit of temptation and the visibility of deviations, if the shared model's output is observable. Sustaining it needs very patient, high-frequency traders. See §3C.)*
4. **Maresca versus `thm:ai_transition`:** the two models sit at opposite ends of the participation assumption.
5. **Huang & You:**
   - It qualifies `prop:q_dwl`, and the sign runs opposite to what one might expect.
   - It is evidence from the transition for endogenous foresight H (open problems 3–4).
6. **Huang et al. (disagreement):** add a scope note. Human-directed queries create belief dispersion during the transition. This is not a revision of `sec:forces`.
7. **Chen–Sialm–Xu:** add a paragraph to `sec:id_summary` on what alpha comovement can and cannot detect.
8. **Brunnermeier:** his policy menu informs open problem 5.
9. **ChatGPT outages (Cheng–Lin–Zhao)** give a provider-level measure of deployment intensity for `app:perturb`.
10. **Korinek:** a numerical example of duration amplification in `sec:endo_gordon`.
11. **Citations to add** in `sec:lit` and the relevant sections:
    - Lopez-Lira–Tang
    - Meng–Chen
    - Koijen–Levy
    - Andrews–Farboodi
    - Chow–Halperin–Mazlish
    - Colliard–Foucault–Lovo
    - Goel et al.
    - Kim et al.

---

## 2. Method lessons from the review

- **Layer check.** First establish which layer of our architecture a finding speaks to: principal, adviser, manager or shared system. Only then call it supporting or counter-evidence.
- **Limited learners versus superintelligence.** Exploration failures and noisy feedback in Q-learning are features of today's learners. Separate them from mechanisms that survive superintelligence, such as rational tacit collusion.
- **Low-φ evidence.** Most of the empirical papers observe φ ≈ 0. They describe the starting point of the adoption path. They cannot test claims about φ → 1.
- **Do the algebra first.** Use the paper's own numbers, or derive the result, before claiming that an extension "strengthens" or "accelerates" one of our results.

---

## 3. Paper by paper

### A. Limits of predictability and detection

Relevant tex: `sec:ceiling`, `sec:epistemic`, `prop:char_floor`, `prop:apt_clock`, `tab:detection`.

#### Da, Nagel & Xiu (2024), *The Statistical Limit of Arbitrage* (NBER w33070)

*Full read 2026-12-18: main text, pp. 1–51 of the October 2024 version. The appendix with Propositions B1–B4 and Tables A1–A2 is not in our PDF.*

- **Model.**
  - Strict factor model r_t = α + βγ + βv_t + u_t with diagonal Σ_u.
  - Alphas are i.i.d. across assets, mean zero, independent of β, with variance that vanishes as N grows (Assumption 1). Idiosyncratic noise is Gaussian (Assumption 2).
  - One class of arbitrageurs learns alphas from T past returns and holds factor-neutral mean-variance portfolios. There is no disagreement, no shared-model choice and no price feedback inside the model.
- **Results.**
  - **Infeasible bound:** S⋆ = √(αᵀΣ_u⁻¹α), which they attribute to Ingersoll (1984). Their α is the projection with αᵀΣ_u⁻¹β = 0 (footnote 14).
  - **Theorem 2:** any factor-neutral strategy measurable with respect to an information set G has a Sharpe ratio of at most S(G) = √(α̃ᵀΣ_u⁻¹α̃), where α̃ = E[α | G]. Then E S(G)² ≤ E S⋆², with equality only if α̃ = α. A smaller information set gives a lower bound. The bound holds for every strategy, not a chosen class.
  - **Theorem 3 and Corollary 2:** the posterior mean comes from Tweedie's formula applied to each asset's t-ratio, and S_OPT² = N ∫ψ(a)² p(a) da.
  - **Corollary 3** (a fraction ρ of assets has alpha ±μ): S_OPT ≈ S⋆ if and only if √T μ/σ − √(2 log(1/ρ)) → ∞. Learning binds when the per-asset t-ratio stays below √(2 log(1/ρ)).
  - **Theorem 4:** a feasible empirical-Bayes algorithm attains S_OPT uniformly over DGPs, so the bound is sharp.
  - **Equilibrium reading (pp. 21, 26):** mispricing settles where the feasible Sharpe ratio is positive but bounded. The feasible Sharpe ratio, not S⋆, measures the compensation arbitrageurs require. This argument is informal; there is no equilibrium model.
- **Empirics** (US stocks, 1965–2020, 60-month windows).

| Test assets | OPT | CSR | BH | Lasso | Infeasible S⋆ (in-sample) |
|---|---|---|---|---|---|
| Individual stocks (27 characteristics as betas) | 0.82 | 0.70 | 0.65 | 0.62 | about 4.8 on average, up to 16 |
| Characteristic portfolios | 1.71 | 1.67 | 1.49 | 1.18 | above 20 |
| Portfolios, after publication only | 0.61 | 0.66 | 0.35 | 0.45 | about 5 in the early 1970s, rising later |

  - Statistical-arbitrage returns plateau after 2005, in line with the decline after 2004 in Chernov et al.
  - Only 7.58% of stock alpha t-ratios exceed 2 in absolute value. The cross-sectional R² is about 8%.
  - **Two inconsistencies in the paper.**
    - The introduction says feasible Sharpe ratios are "below 0.7". That fits the publication-adjusted portfolios, not the individual stocks (OPT 0.82).
    - The 4.81 average is attributed to the uncorrected estimator (their eq. 21). But "negative estimates truncated at 0" is possible only for the bias-corrected eq. (22). With about 2,800 stocks and 60 months, the N/T bias of eq. (21) alone is about 24 (annualized). So the 4.81 is most likely from eq. (22).
- **Against `prop:char_floor` (novelty risk: low for the result, high for the slogan).**
  - **Different object.** `prop:char_floor` gives the size of a *shared* posterior error about p cash-flow loadings: F = 0, E‖ē‖² = p/T under a diffuse prior, reset by structural breaks. DNX give the Sharpe ratio a learner can reach. They have no shared posterior, no disagreement result and no break.
  - **Same family.** DNX place themselves as the return-side sibling of Martin–Nagel's cash-flow learning, which is the basis of `prop:char_floor`.
  - **Complementary.** `prop:char_floor` covers estimation error *inside* a p-dimensional characteristic model. DNX's α is what lies *outside* it, the residual after characteristics-as-betas. That residual is not learned at rate p/T, and when it is weak and rare, no learner can exploit it. The full shared error is the within-model p/T plus an out-of-model residual whose exploitation DNX bound.
  - **The slogan is theirs in general form.** Theorem 2 already says that the information set, not the learner, bounds what any strategy can achieve. `sec:epistemic` should cite it as the general statement and present `prop:char_floor` as the structural, shared-error version.
  - **Quantitative support, with care.** On stocks, the best algorithm beats plain CSR by about 0.1 in Sharpe ratio (0.82 versus 0.70), while the gap to the infeasible ratio is about 4. Better algorithms help only up to S(G), and more data raises S(G). The infeasible figure is an in-sample estimate.
- **Against `prop:apt_clock` and `tab:detection` (novelty risk: high for the formula, low for the use).**
  - **The projection and the first term are Ingersoll's** (confirmed against the original; see the next entry). Our projection λ = (B_FᵀΨ_F⁻¹B_F)⁻¹B_FᵀΨ_F⁻¹e is his eq. (10), and the first term of eq:apt_kappa, Σ α_k²/ψ_k, is his factor-neutral squared Sharpe ratio v'Ω⁻¹v (eq. 13), DNX's S⋆². The bounded second term plays the role of the factor Sharpe ratio (DNX eq. 15).
    - Not in Ingersoll: the exact finite-n factor term and its bound, and the reading as a detection clock.
    - Ingersoll (1984) is not in references.bib, and `sec3_pricing.tex` cites only Ross and Chamberlain–Rothschild here.
  - **Detection is not correction.** Panel A uses κ = S⋆, the infeasible ratio. DNX show this is what an econometrician can *detect* or estimate (GRS-type tests; their Proposition 1 estimator). What arbitrage can *exploit*, and so remove from prices, is bounded by S_OPT, which can be far smaller. Our text says how fast returns "reveal" z. It should add that revealing z is not removing it.
- **Unknown-direction rows: derived and scripted 2026-12-18** (LOG entry 15; not in the tex).
  - **Script and output:** `code/superintelligence/check_detection_unknown.py` writes `data/superintelligence/results/detection_unknown.txt`. It needs only NumPy (χ² and noncentral χ² are coded by hand and checked against tables and Monte Carlo).
  - **Setting.** As in Panel A: 1 pp per affected stock, 30% residual volatility, independent residuals, known covariance, calendar years. k of n stocks are affected (k = n is the dense case), with unknown location and signs. Per-stock statistics t_i = √T ē_i/σ ~ N(√T/30, 1) on affected stocks and N(0, 1) elsewhere. κ² = k/900.
  - **Tests.**
    - Known direction: Z ~ N(√T κ, 1), which reproduces Panel A.
    - Dense: χ² = Σ t_i² ~ χ²_n(Tκ²), a GRS-type test with known Σ. It is T times DNX's uncorrected S⋆² estimator, whose mean is κ² + n/T.
    - Sparse: max |t_i|.
  - **Conventions.**
    - A: E[stat] − null mean = 2 × null sd, as in Panel B. For the known direction this is E Z_T = 2, i.e. T = 4/κ², the Panel A column.
    - B (robustness): a 5%-size test rejects with probability 50%.
  - **Closed forms (convention A).**
    - χ²: T = 2√(2n)/κ², slower than the known-direction clock by √(n/2) for any k.
    - Dense (κ² = n/900): T = 1800√2/√n years, falling like n^(−1/2) instead of n^(−1).
    - Max test: no closed form. For a single stock, to leading order, T ≈ 2 log(n) × 900 years.
  - **Checks (all passed).**
    - Panel A reproduced (3,600 / 36 / 7.2 / 1.2 years).
    - χ² quantiles match tables to 1e−4.
    - Noncentral χ² power and the null moments of the max statistic match Monte Carlo.
    - At every computed horizon, simulated tests hit their target: within 0.03 of 2 null sd under A, and power within 0.004 of 0.5 under B.
  - **Results, convention A (years).**

| Affected stocks | n = 100 | n = 500 | n = 3,000 |
|---|---|---|---|
| All n, known direction (Panel A) | 36 | 7.2 | 1.2 |
| All n, unknown direction (χ²) | 255 | 114 | 46.5 |
| 10, known | 360 | 360 | 360 |
| 10, unknown (better of χ² and max) | 2,546 (χ²) | 4,958 (max) | 6,769 (max) |
| 1, known | 3,600 | 3,600 | 3,600 |
| 1, unknown (max) | 10,127 | 12,431 | 15,048 |

  - **Robustness, convention B.**
    - Known direction: 2,435 years (1 stock), 243 (10 stocks), 24.3 / 4.87 / 0.81 (all n).
    - Dense, unknown direction (χ²): 226 / 96.9 / 38.8 years.
    - 10 affected stocks: 2,261 / 4,847 / 6,871 years.
    - 1 affected stock: 10,457 / 13,123 / 16,132 years.
    - The ratios to the known-direction clock are somewhat larger than under A (9–48× dense), but the pattern is the same.
  - **Crossover.** The χ² test beats the max test once k reaches k* = 6 / 13 / 31 (A) or 5 / 10 / 23 (B) for n = 100 / 500 / 3,000. That is roughly half of √n, the usual dense–sparse boundary.
  - **What the numbers say.**
    - A dense shared error is still found within a human lifetime without knowing its direction, but 7–39 times more slowly. At n = 500 it takes 114 years instead of 7.2. Panel A's speed comes from knowing the direction.
    - For a sparse error, a larger universe *slows* detection: a single 1 pp error takes 10,100 years among 100 stocks and 15,000 among 3,000, against 3,600 if the stock is known.
    - The "better of" column assumes the outsider knows the regime. An adaptive test (higher criticism, Donoho–Jin 2004) or a Bonferroni combination costs a little more, so these horizons are slightly optimistic.
    - These are detection horizons. Exploitation (DNX's S_OPT) is not computed and remains open.
  - **Draft text for the tex** (not applied): "Without knowing the direction, an outsider must use an omnibus test. For an error spread over all n stocks, the χ² test needs 2√(2n)/κ² years, √(n/2) times the known-direction clock: 114 years rather than 7.2 at n = 500, and 46.5 rather than 1.2 at n = 3,000. For a sparse error the maximum t-statistic does better, yet a single mispriced stock hidden among 500 takes about 12,400 years rather than 3,600: searching more stocks makes a lone error harder to find." The table above would become Panel C of `tab:detection`. Cite GRS / Pesaran–Yamagata for the χ² test and Donoho–Jin for sparse detection.
  - **Exploitation column: computed 2026-12-18** (LOG entry 16; same script and output file).
    - **Formula (DNX Corollary 2, three-point prior).** A share ρ = k/n of stocks carries ±c (c = 1/30), θ = √T·c. The posterior mean is c·g(z) with g(z) = ρe^(−θ²/2) sinh(θz) / [(1−ρ) + ρe^(−θ²/2) cosh(θz)], and S_OPT/κ = √(E[g²]/ρ). For a dense error, g = tanh(θz).
    - **Assumptions.** The learner knows the prior (ρ, c) but not which stocks or signs; DNX Theorem 4 says an empirical-Bayes rule attains this asymptotically. The prior is Bernoulli with ρ = k/n rather than exactly k. There is one learner and no price feedback.
    - **Checks (passed).** As θ → 0 the dense ratio tends to θ, and it tends to 1 for large θ. Monte Carlo confirms the tower identity and the realized out-of-sample Sharpe: within 0.2% for dense errors, and 2% below the formula at k = 10 of 500, a finite-n effect.

| Affected stocks, universe n | κ | S_OPT/κ at T = 50 | Detection, conv. A (years) | S_OPT/κ at detection | Years to 50% of κ | Years to 90% of κ |
|---|---|---|---|---|---|---|
| 1 of 100 | 0.033 | 0.024 | 10,127 | 0.73 | 5,781 | 16,931 |
| 1 of 500 | 0.033 | 0.011 | 12,431 | 0.71 | 8,190 | 20,482 |
| 1 of 3,000 | 0.033 | 0.004 | 15,048 | 0.69 | 10,916 | 24,353 |
| 10 of 100 | 0.105 | 0.074 | 2,546 | 0.52 | 2,386 | 11,513 |
| 10 of 500 | 0.105 | 0.033 | 4,958 | 0.52 | 4,754 | 15,364 |
| 10 of 3,000 | 0.105 | 0.014 | 6,769 | 0.46 | 7,421 | 19,365 |
| all 100 | 0.333 | 0.230 | 255 | 0.48 | 289 | 2,079 |
| all 500 | 0.745 | 0.230 | 114 | 0.34 | 289 | 2,079 |
| all 3,000 | 1.826 | 0.230 | 46.5 | 0.22 | 289 | 2,079 |

    - **What it says.**
      - **Dense error:** the exploitable share depends only on T. It is 23% of κ after 50 years, half after 289 years and 90% after 2,079 years, whatever n is. A larger universe speeds detection (255 → 114 → 46.5 years) but not correction: when the χ² test fires, only 48% / 34% / 22% of κ can be traded. Detection outruns correction as n grows.
      - **Sparse error:** after 50 years a learner captures 0.4–7% of κ. When the error is finally detected, about half to three-quarters of it can be traded. For sparse errors the hard part is finding them, and once found they can be exploited.
      - So DNX's "detection is not correction" bites mainly for dense errors.
    - **Draft text for the tex** (not applied): "Detection is not correction. A learner who must infer the direction from the same T years earns at most the feasible Sharpe ratio of \citet{DaNagelXiu2024}. For an error spread over all stocks, the feasible share of κ depends only on T: 23% after 50 years and half after 289 years, whatever n. A larger universe speeds detection but not correction: at n = 3,000 the χ² test fires after 46.5 years, when only 22% of κ can be exploited."
- **What it means for the monograph.**
  - **It supports** the claim that a superintelligent market using the same data leaves weak and rare mispricing in prices. This speaks to the shared-system layer.
  - **It does not speak to** φ, monoculture or disagreement. It has one class of arbitrageurs, factor-neutral strategies only, and no price feedback.
  - **Factor-loading error is different.** The factor part λ of a shared error is detected and exploited at factor speed. DNX's limit concerns the residual part only.
- **Actions.**
  - Cite DNX in `sec:epistemic` (Theorem 2 as the general information bound) and in `sec:lit`.
  - Cite Ingersoll (1984, Theorem 1) and DNX eq. (4) at `prop:apt_clock`, and present the proposition as an application (see the Ingersoll entry for wording).
  - Add one sentence after `tab:detection`: detection is not correction.
  - Dense and sparse rows and the S_OPT column: done (see above). Drafts go here and in `code/superintelligence/`, not in the tex.
- **Correction.** The first pass called this a "third reading" of Chernov et al. That reading is not new; it is already in the text.

#### Ingersoll (1984), *Some Results in the Theory of Arbitrage Pricing* (Journal of Finance 39(4), 1021–1039)

*Full read 2026-12-18, all 19 pages. Read to check what DNX attribute to him and what it means for `prop:apt_clock`.*

- **Setup.** Excess returns x − r1 = a + Bz + ε, with E(zz') = I and a residual covariance Ω that may be non-diagonal. Σ = Ω + BB'. His E(zz') = I normalization absorbs our Ω_F into B, so the two setups are equivalent.
- **Theorem 1 (pp. 1024–1025), the core of `prop:apt_clock`.**
  - **Projection** (eqs. 10–12): λ = (B'Ω⁻¹B)⁻¹B'Ω⁻¹a, pricing errors v = a − Bλ, so B'Ω⁻¹v = 0.
  - **Factor-neutral portfolio** (eq. 13): Ω⁻¹v(v'Ω⁻¹v)⁻¹ has expected excess return 1 and variance (v'Ω⁻¹v)⁻¹. Its squared Sharpe ratio is therefore v'Ω⁻¹v.
  - **No-arbitrage bound** (eq. 9): if there is no asymptotic arbitrage, v'Ω⁻¹v ≤ V < ∞ for all n.
  - **Sharpe reading** (p. 1025): the maximal Sharpe ratio of a set of assets is (a'Σ⁻¹a)^{1/2}. With factors extracted, (9) bounds the tradeoff between the expected return left unexplained by the factors and residual risk.
- **Theorem 2:** with correlated residuals, the diagonal-weighted bound v'D⁻¹v ≤ V still holds if the residual correlation matrix has bounded norm.
- **Theorems 3–5:** with a complete factor representation, the premiums are unique, well-diversified portfolios are priced exactly in the limit, and a multi-beta pricing interpretation holds.
- **Theorem 6 (pp. 1034–1036), measurement error.**
  - If B (and a) are observed with error, the same bound holds with an inflated residual covariance T = E[uu' + UU'] + Ω.
  - Ingersoll applies this both to statistical estimation and to "the difference between the true parameters and the parameters of an investor's own predictive density". So it restricts any investor's beliefs to imply no perceived arbitrage.
  - This has the same structure as DNX's Theorem 1, where the effective residual covariance is E(Σ_u | G) + Var(α | G). DNX cite Ingersoll only for S⋆, not for this.
- **Check against DNX: confirmed.**
  - DNX's S⋆ = √(αᵀΣ_u⁻¹α) is the squared-Sharpe quantity of Theorem 1 with a diagonal residual covariance.
  - Their footnote 14 correctly describes his α as the projection residual with α'Ω⁻¹B = 0.
  - Ingersoll does not call this Sharpe ratio the *maximum* over factor-neutral portfolios. It is, though, by a one-line argument: maximize (w'a)²/(w'Ωw) subject to B'w = 0.
- **Check against `prop:apt_clock` (eq:apt_kappa).**
  - **His:** our projection (Ψ_F diagonal in place of his Ω) and our first term Σ α_k²/ψ_k = v'Ω⁻¹v, together with its reading as the factor-neutral squared Sharpe ratio. So is the fact that κ = (eᵀΣ⁻¹e)^{1/2} is the maximal Sharpe ratio of the error.
  - **Not his:** he never writes a'Σ⁻¹a as residual part plus factor part. So the exact factor term λ'(Ω_F + (B_FᵀΨ_F⁻¹B_F)⁻¹)⁻¹λ and its n-free bound λ'Ω_F⁻¹λ are not in the paper. They follow from Woodbury in two lines, and the analogous split for traded factors is usually credited to Gibbons, Ross and Shanken (1989) (not checked here).
  - **Novelty verdict.** The projection and the first term are Ingersoll's Theorem 1. The exact finite-n factor term is a small step we can keep. The detection-clock reading (calendar time, `tab:detection`, the Samuelson dictum) is ours.
  - **Suggested wording:** attribute the projection and the residual term to Ingersoll (1984, Theorem 1) and present the proposition as the exact decomposition, read as a detection clock.
- **A point for the text around `tab:detection`.**
  - The dense rows of Panel A (1 pp on each of 500 or 3,000 stocks) have a residual Sharpe ratio growing like √n. Under Ingersoll's Theorem 1 that would be an asymptotic arbitrage for a trader who *knows* the direction.
  - The shared error can survive only because nobody knows the direction, which is the gap DNX formalize between S⋆ and S_OPT. One sentence could place z there: Ingersoll's bound binds traders who know α, DNX relax it for learners, and the shared error lives in the gap.
- **Actions.**
  - Add `Ingersoll1984` to references.bib and cite it at `prop:apt_clock` (Theorem 1, eqs. 9–13).
  - Optionally cite Theorem 6 in `sec:epistemic` as an early statement that perceived opportunities must be judged against residual risk plus estimation risk.

#### Meng & Chen (2026), *Published Return Predictors from Machine Learning to Large Language Models*

- **Finds.**
  - Covers 210 U.S. predictors through 2024.
  - The pooled post-publication decline is 47%.
  - There is no robust evidence of a larger decline recently.
  - At survey-based adoption levels, the recent sample has little statistical power.
- **For us.** It complements the McLean–Pontiff numbers already cited after `prop:sharpe_ceiling`: 26% out-of-sample and 58% post-publication decay. Short post-adoption samples cannot detect AI's effect on how fast predictors decay.
- **Action.** Cite next to McLean–Pontiff.
- **Correction.** This is *not* an illustration of our detection clock. It tests a different statistic: the effect of adoption on anomaly decay, not detection of a shared forecast error. The two share only the low-power problem.

#### Lopez-Lira & Tang (2025), *Can ChatGPT Forecast Stock Price Movements?*

- **Finds.**
  - Uses headlines published after the model's knowledge cutoff.
  - GPT-4 has a portfolio-day hit rate of about 90% for the initial reaction, which cannot be traded.
  - It predicts the subsequent drift, especially for small stocks and negative news.
  - Forecasting ability rises with model size.
  - Strategy returns decline as LLM adoption rises.
- **For us.**
  - This is evidence of an edge cancelling itself at early adoption. It fits the shrinking alpha-extraction term in `prop:phase`.
  - The hit rate on the initial reaction measures a contemporaneous fit. It carries the same high-φ caveat as Koijen–Levy below.
- **Action.** Cite in `sec:phase` and `sec:lit`. The first-pass reading holds.

#### Koijen & Levy (2026), *Assessing the Benefits of Optimized Agentic AI Systems for Asset Pricing* (NBER w35431)

- **Finds.**
  - They name two evaluation problems: look-ahead bias and reflexivity.
  - Their real-time benchmark explains *contemporaneous* returns around earnings announcements, using only information available at announcement time.
  - R² rises from 8% to about 20%.
  - The method produces mechanisms humans can read.
- **For us.**
  - Their "reflexivity" means that adoption erodes the patterns the AI exploits. A contemporaneous benchmark sidesteps that.
  - In *our* sense of reflexivity, AI reaction functions set prices. There the benchmark is exposed rather than protected:
    - At high φ, a model explains announcement returns partly because its users set them.
    - A shared error c sits inside the price.
    - So a high R² is consistent with Regime C_µ.
  - It cannot replace `app:score`, which archives forecasts beforehand and scores them against later realized returns. `app:panel` already restricts evaluation to targets after each model's training cutoff.
- **Possible use.** Track the R² of a model family over time. It is a confounded proxy for reaction-function overlap, which makes it relevant to `app:perturb`, not `app:score`.
- **Correction.** The first pass recommended adopting this design for `app:audit` and `app:score`. That was wrong.

### B. Monoculture, model markets and pooling

Relevant tex: `prop:phase`, `prop:diversity`, `tab:kyle_2x2`.

#### Kim, Garg, Peng & Garg (ICML 2025), *Correlated Errors in Large Language Models*

- **Finds.**
  - Studies more than 350 LLMs.
  - On HELM, pairs of models agree about 60% of the time when both are wrong. Random choice among wrong answers would give 1/3.
  - Shared provider and shared architecture drive the correlation.
  - Larger, more accurate models have highly correlated errors, even across providers and architectures.
  - Downstream, they examine LLM-as-judge bias and monoculture in hiring.
- **For us.**
  - Agreement conditional on both models being wrong does not follow mechanically from accuracy. It measures the common error component.
  - Cross-model error correlation is substantial, and it rises with accuracy.
  - Mapped to a shared-error share, the paper's numbers give:
    - 0.40 on HELM (agreement 0.600 against a random 1/3);
    - 0.34 on HuggingFace (0.423 against 0.127);
    - about 0.65 on RESUMES (mean residual correlation). That figure is an upper bound, because the human label noise is common to all residuals.
  - `prop:diversity` uses standard deviations of 0.5 pp for c and 1.0 pp for u_k, a 20% common share, below all of these. A ρ = 0.5 version is drafted in §6; see the calibration item below.
  - *Revised:* an earlier version of these notes said Kim et al. "support" the 96% in `tab:kyle_2x2`. That table's σ_c is the error of one shared model, so 96% is within-model correlation and needs no cross-model evidence.
- **Corrections.**
  - The LLM-as-judge point is irrelevant to us. `app:score` uses no judge.
  - The first-pass remark on the R² limit in `prop:kyle_mono` was a non sequitur. ρ_y includes the true signal s, and the N → ∞ limit has nothing to do with the link between accuracy and correlation.

#### Goel, Jagadeesan, Kearns, Pi & Roth (2026), *The AI Efficient Market Hypothesis* (arXiv 2612.11677)

- **Finds.**
  - The AI Efficient Market Hypothesis (AIEMH): within a per-query budget, simple ensembles should not beat the single-model cost–performance frontier.
  - If the AIEMH holds, three things follow:
    - **Voting ensembles:** jointly affordable models that match the frontier must confine their errors to a fraction of queries at most twice the frontier error rate, and they share a large "hard core" of difficult queries.
    - **Routing ensembles:** there are no specialists with large advantages on recognizable query categories.
    - **Verified selection:** systemic failure rates are high.
  - Five quarterly MMLU snapshots show small arbitrage gaps, concentrated errors, large hard cores and little specialization.
- **For us.**
  - No-arbitrage means pooling gains among *existing* models are already packaged into frontier products. That is our K^lic tier, where vendors capture the pooling surplus.
  - What remains is the common core c. `prop:diversity` already says no tier removes it.
  - The model market *does* reward a model that is right on the hard core, because such a model creates an ensemble arbitrage. So private incentives for hard-core diversity exist.
  - What the model market does not price is the asset-market externality α_real. The relevant policy margin is therefore the wedge between K^soc and K^lic.
  - Conceptual parallel: monoculture as a *consequence of efficiency* mirrors the monoculture paradox in `prop:phase`(iii).
- **Caveat.** MMLU has ground truth. In return forecasting, part of the "hard core" is irreducible noise, which is not a shared error in our sense.
- **Correction.** The first pass claimed that "competition removes diversity", that "pooling may be infeasible" and that "independent models exist only below the frontier". That misreads a conditional no-arbitrage result.

#### Action item: the common-error share in `prop:diversity` (analysed 2026-12-18)

- **No conflict with `tab:kyle_2x2`.** An earlier version of this item called it a "calibration conflict". It isn't one:
  - In `tab:kyle_2x2`, σ_c is the error of *one shared model* and σ_ε is manager noise on top of it. Its 96% is within-model correlation across users.
  - `prop:diversity` needs correlation across *distinct* models, which is what Kim et al. measure.
- **Script and records.**
  - Script: `code/superintelligence/check_diversity_calibration.py`.
  - Output: `data/superintelligence/results/diversity_calibration.txt`.
  - Log: entry 10 in `code/superintelligence/LOG.md`.
  - The script reproduces every number now printed in `sec4_portfolio.tex` (asserted). A Monte Carlo check (400,000 draws) matches the closed form within 0.3%.
- **Design.** Individual error variance is held at the current 1.25 pp² per stock, so individual accuracy is unchanged. Only the common share ρ = c_Σ/(c_Σ + ψ_Σ) varies.

| ρ | K = 10 cut in E‖ē‖² | Pooling gain, K = 2 / 5 / 10, τ = 0.5 (bp/yr) | K = 10, τ = 1 (bp/yr) | K^priv | K^lic | K^soc |
|---|---|---|---|---|---|---|
| 0.20 (old) | 72.0% | 9.03 / 14.44 / 16.25 | 32.50 | 1.90 (2) | 6.01 (6) | 12.02 (12) |
| 0.35 | 58.5% | 7.34 / 11.74 / 13.20 | 26.41 | 1.71 (2) | 5.42 (5) | 10.83 (11) |
| 0.50 | 45.0% | 5.64 / 9.03 / 10.16 | 20.31 | 1.50 (2) | 4.75 (5) | 9.50 (10) |
| 0.65 | 31.5% | 3.95 / 6.32 / 7.11 | 14.22 | 1.26 (1) | 3.97 (4) | 7.95 (8) |
| 0.80 | 18.0% | 2.26 / 3.61 / 4.06 | 8.12 | 1.00 (1) | 3.00 (3) | 6.01 (6) |

*K values are continuous optima, with the integer optimum in parentheses.*

| ρ | Cost of stopping at K^lic, not K^soc (bp/yr, continuous optima) | Cost of the common core, (τ̄ + α_real)c_Σ/2 (bp/yr) | Core share of remaining consensus error at K^soc |
|---|---|---|---|
| 0.20 | 3.00 | 18.06 | 75.0% |
| 0.50 | 2.38 | 45.14 | 90.9% |
| 0.80 | 1.50 | 72.22 | 96.0% |

- **What changes and what doesn't.**
  - The ordering K^priv ≤ K^lic ≤ K^soc holds for every ρ. The ratios K^soc/K^lic = 2 and K^lic/K^priv = √10 do not depend on ρ.
  - Levels scale with √(1 − ρ), and pooling gains scale with (1 − ρ).
  - The exclusive pooler hits the K = 1 corner from ρ = 0.65.
  - The cost of under-provision is small in every case, at a few bp/yr. The common core, which no K removes, dominates, and does so more as ρ rises.
  - At realistic ρ, the policy message shifts. The valuable diversity is diversity that *lowers ρ* (independent data and training), not more models of the same kind. This strengthens the sentence already in the proposition, "none removes the shared core error c_Σ".
- **Chosen 2026-12-18: ρ = 0.5** (c and u at 0.79 pp each). Drafted in §6, not applied.
  - The drafted paragraph after the proof of `prop:diversity` gives the new numbers and the Kim et al. evidence.
  - It adds the sensitivity at ρ = 35% and 80% and the welfare comparison: under-provision costs 2.0 bp/yr, the common core 45.1 bp/yr.
  - The tex quotes 2.0 bp/yr, from the integer optima K^lic = 5 and K^soc = 10. The table above shows 2.38 bp/yr, from the continuous optima.
  - The drafted `check_monograph.py` block produced all of these numbers. It was reverted with the tex (LOG entries 11 and 14).

#### Chen, Sialm & Xu (2026), *The Growth and Performance of Artificial Intelligence in Asset Management* (NBER w35273)

- **Finds.**
  - AI investing has grown since the early 2010s and is concentrated in hedge funds. AI funds are about 1% of funds.
  - AI hedge funds outperformed early, by about 50 bp/month before 2017.
  - That edge declined, even within early adopters and within advisers.
  - The average pairwise correlation of monthly alphas within an HFR strategy category is 0.021 for AI funds versus 0.124 for non-AI funds.
  - They interpret this as the Adaptive Markets Hypothesis, not as crowding.
- **For us.**
  - Alpha comovement *is* informative at low to intermediate φ. A shared residual error creates common active tilts, and those produce correlated alphas.
  - Their result therefore says that today's AI funds, which mostly use 2010s-era machine learning, are not a monoculture.
  - Alpha comovement cannot detect three things:
    - errors proportional to betas (the blind spot of `eq:capm_alpha`: z = eβ gives zero alpha on every stock);
    - uniform level errors (`sec:endo_gordon`, where wᵀ(e·1) = 0);
    - the φ → 1 limit, where active positions vanish.
  - **Why outperformance declined.**
    - In `prop:phase`, alpha-extraction variance is τ²(1−φ)²‖e_H − e_SI‖².
    - AI funds are about 1% of funds and mutually uncorrelated, so the decline cannot come from (1−φ).
    - It must come from ‖e_H − e_SI‖ shrinking: rivals' errors converge, for example because other quants adopt similar methods.
- **Actions.**
  - Add a paragraph to `sec:id_summary` on what alpha comovement can and cannot detect.
  - Cite in `sec:lit` as evidence on the low-φ starting point.
- **Correction.** The first pass called this counter-evidence and said alpha comovement "cannot detect a shared model". That was wrong.

### C. Strategic trading and liquidity

Relevant tex: `sec:kyle`, `prop:kyle_mono`, `tab:kyle_2x2`, `thm:risk_loop`.

#### Dou, Goldstein & Ji (2025), *AI-Powered Trading, Algorithmic Collusion, and Price Efficiency* (NBER w34054)

- **Setup.**
  - A repeated Kyle model with I ≥ 2 risk-neutral informed speculators. **Each knows v_t perfectly.**
  - Other participants: a noise trader, an information-insensitive investor and an inventory-averse market maker.
  - Simulations use Q-learning agents.
- **Two collusion mechanisms.**
  - **Price-trigger collusion.** A subgame-perfect equilibrium that needs high price informativeness: low noise-trading risk and a strong presence of information-insensitive investors.
  - **Over-pruning.** An experience-based equilibrium. A learning bias leaves off-path actions insufficiently revisited.
  - Both reduce liquidity and informativeness and raise mispricing.
  - Collusion capacity rises as I falls; they test I = 2 to 9.
- **For us.**
  - Identical information is the corner of `prop:kyle_mono` with σ_c = σ_ε = 0, so ρ_y = 1. Collusion is shown under *maximal* information overlap.
  - Our conjecture, which they do not study:
    - With shared signals, each colluder can predict the collusive price from its own signal, so deviations are easier to detect.
    - Independent errors add noise to that monitoring.
    - Monoculture therefore plausibly *facilitates* price-trigger collusion. **Revised 2026-12-18:** the static benchmark (stage 1) found opposing incentive and monitoring effects. The repeated game with noisy monitoring (stage 2) supports the conjecture, provided colluders can observe the shared model's output, and only for very patient (high-frequency) traders.
  - `tab:kyle_2x2` already flags tacit restraint in the concentrated-monoculture cell, citing Calvano et al. (2020), which studies Bertrand pricing. Dou et al. is the Kyle-specific evidence for that cell.
  - Collusion weakening as I rises fits our competitive row.
  - **Rational channel versus learning artifact.**
    - Over-pruning comes from too little exploration; a superintelligent learner would not do it.
    - Price-trigger collusion is the rational channel that survives superintelligence.
    - Contrast with `thm:risk_loop`: our self-confirming loop does not depend on poor exploration. It comes from estimating risk from returns the system itself moves.
- **Stage 1, static benchmark: computed 2026-12-18** (LOG entry 16; not in the tex).
  - **Script and output:** `code/superintelligence/check_kyle_collusion.py` writes `data/superintelligence/results/kyle_collusion.txt`.
  - **Model.** It is `prop:kyle_mono`'s model, not Dou et al.'s, which adds an information-insensitive investor and an inventory-averse market maker. Write m = (N−1)ρ_y, R = 1 + m, D = 2 + m.
    - **Nash:** λβ = a/D, as in the proposition.
    - **Tacit cartel:** each manager still trades on its own signal (no communication). The common β maximizes joint profit taking λ as given (no commitment, the Kyle-monopolist analogue), and λ is consistent with that β. So λβ = a/(2R) and λ_C = a√N σ_y/(2σ_u√R).
    - **Total informed profit** is λσ_u² in both cases.
    - **One-shot deviation** against the cartel at λ_C: λ_C β_d = aD/(4R).
  - **Closed forms.** With x = D/(2√R) ≥ 1:
    - π_N/π_C = 1/x and π_d/π_C = x².
    - Grim trigger under perfect monitoring is sustainable if and only if δ ≥ δ* = x(x+1)/(x²+x+1) = 1 − 1/(x²+x+1).
    - At ρ_y = 1, x = (N+1)/(2√N), the classic Kyle oligopoly-versus-monopoly ratio. At ρ = 0, x = 1, so collusion gains nothing. **Corrected after the literature check:** in `prop:kyle_mono`'s structure ρ_y ≥ a > 0, so ρ_y → 0 forces a → 0 (worthless signals). Collusion always gains something there. The zero-gain point is genuine only in a Foster–Viswanathan structure (see the literature check below).
    - **General form.** All closed forms hold for any exchangeable signals with Corr(y_i, y_j) = ρ and Cov(y_j, v) = b σ_y² (a → b). x ≥ 1, with equality only at ρ = 0. With negative correlation Nash traders under-trade relative to the cartel.
    - **The tacit cartel needs no communication.** Total cartel profit is (σ_u/2)·sd(E[v | all N signals]): symmetric own-signal trading replicates one informed monopolist who sees all N signals (asserted in the script).
    - **Everything depends on m only.** N managers with correlation ρ_y have the collusion incentives of N_eff = 1 + (N−1)ρ_y managers who share one signal.
  - **Checks (passed).**
    - The profit identities and the δ* formula.
    - Best responses (Nash, cartel, deviation) on a grid.
    - λ = Cov(s, Q)/Var(Q).
    - Monte Carlo profits (400,000 draws, four cases).
    - Nash R² reproduces `tab:kyle_2x2` (40.0%, 53.1%, and 54.9% for the draft column).
  - **Results (σ_s = σ_u = 1).**

| Signals | ρ_y | N | N_eff | Cartel/Nash profit x | Deviation gain π_d/π_C | δ* | R² Nash → cartel | Monitoring noise share |
|---|---|---|---|---|---|---|---|---|
| Independent errors (old diverse column) | 0.500 | 2 / 9 | 1.5 / 5.0 | 1.02 / 1.34 | 1.04 / 1.80 | 0.673 / 0.759 | 40.0→33.3 / 75.0→45.0% | 20 / 31% |
| Distinct models, ρ = 0.5 (draft column) | 0.893 | 2 / 9 | 1.9 / 8.1 | 1.05 / 1.60 | 1.11 / 2.57 | 0.683 / 0.807 | 54.9→41.9 / 78.1→43.9% | 5 / 9% |
| Shared model (monoculture column) | 0.992 | 2 / 9 | 2.0 / 8.9 | 1.06 / 1.66 | 1.12 / 2.76 | 0.686 / 0.816 | 53.1→39.8 / 71.9→40.0% | 0.4 / 0.7% |
| Identical information (Dou et al.) | 1.000 | 2 / 9 | 2 / 9 | 1.06 / 1.67 | 1.13 / 2.78 | 0.686 / 0.816 | 66.7→50.0 / 90.0→50.0% | 0% |

  - **What it says: a real tension.**
    - **The prize rises with ρ_y.** Gains from tacit collusion exist only through signal correlation. Monoculture raises them, and collusion cuts informativeness to about 40–50%.
    - **Under perfect monitoring, sustaining collusion gets harder as ρ_y rises.** δ* increases with x, because the one-shot deviation gain (x² − 1) grows faster than the loss from punishment (1 − 1/x). At ρ_y = 1, δ* rises with N, consistent with Dou et al.'s finding that collusion weakens as I grows.
    - **Monitoring works the other way.** Rivals' unpredictable orders make up 20–31% of a colluder's price noise with independent errors, 5–9% with distinct models and under 1% with a shared model.
    - Diversity therefore acts like *fewer rivals* for incentives but like *more noise trading* for monitoring. The net effect needs the imperfect-monitoring game. **Resolved in stage 2 below:** under noisy monitoring correlation helps on both margins that matter.
  - **Correction to the first-pass conjecture above.** "Monoculture plausibly facilitates price-trigger collusion" is not established by stage 1. Monoculture raises the prize and improves monitoring, but it raises the critical discount factor. (Stage 2 restores the conjecture for noisy monitoring, with the qualifiers stated there.)
  - **Literature check: done 2026-12-18** (both papers in `literature/superintelligence/check/`, read in full).
    - **Holden & Subrahmanyam (1992), JF 47(1).** Multi-period Kyle, M informed traders with *identical* information (each knows v).
      - The last auction is the one-period Nash: λ_N β_N Δt_N = 1/(M+1) (their eq. 10). This matches our λβ = a/D at a = ρ_y = 1.
      - The intro cites Admati–Pfleiderer (1988): one-period Nash traders choose larger quantities "than a monopolist (or collusive agents) would choose". So x = (N+1)/(2√N) at ρ_y = 1 is textbook.
      - **Matters for stage 2.** In a *finitely* repeated game with noisy prices, their Benoit–Krishna argument makes stage Nash in every auction the unique outcome, so collusion cannot be sustained. Their information is long-lived; ours is fresh each period. So stage 2 needs an infinite horizon or an uncertain end.
      - Nothing on correlated signals, tacit collusion, deviation incentives or monitoring.
    - **Foster & Viswanathan (1996), JF 51(4).** Multi-period Kyle with exchangeable correlated signals, v = sum of the signals (their numerical parameterization).
      - Their main finding: lower initial correlation reduces competition, and total informed profits can come close to the monopolist's (the "waiting game", driven by endogenous negative conditional correlation).
      - Their monopolist knows v. In one period that equals our tacit cartel exactly, because E[v | signals] = v in their structure. Script check, with their M = 3 cases (correlations 0, 0.18, −0.29): cartel profit 0.5 = monopolist; x = 1.000, 1.012, 1.091.
      - So in a Foster–Viswanathan structure with independent pieces, Nash = cartel = monopolist in one period.
      - They do not compute a tacit cartel, deviation profits, sustainability or monitoring.
    - **What is ours, and what is not.**
      - Not ours: one-period Nash with correlated signals (λβ = b/(2 + (N−1)ρ) follows from the first-order condition; likely in Vives' textbook treatment of Cournot with correlated signals, not checked), and the identical-information collusion ratio.
      - Ours as far as these two papers go: the deviation profit π_d/π_C = x², the critical discount factor δ* = 1 − 1/(x² + x + 1) and its dependence on N_eff alone, the cartel-equals-monopolist identity for general exchangeable signals, and the monitoring-noise decomposition.
      - The repeated-game collusion literature in Kyle markets (if any beyond Dou et al.) is not checked.
- **Stage 2, repeated game with noisy monitoring: computed 2026-12-18** (LOG entry 17; not in the tex).
  - **Script and output:** `code/superintelligence/check_kyle_greenporter.py` writes `data/superintelligence/results/kyle_greenporter.txt`.
  - **Game.**
    - Infinitely repeated, as Holden–Subrahmanyam's result requires. Each round has a fresh signal; the value is revealed at the end of the round. The market maker knows the phase and prices it correctly.
    - Collusive phase: all trade β ∈ [β_C, β_K]. Green–Porter public trigger: with anchor A and residual R = Q − NβA, punish if R·A > κ. This is the score statistic for "order flow ran ahead of the anchor". Punishment: Nash for T rounds, T = ∞ allowed.
    - Two monitoring regimes, by what colluders observe in common:
      - **P**, price and value: A = s.
      - **M**, also the shared model's output: A = s + c.

      M fits a shared model anyone can rerun after the fact; P fits distinct models whose common error stays hidden. With independent errors the two coincide. Triggers built on private signals (private monitoring) are not modelled.
    - The collusive β must be each manager's own best response to the trigger scheme. That is the Green–Porter first-order condition (marginal one-round gain = marginal punishment risk), solved for the threshold; global optimality over β′ is checked in both directions. The scheme (β, κ, T) maximizes the collusive value.
  - **Checks (passed).**
    - erfc approximation; quadrature, including deep tails (k up to 20).
    - Monte Carlo trigger probabilities in both regimes (10⁶ draws).
    - Value recursion against a simulated phase chain.
    - σ_u drops out (asserted).
    - The perfect-monitoring benchmark reproduces stage 1's δ*.
    - Closed forms of the decomposition below.
  - **First finding: a deviator is nearly invisible within one round.** Kyle orders are sized to hide in noise trading, so nothing is sustainable for 1 − δ ≥ 10⁻⁴ per round.
    - False alarms cap the deterrent at (π − π_N)/p₀ whatever δ is, so schemes need rare triggers (false-alarm rate about 3–7·10⁻⁶ per round, thresholds about 10 sd) and permanent Nash reversion.
    - The stage game is scale-invariant: if each round's signal and noise scale with its length, only δ per round matters. The patience needed is therefore a matter of trading frequency, which favours algorithms. At r = 5% a year, 1 − δ = 10⁻⁶ per round means rounds of a few minutes of trading time, if retraining or model replacement do not end the game sooner.
  - **Results: share g of the full-collusion gain captured, net of punishment** (0 = Nash, 1 = cartel; perfect monitoring gives g = 1 in every cell).

| Signals (regime) | N = 5, 1−δ = 10⁻⁵ | 10⁻⁶ | 10⁻⁷ | 10⁻⁸ | N = 9, 10⁻⁶ | N = 2, 10⁻⁶ |
|---|---|---|---|---|---|---|
| Independent errors (P = M) | 0 | 0 | 0 | 0.030 | 0 | 0 |
| Distinct models, ρ = 0.5 (P) | 0 | 0.072 | 0.168 | 0.250 | 0 | 0 |
| Distinct models, ρ = 0.5 (M) | 0 | 0.097 | 0.187 | 0.264 | 0.038 | 0 |
| Shared model (P) | 0 | 0.088 | 0.190 | 0.273 | 0 | 0.018 |
| Shared model (M) | 0.036 | 0.137 | 0.226 | 0.302 | 0.065 | 0.041 |
| Identical information | 0.038 | 0.140 | 0.229 | 0.304 | 0.067 | 0.044 |

  - **Why: two ratios near the Nash point, both in closed form (asserted).** Write m = (N−1)ρ_y.
    - **Temptation per unit of rent** (scale-free) = 2 + 4/m. It falls with correlation: the rent from slight collusion is first order in m.
    - **Detectability** of a unit relative deviation:
      - regime M: √((1+σ_c²)/(N(σ_y²+σ_ε²)));
      - regime P: 1/√(N(σ_y²+Nσ_c²+σ_ε²)).

      Idiosyncratic errors always hurt. A hidden common error hurts in P, increasingly with N.
    - Their ratio ranks the cases. At N = 5 it is 15.5 for independent errors, 9.9 for distinct models (P), 6.8 for a shared model (M) and 6.7 for identical information.
  - **What it says.**
    - **Under noisy monitoring the stage-1 tension resolves in favour of the conjecture.** Correlation helps on both margins that matter, rent per unit of temptation and detectability. Stage 1's opposite effect (δ* rising with ρ_y) concerns *full* collusion under *perfect* monitoring, which noisy monitoring never approaches: g stays at or below 0.30.
    - **Like for like** (shared model in M against distinct models in P), monoculture sustains roughly twice the collusion at N = 5. At N = 2 and N = 9 it is the only one of the two that sustains any at 1 − δ = 10⁻⁶.
    - **The qualifier.** Monoculture helps monitoring only if colluders can see the shared model's output. If its common error is hidden (P), it adds noise that grows with N, and at N = 9 the shared model is no better than distinct models.
    - **N is non-monotone.** Temptation per rent falls with N, while detectability falls like 1/√N, so collusion is easiest at intermediate N (5 here). Dou et al. find collusion weakening in I. That matches our N = 5 → 9 step, not N = 2 → 5, where the prize is small (x = 1.06).
    - **Price informativeness on the collusive path** falls by 1–9 percentage points. Examples: shared model N = 5 (M) 66.5% → 59.5%; identical information N = 5 83.3% → 74.4%. With T = ∞ collusion ends for good at the first false alarm, after about 1/p₀ ≈ 3–4·10⁵ rounds on average.
  - **Limits.**
    - Lower bound on collusion: single-round triggers and Nash reversion only. Review strategies that pool rounds (Abreu–Milgrom–Pearce 1991) or stick-and-carrot penal codes (Abreu–Pearce–Stacchetti 1986) sustain more. The ranking across cases should survive, since both ratios favour correlation, but that is not shown.
    - Private monitoring is not modelled. With distinct models each colluder's residual differs, so a common trigger is itself harder to agree on. That probably strengthens the case for monoculture, but is not shown.
    - No information-insensitive investor or inventory-averse market maker (Dou et al.'s ingredients). In our model noise-trading volume alone does not make monitoring harder (σ_u drops out).
  - **Draft sentence for `sec:kyle`** (not applied): "Monoculture also eases tacit collusion. In a repeated version of the model with noisy public monitoring, the share of the collusive gain that trigger strategies can sustain rises with signal correlation, because correlation raises both the rent from collusion relative to the temptation to deviate and the visibility of a deviation, provided colluders can observe the shared model's output. Such collusion needs very patient traders, which at high trading frequency means algorithms \citep{DouGoldsteinJi2025}." (Bib entry `DouGoldsteinJi2025` drafted in §6. `DouEtAl2026` in the bib is a different paper, Dou, Goldstein, Li & Yang, "The Limits of AI Trading".)
- **Action.** Cite in `tab:kyle_2x2` and `sec:kyle`, next to or instead of Calvano et al. Discuss the two channels separately.
- **Corrections.**
  - The first pass said monoculture *weakens* price-trigger collusion. That is backwards.
  - It proposed a new "learned restraint" axis, but tacit restraint is already in the table.
  - It called over-pruning "the same family" as `thm:risk_loop`. It is a contrast.

#### Colliard, Foucault & Lovo (2025), *Algorithmic Pricing and Liquidity in Securities Markets*

- **Finds.**
  - Q-learning market makers adapt to adverse selection but fail to learn competitive pricing.
  - The failure comes from limited experimentation and noisy feedback on whether undercutting pays.
  - Higher profit volatility leads to less competitive outcomes.
  - Rents are higher without adverse selection.
  - Spreads respond asymmetrically to symmetric cost shocks.
  - A finer tick size may reduce competitiveness.
- **For us.**
  - This is a result about limited learners during the transition.
  - `prop:kyle_mono` assumes a competitive market maker. Non-competitive AI market making is an open extension.
  - The clearing backbone (`thm:clearing`) has no market maker at all.
- **Action.** Cite as a limitation of the competitive-market-maker assumption, possibly with one sentence in `sec:kyle`.
- **Corrections.**
  - They do not study informativeness. The first-pass claim "raises λ_K, lowers informativeness" was an extrapolation.
  - The analogy between asymmetric spreads and our negative skewness is dropped. Their mechanism is greedy action selection, which is unrelated.

#### Brunnermeier (Jackson Hole 2026), *Artificial Intelligence and the Brave New World in Finance*

- **Finds.**
  - **"Asymmetric understanding":** AI agents learn how humans think, while humans cannot reliably anticipate AI agents.
  - As a result, prices become harder to read and central banks are put at a strategic disadvantage.
- **His policy menu.**
  - segmented markets that preserve a human fallback;
  - stricter, blunter rules;
  - central-bank communication shifting from transparency toward opacity (constructive ambiguity ends, and only genuine randomization stays robust);
  - stress tests that model the AI market structure explicitly;
  - mandated diversity of trading architectures to break the monoculture that makes collusion focal (citing Anand et al. 2025: Q-learning coordinates more than LLMs);
  - randomized clearing times and coarsened public feeds, to blur who deviated and delay retaliation;
  - human authorization above thresholds, with the problem of rubber-stamping;
  - no AI-based financial product released unless the supervisor commands a more capable one.
- **For us.**
  - The menu feeds open problem 5 (governance and the price of model diversity), especially architectural diversity, human-fallback venues and supervisor capability.
  - The link to our reaction Jacobian and identification wall is our interpretation, not his claim.
- **Corrections.**
  - There is no tension with disclosing φ. His opacity recommendation concerns central-bank communication, not disclosure of market structure.
  - "The aggregate reaction function cannot be inverted" was the first pass's wording, not his.

### D. The human layer and horizons

Relevant tex: `sec:forces`, `prop:foresight`, `prop:q_dwl`, open problems 3–4.

#### Huang, Shao, Song, Wang & Xue (2026), *Does Artificial Intelligence Reduce Investor Disagreement?* (arXiv 2612.15547)

- **Finds.**
  - Uses proprietary data on investors' conversations with generative AI, mainly retail investors.
  - Disagreement rises over the course of a conversation.
    - Within a topic, dispersion falls.
    - Across topics it rises: investors focus on different dimensions of the *same* firm.
  - Dispersion after AI use predicts abnormal trading volume; dispersion in the first round does not.
  - The tone of the AI's answers shapes users' beliefs and predicts returns. The tone of users' prompts does not.
  - Users persist with topics they have already started on, and later answers are not more informative.
  - In the U.S., disagreement after earnings announcements rose after ChatGPT, even as information asymmetry fell.
- **For us.**
  - Alignment in `sec:forces` means e_j − ē → 0 across *managers within a client*.
  - Within-topic convergence and the predictive tone of the AI's answers (a common component) fit epistemic compression.
  - The divergence comes from *human-directed attention*. We model that layer only through preferences and hedges (τ_i, h_i), not through beliefs.
  - This is a gap for the transition: humans choosing their queries are a source of belief dispersion across client types, and of trading volume.
- **Action.** Add a scope note in `sec:forces` or `sec:lit`. Do not revise the alignment claim.
- **Correction.** The first pass called this counter-evidence that required revising "falling disagreement". It also suggested query choice keeps manager errors dispersed even at φ = 1, which contradicts our setup: there, the delegated system solves the whole portfolio problem.

#### Huang & You (2026), *AI Adoption, Mutual Fund Short-Termism, and Real Investment*

- **Finds.**
  - The sample covers 2010–2023, mostly traditional machine learning.
  - AI adoption leads funds to acquire more short-term and less long-term fundamental information.
  - Prices become more informative about near-term earnings and less about long-term earnings.
  - The sensitivity of investment to Tobin's q falls.
  - Identification uses instrumental variables and quasi-experiments.
  - The authors read this as optimal allocation given AI's comparative advantage at short horizons, not as myopia.
  - Related work: Dessaint, Foucault & Frésard (2024) find a horizon effect of alternative data.
- **For us.**
  - The realized horizon is a choice that responds to relative costs. That is transition evidence for endogenous H (open problems 3–4).
  - The path to a long H may run through a short-horizon phase.
  - It is *not* evidence that H shrinks as capability grows.
  - `prop:q_dwl` assumes the firm invests fully on the market-implied q. If firms respond less to prices, a shared error misleads them less. That *limits* the deadweight loss, at the cost of losing price information.
  - So the paper qualifies `prop:q_dwl`, with the opposite sign to the first pass.
- **Action.** Add a note in `sec:foresight` and the open problems, and a caveat in the discussion of `prop:q_dwl`.
- **Correction.** The first pass said "H can shrink even as capability grows" and read the paper as support for `prop:q_dwl`. Both were overstated or of the wrong sign.

### E. The AI transition, interest rates and valuation

Relevant tex: `rem:eis`, `thm:endo_gordon`, `thm:ai_transition`, `sec:private`.

#### Maresca (2026), *AGI Could Lower Interest Rates*

- **Finds.**
  - A heterogeneous-agent model with limited capital-market participation, building on Moll et al. (2022).
  - Under transformative AI:
    - the risk-free rate falls from about 5.1% to near 0;
    - growth rises from 2% to over 11%;
    - the equity premium rises from 6% to over 20%.
  - The effect on yields is negative and muted at all maturities.
  - The paper warns against reading long yields as a signal of transformative-AI expectations.
- **For us.**
  - The equity discount rate minus growth is about 5.1 + 6 − 2 = 9.1 pp before and about 0 + 20 − 11 ≈ 9 pp after. The Gordon denominator is roughly unchanged, so divergence does not arrive sooner.
  - In `thm:endo_gordon`, e is a shared *error* in perceived growth. The yield papers concern true expected growth and risk, so they do not identify dr/de for a shared error.
  - **Real lesson:** participation sets the bounds of `thm:ai_transition`.
    - In our model, workers hold equity (wealth share s_W) and hedge displacement by overweighting AI capital. The AI multiple rises and c_A falls.
    - In Maresca, workers cannot hold equity. They save in bonds as a precaution, so r falls and the premium rises.
    - Partial participation would combine both channels.
  - Complementarity in `eq:ai_comp` is ∂²m_A/∂h_eff∂e = 2Δ/(2a₀ + Δ)², with a₀ = r + v(1+ρ)/(2τ̄) − g − e.
    - Endogenizing r through displacement moves a₀ both ways: r falls while the premium rises.
    - The sign of the effect on complementarity is therefore ambiguous.
- **Action.** Discuss participation as the key assumption of `thm:ai_transition`. A partial-participation extension is a candidate appendix.
- **Corrections.**
  - The proposed "case (d)" for `rem:eis` with earlier divergence was wrong.
  - "Strengthens complementarity" was never derived.

#### Andrews & Farboodi (2026), *Do Markets Believe in Transformative AI?*

- **Finds.**
  - Covers 30 frontier model releases from four labs, November 2022 to December 2025.
  - Long Treasury and TIPS yields fall around releases and stay lower for weeks.
  - The declines concentrate on releases that a crowdsourced forecast reads as good news about AI progress.
  - The tests are valid in small samples.
- **For us.**
  - Together with Chow et al. and Maresca, it shows that the sign of AI news on rates depends on the model.
  - Yields alone cannot separate optimistic from pessimistic readings, which parallels our identification-wall theme.
  - It makes contestable the premise in `rem:eis` that r rises with perceived growth (cases a–c). Read it together with Maresca on the premium.
- **Action.** Cite in `rem:eis` and `sec:ai_transition`.

#### Chow, Halperin & Mazlish (2026), *Transformative AI, Existential Risk, and Real Interest Rates*

- **Finds.**
  - Under the standard Euler-equation logic, transformative AI (high growth) or existential risk raises long real rates.
  - Across countries, higher growth expectations go with higher rates.
- **For us.** This is the standard benchmark behind the Ramsey rule in `rem:eis`. It contrasts with Andrews–Farboodi and Maresca.
- **Action.** Cite the three papers together.

#### Korinek (2025), *Valuing AGI* (and OpenAI's capital structure)

- **Finds.**
  - Values AGI using market-based discount rates.
  - A leading AGI lab is worth about $30.9tn at a 12% discount rate (p × v × V₀, baseline calibration) and $97.2tn at 8%.
  - Microsoft's capped stake would convert to less than 1%.
  - Also compares non-profit and for-profit valuation.
- **For us.**
  - The sensitivity to the discount rate is a numerical example of duration amplification in `sec:endo_gordon`.
  - AI capital is the long-duration stock A in `thm:ai_transition`.
  - The leading labs being mostly private bears on `sec:private`. That is our observation, not Korinek's claim.
- **Action.** Use as an illustration in `sec:endo_gordon` or `sec:ai_transition`.
- **Correction.** The first pass presented $30tn as the value of the leading labs together and called them "mostly held privately". The figure is per lab, and the privacy point is ours.

### F. Measuring adoption

Relevant tex: open problem 1, `app:perturb`.

#### Cheng, Lin & Zhao (2024), *Does Generative AI Facilitate Investor Trading? Evidence from ChatGPT Outages*

- **Finds.**
  - Eight ChatGPT outages during trading hours, February to August 2023, lasting 8 minutes to 4.5 hours (98 minutes on average).
  - Trading volume falls during outages, more for firms with fresh news.
  - Price impact, return variance and spreads also fall, consistent with less informed trading.
  - They build a firm-level measure of AI-assisted trading intensity from the volume drops.
  - That measure has a positive effect on long-run price informativeness.
- **For us.**
  - Outages measure real-time reliance on one consumer chatbot for processing news. They do not measure φ, the wealth share delegated to a shared model at portfolio horizons.
  - `app:perturb` notes that estimating φ needs deployment weights p_j as well as directional overlap. Outages give a market-side, provider-level measure of intensity.
  - The results also give empirical weight to concerns about concentration among AI providers.
- **Action.** Mention in `app:perturb` and open problem 1 as a complement, with these caveats.
- **Correction.** The first pass said outages "identify φ provider by provider". That was overstated.

---

## 4. Overview of first-pass corrections

| Paper | First-pass claim | Status |
|---|---|---|
| Maresca | New case (d) in `rem:eis`: falling r brings divergence sooner | Wrong. The premium rises, and c − g stays at about 9 pp |
| Maresca | Endogenous r strengthens complementarity in `thm:ai_transition` | Not derived; sign ambiguous |
| Brunnermeier | Tension with disclosing φ | Wrong. His opacity is about central-bank communication |
| Dou–Goldstein–Ji | Monoculture weakens price-trigger collusion | Backwards. Their traders share identical information |
| Dou–Goldstein–Ji | Add a "learned restraint" axis | Already in `tab:kyle_2x2` |
| Colliard–Foucault–Lovo | AI market maker raises λ_K and lowers informativeness | Not in the paper |
| Colliard–Foucault–Lovo | Asymmetric spreads resemble our negative skewness | Dropped |
| Kim et al. | Never score with a same-family LLM judge | Irrelevant; `app:score` has no judge |
| Kim et al. | Implication for the R² limit in `prop:kyle_mono` | Non sequitur |
| Goel et al. | Pooling infeasible; competition removes diversity | Misread. It corresponds to our K^lic tier |
| Chen–Sialm–Xu | Alpha comovement cannot detect a shared model | Wrong. It can at low to intermediate φ |
| Chen–Sialm–Xu | Decline fits (1−φ) in `prop:phase` | Wrong term. It must be ‖e_H − e_SI‖ |
| Koijen–Levy | Adopt the benchmark for `app:score` | Wrong. It is exposed to our kind of reflexivity |
| Huang et al. | Counter-evidence; revise "falling disagreement" | Overstated. It speaks to a different layer |
| Huang & You | H shrinks with capability; supports `prop:q_dwl` | Overstated, and the sign on `q_dwl` is opposite |
| Cheng–Lin–Zhao | Outages identify φ | Overstated |
| Korinek | $30tn for the labs together, mostly private | Misattributed |
| Meng–Chen | Illustrates the detection clock | Different statistic |
| Da–Nagel–Xiu | "Third reading" of Chernov et al. | Not new. Its real value is positioning and the unknown-direction row |

---

## 5. Open items

- [x] Read Da–Nagel–Xiu in full (main text; the appendix is not in our PDF).
- [x] Read Ingersoll (1984): his Theorem 1 contains our projection and the residual term of eq:apt_kappa; the exact factor term is not in his paper.
- [x] Derive and script the unknown-direction rows for `tab:detection`, dense and sparse (LOG entry 15; draft Panel C in §3A, not applied).
- [x] Compute an S_OPT (exploitation) column from DNX Corollary 2 (LOG entry 16).
- [x] Dou–Goldstein–Ji stage 1: static collusion benchmark (LOG entry 16).
- [x] Dou–Goldstein–Ji stage 2: repeated Kyle game with noisy public monitoring (LOG entry 17). Candidate appendix; open extensions: private monitoring, review strategies, Dou et al.'s market structure.
- [x] Literature check for the collusion benchmark (Holden–Subrahmanyam 1992, Foster–Viswanathan 1996): done.
- [x] Rerun the `prop:diversity` calibration with a sensitivity range in ρ, using a script (`check_diversity_calibration.py`, LOG entry 10).
- [x] Choose the baseline ρ for `prop:diversity`: ρ = 0.5.
- [ ] Apply the ρ = 0.5 draft to `sec4_portfolio.tex` and `check_monograph.py` (§6; drafted, not applied).
- [ ] Make `tab:kyle_2x2` consistent with ρ = 0.5 (§6; drafted, not applied).
- [x] Check the example after `prop:phase` and `cor:finite_N`. A paragraph is drafted in §6, not applied. With a common human share ρ_H, the paradox needs σ_H²[ρ_H + (1−ρ_H)/N] < σ_AI² < σ_H². In the figure's example it fails once ρ_H > 11% unless the shared system inherits the human core.
- [ ] Decide whether the intro and conclusion should qualify "destroys the wisdom of crowds" (holds for the errors that differ across people).
- [ ] Decide whether a partial-participation version of `thm:ai_transition` (bridging to Maresca) becomes an appendix.
- [ ] Read the full papers for the items we act on, especially Goel et al., Dou–Goldstein–Ji and Maresca. These notes rest on abstracts, introductions and targeted passages.

---

## 6. Proposed tex changes (drafted 2026-12-18, not applied)

These edits were made to the tex by mistake and then reverted. They are kept here as proposals only.

- Each block is a unified diff against commit `3abe268`. To apply one later, save the block to a file and run `git apply` on it.
- The matching generator code (ρ = 0.5 block, Kyle rows, common-human-error check) was reverted too. It must be restored together with the tex.

### `sec4_portfolio.tex`

Two separate changes. The hunk at line ~229 adds the paragraph "When humans share errors" (LOG entry 13). The hunks at lines ~577–586 rewrite the calibration paragraph after `prop:diversity` for ρ = 0.5 (LOG entry 11).

```diff
diff --git a/tex/superintelligence/sec4_portfolio.tex b/tex/superintelligence/sec4_portfolio.tex
index daa19c9..a374f74 100644
--- a/tex/superintelligence/sec4_portfolio.tex
+++ b/tex/superintelligence/sec4_portfolio.tex
@@ -226,6 +226,45 @@ portfolio decision loss} while \emph{worsening} the consensus pricing error
 \(\dual{\bar e(\phi)}^2\) from \(0\) to \(\sigma_{\rm AI}^2\) as common bias
 replaces diversifying idiosyncratic errors.
 
+\paragraph{When humans share errors.} \Cref{prop:phase}(iii) and
+\Cref{cor:finite_N} let legacy errors cancel in aggregation. Survey evidence
+suggests that they do not cancel fully: return expectations from six different
+sources are highly correlated with each other and extrapolative
+\citep{GreenwoodShleifer2014}. Write the errors of the \(N\) equal legacy
+managers of \Cref{cor:finite_N} as \(e_j=e_c+u_j\), with a common part of
+expected squared norm \(\rho_H\sigma_H^2\) and uncorrelated idiosyncratic parts
+of \((1-\rho_H)\sigma_H^2\). The private gain is unchanged, since it depends
+only on each manager's own expected error \(\sigma_H^2\). The consensus error at
+\(\phi=0\) rises to \(\E[\dual{e_H}^2]=\sigma_H^2[\rho_H+(1-\rho_H)/N]\), and at
+\(\phi=1\) it is still \(\sigma_{\rm AI}^2\). Full adoption therefore worsens
+expected consensus error if and only if
+\[
+  \sigma_H^2\Big[\rho_H+\frac{1-\rho_H}{N}\Big]<\sigma_{\rm AI}^2<\sigma_H^2,
+\]
+which reduces to \Cref{cor:finite_N} at \(\rho_H=0\). Whether this holds
+depends on how the shared system's error relates to the human core.
+\begin{itemize}[leftmargin=*,itemsep=1pt]
+  \item \emph{Independent error.} If \(e_{\rm SI}\) is uncorrelated with
+    \(e_c\), nothing ties \(\sigma_{\rm AI}^2\) to the core, and a system much
+    more accurate than individual humans can be more accurate than their common
+    bias. In the example of \Cref{fig:phase_transition}(b)
+    (\(\sigma_{\rm AI}^2/\sigma_H^2=1/9\), large crowd), the paradox fails once
+    \(\rho_H>11\%\); at \(\rho_H=25\%\), full adoption cuts the consensus loss
+    from \(56.3\) to \(25\)~bp. The shared system then corrects the crowd's
+    common bias rather than destroying its wisdom.
+  \item \emph{Inherited core.} If the shared system learns the human core,
+    \(e_{\rm SI}=e_c+a\) with \(a\) uncorrelated with the human errors, then
+    \(\E[\dual{\bar e(\phi)}^2]=\rho_H\sigma_H^2+(1-\phi)^2(1-\rho_H)\sigma_H^2/N
+    +\phi^2\E[\dual{a}^2]\). The core is a floor that adoption never moves, and
+    \Cref{cor:finite_N} holds verbatim for the parts beyond it: the paradox
+    arises if and only if
+    \((1-\rho_H)\sigma_H^2/N<\E[\dual{a}^2]<(1-\rho_H)\sigma_H^2\).
+\end{itemize}
+The monoculture paradox is therefore about the errors that differ across
+people. It survives a common human bias when the shared system inherits that
+bias, as a model trained on human-generated data may, but not when the
+system's own error is independent of the bias and smaller than it.
+
 \subsection{The four-regime identification wall and welfare decomposition}\label{sec:idwall}
 
 Fixing any snapshot (say \(\phi=1\) or a mix of managers), return to
@@ -574,18 +613,37 @@ respectively; without pooling, \(\E[\dual{e_k}^2]\) is independent of \(K\), so
 the marginal private benefit of a second equally accurate model is zero.
 \end{proof}
 
-In our baseline two-stock covariance with independent component standard
-deviations of \(0.5\)~pp for \(c\) and \(1.0\)~pp for \(u_k\)
-(\(\psi_\Sigma=0.007222\), \(c_\Sigma=0.001806\), \(\bar\tau=0.5\)), pooling
-\(K=10\) models cuts expected squared consensus error by \(72.0\%\) and delivers
-\(16.25\)~bp/year to a client (\(9.03\)~bp at \(K=2\), \(14.44\)~bp at \(K=5\);
-at \(\tau=1\) the \(K=10\) gain is \(32.5\)~bp). At a fixed annual
+In our baseline two-stock covariance, each model's drift error has a standard
+deviation of \(1.12\)~pp per stock, split equally between the common and the
+model-specific component (\(0.79\)~pp each), so the common component carries a
+share \(\rho=c_\Sigma/(c_\Sigma+\psi_\Sigma)=50\%\) of individual error variance
+(\(\psi_\Sigma=c_\Sigma=0.004514\), \(\bar\tau=0.5\)). Cross-model evidence
+disciplines this share: when two large language models both answer a HELM
+question wrongly, they choose the same wrong answer \(60\%\) of the time against
+\(1/3\) at random, a shared-error share of about \(0.40\) (about \(0.34\) on a
+larger leaderboard), and more accurate models make more correlated errors
+\citep{KimEtAl2025}, so frontier models sit above these averages. Pooling
+\(K=10\) models cuts expected squared consensus error by \(45.0\%\) and delivers
+\(10.16\)~bp/year to a client (\(5.64\)~bp at \(K=2\), \(9.03\)~bp at \(K=5\);
+at \(\tau=1\) the \(K=10\) gain is \(20.3\)~bp). At a fixed annual
 development cost of \(c_M=0.5\)~bp of aggregate wealth per model and
 \(\alpha_{\rm real}=1.5\), single-model assignment yields a natural monopoly
 (\(K^{\rm single}=1\)), an exclusive \(10\%\) wealth pool builds only
-\(K^{\rm priv}=2\) models (\(1.90\)), perfect non-rival licensing supports
-\(K^{\rm lic}=6\) (\(6.01\)), and the social optimum calls for
-\(K^{\rm soc}=12\) (\(12.02\)). Even perfect licensing cannot charge
+\(K^{\rm priv}=2\) models (\(1.50\)), perfect non-rival licensing supports
+\(K^{\rm lic}=5\) (\(4.75\)), and the social optimum calls for
+\(K^{\rm soc}=10\) (\(9.50\)). Holding individual error variance fixed, every
+optimum scales with \(\sqrt{1-\rho}\) and every pooling gain with \(1-\rho\):
+pooling ten models cuts the consensus error by \(58.5\%\) at \(\rho=35\%\)
+(\(K^{\rm soc}=11\)) but only by \(18.0\%\) at \(\rho=80\%\)
+(\(K^{\rm soc}=6\)), while the ordering
+\(K^{\rm priv}\le K^{\rm lic}\le K^{\rm soc}\) is unchanged. The shared core
+dominates the welfare stakes: stopping at \(K^{\rm lic}=5\) instead of
+\(K^{\rm soc}=10\) costs \(2.0\)~bp/year, whereas the core error that no number
+of models removes costs \((\bar\tau+\alpha_{\rm real})c_\Sigma/2=45.1\)~bp/year
+and makes up \(90.9\%\) of the consensus error left at \(K^{\rm soc}\). The
+diversity worth paying for therefore lowers \(\rho\) itself---through
+independent data, training, and architectures---rather than adding more models
+of the same kind. Even perfect licensing cannot charge
 non-clients for the cleaner prices that a diverse ecosystem supplies to firms
 and savers. On the policy side, \citet[Theorem~3.7]{BlanchetXieXu2026} study
 Pigouvian adoption charges with lump-sum rebates to curb crowding in a
```

### `sec5_reflexivity.tex`

`prop:kyle_mono`: one added sentence and one proof line. `tab:kyle_2x2`: new caption, "distinct models" column, new numbers. The paragraph after the table is rewritten (LOG entry 12).

```diff
diff --git a/tex/superintelligence/sec5_reflexivity.tex b/tex/superintelligence/sec5_reflexivity.tex
index 7bfbf0c..9e9d9fa 100644
--- a/tex/superintelligence/sec5_reflexivity.tex
+++ b/tex/superintelligence/sec5_reflexivity.tex
@@ -670,7 +670,12 @@ As \(N\to\infty\), \(R^2\to \sigma_s^2/(\sigma_s^2+\sigma_c^2)\) and
 arbitrarily weak \emph{independent} managers (\(\sigma_c=0\),
 \(\sigma_\varepsilon>0\), \(N\to\infty\)) achieves strictly higher price
 informativeness (\(R^2\to 1\)) than any market of arbitrarily smart
-\emph{monoculture} managers sharing \(\sigma_c\).
+\emph{monoculture} managers sharing \(\sigma_c\). More generally, because the
+limit depends on the common variance and not on \(\sigma_\varepsilon\), a
+competitive market whose managers share a common error of variance
+\(\sigma_x^2\) is more informative in the limit than one whose managers share
+\(\sigma_c^2\) if and only if \(\sigma_x^2<\sigma_c^2\), whatever their
+individual accuracies.
 \end{proposition}
 
 \begin{proof}
@@ -689,18 +694,25 @@ and \(\E[(s-P)Q]=0\) implies \(\Pi_{\rm inf}=\E[(s-P)(Q-u)]=\lambda_K\sigma_u^2\
 and off-diagonal \(\rho_y\sigma_y^2\), so
 \(A_v=\Lambda^{-1}\sigma_s^2\ones=a\ones/[2+(N-1)\rho_y]\),
 \(\beta_D=\sqrt{A_v^\top(\sigma_y^2 I_N)A_v}/\sigma_u=\lambda_K\), and
-\(\alpha=A_v/\beta_D=\beta_K\ones\).)
+\(\alpha=A_v/\beta_D=\beta_K\ones\).) Letting \(N\to\infty\) in
+\eqref{eq:kyle_r2} gives \(R^2\to\sigma_s^2/(\sigma_s^2+\sigma_c^2)\), which
+does not involve \(\sigma_\varepsilon\); both comparisons follow.
 \end{proof}
 
 \begin{table}[htbp]
 \centering
 \caption{\textbf{The \(2\times 2\) market-structure synthesis: ownership
 concentration (\(N\)) versus model-layer concentration (\(\sigma_c,\phi\)).}
-Numerical entries evaluate \Cref{prop:kyle_mono} at \(\sigma_s=\sigma_u=1\),
-comparing \emph{diverse} noisy managers (\(\sigma_c=0\), \(\sigma_\varepsilon=1\),
-individual \(R^2=50.0\%\)) against \emph{monoculture} superintelligent managers
-(\(\sigma_c=0.5\), \(\sigma_\varepsilon=0.1\), individual \(R^2=79.4\%\)),
-alongside the \emph{manager-aware} echo amplification of \Cref{prop:echo} at
+Numerical entries evaluate \Cref{prop:kyle_mono} at \(\sigma_s=\sigma_u=1\)
+for the same pool of models used separately or jointly, so individual
+accuracy is equal (individual \(R^2=79.4\%\)). Each model's error has variance
+\(0.25\), half of it common across models (\(\rho=50\%\), as in
+\Cref{sec:diversity}), and each manager adds noise of variance \(0.01\):
+managers running \emph{distinct} models share only the cross-model core
+(\(\sigma_c^2=0.125\), \(\sigma_\varepsilon^2=0.135\)), while managers sharing
+\emph{one} model share its whole error (\(\sigma_c=0.5\),
+\(\sigma_\varepsilon=0.1\)). Also shown is
+the \emph{manager-aware} echo amplification of \Cref{prop:echo} at
 \(G=0.90\) (\(\alpha=G/N\); if a single model-aware provider with \(M=1\)
 corrects for all its users via \(\alpha=G\), the long-run multiplier stays at
 \(1+G=1.90\times\) regardless of \(N\)).}
@@ -709,19 +721,20 @@ corrects for all its users via \(\alpha=G\), the long-run multiplier stays at
 \renewcommand{\arraystretch}{1.15}
 \begin{tabularx}{\linewidth}{@{}L{0.20\linewidth}YY@{}}
 \toprule
-& \textbf{Diverse models} (\(\sigma_c=0,\;\sigma_\varepsilon=1\)) & \textbf{Shared monoculture} (\(\sigma_c=0.5,\;\sigma_\varepsilon=0.1\)) \\
+& \textbf{Distinct models} (\(\sigma_c^2=0.125,\;\sigma_\varepsilon^2=0.135\)) & \textbf{Shared monoculture} (\(\sigma_c=0.5,\;\sigma_\varepsilon=0.1\)) \\
 \midrule
 \textbf{Concentrated} (small \(N=2\)) &
-\textbf{Oligopoly with diversity.} Strategic restraint limits \(R^2=40.0\%\),
-\(\lambda_K=0.400\) (high rents). Low echo; low shared bias. &
+\textbf{Oligopoly with diversity.} Strategic restraint limits \(R^2=54.9\%\),
+\(\lambda_K=0.436\) (high rents). Low echo; shared bias limited to the
+cross-model core. &
 \textbf{Concentrated monoculture.} Despite \(79.4\%\) individual \(R^2\), price
 \(R^2=53.1\%\) (\(\lambda_K=0.421\)). Internalizes most of its echo
 (\(2.64\times\) under manager-level awareness), but faces highest risk of tacit
 restraint \citep{CalvanoEtAl2020}. \\[6pt]
 \textbf{Competitive} (large \(N=100\)) &
-\textbf{Wisdom of crowds.} Highest informativeness: \(R^2=97.1\%\)
-(\(\to 100\%\) as \(N\to\infty\)), \(\lambda_K=0.137\). Low echo; rents
-competed away. &
+\textbf{Wisdom of crowds.} Highest informativeness: \(R^2=87.8\%\)
+(\(\to 88.9\%\) as \(N\to\infty\), capped by the cross-model core),
+\(\lambda_K=0.099\). Low echo; rents competed away. &
 \textbf{Competitive monoculture.} Capped at \(R^2=79.2\%\) (\(\to 80.0\%\) as
 \(N\to\infty\)), \(\lambda_K=0.089\). Zero rents, yet \emph{maximum}
 uninternalized echo (\(9.26\times\) at \(G=0.90\) under manager-level awareness)
@@ -740,9 +753,17 @@ simultaneously \emph{destroys} self-awareness of the echo when correction occurs
 only at the manager layer (pushing the long-run shock multiplier from
 \(2.64\times\) to \(9.26\times\), whereas a single model-aware provider keeps it
 at \(1.90\times\)) while leaving \(R^2\)
-strictly below the \(97.1\%\) achieved by \(100\) far weaker, \emph{diverse}
-managers. Antitrust focused solely on manager-layer concentration \(N\) misses
-the system layer completely. (In parallel competitive and strategic
+strictly below the \(87.8\%\) that \(100\) managers reach with \emph{distinct}
+models of the same accuracy. Antitrust focused solely on manager-layer
+concentration \(N\) misses the system layer completely. Diversity helps only
+through the common error, not through individual accuracy: \(100\) far weaker
+managers (\(\sigma_\varepsilon=1\), individual \(R^2=50.0\%\)) reach
+\(R^2=97.1\%\) if their errors are fully independent, but only \(65.6\%\)---below
+competitive monoculture---if half of their error variance is common across
+models, as the evidence in \Cref{sec:diversity} suggests. By the limit
+comparison in \Cref{prop:kyle_mono}, they beat the shared smart model only if
+their common error variance stays below its \(0.25\) (a cross-model share below
+\(25\%\)). (In parallel competitive and strategic
 settings, \citealp[Lemma~2]{Park2026} shows that raising the common-error share
 at fixed individual error variance lowers price informativeness in a
 CARA--Gaussian noisy rational-expectations model, while
```

### `references.bib`

New entry `KimEtAl2025`, cited by the ρ = 0.5 paragraph.

```diff
diff --git a/tex/superintelligence/references.bib b/tex/superintelligence/references.bib
index ebbe0c4..eb1d478 100644
--- a/tex/superintelligence/references.bib
+++ b/tex/superintelligence/references.bib
@@ -1121,3 +1121,12 @@
   year         = {2026},
   doi          = {10.2139/ssrn.7664018}
 }
+
+@inproceedings{KimEtAl2025,
+  author = {Kim, Elliot and Garg, Avi and Peng, Kenny and Garg, Nikhil},
+  title = {Correlated Errors in Large Language Models},
+  booktitle = {Proceedings of the 42nd International Conference on Machine Learning},
+  series = {Proceedings of Machine Learning Research},
+  volume = {267},
+  year = {2025}
+}
```

New entry `DouGoldsteinJi2025`, cited by the stage-2 draft sentence for `sec:kyle` (§3C). Append to `references.bib`. Metadata from the PDF in `literature/superintelligence/new/` (authors, title, date July 14, 2025). The NBER number was checked on RePEc and SSRN, since the PDF does not print it. The style follows the bib's other NBER entries.

```bibtex
@misc{DouGoldsteinJi2025,
  author       = {Dou, Winston Wei and Goldstein, Itay and Ji, Yan},
  title        = {{AI}-Powered Trading, Algorithmic Collusion, and Price Efficiency},
  howpublished = {Working paper, July 14 (NBER Working Paper 34054)},
  year         = {2025},
  doi          = {10.3386/w34054}
}
```

Do not confuse it with `DouEtAl2026` (Dou, Goldstein, Li & Yang, *The Limits of AI Trading*), which is already in the bib.

## Sources (`literature/superintelligence/new/`)

- `Andrews - Do Markets Believe in Transformative AI 2026.pdf`
- `Brunnermeier - Artificial Intelligence and the Brave New World in Finance 2026.pdf`
- `Chen - The Growth and Performance of Artificial Intelligence in Asset Management 2026.pdf`
- `Cheng - Does Generative AI Facilitate Investor Trading 2024.pdf`
- `Chow - Transformative AI, existential risk, and real interest rates 2026.pdf`
- `Colliard - Algorithmic Pricing and Liquidity in Securities Markets 2025.pdf`
- `Da - The Statistical Limit of Arbitrage 2024.pdf`
- `Dou - AI-Powered Trading, Algorithmic Collusion, and Price Efficiency 2025.pdf`
- `Goel - The AI Efficient Market Hypothesis 2026.pdf`
- `Ingersoll - Some results in the theory of arbitrage pricing (1984).pdf` (added 2026-12-18)
- `Huang - AI Adoption, Mutual Fund Short-Termism, and Real Investment 2026.pdf`
- `Huang - Does Artificial Intelligence Reduce Investor Disagreement 2026.pdf`
- `Kim - Correlated Errors in Large Language Models (2025).pdf`
- `Koijen - Assessing the Benefits of Optimized Agentic AI Systems for Asset Pricing 2026.pdf`
- `Korinek - Valuing AGI 2025.pdf`
- `Lopez-Lira - Can ChatGPT Forecast Stock Price Movements 2025.pdf`
- `Maresca - AGI Could Lower Interest Rates 2026.pdf`
- `Meng - Published Return Predictors from Machine Learning to Large Language Models 2026.pdf`

Checked for the collusion benchmark (`literature/superintelligence/check/`, file names as downloaded):
- `j.1540-6261.1992.tb03985.x.pdf`: Holden & Subrahmanyam (1992), "Long-Lived Private Information and Imperfect Competition", JF 47(1).
- `j.1540-6261.1996.tb04075.x.pdf`: Foster & Viswanathan (1996), "Strategic Trading When Agents Forecast the Forecasts of Others", JF 51(4).
