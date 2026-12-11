# Methods paper: brainstorming notes

Started December 2026, while converting `paper/main.tex` into a pure review article.

The review (`paper/main.tex`) now contains no new methods. Its Section 6 ("Open
Questions") states the questions that this paper could answer. The six research
designs that used to be in the review are kept word for word in
`archived_designs_from_review.tex`, together with their roadmap table and the old
conclusion. These notes record what was learned about those designs while revising
the review, plus new ideas. Nothing here has been checked as carefully as the review
has been.

---

## 1. Archived designs: status and known problems

### D1: Advantage-function / AIVAT decomposition of holdings-level returns
*Idea:* Split each portfolio decision into an agent term and a nature term, following
Pan & Schölkopf (2024, ICLR) and AIVAT (Burch et al. 2018). Use the nature term as a
control variate to reduce the standard error of skill estimates.

Problems found:
- **The reward is not deterministic.** Pan & Schölkopf define the reward as
  r(s_t, a_t), a function of state and action. In a portfolio, the realized return is
  part of nature's move. The return therefore has to be folded into the transition,
  with the state extended to include it, before their Theorem 1 applies. Check that
  the identification result survives this.
- **AIVAT needs known chance probabilities.** In poker the deck is known. In markets,
  nature's term has mean zero only if the model of conditional expected returns is
  correct, so the control variate's validity depends on an asset-pricing model. This
  is the central difficulty and should be stated up front.
- **The 30–60% target for standard-error reduction is unsupported.** It came from
  poker (Guo et al. 2022, >50%). After factor regressions remove the observable common
  shocks, the remaining variance is largely stock-specific, which is exactly what a
  stock picker claims to predict. Expect much less. Calibrate by simulation first (see
  §2.2).
- **Defining the decision as Δw (the trade) counts holding returns as luck.** Returns
  on positions carried over from earlier periods are attributed to nature even though
  keeping a position is a decision. Define the action as the whole portfolio weight
  vector, not the change in it.
- Merton (1980): sampling more often does not make mean estimates more precise. Any
  gain must come from information about decisions (holdings, trades), not from
  frequency alone.

### D2: High-frequency synchronized wild-block bootstrap with prepivoting
*Idea:* A daily-data bootstrap that keeps chronology and cross-fund correlation
(wild weights w_t shared across funds on the same date), with finite-T prepivoting,
break tests, and competing investable benchmarks.

Problems found:
- **Prepivoting is probably redundant.** Under a fixed-date wild bootstrap the
  studentized statistic is already close to pivotal, so prepivoting adds cost and little
  else. The "exact finite-sample null CDF" used for prepivoting is not known and would
  itself have to be bootstrapped (a double bootstrap).
- Use Mammen (two-point, skewness-matching) weights rather than Rademacher if residuals
  are skewed.
- Daily fund NAVs are stale (fair-value pricing, illiquid holdings). Use Dimson
  (lead–lag) betas, or the betas will be biased toward zero.
- Merton (1980) again: daily data sharpen betas and volatilities, not alphas.
- The cleanest first paper might be narrower: show the size and power of the paired
  cross-sectional bootstrap under realistic entry and exit, cross-correlation, and
  GARCH, against Harvey–Liu's (2022) Adjusted-FF and Thresholding-FF.

### D3: Overlap-controlled hierarchical model + leave-out AKM on manager careers
*Idea:* Korteweg–Sorensen-style overlap model for public-equity managers who run
several funds at once, combined with Kline–Saggio–Sølvsten leave-out AKM to separate
the manager from the fund family.

Problems:
- Few portfolio managers move between families, and team management is common, so
  the mover network may be too thin. Check the connected-set size early (Brookman–
  Thistle had 5.8% movers).
- Leave-out estimators give unbiased variance components, not precise individual
  effects. Frame results as variance shares.
- The outcome should be gross alpha or dollar value added, not pay.

### D4: Capacity, endogenous luck exposure, and revealed-skill commitments
*Idea:* Point-in-time nonlinear capacity, α^net(q) = a − B q^ζ − f; Gao–Jin–Yao luck
exposure estimated without look-ahead; costly actions (soft closures, co-investment,
active-ETF launches) as signals of skill.

Notes:
- **Inequality (re-derived December 2026, correct).** Value-maximizing size:
  a = (1+ζ) B q^ζ, so q* = [a/((1+ζ)B)]^{1/ζ}. Size at which net alpha is zero:
  q₀ = [(a−f)/B]^{1/ζ}. Then q₀ > q* exactly when f < ζa/(1+ζ). Example: a ≈ 1.7%
  (BGS 2022, large cap), ζ = 0.5 gives f < 0.57%. Meaning: if fees exceed this
  threshold, investors push the fund beyond its value-maximizing size before net alpha
  reaches zero.
- The capacity elasticity was renamed γ → ζ to avoid a clash with γ (discount factor,
  Pan–Schölkopf) and γ_i (skill, Korteweg–Sorensen). Keep ζ.
- Gao et al.'s full-sample a_i creates look-ahead, and their Table 7 and Table 11
  reverse sign. An out-of-sample version is a contribution in its own right.

### D5: Deduplicated ownership decompositions + "sailor vs. gambler" survival
*Idea:* Account for the same stocks held through overlapping vehicles; a
competing-risks survival model in which skill shows up as adaptation under stress
(Soto-Simeone et al. 2021), with stress regimes defined by volatility and dispersion.

Problems: few stress regimes means low power. Pre-register the regime definitions.

### D6: Archival attribution tests + incentivized framed-field experiments
*Idea:* Code self-serving attributions in N-CSR shareholder letters (Staw et al. 1983
did this for annual reports); within-fund manager-switch tests of identity effects on
flows; a real-stakes experiment on skill cues.

Problems:
- Coding mandates and attributions needs a pretest and inter-rater reliability.
- Experiments on identity effects risk deception; IRB constraints.
- In "doubly noisy" settings (success and failure both partly luck), the incentives
  themselves are noisy, which can weaken the experiment's power.

---

## 2. New ideas gathered while writing the review

1. **Bhootra et al. (2015) heteroskedasticity simulation.** Calibrate to the observed
   cross-sectional distribution of tracking errors, simulate zero-skill alphas with
   heterogeneous σ_i, and apply their GBD tests. Prediction: overdispersion in the
   top- and bottom-quartile tests and none at the median, which is the pattern they
   report. Then repeat with studentized alphas. Small and quick, and a good warm-up
   (possibly a short comment).
2. **D1 calibration simulation.** Build a simulated market where the true agent/nature
   split is known. Measure the variance reduction when (a) the expected-return model
   is correct and (b) it is misspecified to varying degrees. This answers the first
   open question in the review before any data work.
3. **Paradox of skill across investor tiers.** Compute the Gilbert–Wells l² (luck share)
   separately for retail funds, institutional funds, hedge funds, and over time. Does
   the luck share rise as the population becomes more skilled (Mauboussin's paradox of
   skill)?
4. **A two-stage local-FDR analysis.** Malladi's idea done properly: posterior
   probabilities P(α_i > 0 | data) as weights in a second-stage characterization of
   skilled funds (strategy, factor exposures), with a common benchmark.
5. **Cornell's luck correction, generalized.** Estimate σ_s from how cross-sectional
   dispersion changes across horizons (1, 3, 5, 10, 15 years), modeling survivorship
   explicitly instead of conditioning on survivors.
6. **Corrected Sharpe-ratio threshold tables.** Redo Benhamou et al.'s tables with Lo's
   δ applied in the correct direction and with deflation for selection. A short note,
   or an online appendix to the methods paper.
7. **Out-of-sample luck exposure.** Re-estimate Gao–Jin–Yao with expanding-window
   a_i and b_i, and measure how much of their rating results survive.

Mapping to the review's open questions (Section 6): power → ideas 2, D1, D2; panel
inference → D2, idea 4; defining skill → D4, idea 7; manager/team/family → D3;
state dependence → D5; attribution and equilibrium → D6, idea 3.

---

## 3. Verification to-dos carried over from the review

These are claims in the review that could not be checked against a source:

- [x] Harvey–Liu (2022) Thresholding-FF power: read off their Figure 10 (JF p. 1944).
      It is about 17–27% across percentiles (≈20% max, ≈27% 99.5th, ≈17% 90th), not
      16–22% as the draft said. Corrected in the review.
- [x] Huang–Asteriou–Pouliot (2020) JEBO volume and pages: CrossRef confirms
      176:166–187. (The PDF's own reference list cites a different 2019 JEBO paper by
      Huang–Pilbeam–Pouliot.)
- [x] Malladi (2020) Table 3 (an image, p. 34) checked: intercepts are Unskilled 0.522
      (t 7.78), Skilled 0.11 (t 1.30), Zero-alpha −0.28 (t −3.73); S&P coefficients
      are 5.21 and 1.83; MSCI coefficients are 8.27 and 16.85. These magnitudes fit a
      percent/decimal mismatch, but that remains an inference.
- [x] Cremers–Petajisto–Zitzewitz (2013), checked in `literature/originals/cremers2013.pdf`:
      Russell 2000 Carhart alpha −2.41%/yr (t −3.21, 1980–2005), about half in June–July.
      The review's claim of a significant alpha in the other ten months was overstated
      (August–May constant −0.106%/mo, t −1.65; insignificant in their modified
      models). Corrected.
- [x] Published versions read (in `literature/originals/`) for Cornell, Ercolani et al.,
      Barras–Scaillet–Wermers, Cuthbertson et al., Agyei-Ampomah et al., Gompers et al.,
      de Figueiredo–Rawley and Karelaia–Hogarth; marks removed, numbers corrected.
      Biggest changes: Gompers et al. and Karelaia–Hogarth (published samples and
      results differ from the working papers); Cuthbertson et al. (the Kalman analysis
      is in the published paper, labelled descriptive; only ranks 10 and 12 of the
      reported order statistics reject at 5%).
- [x] Second batch read in published form: Gilbert–Wells (2019), Brookman–Thistle
      (2013), Barras–Gagliardini–Scaillet (2022). All quoted numbers confirmed; one
      wording fix (Gilbert–Wells agree with Mauboussin except for the NFL). Found in
      passing: Gilbert–Wells' Table 5 repeats the Chess sample sizes for Seasons, and the
      √2 in their Gibbs step is also in the published version.
- [x] Huang–Asteriou–Pouliot (2020) published version: identical numbers; mark removed.
      Only Korteweg–Sorensen (2017) remains marked † (no published PDF available).
- [x] Bridge references read: Lo (2002) confirms the δ formula behind the Benhamou
      critique; Berk–van Binsbergen (2015) consistent. Kosowski et al. (2006) and
      Cuthbertson et al. report that bootstraps preserving residual correlation give
      almost identical results, so the review's "ignoring cross-sectional correlation
      inflates rejection rates" was wrong. Per Harvey–Liu (2022), the over-rejection
      comes from not resampling factor returns in the same months. Corrected.
- [x] Andrikogiannopoulou–Papakonstantinou (2019): only the abstract (RePEc) was read.
      It confirms 65% misclassification for ±2% alphas; the unverified λ* = 0.6 and
      |t| details were removed.
- [x] Barras–Scaillet–Wermers (2020) reply read (`literature/originals/barras2020_reply.pdf`).
      For a 2% alpha: 65% (AP) → 44% with adjusted parameters over 1975–2006; over
      1975–2018, 37% (original procedure) and 32% (their procedure); 28% with λ = 0.95.
      The review had merged these into one sample-period effect; corrected in three places.
      Useful for the methods paper: the reply derives misclassification probabilities
      in closed form from the t-distribution instead of simulating them.
- Lesson for the methods paper: published versions changed samples, numbers and even
  conclusions in 2 of 9 cases (Gompers, Karelaia). Cite and calibrate from published
  versions only.
- [x] Page ranges confirmed: Grinblatt–Titman 1989 (393–416) and 1993 (47–68),
      Henriksson–Merton 1981 (513–533) on RePEc; Staw et al. 1983 (582–600) on the
      JSTOR copy. Treynor–Mazuy (1966, HBR) and Mauboussin (2012, book) remain
      unchecked (not in CrossRef).
