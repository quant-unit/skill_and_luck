# Referee report on “Unbeatable Is Not Optimal”

14 December 2026 · [Appendix C](../../tex/gop/appendix_unbeatable.tex) at `6ebf3be` · [Sources and theorem numbers](REVIEW_SOURCES.md) · [Reproducible review checks](review_appendix_c.py)

**Recommendation — major revision.** The most valuable result is the construction in C.5. In a specified limiting market the entire public return history can have the same distribution for arbitrarily different full-information advantages. That is stronger than saying that two investors can have different information. The construction survives scrutiny. The general claim in C.6 needs a spanning condition and a fixed information structure. C.9 gives a defensible price-taking entry condition for a particular information product. None of the three empirical tests measures that hidden advantage.

I found **no fatal flaw in the existence example**. A claim labeled **fatal** below fails in the stated generality. **Must be fixed** marks an issue affecting a theorem, attribution or interpretation. **Minor** marks a qualification that leaves the main calculation intact. Line numbers refer to the TeX source unless a different file is named.

## 1. Correctness

| Proposition | Judgment | Decisive check |
|---|---|---|
| C.1, lines 43–58 | Correct in a common admissible strategy class | The density process cancels the candidate in the conditional expectation. Attaining the bound requires access to the oracle strategy. |
| C.2, 64–73 | Correct with a boundary convention | Brownian first passage gives the displayed signs and multiplier. At zero shortfall define power as zero. |
| C.3, 145–159 | Correct inequalities | A spherical mixture in the orthogonal complement gives the stated total variation bound, including dimension one. Interpret the last bound in nats. |
| C.4, 175–184 | Correct in the stationary, independent, equal-source model | The positive Riccati root gives the identity. With a signal redefine both growth rates using the larger information set. |
| C.5, 224–245 | Valid construction, finite-horizon statements need repair | A steady error variance need not give a stationary public estimate. The return-only limit works either way. |
| C.6, 266–282 | False under a literal nonzero-loading reading. Correct under explicit spanning and fixed-record assumptions | The gain uses the projection of the drift error onto tradable exposures. |
| C.7, 284–299 | Correct linear clearing example | The stated demand equation and volatility multiplier follow for dollar gains and a dividend rate. |
| C.8, 301–313 | Correct filter for a specified observation pair. Assumptions incomplete as written | Clearing must reveal the noisy sum and the rest of the record must be specified. Variance and tradable growth can differ. |
| C.9, 315–328 | Correct calculus and conditional no-entry result | The marginal value is positive, finite and decreasing. The product, horizon and fee units matter. |

### C.5 — Which return law is being compared?

**Must be fixed, lines 228–245.** Put $c=\phi\omega$ and $a=c/(1+c)$. Under the proposed policy, $dY=dX-a m\,dt$. Given the initial estimate, the filter can be solved from either record because

$$
dm=-\kappa m\,dt+P(dX-m\,dt)
   =-[\kappa+P/(1+c)]m\,dt+P\,dY.
$$

This proves two-way recovery for the proposed linear solution and verifies the price-taking best response. In public information $dY=m\,dt/(1+c)+d\bar W$. Under full information the extra drift is exactly $\theta-m$. Orthogonality therefore gives the growth difference $NP/2$. This is a genuine, useful calculation.

The exact finite-horizon entropy claim needs more than initializing the error covariance at $P$. For a concrete counterexample take $m_0=0$ publicly known, $\theta_0\sim N(0,PI)$, and the specified OU dynamics thereafter. The filter covariance stays at $P$ but $dm=-\kappa m\,dt+P\,d\bar W$ gives $\mathbb E\|m_t\|^2=N(v-P)(1-e^{-2\kappa t})$. With $g_0=N(v-P)/2$ the return-history divergence from Wiener measure is

$$
D_T=\frac{g_0}{(1+c)^2}
\left[T-\frac{1-e^{-2\kappa T}}{2\kappa}\right].
$$

