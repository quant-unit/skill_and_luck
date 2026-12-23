# Skill and Luck

Three papers on portfolios, skill and luck. Every folder below is split by paper:
`gop`, `skill_and_luck` and `superintelligence`.

| Folder | Content | In git |
|---|---|---|
| `tex/<paper>/` | LaTeX source and compiled `main.pdf` | yes |
| `code/<paper>/` | Scripts that reproduce the numbers, and test plans | yes |
| `data/<paper>/raw/` | Downloaded data, never edited by hand | no |
| `data/<paper>/results/` | Output of the scripts that the paper quotes | yes |
| `literature/<paper>/` | PDFs of the studies | no |
| `methods_paper/` | Research notes | yes |

Each `data/<paper>/` folder with downloads has a `README.md` with sources and checksums.

## Scripts

Python 3.11 and the packages in `requirements.txt` (only NumPy). Run from the top folder.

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
| superintelligence | `code/superintelligence/check_monograph.py` | Main monograph: `monograph.txt` and all `fig_*.dat` curves | no |
| superintelligence | `code/superintelligence/check_upgrades.py` | `prop:diversity` welfare/GE check, Appendix A.5 noisy REE, Remark 5.7 / Appendix D.4 funding cap (`upgrades.txt`) | no |
| superintelligence | `code/superintelligence/check_horizon_tilt.py` | Corollary 3.7 horizon-precision profile and horizon-tilting paradox (`horizon_tilt.txt`) | no |
| superintelligence | `code/superintelligence/check_new_extensions.py` | $\varepsilon$-AIEMH bound, existential risk $\lambda_x$, DNX selection slowdown, MM markup (`new_extensions.txt`) | no |
| superintelligence | `code/superintelligence/check_detection_unknown.py` | Table 2 Panel C unknown-direction $\chi^2$/$\max|t|$ detection and DNX $S_{\rm OPT}$ (`detection_unknown.txt`) | no |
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

`skill_and_luck` is a literature review and has no code or data yet.

## Where we write down what we did

- **`code/<paper>/LOG.md`**: one entry per experiment, with the question, the command, the result,
  its place in the paper, wrong turns and open points. `gop` and `superintelligence` have one.
- **`prereg_*.md`** next to the code: the plan of a test, written before looking at the data.
- **`data/<paper>/README.md`**: source, date and checksum of every download.
- **`methods_paper/`**: ideas, source checks for the superintelligence paper, and archived designs.

A number goes into a paper only if a script in `code/` prints it and its output is in `results/`.
