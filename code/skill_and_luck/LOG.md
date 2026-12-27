# Log: Skill and Luck in Financial Portfolios (`skill_and_luck`)

One entry per round of work: question, command, result, place in the paper, wrong turns, open points.

## Entry 1, 2026-12-27: numbers of our own, and a rewrite of the review

**Command:** `python3 code/skill_and_luck/check_review.py` (Python 3.11, NumPy, about 5 seconds, fixed seeds)
**Output:** `data/skill_and_luck/results/review_checks.txt`, `fig_track_record.dat`, `fig_rank_persistence.dat`, `fig_skilled_share.dat`

| Block | Question | Result | In the paper |
|---|---|---|---|
| R1 | How long must a track record be? | At an information ratio of 0.5: 16 years to an expected t of 2, 25 years to 80% power, 90 years for the best of 1,000 funds | Figure 1, B.1 |
| R2 | How much of an estimated alpha is credible? | 12% with the Fama–French numbers, so 5% becomes 0.6% | Section 1.1, B.1 |
| R3 | Can differences in risk explain the persistence in Bhootra et al. (2015)? | Largely. θ = 0.23 / 0.01 / 0.23 without any skill, published 0.245 / 0.064 / 0.262. Ranking by t-statistic removes it | Section 2.7, Figure 4, B.3 |
| R4 | How large is the skill share in Cornell (2009)? | 1.7% instead of 8.2% once luck is removed. Survivorship raises it: 5% if the weakest tenth is missing, 12% if the weakest third is | Section 2.2, B.2 |
| R5 | What do the inverted hurdles of Benhamou et al. (2019) do? | At ρ = 0.9 a manager without skill passes 46% of the time instead of 5%; at ρ = 0.2, 14% | Section 2.7, Table 3, B.4 |
| R6 | Do the variance shares in Gao et al. (2026), Table 3, sum to 100%? | Only at one month. 104% to 110% at 12 to 60 months | Section 2.5 |
| R7 | Published shares of skilled funds | Quoted, with sources | Figure 2 |
| R8 | Are the talented overrepresented among winners in Pluchino et al. (2018)? | Hardly: 2.3% of agents, 3% of wins | Section 3.4 |

**Mistakes in the earlier draft, now corrected**
- It repeated Cornell's claim that survivorship inflates the spread of skill. Losing weak funds narrows it.
- It called the 693 funds without a 15-year record "67% attrition". They all reported a return for 2004, so most are probably young funds. True attrition is unknown.
- It gave two different false-alarm ranges for the test of Kosowski et al. (2006) without saying that they come from different samples (Harvey and Liu 2022, Table B.I Panel B and Table B.III Panel B).
- It presented a decline in skill as a main conclusion. The evidence is two studies, and Pástor, Stambaugh and Taylor (2015) find rising skill with rising competition.

**Wrong turns**
- The first version of R3 fitted θ by maximum likelihood. The paper uses minimum χ² on ten ranges, so the script now does that. θ hardly changes.
- We wanted to compare χ² as well. At the published θ our ranges give 110 / 6 / 126, the paper reports 220 / 16 / 122. The first two do not fit, so the paper's ranges must differ from ours. It does not report them; we compare θ only.

**Open points**
- The published θ at the median (0.064) lies above our simulated range (0 to 0.04). Unexplained.
- R3 keeps each fund's risk constant for 15 years. Risk that changes over time would weaken the effect.
- Pástor, Stambaugh and Taylor (2015) and Berk and van Binsbergen (2016) were not yet read at this point. Settled in entry 2.
- Barber, Huang and Odean (2016) was read as the accepted manuscript of May 18, 2016.

## Entry 2, 2026-12-27: nine context papers checked against their text

**Question:** Do the papers we cite in one sentence say what we claim?
**Method:** The passages behind each claim were read in the PDFs in `literature/skill_and_luck/` (abstract, introduction, results, conclusion; not every table). No calculation of our own.

| Paper | What we said | What the paper says | Change |
|---|---|---|---|
| Pástor, Stambaugh, Taylor (2015) | Managers became more skilled | Funds did, from 0.24% to 0.42% per month (1979 to 2011). Skill is constant within a fund by construction, so the rise comes from new funds. Gross returns show no trend | Corrected, caution added (2.4). Open question rewritten, because the paper already does what we asked for |
| same | Cited for returns that fall as a *fund* grows | The unbiased fund-level estimate is not significant. The strong result is for the size of the *industry* | Corrected (1.1) |
| Berk, van Binsbergen (2016) | Same flow pattern, read as evidence about risk | Confirmed. The best model gets the direction of flows right only about 64% of the time | Limit added (4.2) |
| Kosowski (2011) | Funds do better in recessions | After adjusting for risk, by 3% to 5% a year | Made precise (2.4) |
| Glode (2011) | Investors may accept a lower alpha | A model: a skilled manager who delivers in bad times can show a negative average alpha | Made precise (2.4) |
| Kacperczyk, Van Nieuwerburgh, Veldkamp (2014) | The same managers pick and time | Only the best quarter. The other funds show no such ability | Corrected (2.4, open questions) |
| Huang, Sialm, Zhang (2011) | Funds that shift risk do worse | Only funds that *raise* risk: -0.29% per month against -0.05%. Lowering it does no harm | Corrected (2.5) |
| Niessen-Ruenzi, Ruenzi (2019) | Flows suggest a bias | Confirmed, and stronger: growth lower by over a third, equal performance, and a gap even for index funds in the experiment | Extended (4.2) |
| Berk, van Binsbergen, Liu (2017) | Families give more money to better managers | Reallocation creates value: at least $474,000 a month after a promotion. No gain is detected when managers change firms, and the authors warn that such moves are chosen | Corrected, warning added (4.1, open questions) |
| Cohen, Coval, Pástor (2005) | Shared holdings signal skill | Confirmed: 2.4% to 4.4% a year between top and bottom fifth at similar past alpha (returns before fees, 1982 to 2002) | Number added (4.2) |

**Our own reading, not a claim of the authors**
- The rise in skill in Pástor et al. follows largely from the adjustment. If average gross returns are flat, the industry grows and its estimated effect is negative, then estimated skill must rise. In their sample from 1979 the industry share rises by 14.4 points at a slope of 0.0164, which adds back about 0.24% per month; estimated skill rises by 0.18%.
- Their Figure 3 covers 1979 to 2011 but uses the steeper slope estimated from 1993 on (0.0326). With the slope for the plotted period, the gap in 2011 would be about 0.24% per month instead of almost 0.5%.

**Open points**
- Barras, Scaillet and Wermers (2010) find a falling share of skilled funds even before expenses; Pástor et al. find flat average returns before fees. One counts funds that stand out, the other averages all funds, and the benchmarks differ. Not reconciled.
- Berk and van Binsbergen (2016) and Berk, van Binsbergen and Liu (2017) were read as accepted manuscripts.