For the five-year half-life at one year this is just **12.7%** of the asserted value. The simulation discards 60 years before measuring growth ([check script, lines 134–148](check_gop_unbeatable.py#L134)). It cannot settle the initialization issue.

A clean repair is to draw a public $m_0\sim N(0,(v-P)I)$ and set $\theta_0=m_0+e_0$ with independent $e_0\sim N(0,PI)$. Average over $m_0$ and compare the **joint** law of $(m_0,Y_{[0,T]})$ to the same initial distribution times independent Wiener measure. Equivalently average the conditional divergences. Marginalizing out $m_0$ subtracts $I(m_0;Y_{[0,T]})$ by the chain rule. If the record literally starts with prices at zero, use the time integral of public growth or state a long-run rate. Give the private investor a stationary signal history too, or use time-dependent $P_k(t)$ in part 4.

**Must be fixed, lines 235, 249–253 and 299.** At the limiting feedback $a=1$, $Y=\bar W$ exactly in the public filtration. This is stronger than a simulation of zero autocorrelation. It also explains why there is no contradiction in learning from $Y$ when $Y$ is Brownian. The investor knows the transformation, and the joint law with the latent state still depends on the parameters. At every finite $c$ with $g_0>0$, divergence grows linearly in the long run. Taking the competitive limit first is essential. The limit describes normalized residual returns, with fixed observation noise and no extra data supplied to the tester. C.7 actually allows the quadratic variation of dollar gains to change. Its known baseline volatility would make that change observable. Neither the finite-capital result nor C.7 gives general observational equivalence of market prices.

**Minor, line 251, but change the claim of exact optimality.** [The updating script](check_discrete_updating.py#L32) uses a weak-signal Gaussian approximation. It extrapolates the last estimate by mean reversion between revisions and uses all intervening observations at the next revision. For standardized Gaussian increments with excess covariance $C$, the likelihood-ratio quadratic form weights eigenmodes by $\lambda_j/(1+\lambda_j)$, where $\lambda_j$ are eigenvalues of $C$. The script uses first-order weights and a normal critical value. I numerically inverted the two weighted chi-square laws on 64, 128 and 256 point grids. The finest-grid powers for 100 years are **31.10%, 12.69%, 6.77%, 5.35%**, respectively. The main rounded comparison stands. Daily updating is slightly above chance. Call 27,000 years an approximation. [Martin and Nagel, Proposition 4](https://personal.lse.ac.uk/martiniw/HighDimRE_21.pdf) give convergence of the rejection probability to one as both dimensions grow at a specified ratio. That differs from an almost-sure claim or a theorem based solely on updating frequency.

### C.6 — Spanning is doing real work

**Fatal to the unrestricted reading, lines 269–279.** If “load on all components” already means full column rank, make that explicit and this objection becomes a wording repair. Otherwise take a public record with two Brownian noise components and $\theta=(A,-A)$, where $A$ is an independent nondegenerate centered Gaussian constant. A single zero-net-supply security pays excess gains

$$
dR=(dX_1+dX_2)/\sqrt{2}.
$$

Both loadings are nonzero. Public log investors demand zero, clearing the market, and cash is the GOP even for someone who knows $A$. Yet C.6 predicts a strictly positive advantage $\mathbb E[(A-\mathbb E[A\mid X])^2]$ at every finite date. The drift cancels in the only traded direction.

For public Itô gains $dR=\mu\,dt+\sigma\,d\bar W$, put $\lambda=\sigma^+\mu$ using the Moore–Penrose inverse and $\Pi=\sigma^+\sigma$. Assume $\mu$ is in the range of $\sigma$, unrestricted trading in its row space and finite expected squared market prices of risk. Completing the square over attainable Brownian exposures gives

$$
g_{\rm public}=\tfrac12\mathbb E\|\lambda\|^2,\qquad
g_{\rm full}-g_{\rm public}
=\tfrac12\mathbb E\|\Pi(\theta-m)\|^2 .
$$

Since $\Pi$ and $\lambda$ are public, the cross term vanishes. Full column rank almost everywhere makes $\Pi=I$. More generally it suffices to span the error itself. With different traded subspaces, identical public knowledge can support different advantages. This projection formula would improve the appendix and explain Panel B of Table C.2.

**Must be fixed, lines 266–282 and [main.tex, line 717](../../tex/gop/main.tex#L717).** State that the joint law of $(\theta,X)$ is fixed across equilibria and that discounted gains are public continuous Itô processes with the requisite integrability. Measurability of orders alone need not select a unique public price when clearing has multiple solutions. If prices are already part of the specified record, their public measurability is built in. Neither interpretation proves that a change in equilibrium preserves the observation technology. For a prices-only conclusion give a recovery argument as in C.5. For example, $dR=\operatorname{sign}(X)dX$ with Brownian $X$ has unit absolute loading yet is unchanged by replacing $X$ by $-X$. A price path need not recover the whole record even at full rank. Investors observing $X$ can still span the innovation.

The fixed-record result does not imply that competition eliminates the public risk premium. For example, take $dR=\ell\,dt+d\bar W$ with $\ell\ne0$, unit aggregate log capital and public supply $\ell$ in exposure units. Demand clears at $\ell$ and public growth is $\ell^2/2$. The hidden difference is unchanged. For the information identity use [Duncan's independent-input theorem](https://doi.org/10.1137/0119020) with trivial initial information, or condition appropriately on initial public data. [Ankirchner, Dereich and Imkeller, Theorem 5.13](https://arxiv.org/pdf/math/0503013) specifically concerns an initial enlargement. Their Theorem 5.11 is the more general filtration statement.

### C.9 — A correct marginal price for a specified product

**Must be fixed, lines 180, 236, 257 and 317–328.** Specify the additional observation $dZ_t=\sqrt{k}\,\theta_t\,dt+dB_t$ with independent Brownian noise, uniform across components, and a divisible constant $k\ge0$. State that all potential purchasers are atomless log investors facing the same opportunities and a recurring charge $\gamma k$ in log growth units. A copy of the return signal can have the same standalone precision and no incremental value. Precision must describe independent additional information.

Under these assumptions $V(k)=N(P_0-P_k)/2$ and implicit differentiation gives

$$
V'(k)=\frac{NP_k^2}{4[\kappa+(1+k)P_k]},\qquad
V'(0)=\frac{g_0}{\sqrt{1+2v/\kappa}}.
$$

The numerator decreases and the denominator increases for $v>0$. Thus $V(k)\le kV'(0)$, and the corner satisfies the unilateral deviation test, including equality. If the fee is lower, a small positive precision pays in steady state. This proves a no-purchase equilibrium conditional on the specified uninformed market and permissible deviations. It neither requires a solution of a positive-entry equilibrium nor characterizes one. The unilateral gain in C.5 is the same at finite $c$.

**The threshold even survives a useful stress test.** Start a new subscriber at the public variance $P_0$. Under the same Gaussian filtering equation with deterministic time-varying precision $k_t\ge0$, let $P(t)$ denote that subscriber's variance. Then $0<P(t)\le P_0$ and

$$
k_t=f(P(t))+\frac{d}{dt}\frac1{P(t)},\qquad
f(p)=2\kappa v/p^2-2\kappa/p-1.
$$

On this interval $f$ is convex, $f(P_0)=0$ and $f'(P_0)=-2(\kappa+P_0)/P_0^2$. Integrate the tangent bound. The boundary term is nonnegative, so cumulative gross gain $\int_0^T N(P_0-P(t))/2\,dt$ is at most $V'(0)\int_0^T k_t\,dt$. Thus pulsing a deterministic subscription cannot defeat the sufficient cutoff. A new subscriber's finite-horizon benefit is smaller than the stationary benefit, so avoid asserting necessity at every horizon.

**Must be fixed, lines 315–328.** In row four, $V'(0)=0.99029\%$ per year and $V(1)=0.98081\%$. A price of $0.985\%$ exceeds the value of one whole unit but still induces a fractional purchase. Use the marginal threshold for divisible precision and $V(1)$ for integer units. The small-$k$ approximation is $k g_0/\sqrt{1+2v/\kappa}$, close to $k g_0$ only for weak sources. At $v/\kappa=4$ the slope is $g_0/3$.

The fee is proportional to current wealth. At the example's threshold it is about USD 990,000 per year per unit on USD 100 million, or USD 99 million on USD 10 billion at those wealth levels. A common fixed dollar subscription becomes cheaper relative to wealth as wealth rises. Fixed fees, resale, pooling, strategic price impact and information products that bypass this precision menu require separate analysis. [Grossman and Stiglitz, Theorems 2–3](https://www.pims.math.ca/files/Grossman_Stiglitz1980.pdf) compare the offered signal with its cost. They do not require a noisy signal to cost as much as omniscience.

### C.1 to C.4 — Evidence and the stationary identity

**Must be fixed, lines 19–25.** The opening quantifier over strategies is false. In a one-period fair complete market let two strictly positive unit-cost bets each pay 21 on a different disjoint event of probability 0.04 and $1/6$ otherwise. Both have mean one. Cash is log-optimal by Jensen. Both bets can be fixed in advance, yet the probability that at least one crosses 20 is 8%. Ville's inequality protects each comparator or one preweighted mixture. For a family use thresholds $1/(\alpha w_i)$ with $\sum_i w_i\le1$. Require a public candidate with the numéraire property in the same admissible class, or state the hypotheses under which log optimality implies it. A failure to reject is an outcome of a particular test.

**C.1, minor clarification at lines 44–60.** I checked the conditional density cancellation, direction of KL, Jensen step and monotonicity of binary KL. Positivity, the true martingale assumption and a common strategy class matter. Equality in part 2 requires that the oracle relative wealth be a measurable statistic of the histories allowed to the tester, with the same strategy admissible under every null. In the limit of C.5 the public laws coincide while the state-aware trader earns $h>0$. No statistic of only those returns attains positive expected log evidence against the zero-premium law. A full-information KL bound can remain valid and be very loose. The binary threshold is 1.90644 nats. The 85% comparison is a ratio of geometric means, with no general conclusion about median or realized wealth.

**C.2, minor at lines 65–75 and [check script, lines 5–6](check_gop_unbeatable.py#L5).** Substituting log-ratio drift $d^2/2$ and diffusion $d$ in the first-passage distribution gives the printed formula, 2.88 nats and power about 0.624 at 100 years. Add the $\Delta=0$ limit and remove “best” from the script. This is the crossing probability of one particular test. Against a known constant drift direction at a fixed deadline, a one-sided normal likelihood-ratio test gives $\Phi(\sqrt{2\Delta}-1.64485)\simeq0.775$ at 2.88 nats. Even a rule that waits until the deadline and tests just once controls the probability of ever rejecting. Figure C.1 compares continuous oracle monitoring to monthly monitoring of the mixture. The script's matched monthly oracle value is 0.617.

**C.3, minor at lines 146–166.** Writing $d=N-1$, the mixture likelihood ratio has second moment at most $e^{\rho^2/2}$ by the spherical even moments. Cauchy–Schwarz gives the advertised total variation bound. Jensen under the mixture bounds the average extra expected log wealth by $\log\mathbb E_0 Z^2\le\rho^2/2$. This is an absolute number of nats under a uniform direction prior. Its fraction of the extra premium is bounded by $\min(1,\rho/\sqrt d)$. “Unknown direction” alone need not mean uniform. Replace “with probability ... every valid ... bound” by “for each valid bound, with probability ...”. The theorem concerns excess width of a confidence bound on expected premium at observed dimension $N$. It neither precludes a finite bound at fixed $N$ nor proves that the dimension of observed returns is unknown. A distinct nonidentification result follows from C.5.

**C.4, minor at lines 173–217.** In joint stationarity $\mathbb E\|m\|^2=N(v-P)$, so $h^2=N\kappa g$. With independent additional signals use $h_k^2=N\kappa g_k/(1+k)$, where $g_k$ is the optimum using both streams. Holding the old $g$ fixed would give a different result. Equal marginal OU variances are insufficient without mutual independence of sources or the corresponding diagonal structure. For unequal independent sources Cauchy–Schwarz gives the stated upper bound, with equality when $g_i$ is proportional to $\kappa_i$. The calculation is for growth before price pressure.

I get $h=2.039334$ nats per year, $S=2.02452$, a 0.488% attainable share and $P=0.00135956$. The 204% is a log rate. $S$ is the root mean square instantaneous market price of risk, equivalently a growth-based Sharpe measure here. It is not automatically the unconditional annual arithmetic Sharpe of a rebalanced portfolio. The known-premium benchmark must already take the log-optimal known exposures with the residual opportunity specified as in the model. An arbitrary cap-weighted market need not do that.

### C.7 and C.8 — What the price example demonstrates

**C.7, minor at lines 262–299.** With $r,\eta,\sigma_D>0$ and $D_t$ a dividend **rate**, the excess dollar gain per share is $\sigma_D[(1-a)m\,dt+M\,d\bar W]/r$. Clearing the log investors' dollar drift-over-variance demand against the specified linear demand gives the displayed increasing-versus-decreasing equation and unique $a$ within this ansatz. Integrating the conditional expected dividend rate gives $D_t/r+\sigma_Dm_t/[r(r+\kappa)]$ in the limit. The multiplier applies to dollar gain volatility. Gaussian levels can be negative, so this is a stylized cash-flow claim. Call the section a price-level equilibrium with fixed risk capital. Endogenous wealth dynamics and optimality of the other demand schedule are not supplied.

**C.8, must be fixed at lines 303–313 and Table C.2.** Specify stationary independent Gaussian OU inputs, independent observation noise, known coefficients, public net supply or equivalent observability of $\zeta=q\theta+u$, and a public filtration generated by $\zeta$ and the original noisy fundamental observation, with no other informative signal. Under these assumptions $\beta=qv/(q^2v+s_u^2)$ makes $\theta-\beta\zeta$ orthogonal to the entire $\zeta$ path. Gaussianity gives independence and residual *prior* variance $v/(1+\rho^2)$. Filtering that residual gives the stated steady root. The posterior itself need not fall by exactly that factor. An additional public independent measurement of the drift with precision one, for instance, changes the right side of the Riccati equation to $2P^2$, even with all remaining demands public.

Panel B's all-risks-traded caveat is essential. The numerical equilibrium in [the check script, lines 191–220 and 305–336](check_gop_unbeatable.py#L191) has a second innovation and one stock per source. It computes $h=P L^2/(2q_2)$ in its notation. At the final calibration this gives 0.06070 versus $P/2=0.06185$. Lines 251–267 of that script print posterior variance ratios. The prose should distinguish revelation about the state, the informed investor's advantage on traded assets and the change in public investors' attainable growth. Finite informed positions generally leave positive residual variance.

## 2. Substance

**Keep C.5 as the central result.** A statement about weak and strong efficiency by itself says nothing about identification from the full law of returns. For any proposed gap $H>0$ and fixed $N,\kappa$, set $g_0=H^2/(N\kappa)$ and $S^2=2(H+g_0)$. Under the limiting feedback in C.5 the public normalized return law is Wiener measure for every $H$, including the degenerate zero case. A returns-only upper confidence bound valid for all these models would have to be infinite with probability at least $1-\alpha$. This follows by sending $H$ to infinity under that one common law. Specify that the outside tester does not observe the parameters, initial estimates or trades that distinguish the models. The investors can know what the tester does not.

**A stronger finite-capital corollary is available.** This is my derivation from C.5, with no priority claim. An outside researcher may know $N,\kappa$ but have only the return history, with both $S$ and $c=\phi\omega$ unknown. Write $b=m/(1+c)$, $p=P/(1+c)$. Then

$$
dY=b\,dt+d\bar W,\qquad db=-\kappa b\,dt+p\,d\bar W .
$$

Fix any $p>0$. For every finite $c\ge0$ choose $P=(1+c)p$ and $v=P+P^2/(2\kappa)$. These are valid stationary models. The stationary law of $b_0$ is always $N(0,p^2I/(2\kappa))$. The entire public return law, including its nonzero predictability, is identical for every such pair of parameters. Yet

$$
g=\frac{Np^2}{4\kappa},\qquad h=\frac{NP}{2}=(1+c)\sqrt{N\kappa g}.
$$

Thus even an infinitely long **predictable** return series admits no finite uniform ceiling for $h$ in this family. At observed $g=1\%$ with row-four breadth and persistence, $c=0$ and $c=1$ permit the same return law with $h=2.039$ and $4.079$ nats per year. This compares different underlying premia as well as pressure. C.5 itself changes pressure at fixed underlying premia. An observer given $c$ could distinguish the two calibrations. The construction also shows exactly why the 1% in Table C.1 must be an uncrowded input.

That argument separates three questions worth publishing together. How much evidence can a test collect, how much log growth could a better-informed trader earn, and can a returns-only observer estimate that amount? C.5 answers the third in a particular equilibrium. C.6 identifies which part survives changes in prices **given** a fixed experiment and traded span. Without a separate theorem preserving that experiment, public measurability adds little economic content to C.6. A direct proof of causal recovery under a larger class of clearing rules would strengthen the contribution.

## 3. Novelty

**Must be fixed, line 32.** The detailed [source note](REVIEW_SOURCES.md) gives parameter maps, assumptions and the requested additional comparisons. My judgments are as follows.

| Claim | Prior result and recommended attribution |
|---|---|
| C.4 | [Bel Hadj Ayed et al., Theorems 2.2 and 3.2, equations (11) and (18)](https://arxiv.org/pdf/1510.03596) give both expected log rates for one OU source. Subtract and sum identical copies to obtain C.4. Call it a useful re-expression. [Sass, Westphal and Wunderlich, Lemma 2.2 and Proposition 5.1](https://arxiv.org/pdf/1807.00568) supply the noisy-signal filter and value. |
| C.5–C.6 | [Georgiou and Lindquist, Lemma 8](https://arxiv.org/pdf/1103.3005) give the observation-filtration argument under well-posed feedback. [Grossman and Stiglitz, footnote 3](https://www.pims.math.ca/files/Grossman_Stiglitz1980.pdf) and [Wang, §5.1](https://web.mit.edu/wangj/www/pap/Wang93.pdf) give economic precedents. [Ankirchner et al., Remark 5.10 and Theorems 5.11, 5.13](https://arxiv.org/pdf/math/0503013) give the log-value results under their assumptions. I did not locate the full comparison across capital levels in C.5. Claim the construction and interpretation. |
| C.8 | [Wang, Lemma 4.1, Theorem 4.1 and Appendix A, equation (A.8)](https://web.mit.edu/wangj/www/pap/Wang93.pdf) specialize to this posterior variance. Add a precise citation. |
| C.9 | [Verrecchia, Lemma 2 and equation (8)](https://people.duke.edu/~qc2/BA532/1982%20EMA%20Verrecchia.pdf) already gives a zero-precision corner in a rational-expectations market. [Takeuchi, Theorem 4](https://www.jstage.jst.go.jp/article/iscie/28/12/28_467/_pdf) gives the stationary marginal equation. [Knochenhauer, Merkel and Zhang, Lemma 6.1 and Proposition 6.5](https://arxiv.org/pdf/2408.09693) give a related OU inaction threshold. I found no identical log-market theorem with this free baseline and displayed cutoff in terms of $g_0$. Describe it as a specialization. |

Proposed replacement for the novelty sentence follows.

> We combine known filtering and log-utility results in an equilibrium example where public trading reduces attainable growth while the value of knowing the latent drift stays constant. We express that value in terms of pre-competition growth, breadth and persistence, and derive the no-purchase price for an independent Gaussian signal sold by precision.

## 4. Evidence

**The three primary decisions were reported fairly under their own rules.** Each disappointment is visible, the sign of the first surprise is preserved, and C.7 and C.8 explicitly limit the inference about the main claim. The first and third tests reject joint specifications. The second fails a required significance gate. Those are different kinds of failure.

| Test | Reproduced primary result | What the result supports |
|---|---|---|
| [1. Learning cost](../../data/gop/results/learning_cost.txt) | 25 size/value portfolios, average 0.861 versus 0.462, gap +0.40, band [−0.23, +0.23], simulated two-sided $p=0.0010$ | A clear miss of the Gaussian constant-parameter benchmark. The 100-portfolio set's $p=0.018$ misses the adjusted cutoff. |
| [2. Lifespan](../../data/gop/results/premium_lifespan_test.txt) | Early 0.517, late 2.11, early $p=0.063$. The plan requires $p<0.05$ before classifying persistence. | Insufficient evidence at the early lags under this test. No evidence of absence follows. |
| [3. Changing risk](../../data/gop/results/changing_covariances_test.txt) | Average −0.15 inside [−0.30, +0.30], $p=0.303$. Length −0.24 outside [−0.19, +0.19], $p=0.005$. Old average +0.37, $p=0.001$. | The revised rule fails on length. Its mean discrepancy is smaller in magnitude than the earlier formula's on these data. |

**Must be fixed, chronology at lines 378, 420, 431 and [main.tex, line 717](../../tex/gop/main.tex#L717).** All frozen plan and code digests match. The [first plan](prereg_learning_cost.md), code, digest and results first appear together in `bc29e03`. The [regional plan](prereg_premium_lifespan.md) and [changing-risk plan](prereg_changing_covariances.md) appear in `002d6d5` and `dd49a1c` before their result commits `94f2a51` and `77dc2b2`. These are unsigned local histories. A hash checks content against a manifest. Neither it nor commit order proves first access to returns or rules out earlier runs. Document these as internally frozen designs with author-reported download order. I found no evidence that a primary rule was changed to obtain a desired result.

### Test 1

**Must be fixed, lines 380–408.** Appendix B derives optimized instantaneous expected log growth for scaled plug-in weights. For a fresh monthly independent observation $r$ with mean $\mu$, covariance $\Sigma$ and past-based random weights $w$, the population arithmetic Sharpe used for comparison has denominator

$$
\operatorname{Var}(w^\top r)=\mathbb E[w^\top\Sigma w]+\operatorname{Var}(w^\top\mu).
$$

The formula uses just the first term. Even with one asset, known unit variance and $w=\hat\mu$, the omitted term is $\mu^2/M$. With estimated covariance it is generally positive too. A finite sample ratio has further sampling effects. Call the formula a benchmark approximation for the monthly statistic. The simulator re-estimates $S$ and computes the actual statistic, so this distinction alone does not undo the rejection.

**Must be fixed, lines 380–388 and 435.** At the scale used by [test_learning_cost.py, lines 47–72](test_learning_cost.py#L47), the 25-portfolio rule gives monthly total returns at or below −100% in **163, 68, 32 and 8** of 724 months, respectively. October 1987 gives −1,348.5% for the five-year window. I included the T-bill return. These are one-month excess payoff series, with the position effectively reset after losses. A fixed positive rescaling preserves the excess Sharpe. Present the tables as scale-free comparisons of trading directions and avoid implying that a log investor could compound the raw positions. An investable claim needs an ex ante risk and solvency rule.

**Minor design qualifications, lines 384–412.** The rolling weights use only prior returns. $S$ is fitted to the whole history, including evaluation months, so the benchmark is retrospective. The nonnegative truncation also removes strict unbiasedness of squared Sharpe. The complete-case code looks forward, but I verified that the first 480 months already select exactly the same columns for all six primary U.S. sets. This concern has **no realized selection effect here**. A future replication can freeze the universe at the start of evaluation.

The Bonferroni target is nominal. Known null parameters would make cross-universe independence unnecessary. Here calibration uses an estimated $S$, finite simulation and extreme quantiles. The [false-alarm check](../../data/gop/results/learning_cost_false_alarms.txt) reports 0.83–2.67% per universe against 1.67% targeted, on a limited grid. Label bands as simulated null acceptance regions. Shuffling changes sequencing, volatility clustering and the allocation of months to training and evaluation. The result for the 25 is about the average over windows. The hedged secondary run uses unhedged simulations for its bands ([lines 132–147](test_learning_cost.py#L132)), omitting beta estimation and the difference-of-squared-Sharpes estimator. Reproduce the hedge in those simulations or keep this check descriptive.

### Test 2

**Must be fixed, lines 414–420.** The lagged inner product is a signed persistence statistic. For $r_t=\mu_t+\varepsilon_t$ with constant known covariance and shocks independent across time and of the whole premium process, it measures $12\mathbb E[\mu_{t-L}^\top\Sigma^{-1}\mu_t]$. A common stationary OU decay then gives the proposed exponential shape. In general it is neither a squared Sharpe nor an identified lifetime. For a scalar zero-mean stationary AR(1) with coefficient $-1/2$ and unit unconditional variance, the lag-one statistic with unit weight is $-6$. Serial dependence, risk changes, changing weights and past shocks that influence future premia all affect it. A negative estimate alone would not demonstrate this population issue.

The implementation does a useful leave-one-out correction for observations inside the covariance window, which the text should specify. The usual inverse-Wishart correction requires the corresponding sampling assumptions. [The paper's own simulation](../../data/gop/results/premium_lifespan.txt) gives 3.71 against 5.04 at lags 13–60 with changing volatilities. For the regional results early lags start in July 2000, late lags in July 2010. The [common-date exploration](../../data/gop/results/premium_lifespan_regions_exploratory.txt) still finds an early value of −0.08 from July 2010. That strengthens the descriptive puzzle.

**Must be fixed, line 420 and [the regional test, lines 65–97](test_premium_lifespan.py#L65).** A common independent sign by month preserves same-month outer products. Exact randomization requires invariance under those sign changes. Zero unconditional premia or even zero conditional means alone do not ensure that invariance. Describe the benchmark as random signs conditional on observed magnitudes and cross-products. The frozen run has 62 exceedances and reports $63/1001$. I obtained the same result using a different matrix calculation. With fresh seed 14637, 1,490 of 20,000 exceeded the observation, giving $1491/20001=0.07455$ with Monte Carlo standard error about 0.0019. This checks simulation noise under the same null only.

The five-year upper-tail result is 0.001 and the permanent **lower** tail is 1.000. The latter cannot reject a rise. Label the test of an anomalous rise exploratory. The [self-test](../../data/gop/results/premium_lifespan_selftest.txt) uses 120 synthetic data sets per case and fewer inner simulations than the main run. Its 4% and 46% apply to failure of the first gate, and “half as large” means half the **squared** Sharpe. The simulated false “fades” rate with permanent premia reaches 13%. These results support the stated failed decision, with considerable uncertainty about the economic interpretation. The U.S. exercise at line 418 tried selected half-lives 5, 10 and 20 with 200 simulations per configuration. Avoid a uniform bound for all half-lives up to 20 years.

### Test 3

**Must be fixed, lines 422–431.** The changing-risk formula is a heuristic. Within a heteroskedastic Gaussian window the sample scatter generally is not Wishart with a single scale and is dependent on the sample mean. For independent observations, $\operatorname{Cov}(\hat\mu,r_j-\hat\mu)=(\Sigma_j-\overline\Sigma)/M$. Thus the usual inverse-Wishart multiplier and the noise penalty require argument. The [implementation, lines 38–62](changing_covariances.py#L38), uses centered realized outer products as proxies for current conditional covariance, estimates $\mu\mu^\top$ with an overlapping full-sample correction and floors the estimated $b$ at zero. Describe these operations explicitly. The latent covariance path is not observed.

There is also a counterexample to the stated order of the approximation. Take a single asset, constant monthly mean 1 and two equally long blocks with variances 1 and 4. Let the estimation window grow while each block grows much faster. Away from the boundary $w$ tends to 1 or $1/4$. Thus $a=b=0.625$ and $v=1$. The proposed annualized Sharpe tends to 2.739. The time-series variance includes the between-block variation of the conditional mean, $0.375^2$, so the actual limit is $\sqrt{12}\,0.625/\sqrt{0.625+0.375^2}=2.474$. The discrepancy survives as $M$ grows. Using a smaller fixed nonzero mean changes its size, not the limiting logic. Also $v$ can be below one when risk falls, and $a$ need not increase for arbitrary evaluation dates. Remove the general error order and monotonicities or prove them under additional restrictions.

**Must be fixed, omitted secondary check.** [The written plan, lines 60–63](prereg_changing_covariances.md#L60), promises a run without the smallest fifth. [The frozen code, lines 137–138](test_changing_covariances.py#L137), skips it unless every set retains all 25 columns. [Log entry 15](LOG.md) discloses the omission. That pre-existing guard is evidence against an outcome-dependent omission, but the written plan does not specify it. I removed columns 1–5 in the **original** files and then retained complete histories, leaving 19, 20 and 18 portfolios. Using the original secondary simulator with 1,000 draws gave the following retrospective sensitivity check.

| Gap without the smallest quintile | Observed | Simulated band | Two-sided $p$ |
|---|---:|---:|---:|
| Changing risk, level | −0.04 | [−0.23, +0.23] | 0.691 |
| Changing risk, length | −0.14 | [−0.21, +0.20] | 0.096 |
| Constant risk, level | +0.22 | [−0.12, +0.16] | 0.004 |

This subset would receive the plan's “supported” label. The primary failure stands. Report that the length miss is sensitive to the smallest stocks. A difference in significance does not establish a significant difference between subsets.

**Must be fixed, lines 462–468 and 482.** The sign-flip reference distribution is a fitted model of centered shocks with common monthly signs across the three sets. It preserves substantial cross-sectional dependence but can remove other dynamics. The [self-test](../../data/gop/results/changing_covariances_selftest.txt) uses one known panel and invented premia. The three new sets reuse U.S. stocks and calendar shocks. A pooled mean inside a broad band is compatible with material errors, including the short-term reversal miss of −0.34. Call it a smaller average discrepancy. An accuracy claim needs a prespecified acceptable error and an interval tight enough to establish it. The [era experiment](explore_changing_covariances_failure.py#L36) simulates new histories around fitted era means. Its −0.14 values are mean simulated discrepancies under that construction. They are not corrected observed residuals or an identification of why premia changed.

## 5. Wording and scope

The most important sentence outside Appendix C is in [main.tex, line 717](../../tex/gop/main.tex#L717). **Must be fixed.** It asserts that public competition removes the predictable premium in every equilibrium. C.6 leaves the public market price of risk unrestricted. [Appendix B, line 336](../../tex/gop/appendix_identification.tex#L336) also needs the limiting qualifier. A defensible summary would be

> In our linear price-pressure model, continuous updating and unlimited learning capital can eliminate public return predictability while leaving the advantage of knowing the latent drift unchanged. More generally, that advantage is invariant across markets with the same public observations and full spanning of their innovations. The empirical exercises test separate predictions about rolling portfolios.

Additional edits, beyond the corrections above, would prevent several misleading readings.

| Place | Severity | Revision and reason |
|---|---|---|
| 19, 37, 77 | Must be fixed | Say which references and costs survived. [B.2, lines 369–381](../../tex/gop/appendix_identification.tex#L369) reports a frictionless industry peak of 23.9 in June 2016, crossing in June 2014, and an aggressive post-1994 factor peak of 49.5 with costs. The baseline industry peak drops to 6.0 with costs. “Hard to beat” is stronger than failure to cross a twentyfold threshold. |
| 27, 30, 173 | Must be fixed | In the uncrowded example use “unattainable using past prices” for 99.5%. With known $N,\kappa$ and no pressure, the size of the gap is inferable from $g$. Identifying its size differs from trading on the current state. |
| 27, 264, 282, 356, 479 | Must be fixed | A new public disclosure can reduce $h$ without informed trading. A lone price taker can improve their own information without improving the public's. Finite noisy informed trading need not eliminate the gap. Separate these channels and keep the AI discussion conditional. |
| 193–217 | Minor | Keep the caption's expected-log-evidence convention throughout. The 300 years and 18 months are times for the mean log ratio to reach $\log20$, with no specified probability of refutation. Knowing $\theta$ also changes the comparator's information set. |
| 255 | Minor | Free entry at $g=c$ needs an interior solution with positive learning cost below $g_0$ and adjustable capital. At fixed $g_0$, the inequality for $h$ provides no estimate from real data. |
| 299, 369–372 | Must be fixed | The news multiplier is specific to the C.7 price ansatz, cash-flow observation, known baseline and limit. Prediction 2 describes a small investor's gross return holding signal quality fixed. Strategic informed demand in C.8 changes the comparison. |
| 361–365 | Must be fixed | The numbers in [Da, Nagel and Xiu, §4.2.2](https://business.purdue.edu/events/wabash-river-finance-conference/the-statistical-limit-of-arbitrage.pdf) check out, including the truncated average 4.81, average breadth 2,833 for CSR and OPT, and range 0.62–0.82. Plugging those averages into a nonlinear formula yields about 0.95. This is a scale comparison across different strategies. Delete the assertion that price pressure implies a larger true gap. C.5 holds the absolute **growth** gap fixed. For fixed $h$, both the ratio $(g+h)/g$ and the Sharpe difference $\sqrt{2(g+h)}-\sqrt{2g}$ increase as $g$ falls. |
| 369 | Must be fixed | A stationary filter's weak-signal equivalent sample length need not optimize a rolling mean. In one weak OU source with known volatility, the squared instantaneous reward-to-risk ratio of a position proportional to the last $T$ years' mean is proportional at leading order to $(1-e^{-x})^2/x$, $x=\kappa T$. Indeed its signal covariance is $v(1-e^{-x})/x$ and its noise variance is $1/T$. The peak solves $e^x=1+2x$, giving $x\simeq1.256$, well above 0.5. |
| 371 | Must be fixed | Hold **uncrowded** $g_0$ or price pressure fixed for the proposed comparison at equal public growth. For $k=1$ the tuple $(N,\kappa,g_0,\phi\omega)=(1,0.1,0.04,1)$ yields public growth 1% and incremental value 1.217%. The broader, faster $(2,0.2,0.01,0)$ also yields 1% but only 0.625% extra. Equal observed profitability alone does not rank information values. |
| 410–418 | Must be fixed | A one-year skip weakens a short-lag explanation. It cannot rule out every stale-price or measurement effect. The full-sample covariance replacement uses hindsight and changes both timing and estimation precision. Describe associations and mark explanations as exploratory. |
| 418, [premium_lifespan.py, lines 155–185](premium_lifespan.py#L155) | Minor | The split comparison uses ten-year covariance windows for realized payoffs but varying-window penalties for the old formula. Lag products can also reach across the split. Report the two-way exercise as descriptive and match covariance windows before interpreting relative forecasting accuracy. |
| 464–468, 482 | Must be fixed | Narrow the open question to this continuous-time log market and specify a target prediction. Joint purchase and revelation have existing models, including [Verrecchia (1982)](https://people.duke.edu/~qc2/BA532/1982%20EMA%20Verrecchia.pdf). Preserve the explicit statement that predictions 2–4 and the main invariance claim remain untested. |

## 6. Audit trail and limits

* I read the [TeX source](../../tex/gop/appendix_unbeatable.tex), checked the first version and subsequent history from `30fdf50` to `6ebf3be`, the relevant Appendix B changes and dependencies, [research log](LOG.md), plans, scripts and [saved results](../../data/gop/results/). I used the source for line references. I did not compare the typeset PDF page by page or referee Appendix B's pre-existing proofs.
* I recomputed the density, first-passage, spherical-mixture, filtering, clearing and signal-choice calculations. I tested different initializations, incomplete spanning, full-rank recovery, discrete updating, time-varying subscriptions and changing volatility. I checked the example against the positive Riccati root and a numerical slope. I did not establish general equilibrium existence or uniqueness outside the displayed construction.
* With Python 3.11.4 and NumPy 2.4.0, I compared fresh runs against the repository copies. All three primary test scripts, including their coded secondary checks, matched byte for byte. So did `check_gop_unbeatable.py`, `check_ceiling.py`, `check_discrete_updating.py` and `explore_industry_shrinkage.py`. The Appendix B checking functions also matched `appendix_b.txt` and `figure_b2.csv` using a temporary output path. I did not rerun every exploratory script, power study or self-test.
* I verified all three frozen SHA-256 manifests and the eight ZIP hashes present in [the first data table](../../data/gop/README.md), including byte equality of the extracted CSVs. The other six CSVs were present without the corresponding ZIPs in the raw directories. I could rerun those tests but could not compare those archive hashes. I did not independently verify historical vendor vintages, first access, external publication times or the lost first industry implementation.
* Run `python3 -B code/gop/review_appendix_c.py` for the separate numerical checks using the local files. It rebuilds monthly windows from scratch, compares entire excess-return paths, checks column selection, recomputes the regional sign statistic and evaluates the discrete likelihood ratios. The omitted secondary sensitivity reuses the original Test 3 simulator. No frozen files or paper text were changed.
* I searched primary sources for close results and checked the cited passages as detailed in the [source note](REVIEW_SOURCES.md). This is a targeted comparison. It cannot establish priority or certify every attribution in the paper.
