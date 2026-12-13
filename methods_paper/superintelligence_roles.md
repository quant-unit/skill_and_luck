# Who sets the investment objective?

**Research note for [On the Superintelligent Portfolio](../tex/superintelligence/main.tex) · 13 December 2026**

## Recommendation

Open with **three decisions**. Where an institution represents beneficiaries, name the body authorized to make the first decision. Count separate economic actors only when their information, discretion or incentives can independently change the result.

| Decision | Who has authority? | What would count as success? |
| --- | --- | --- |
| Define the objective | A household, or a governing body acting for beneficiaries | The chosen goals and acceptable trade-offs reflect the intended beneficiaries. Distinguish willingness to bear risk from financial capacity. |
| Design the investment policy | An adviser or allocator proposes a policy. The authorized principal approves it or delegates approval. | The total portfolio fits those goals after taking account of other assets, liabilities, constraints and costs. |
| Invest under the mandate | A portfolio manager chooses exposures and trades within the delegated authority. | The test depends on the instruction. A tracker aims for fidelity. An active mandate can seek additional net return within a risk budget. |

A fourth question cuts across all three decisions. **Who can change the instructions?** A trustee or committee with independent authority to change the mandate may warrant a separate role. An AI system authorized to trade within a mandate still answers to whoever set that mandate. A human or an algorithm can pursue expected log growth.

**Suggested opening**

> Two managers implement their instructions exactly. Each delivers the portfolio specified for the account. Yet both clients receive the wrong portfolio. If every investment decision could be automated, which part of this failure would disappear?
>
> To answer that question we distinguish who decides what the wealth must accomplish, who translates that aim into an investment policy, and who invests under that policy. One person or system can perform all three tasks. The distinction matters because a manager can satisfy the mandate even when the mandate fails the client.

Keep the worker and pension plan immediately after this opening. They illustrate opposite exposures to wages. Use the reversal as a short diagnostic alongside the two-stock example. Preserve the paper’s three forces as mechanisms that can operate across these decisions.

## Where the proposal meets the current model

