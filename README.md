# Skill and Luck

Four papers on portfolios, skill and luck:

| Short name | Title | Kind |
|---|---|---|
| `gop` | On the Growth-Optimal Portfolio | Theory and tests on U.S. and regional data |
| `skill_and_luck` | Skill and Luck in Financial Portfolios | Literature review |
| `superintelligence` | On the Superintelligent Portfolio | Theory and simulations |
| `sdf` | Beyond the Stochastic Discount Factor | Theory and simulations |

`<paper>` below stands for one of these short names.

| Folder | Content | In git |
|---|---|---|
| `tex/<paper>/` | LaTeX source and compiled `main.pdf` | yes |
| `code/<paper>/` | Scripts that reproduce the numbers, and test plans | yes |
| `data/<paper>/raw/` | Downloaded data, never edited by hand | no |
| `data/<paper>/results/` | Output of the scripts that the paper quotes | yes |
| `literature/<paper>/` | PDFs of the studies | no |
| `methods_paper/` | Research notes | yes |
| `output/` | Referee report on the `sdf` paper (`pdf/`) and its spot checks (`referee_checks.py`) | yes |

Each `data/<paper>/` folder with downloads has a `README.md` with sources and checksums.

## Scripts

The scripts need Python 3.11 and NumPy (`requirements.txt`). Set up once, from the top folder:

```bash
uv venv --python 3.11
uv pip install -r requirements.txt
```

Then run a script from the top folder, for example `uv run --no-project python code/sdf/check_monograph.py`.

