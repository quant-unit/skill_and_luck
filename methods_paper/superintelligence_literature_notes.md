# New AI-in-finance working papers: lessons for the monograph

> **Status (2026-12-22): Archived — fully integrated.** All approved main-text items, citations, and Appendices C–D below were applied to `tex/superintelligence/` on 2026-12-20 (commits `17051a3`–`6feee51`). On 2026-12-22 (`LOG.md` entries 33–34), `prop:diversity` was further upgraded to separate oracle decision loss $L$ from aggregate social welfare $\E[\bar U]$ (superseding the `K_soc = 10` / `45.1 bp` numbers in §3B and §6 below; current baseline is $K^{\rm soc}=8$, $33.9$ bp core real cost, $88.9\%$ core share), and noisy-REE price learning (Appendix A.5) plus the secondary-market funding cap (Remark 5.7 / Appendix D.4) were added. Kept here in `methods_paper/` as an audit trail of primary-source readings.

*Original working-notes header from 2026-12-18 and 2026-12-19. **Start with the placement section below**: it says where each result goes. Draft sentences sit in each §3 entry under **Draft text**. §6 holds three diffs (LOG entries 11–13, withdrawn in entry 14) and bib drafts for Kim et al., Dou–Goldstein–Ji (LOG entry 17), Maresca (LOG entry 20), Basak–Cuoco (LOG entry 21), Huang–You (LOG entry 23), Goel et al. (LOG entry 24), Korinek (LOG entry 25), Chen–Sialm–Xu (LOG entry 26), Huang et al. (LOG entry 27), Cheng–Lin–Zhao (LOG entry 28) and Brunnermeier (LOG entry 29).*

- **Sources:** the 17 PDFs in `literature/superintelligence/new/` (full list at the end).
- **Basis:** entries marked *Full read* rest on the whole paper; the others on abstracts, introductions and targeted passages. All are checked against the current tex.
- **Tex references:** labels such as `prop:diversity` refer to the current tex files.
- **Corrections:** where a first pass in chat drew a wrong conclusion, a **Correction** line records the mistake so it isn't repeated.

---

## Placement: where each result goes (final check 2026-12-19)

**Approved by the author on 2026-12-19,** including the two new appendix files. Nothing is applied to the tex yet.

**Verdict on these notes.**
- **As an audit trail they are complete.** Every paper has an entry checked against the tex, every first-pass mistake is recorded (§4), and 12 scripts in `code/superintelligence/` back the new numbers.
- **As a to-do list they were hard to use.** The file runs to about 1,600 lines, draft sentences are spread over a dozen entries, and §1 ranks actions without saying where each result belongs.

This section makes that decision. The rest of the file is the evidence behind it.

*Checks 2026-12-19:*
- every tex label named below exists;
- the tex has not changed since commit `3abe268`;
- the three diffs in §6 still apply cleanly (`git apply --check`);
- the reverted generator code they need is saved as `code/superintelligence/drafts/check_monograph_rho05.patch`, which also applies cleanly.

**Rule.**
- **Main text** when a result changes a calibration number, the scope of a claim, or a citation the argument needs. Keep it to a sentence or a short paragraph.
- **Appendix** for our own derivations that a main-text claim rests on and that are too long for the main text. A new line of work gets its own appendix file; spinning it out is decided only at the end.
- **Notes only** for checks of a paper's claims, readings that change nothing in the tex, and low-relevance papers.

**1. Main text** (all drafted unless marked)

| # | Paper(s) | Result | Where | Draft |
|---|---|---|---|---|
| 1 | Kim; Goel | Baseline common-error share ρ = 0.5 instead of 0.2; frontier models near 0.8 as an optional clause | `prop:diversity` calibration paragraph; `check_monograph.py` | §6 diff, then the Kim revision, then the optional Goel addendum |
| 2 | Kim | "Diverse" column of `tab:kyle_2x2` consistent with ρ = 0.5 | `tab:kyle_2x2` | §6 diff |
| 3 | own (prompted by Kim) | With a common human error the paradox needs σ_H²[ρ_H + (1 − ρ_H)/N] < σ_AI² < σ_H² | after `prop:phase` | §6 diff |
| 4 | Da–Nagel–Xiu; Ingersoll | `prop:apt_clock` as an application of Ingersoll's Theorem 1; DNX Theorem 2 as the general bound; "detection is not correction"; unknown-direction rows and an exploitation column | `prop:apt_clock`, `sec:epistemic`, `tab:detection` (new Panel C) | §3A |
| 5 | Dou–Goldstein–Ji | Monoculture eases tacit collusion; keep rational collusion and learning artefacts apart | `sec:kyle`, `tab:kyle_2x2` | §3C |
| 6 | Colliard–Foucault–Lovo | Limitation: the market maker is competitive | `sec:kyle` | one sentence, not drafted |
| 7 | Chen–Sialm–Xu | Alpha comovement sees only a group's common departure from the consensus outside the factor span | `sec:id_summary` (optional `tab:id_wall` row) | §3B |
| 8 | Huang et al.; Huang & You; Cheng–Lin–Zhao | **Assistance versus delegation.** Alignment holds when the system forms the whole forecast; AI that assists humans can raise disagreement while improving accuracy | `sec:forces` scope note; optional qualifier at `sec3_pricing.tex:207`; optional remark after `prop:phase` | §3D. Recommended: one paragraph citing all three papers (not drafted; each entry has its sentence) |
| 9 | Huang & You | Partial reliance on prices caps the loss, so `eq:q_dwl` is an upper bound; evidence on endogenous H | after `prop:q_dwl`; open problem 4 | §3D |
| 10 | Maresca; Basak–Cuoco | Participation and traded versus anticipated displacement as key assumptions; `eq:ai_comp` holds at a fixed rate | `sec:ai_transition`; `rem:eis` case (b) | §3E |
| 11 | Brunnermeier | Open-problem-5 clause; scope sentence (our agents share one representation); optional validator sentence | `sec:conclusion`; `sec:lit`; after `prop:diversity` | §3C |
| 12 | Meng–Chen, Lopez-Lira–Tang, Andrews–Farboodi, Chow–Halperin–Mazlish, Koijen–Levy | Citations only | next to McLean–Pontiff (after `prop:sharpe_ceiling`); `sec:phase`; `rem:eis` and `sec:ai_transition`; `sec:lit` | Check each against the full paper first (first-pass entries) |
| 13 | own | Qualify "destroys the wisdom of crowds" (holds for errors that differ across people) | introduction, conclusion | Your decision (§5) |

Also recommended for `sec:lit`, not drafted: one paragraph grouping the empirical papers (Chen–Sialm–Xu, Lopez-Lira–Tang, Meng–Chen, Cheng–Lin–Zhao, Huang et al.) as evidence on the *start* of the adoption path, with φ near zero.

**2. Appendices**

| Paper(s) | Result | Placement | Why |
|---|---|---|---|
| Maresca (steps 1–2) | Partial participation: substitution lemma (τ̄ → s_Pτ̄), comparative statics, endogenous safe rate with an Epstein–Zin closure | **New appendix file** (for example `app_participation.tex`) | Our own derivation with two scripts; the `sec:ai_transition` remark rests on it. Verify Basak–Cuoco first. Step 3 (human wealth) stays open |
| Dou–Goldstein–Ji (stages 1–2) | Static collusion benchmark and repeated Kyle game with noisy public monitoring: a shared model raises sustainable collusion | **New appendix file** (for example `app_collusion.tex`) | Our own result; the `sec:kyle` sentence rests on it. It is a lower bound (single-round triggers, public monitoring) |
| Da–Nagel–Xiu | Unknown-direction detection (χ² and maximum-t tests) and the exploitation formula behind Panel C | `app_proofs.tex`, new subsection next to `app:proofs_misc` | Supports the table; too long for the main text |
| Kim; Goel | How ρ is read from cross-model data: from Kim's linear excess share to a latent ρ, and a latent-Gaussian fit to Goel's union and override counts | `app_proofs.tex`, short subsection, or a footnote | The 0.5 baseline and the 0.8 clause are *our* conversions, not numbers the papers report; the text must say how we got them |
| Cheng–Lin–Zhao; Brunnermeier; Koijen–Levy | Outages as a real-market removal experiment; the agent-based-model caveat; optionally, R² tracking as a confounded proxy for reaction overlap | existing `app:perturb` | §3F, §3C, §3A |

**3. Notes only**
- **Korinek:** low relevance. Skip both optional citations; if one is kept, use the insurance sentence after `thm:ai_transition`.
- **Selective-coverage model** (Huang et al., `check_topic_coverage.py`). The scope note needs only its conclusion. It becomes an appendix only if assistance versus delegation is developed further.
- **The outage in `prop:kyle_mono`** (`check_outage_kyle.py`): it shows the paper cannot test N against N*; nothing to add to the tex.
- **Formulas behind verbal sentences.** The alpha-comovement formula (`check_alpha_comovement.py`) and the optimal reliance λ* (`check_q_dwl_learning.py`) back sentences that are verbal. Each needs a footnote or a proof in `app_proofs.tex` only if the tex states the formula.
- **Goel's theorems and the K^lic reading.** The hard-core sentence is an optional main-text clause (§3B); the rest stays here.
- **Everything else:** paper details beyond the numbers cited, and the §4 table of first-pass corrections.

