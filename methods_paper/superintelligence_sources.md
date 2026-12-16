# On the Superintelligent Portfolio

## Primary sources and verification notes

These notes distinguish four ways portfolios can look alike. Managers may learn the same trading rule, recommend the same exposure, hold the same securities or earn the same growth rate. The studies below measure different parts of that chain. Locators refer to the editions linked here, checked on 13 December 2026.

### Who decides what the portfolio should accomplish?

The [research note on investment roles](superintelligence_roles.md) distinguishes authority over goals, design of investment policy and implementation. Sections 1–2 of the draft draw on three primary sources.

- [Goldstein, Johnson and Sharpe (2008), pp. 442–443, Figures 1–2](https://www.dangoldstein.com/papers/GoldsteinJohnsonSharpe_OutcomesVsProducts_JCR08.pdf#page=3) elicit retirement income distributions under a budget constraint. The example motivates a way to ask about trade-offs. The model takes risk tolerance as given.
- [Norwegian Ministry of Finance, management mandate as of 4 September 2026, §§1-3 to 1-5](https://www.regjeringen.no/contentassets/9d68c55c272c41e99f0bf45d24397d8c/gpfg_mandate_updated_translation.pdf#page=2) distinguishes Norges Bank’s independent investment decisions, its Executive Board’s advisory role and the benchmark weights prescribed in the mandate. The ministry labels this translation unofficial.
- [Van Binsbergen, Brandt and Koijen, March 2006 NBER Working Paper 12144, §2.4, equations (18)–(19)](https://www.nber.org/system/files/working_papers/w12144/w12144.pdf) study benchmark design when specialist managers have their own objectives. The main model here combines advice and portfolio choice. The reversed assignment in §4.1 adds a separate replication instruction as a counterfactual.

### Can algorithms learn the same rule?

Winston Wei Dou, Itay Goldstein, Zigang Li and Liyan Yang, *The Limits of AI Trading*, [working paper, December 14, 2026, SSRN 5866104](https://doi.org/10.2139/ssrn.5866104) (local PDF: `literature/superintelligence/Dou - The Limits of AI Trading 2026.pdf`; supersedes the July 2026 NBER SI presentation slides). Atomistic AI traders learn demand schedules from realized profits via Q-learning while human traders use level-$k$ reasoning (including level-0 "cursed" investors). Under Proposition 1 (pp. 19–20), the policy-implied population-average demand schedule converges almost surely to the informed rational-expectations benchmark even with heterogeneous learning rates, exploration temperatures, discount factors and initial Q-values ("algorithmic herding"), though realized individual trades continue to fluctuate. Without private signals, AI traders underperform even naive cursed humans when supply volatility is high or human signal precision lies outside an intermediate window (Propositions 3–5, pp. 26–28). When trained against less sophisticated level-$k$ humans and deployed against level-$\infty$ humans, pre-trained AI suffers a quadratic training loss $R_{h,k} = C_h d_k^2$ (Lemma 3 and Proposition 6, pp. 31–34).

### How do client preferences enter equilibrium?

Ľuboš Pástor, Robert F. Stambaugh and Lucian A. Taylor, [*Sustainable Investing in Equilibrium*](https://doi.org/10.1016/j.jfineco.2020.12.011), *Journal of Financial Economics* 142(2), 2021, 550–571. The [June 2020 revision of NBER Working Paper 26549](https://www.nber.org/system/files/working_papers/w26549/w26549.pdf#page=12), §§2.1–2.2, equations (6) and (14), Proposition 3 and Corollary 4, separates the wealth-weighted mean taste for green holdings from each investor’s deviation from it. The mean enters equilibrium expected returns. With equal initial relative risk aversion, a client’s tilt away from the market scales with the deviation. Even strong tastes can leave all investors holding the market when those tastes coincide. This is a prior example of how common beliefs can coexist with different holdings.

### Do automated recommendations vary across clients?

Dmitri Boreiko and Francesca Massarotti, [*How Risk Profiles of Investors Affect Robo-Advised Portfolios*](https://www.frontiersin.org/journals/artificial-intelligence/articles/10.3389/frai.2020.00060/full), *Frontiers in Artificial Intelligence* 3, 2020, article 60, Tables 2, 4 and 5. The authors submit three investor profiles to each of 53 US and German platforms. Mean recommended equity shares are 35%, 56% and 73% for conservative, moderate and aggressive profiles. Across platforms, the respective standard deviations are 28, 23 and 23 percentage points. These 159 recommendations illustrate why a test should vary client profiles within each platform and compare providers for a fixed profile. The study does not observe realized holdings or identify a causal effect of higher model capability.

### Can more information raise risk?

Maryam Farboodi and Laura Veldkamp, [*Long-Run Growth of Financial Data Technology*](https://www.aeaweb.org/articles?id=10.1257/aer.20171349), *American Economic Review* 110(8), 2020, 2485–2523. In the [11 October 2019 author manuscript](https://business.columbia.edu/sites/default/files-efs/pubfiles/26096/LongRunEvolution_AER.pdf), Results 5–6 and Appendix B, better processing today raises current price informativeness. With a long-lived asset and sufficiently low absolute risk aversion, better processing **tomorrow** raises today’s conditional variance of the next price plus dividend. Tomorrow’s price becomes more sensitive to news still unknown today. This comparative static leaves the direction of unconditional market return volatility open.

### Could uneven adoption explain rising dispersion?

Zigang Li, [*Data Technology and Market Efficiency*](https://zigangli.github.io/assets/JMP_ZigangLi.pdf#page=44), University of Toronto working paper, 29 November 2026 (local PDF: `literature/superintelligence/Li - Data Technology and Market Efficiency 2026.pdf`), Proposition 6 and §§6–7, Tables 4 and 9. A counterfactual raises data-scientist productivity for adopting managers while holding mandates fixed. Average price informativeness rises 3.1 percentage points from 11.8% (4.4 points in the smallest stock quintile versus 2.3 in the largest). The average difference in ownership composition across stocks rises 0.48 points from 53.12%. In the demand system, learning from prices reduces an uninformed investor's demand elasticity by 60.6% at the median informative stock, and the technology advance makes aggregate demand less elastic for 46.5% of stocks. This is a model-based comparison of stocks’ owner bases and demand elasticities. A test of dispersion across managers’ portfolios needs a separate measure and a way to distinguish client customization from differential access to information.

### Which established results does the model use?

The five papers below were checked in the local GOP collection. The links identify their published editions.

- [Kelly (1956), p. 917](https://doi.org/10.1002/j.1538-7305.1956.tb03809.x) values a signal through the growth available at given betting odds. The common change in market prices in the draft is a separate equilibrium question.
- [Samuelson (1971), p. 2493](https://doi.org/10.1073/pnas.68.10.2493) distinguishes long-run wealth dominance from expected utility. The particular surplus objective in the draft is a modeling choice.
- [Platen and Runggaldier (2007), pp. 34–35, equations (41)–(45)](https://doi.org/10.1007/s10690-007-9045-x) derive the portfolio fractions under partial information and compare expected optimal growth. Their conditional expectation concerns the market state. The conditional expectation in the draft concerns the client's hedge.
- [Karatzas and Kardaras (2007), Definition 3.1](https://doi.org/10.1007/s00780-007-0047-3) define the numéraire portfolio by the supermartingale property of relative wealth. The draft derives the zero drift of the ratio in its diffusion and uses Markov's inequality for the terminal bound.
- [Blume and Easley (2006), p. 929](https://doi.org/10.1111/j.1468-0262.2006.00691.x) relate survival to discount factors and beliefs in Pareto-optimal allocations and distinguish incomplete markets. Their result does not predict the share of capital delegated to an autonomous growth mandate.

### What follows from market clearing?

- [Sharpe (1990), Nobel lecture, pp. 315–322](https://www.nobelprize.org/uploads/2018/06/sharpe-lecture.pdf#page=4) aggregates investor tolerances and derives fund separation. His utility normalization uses twice the risk tolerance in the draft for the same quadratic penalty.
- [Sharpe (1991), pp. 7–9](https://web.stanford.edu/~wfsharpe/art/active/active.htm) derives a dollar-weighted comparison across the full market. The active return of the subset managed by AI need not be zero. The draft treats any fee differential separately.
- [Cochrane (1999), §4.1 of the working paper](https://www.nber.org/system/files/working_papers/w7170/w7170.pdf) interprets tilts relative to the investor who bears average risk. The [Chicago Fed article](https://www.chicagofed.org/publications/economic-perspectives/1999/3qepart4) is the published reference.

### What does the private equity evidence support?

[Gompers, Kaplan and Mukharlyamov (2015), NBER Working Paper 21133](https://www.nber.org/system/files/working_papers/w21133/w21133.pdf), Tables 15–16 and 19–20, asks about boards, management replacement, deal screening and sourcing. The paper cites this edition for the table numbers. Buyer-specific operating plans and the proposed paired valuation test are hypotheses for future work.

### Which risks do clients hedge?

- [Sharpe and Tint (1990), pp. 6–7 and 10](https://www.andreisimonov.com/NES/SharpeTint1990JPM.pdf#page=2) optimize one-period surplus relative to initial assets. Their objective is the mean of $Z=R_A-k(L_0/A_0)R_L$ less its variance divided by $t$. In the draft’s local adaptation, $t=2\tau$. If $\ell$ measures traded exposure per dollar of liability, the corresponding liability exposure per dollar of assets is $h=k(L/A)\ell$. A funding ratio instead uses the proportional shock to the liability itself.
- [Merton (1971), p. 383, equation (27)](https://www.sfu.ca/~kkasa/Merton_71.pdf#page=11) derives continuous-time portfolio demand with state-dependent investment opportunities. [Merton (1973), pp. 876–877, equation (16)](https://doi.org/10.2307/1913811) interprets its second component as a hedge against changes in those opportunities. The draft derives its own funding-ratio hedge under a local objective.
- [Viceira (2001), p. 433, abstract](https://onlinelibrary.wiley.com/doi/10.1111/0022-1082.00333) reports that positive correlation with labor income reduces stock demand. The approximate policy in [NBER Working Paper 7409, October 1999, p. 17, equation (21)](https://www.nber.org/system/files/working_papers/w7409/w7409.pdf#page=19) shows the sign of the hedge explicitly. The equation number refers to the working paper.

### How do information costs, shared errors and scale affect convergence?

- [Grossman and Stiglitz (1980), pp. 400–401, Theorem 5](https://www.sfu.ca/~kkasa/GrossmanStiglitz80.pdf#page=10) examine when a fully revealing price removes the incentive to acquire costly information. Their no-noise case requires a restriction on the information cost. The draft takes forecast errors as given.
- Jon Kleinberg and Manish Raghavan, [*Algorithmic monoculture and social welfare*](https://pmc.ncbi.nlm.nih.gov/articles/PMC8179131/), *PNAS* 118(22), 2021, e2018340118, Definitions 2–3 and Theorem 1. In a hiring model, both firms can strictly prefer the same more accurate ranking yet select worse candidates in aggregate than with independent evaluations. The analogy concerns shared errors. A welfare loss in financial markets would require a separate argument.
- [Gârleanu and Pedersen (2013), Propositions 2 and 4, equation (15)](https://w4.stern.nyu.edu/facdir/lpederse/papers/DynamicTrading.pdf#page=10) derive partial adjustment toward a target. When the cost matrix is proportional to the covariance matrix and the mean-reversion matrix is diagonal, the target discounts fast-decaying signals more heavily.
- [Jensen, Kelly, Malamud and Pedersen (2026), Proposition 1(i) and (iv)](https://academic.oup.com/rfs/article/39/10/3035/8524346) make two comparisons under positive quadratic trading costs. At fixed wealth, the net Sharpe ratio declines along the frontier as volatility rises. At fixed risk, greater wealth lowers attainable expected net returns. These results concern the frontier and leave open whether the optimal portfolio weights differ for any particular pair of clients.

### Does competition select a single portfolio?

- [Sandroni (2000), Proposition 2, p. 1319](https://doi.org/10.1111/1468-0262.00163) gives a survival result under the paper’s prediction and discounting assumptions. [Blume and Easley (2006), §3.2 and Corollary 1, p. 941](https://doi.org/10.1111/j.1468-0262.2006.00691.x) consider identical discount factors. These results allow accurate investors with differing preferences to survive. Neither identifies the long-run share of autonomous growth mandates.
- [Kogan, Ross, Wang and Westerfield (2006), Proposition 3](https://doi.org/10.1111/j.1540-6261.2006.00834.x) construct a pessimistic trader with small relative wealth and substantial price impact. Their [2017 paper, Theorem 4.1 and Corollary 4.2](https://doi.org/10.1016/j.jet.2016.12.002), checked in the November 2016 accepted manuscript, relates extinction to accumulated belief differences, endowments and utility curvature. The bounded relative risk aversion result also requires the likelihood ratio to vanish.
- [Yan (2008), Figure 2B and pp. 1943–44](https://doi.org/10.1287/mnsc.1080.0911) reports nearly 400 years for the expected wealth share to halve under a 50% overestimate of the Sharpe ratio and common relative risk aversion of three. It is a calibration, not an estimate of how quickly AI investors displace other investors.
- [Evstigneev, Hens and Schenk-Hoppé (2008), §3.3, Theorem 1, pp. 208–09](https://doi.org/10.1016/j.jet.2007.09.005) use expected relative dividends, completely mixed fixed portfolios, common investment rates and nonredundant assets. The corrected DOI matches the published paper. The theorem supplies sufficient conditions in that game. The diffusion GOP in this draft solves a different problem.
- [Bottazzi, Dindo and Giachini (2018), Proposition 4](https://doi.org/10.1007/s00199-017-1066-8), checked in the online-first text, distinguishes dominance from coexistence in a two-agent model. For the latter the limiting relative log-wealth drifts at the two boundaries must have opposite, inward-pointing signs. Inaccurate beliefs alone do not ensure coexistence.

### Do closer forecasts make realized skill harder to detect?

- [Fama and French (2010), §§III–IV](https://doi.org/10.1111/j.1540-6261.2010.01598.x) simulate the cross-section of estimated fund performance under zero true alpha and explore alternative true-alpha distributions. Their study does not derive a relation between AI adoption and alpha precision.
- [Mauboussin and Callahan (2020), p. 3](https://www.morganstanley.com/im/publication/insights/articles/dispersion-and-alpha-conversion.pdf#page=3) describe how uniformly high skill can obscure its role. This direct account replaces the earlier book citation. [Gilbert and Wells (2019), §§3–4.1](https://doi.org/10.1515/jqas-2018-0103), checked in the advance publication, measure variation in skill across player populations. These motivate a question. They cannot establish a nonzero probability of beating a portfolio benchmark.
- The exact probability in the paper follows from the stochastic exponential with deterministic relative exposure. For a fixed outperformance threshold greater than one it tends to zero as relative variance tends to zero. The supermartingale bound is only an upper limit.

### Which asset-pricing implications follow from the news model?

- [Martin (2017)](https://doi.org/10.1093/qje/qjw034), checked in the June 2016 advance manuscript, equations (4)–(5) and (12)–(14), distinguishes the variance identity from the negative correlation condition for a bound. The risk-neutral variance of the ratio $R/R_f$ equals **horizon length times annualized SVIX squared**, where $R$ and $R_f$ are gross market and risk-free returns. In the draft’s date-2 bond units the risk-free gross return is one. The bound is valid for this lognormal model exactly when relative risk aversion is at least one, given positive log variance.
- [Alvarez and Jermann (2005), pp. 1983–85, Propositions 1–2](https://doi.org/10.1111/j.1468-0262.2005.00643.x) construct a long-run decomposition and use the limiting bond return to bound variation in the permanent component. The paper’s finite-horizon kernel entropy is a direct lognormal calculation. The draft makes no claim to identify its permanent component.

### Which claims belong to the draft?

The three-term decision loss, common-error comparison, outsider growth calculation, portfolio matching test, and numerical examples follow from the stated assumptions. They are model results, not estimates of investor behavior or live AI performance. The source checks do not establish priority. Run `python3 code/superintelligence/check_superintelligence.py` from the repository root with NumPy to reproduce the four columns of Table 1 and check the identities.