| Paper | Script | Reproduces | Needs data |
|---|---|---|---|
| gop | `code/gop/check_gop_identification.py` | Appendix B: Tables B.1 and B.2, Figure B.2 and the theorems | yes, downloads what is missing |
| gop | `code/gop/explore_industry_shrinkage.py` | Levered industry row of Table B.2 under twelve rules | yes |
| gop | `code/gop/check_gop_unbeatable.py` | Appendix C formulas and simulations | no |
| gop | `code/gop/review_appendix_c.py` | Theorem C.5, signal prices, updating intervals and retrospective checks of the three tests | yes |
| gop | `code/gop/test_learning_cost.py` | Test of prediction 1 in Appendix C, planned in `prereg_learning_cost.md` | yes |
| gop | `code/gop/explore_learning_cost.py` | Why that test failed, explored afterwards (Appendix C.7) | yes |
| gop | `code/gop/explore_premium_lifespan.py` | Feasibility of measuring how long premia live | no |
| gop | `code/gop/premium_lifespan.py` | How long premia live: formula, estimator, U.S. data (exploratory, Appendix C.7) | with `--us` |
| gop | `code/gop/explore_lifespan_design.py` | Which design for that test has enough power | yes |
| gop | `code/gop/test_premium_lifespan.py` | Test of the same question on three other regions (Appendix C.7), planned in `prereg_premium_lifespan.md` | yes |
| gop | `code/gop/explore_lifespan_regions.py` | Why that test failed, explored afterwards | yes |
| gop | `code/gop/changing_covariances.py` | Learning-cost formula with changing covariances (Appendix C.7) | with `--us` |
| gop | `code/gop/test_changing_covariances.py` | Test of that formula on three new U.S. sets (Appendix C.7, Table C.4), planned in `prereg_changing_covariances.md` | yes |
| gop | `code/gop/explore_changing_covariances_failure.py` | Why that test failed, explored afterwards | yes |
| gop | `code/gop/check_ceiling.py` | How tight a ceiling on the Sharpe ratio would be if covariances were known (simulation, Appendix C.2) | no |
| gop | `code/gop/check_discrete_updating.py` | When hindsight can expose hidden premia: it depends on how often investors update (simulation) | no |
| gop | `code/gop/check_learning_cost_false_alarms.py` | How often that test rejects a true formula | no |
| skill_and_luck | `code/skill_and_luck/check_review.py` | Appendix B, Figures 1, 2 and 4, Table 3 (`review_checks.txt`, `fig_*.dat`) | no |
| superintelligence | `code/superintelligence/check_monograph.py` | Main monograph: `monograph.txt` and all `fig_*.dat` curves | no |
| superintelligence | `code/superintelligence/check_upgrades.py` | `prop:diversity` welfare/GE check, Appendix A.5 noisy REE, Remark 5.7 / Appendix D.4 funding cap (`upgrades.txt`) | no |
| superintelligence | `code/superintelligence/check_horizon_tilt.py` | Corollary 3.7 horizon-precision profile and horizon-tilting paradox (`horizon_tilt.txt`) | no |
| superintelligence | `code/superintelligence/check_new_extensions.py` | $\varepsilon$-AIEMH bound, existential risk $\lambda_x$, DNX selection slowdown, MM markup (`new_extensions.txt`) | no |
| superintelligence | `code/superintelligence/check_detection_unknown.py` | Table 3 Panel C unknown-direction $\chi^2$/$\max\lvert t\rvert$ detection and DNX $S_{\rm OPT}$ (`detection_unknown.txt`) | no |
| superintelligence | `code/superintelligence/check_partial_participation.py` | Appendix C partial participation at fixed $r$ (`partial_participation.txt`) | no |
| superintelligence | `code/superintelligence/check_participation_safe_rate.py` | Appendix C Epstein–Zin endogenous safe rate (`participation_safe_rate.txt`) | no |
| superintelligence | `code/superintelligence/check_kyle_collusion.py` | Appendix D.1 static Kyle–monoculture cartel benchmark (`kyle_collusion.txt`) | no |
| superintelligence | `code/superintelligence/check_kyle_greenporter.py` | Appendix D.2 infinitely repeated Green–Porter collusion (`kyle_greenporter.txt`) | no |
| superintelligence | `code/superintelligence/check_kim_mapping.py` | Appendix A.9 latent-Gaussian $\rho_c$ mapping for Kim et al. (`kim_mapping.txt`) | no |
| superintelligence | `code/superintelligence/check_goel_union.py` | Appendix A.9 MMLU error-union / override fit for Goel et al. (`goel_union.txt`) | no |
| superintelligence | `code/superintelligence/check_alpha_comovement.py` | Section 5.6 fund-alpha comovement blind spots (`alpha_comovement.txt`) | no |
| superintelligence | `code/superintelligence/check_q_dwl_learning.py` | Section 6.2 partial price reliance cap on $q$-theory DWL (`q_dwl_learning.txt`) | no |
| superintelligence | `code/superintelligence/check_risk_branches.py` | Table 9 two-branch self-confirming volatility fold cross-check | no |
| superintelligence | `code/superintelligence/check_diversity_calibration.py` | Sensitivity grid in $\rho_c$ for Proposition 4.6 (`diversity_calibration.txt`) | no |
| superintelligence | `code/superintelligence/check_semi_intelligent.py` | Section 4.7 and Appendix E semi-intelligent participants, Section 4.1 indexing option: `semi_intelligent.txt`, `fig_semi.dat` | no |
| superintelligence | `code/superintelligence/check_stock_pricing.py` | Legacy baseline supporting `prop:dr_news` & `prop:multipliers` (`appendix_a.txt`) | no |
| superintelligence | `code/superintelligence/check_feedback.py` | Legacy baseline supporting `rem:stock_pick` single-stock hit rates (`appendix_c.txt`) | no |
| superintelligence | `code/superintelligence/check_superintelligence.py`, `check_market_future.py`, `check_outage_kyle.py`, `check_topic_coverage.py` | Legacy pre-rewrite & notes-only audit scripts (see `code/superintelligence/LOG.md`) | no |
| sdf | `code/sdf/check_monograph.py` | Main monograph: `monograph.txt` and seven `fig_*.dat` curves. Also runs the next three scripts | no |
| sdf | `code/sdf/check_v2_breakthroughs.py` | Theorems 2.6, 2.8, 4.2, 4.4, 5.9 and E.3 (`fig_ftap_fc.dat`, `fig_rmt_sdf.dat`, `fig_finite_cap.dat`, `fig_stoch_*.dat`) | no |
| sdf | `code/sdf/check_v3_audit.py` | Fixes after reading the primary sources: Theorems 2.6, 2.8, 4.9 and 6.3, Corollary E.4 (`fig_ergodic_*.dat`) | no |
| sdf | `code/sdf/check_v4_referee.py` | Counterexamples from the referee report in `output/`, kept as regression checks | no |
| sdf | `code/sdf/check_sec2_conditions.py` | Theorem 2.10: misstated costs, haircuts, unique SDF without spanning, bound for all estimators and its predecessors, wealth transfers (`sec2_conditions.txt`) | no |
| sdf | `code/sdf/check_sec5_theorems.py` | Section 5 and Appendix B: Theorems 5.2 to 5.7 and 5.9, Table 2, eleven parts that run by name (`sec5_theorems_*.txt`, `fig_sec5_pool.dat`) | no |
| sdf | `code/sdf/check_app_equilibrium.py` | Appendix C: equilibrium with optimizing investors, six parts that run by name (`app_equilibrium_*.txt`) | no |
| sdf | `code/sdf/check_app_limits.py` | Appendix D: return flows and the duration of portfolio limits, four parts that run by name (`app_limits_*.txt`) | no |
| sdf | `code/sdf/check_examples.py` | Examples and counterexamples in Sections 2, 4, 6 and 7, other seeds for the simulation in Appendix E, five parts that run by name (`examples_*.txt`) | no |
| sdf | `code/sdf/check_app_fragility.py` | Appendix B: scalar steady states, discrete trading, Table 5 (`app_fragility.txt`, `fig_fragility_*.dat`) | no |
| sdf | `code/sdf/check_sec5_laws.py` | Section 5: tree economy, recovery, replication cost, selection (`sec5_laws.txt`, `fig_sec5_*.dat`) | no |
| sdf | `code/sdf/explore_loop_closure.py` | What Layer II implies for Theorem E.3, exploratory (`loop_closure_exploratory.txt`) | no |
| sdf | `code/sdf/explore_fragility_bubble.py` | First version of the result in Appendix B, exploratory (`fragility_bubble_exploratory.txt`) | no |

## Where we write down what we did

- **`code/<paper>/LOG.md`**: one entry per experiment, with the question, the command, the result,
  its place in the paper, wrong turns and open points.
- **`prereg_*.md`** next to the code: the plan of a test, written before looking at the data.
- **`data/<paper>/README.md`**: source, date and checksum of every download.
- **`methods_paper/`**: ideas, source checks for the superintelligence paper, and archived designs.

A number goes into a paper only if a script in `code/` prints it and its output is in `results/`.
