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
| superintelligence | `code/superintelligence/check_superintelligence.py` | Table 1 and the identities | no |
| superintelligence | `code/superintelligence/check_stock_pricing.py` | Appendix A: propositions, Tables A.1 and A.2, all numbers | no |
| superintelligence | `code/superintelligence/check_market_future.py` | Appendix B: propositions, Tables B.1–B.3, all numbers | no |
| superintelligence | `code/superintelligence/check_feedback.py` | Appendix C (baseline): Propositions C.1–C.5, Tables C.1 and C.2 | no |
| superintelligence | `code/superintelligence/check_monograph.py` | Rewritten monograph: `monograph.txt` and `fig_*.dat` tables | no |

`skill_and_luck` is a literature review and has no code or data yet.

## Where we write down what we did

- **`code/<paper>/LOG.md`**: one entry per experiment, with the question, the command, the result,
  its place in the paper, wrong turns and open points. `gop` and `superintelligence` have one.
- **`prereg_*.md`** next to the code: the plan of a test, written before looking at the data.
- **`data/<paper>/README.md`**: source, date and checksum of every download.
- **`methods_paper/`**: ideas, source checks for the superintelligence paper, and archived designs.

A number goes into a paper only if a script in `code/` prints it and its output is in `results/`.