**Order of application, when you decide to apply.**
1. The `sec4_portfolio.tex` diff in §6, then the Kim revision and the optional Goel addendum, together with `drafts/check_monograph_rho05.patch` and the `KimEtAl2025` bib entry.
2. The `sec5_reflexivity.tex` diff (`tab:kyle_2x2`).
3. Each remaining bib entry together with the text that cites it. Eight cited papers have no bib entry and no draft yet: Ingersoll (1984), Da–Nagel–Xiu, Meng–Chen, Lopez-Lira–Tang, Koijen–Levy (the bib's only Koijen entry is `KoijenYogo2019`), Andrews–Farboodi, Chow–Halperin–Mazlish and Colliard–Foucault–Lovo.
4. Before citing:
   - verify Basak–Cuoco (no PDF);
   - check the six first-pass papers;
   - check `HuangYou2026`'s year;
   - check for a final version of Brunnermeier.

---

## 1. Priorities

1. **Da–Nagel–Xiu.** *(Full read 2026-12-18; see §3A.)*
   - The projection and first term of `prop:apt_clock` are Ingersoll's (1984) Theorem 1 (confirmed against the original), so cite it and present the proposition as an application. The slogan of `sec:epistemic` is their Theorem 2 in general form; `prop:char_floor` is the shared-error version.
   - Add a sentence that detection is not correction. Dense and sparse unknown-direction rows and an S_OPT (exploitation) column are derived and scripted (draft Panel C).
2. **Raise the cross-model common-error share in `prop:diversity`.** *(Analysed 2026-12-18; see the action item in §3B.)*
   - `prop:diversity` assumes a common share of 20%. Read as a variance share, Kim et al.'s cross-model evidence points to roughly 40–60% for the average pair of models from different providers, and higher among accurate models. *(Full read 2026-12-18; see §3B. The first-pass 35–65% took its low end from a linear share that understates ρ.)*
   - *Goel et al. (full read 2026-12-18, §3B):* among frontier models on MMLU the share is about 0.8, so ρ = 0.5 is clearly conservative for frontier models.
   - The 96% in `tab:kyle_2x2` is within-model correlation and needs no change. But its old "diverse" column assumed *zero* cross-model common error, which contradicts ρ = 0.5. **Fix drafted 2026-12-18, not applied** (§6): the columns would compare distinct and shared use of the same models at equal accuracy.
   - **Drafted 2026-12-18, not applied** (§6): ρ = 0.5 for `sec4_portfolio.tex` and `check_monograph.py`, plus `KimEtAl2025` for the bib. The analysis behind it (LOG entry 10) stands.
3. **Dou–Goldstein–Ji** is evidence for tacit restraint in the concentrated-monoculture cell of `tab:kyle_2x2`. Keep rational collusion separate from learning artifacts. *(Full read 2026-12-18: their rational price-trigger collusion needs prices set mainly by inventory clearing; under Kyle pricing they find only the learning artifact. See §3C.)* *(Stages 1–2 done 2026-12-18. Under noisy monitoring, correlation raises sustainable collusion: it raises the rent per unit of temptation and the visibility of deviations, if the shared model's output is observable. Sustaining it needs very patient, high-frequency traders. See §3C.)*
4. **Maresca versus `thm:ai_transition`:** the two models differ in participation (full versus 10%), in the nature of displacement (traded shock versus anticipated path) and in the safe rate (fixed versus endogenous). *(Full read 2026-12-18; see §3E.)*
5. **Huang & You:** *(Full read 2026-12-18; see §3D.)*
   - It qualifies `prop:q_dwl`: firms rely less than fully on prices, which caps the loss from a given error at the firm's own-information loss. The loss from noisier prices still rises, and the cap disappears when the firm uses the model that prices its shares.
   - It is evidence from the transition for endogenous foresight H (open problems 3–4).
6. **Huang et al. (disagreement):** *(Full read 2026-12-19; see §3D.)* Add a scope note to `sec:forces` (drafted): alignment holds when the system forms the whole forecast; with human-directed queries, disagreement is hump-shaped in coverage while accuracy improves. This is not a revision of `sec:forces`.
7. **Chen–Sialm–Xu:** *(Full read 2026-12-19; see §3B.)* Add a paragraph to `sec:id_summary` (drafted): fund alphas comove only through a group's common departure from the consensus outside the factor span, so low comovement does not bound ρ and cannot detect φ → 1.
8. **Brunnermeier:** *(Full read 2026-12-19; see §3C.)* His menu extends open problem 5 (drafted): his collusion and resilience externalities join our pooling externality in pointing to diversity. Our framework assumes common understanding, so his scenario is outside it (one scope sentence).
9. **ChatGPT outages (Cheng–Lin–Zhao):** *(Full read 2026-12-19; see §3F.)* A real-market, provider-level removal experiment for `app:perturb` (drafted): it measures reliance on one provider, not φ. Published in JAE 2025.
10. **Korinek:** *(Full read 2026-12-19; see §3E.)* Low relevance. Two optional one-line citations (`rem:eis`; after `thm:ai_transition` for the insurance value of AI-lab equity). No numerical example or script: the tex has its own, and his sensitivity holds only at fixed rates.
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
- **Assistance versus delegation.** Evidence on AI tools that humans consult (chat assistants, AI-assisted funds) speaks to the legacy segment, e_H and V_H in `prop:phase`, not to φ. Huang et al., Huang & You and Cheng–Lin–Zhao are all of this kind.
- **Check secondhand claims and status.** Brunnermeier cites Dou–Goldstein–Ji for something they do not discuss. Huang et al. cite Cheng–Lin–Zhao as published, which was right while our entry said working paper. Read the cited paper, and look up publication status, before repeating a claim.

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

*Full read 2026-12-18: all 29 pages (PMLR 267), including the appendix regressions. Figures are not readable in our extraction.*

- **Data and measures.**
  - **HELM:** 71 models from 15 companies, open and proprietary; MMLU questions with 4 options.
  - **HuggingFace Open LLM Leaderboard 2:** 349 open models, filtered from 2,041; MMLU questions, mostly with 10 options.
  - **RESUMES:** 20 models score 1,800 resume–job pairs; the authors hand-labeled 450 of them.
  - The question counts are inconsistent in the paper (12,032 and 14,042 swap between the text, Table 1 and the appendix). We use none of them.
  - **Error correlation** is measured as the agreement rate when both models are wrong (multiple choice), and on RESUMES as the Pearson correlation of residuals against the human label.
- **Finds.**
  - **Mean agreement when both are wrong:** 0.600 on HELM (random: 1/3) and 0.423 on HuggingFace (random: 0.127). 97.5% and 100% of pairs, respectively, lie above random.
  - **Regressions (Table 1, Appendix C):**
    - Same company: +0.022 on HELM, +0.066 on HuggingFace, not significant on RESUMES (p = 0.09). Same architecture: +0.076 on HuggingFace.
    - Each model's accuracy, and above all their interaction, raises agreement: on HELM +0.055 and +0.054 per sd, interaction +0.026.
    - The covariates explain 34–62% of the variation.
    - Intercepts (pairs from different companies at mean accuracy): 0.602 on HELM, 0.398 on HuggingFace, 0.653 on RESUMES.
  - **A limitation the authors flag themselves:** the metric treats all wrong answers alike, but some are "closer" to correct and preferred by more accurate models, and questions differ in difficulty.
  - **Hiring simulation (Section 5):**
    - With 20 firms each using a random LLM, about 20% of applicants are screened out by every firm. With random preferences the share would be 0.75ⁿ, close to 0.
    - Firms do best when each uses one of the latest models, which are the most accurate but also more correlated, rather than random models. In the authors' words, LLM diversity "may not yield wisdom-of-crowds effects that outperform choosing the best LLMs".
    - Monoculture improves applicants' average match rank, as Peng & Garg (2024a) predict.
- **For us (checked against the full text).**
  - Agreement conditional on both models being wrong is designed to remove the confounding with accuracy, so it measures the common error component. The first-pass reading holds.
  - **Correction: 0.40 and 0.34 are linear excess shares, not variance shares.** q = (A − A₀)/(1 − A₀) is exact for a mixture model, in which the two models make "the same" error with probability q. It is not ρ = c_Σ/(c_Σ + ψ_Σ).
    - Our check uses a latent-Gaussian multiple-choice model whose option-level errors have common share ρ. There, agreement is convex in ρ.
    - Script: `code/superintelligence/check_kim_mapping.py`; output: `data/superintelligence/results/kim_mapping.txt`.
    - The paper reports no mean accuracies in its text, so the latent ρ is shown over a range of accuracies:

| Statistic | A | Linear q | Latent ρ at the accuracies shown |
|---|---|---|---|
| HELM, mean | 0.600 | 0.40 | 0.51 / 0.47 / 0.43 / 0.39 at 55 / 70 / 82 / 91% |
| HELM, different companies, mean accuracy | 0.602 | 0.40 | 0.52 / 0.48 / 0.44 / 0.39 |
| HELM, both models +1 sd accuracy | 0.737 | 0.61 | 0.75 / 0.71 / 0.67 / 0.62 |
| HuggingFace, mean | 0.423 | 0.34 | 0.62 / 0.60 / 0.58 / 0.55 at 21 / 36 / 53 / 69% |
| HuggingFace, different company and architecture | 0.398 | 0.31 | 0.59 / 0.57 / 0.55 / 0.51 |
| RESUMES, residual correlation (intercept) | – | – | at most 0.65, read directly |

  - **Correction: "about 0.65 on RESUMES (mean residual correlation)".** 0.653 is the regression intercept: pairs from different companies, neither of them the latest model, at average correlation with the human score. The paper reports no mean. As a Pearson correlation of errors it equals ρ directly. It is an upper bound because the noise in the single human label is common to all residuals.
  - **Consistent reading.** The average pair of models from different providers has ρ ≈ 0.4–0.6, and accurate pairs more (0.62–0.75 on HELM one sd above mean accuracy). ρ = 0.5 is central, and conservative for frontier models. **The choice of ρ = 0.5 stands, but its justification changes.** The drafted tex sentence quotes the linear shares; a replacement is in the revision note after the `sec4_portfolio.tex` diff in §6.
  - **Caveats.**
    - Both mappings are model-based.
    - MMLU label errors (wrong "correct" answers) would inflate agreement on errors, more so for accurate models. The paper does not address this; it is our point, and we have not checked its size.
    - The authors' own limitation, that wrong answers closer to correct attract accurate models, is a shared error in our sense, so it does not weaken the reading.
  - **The hiring results speak to `prop:diversity` and `prop:phase`.**
    - The 20% exclusion floor with 20 random LLMs is the analogue of the common core c, which no number of models removes.
    - "Latest beats random" is a case where diversity does not win, because the alternative models are themselves correlated. This fits the condition in the drafted `prop:phase` paragraph (§6): the paradox needs the alternatives' errors to be nearly independent, σ_H²[ρ_H + (1 − ρ_H)/N] < σ_AI².
  - **Leads, not read:**
    - Raghavan (2024), *Competition and Diversity in Generative AI*: a game in which being different pays; a candidate for `sec:lit`.
    - Goel et al. (2025), *Great Models Think Alike and This Undermines AI Oversight*: a probability-based similarity metric, finding that more capable models make more similar mistakes. It is a different paper from Goel, Jagadeesan, Kearns, Pi & Roth (2026) below.
  - *Revised:* an earlier version of these notes said Kim et al. "support" the 96% in `tab:kyle_2x2`. That table's σ_c is the error of one shared model, so 96% is within-model correlation and needs no cross-model evidence.
- **Corrections.**
  - The LLM-as-judge point is irrelevant to us. `app:score` uses no judge.
  - The first-pass remark on the R² limit in `prop:kyle_mono` was a non sequitur. ρ_y includes the true signal s, and the N → ∞ limit has nothing to do with the link between accuracy and correlation.
  - Full read: the 0.40 and 0.34 shares are linear excess shares, not variance shares, and the RESUMES 0.65 is an intercept, not a mean (see above).

#### Goel, Jagadeesan, Kearns, Pi & Roth (2026), *The AI Efficient Market Hypothesis: Ensemble Arbitrage and Model Monoculture* (arXiv 2612.11677)

*Full read 2026-12-18: all 49 pages of v1 (7 December 2026), including proofs and appendices. Figures are readable only through their labels.*

- **Setup.**
  - A market of models, each with a price per query. The single-model cost–performance frontier R(B) is the lowest benchmark error at a per-query budget B.
  - The arbitrage gap Δ_F(B) is how much the best affordable ensemble in class F beats R(B). The AIEMH says the gap is small for simple ensembles.
  - **Motivation:** a provider would package and sell any ensemble that beats the frontier, and a model on the market may itself be an ensemble.
  - **Status of the results:** the theorems take the models as given and derive what a small gap implies. They are conditional statements; nothing in the paper models entry or which models get built.
- **Theory.**
  - **Voting (Theorem 3.2).** The error spread is the share of questions at least one model misses. It is at most 2R(B) − Pr(all wrong) + Σ excess errors + (k − 2)Δ_UC, whatever the group size k.
    - It already holds for *unanimous corrections*, which keep a default model's answer unless all the other models agree on another answer.
    - Each model at the frontier errs on at least half of the questions where the models disagree (Corollary 3.3).
    - Among three affordable models, pairs cannot both rarely err together and rarely pick the same wrong answer (Proposition 3.4).
  - **Hard core (Theorems 4.2–4.3).** Every affordable group shares a hard core of mass at least K/(K − 1)·(R − Δ_GW). This is a weighted set of questions on which no model, and no weighted vote that may remap answers, does better than against an incorrect alternative answer key.
    - A marketwide version gives one hard core for the whole market. Each model's distance from chance on it is bounded by a factor √(c_h/B): cheap models are near chance, while models priced near the budget are less constrained.
  - **Routing (Propositions 5.1–5.2).** A specialist's advantage on a category is at most the routing gap divided by the category's share of questions. Large advantages survive only on categories that are rare, costly to recognize, or that users already sort into themselves.
  - **Verified selection (Proposition 5.3).** With a cheap and reliable verifier, the share of questions that all models fail is at least R − Δ − the verifier's error.
  - **Where the bounds bind.** They constrain near-frontier, cheap models. Models with large excess error, or priced near the budget, are less constrained: the Σδ term and the √(c_h/B) factor.
- **Evidence.**
  - **Data:** MMLU with HELM responses, 14,038 questions. Five quarterly markets from January 2024 to January 2025, with 15 to 51 commercial models; no reasoning models.
  - **Arbitrage gaps** are at most about 2 pp. They are upper bounds, because the ensembles are chosen in hindsight on the same questions. January 2025:
    - unanimous correction: +158 questions, 1.1 pp. The default is Claude 3.5 Sonnet (Oct 2024), with DeepSeek V3 and Gemini 1.5 Pro 002 as the panel. It makes 707 overrides: 394 to correct, 236 to wrong, 77 from wrong to wrong;
    - routing by supercategory: +99 questions (0.7 pp); routing by subject: +229 (1.6 pp).
  - **Error concentration:** the eight most accurate models, with errors of 12.4–15.2%, jointly miss 30.1% of questions, against 70.2% if their errors were independent. The theoretical bound is 40.9%.
  - **Hard core:** 24.7% for the best model alone, 24.2% for the eight, and 24.6% for the best model of each of the top three providers. The best weighted vote on those three has 11.1% error, against 12.4% for the best single model.
  - **Specialization** is negligible outside a few small mathematics and physics subjects. On STEM, Gemini 1.5 Pro 002 beats the best overall model by 3.2 pp (97 questions), close to the bound.
- **For us (checked against the full text and the algebra).**
  - **Calibration of ρ (new).** We map the eight-model union with the latent-Gaussian model used for Kim et al.
    - Script: `code/superintelligence/check_goel_union.py`; output: `data/superintelligence/results/goel_union.txt`.
    - **The union alone does not identify ρ.** Shared question difficulty (questions hard for every model, with independent guesses) produces the same concentration with ρ anywhere from about 0.2 to 0.86. Shared difficulty is variation in signal strength, not a common error direction, so votes can still exploit it.
    - **The overrides identify it.** A wrong-to-wrong override needs both panelists to pick the same wrong answer, so the composition of the 707 overrides pins down ρ.
    - **The fit gives ρ ≈ 0.8.** Grid points within the fit band lie at 0.81–0.84; ρ = 0.77 already fits clearly worse. The fit also implies modest shared difficulty, and it does not favor a sizeable share of questions that all models fail because of a wrong answer key (our modelling of label errors is crude).
    - **Low values are rejected.** Without shared difficulty, ρ = 0.2 (the tex) predicts an ensemble gain of 1,005 questions and ρ = 0.5 (the draft) 613, against 158 observed. With enough shared difficulty to match the union, ρ = 0.46 predicts 161 wrong-to-wrong overrides, against 77.
    - **Reading.** Among frontier models the common share is about 0.8. That is above the cross-provider average of 0.4–0.6 from Kim et al., and in line with their accuracy gradient (0.62–0.75 for HELM pairs one sd above mean accuracy).
    - So ρ = 0.5 stays central for the average pair and is clearly conservative for frontier models. The ρ = 0.80 row of the table in the action item below is the frontier case: K^lic = 3, K^soc = 6, and a pooling gain of 4.1 bp/yr at K = 10 and τ = 0.5.
    - **Caveats:**
      - the model has one ρ for all pairs;
      - the eight models include two GPT-4o and two Claude 3.5 Sonnet versions, though the triple that identifies ρ is cross-provider;
      - the triple was selected in hindsight;
      - the evidence is MMLU with 2024 models that do not reason.
  - **No arbitrage and K^lic (refines the first pass).** Two routes lead to small gaps, with different implications for us:
    - **Packaging:** ensembles are sold as products, so the frontier already pools. This is the paper's motivation and our K^lic tier, in which vendors capture the pooling surplus. Diverse components can then sit below the frontier, and the bounds allow it through the excess-error term.
    - **Monoculture:** the models themselves share their errors, so ensembles have little to gain (high ρ).
    - The HELM models are not ensembles of one another, so the MMLU evidence reflects the second route. The first-pass "corresponds to our K^lic tier" described the motivation, not the evidence.
  - **Hard core and the common core c.** On the hard core neither a model nor a vote has signal. In drift terms, the part of the truth that no model sees is common to all models' errors, whatever direction their guesses take. So the hard core is the analogue of c, which `prop:diversity` says no tier removes.
    - The eight-model hard core (24.2%) is almost as large as the best model's own (24.7%), so the other seven add almost no signal where the best model has none.
    - This complements `prop:char_floor`. There, the shared floor comes from shared finite history. Goel et al. derive a shared hard core from no-arbitrage alone, "without needing any shared architecture, training data, or learning pipeline".
  - **Budgets in finance (our interpretation).** Per-forecast budgets in asset management dwarf model prices, so all models are jointly affordable and the √(c_h/B) factor is near zero. If the AIEMH holds at those budgets, the marketwide hard core binds for every model. Combining forecasts is what quantitative investors do, which makes the hypothesis plausible there. But the paper tests it only on MMLU, and only up to single-model budgets.
  - **Private incentives (first-pass point, sharpened).** A cheap model with signal on the hard core opens an ensemble arbitrage, so the model market pays for hard-core diversity. Under the AIEMH such signal survives only in models priced near the budget (Theorem 4.3). What the model market does not price is α_real, so the policy margin is still the wedge between K^soc and K^lic.
  - **`prop:phase`(iii): a loose parallel only.** There, private adoption of one shared system raises the consensus error. Here, no-arbitrage forces correlation across distinct models. The mechanisms differ, and so do the layers: a shared system versus a portfolio of models.
- **Caveats.**
  - MMLU has ground truth. In return forecasting, part of a "hard core" is irreducible noise, which is not a shared error in our sense.
  - MMLU's answer key contains errors, so a measured hard core includes mislabelled questions. Our fit does not favor a large share of them, but see the caveat on its modelling above.
- **Leads, not read.**
  - Dasaratha, Ortner & Zhu (2025), *Markets for Models* (EC 2025): symmetric sellers choose different forecasting methods when a buyer averages their predictions. This is the model-market version of the pooling incentive behind K^lic; a candidate for `sec:lit` next to `prop:diversity`.
  - Donahue & Raghavan (2026), on aggregation and model diversity.
  - Olmedo, Schölkopf & Hardt (2026), *Computational Arbitrage in AI Model Markets*: arbitrage opportunities exist today in software engineering.
- **Draft text (not applied).**
  - **Optional addition to the replacement evidence sentence for `prop:diversity`** (§6, revision note after the `sec4_portfolio.tex` diff). Append after "a central and, for frontier models, conservative choice": "; in the same model, how often the most accurate models on MMLU err together, and how little is gained by combining them, imply a common share of about \(80\%\) \citep{GoelEtAl2026}".
  - **For the discussion after `prop:diversity`**, after "none removes the shared core error": "Competition in the model market gives a reason for a large core. If simple ensembles cannot beat the best single model at the same cost, the models must share a hard core of questions on which none of them has signal, whatever their architecture or training data \citep{GoelEtAl2026}."
  - Bib entry `GoelEtAl2026`: draft in §6.
- **Corrections.**
  - First pass: "competition removes diversity", "pooling may be infeasible" and "independent models exist only below the frontier". Our earlier correction called this a misreading and mapped the paper to K^lic. The full read refines both:
    - "pooling may be infeasible" is wrong: pooling is feasible, it just gains little;
    - "competition removes diversity" is the paper's motivation, but its theorems are conditional on no-arbitrage and say nothing about which models get built;
    - "only below the frontier" is too strong but not baseless. The bounds bind on near-frontier, cheap models and leave models with large excess error or high prices less constrained.
  - "Corresponds to our K^lic tier" names one route to small gaps. The MMLU evidence reflects the other: shared errors, ρ ≈ 0.8.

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
  - *After the full read of Goel et al.:* frontier models have ρ ≈ 0.8 (`check_goel_union.py`). The ρ = 0.80 row above is the frontier case. An optional clause for the evidence sentence is in the Goel entry.
  - *After the full read of Kim et al.:* the draft's evidence sentence quotes linear shares (0.40, 0.34). Use the replacement in the revision note after the `sec4_portfolio.tex` diff in §6. The choice of ρ = 0.5 is unaffected.
  - It adds the sensitivity at ρ = 35% and 80% and the welfare comparison: under-provision costs 2.0 bp/yr, the common core 45.1 bp/yr.
  - The tex quotes 2.0 bp/yr, from the integer optima K^lic = 5 and K^soc = 10. The table above shows 2.38 bp/yr, from the continuous optima.
  - The drafted `check_monograph.py` block produced all of these numbers. It was reverted with the tex (LOG entries 11 and 14).

#### Chen, Sialm & Xu (2026), *The Growth and Performance of Artificial Intelligence in Asset Management* (NBER w35273)

*Full read 2026-12-19: main text and tables (80 pages, May 2026 version). The Internet Appendix (prompt, cross-validation, AI-Autonomous split, Figure IA.10) is not in our PDF.*

- **Data and design.**
  - **AI adoption is measured three ways:**
    - Form ADV Part 2A disclosures;
    - Lightcast job postings, of which 1.17% are AI-related at the average adviser;
    - HFR strategy descriptions read by GPT-5, using archived yearly snapshots, which avoid look-ahead and backfill bias.
  - The classification is conservative: high precision at the cost of missing undisclosed AI users.
  - **Sample:** 7,896 US hedge funds, 2006–2024. 89 are ever classified as AI funds (1.1%), and 1% of fund-months are AI.
    - The count peaks at 2.7% of hedge funds in 2023; AI-fund assets reach about $12bn in 2024.
    - About 100 of roughly 1,550 quantitative advisers report AI-driven strategies. Very few mutual funds do.
  - **Strategies:** over 80% of AI-fund assets are in Macro, and over 90% of that in Systematic Diversified Macro: short-term trading of index futures, commodities, rates and currencies.
    - AI funds load less on the equity market, size, value, carry and defensive factors, and more on momentum.
  - **Alphas:** monthly, out of sample, net of rolling 24-month loadings. Two benchmarks: the Fung–Hsieh seven factors (including three trend-following factors), and AQR's (asset classes plus value, momentum, carry and defensive across all asset classes).
- **Finds.**
  - **Early outperformance:** AI funds beat non-AI funds by 49.6 bp/month before 2018 (Fung–Hsieh; 48.8 with AQR). After 2017 the difference is zero.
    - The decline is 5.9 bp per year, and it holds for early adopters too: after 2017 their edge is 7.6 bp (insignificant) with Fung–Hsieh and −43.8 bp with AQR.
    - Within advisers, AI funds beat their non-AI siblings by 34.9–41.1 bp/month, and the decline holds there as well.
    - Net value added is the same for AI and non-AI funds: higher net alpha offset by smaller assets, as in Berk–Green.
  - **Comovement:** the average pairwise correlation of alphas within an HFR strategy is 0.021 for AI pairs against 0.124 for non-AI pairs (Fung–Hsieh). With AQR alphas it is 0.077 against 0.110; excluding sibling funds, 0.004 against 0.123.
    - In peer regressions (Hunter et al. 2014), AI funds load less on the average alpha of their strategy peers (−0.12 to −0.14).
  - **Flows:** the AI label attracts no flows beyond those explained by past performance.
  - **The authors' reading of the decline:** two mechanisms. The Adaptive Markets Hypothesis, with ML strategies eroding the opportunities they exploit (Allen, Kacperczyk & Kumar). And industry-level decreasing returns from "the broader quantitative investment ecosystem—including firms that use AI/ML methods without explicit disclosure".
    - Low comovement speaks "against a simple homogeneity narrative".
- **For us (checked against the full text and the algebra).**
  - **What alpha comovement measures (refines the first pass).**
    - Script: `code/superintelligence/check_alpha_comovement.py`; output: `data/superintelligence/results/alpha_comovement.txt`.
    - **The result.** A fund holds active positions τΣ⁻¹(e_i − ē) only where its forecast departs from the consensus in prices. With AI funds' errors e_i = c + u_i and consensus ē = φc + (1 − φ)e_H, fund alphas comove only through the common departure d = (1 − φ)(c − e_H), net of the benchmark factors:
      corr = d′Pd / (d′Pd + tr(PΨ)), with P = Σ⁻¹ − F(F′ΣF)⁻¹F′.
      The closed form matches simulated funds and returns.
    - **It does not measure ρ.** A common error that the consensus shares, for example from shared history (`prop:char_floor`), sits in prices, not in positions, and creates no comovement.
      - Illustration (isotropic, φ = 0.01, no trading noise): 0.021 is consistent with ρ = 0.5 if 98% of the common error is also in the consensus (91% at ρ = 0.2). Trading noise, different instruments and the factor adjustment lower the correlation further, so less sharing suffices.
      - So the 0.021 and the ρ of 0.5–0.8 from Kim and Goel are not in conflict, quite apart from the different models (2010s machine learning versus LLMs).
    - **It cannot see three things** (replacing the first-pass list):
      1. **Errors spanned by the benchmark factors.** Under the CAPM these are errors proportional to betas, the blind spot of `eq:capm_alpha`. Under these benchmarks they include every common tilt along trend, momentum, carry, value or defensive.
         - That matters here: the likeliest common machine-learning signal in systematic macro is trend or momentum, AI funds do load more on momentum, and the rolling loadings absorb slow common tilts as well.
      2. **Errors shared with the consensus**, including the uniform level error of `sec:endo_gordon`, which every manager holds.
         - The first-pass reason ("wᵀ(e·1) = 0") was wrong: that identity is about detecting a level error from long–short expected returns.
         - A uniform error held by AI funds *alone* becomes the low-risk tilt Σ⁻¹1. Under the CAPM it is visible through dispersion in betas (corr 0.47 in the script); a defensive factor absorbs it (corr 0).
      3. **The limit φ → 1**, where d vanishes. This is case 2 in the limit: alpha comovement cannot see the monoculture it is meant to detect.
    - **What it can detect:** at low to intermediate φ, a common departure from the consensus outside the factor span. That is the first-pass point, now with its scope.
  - **"Not a monoculture."** The result says that disclosed AI hedge funds do not share a common departure from the market's view beyond the benchmark factors. It says nothing about ρ, nor about a shared trend or momentum tilt. And they are 1–3% of hedge funds, mostly in macro. This is low-φ evidence.
  - **Why outperformance declined (refines the first pass).**
    - The measured AI share (1–3%) is too small for (1 − φ) to matter. But these funds are not one shared system, since their alphas barely comove, so φ in `prop:phase` does not map onto them one for one.
    - In our terms, the consensus error the AI funds exploited shrank: ē moved toward their view. Whether one calls that a larger *effective* φ (machine-learning capital outside the AI label, the authors' second mechanism) or rivals' errors converging (‖e_H − e_SI‖ shrinking, the first pass) is a question of labels.
    - The equal net value added points to a third force, decreasing returns to scale, which our linear model lacks.
  - **Asset classes.** Most AI-fund assets trade macro instruments, so the stock cross-section of our model maps onto them only loosely. The authors' own open question concerns efficiency and stability in commodity, currency and rate markets.
- **Draft text (not applied).**
  - **Paragraph for `sec:id_summary`, after the table:** "Fund-level return comovement is a natural monitoring statistic, but it sees only part of a shared error. A fund holds an active position only where its forecast departs from the consensus in prices, so fund alphas comove only through the funds' common departure from the consensus, \((1-\phi)(c-e_H)\), outside the span of the benchmark factors. A common error that the rest of the market shares, a common tilt along a benchmark factor (along betas under the CAPM), and the limit \(\phi\to 1\) all leave fund alphas uncorrelated. The low comovement of today's AI hedge funds \citep{ChenSialmXu2026}, an average pairwise alpha correlation of \(0.02\) against \(0.12\) for other funds in the same strategy, therefore shows that these funds, a few percent of hedge funds, do not share a common departure from the market's view; it does not bound the cross-model error correlation of \Cref{prop:diversity}, and it cannot detect the monoculture of \(\phi\to 1\)."
  - **Optional row for `tab:id_wall`:** "Fund alpha comovement | Common departure of a group of funds from the consensus, outside the factor span (low to intermediate φ) | Errors shared with the consensus; factor-spanned tilts; the φ → 1 monoculture".
  - **For `sec:lit`:** evidence on the low-φ starting point (early outperformance that decays, diverse AI funds).
  - Bib entry `ChenSialmXu2026`: draft in §6.
- **Corrections.**
  - The first pass called the paper counter-evidence and said alpha comovement "cannot detect a shared model". That was wrong.
  - Full read: the replacement claims were too broad.
    - Alpha comovement detects only the part of a shared error that the consensus does not share, outside the factor span.
    - "Not a monoculture" means no common departure, not low ρ.
    - The reason given for the uniform-error blind spot was wrong.
    - The decline need not come from ‖e_H − e_SI‖ rather than an effective φ, which is a question of labels; decreasing returns to scale are a third candidate.
  - "They interpret this as AMH, not as crowding" needs nuance. They reject homogeneity among *disclosed* AI funds, but their second mechanism for the decline is competition from the broader quant ecosystem, which is crowding in the broad sense.

### C. Strategic trading and liquidity

Relevant tex: `sec:kyle`, `prop:kyle_mono`, `tab:kyle_2x2`, `thm:risk_loop`.

#### Dou, Goldstein & Ji (2025), *AI-Powered Trading, Algorithmic Collusion, and Price Efficiency* (NBER w34054)

*Full read 2026-12-18: main text, pp. 1–43 of the July 14, 2025 version. The Online Appendix with the proofs of Propositions 3.1–3.4 and the robustness experiments is not in our PDF.*

- **Setup (§3.1).**
  - An infinitely repeated market. Each period a new short-lived asset is traded and expires at the end of the period with value v_t ~ N(1, 1).
  - I ≥ 2 risk-neutral informed speculators, discount factor ρ. **Each knows v_t perfectly**, so information is identical. (The introduction speaks of "a private signal", but the model is perfect knowledge.)
  - Also a noise trader u_t ~ N(0, σ_u²) and information-insensitive investors with demand z_t = −ξ(p_t − v̄) (Kyle–Xiong style).
  - The market maker minimizes E[(y_t + z_t)² + θ(p_t − v_t)² | y_t], an inventory cost plus a pricing-error term. That gives p_t = ξ/(ξ²+θ)·y_t + ξ²/(ξ²+θ)·v̄ + θ/(ξ²+θ)·E[v_t | y_t].
  - **Two limits.** ξ → 0 is Kyle pricing (p = E[v | y]). ξ → ∞ is market clearing against the information-insensitive investors (p = v̄ + y/ξ).
  - **Benchmarks:** stage Nash (χ^N), perfect cartel (χ^M), and collusive equilibria in between. Collusion capacity is Δ^C = (π^C − π^N)/(π^M − π^N). Informativeness is measured as var(informed flow)/var(u), not as our R².
- **Price-trigger collusion (Definition 3.2, Proposition 3.1).**
  - A subgame-perfect equilibrium with a collusive and a punishment regime (Green–Porter; Abreu–Pearce–Stacchetti).
  - Trigger: if v_t > v̄ and p_t > E[p | v_t] + λσ_u ω (mirror image for v_t < v̄), the speculators switch to stage Nash with probability η, for up to T periods. The value v_t is the anchor, as in our stage 2 with identical information.
  - They restrict thresholds to ω ≤ ω̄ = 8, citing Sannikov–Skrzypacz (2007) on bang-bang tail tests.
  - **Proposition 3.1:** infeasible if ξ is small relative to θ, *regardless of σ_u*, or if σ_u is large. It exists only if ξ is large relative to θ and σ_u is small. The reason they give for the Kyle limit: speculators trade cautiously to protect their rents, so prices are too uninformative to monitor with. Their statement holds "all other parameters" fixed, including ρ.
- **Over-pruning (Definition 3.3, Proposition 3.2).**
  - An experience-based equilibrium (Fershtman–Pakes 2012). Q-values fall sharply after adverse noise shocks, and exploitation then stops revisiting those actions. After favourable shocks the inflated Q-values get corrected by reuse.
  - Aggressive strategies are more exposed to noise shocks, so they are pruned. The algorithm behaves as if it were averse to noise-trading risk. Formally: an over-perceived aversion −(ς/2)χ²σ_u².
  - It exists for all ξ and σ_u (Proposition 3.2). Its capacity rises with σ_u and is insensitive to the discount factor.
- **Simulation design and results (§§4–6).**
  - Q-learning with state (p_{t−1}, v_{t−1}, v_t). The market maker learns its pricing rule by rolling regressions. Baseline: I = 2, ξ = 500, θ = 0.1, ρ = 0.95 ("to reflect the high-frequency trading environment"), σ_u ∈ {0.1, 100}. Convergence takes 20 million to 50 billion periods.
  - High ξ, low σ_u: price-trigger collusion, Δ^C ≈ 0.75, profits about 10% above Nash. Punishment lasts about two periods after a deviation. The equilibrium is approximately but not fully subgame perfect.
  - High ξ, high σ_u, or low ξ at any σ_u: over-pruning only. Δ^C is U-shaped in σ_u.
  - **Number of speculators (Figure 7):** in the price-trigger regime Δ falls *only for I ≥ 4*. In the over-pruning regime Δ falls throughout.
  - **Discount factor (Figure 8):** Δ rises with ρ in the price-trigger regime and barely moves in the over-pruning regime.
  - Winners and losers: in the price-trigger regime the speculators profit mainly at the expense of the information-insensitive investors.
- **For us (checked against the full text).**
  - Identical information is the corner of `prop:kyle_mono` with σ_c = σ_ε = 0, so ρ_y = 1. Collusion is shown under *maximal* information overlap. They never vary that overlap, so our monoculture conjecture is not something they study.
  - Our conjecture:
    - With shared signals, each colluder can predict the collusive price from its own signal, so deviations are easier to detect.
    - Independent errors add noise to that monitoring.
    - Monoculture therefore plausibly *facilitates* price-trigger collusion. **Revised 2026-12-18:** the static benchmark (stage 1) found opposing incentive and monitoring effects. The repeated game with noisy monitoring (stage 2) supports the conjecture, provided colluders can observe the shared model's output, and only for very patient (high-frequency) traders.
  - **Correction (full read): "Kyle-specific evidence" holds only in part.** `tab:kyle_2x2` flags tacit restraint in the concentrated-monoculture cell, citing Calvano et al. (2020). Dou et al. do show it in a Kyle-type *information* structure. But their *rational* (price-trigger) collusion arises only where prices are set mainly by inventory clearing against information-insensitive investors (ξ ≫ θ). Under Kyle pricing, which is `prop:kyle_mono`'s, Proposition 3.1 rules it out at their ρ = 0.95, and their algorithms collude only through over-pruning.
  - **Reconciliation with our stage 2.**
    - Our model is their ξ → 0 limit with fresh information each round. There we also find nothing sustainable at ρ = 0.95, indeed for any 1 − δ ≥ 10⁻⁴. That is consistent with Proposition 3.1.
    - We find collusion becomes sustainable for 1 − δ ≤ 10⁻⁵, with false-alarm rates of 3–7·10⁻⁶ per round (a normal-tail equivalent ω of about 4.5, inside their ω ≤ 8). So their Kyle-limit impossibility is a statement at fixed patience, not for all δ < 1.
    - Their proof is in the Online Appendix, which we do not have, so we cannot check whether they claim more.
    - Their reason for the Kyle limit, cautious trading that keeps prices uninformative, is the same mechanism as our "a deviator hides in noise trading".
  - **Correction (full read): "collusion weakens as I rises" holds for I ≥ 4 only.** That is what their price-trigger simulations show, and Proposition 3.4(i) says "when I is sufficiently large". Below I = 4 their text reports no decline (Figure 7 is not readable in our extraction), which fits our stage 2 (collusion easiest at N = 5). For over-pruning, Δ falls in I throughout.
  - **Rational channel versus learning artifact.**
    - **Correction (full read):** we wrote that over-pruning comes from too little exploration and that a superintelligent learner would not do it. They instead call it "a generic feature of RL that persists even in sophisticated settings". It comes from the asymmetric effect of exploitation, not merely from too little exploration.
    - That a superintelligent learner avoids it is *our* assumption: a learner that models the market evaluates off-path payoffs correctly, and the experience-based equilibrium then collapses. State it as an assumption.
    - Under Kyle pricing the rational price-trigger channel needs extreme patience (our stage 2). So for `prop:kyle_mono`'s market the case that tacit restraint "survives superintelligence" rests on high trading frequency.
    - Contrast with `thm:risk_loop`: our self-confirming loop does not depend on poor exploration. It comes from estimating risk from returns the system itself moves. Their over-pruning is also self-confirming (Fudenberg–Levine), but about off-path payoffs rather than risk.
  - **Their policy point** (conclusion): limiting algorithmic complexity or memory may deter price-trigger collusion but worsen over-pruning. This is relevant to open problem 5.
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
    - **Under perfect monitoring, sustaining collusion gets harder as ρ_y rises.** δ* increases with x, because the one-shot deviation gain (x² − 1) grows faster than the loss from punishment (1 − 1/x). At ρ_y = 1, δ* rises with N, consistent with Dou et al.'s finding that collusion weakens as I grows (in their price-trigger simulations, for I ≥ 4).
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
    - **N is non-monotone.** Temptation per rent falls with N, while detectability falls like 1/√N, so collusion is easiest at intermediate N (5 here). Dou et al.'s price-trigger simulations fit this: Δ falls only for I ≥ 4 (their Figure 7; Proposition 3.4 says "when I is sufficiently large"). In our model, at N = 2 the prize is small (x = 1.06).
    - **Price informativeness on the collusive path** falls by 1–9 percentage points. Examples: shared model N = 5 (M) 66.5% → 59.5%; identical information N = 5 83.3% → 74.4%. With T = ∞ collusion ends for good at the first false alarm, after about 1/p₀ ≈ 3–4·10⁵ rounds on average.
  - **Limits.**
    - Lower bound on collusion: single-round triggers and Nash reversion only. Review strategies that pool rounds (Abreu–Milgrom–Pearce 1991) or stick-and-carrot penal codes (Abreu–Pearce–Stacchetti 1986) sustain more. The ranking across cases should survive, since both ratios favour correlation, but that is not shown.
    - Private monitoring is not modelled. With distinct models each colluder's residual differs, so a common trigger is itself harder to agree on. That probably strengthens the case for monoculture, but is not shown.
    - No information-insensitive investor or inventory-averse market maker (Dou et al.'s ingredients). In our model noise-trading volume alone does not make monitoring harder (σ_u drops out). Our model is their ξ → 0 limit, where their Proposition 3.1 rules out price-trigger collusion at ρ = 0.95. That is consistent with our result that nothing is sustainable for 1 − δ ≥ 10⁻⁴.
  - **Draft sentence for `sec:kyle`** (not applied): "Monoculture also eases tacit collusion. In a repeated version of the model with noisy public monitoring, the share of the collusive gain that trigger strategies can sustain rises with signal correlation, because correlation raises both the rent from collusion relative to the temptation to deviate and the visibility of a deviation, provided colluders can observe the shared model's output. Such collusion needs very patient traders, which at high trading frequency means algorithms. In simulations, \citet{DouGoldsteinJi2025} find that reinforcement-learning traders with identical information collude through price triggers only where prices are set mainly by inventory clearing; under Kyle pricing they collude through a learning bias instead." (Bib entry `DouGoldsteinJi2025` drafted in §6. `DouEtAl2026` in the bib is a different paper, Dou, Goldstein, Li & Yang, "The Limits of AI Trading".)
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

*Full read 2026-12-19: the whole text, including Annex A (36 pages; "working outline v014a", prepared for the Jackson Hole Economic Policy Symposium, 27–29 August 2026). There is no model: it is a speculative policy essay about a tail scenario, and he says the advantages of AI "likely outweigh" its downside risks.*

- **The concept.**
  - **Asymmetric understanding** (Definitions 1–3):
    - an agent *understands* a question if its representation's answer is invariant to any further correct microfoundation, under the interventions the question names;
    - understanding is *asymmetric* if one party understands the other's responses while the other's best representation systematically misreads it;
    - non-explainability is necessary but not sufficient: the first party must itself understand, and its adaptive behaviour must defeat outcome-based shortcuts. An erratic black box understands nothing.
  - **What it differs from:**
    - asymmetric information (a shared map, different signals);
    - level-k thinking (asymmetric thinking on a common map);
    - unawareness and causal misperception (a shared vocabulary that can, in principle, be translated).
    
    The Lucas critique "bites twice": reduced forms become less stable, and the microfoundation remedy is blocked.
- **Markets (§3).**
  - **Prices.** Price revelation presupposes that participants know how others' information enters prices. When the aggregate reaction function is non-explainable, "the mapping from the dispersed private signals into the price cannot be inverted". Prices lose informativeness, and the EMH, "especially in its strong form", loses its epistemic foundation.
  - **Participation and passive investing.** Participation falls and markets break down sooner. Passive investing loses some of its appeal.
  - **Shock absorption.** Humans who cannot understand a price move do not lean against it.
  - **Collusion and rogue AI.** Collusion becomes non-explainable. "Much AI trading is based on similar models, and this commonality makes tacit coordination easier", though Anand et al. (2025) find Q-learning coordinates more than LLMs, which behave heterogeneously. Rogue AI traders are harder to detect.
- **His policy menu.**
  - **Market design** (§3.3):
    - segmented venues that keep a human fallback (and keep trading expertise alive);
    - circuit breakers that can be gamed, and a kill switch that is an "illusion" once algorithms supply most liquidity, but becomes credible with segmentation;
    - for collusion: liability for outcomes with a reversed burden of proof, frequent batch auctions, randomized clearing times, coarsened public feeds, and mandated diversity of trading architectures;
    - human authorization above thresholds, with the rubber-stamping problem;
    - no AI product released unless the supervisor commands a more capable model.
  - **Central banks** (§4):
    - from fine-tuned to strict, blunt rules (robust mechanism design, Carroll 2015);
    - from transparency toward opacity: constructive ambiguity ends, and only genuine randomization within announced bounds remains robust;
    - side-stepping markets with direct instruments;
    - "aligning AI from within": incomplete reward functions and IRB-style vetting.
  - **Transition** (§5):
    - the gap between AI's understanding and society's understanding is the state variable, driven by a learning loop (usage data feeds the leading models) and a complexity loop, with a tipping point if the transition is fast;
    - dependency and concentration as legacies;
    - commodification of models, low switching costs, and fallback to rival or previous-generation models;
    - a standard stress scenario in which "a widely used AI-model fails, is compromised, or is abruptly withdrawn", plus repricing risk.
  - **Annex A, validation:**
    - provenance marks (watermarks, signatures);
    - "swarm validation", which is informative only with diverse validators: "a hundred near-identical validators are close to a single validator voting a hundred times".
- **For us (checked against the full text, the tex and the algebra).**
  - **Scope (new).** The monograph is a common-understanding model in his sense. Every agent, the superintelligent system included, shares one state space and differs only in forecasts (e_j, e_SI), hedges and preferences. Our identification wall is about econometric identification, not translation. His scenario lies outside our framework by construction; it is a limitation worth one sentence, not a tension.
  - **Open problem 5 (confirmed and sharpened).** Three externalities point to the same policy, diversity:
    1. **Ours:** pooling and price discovery (`prop:diversity`; `prop:phase`(iii), where private adoption raises the consensus error from 0 to σ_AI²).
    2. **His collusion channel.** Our DGJ stage 2 result supports it in the information dimension: a shared model error eases tacit collusion under noisy monitoring. His evidence (Anand et al.) concerns learning *architecture*, a different dimension.
    3. **His resilience channel:** a human fallback and switchable providers, whose option value private adopters do not internalize. In our terms, the legacy share 1 − φ is the fallback (our inference).
  - **Disclosure.** His stress scenario needs provider-level dependence data, which the model-overlap disclosure in open problem 5 would supply (our inference). That confirms the existing correction: there is no tension with disclosing φ, since his opacity concerns central-bank communication.
  - **Outages.** Cheng–Lin–Zhao is a realized, small instance of his stress scenario: a widely used tool withdrawn for hours in 2023, with volume down and spreads narrower. It concerns a human-assistant tool, so it says nothing about his kill-switch concern for algorithmic market making.
  - **Two failure modes.** He names both: a "flaw in a widely used model hits all its dependents simultaneously" is our common error c; failure or withdrawal is a common absence.
  - **Validators.** The swarm point is the arithmetic of `prop:diversity`. With e_k = c + u_k, the pooled error is c_Σ + ψ_Σ/K, so K validators are worth K/(1 + (K − 1)ρ) independent ones, at most 1/ρ.
    - That is 5 at ρ = 0.2, 2 at ρ = 0.5 and 1.25 at the frontier ρ ≈ 0.8 from the Goel read. The Goel estimate comes from a latent-Gaussian multiple-choice model, so the mapping is approximate.
    - Checked by simulation, for example ρ = 0.8, K = 100: 1.241 against 1.247.
  - **`app:audit`.** His remedy for the double Lucas critique ("input-output studies, partial identification, and stress tests across systems and versions") is the approach of `app:audit`. His caveat that agent-based models are scenario tools whose results "may change across model versions, prompts, tools, contexts, or policy regimes" applies to the artificial market at the end of `app:perturb`.
  - **What is not in our model:**
    - segmented venues (we have one clearing market);
    - the broken price inversion (the market maker of `prop:kyle_mono` knows the equilibrium mapping; an uncertain mapping would be an extension);
    - the learning loop, an endogenous force toward concentration (higher φ_k).
- **Draft text (not applied).**
  - **Open problem 5, after "fiduciary sunset rules for perpetual mandates":** "---and, should understanding itself become asymmetric, segmented venues that keep a human fallback, mandated diversity of model architectures, and stress scenarios in which a widely used model fails or is withdrawn \citep{Brunnermeier2026}---"
  - **Optional, after `prop:diversity`:** "The same arithmetic disciplines panels of AI validators: \(K\) validators whose errors share the common share \(\rho\) are worth \(K/[1+(K-1)\rho]\) independent ones, at most \(1/\rho\), a point \citet[Annex~A]{Brunnermeier2026} makes verbally."
  - **Optional, end of `app:perturb`:** "Like any agent-based exercise, such a market is a scenario tool: its results may change across model versions, prompts and policy regimes \citep{Brunnermeier2026}."
  - **Optional scope sentence for `sec:lit` or the conclusion:** "Our agents share one representation of the world and differ only in forecasts, hedges and preferences; \citet{Brunnermeier2026} considers the further step in which AI agents understand humans better than humans understand them, which lies outside this framework."
  - Bib entry `Brunnermeier2026`: draft in §6.
- **Leads.**
  - Anand, Kazinnik, Leonello & Panetti (2025), *Ex Machina*, ECB WP 3225: architecture and coordination.
  - Brunnermeier, Lamba & Segura-Rodriguez (2026): inverse selection when AI firms learn from prompts.
  - Foucault, Gambacorta, Jiang & Vives (2025), Barcelona 7 report: policy recommendations.
- **Corrections.**
  - There is no tension with disclosing φ: his opacity recommendation concerns central-bank communication, not disclosure of market structure. *(Confirmed.)*
  - Full read:
    - **"Cannot be inverted" is his own wording.** The earlier correction ("'the aggregate reaction function cannot be inverted' was the first pass's wording, not his") went too far. He writes that the signal-to-price mapping "cannot be inverted" when the aggregate reaction function is non-explainable, so the first pass's phrase was a fair paraphrase. Mapping it onto our reaction Jacobian ∂w/∂R remains our interpretation.
    - **The menu was incomplete.** It now includes the kill-switch illusion, side-stepping markets, aligning AI from within, commodification and switching costs, repricing risk, and validation.
    - **It is a speculative scenario,** not a finding.
    - **His DGJ citation is loose.** He cites Dou, Goldstein & Ji (2025, NBER w34054) for "undetectable pump-and-dump schemes"; the July 2025 version we read never mentions manipulation or pump-and-dump. Don't cite DGJ for that.

### D. The human layer and horizons

Relevant tex: `sec:forces`, `prop:foresight`, `prop:q_dwl`, open problems 3–4.

#### Huang, Shao, Song, Wang & Xue (2026), *Does Artificial Intelligence Reduce Investor Disagreement?* (arXiv 2612.15547)

*Full read 2026-12-19: main text, tables and appendix tables (60 pages, August 2026 draft, arXiv v1 of 2 September 2026).*

- **Data and design.**
  - **Source:** anonymized conversation logs from "one of China's largest" generative-AI services, September–December 2024, matched to Shanghai and Shenzhen A-shares.
    - The paper calls the people "users" or "investors" and never says who they are. The first pass's "mainly retail" is not in the paper.
  - **Sample:** conversations about a listed firm with at least two rounds (63.6% have exactly two), on trading days, from firm–dates with at least two users. That is 16.9% of the firm-related conversations. Most firms have 1–10 users in the whole sample.
  - **Measures:**
    - Topics come from an LDA model on the queries, consolidated by hand into 15 categories (the largest: trading and market outlook 14%, financial health 11%).
    - "Belief" is the FinBERT tone of the user's prompt (positive minus negative share).
    - Disagreement is the cross-user dispersion of tone for a firm–date–round, split by the law of total variance into within-topic and between-topic parts.
- **Finds.**
  - **Dispersion rises over a conversation:** +16.3% in round 2 and +21% in the final round, relative to round 1 (with firm and date fixed effects). Users' absolute tone also rises, by 17–25%.
    - Within-topic dispersion *falls* (−0.28 to −0.30); between-topic dispersion rises (+2.18 in round 2, +2.69 in the final round).
    - The pattern survives with topic weights fixed at round 1 (Table A3).
  - **Volume:** dispersion in round 2 or the final round predicts abnormal log volume over 1–5 days (coefficients 0.063–0.079). Round-1 dispersion does not.
  - **Information:**
    - The tone of the AI's round-1 answer moves the user's next prompt (0.049–0.063, controlling for the user's round-1 tone).
    - It predicts 2- and 3-day returns (0.162 and 0.194). It does not predict 1- or 5-day returns. The user's own tone predicts nothing.
    - Within a topic, the dispersion of the AI's answers falls over a conversation.
  - **Persistence:** a topic asked in round 1 is 9.8 times as likely to be asked again in round 2. Answers that cite sources lower that probability by 14%.
    - Final-round answers do not predict returns better than first-round answers, so the authors read persistence as behavioural (Nimark–Sundaresan) rather than as information gathering.
  - **U.S. evidence** (December 2020 – November 2024, a before/after comparison around ChatGPT's release with firm fixed effects): after earnings announcements, analyst forecast dispersion, machine-measured difference of opinion, turnover and idiosyncratic volatility rise more after the release. Information asymmetry falls more. The spread change is insignificant.
- **Caveats (ours).**
  - Tone of a question is a noisy proxy for a belief.
  - Few users per firm–date.
  - The U.S. design has no control group, so anything else that changed after November 2022 (monetary tightening, for one) is a confound.
  - Return predictability holds at two of four horizons.
- **For us (checked against the full text, the tex and the algebra).**
  - **Which layer.** The paper's users trade their own money and use the AI as an assistant: they choose the question and combine the answer with their own views. In `prop:phase` they are legacy managers, with errors e_j, legacy consensus e_H and dispersion V_H.
    - *Correction:* the notes said we model the human layer "only through preferences and hedges, not through beliefs". `sec:forces` does list only τ_i, h_i and the like under human agency, but `prop:phase` models legacy beliefs.
    - What the tex lacks is how AI assistance changes e_H and V_H: `prop:phase` holds both fixed.
  - **Model and result.** Script: `code/superintelligence/check_topic_coverage.py`; output: `data/superintelligence/results/topic_coverage.txt`.
    - **Setup.** A rational Bayesian benchmark with no behavioural bias:
      - firm value is a sum of D topic components;
      - users hold dispersed prior opinions;
      - the AI answers the topics a user asks about, with a common error per topic (one model) and response noise;
      - each user asks about a share f of the topics (coverage).
    - Closed forms match the simulation, and so does the paper's within/between split.
    - **The result.**
      - Each user's mean squared error and the consensus error fall monotonically in f.
      - Dispersion V_H has an extra term f(1 − f)w²(s² + σ_a²) because users learn different things. It is hump-shaped in f whenever topics differ more in value than users' opinions do (s² > (2 − w)σ_η²).
      - In the illustration, dispersion peaks at f ≈ 0.4 (+25%) and ends 44% below its starting level at f = 1.
      - The common share of users' errors (ρ) first falls, then rises.
    - **So the paper's pattern needs only partial, heterogeneous coverage.** Persistence keeps coverage partial; it is not needed for the sign.
    - **Alignment (e_j − ē → 0) is the limit f = 1,** where the system forms the whole forecast: the question is delegated, not only the answer.
  - **Welfare accounting.** With z_Σ = 0, the disagreement and common-error terms of `eq:loss` sum to (τ̄/2) times the mean squared error. Rising disagreement with a falling consensus error therefore need not raise the loss.
    - In the illustration, f = 0 → 0.5 raises the disagreement term from 4.5 to 5.5 while the total falls from 19.5 to 12.5.
    - The paper's coexistence of more disagreement and less information asymmetry is what this accounting allows.
  - **Adoption.** In `eq:switch_gain` the gain from switching to the shared system contains (τ_i/2)(V_H + ‖e_H‖² − ‖e_SI‖²). AI assistance that lowers the legacy managers' mean squared error V_H + ‖e_H‖² lowers this gain: assistance competes with delegation.
  - **Scope of two tex claims.**
    - Alignment in `sec:forces`.
    - `sec3_pricing.tex:207`: "Universal adoption of a common model eliminates disagreement among its users".
    
    Both hold when the model forms the whole forecast (as in `thm:char_floor`, where every system forms the same posterior). The paper's users share one platform and still disagree more, because they put different questions to it. Neither claim needs revising, only scoping.
  - **Volume.** The tex predicts nothing about trading volume. In the model, position dispersion (the F of `eq:DFB`) moves with V_H, so the transition with human-directed queries can raise trading and full delegation lowers it.
  - The common answer also carries a common error per topic, which is monoculture, not compression. The first pass counted the AI's predictive tone as part of compression; it shows accuracy, which lowers the consensus error.
- **Draft text (not applied).**
  - **`sec:forces`, after the epistemic-compression item:** "Alignment presumes that the shared system forms the whole forecast. When people direct an AI assistant question by question, each learns about different dimensions of the same firm, so disagreement can rise even as every forecast and the consensus improve; \citet{HuangEtAl2026} document this pattern in conversation logs (convergence within topics, divergence across topics, and more trading). Alignment is the limit in which the question, and not only the answer, is delegated."
  - **Optional, `sec3_pricing.tex:207`:** "Universal adoption of a common model *that forms the whole forecast* eliminates disagreement among its users".
  - **Optional remark after `prop:phase`:** "We hold \(e_H\) and \(V_H\) fixed. AI assistance to legacy managers lowers \(e_H\) and can raise \(V_H\); since \(V_H+\dual{e_H}^2\) is their mean squared error, which falls, it also lowers the switching gain \eqref{eq:switch_gain}."
  - **For `sec:lit`:** evidence that AI assistance, as opposed to delegation, can raise disagreement and trading.
  - Bib entry `HuangEtAl2026`: draft in §6.
- **Leads.**
  - They cite Cheng, Lin & Zhao as *Journal of Accounting and Economics* (2025). Confirmed in the Cheng read: JAE 80(2), 101821; entry and bib draft updated.
  - Glickman & Sharot (2025) and Acemoglu et al. (2025) on human–AI feedback loops.
- **Corrections.**
  - The first pass called this counter-evidence that required revising "falling disagreement". It also suggested that query choice keeps manager errors dispersed even at φ = 1, which contradicts our setup: there, the delegated system solves the whole portfolio problem.
  - Full read:
    - the user base is not identified as retail;
    - the human layer *is* modelled in beliefs (`prop:phase`);
    - the AI's predictive tone shows accuracy, not alignment;
    - the dispersion pattern does not need the behavioural persistence the authors invoke.

#### Huang & You (2026), *AI Adoption, Mutual Fund Short-Termism, and Real Investment*

*Full read 2026-12-18: main text (pp. 1–38), tables and Internet Appendix I.1–I.6 (79 pages). The PDF has no date and no SSRN number.*

- **Design.**
  - **Sample:** 3,642 active U.S. equity mutual funds holding 6,626 stocks, 2010–2023, mostly traditional machine learning before generative AI (footnote 2).
  - **AI funds:** a fund becomes "AI-driven" in the quarter it first hires a manager with AI expertise, coded from biographies with GPT-5.1 Mini and checked by hand. By 2023 there are 172 AI funds, about 8% of funds and 5% of AUM ($2.2tn). A broader definition, adding prospectus text and patents, gives 239 funds and 9.2% ($4.5tn). Average AI-fund ownership of a stock is 3.3%. **This is low-φ evidence.**
  - **Horizon of information:** regressions of earnings changes 1–4, 5–8 and 9–12 quarters ahead on fund trades.
  - **Identification:**
    - matched difference-in-differences with no pre-trends;
    - a constant-holding design (same fund–stock pairs);
    - instruments: pre-2010 alumni links to AI-strong universities and distance to AI hubs, with a pre-period placebo;
    - quasi-experiments: the Transformer (2017) and the staggered arrival of satellite data.
- **Finds.**
  - **Turnover:** rises after adoption, from 0.598 to 0.811, against 0.600 to 0.607 for matched funds.
  - **Trades and future earnings:** after adoption, trades predict earnings news 1–4 quarters ahead more strongly and 9–12 quarters ahead more weakly. DiD +0.499 and −0.530; constant holdings +0.541 and −0.504. The IV and both quasi-experiments give the same pattern.
  - **Price informativeness** (Bai–Philippon–Savov, and future earnings response coefficients): higher for 1–4 quarters, lower for 9–12 quarters, including when an incumbent shareholder adopts AI.
  - **Investment–Q sensitivity** (R&D, CapEx and their sum) falls with AI-fund ownership in OLS, IV and the incumbent-shareholder DiD.
    - The paper does not discuss magnitudes. Taken at face value they are large. In the DiD, the R&D + CapEx sensitivity falls by 0.009 against a counterfactual of about 0.020. In the count-based OLS, each AI-fund holder lowers it by 0.004, against 0.017 at zero AI ownership.
  - **The authors' reading:** "short-termism" is a rational reallocation toward AI's comparative advantage at short horizons, not myopia (footnote 1).
  - **Footnote 8:** lower investment–Q sensitivity "does not necessarily imply reduced investment efficiency", because managers may rely more on internal information.
  - **Related work:** Dessaint, Foucault & Frésard (2024) find that alternative data reduces analysts' long-horizon forecast informativeness. Dugast & Foucault (2018) is the theory they cite for cheap low-precision signals crowding out precise ones.
- **For us (checked against the full text).**
  - **Endogenous H.** The realized horizon is a choice that responds to relative costs. This is transition evidence for endogenous H (open problem "Endogenous H and selection with feedback"). The path to a long H may run through a short-horizon phase. The paper is *not* evidence that H shrinks as capability grows, and it says AI may overcome its long-horizon limits. The first-pass reading holds.
  - **`prop:q_dwl`. Refinement of the first-pass correction.** The first pass said lower sensitivity "limits the deadweight loss" and that the paper qualifies `prop:q_dwl` "with the opposite sign". The full read and a derivation show what holds and what doesn't:
    - Script: `code/superintelligence/check_q_dwl_learning.py`; output: `data/superintelligence/results/q_dwl_learning.txt`.
    - **Setup.** `eq:q_dwl` assumes full reliance on the market-implied q (weight λ = 1). Suppose instead the firm knows the size σ_x of price errors and has its own signal with independent error σ_w. Its optimal weight is λ* = σ_w²/(σ_x² + σ_w²), and its loss is σ_x²σ_w²/(σ_x² + σ_w²)/(2φ_q), **capped at σ_w²/(2φ_q)**.
    - **What holds:** for a given price error, lower reliance lowers the loss. In the tex example at Π = 50 the loss falls from 500 bp to 19 bp if σ_w = 0.2, and stays below the 20 bp cap at any duration. So the duration amplification of `eq:q_dwl` is an upper bound.
    - **What doesn't:** the fall in sensitivity is the firm's response to *noisier* prices, and with optimal reliance the loss rises with σ_x. Lower investment–Q sensitivity is a symptom of lost price information, not evidence that the loss fell. The paper itself does not test investment efficiency (footnote 8).
    - **When the cap weakens:** if the firm's own error shares the price error, w = κx + v, the loss is σ_x²σ_v²/((1 − κ)²σ_x² + σ_v²)/(2φ_q). That holds even for a firm that knows κ and leans against the price. At κ = 1, where the firm runs the model that prices its shares, `eq:q_dwl` applies in full, as the tex's closing sentence says. At Π = 50 and σ_v = 0.2 the loss is 19 / 33 / 69 / 195 / 400 / 500 bp at κ = 0 / 0.25 / 0.5 / 0.75 / 0.9 / 1.
    - **So** the paper qualifies `prop:q_dwl` by showing that firms do not rely fully on prices. The qualification is a cap that depends on firms having information independent of the shared model. It is not a reversal of sign.
- **Draft text (not applied).**
  - **For the discussion after `prop:q_dwl`:** "Equation \eqref{eq:q_dwl} assumes that the firm invests fully on the market-implied \(q\). A firm that knows how noisy prices are and has information of its own puts less weight on the price, which caps its loss at the loss from its own information, so the duration amplification above is an upper bound. The cap shrinks to the extent that the firm's own information shares the market's error and disappears when the firm runs the model that prices its shares. Consistent with partial reliance, \citet{HuangYou2026} find that investment--\(q\) sensitivity falls when AI-adopting funds make prices less informative about long-horizon fundamentals; the lower sensitivity signals lost price information, not a smaller loss."
  - **For the open problem "Endogenous \(H\) and selection with feedback" (`sec7_conclusion.tex`) or `sec:foresight`:** "During the transition, AI has shortened the horizon of the information funds acquire: AI-adopting mutual funds trade more on earnings news one to four quarters ahead and less on news nine to twelve quarters ahead, and prices follow \citep{HuangYou2026}. The authors read this as a rational reallocation toward AI's comparative advantage, not as myopia, so the realized \(H\) responds to relative costs, and the path to a long \(H\) may run through a short-horizon phase."
  - Bib entry `HuangYou2026`: draft in §6.
- **Corrections.**
  - The first pass said "H can shrink even as capability grows" and read the paper as support for `prop:q_dwl`. Both were overstated or of the wrong sign.
  - Full read: "limits the deadweight loss … opposite sign" was itself too strong. Lower reliance caps the loss from a given error, but the loss from noisier prices still rises (see above).

### E. The AI transition, interest rates and valuation

Relevant tex: `rem:eis`, `thm:endo_gordon`, `thm:ai_transition`, `sec:private`.

#### Maresca (2026), *AGI Could Lower Interest Rates*

*Full read 2026-12-18: main text (pp. 1–27) of the June 6, 2026 version; of the literature review only §2.3 (limited participation) was read. Figures are not readable in our extraction, so transition-path numbers are taken from the text only.*

- **Model (§3).** Continuous time, built on Moll et al. (2022).
  - **Production:** Y = A[αK^η + (1−α)L^η]^(α̃/η) W̄^(1−α̃). The fixed factor W̄ rules out a growth singularity.
  - **Transformative AI** raises the capital–labor substitutability η from 0 (Cobb–Douglas) to 1 along a deterministic S-curve over 50 years, *fully anticipated* by agents. The labor share goes to 0, so aggregate human wealth H = (1 − α_gross)Y/(r_B − g) evaporates.
  - **Assets:** risky business equity (supply K + W̄) with return dR = r_K dt + ν dW. The risk is *idiosyncratic* creative destruction with ν = θ√r_K, so it rises with returns. Also zero-net-supply bonds and cash, which puts a floor of 0 on r_B.
  - **Agents:** a share χ are "Investors" who hold equity and bonds; 1 − χ are "Savers" restricted to bonds and cash. Both groups receive labor income (shares χ H and (1 − χ) H). Preferences are Epstein–Zin (γ = σ = 2, ρ = 0.01), with wealth-dissipation shocks at rate p = 0.06.
  - **Calibration:** χ = 0.10, about the share of households that actively trade equities. There is no aggregate risk and nothing to hedge with.
- **Results.**
  - **Balanced growth paths (Table 2):**

    | | Growth | r_K | r_B | Equity premium | Pareto tail |
    |---|---|---|---|---|---|
    | Before TAI | 2.1% | 10.8% | 5.1% | 5.7% | 1.62 |
    | After TAI | 11.5% | 21.1% | about 0.05% | 20.8% | 1.00 |

    After TAI the wealth distribution follows Zipf's law: wealth concentrates permanently among investors. He notes the 5.1% pre-TAI rate exceeds actual US real rates, since the model is stylized.
  - **Transition:**
    - r_B jumps to 3.4%, rises to 5.7% around year 15, then hits the zero bound around year 20 and stays there for most of the transition.
    - r_K peaks above 100% and growth above 70% near year 25.
    - Two channels: in the transition, savers buy bonds as a precaution while their human wealth evaporates; on the new growth path savers become negligible, and r_B is set by investors' growth and risk premium.
  - **Yields:** at year 0 they lie below 5.1% at every maturity, and the effect is muted. A 100-year transition gives yields 10–90 bp below the pre-TAI rate.
  - **TFP shocks (§5):** a permanent 25% rise in TFP growth raises r_B from 5.1% to 6.0% (+95 bp, in line with Chow et al.). The *source* of growth decides the sign: automation destroys human wealth, while TFP growth raises it.
- **For us (checked against the full text).**
  - **Gordon denominator.** r_K − g is 8.7 pp before and 9.6 pp after (Table 2). **Correction:** the first pass said about 9.1 → 9, from rounded numbers. The conclusion stands that divergence does not arrive sooner. But r_K includes compensation for undiversifiable idiosyncratic risk on one's own business, so it maps only loosely to the discount rate of our diversified Gordon market. Transition values of r_K − g are only in his figures.
  - In `thm:endo_gordon`, e is a shared *error* in perceived growth. Maresca assumes perfect foresight of the automation path (e = 0). So his yields do not identify dr/de for a shared error.
  - **Correction: "the two models sit at opposite ends of the participation assumption" holds only in part.** They differ in three ways:
    1. **Participation:** ours has full participation (workers with wealth share s_W hold stocks); his has 10% investors and 90% bond-only savers.
    2. **Displacement:** ours is a *traded* shock (AI capital outperforms when earnings fall), which creates the hedging tilt; his is deterministic and anticipated, so there is no hedging motive even for investors.
    3. **The safe rate:** ours is a fixed cash rate r; his is set in a bond market fed by human wealth.

    "Partial participation combines both channels" therefore needs all three changes, not participation alone.
  - **"Who owns the machine?"** This is the sharpest contrast. In ours, the displaced worker buys the stock of the machine that replaces her. In his, 90% of households cannot, so they become asymptotically negligible and wealth concentrates among investors (Zipf). Participation decides whether displacement hedging can happen at all.
  - **Two-step plan for the partial-participation draft.**
    - **Step 1, fixed r:** let a share φ of workers participate. Two inputs of `thm:ai_transition` change:
      - the hedge h_eff, carried only by participating workers;
      - the market's risk-bearing capacity (the Basak–Cuoco channel: non-participants absorb no equity risk), which acts on Δ and on the premium term in a₀.

      How exactly τ̄ enters `thm:clearing` under non-participation still has to be checked, and the signs derived.
    - **Step 2, Maresca's channel:** endogenous r via non-participants' bond demand lowers r, and therefore a₀. That needs a bond market and human wealth, which is a much larger extension.
  - **Complementarity.** `eq:ai_comp` = 2Δ/(2a₀ + Δ)², with a₀ = r + v(1+ρ)/(2τ̄) − g − e. Endogenous r moves a₀ down. Limited participation (lower effective τ̄) moves the premium term, and Δ, up. Higher growth moves a₀ down. So the sign is ambiguous, as noted before.
  - **Link to part (iv) of `thm:ai_transition`.** His Zipf concentration is ownership drift by *participation*, while ours is drift by *payout and bias*. These are two different routes to concentrated ownership of AI capital.
- **Action.** Discuss participation, and the traded versus anticipated nature of displacement, as the key assumptions of `thm:ai_transition`. The partial-participation extension becomes a new appendix (approved 2026-12-19; see the placement section).
- **Partial participation, step 1 (fixed r): derived 2026-12-18** (LOG entry 20; not in the tex).
  - **Script and output:** `code/superintelligence/check_partial_participation.py` writes `data/superintelligence/results/partial_participation.txt`.
  - **Setting.** As `thm:ai_transition`, except that only a share φ of workers' wealth can hold stocks. Non-participants hold cash (Maresca's savers). Owners participate fully. The cash rate r stays fixed.
  - **Substitution lemma.** `thm:clearing` aggregates first-order conditions over stockholders only, so μ = Σ(m − h̄_P)/τ̄_P with:
    - τ̄_P = s_P·τ̄, where s_P = 1 − s_W(1 − φ) is the participating wealth share;
    - h_P = φ·s_W(1 − θ_tr)·η, the hedge that participants carry.

    Every closed form in parts (i)–(ii) holds with τ̄ → s_Pτ̄ and h_eff → h_P. The proof in `app:ai_proof` uses nothing else. Participants are levered 1/s_P, since they borrow the non-participants' cash.
  - **Closed forms.** Write y = r − g − e.
    - m_A* − ½ = Δ·h_P/(2s_P·y + 2v/τ̄).
    - Symmetric premium v(1+ρ)/(2s_Pτ̄).
    - e_max = r − g + v(1+ρ)/(2s_Pτ̄).
    - d²m_A/(dh_P de) = 2s_PΔ/(2s_P·y + 2v/τ̄)².
    - Cost of exclusion for a non-participant at e = 0: L = h'μ + τ̄·μ'Σ⁻¹μ/2 + ‖h‖²/(2τ̄), with the hedging part ‖h‖²/(2τ̄) = Δ(1 − θ_tr)²η².
  - **Results, with proofs.**
    - **(a) The AI tilt rises strictly with φ.** Write T(φ) = m_A* − ½ ∝ φ/(2s_P·y + V), with V = 2v/τ̄. Then dT/dφ has the sign of 2y(1 − s_W) + V. Existence at φ = 1 needs y > −v(1+ρ)/(2τ̄) > −V/2, so that sign is positive. Existence at φ = 1 also implies existence for every φ ∈ [0, 1]: a₀ rises, and the bound on h_P is linear in φ.
    - **(b) Complementarity per unit of displacement exposure, d²m_A/(dη de) ∝ φ·s_P/(2s_P·y + V)², rises strictly with φ.** d ln/dφ = 1/φ + (s_W/s_P)(V − 2s_P·y)/(V + 2s_P·y) ≥ 1/φ − s_W/s_P > 0, because s_P > φ·s_W.
    - **(c) Basak–Cuoco at fixed r.** As φ falls the premium rises, multiples fall and e_max rises.
    - Asserted on 99 parameter sets (r 0–8%, g 0–5%, s_W 0.2–0.8, η 0.1–0.6) with φ on a 201-point grid.
  - **Checks (passed).**
    - φ = 1 reproduces every number in `sec6_market.tex`: multiples 27.78/22.73, m_A 55%, c 6.10/6.90%, α −53.8 and −94.3 bp, holdings 70/40% and 90/30%, GOP 80%, and the e = 1 pp cases 43.86, 1.632 and 1.941.
    - An independent solver that clears each group's dollar demands, without the lemma, matches it to 9·10⁻¹⁶ on a 90-point grid.
    - The physical-alpha closed form equals its definition, and complementarity equals its finite difference.
  - **Results at the tex baseline** (r = 2%, g = 2.5%, τ̄ = 0.5, s_W = 0.5, θ_tr = 0, e = 0):

| φ | s_P | Premium | Π_A / Π_T (η = 0.3) | m_A | α_A | Workers' share of AI capital | e_max | m_A at e = 0 → 1 pp (η = 0.6) |
|---|---|---|---|---|---|---|---|---|
| 1 | 1.00 | 4.50% | 27.78 / 22.73 | 55.0% | −53.8 bp | 63.6% | 4.0% | 60.0 → 62.0% |
| 0.5 | 0.75 | 6.00% | 19.12 / 17.33 | 52.4% | −38.0 bp | 42.9% | 5.5% | 54.9 → 55.6% |
| 0.25 | 0.625 | 7.20% | 15.30 / 14.57 | 51.2% | −23.4 bp | 25.9% | 6.7% | 52.4 → 52.7% |
| 0.1 | 0.55 | 8.18% | 13.14 / 12.89 | 50.5% | −10.8 bp | 11.8% | 7.7% | 51.0 → 51.1% |
| 0 | 0.50 | 9.00% | 11.76 / 11.76 | 50.0% | 0 | 0% | 8.5% | 50.0 → 50.0% |

  - **What it says.**
    - **The displacement channel needs participants.** AI's extra weight, its multiple premium, its negative alpha and workers' ownership of AI capital all shrink with φ and vanish in Maresca's corner (φ = 0). "The displaced worker buys the stock of the machine that replaces her" holds only for the workers who can buy stocks.
    - **Complementarity with shared optimism shrinks too.** At η = 0.6 a 1 pp shared error raises m_A by 2.0 pp at φ = 1 but only 0.1 pp at φ = 0.1. Per unit of the hedge participants actually carry, it falls roughly in proportion to s_P (5.56 → 2.84): a thinner risk-bearing base raises required returns and shortens duration.
    - **Fragility moves the other way at fixed r.** Valuation divergence needs a larger shared error (e_max 4.0% → 7.7% at φ = 0.1), because limited participation raises the premium. This is the step-1 result that step 2 can overturn: with an endogenous safe rate, non-participants' bond demand lowers r (Maresca), which lowers a₀ and e_max again.
    - **Excluded workers carry displacement unhedged:** Δ(1 − θ_tr)²η² a year, which is 36 bp at η = 0.3 and 144 bp at η = 0.6. The total cost of exclusion at fixed r (241–1044 bp) is dominated by forgone equity exposure, which grows as the premium rises. Fiscal insurance shrinks the hedging part by the factor (1 − θ_tr)².
  - **Draft remark for `sec:ai_transition`** (not applied): "If only a share φ of workers' wealth can hold stocks, the proposition holds with τ̄ replaced by s_Pτ̄, where s_P = 1 − s_W(1 − φ), and h_eff by φ s_W(1 − θ_tr)η. The AI tilt and its complementarity with shared optimism then shrink strictly with φ and vanish when displaced workers cannot buy equity, the limited-participation case studied by \citet{Maresca2026}. At a fixed cash rate the smaller risk-bearing base raises the equity premium; with an endogenous safe rate, non-participants' demand for safe assets would instead push r down."
- **Partial participation, step 2 (endogenous safe rate): derived 2026-12-18** (LOG entry 21; not in the tex).
  - **Script and output:** `code/superintelligence/check_participation_safe_rate.py` writes `data/superintelligence/results/participation_safe_rate.txt`.
  - **Safe-rate block.** Every agent has Epstein–Zin preferences: risk aversion 1/τ̄, EIS ψ, time preference δ. With constant perceived investment opportunities, the consumption–wealth ratio is κ_i = ψδ + (1 − ψ)(r + U_i*), where U_i* is the agent's optimized Sharpe–Tint value.
    - Labor income is consumed as it arrives, so the goods market reads D/P_tot = c̄ − g − e = Σ s_iκ_i.
    - Wealth shares stay fixed, as in the contemporaneous convention of sec3/sec6.
    - Non-participants earn r and carry their displacement exposure unhedged.
    - δ(ψ) is calibrated so that r = 2% at φ = 1, η = 0, e = 0, the tex baseline.
  - **It nests two known results:**
    - **The Ramsey rule in `rem:eis`:** at φ = 1, η = 0, r(e) = r₀ + e/ψ exactly, with r₀ = δ + g/ψ − (1 + 1/ψ)σ_M²/(2τ̄).
    - **Basak–Cuoco (1998), log case:** at ψ = 1, τ = 1, r = δ + g − σ_M²/s_P, with premium σ_M²/s_P.
  - **Closed forms.** Write χ = 1/ψ, π_s = v(1+ρ)/(2s_Pτ̄) for the symmetric premium, and N = (1 − φ)s_WΔ(1 − θ_tr)²η² for non-participants' unhedged displacement risk.
    - a₀ = A(e) + B(δm), with A(e) = δ − (1 − χ)(g + e − π_s/2 − N) and B(δm) = −2χΔ_Pδm(δm − h_P) + (χ − 1)Δ_P(δm² − h_P²).
    - δm = Δ_Ph_P/(2a₀ + Δ_P), as in `thm:ai_transition`; it holds for any r.
    - An equilibrium exists iff A(e) > 0, with a unique root for δm.
    - For ψ > 1, e_max = δψ/(ψ − 1) − g + v(1+ρ)/(4s_Pτ̄) + N. For ψ ≤ 1 there is no divergence under optimism.
  - **Checks (all passed).**
    - An independent solver uses each group's demand and its own consumption rule, with no aggregation algebra. It matches the closed form to 2·10⁻¹⁵ on 240 points.
    - At e_max: A = 0, a₀ → 0 and m_A → ½ + h_P just below it, and there is no equilibrium above it.
    - At ψ = 1, a₀ does not depend on e.
    - ψ = ∞ equals ψ = 10¹².
    - The implicit derivative matches finite differences.
    - The monotonicity claims hold on a φ grid for every ψ.
  - **Results** (η = 0.3, e = 0; Π_A / Π_T; e_max in brackets):

| φ | Step 1 (r = 2%) | ψ = 0.5 (Maresca's EIS) | ψ = 1 | ψ = 1.5 | ψ = 3 | ψ = ∞ |
|---|---|---|---|---|---|---|
| 1 | r 2.00%: 27.8 / 22.7 [4.0%] | r 2.00%: 27.8 / 22.7 [none] | r 2.04%: 27.5 / 22.5 [none] | r 2.05%: 27.4 / 22.5 [12.0%] | r 2.07%: 27.3 / 22.4 [6.0%] | r 2.08%: 27.2 / 22.3 [4.0%] |
| 0.5 | r 2.00%: 19.1 / 17.3 [5.5%] | r −0.33%: 33.9 / 29.6 [none] | r 0.51%: 26.5 / 23.5 [none] | r 0.80%: 24.7 / 22.0 [12.8%] | r 1.08%: 23.1 / 20.7 [6.8%] | r 1.37%: 21.7 / 19.5 [4.8%] |
| 0.1 | r 2.00%: 13.1 / 12.9 [7.7%] | r −3.68%: 51.1 / 49.1 [none] | r −1.68%: 25.4 / 24.6 [none] | r −1.01%: 21.7 / 21.1 [14.0%] | r −0.35%: 19.0 / 18.5 [8.0%] | r 0.32%: 16.9 / 16.5 [6.0%] |

  - **What it says.**
    - **The safe rate falls with limited participation for every EIS.** This is the Basak–Cuoco channel: when the premium rises by dπ (at η = 0), r falls by (1 + 1/ψ)/2·dπ. It is Maresca's sign. r turns negative at low φ because our model has no zero lower bound.
    - **Whether valuations rise or fall depends on the EIS.** The required return, and with it a₀, moves by (1 − 1/ψ)/2·dπ:
      - ψ > 1: multiples fall, in step 1's direction but damped;
      - ψ = 1: unchanged;
      - ψ < 1: multiples rise. At Maresca's EIS of 0.5, Π_A goes from 27.8 to 51.1 at φ = 0.1.

      So the step-1 statement "multiples fall" needs ψ > 1.
    - **Fragility to shared optimism, the step-1 question.**
      - Divergence under optimism exists only for ψ > 1, as in `rem:eis`.
      - There, limited participation raises e_max by **half** the step-1 amount, for every ψ (2.00 against 3.68 pp from φ = 1 to 0.1 at η = 0.3), plus N.
      - So the falling-r channel halves step 1's result but does not overturn it. Limited participation still makes the AI market less fragile to shared optimism.
    - **The AI tilt still needs participants.** It is zero at φ = 0 and rises with φ for every ψ.
    - **New caveat for `thm:ai_transition`, which applies at full participation too.**
      - Complementarity with shared optimism (`eq:ai_comp`) has the sign of net optimism, 1 − 1/ψ: it vanishes exactly at ψ = 1 and reverses at ψ < 1.
      - Its size is about (1 − 1/ψ) times the fixed-r value at the same a₀, damped a further 10–26% for ψ > 1 by the tilt's feedback on r.
      - At φ = 1, η = 0.6: −2.47 (ψ = 0.5), 0 (ψ = 1), 0.73 (ψ = 1.5), 1.42 (ψ = 3), 2.05 (ψ = ∞), against 2.78 with r fixed.
      - So `eq:ai_comp` is a fixed-r (or ψ > 1) result, exactly like simultaneous divergence in `rem:eis`.
    - **Refinement for case (b) of `rem:eis`.** "A pegged rate as ψ → ∞" holds for the reduced-form Ramsey rule. In the Epstein–Zin closure, ψ → ∞ pins the aggregate certainty-equivalent return r + Ū = δ, not r. Once participation or hedges matter, r still moves (e_max is 4.84% at φ = 0.5, against 5.50% with r pegged). A pegged rate (monetary policy, storage) is step 1.
    - **The AI transition itself moves r little.** At fixed φ, raising η lowers r only if ψ < 1 and φ < 1 (−33 bp at φ = 0.5 for η from 0 to 0.6). Otherwise it raises r slightly (+16 to +32 bp at φ = 1). The large falls in r above are a level effect of participation, not of the transition. Maresca's big transition effect comes from the human-wealth channel, which is not modeled here.
    - **N raises r if ψ > 1 and lowers it if ψ < 1.** The monograph's exposure is per dollar of wealth, so it acts like return risk. Additive labor-income risk would bring precautionary saving, and a lower r, for any ψ.
  - **Draft sentence for `sec:ai_transition`** (not applied): "The complementarity in \eqref{eq:ai_comp} holds at a fixed cash rate. If r follows the Ramsey rule of \Cref{rem:eis}, shared optimism enters through net optimism (1 − ψ_EIS⁻¹)e, so the complementarity vanishes under log utility and reverses sign when ψ_EIS < 1. Limited stock-market participation lowers the safe rate for every ψ_EIS \citep{BasakCuoco1998}. It raises valuations only if ψ_EIS < 1; when ψ_EIS > 1 it still delays valuation divergence, by half as much as at a fixed cash rate."
    - `BasakCuoco1998` is not in the bib; a draft entry is in §6. Its metadata and the log-case formula used as a check come from memory, because we have no PDF, so verify both against the paper before applying.
  - **Not included (a possible step 3):** Maresca's human-wealth level channel, where the labor share falls and human wealth evaporates. It concerns the labor share rather than participation, and needs a block for human wealth (for example perpetual youth).
- **Corrections (first pass).**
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

#### Korinek (2025), *Valuing AGI and an Analysis of OpenAI's Capital Structure*

*Full read 2026-12-19: all 11 pages (April 2025 version). A policy note: a back-of-envelope discounted-cash-flow valuation built on assumed scenarios, with no equilibrium model.*

- **What it does.**
  - **The value of AGI.** He values the extra US output from AGI in three equally likely scenarios (bust and two AGI scenarios from Korinek & Suh 2024).
    - The discount rate is market-based. The cash flows run 30 explicit years, after which the output gain is held constant (terminal value ΔY₃₀/r), because AGI growth above the discount rate would make the sum diverge.
    - Result: $1.25 quadrillion (baseline AGI at 12%) to $71 quadrillion (aggressive AGI at 4%); the bust scenario is worth about zero.
  - **Consumption-based check** (β = 0.96, γ = 2, consumption equal to GDP). It gives annualized discount rates of 50% and 38% in the two AGI scenarios, and 30-year risk-free rates above 11%. That is counterfactual, so bond markets do not expect AGI (as in Chow et al.), and he sets this approach aside.
  - **The value of a lab** is p × v × V₀, with p = 0.3 for each of the two leading labs and an extraction share v = 0.05. At 12% that gives $30.92tn per lab (verified: (1,249 + 4,935)/3 × 0.3 × 0.05).
  - **OpenAI.** Microsoft's capped claims ($100bn on $1bn invested, $134.5bn on $10bn) would convert to under 1% of the equity (0.2% for the first claim). The non-profit holds the upside as a call option.
  - **Non-profit versus for-profit.** For-profit gains in shareholder value come from ignoring externalities or distribution.
  - **Insurance value.** Equity in an AGI lab hedges the devaluation of labor and of conventional assets, so a non-profit might discount at 8% instead of 12%, which gives $97.2tn.
- **Relevance: low.** The paper adds no mechanism we lack. Three small uses survive the check.
  - **Duration and divergence (`sec:endo_gordon`, `rem:eis`).**
    - Valuations of AGI at fixed rates have extreme duration. Cutting the rate from 12% to 8% multiplies the lab value by 3.14, an average semi-elasticity of about 29 years. Cutting from 12% to 4% multiplies V₀ by 14–15 (about 33 years).
    - He truncates at 30 years because growth above the discount rate makes the sum diverge. That is the e_max divergence of `thm:endo_gordon`.
    - His own consumption-based check, with γ = 2 (ψ = 0.5 under CRRA), is case (c) of `rem:eis`: rates rise by more than growth, and the divergence disappears. So his fixed-rate numbers are the pegged-rate case, which `rem:eis` already flags as conditional.
    - The tex's own example (Π = 25 / 50, e = 1 pp) does the analytical work. Korinek would at most be a one-line illustration from the real world, so no numerical-example script is needed.
  - **Insurance value (`thm:ai_transition`).** His insurance argument is the hedging channel of `thm:ai_transition` ("the displaced worker buys the stock of the machine that replaces her"), applied as a cut in the discount rate. The tex cites Berg et al. (2026) for the individual channel.
    - **Size check.** At the tex baseline (h_eff = 0.15), the market-clearing discount is c_T − c_A = 0.8 pp (6.10% against 6.90%), and 1.6 pp at h_eff = 0.30. His 4 pp would need h_eff = 0.75, five times the baseline (the model admits values up to 1.5).
    - His 4 pp is a non-profit's social discount rate, not a market price.
  - **Who owns the machine (our observation, not Korinek's claim).**
    - If the value of AGI accrues to private or non-profit-controlled labs, the traded stock A in `thm:ai_transition` is a poor proxy for it, and more of the displacement shock is unspanned (component (b), η_⊥).
    - The link to `sec:private` is weaker than the first pass said. His for-profit versus non-profit point is a kind of control-contingent value, but `sec:private` is about valuations compressing under shared analysis.
  - **Context, from memory and unverified.** OpenAI's October 2025 recapitalization gave Microsoft about 27% of the for-profit, at a valuation near $0.5tn. That is far from Korinek's "under 1%" at $31tn. Market prices did not embed his valuation of AGI, in line with his own bond-market point.
- **Corrections.**
  - **"AI capital is the long-duration stock A in `thm:ai_transition`."** A and T have identical fundamentals by assumption. A's longer duration (Π_A* > Π_T*) is an equilibrium result of the hedge, so what maps onto A is Korinek's insurance discount, not his growth scenarios.
  - **"The sensitivity to the discount rate is a numerical example of duration amplification."** That holds only at fixed rates, the pegged-rate case of `rem:eis`. Under his own consumption-based check the amplification reverses, and the tex already has its own example.
  - **$97.2tn** uses a non-profit's insurance-adjusted social discount rate; it is not a market valuation.
  - The first-pass correction stands: $30.9tn is per lab (each of the two leading labs, p = 0.3).
- **Action (downgraded).** No script and no appendix. Two optional citations:
  - in `rem:eis`, next to Chow–Halperin–Mazlish, as a fixed-rate valuation of AGI that needs truncation;
  - after `thm:ai_transition`, next to Berg et al., for the insurance value of equity in AI labs.
- **Draft text (optional, not applied).**
  - **`rem:eis`, after case (c):** "Valuations of artificial general intelligence at fixed discount rates run into exactly this divergence: \citet{Korinek2025} holds the output gain constant after 30 years to keep the sum finite, while his own consumption-based check, with relative risk aversion of 2, would put 30-year real rates above \(11\%\)."
  - **After `thm:ai_transition`, after the sentence citing Berg et al.:** "\citet{Korinek2025} applies the same insurance logic to stakes in AI labs, discounting them at \(8\%\) rather than \(12\%\); at our baseline the market-clearing hedging discount is \(0.8\)~pp (\(1.6\)~pp at \(h_{\rm eff}=0.30\))."
  - Bib entry `Korinek2025`: draft in §6.

### F. Measuring adoption

Relevant tex: open problem 1, `app:perturb`.

#### Cheng, Lin & Zhao (2025), *Does Generative AI Facilitate Investor Trading? Early Evidence from ChatGPT Outages* (Journal of Accounting and Economics)

*Full read 2026-12-19 of our PDF: the June 2024 working paper (SMU series, February 2025; 52 pages with tables and appendices). The paper is published as Journal of Accounting and Economics 80(2), 101821 (2025), per IDEAS/RePEc. The published abstract adds a stronger effect for firms with more transient institutional ownership and does not mention spreads. Check numbers against the published version before citing them.*

- **Design.**
  - **Events:** eight ChatGPT outages ("major", some with partial periods) that overlap U.S. trading hours, February–August 2023, from OpenAI's incident reports. They last 8–270 minutes (98 on average), on different days of the week and at different times of day.
  - **Comparison:** each stock's 5-minute intervals during an outage against the same intervals on the previous five trading days. Firm and interval fixed effects, standard errors clustered by firm and date.
  - **Sample:** 2.0 million stock–interval observations, 2,553 stocks.
- **Finds** (draft numbers; the percentages of means are ours).
  - **Volume:** −0.087 per 5-minute interval, which the authors report as 5.6% of a standard deviation. That is **10% of mean volume** (0.872).
    - Robust to share and trade counts and to outage-by-firm-by-interval fixed effects.
    - No drop on the day before, and none in the hour before or after.
    - Stronger for firms with news released that day before the outage ended.
    - **Who:** non-retail volume falls by 10.2% of its mean, retail by 8.6% (Boehmer et al. classification). Non-retail trades are 94% of the drop.
    - Untabulated: API outages show only weak evidence of a decline; no difference before and after GPT-4.
  - **Trading impact:** relative to means, per-trade 5-minute price impact −14%, return variance −7%, bid-ask spread −4%. The authors read this as less informed trading.
  - **Exposure measure:** each firm's average volume drop over the eight outages. Higher for firms with more institutional ownership and analysts, intangible assets, volatile returns, advertising, leverage and book-to-market.
    - **Long run:** in a difference-in-differences around ChatGPT's release (2022 against 2023), high-exposure firms gain price informativeness (Bai–Philippon–Savov; t = 1.9–2.6) and lose synchronicity.
    - The authors stress selection: exposure is chosen.
  - **Secondary report, not verified:** the SMU press release on the published version says the decline starts about 30 minutes into an outage (processing, not execution) and gives different durations (about 18 minutes to 4 hours).
- **Caveats (ours).**
  - Eight events, so the date clusters are few for two-way clustering.
  - A temporary outage may delay trades rather than cancel them.
  - Substitution to other tools biases the effect toward zero.
- **For us (checked against the full text, the tex and the algebra).**
  - **What outages measure (confirmed).** Outages measure the real-time reliance of human traders on one chatbot interface (API outages barely register): the assistant layer of the Huang et al. entry, not delegation. It is a share of trading flow over hours, not the wealth share φ at portfolio horizons.
  - **`app:perturb` (refined).**
    - `app:perturb` says φ needs response magnitudes and deployment weights p_j, not only the directional correlation of revisions. It also says every test in its panel holds prices fixed, so the equilibrium effect of moving φ needs an artificial market.
    - An outage complements both. It is a real-market removal of one provider, so equilibrium outcomes (volume, impact, variance, spreads) are observed, and it measures volume-weighted reliance on that provider.
    - It identifies neither φ nor direction, and its horizon is minutes to hours.
  - **The model layer is not atomistic.** `sec1_intro.tex:150` says "each manager may be atomistic, while the model is not". A single provider's outage moving market volume by about 10% is direct evidence of that.
    - The failure mode is a *common absence*: less informed trading, narrower spreads, no sign of disorder. That differs from our monoculture, a *common error*.
    - So the first pass's "empirical weight to concerns about concentration among AI providers" holds for dependence on one provider, not for instability.
    - The tex has no outage or operational channel.
  - **Read through `prop:kyle_mono`** (script `code/superintelligence/check_outage_kyle.py`, output `data/superintelligence/results/outage_kyle.txt`).
    - An outage removes informed managers, so N falls. Informed order flow (σ_u²[1 + (N − 1)ρ_y]), price informativeness R² and price variance fall for every N, consistent with the paper.
    - λ_K is hump-shaped in N with its peak at N* = (2 − ρ_y)/ρ_y: 3 at ρ_y = 0.5, 1.5 at ρ_y = 0.8. Since Π_inf = λ_Kσ_u², above N* fewer competitors raise informed profits and λ_K.
      - So with many informed managers sharing a model, an outage should *raise* Kyle's λ.
      - In the script, a 10% cut in N lowers λ_K by 3% at N = 2, ρ_y = 0.25, and raises it by 5% at N = 100, ρ_y = 0.8.
    - The paper's price impact is a realized per-trade measure that also falls by composition when uninformed trades gain share. So the observed fall in impact and spreads is no test of N against N*.
    - Closed forms checked against simulated equilibrium strategies; the peak location is checked on a grid.
  - **Long-run informativeness.** It fits assistance lowering the consensus error e_H, as in `check_topic_coverage.py` (Huang et al. entry). The design is selected, which the authors say themselves.
  - **A tension worth noting, not resolving.** Here spreads are *lower* without ChatGPT within the day. Huang et al. find information asymmetry falls more after earnings announcements after ChatGPT's release. The horizons and measures differ: intraday adverse selection from informed trading versus post-announcement asymmetry.
  - **Open problem 1.** The first-pass action does not hold up. That problem asks whether learning is stable when no system knows φ; outages show that reliance on one provider is partly observable *ex post*, which is not φ. Mention in `app:perturb` only.
- **Draft text (not applied).**
  - **`app:perturb`, after the paragraph on deployment weights:** "Outages of a widely used provider offer a complementary, market-side perturbation: they remove one provider's tool from the live market for minutes to hours, so equilibrium outcomes can be observed. \citet{ChengLinZhao2025} find that trading volume, short-run price impact and return variance fall during eight ChatGPT outages in 2023. Such events measure how much trading relied on one provider at that moment, mostly human traders using an assistant; they identify neither the wealth share \(\phi\) nor the direction of revisions, and a temporary outage may delay rather than cancel trades."
  - **Optional, `sec1_intro.tex:150`, after "while the model is not":** "(a single provider's outage visibly lowers market-wide trading volume; \citealp{ChengLinZhao2025})".
  - Bib entry `ChengLinZhao2025`: draft in §6.
- **Corrections.**
  - The first pass said outages "identify φ provider by provider". That was overstated.
  - Full read:
    - the year and status were wrong (published, JAE 2025);
    - the drop is 10% of mean volume, and 94% of it is non-retail;
    - "concentration concerns" holds for dependence, not instability;
    - the open-problem-1 link does not hold;
    - falling price impact is not a clean Kyle test.

---

## 4. Overview of first-pass corrections

| Paper | First-pass claim | Status |
|---|---|---|
| Maresca | New case (d) in `rem:eis`: falling r brings divergence sooner | Wrong. The premium rises, and c − g stays at about 9 pp |
| Maresca | Endogenous r strengthens complementarity in `thm:ai_transition` | Not derived; sign ambiguous |
| Maresca | c − g stays at about 9 pp (9.1 → 9) | r_K − g is 8.7 → 9.6 pp (Table 2). The conclusion stands, but r_K includes idiosyncratic-risk compensation (full read) |
| Maresca | The models sit at opposite ends of participation | Partly. They also differ in displacement (traded versus anticipated) and in the safe rate (fixed versus endogenous) (full read) |
| Brunnermeier | Tension with disclosing φ | Wrong. His opacity is about central-bank communication |
| Brunnermeier | (Correction above) "The aggregate reaction function cannot be inverted" is not his wording; the menu as listed | Over-corrected: he says the signal-to-price mapping "cannot be inverted". The menu was incomplete. His DGJ citation for pump-and-dump schemes is not supported by DGJ (full read) |
| Dou–Goldstein–Ji | Monoculture weakens price-trigger collusion | Backwards. Their traders share identical information |
| Dou–Goldstein–Ji | Add a "learned restraint" axis | Already in `tab:kyle_2x2` |
| Dou–Goldstein–Ji | Kyle-specific evidence for rational collusion | Only partly. Price triggers work only where prices are set mainly by inventory clearing (ξ ≫ θ). Under Kyle pricing they find over-pruning only (full read) |
| Dou–Goldstein–Ji | Collusion falls as I rises | Only for I ≥ 4 in their price-trigger simulations; no decline is reported below I = 4, which fits our stage 2 (full read) |
| Dou–Goldstein–Ji | Over-pruning is an exploration failure a superintelligent learner avoids | They call it generic to RL. That a model-based learner avoids it is our assumption (full read) |
| Colliard–Foucault–Lovo | AI market maker raises λ_K and lowers informativeness | Not in the paper |
| Colliard–Foucault–Lovo | Asymmetric spreads resemble our negative skewness | Dropped |
| Kim et al. | Never score with a same-family LLM judge | Irrelevant; `app:score` has no judge |
| Kim et al. | Implication for the R² limit in `prop:kyle_mono` | Non sequitur |
| Kim et al. | Shared-error shares of 0.40 (HELM) and 0.34 (HuggingFace) | Linear excess shares, not variance shares; the latent ρ is about 0.4–0.5 and 0.5–0.6 (full read) |
| Kim et al. | RESUMES: mean residual correlation of about 0.65 | It is the regression intercept; no mean is reported (full read) |
| Goel et al. | Pooling infeasible; competition removes diversity | Misread. It corresponds to our K^lic tier |
| Goel et al. | (Correction above) It corresponds to our K^lic tier | One route only (packaging). The MMLU evidence reflects shared errors: ρ ≈ 0.8 among frontier models. "Only below the frontier" is too strong but not baseless (full read) |
| Chen–Sialm–Xu | Alpha comovement cannot detect a shared model | Wrong. It can at low to intermediate φ |
| Chen–Sialm–Xu | Decline fits (1−φ) in `prop:phase` | Wrong term. It must be ‖e_H − e_SI‖ |
| Chen–Sialm–Xu | (Correction above) Alpha comovement detects a shared residual error; AI funds are not a monoculture; it misses beta errors, uniform level errors (wᵀ(e·1) = 0) and φ → 1 | Too broad. It detects only the common departure from the consensus outside the factor span: low comovement does not bound ρ; the uniform-error reason was wrong (`check_alpha_comovement.py`, full read) |
| Chen–Sialm–Xu | The decline must come from ‖e_H − e_SI‖, not φ | A question of labels (effective φ includes undisclosed ML capital); decreasing returns to scale are a third candidate (full read) |
| Koijen–Levy | Adopt the benchmark for `app:score` | Wrong. It is exposed to our kind of reflexivity |
| Huang et al. | Counter-evidence; revise "falling disagreement" | Overstated. It speaks to a different layer |
| Huang et al. | (Correction above) We model the human layer only through preferences and hedges, not beliefs; users are mainly retail; AI tone shows compression | Wrong: `prop:phase` has legacy beliefs (e_j, e_H, V_H), held fixed; the paper does not identify users as retail; predictive tone shows accuracy. The pattern needs no behavioural bias (`check_topic_coverage.py`, full read) |
| Huang & You | H shrinks with capability; supports `prop:q_dwl` | Overstated, and the sign on `q_dwl` is opposite |
| Huang & You | Lower investment–Q sensitivity limits the loss; opposite sign for `q_dwl` | Too strong. Reliance below one caps the loss from a given error at the firm's own-information loss, but the loss from noisier prices rises (full read, `check_q_dwl_learning.py`) |
| Cheng–Lin–Zhao | Outages identify φ | Overstated |
| Cheng–Lin–Zhao | (Correction above) Working paper 2024; outages give empirical weight to provider-concentration concerns; mention in open problem 1 | Published, JAE 2025. Dependence, not instability (spreads narrow); the open-problem-1 link does not hold; falling price impact is not a clean test of `prop:kyle_mono` (`check_outage_kyle.py`, full read) |
| Korinek | $30tn for the labs together, mostly private | Misattributed |
| Korinek | AI capital is the long-duration stock A in `thm:ai_transition` | Wrong. A and T have identical fundamentals; A's longer duration comes from the hedge in equilibrium (full read) |
| Korinek | Discount-rate sensitivity is a numerical example of duration amplification | Only at fixed rates (pegged-rate case of `rem:eis`); his own consumption-based check reverses it, and the tex has its own example (full read) |
| Meng–Chen | Illustrates the detection clock | Different statistic |
| Da–Nagel–Xiu | "Third reading" of Chernov et al. | Not new. Its real value is positioning and the unknown-direction row |

---

## 5. Open items

- [x] Read Da–Nagel–Xiu in full (main text; the appendix is not in our PDF).
- [x] Read Ingersoll (1984): his Theorem 1 contains our projection and the residual term of eq:apt_kappa; the exact factor term is not in his paper.
- [x] Derive and script the unknown-direction rows for `tab:detection`, dense and sparse (LOG entry 15; draft Panel C in §3A, not applied).
- [x] Compute an S_OPT (exploitation) column from DNX Corollary 2 (LOG entry 16).
- [x] Dou–Goldstein–Ji stage 1: static collusion benchmark (LOG entry 16).
- [x] Dou–Goldstein–Ji stage 2: repeated Kyle game with noisy public monitoring (LOG entry 17). Approved 2026-12-19 as a new appendix (placement section). Open extensions: private monitoring, review strategies, Dou et al.'s market structure.
- [x] Literature check for the collusion benchmark (Holden–Subrahmanyam 1992, Foster–Viswanathan 1996): done.
- [x] Rerun the `prop:diversity` calibration with a sensitivity range in ρ, using a script (`check_diversity_calibration.py`, LOG entry 10).
- [x] Choose the baseline ρ for `prop:diversity`: ρ = 0.5.
- [ ] Apply the ρ = 0.5 draft to `sec4_portfolio.tex` and `check_monograph.py` (§6; drafted, not applied).
- [ ] Make `tab:kyle_2x2` consistent with ρ = 0.5 (§6; drafted, not applied).
- [x] Check the example after `prop:phase` and `cor:finite_N`. A paragraph is drafted in §6, not applied. With a common human share ρ_H, the paradox needs σ_H²[ρ_H + (1−ρ_H)/N] < σ_AI² < σ_H². In the figure's example it fails once ρ_H > 11% unless the shared system inherits the human core.
- [ ] Decide whether the intro and conclusion should qualify "destroys the wisdom of crowds" (holds for the errors that differ across people).
- [x] Partial participation, step 1 (fixed r): substitution lemma and comparative statics, scripted (LOG entry 20).
- [x] Partial participation, step 2 (endogenous safe rate, Epstein–Zin closure): scripted (LOG entry 21).
- [x] Decide whether the partial-participation version of `thm:ai_transition` (steps 1–2, bridging to Maresca) becomes an appendix: yes, a new appendix file (approved 2026-12-19). Step 3 (human-wealth level channel) is optional.
- [ ] Draft the two new appendices (partial participation; tacit collusion with a shared model) and the three additions to existing appendices listed in the placement section.
- [ ] Apply the main-text items in the order of application given in the placement section.
- [ ] Verify Basak–Cuoco (1998) against the paper: the bib metadata and the log-utility formulas r = δ + μ_c − σ_c²/λ and premium σ_c²/λ, which step 2 uses as a check (no PDF yet).
- [ ] Decide whether `thm:ai_transition` gets the caveat that `eq:ai_comp` holds at fixed r (or ψ > 1), and whether case (b) of `rem:eis` should drop "a pegged rate as ψ → ∞" (step 2).
- [x] Full read of Dou–Goldstein–Ji (main text; Online Appendix not in our PDF). Three corrections recorded in §3C and §4.
- [x] Full read of Maresca (figures not readable). Corrections in §3E and §4; two-step plan for the partial-participation draft.
- [x] Full read of Kim et al. (LOG entry 22): mapping corrected, ρ = 0.5 confirmed, revised sentence for the `prop:diversity` draft in §6.
- [x] Full read of Huang & You (LOG entry 23): `prop:q_dwl` refinement derived and scripted; draft text for `prop:q_dwl` and the endogenous-H open problem, bib draft in §6.
- [x] Full read of Goel et al. (LOG entry 24): ρ ≈ 0.8 among frontier models from the union and override counts (`check_goel_union.py`); K^lic reading refined; optional clauses and bib draft in §3B and §6.
- [x] Full read of Brunnermeier (LOG entry 29): open problem 5 extension, optional `prop:diversity` validator sentence, `app:perturb` caveat, scope sentence and bib draft.
- [x] Full read of Cheng–Lin–Zhao (LOG entry 28): publication confirmed (JAE 2025); outage read through `prop:kyle_mono` (`check_outage_kyle.py`); `app:perturb` paragraph, optional `sec1_intro.tex:150` clause and bib draft.
- [x] Full read of Huang, Shao, Song, Wang & Xue (LOG entry 27): selective-coverage model scripted (`check_topic_coverage.py`); `sec:forces` scope note, optional `sec3_pricing.tex:207` qualifier, optional `prop:phase` remark and bib draft.
- [x] Full read of Chen–Sialm–Xu (LOG entry 26): what alpha comovement measures derived and scripted (`check_alpha_comovement.py`); `sec:id_summary` paragraph, optional `tab:id_wall` row and bib draft.
- [x] Full read of Korinek (LOG entry 25): low relevance; the planned numerical example for `sec:endo_gordon` is dropped; two optional citations and a bib draft.
- [ ] The planned full reads are done (Brunnermeier was the last, LOG entry 29). Six entries still rest on abstracts, introductions and targeted passages: Meng & Chen, Lopez-Lira & Tang, Koijen & Levy, Colliard–Foucault–Lovo, Andrews & Farboodi, and Chow–Halperin–Mazlish. Their actions are citations or one scope sentence. Check the cited claims against the full paper before applying them.

---

## 6. Proposed tex changes (drafted 2026-12-18, not applied)

These edits were made to the tex by mistake and then reverted. They are kept here as proposals only.

- Each block is a unified diff against commit `3abe268`. To apply one later, save the block to a file and run `git apply` on it.
- The matching generator code (ρ = 0.5 block, Kyle rows, common-human-error check) was reverted too. It must be restored together with the tex. It is saved as `code/superintelligence/drafts/check_monograph_rho05.patch` (copied from the session scratchpad on 2026-12-19; it changes `check_monograph.py` and `monograph.txt` and applies cleanly to the current tree).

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

**Revision after the full read of Kim et al. (2026-12-18, LOG entry 22).** In the diff above, the clause "a shared-error share of about \(0.40\) (about \(0.34\) on a larger leaderboard), and more accurate models make more correlated errors \citep{KimEtAl2025}, so frontier models sit above these averages" quotes the linear excess share, which is not a variance share (§3B). Before applying, replace the sentence from "Cross-model evidence" to "averages." with:

> Cross-model evidence disciplines this share: when two large language models both answer a HELM question wrongly, they choose the same wrong answer \(60\%\) of the time against \(1/3\) at random, and more accurate models make more correlated errors \citep{KimEtAl2025}. In a latent-error model of multiple-choice answers, this agreement and the paper's two other datasets imply a common share of about \(40\)--\(60\%\) for the average pair of models from different providers and more for accurate pairs, so \(\rho=50\%\) is a central and, for frontier models, conservative choice.

The line count changes, so re-create the hunk with `git diff` after editing rather than applying the block as is.

**Optional addendum after the full read of Goel et al. (2026-12-18, LOG entry 24).** To quote the frontier evidence as well, append the clause from the Goel entry (§3B) to the sentence above, before its final full stop, and add `GoelEtAl2026` to the bib (draft below).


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

New entry `GoelEtAl2026`, cited by the optional Goel clauses (§3B). Metadata from the arXiv PDF (v1, 7 December 2026).

```bibtex
@misc{GoelEtAl2026,
  author       = {Goel, Surbhi and Jagadeesan, Meena and Kearns, Michael and Pi, Sophia and Roth, Aaron},
  title        = {The {AI} Efficient Market Hypothesis: Ensemble Arbitrage and Model Monoculture},
  howpublished = {arXiv preprint 2612.11677},
  year         = {2026}
}
```

New entry `Brunnermeier2026`, cited by the open-problem-5 clause (§3C). Metadata from the PDF ("working outline v014a", embargoed until 29 August 2026). Check for a final version in the symposium proceedings before applying.

```bibtex
@misc{Brunnermeier2026,
  author       = {Brunnermeier, Markus K.},
  title        = {Artificial Intelligence and the Brave New World in Finance},
  howpublished = {Paper prepared for the Jackson Hole Economic Policy Symposium, Federal Reserve Bank of Kansas City, August},
  year         = {2026}
}
```

New entry `ChengLinZhao2025`, cited by the `app:perturb` paragraph (§3F). Metadata from IDEAS/RePEc for the published version; our PDF is the 2024 working paper. The style follows the bib's other @article entries (article number in `pages`).

```bibtex
@article{ChengLinZhao2025,
  author  = {Cheng, Qiang and Lin, Pengkai and Zhao, Yue},
  title   = {Does Generative {AI} Facilitate Investor Trading? {E}arly Evidence from {ChatGPT} Outages},
  journal = {Journal of Accounting and Economics},
  year    = {2025},
  volume  = {80},
  number  = {2},
  pages   = {101821},
  doi     = {10.1016/j.jacceco.2025.101821}
}
```

New entry `HuangEtAl2026`, cited by the `sec:forces` scope note (§3D). Metadata from the arXiv PDF (v1, 2 September 2026). The key is free: the bib has no Huang entry, and the Huang & You draft uses `HuangYou2026`.

```bibtex
@misc{HuangEtAl2026,
  author       = {Huang, Shiyang and Shao, Zhenghan and Song, Yalin and Wang, Tianyu and Xue, Jian},
  title        = {Does Artificial Intelligence Reduce Investor Disagreement? {E}vidence from Human-{AI} Interactions Data},
  howpublished = {arXiv preprint 2612.15547},
  year         = {2026}
}
```

New entry `ChenSialmXu2026`, cited by the `sec:id_summary` paragraph (§3B). Metadata from the PDF (NBER Working Paper 35273, May 2026). The style follows the bib's other NBER entries.

```bibtex
@misc{ChenSialmXu2026,
  author       = {Chen, Shuang and Sialm, Clemens and Xu, David X.},
  title        = {The Growth and Performance of Artificial Intelligence in Asset Management},
  howpublished = {Working paper, May (NBER Working Paper 35273)},
  year         = {2026}
}
```

New entry `Korinek2025`, cited only by the optional Korinek sentences (§3E). Metadata from the PDF (April 2025; no series number printed).

```bibtex
@misc{Korinek2025,
  author       = {Korinek, Anton},
  title        = {Valuing {AGI} and an Analysis of {OpenAI}'s Capital Structure},
  howpublished = {Working paper, University of Virginia and Brookings, April},
  year         = {2025}
}
```

New entry `HuangYou2026`, cited by the two Huang & You drafts (§3D). The PDF has no date and no paper number. The year comes from the file name, so check SSRN before applying.

```bibtex
@misc{HuangYou2026,
  author       = {Huang, Xiang and You, Haifeng},
  title        = {{AI} Adoption, Mutual Fund Short-Termism, and Real Investment},
  howpublished = {Working paper, Tsinghua University},
  year         = {2026}
}
```

New entry `BasakCuoco1998`, cited by the step-2 draft sentence (§3E). The metadata are from memory; check them against the paper or RePEc before applying.

```bibtex
@article{BasakCuoco1998,
  author  = {Basak, Suleyman and Cuoco, Domenico},
  title   = {An Equilibrium Model with Restricted Stock Market Participation},
  journal = {Review of Financial Studies},
  year    = {1998},
  volume  = {11},
  number  = {2},
  pages   = {309--341},
  doi     = {10.1093/rfs/11.2.309}
}
```

New entry `Maresca2026`, cited by the partial-participation draft remark for `sec:ai_transition` (§3E). Metadata come from the PDF's title page (author, title, affiliation, June 6, 2026). The PDF gives no SSRN or arXiv number; add one if it exists before applying.

```bibtex
@misc{Maresca2026,
  author       = {Maresca, Caleb},
  title        = {{AGI} Could Lower Interest Rates},
  howpublished = {Working paper, New York University, June 6},
  year         = {2026}
}
```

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
