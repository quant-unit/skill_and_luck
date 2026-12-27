# Verification Log — Beyond the Stochastic Discount Factor (`sdf`)

## Entry 1 — 2026-12-26: Full Monograph Verification Suite

- **Question:** Verify every analytical identity, duality theorem, multi-period recursion, ODE trajectory, stochastic capital-ecology calibration, and minimum-entropy Pythagorean identity reported in `tex/sdf/main.tex`.
- **Command:** `python3 code/sdf/check_monograph.py` (Python 3.11 + NumPy only, per `requirements.txt`).
- **Outputs:**
  - `data/sdf/results/monograph.txt`
  - `data/sdf/results/fig_critique.dat`
  - `data/sdf/results/fig_nonid.dat`
  - `data/sdf/results/fig_primal_size.dat`
  - `data/sdf/results/fig_merton_band.dat`
  - `data/sdf/results/fig_ecology_ode.dat`
  - `data/sdf/results/fig_ecology_sim.dat`
  - `data/sdf/results/fig_dark_matter.dat`
- **Key verified results:**
  1. **Section 2 (Critique):** Riesz projection \(M^*\) matches traded assets to \(1.07\times 10^{-14}\) yet goes negative in state 3 (\(-0.135\)) while positive SDFs leave an unspanned claim's arbitrage-free interval 35.49% wide; 3D-Bessel bubble \(\E[M_{0,T}] = \erf(R_0/\sqrt{2T})\) verified analytically and via 250,000-path MC (\(0.9545\) at 1y, \(0.2850\) at 30y at \(r_f=0\)); Gaussian affine permanent-component invariance verified to \(8.88\times 10^{-16}\) across all maturities \(T=1,\dots,30\) while equity premia swing from \(-0.68\%\) to \(+16.20\%\); Minsky period-1 survival constraint opens a 12.70% valuation wedge.
  2. **Section 3 (Layer I):** Pathwise yield–growth–revaluation identity verified to \(5.0\times 10^{-16}\); discrete-time measure-free Pal–Wong / SPT diversity master equation (\(p=0.5, N=20, T=250\)) verified to \(8.33\times 10^{-17}\) with strictly positive \(L\)-divergence \(\Gamma_t \ge 2.81\times 10^{-4}\).
  3. **Sections 4 & 6 (Layer II & Epistemic Calibration):** Exact Gaussian Primal–Dual gap \(\le 2.67\times 10^{-15}\) across all 150 \((q, \rho)\) pairs, confirming complete-spanning hedging phase transition at \(q_{\mathrm{crit}} = 2.083134\); non-Gaussian skewed discrete Donsker–Varadhan Primal–Dual gap \(= 2.22\times 10^{-16}\) with \(+0.01124\) tail surcharge over Gaussian approximation; 10-period recursive capital operator verifies exact time consistency (\(0.00\)) and linear-in-\(T\) corridor scaling to \(7.77\times 10^{-16}\); Merton–\(\chi^2\) epistemic width at \(T_{\mathrm{hist}}=30\mathrm{y}, d=10, \sigma_\perp=15\%\) is 23.44%.
  4. **Section 5 (Layer III):** Crowding-out ODE \(\dot{w}_2 = (1-w_2)(\nu - \Delta g\,w_2)\) verified against RK4 to \(1.89\times 10^{-15}\); 5,000-month i.i.d. Gaussian-dividend capital ecology generates 2.72× excess return volatility (16.18% vs 5.95%), excess kurtosis \(+2.629\), volatility clustering \(+0.218\), monthly predictability \(R^2 = 3.20\%\), and 12.79% Minsky crisis frequency (vol jumps from 13.43% to 28.56%; flow multiplier jumps from 1.44× to 2.45×).
  5. **Section 6 (Dark Matter):** Minimum-entropy I-projection matches constraints to \(1.23\times 10^{-17}\); Csiszár Pythagorean identity verified to \(6.23\times 10^{-15}\) across \(\delta \in [0, 40]\), showing deep-tail claim prices inflate by \(+50.5\%\) (from 1.083% to 1.630%) while matching identical observable moments.
- **Wrong turns recorded:** Initial demographic balance in `[4B]` placed Pool 2's unconstrained steady state below the Minsky threshold \(w_{\mathrm{crit}}\) due to leveraged volatility drag; adjusted baseline demographic inflow/outflow balance so Pool 2 sits naturally above \(w_{\mathrm{crit}} = 0.25\) (~87% calm) and crosses into Minsky stress (~13%) endogenously during flow/return drawdowns.

