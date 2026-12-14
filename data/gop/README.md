# Data for the GOP paper

## `raw/` (not in git)

Monthly returns from Kenneth French's data library,
`https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/<file>_CSV.zip`.
Each file is stored as `raw/<file>/<file>.csv`. Missing values are -99.99.

Downloaded on 2026-12-13, built from the 202610 CRSP database:

| File | Content | SHA-256 of the zip |
|---|---|---|
| `25_Portfolios_5x5` | 25 portfolios by size and book-to-market | `2620276e6c6bc05e53ced0e329e4285ade808c5f27e195e4bf4615a87e1b1e81` |
| `49_Industry_Portfolios` | 49 industries | `13935b0f6e099f8c37561e111a9c4c4e8658b9be53e52db540f96ff3c8c1522e` |
| `100_Portfolios_10x10` | 100 portfolios by size and book-to-market | `e940861f64176d73f0824a56cc7a1816cd356003944ccf39d56db05035d09424` |
| `F-F_Research_Data_Factors` | Market, SMB, HML and the T-bill | `f1a8f8fbe751f733e5d4382744cbf0732160a288f10af8aba400867d8fa029ba` |
| `F-F_Research_Data_Factors_daily` | The same, daily | `22ddbe90cb8a14084074524f6c5c2b7d64f79ae31c7575143cefc0e68e0199fa` |
| `F-F_Momentum_Factor` | Momentum | `ea83a1f0152077a624330ebe273e38b7e2c817c51950acf5365fd299b25ac60b` |
| `F-F_Research_Data_5_Factors_2x3` | Five factors and the T-bill | `d261c5ca313a95388bd06ccbd619ab2ea89e903460542ae7b3afe1ee8e4a9422` |
| `10_Industry_Portfolios` | 10 industries | `33f09b685ca024356d8240c4e9c7be3d4c445687a275714b9b94d64aefbb1ad1` |

Downloaded on 2026-12-14, after the test plan was frozen, built from the 202610 Bloomberg database,
returns in U.S. dollars from July 1990:

| File | Content | SHA-256 of the zip |
|---|---|---|
| `Europe_25_Portfolios_ME_BE-ME` | 25 portfolios by size and book-to-market, Europe | `539d6c426de49136f90842550e64b81b6b078b52cdd83a0a858a9d33515bec19` |
| `Japan_25_Portfolios_ME_BE-ME` | The same, Japan | `f5522e5c0558641bcf109c33c7103dbd6d4a516ee032998662e92796b2920eed` |
| `Asia_Pacific_ex_Japan_25_Portfolios_ME_BE-ME` | The same, Asia Pacific without Japan | `b75a8cd255f27ae756cb403fe2c3336bbfb0f26de2011f20e276cd05807b83a1` |

Downloaded on 2026-12-14, after the plan of the third test was frozen, built from the 202610 CRSP database:

| File | Content | SHA-256 of the zip |
|---|---|---|
| `25_Portfolios_ME_Prior_12_2` | 25 portfolios by size and momentum | `2269de816422641ed16194cf04ed8d4eca428ef46f883f72ef09378042ea900e` |
| `25_Portfolios_ME_Prior_1_0` | 25 portfolios by size and short-term reversal | `40cb5ae6ed7e7532a6dd076683dc2712c6bb7ce2cc55e969b46ec0b18d48fa90` |
| `25_Portfolios_ME_Prior_60_13` | 25 portfolios by size and long-term reversal | `d2fed537c39c710bfe2ccff5fea513972ca7b286518ea0f848cc2fe0474ac83c` |

The library revises its history from time to time, so a later download can differ slightly.

The learning-cost test uses the first four files of the first table. Appendix B uses all of the first
table except the 25 and 100 size portfolios. The three regional files and the three
files sorted by past returns each serve one test (`LOG.md`, entries 13 and 15). The numbers printed in
Appendix B come from an earlier download that was not kept. It had the same content: every row
without costs that still had code came out identical.

## `results/` (in git)

| File | Content |
|---|---|
| `appendix_b.txt` | Appendix B: Tables B.1 and B.2 and the theorems, output of `code/gop/check_gop_identification.py` |
| `figure_b2.csv` | Every month of the curves in Figure B.2 |
| `industry_shrinkage_variants.txt` | Twelve readings of one row of Table B.2 |
| `appendix_c.txt` | Appendix C: output of `code/gop/check_gop_unbeatable.py` |
| `review_checks.txt` | Output of `code/gop/review_appendix_c.py` covering Theorem C.5, the precision cutoff, Gaussian test power, rolling payoffs, sign flips and the retrospective size exclusion |
| `learning_cost_selftest.txt` | Self-test of the learning-cost test on simulated data |
| `learning_cost_false_alarms.txt` | How often that test rejects a true formula |
| `learning_cost.txt` | Output of `code/gop/test_learning_cost.py`, run once on the files above |
| `learning_cost_exploratory.txt` | Why the 25 portfolios beat the formula, explored afterwards |
| `premium_lifespan_feasibility.txt` | Can the life span of premia be measured? Simulated data |
| `premium_lifespan.txt` | How long premia live: simulated data and U.S. portfolios, exploratory |
| `premium_lifespan_design.txt` | Which design for a test on other regions has enough power |
| `premium_lifespan_selftest.txt` | Self-test of the test on three other regions, simulated data |
| `premium_lifespan_test.txt` | Output of `code/gop/test_premium_lifespan.py`, run once on the three regional files |
| `premium_lifespan_regions_exploratory.txt` | Why the curve rises outside the U.S., explored afterwards |
| `learning_cost_frozen.sha256` | Checksums of the test plan and the code, taken before the download |
| `changing_covariances.txt` | Formula with changing covariances: invented data and known returns, exploratory |
| `changing_covariances_selftest.txt` | Self-test of the test of that formula |
| `changing_covariances_test.txt` | Output of `code/gop/test_changing_covariances.py`, run once on the three files above |
| `changing_covariances_failure_exploratory.txt` | Why long windows did worse than the formula says, explored afterwards |
| `ceiling_check.txt` | 95% ceilings on the Sharpe ratio with known covariances, and what drifting premia leave in a window mean (no data used) |
| `discrete_updating.txt` | How often a test with hindsight finds hidden premia, by updating interval (no data used) |
| `changing_covariances_frozen.sha256` | Checksums of that test's plan and code, taken before the download |
| `premium_lifespan_frozen.sha256` | Checksums of the life-span test's plan and code, taken before the download |
