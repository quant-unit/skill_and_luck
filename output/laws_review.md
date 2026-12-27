I would not stake my name on five new laws. I would defend the stationary variance identity and the fixed-bet tail theorem. The paper’s own competition example has finite expected peaks on **every finite horizon**, and its proposed variance test can reject its own model.

I derived the share dynamics and mixed-pool bound before reading Appendix B, scripts and log at `b1497c8`. My targeted search found no earlier explicit statement of the general flow moment, weighted discount formula or betting threshold. Both [numerical checks](laws_review/reproduce.py) and the [replication example](laws_review/replication.py) use standard Python 3.

### 1 · Flow and outperformance — true, accounting, useful as a lemma

Divide active and total wealth by their reinvested unit values. Only compounded flows remain, even across return jumps with predictable holdings and positive wealth. Stationarity makes the endpoint log-share difference tight. The result is a long-run log comparison, with no annual arithmetic alpha implied. [Sharpe (1991), pp. 7–9](https://web.stanford.edu/~wfsharpe/art/active/active.htm) defines passive holdings proportionally, a narrower case.

### 2 · Pricing — true, familiar pricing rule, worthwhile moment

By clearing, P1 just tests $b=ca$. Its two slopes are unidentified when $p=\phi m$, as in the tree. Neither clearing nor the simulation establishes equilibrium existence for general mandates. S7 fixes $m$ and sets $b=ca$ (lines 334–352). [Hugonnier, (21)–(25), Prop. 6](https://www.epfl.ch/schools/cdm/wp-content/uploads/2018/08/Bubbles-Final.pdf#page=21) gives the tree Sharpe ratio and bubbles with $\varepsilon=1-\phi$ and no transfers. [Khorrami (2022), Prop. 1, (20)](https://papers.paymonkhorrami.com/entry_theory.pdf#page=11) gives the stationary density with a reflecting floor. [Prop. A.2, proof, p. 4](https://papers.paymonkhorrami.com/entry_theory.pdf#page=46) writes the exact **unreflected** GOP share diffusion with $\pi(1-\alpha)=\nu,\ \sigma_Y=s$. His nonparticipants hold bonds. The substitution matches share dynamics only.

**The trimmed test P2 (pp. 38, 48) is false.** For every cutoff $0<k<1$ I obtain

$$
E[\Theta^2\mathbf{1}_{\{w>k\}}]=2E[\nu(1-k/w)_+].
$$

Indeed $dw/w=(\Theta^2-\nu)dt+\Theta\,dB$ after projecting the noise. Apply Itô to the bounded function equal to $\log(w/k)+k/w-1$ above $k$ and zero below. Its derivative joins continuously. Localize, then use monotone convergence on the positive term. Send $k$ to zero for the full moment, even without a gap floor. This restricts independently observed tracking variance and flows. It cannot identify the GOP. With arbitrary portfolios, the same full moment only requires $E[(1-w)\kappa]=0$ in Appendix B notation, assuming integrability.

**Computed by quadrature.** At $\nu=.02,\sigma=.16$, both full means are .04. Excluding $w\le.01$ gives .03925 for $\phi=0$ and .03191 for $\phi=.95$. In the latter case removing 0.43% of dates cuts the mean by 20%.

Even with continuous observations the full mean’s asymptotic standard error here is $0.4/\sqrt{T}$ for $T$ years. In $d\log w=(\Theta^2/2-\nu)dt+dM$, $[M]_T=\int_0^T\Theta^2dt$. Tight endpoints and $E([M]_T)=2\nu T$ give $[M]_T/T\to2\nu$ in probability. The martingale CLT gives variance $8\nu$ at scale $\sqrt T$. Appendix B’s $1/T$ concerns bias.

### 3 · Peaks — true with a uniform floor, largely known mathematics

Write $U=1/w$. I checked the stopped bound including starts above the barrier and the recovery supersolution ($g_{xx}\le0$, residual below 2 integrates to at most 2). Use suprema for irregular coefficients. [Takaoka (2003), Thm. 1 and Remark (ii), p. 2](https://hermes-ir.lib.hit-u.ac.jp/hermes/ir/re/14601/045cm009001.pdf#page=2) covers variable flows directly. Apply it to $U_{t\wedge T}-U_0$, whose negative part is dominated by integrable $U_0$. Adding back $U_0$ costs nothing in the tail limit. Stationarity leaves

$$
\lim_{K\to\infty}K\,P(\sup_{t\le T} U_t>K)=T E[\nu U].
$$

The flow interpretation and finite-level bound are useful. **The abstract fails** if the gap merely stays positive. Set $m=1,p=1-w,a=2-w,b=(.3)^2a,\sigma=.3,\nu=.02$. Then $Z=U-1$ satisfies $dZ=.02(1+Z)dt-.3Z\,dB$, with inverse-gamma invariant law of shape $5/9$, scale $4/9$. The gap is always positive, yet $\Theta<.3$, SDF volatility is below .6, and a risk-neutral measure exists by boundedness. Theorem 5.3 correctly requires a uniform floor. [Duarte et al., pp. 14–15](https://afajof.org/management/viewp.php?n=149380#page=15) deliberately close the gap near zero.

### 4 · Value — true with precise completeness, modest novelty

At constant flow, Law 1 gives $\Pi=w_0 e^{-\nu T} E_0 U_T$. The weighting cancels $w_0$. The ordinary stationary average exceeds $e^{-\nu T}$ by strict Jensen since $E\log(U_T/U_0)=0$. A stronger result is $-\log\Pi/T\to\nu$ from any fixed start, even without stationarity. Bound $E_0 U_T$ below by one and above by applying recovery over the last year.

Use the spanning and representation assumptions of [Fernholz–Karatzas, §6, (6.2)](https://arxiv.org/pdf/1010.4987#page=7). Mere terminal attainability is insufficient. In the two-regime script all bounded nonnegative terminal claims are attainable. Wealth must cover the larger of two costs immediately before a regime announcement, whereas the deflator averages them. The branch costs differ by at least .182 on a positive-probability set.

**The bubble needs no outflow.** If $R=V^m/V^a$ were a martingale, under its measure $X=w_0/R=e^A w$ would be a positive local martingale. Until $X$ reaches $b\in(w_0,1)$ its diffusion magnitude is $(e^A-X)s\ge(1-b)\underline s$ for any nonnegative flow including zero. Brownian time change then gives positive probability of hitting zero before $b$ by any deadline, contradicting positivity. Even from a fixed start the mean peak of $U$ is infinite since an integrable maximum would make $R$ a martingale. A risk-neutral measure with bounded market volatility would likewise give a market numeraire measure and the same contradiction.

### 5 · Criticality — both theorems true, strongest contribution, two distinct limits

Near zero the scale and speed densities go as $w^{-2/f}$ and $w^{2/f}$. Feller’s exit integral for $f>2$ has integrand of order $w$. For $f<2$, stopping a scale function flattened away from zero gives the claimed peak exponent. Even the omitted $f=2$ survives with finite speed mass and a $1/|\log x|$ peak tail. The exponents reflect Bessel dimension $1+2/f$ (see [Elworthy–Li–Yor, Props. 1–2, p. 121](https://www.numdam.org/article/SPS_1997__31__113_0.pdf#page=10)). The link to bet size is the contribution. The survival argument checks out. Relative dominance follows from [Karatzas–Kardaras, Prop. 3.21](https://stats.lse.ac.uk/kardaras/publications/numeraire.pdf#page=18) since relative quadratic variation diverges.

<details>
<summary>A many-asset extension of 5.5(b–c), conditional on stationarity</summary>

For fixed $0<f<2$, let $M=\sigma^\top m$, $D=\sigma^\top(a-m)$, $d=2/f-1$. Assume joint stationary marginals of $(U,M,D,\nu)$, bounded $M,\nu$ and $0<s_0\le s\le s_1$. Then $U$ has drift $\mu=U[\nu+(1-1/f)D\cdot(D+M)]$ and variance rate $v=U^2|D|^2$. No Markov assumption is needed.

Apply stationarity to functions with smooth compactly supported **derivative** in $(1,\infty)$. In distributions the measure $H(du)=E[v\mathbf{1}_{\{U\in du\}}]$ satisfies $H'=2E[\mu\mid U=u]H/E[v\mid U=u]$. The coefficient is locally bounded, so the measure has a positive density with log derivative $(1-d)/u+O(u^{-2})$. Hence $H(u)\sim C u^{1-d}$. Dividing by conditional variance gives $P(U>K)\asymp K^{-d-2}$, with an exact equivalent if conditional mean $s^2$ tends to a limit.

Flatten $h(u)=u^d$ near 1. Its drift is $O(1+U^{d+1})$ by cancellation, hence integrable. Its mean is $[h'H]_1^\infty/2=dC/2$. Stop at $K$ and use dominated convergence as in Appendix B’s proof of 5.5 to get $K^dP(\sup_{t\le T} U_t\ge K)\to TdC/2$.

</details>

**In a mixed pool the smallest bet determines the peak exponent.** Fix positive initial shares as in S6. Let $g=\min f_i\le1$, $z$ its share of total wealth, $\lambda=b/\sigma$ and $d=2/g-1$. Then

$$
\frac{dz}{z}=[(g\lambda-\sigma)(\lambda-\sigma)-\nu]dt+(g\lambda-\sigma)dB.
$$

The drift of $z^{-d}$ divided by $z^{-d}$ is $d[\nu+(g-1)\sigma\lambda+(d-1)\sigma^2/2]\le C$ by dropping the middle term. Stop the nonnegative supermartingale $e^{-Ct}z^{-d}$ when $w\le x$. Since $z\le w$, the hit probability is at most $e^{CT}(x/z_0)^d$.

The order is sharp. The share drift decreases with the aggregate fraction and diffusion is unchanged. Comparison puts $w$ below the pure $g$ process. For that process tilt up to exit from $(x,b)$ by the normalized harmonic function $h(y)=S(b)-S(y)\sim c y^{-d}$, with $S$ scale and $w_0<b<1$. Tilted scale and speed densities behave as $y^{d-1},y^{1-d}$. Zero is accessible (Feller integrand of order $y$), so the tilted probability of reaching $x$ first by $T$ stays positive as $x\downarrow0$. Undoing the tilt gives the matching lower order.

The mean peak over $[t,t+T]$ does tend to infinity as $t\to\infty$. With probability tending to one the aggregate fraction stays above $1-\epsilon$ throughout. Compare against that pure fraction started from 1, truncate the peak, then send $t\to\infty$, $\epsilon\downarrow0$ and the truncation to infinity. Localized continuous dependence gives the pure GOP limit, which immediately enters the interior.

**Most damaging.** S6 tracks average ownership. Its fractions $(.5,1,1.5)$ give cubic hit probabilities at every finite horizon, even after 500 years. The one-year expected peak of $1/w$ from its initial allocation is at most **15.70**. The pure GOP mean is infinite. A vanishingly small cautious investor still determines the extreme tail. I would lead with that result, replace P2 with the cutoff identity, and demote the accounting to lemmas.