The [delegated portfolio model](../tex/superintelligence/main.tex#L238) gives client $i$ an objective $U_i$, risk tolerance $\tau_i$ known to the adviser and a partly observed liability exposure $h_i$. Manager $j$ applies its forecast to the category-average client objective. Advice and portfolio choice are combined. Incentives are aligned by assumption. There is no separate benchmark contract, pay schedule, or execution decision. The model also takes goals as given.

The market $m$ is the aggregate risky supply portfolio. It is the reference for measured active risk. The informed choice $w_i^\circ$ is a welfare comparison at prevailing returns. A mandate portfolio $q_i$, recorded before trading, would be a third object. The three may differ. The draft's $b_i$ already denotes the client component of the active position.

In [§7.1](../tex/superintelligence/main.tex#L927), compare managers on **the same mandate**. Fix the goal, information supplied, benchmark and its purpose, permitted instruments, risk budget, costs, horizon and starting assets. Ask separately for forecasts, the recommended policy and actual positions. Then change one input at a time. A passive replicator can ignore its own forecast entirely. The existing relation between differences in weights and forecasts applies to managers following equation (4).

* **Intelligence convergence.** With fixed rules and a common mandate, closer forecasts reduce dispersion due to disagreement. The model has no income or demand equation for the value of active management.
* **Human agency.** Better information about client exposures can change the correct hedge even when all clients have the same risk tolerance. The draft does not yet model discovering risk tolerance or choosing goals.
* **Algorithmic monoculture.** Agreement on a mistaken return forecast can coexist with perfect matching. A second possible failure, assigning the wrong objective, requires a different test. Technology choice itself cannot be inferred from holdings.

## What do actual mandates separate?

The same institution can receive instructions, advise on those instructions and hire another manager. The cases below identify who can change the benchmark, who can trade and whose interests the mandate serves. Sources checked on 13 December 2026.

**Norway’s Government Pension Fund Global**

The [Government Pension Fund Act, English translation effective 1 January 2020, §§1–4 and 7–8](https://www.regjeringen.no/contentassets/9d68c55c272c41e99f0bf45d24397d8c/government-pension-fund-act-01.01.2020.pdf) identifies the Norwegian state as owner of the assets. The savings help finance national pension spending and spread the benefits of petroleum wealth across current and future generations. Parliament normally authorizes transfers to the central government budget. The oil fund illustrates how a public institution represents many beneficiaries. Its purpose alone tells us little about the financial risks each household would hedge.

The Ministry of Finance sets strategy. The Storting, Norway’s parliament, endorses major risk choices, including the equity share. The Ministry explicitly interprets this share as a choice about acceptable risk in [*The Government Pension Fund 2026*, 27 March 2026, executive summary, chapter 1](https://www.regjeringen.no/en/documents/meld.-st.-7-2025-2026/id3155109/?ch=1).

The Ministry’s [management mandate, 4 September 2026, §§1-2 to 1-6](https://www.regjeringen.no/contentassets/9d68c55c272c41e99f0bf45d24397d8c/gpfg_mandate_updated_translation.pdf#page=2) directs Norges Bank to seek the highest return after costs within the investment rules. The Bank makes investment and ownership decisions independently of the Ministry. Its Executive Board also advises the Ministry on strategy and possible mandate changes. Section 1-4(3) requires the people preparing the basis of that advice to be independent of people or investment units whose performance it might affect. This distinction matters even within one institution. The strategic benchmark assigns 70% to equities and 30% to fixed income. The weights of the actual benchmark move with returns between rebalancings. [Section 2-4(6)](https://www.regjeringen.no/contentassets/9d68c55c272c41e99f0bf45d24397d8c/gpfg_mandate_updated_translation.pdf#page=10) limits expected annualized tracking error against that actual benchmark to 1.25 percentage points. The limit concerns forecast volatility of relative returns. Realized underperformance can exceed it. The Ministry identifies the Norwegian text as authoritative.

The [Bank’s Executive Board delegates operations](https://www.nbim.no/en/about-us/about-the-fund/governance-structure/) to Norges Bank Investment Management (NBIM). Under [NBIM’s listed investments policy, 12 June 2024, “Investment mandates” and “Investment decisions”](https://www.nbim.no/en/about-us/about-the-fund/governance-structure/policies/management-of-listed-investments/), each mandate specifies a universe, benchmark and risk limits. Exceptions need approval from the body that issued the mandate. The [Ministry’s mandate, §1-8](https://www.regjeringen.no/contentassets/9d68c55c272c41e99f0bf45d24397d8c/gpfg_mandate_updated_translation.pdf#page=4) permits outside managers. [NBIM’s external mandates report, year-end 2025, opening paragraphs and “Selection and oversight”](https://www.nbim.no/en/investments/external-mandates/) records 111 mandates across 103 organizations, covering 5% of assets. The Bank retains control of segregated accounts. Many assignments cover a single country. Comparing two managers serving this one owner can therefore confound forecast differences with different investable universes.

**New Zealand Superannuation Fund**

The fund helps pay for future national pensions. The Guardians must pursue returns on a prudent commercial basis, limit risk to the fund as a whole and consider New Zealand’s international reputation. The Board approves the benchmarks and active risk budget, with day-to-day investment authority delegated to the chief executive and senior managers. The Guardians must consider ministerial directions on risk and return expectations. See the [Guardians’ investment policy statement, 18 June 2025, §§2.1–2.3, 4.9–4.15 and 6.3–6.7](https://nzsuperfund.nz/assets/NZSF-Statement-of-Investment-Policies-Standards-and-Procedures-2025-CD00043.pdf).

The [Board’s reference portfolio](https://www.nzsuperfund.nz/how-we-invest/reference-portfolio/) represents a low-cost passive alternative with 80% in growth investments and 20% in fixed income. The [fund’s description of its actual portfolio, “Active and passive investment”](https://nzsuperfund.nz/how-we-invest/actual-portfolio/) allows active decisions that seek lower risk, higher returns or both, after costs. The [2025 policy, §10.3](https://nzsuperfund.nz/assets/NZSF-Statement-of-Investment-Policies-Standards-and-Procedures-2025-CD00043.pdf#page=21) identifies two benchmarks for the same fund. The Treasury bill return approximates what the government could save by paying down debt. The return on the reference portfolio after costs measures the alternative to active management. A single portfolio can pass one test and fail the other.

**iShares Core S&P 500 ETF**

For this fund, tracking the S&P 500 before fees and expenses is the stated investment goal. S&P Dow Jones Indices determines constituents and weights. BlackRock Fund Advisors uses representative sampling and may hold securities outside the index within stated limits to help manage liquidity and trading costs. The [31 July 2026 summary prospectus, “Investment Objective,” “Principal Investment Strategies” and “Management Risk”](https://www.sec.gov/Archives/edgar/data/1100663/000119312526327930/d113852d497k.htm) describes these permissions. It cannot establish the reason for a particular trade.

**Implication for the paper**

For a comparison of managers, match the instructions at the level where the trading decision occurs. Record who can change those instructions, the role of the benchmark, eligible assets, risk limits and implementation costs. A shared beneficiary can sit behind different instructions. Even identical tracking objectives leave room for differences in execution. These documents establish decision rights and permitted actions. They leave the effects of AI adoption on actual decisions and beneficiary welfare open.

## What the research supports

**The client can express trade-offs in outcomes.** [Goldstein, Johnson and Sharpe (2008), pp. 442–443, Figures 1–2](https://www.dangoldstein.com/papers/GoldsteinJohnsonSharpe_OutcomesVsProducts_JCR08.pdf#page=3) asked participants to construct distributions of retirement income under a budget constraint. Estimating a utility function from those choices is a further modeling step. [ESMA’s suitability guidance of 3 April 2023, paragraphs 11–12, 24 and 47–48](https://www.esma.europa.eu/sites/default/files/2023-04/ESMA35-43-3172_Guidelines_on_certain_aspects_of_the_MiFID_II_suitability_requirements.pdf) distinguishes financial ability to bear losses from risk tolerance and suggests concrete loss scenarios. It puts assessment responsibility on the firm for the services in scope. These are good reasons to ask clients about choices they can evaluate. Neither source establishes a unique, stable utility function.

**The quality of advice is a hypothesis to test.** In Canadian data, [Foerster, Linnainmaa, Melzer and Previtero, November 2014 NBER working paper, Tables 4–5](https://www.nber.org/system/files/working_papers/w20712/w20712.pdf) find that adviser identity helps explain portfolio risk even with investor fixed effects in the switching analysis. The estimates leave the welfare effect open. [Capponi, Ólafsson and Zariphopoulou, author manuscript, §5.1, Proposition 5.1](https://web.ma.utexas.edu/users/zariphop/pdfs/TZ-72.pdf) model a trade-off between learning about risk aversion promptly and reacting to reports biased by recent market returns. Their optimal interaction interval minimizes an approximation under stated assumptions. More frequent questioning need not improve advice.

**An independent manager objective changes the optimization problem.** In [van Binsbergen, Brandt and Koijen, March 2006 NBER working paper, §2.4, equations (18)–(19)](https://www.nber.org/system/files/working_papers/w12144/w12144.pdf), a central investor designs benchmarks for specialist managers with preferences over wealth relative to those benchmarks. Their constant-opportunity example shows how design can restore the centralized allocation under its assumptions. [Cuoco and Kaniel, November 2007 manuscript, abstract and Figure 4](https://w4.stern.nyu.edu/finance/docs/pdfs/Seminars/091w-kaniel.pdf) show that tying compensation to relative performance can affect equilibrium prices. These mechanisms require a specified objective or contract. A useful limiting case connects the two companion surveys.

For positive terminal portfolio wealth $W_T$ and an exogenous positive benchmark $Q_T$ with integrable logs, $E[\log(W_T/Q_T)]=E[\log W_T]-E[\log Q_T]$. If the benchmark and feasible set are unaffected by the manager’s choice, maximizing expected log relative wealth gives the same choice as maximizing expected log wealth. This remains true when the benchmark is risky. A tracking risk limit, an objective such as the probability of outperformance or a nonlinear fee schedule can change that choice. The instruction “beat the benchmark” alone leaves the problem underspecified.

**Keep the measure of skill explicit.** [Sharpe (1991), pp. 7–9](https://web.stanford.edu/~wfsharpe/art/active/active.htm) compares dollar-weighted returns within a defined market. This identity allows a subset of managers to outperform. [Berk and van Binsbergen, NBER working paper 18184, equation (5)](https://www.nber.org/system/files/working_papers/w18184/w18184.pdf) measure gross benchmark-adjusted dollar value added using lagged fund size. A change in that measure, a change in tracking error and a change in client welfare answer different questions.

**Additional participants belong where their decisions change the mechanism.** In [Kyle (1985), pp. 1315–1317](https://people.duke.edu/~qc2/BA532/1985%20EMA%20Kyle.pdf#page=2), market makers infer value from aggregate order flow, so their information is central to price formation. The draft clears a conditional drift at fixed capitalization weights. It has no order flow. A separate market maker would become useful for a study of execution or price discovery. An index provider would become useful if changes to index rules were endogenous. Keep these functions outside the opening model.

## Three mathematical checks

### 1. Can managers follow the instructions perfectly and still harm clients?

Yes. Let $q_i$ be a portfolio assigned before trading with an explicit instruction to replicate it. Let $w$ be the actual portfolio. For $\|a\|_\Sigma^2=a^\top\Sigma a$, the client loss from equation (2) satisfies

$$
2\tau_i[U_i(w_i^\circ)-U_i(w)]
=\|q_i-w_i^\circ\|_\Sigma^2+\|w-q_i\|_\Sigma^2
+2(q_i-w_i^\circ)^\top\Sigma(w-q_i).
$$

The first distance measures how well the assignment fits the client. The second measures implementation error. The cross term can have either sign. An active deviation can improve or worsen an unsuitable assignment. This is a separate accounting identity from the three-term loss in Proposition 2.

Take [case B](../tex/superintelligence/main.tex#L574), where the two informed choices are $m+d$ and $m-d$, $d=(0.3,-0.3)^\top$, $\|d\|_\Sigma=0.06$ and both tolerances equal one. Give the implementer the assigned weights and require exact replication. All four comparisons below use the same true returns. Randomly permuting the two accounts within each manager preserves market clearing in every draw.

| Assignment | Tracking error against instruction | Tracking error against market | Mean annual decision loss |
| --- | ---: | ---: | ---: |
| Correct | 0% | 6% | 0 bp |
| Pooled at the market | 0% | 0% | 18 bp |
| Uniform random permutation | 0% | 6% | 36 bp in expectation |
| Both reversed | 0% | 6% | 72 bp |

A reversal misses each informed choice by $2d$, giving $\tfrac12(2\times 0.06)^2=0.0072$. Both stocks have the same expected excess return. The 72 bp is an annualized shortfall in the client’s surplus objective, with no fall in expected arithmetic portfolio return. A random permutation reverses the pair with probability one half. This explains the 36 bp in [§7.2](../tex/superintelligence/main.tex#L988), which uses independent draws with the same marginal probabilities.

The reversal is a counterfactual deliberately breaking the matching rule. Exact replication is an added instruction. Neither is an optimizing outcome of Proposition 1 with accurate disclosure and correct forecasts. The 22.2 bp in case C comes from shared return error at different clearing returns.

### 2. Is an autonomous AI investor a fourth role?

The draft specifies an objective and a wealth share. A system’s authority to choose its own objectives is a separate assumption. The term $x$ in [§5.1](../tex/superintelligence/main.tex#L661) measures wealth managed for expected financial log growth, with $(\tau,h)=(1,0)$. Any principal can choose this objective. A long horizon or the absence of withdrawals alone does not select it. [Samuelson (1971), pp. 2493–2494](https://finance.martinsewell.com/money-management/Samuelson1971.pdf) gives counterexamples for expected utility.

Let $H$ denote the remaining mandates and $T=x+(1-x)\bar\tau_H$. Substituting $\bar h=(1-x)\bar h_H$ and $\bar\tau=T$ into equation (21) restores the mean error term omitted under equation (23)'s correct-forecast assumption,

$$
\pi^G-m=
\frac{1-x}{T}\left[(1-\bar\tau_H)m-\bar h_H\right]-\Sigma^{-1}\bar e .
$$

* With fixed supply weights, covariance, and remaining mandates, the first coefficient has derivative $-1/T^2$. If $\bar e=0$, the distance to the growth-optimal portfolio (GOP) shrinks to zero unless it is zero already. Individual forecasts can still disagree when the average error is zero.
* With persistent shared bias, the limiting gap is $-\Sigma^{-1}\bar e$. Apply case C’s one percentage point optimism to a market with $x=1$ and identical forecasts. Everyone holds $m$ while the informed GOP holds $5/9$ in the market and $4/9$ in cash. This extension changes the mandates from case C, where clients retain opposite hedges.
* The converse also fails. With correct forecasts and $h_i=(1-\tau_i)m$ for each client, all fully informed advisers choose $m$ and the GOP is $m$, even if every $\tau_i\ne1$ and $x=0$. Holdings alone cannot identify the share of wealth managed for log growth.

Call $x$ the **share of wealth assigned to expected log growth**. To model AI as an independent principal, specify who can revise objectives, retain or distribute wealth and terminate the delegation. To predict $x$ over time also specify returns, withdrawals, transfers and entry. No automatic transition follows from adoption.

### 3. Does helping clients articulate preferences change the economics?

Potentially. The baseline discloses a better estimate of $h_i$ within a category that already fixes $\tau_i$. That preserves the aggregate hedge. Consider a separate extension in which the adviser must choose one portfolio for clients with different, initially hidden risk tolerances. Retain the normalization in equation (2), a common forecast $\hat\mu$ and wealth-weighted average utility within category $C$. Its first-order condition is

$$
\hat\mu=\Sigma\left(w_C E_s[1/\tau\mid C]-E_s[h/\tau\mid C]\right).
$$

Hence the effective tolerance is the weighted harmonic mean $T_C=1/E_s[1/\tau\mid C]$ and

$$
w_C = T_C E_s[h/\tau\mid C]+T_C\Sigma^{-1}\hat\mu .
$$

Once individuals can choose separately, their tolerances enter aggregate demand through the arithmetic mean, as in [Sharpe’s Nobel lecture, pp. 315–318](https://www.nobelprize.org/uploads/2018/06/sharpe-lecture.pdf#page=4), allowing for the draft’s normalization. The harmonic mean above follows from the added common-portfolio restriction and the specific welfare weights. Rescaling each client’s utility separately can change the pooled decision.

For example, use the two stocks, zero hedges, correct forecasts, equal wealth and tolerances $0.5$ and $1.5$. With one common portfolio, effective tolerance is $0.75$. Clearing requires a **3.00%** expected annual excess return on each stock. After disclosure, the mean tolerance is one and the required return becomes **2.25%**. The first client invests half in the market and half in cash. The second invests 150% in the market, financed by borrowing 50%. Both allocations clear. This is a comparison of equilibria with borrowing allowed. The 75 bp difference measures the change in the market premium. Client welfare requires a separate calculation.

This example identifies a useful extension of the paper. Keep it separate from learning which obligations the client faces. It assumes existing preferences can be learned and leaves the formation of new preferences open.

## Verification and scope

The [existing reproduction script](../code/superintelligence/check_superintelligence.py) passed for all four columns of Table 1 and 500 generated markets. Separate NumPy checks evaluated the two assignments directly from utility and tested the identities above in 500 further generated markets. They used seed 20261213, two to six securities, six clients and four values of $x$ per market (0, 0.5, 0.95 and 1). The checks concern the algebra. The examples do not estimate the prevalence or consequences of AI delegation.

**Editorial priority.** Put the three decisions and the assignment example in the opening, identify the combined adviser and manager in §2, qualify $x$ in §5 and match mandates in §7. Reserve a separate model of contractual incentives or preference formation for work where those decisions are the question.
