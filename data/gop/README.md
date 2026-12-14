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

The library revises its history from time to time, so a later download can differ slightly.

The learning-cost test uses the first four files. Appendix B uses all except the 25 and 100 size
portfolios. The numbers printed in
Appendix B come from an earlier download that was not kept. It had the same content: every row
without costs that still had code came out identical.

## `results/` (in git)

| File | Content |
|---|---|
| `appendix_b.txt` | Appendix B: Tables B.1 and B.2 and the theorems, output of `code/gop/check_gop_identification.py` |
| `figure_b2.csv` | Every month of the curves in Figure B.2 |
| `industry_shrinkage_variants.txt` | Twelve readings of one row of Table B.2 |
| `appendix_c.txt` | Appendix C: output of `code/gop/check_gop_unbeatable.py` |
| `learning_cost_selftest.txt` | Self-test of the learning-cost test on simulated data |
| `learning_cost_false_alarms.txt` | How often that test rejects a true formula |
| `learning_cost.txt` | Output of `code/gop/test_learning_cost.py`, run once on the files above |
| `learning_cost_exploratory.txt` | Why the 25 portfolios beat the formula, explored afterwards |
| `premium_lifespan_feasibility.txt` | Can the life span of premia be measured? Simulated data |
| `premium_lifespan.txt` | How long premia live: simulated data and U.S. portfolios, exploratory |
| `premium_lifespan_design.txt` | Which design for a test on other regions has enough power |
| `premium_lifespan_selftest.txt` | Self-test of the planned test on three other regions, simulated data |
| `learning_cost_frozen.sha256` | Checksums of the test plan and the code, taken before the download |
| `premium_lifespan_frozen.sha256` | Checksums of that plan and its code, taken before the download |
