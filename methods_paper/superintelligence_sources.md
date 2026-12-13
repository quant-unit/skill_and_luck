# How Does the Superintelligent Portfolio Look?

## Primary sources for the first draft

These notes distinguish four ways portfolios can look alike. Managers may learn the same trading rule, recommend the same exposure, hold the same securities or earn the same growth rate. The studies below measure different parts of that chain. Locators refer to the editions linked here, checked on 13 December 2026.

### Can algorithms learn the same rule?

Winston W. Dou, Itay Goldstein, Zigang Li and Liyan Yang, *The Limits of AI Trading*. [NBER Summer Institute, Financial Market Structure, July 2026, slides 4–5 and 8–9](https://finance-faculty.wharton.upenn.edu/wdou/wp-content/uploads/sites/17/2026/07/NBER_SI_LimitsOfAITrading_WWD25min.pdf#page=5). In the benchmark, AI traders learn from prices and trading profits in a one-asset market. They face a common quadratic trading cost. Human investors receive private signals.

Under the learning and weak-feedback conditions on [slides 14–16, Theorems 1–2](https://finance-faculty.wharton.upenn.edu/wdou/wp-content/uploads/sites/17/2026/07/NBER_SI_LimitsOfAITrading_WWD25min.pdf#page=25), expected demand coefficients converge to those of an uninformed rational-expectations investor. Profits per AI trader approach zero as the mass of AI traders grows without bound. The two limits concern different variables. Neither establishes that every realized portfolio equals a capitalization-weighted index. The [working paper, SSRN 5866104](https://doi.org/10.2139/ssrn.5866104), also considers private signals for AI traders. Only its abstract was available for comparison. The theorem statements above come from the authors’ presentation.

### How do client preferences enter equilibrium?

Ľuboš Pástor, Robert F. Stambaugh and Lucian A. Taylor, [*Sustainable Investing in Equilibrium*](https://doi.org/10.1016/j.jfineco.2020.12.011), *Journal of Financial Economics* 142(2), 2021, 550–571. The [June 2020 revision of NBER Working Paper 26549](https://www.nber.org/system/files/working_papers/w26549/w26549.pdf#page=12), §§2.1–2.2, equations (6) and (14), Proposition 3 and Corollary 4, separates the wealth-weighted mean taste for green holdings from each investor’s deviation from it. The mean enters equilibrium expected returns. With equal initial relative risk aversion, a client’s tilt away from the market scales with the deviation. Even strong tastes can leave all investors holding the market when those tastes coincide. This is a prior example of how common beliefs can coexist with different holdings.

### Do automated recommendations vary across clients?

Dmitri Boreiko and Francesca Massarotti, [*How Risk Profiles of Investors Affect Robo-Advised Portfolios*](https://www.frontiersin.org/journals/artificial-intelligence/articles/10.3389/frai.2020.00060/full), *Frontiers in Artificial Intelligence* 3, 2020, article 60, Tables 2, 4 and 5. The authors submit three investor profiles to each of 53 US and German platforms. Mean recommended equity shares are 35%, 56% and 73% for conservative, moderate and aggressive profiles. Across platforms, the respective standard deviations are 28, 23 and 23 percentage points. These 159 recommendations illustrate why a test should vary client profiles within each platform and compare providers for a fixed profile. The study does not observe realized holdings or identify a causal effect of higher model capability.

### Can more information raise risk?

Maryam Farboodi and Laura Veldkamp, [*Long-Run Growth of Financial Data Technology*](https://www.aeaweb.org/articles?id=10.1257/aer.20171349), *American Economic Review* 110(8), 2020, 2485–2523. In the [11 October 2019 author manuscript](https://business.columbia.edu/sites/default/files-efs/pubfiles/26096/LongRunEvolution_AER.pdf), Results 5–6 and Appendix B, better processing today raises current price informativeness. With a long-lived asset and sufficiently low absolute risk aversion, better processing **tomorrow** raises today’s conditional variance of the next price plus dividend. Tomorrow’s price becomes more sensitive to news still unknown today. This comparative static leaves the direction of unconditional market return volatility open.

### Could uneven adoption explain rising dispersion?

Zigang Li, [*Data Technology and Market Efficiency*](https://zigangli.github.io/assets/JMP_ZigangLi.pdf#page=44), University of Toronto working paper, 29 November 2026, §§7.1–7.3, Tables 4 and 9. A counterfactual raises data-scientist productivity for adopting managers while holding mandates fixed. Average price informativeness rises 3.1 percentage points from 11.8%. The average difference in ownership composition across stocks rises 0.48 points from 53.12%. This is a model-based comparison of stocks’ owner bases. A test of dispersion across managers’ portfolios needs a separate measure and a way to distinguish client customization from differential access to information.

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

### Which claims belong to the draft?

The decomposition of changes in active variance and the client objective, the matching comparison, the two numerical examples and the two-date return calculation are derived in the draft. The numerical inputs illustrate the mechanisms. None is an estimate of the performance of an AI manager. The source checks above do not establish priority for the results.