## Entry 2 — 2026-12-27: v2 Hardcore Breakthrough Verification Suite

- **Question:** Verify all five v2 field-defining mathematical upgrades eliminating Layer~II num{\'e}raire circularity, replacing classical FTAP with Finite-Capacity FTAP, proving high-dimensional RMT collapse of the sample SDF, upgrading crowding-out to continuous-time stochastic It{\^o} calculus (exact Gamma / Inverse-Gamma tails), and closing Layers~I--III into an \(N\)-asset Cross-Sectional Master Equation.
- **Command:** `python3 code/sdf/check_monograph.py` (which invokes `code/sdf/check_v2_breakthroughs.py`).
- **New Outputs:**
  - `data/sdf/results/fig_ftap_fc.dat`
  - `data/sdf/results/fig_rmt_sdf.dat`
  - `data/sdf/results/fig_finite_cap.dat`
  - `data/sdf/results/fig_stoch_phase.dat`
  - `data/sdf/results/fig_stoch_tail.dat`
  - Updated `data/sdf/results/monograph.txt`
- **Key verified v2 results:**
  1. **Finite-Capacity FTAP (Theorem 2.8):** On a 4-state market with blatant classical dominance arbitrage (\(Y_3 = Y_2 + 0.08\), \(p_3 = 1.02 < 1.0769\)), exact primal-dual arbitrage capacity matches to \(7.52\times 10^{-11}\) (quadratic Kyle: \(\kappa = 0.016182\)), \(1.35\times 10^{-10}\) (Bouchaud \(3/2\)-power: \(\kappa = 0.000674\)), and \(2.20\times 10^{-11}\) (spread + quadratic: \(\kappa = 0.006667\)), with strictly positive dual minimizer \(M^* = (1.2247, 1.1159, 0.7892, 0.7347)\).
  2. **High-Dimensional Dual Collapse (Theorem 2.6):** Exact finite-sample Inverse-Wishart variance matches 2,500-trial MC across \(c = N/T \in [0.042, 0.875]\) (e.g., at \(N=105, T=120\), exact \(\E[\Var_{\mathrm{OOS}}(\widehat{M}^*)] = 938.997\) vs.\ MC \(947.088\), \(0.86\%\) error; \(\Corr^2(\widehat{M}^*, M^*)\) collapses to \(0.0365\)).
  3. **Num{\'e}raire-Free Finite-Capital Primal Growth Valuation (Theorems 4.2 & 4.3):** Zero external \(S_T^*\), zero utility parameters; endogenous GOP Euler residuals \(\le 4.34\times 10^{-19}\); exact 1st-order endogenous GOP price (\(1.02380483\)) verified to \(4.41\times 10^{-11}\) and exact 2nd-order finite-capital volatility-drag slope (\(0.00571582\)) verified to \(2.35\times 10^{-7}\).
  4. **Exact Stochastic Crowding-Out (Theorem 5.4):** 20,000-path Strang-split log-odds SDE validates exact \(\mathrm{Gamma}(\alpha,\beta)\) stationary law of \(Y = W_1/W_2\) and Inverse-Gamma power-law tail of \(\Mel\) across Regimes~I--III (\(\Delta g = 3.0\%\), \(\sigma_{\mathrm{rel}} = 14.0\%\)): Regime~I (\(\alpha = 2.449\)) matches exact \(\E[\Mel] = 1.4225\times\) vs.\ MC \(1.4214\times\) (\(0.08\%\) error); Regime~III stochastic fragility (\(\alpha = 0.612\)) matches exact \(\E[Y] = 0.2500\) vs.\ MC \(0.2568\) (\(2.71\%\)) while \(\Mel\) hits median \(8.16\times\), p99 \(3{,}289\times\), and diverging mean (\(\E[\Mel] = +\infty\)).
  5. **Closed-Loop \(N\)-Asset Equilibrium (Theorem 5.5):** Five-asset cross-section moving from Calm (\(W_2=40\)) to Minsky Stress (\(W_2=18\)) raises \(\gamma_{\mathrm{eff}}\) from \(1.125\) to \(1.778\), doubles MegaCap impact \(\Lambda^{\mathrm{eq}}\) (\(0.00049 \to 0.00109\)), cuts Layer~II's \(q_{\mathrm{crit}}\) by \(55\%\) (\(109.09 \to 49.09\)), and lifts SmallIlliq excess return by \(+435\)\,bp (\(10.34\% \to 14.69\%\)).
