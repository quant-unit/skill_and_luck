# Prior work on “Unbeatable Is Not Optimal”

Targeted source check for Appendix C at revision 6ebf3be, 14 December 2026.
The links below point to the versions used for theorem numbers. The algebra translating those results into the notation of Appendix C is mine. The search covered partial-information portfolio choice, filtering with feedback, information acquisition and noisy rational expectations. I checked the cited results and nearby assumptions, without independently proving the source papers or conducting a systematic priority search.

## C.4 is a corollary of published growth rates

**Must be fixed in the novelty paragraph, line 32.** Bel Hadj Ayed, Loeper, El Aoud and Abergel, [*Performance Analysis of the Optimal Strategy under Partial Information*](https://arxiv.org/pdf/1510.03596) ([published in 2017](https://doi.org/10.1142/S0219024917500169)), derive the two relevant expected log growth rates. Use equations (5), (14), Theorem 2.2 equation (11) and Theorem 3.2 equation (18) of the preprint. Their log-return Sharpe ratios use a different convention, as their Remark 2.1 explains.

Write $v=S^2/N$ for their signal-to-noise ratio and $\kappa$ for their $\lambda$. With $\beta=\sqrt{1+2v/\kappa}$ the one-source full and price-only rates are

$$
f_1=v/2=\kappa(\beta^2-1)/4,\qquad
g_1=\kappa(\beta-1)^2/4.
$$

Thus $f_1-g_1=\kappa(\beta-1)/2=\sqrt{\kappa g_1}$. Summing identical independent copies gives $h^2=N\kappa g$. The earlier paper takes a long-horizon limit. Stationary initialization gives the same rates immediately. I did not find the displayed $N$-source rearrangement there. The economically useful contribution is expressing the answer in terms of **attainable** growth, breadth and persistence.

The extension to outside signals follows from Sass, Westphal and Wunderlich, [*Diffusion Approximations for Expert Opinions in a Financial Market with Gaussian Drift*](https://arxiv.org/pdf/1807.00568), Lemma 2.2, equation (2.2), and Proposition 5.1. Set return noise covariance to $I$, independent signal noise covariance to $I/k$ for $k>0$, drift mean to zero, mean reversion to $\kappa I$ and drift innovation covariance to $2\kappa vI$. Their multivariate filter and log value then give

$$
0=2\kappa(v-P_k)-(1+k)P_k^2,\qquad
g_k=N(v-P_k)/2,\qquad h_k=NP_k/2.
$$

Here $g_k$ uses both signals. With returns alone set $k=0$ by continuity. The scalar price-only stationary variance is also explicit in Gabih et al., [Proposition 4.6, equation (4.8)](https://arxiv.org/pdf/1402.6313).

## C.5–C.6 combine established results under restrictions

**Must be fixed at lines 32 and 268–282.** Three distinct arguments have precedents.

1. **Feedback can preserve the observations.** Georgiou and Lindquist, [*The Separation Principle in Stochastic Control, Redux*](https://arxiv.org/pdf/1103.3005), §IV, Lemma 8 and Remark 9, give equality of controlled and uncontrolled observation filtrations under deterministic well-posedness and a causal right-inverse condition. C.5 has an explicit linear recovery argument. The lemma explains why one needs both directions of recovery. Dependence of orders on a record alone does not establish those directions for every equilibrium.
2. **Prices need not reveal extra information about an unobserved state when no trader knows it.** Grossman and Stiglitz, [*On the Impossibility of Informationally Efficient Markets*](https://www.pims.math.ca/files/Grossman_Stiglitz1980.pdf), footnote 3, state the no-informed case explicitly. Wang, [*A Model of Intertemporal Asset Prices under Asymmetric Information*](https://web.mit.edu/wangj/www/pap/Wang93.pdf), §5.1, equation (5.2), gives a dynamic example. The all-uninformed price includes the filtered dividend state and reveals supply, while the actual dividend state drops out.
3. **Value given the filtrations.** Ankirchner, Dereich and Imkeller, [*The Shannon Information of Filtrations and the Additional Logarithmic Utility of Insiders*](https://arxiv.org/pdf/math/0503013), Remark 5.10 and Theorem 5.11, give the filtration result under the predictable representation setup. Theorem 5.13 concerns information supplied initially and conditions on the initial public information. In the independent-noise case the whole latent path can be supplied initially without changing the full-information drift, since the noise stays Brownian. In general one must distinguish that experiment from observing the state progressively.

I found no theorem in these papers that states the whole C.5 comparison across capital levels. The constructive demonstration that competition can remove public expected log growth while retaining a specified gap is worth keeping. For C.6 explicitly hold fixed the joint law of the latent state and the public record, require public prices and full spanning of innovations, and distinguish observing the record from recovering it through returns alone.

## C.8 specializes Wang’s signal extraction

**Minor citation improvement at lines 301–310.** [Wang (1993)](https://web.mit.edu/wangj/www/pap/Wang93.pdf), §4 just before Lemma 4.1, Lemma 4.1 equation (4.2), and Theorem 4.1 give the observed linear combination and filter. Appendix A equation (A.8) gives the stationary error variance. Normalize the dividend observation loading and noise to one, set $a_\Pi=a_\Theta=\kappa$, $p_\Pi=q$, $|p_\Theta|=1$, $\sigma_\Pi^2=2\kappa v$ and $\sigma_\Theta^2=2\kappa s_u^2$. Then $\sigma_\Lambda^2=2\kappa(q^2v+s_u^2)$ and (A.8) reduces to

$$
\omega_{11}=-\kappa+\sqrt{\kappa^2+2\kappa v/(1+q^2v/s_u^2)}.
$$

This is the positive root in C.8. The comparison concerns the filter given the price loadings. It does not derive the loadings as equilibrium demands in Appendix C.

## C.9 has close precedents for both the economics and the marginal calculation

**Must be fixed at lines 32 and 315–328.** The claim that Grossman and Stiglitz would require information to cost at least the value of knowing the entire state misstates their comparison. Their [Theorems 2–3 and equation (14)](https://www.pims.math.ca/files/Grossman_Stiglitz1980.pdf) compare utilities with and without the offered signal and include the equilibrium with zero informed traders. If perfect knowledge were available for a single fee in C.9, its value would indeed be $h$. A menu of noisy signals has different incentives.

* **Endogenous precision in equilibrium.** Verrecchia, [*Information Acquisition in a Noisy Rational Expectations Economy*](https://people.duke.edu/~qc2/BA532/1982%20EMA%20Verrecchia.pdf) (1982), Lemma 2, equation (8) and the existence theorem immediately following, allow convex costs including linear costs. At zero aggregate purchases, (8) makes zero precision optimal for every trader if $c'(0)\geq\bar r/(2h_0)$, where $\bar r$ is maximum risk tolerance and $h_0$ is prior precision. This is the same marginal test in a static exponential-utility economy. It also supplies prior work for the joint purchase-and-revelation question at the end of Appendix C.
* **Stationary precision choice.** Takeuchi, [*Optimization of Linear Observations for the Stationary Kalman-Bucy Filter*](https://www.jstage.jst.go.jp/article/iscie/28/12/28_467/_pdf) (2015), equations (8)–(9) and Theorem 4, equations (32), (36)–(38), optimizes weighted error variance plus quadratic observation gain cost. In the scalar case use total precision $u=1+k$, estimation error $Q=P_k$, weight $M=N/2$ and price per unit of precision $\gamma$. The objective becomes $NP_k/2+\gamma u$, up to a constant. His interior condition gives $F=-\kappa-uP_k$, $X=N/[4(\kappa+uP_k)]$ and $\gamma=P_k^2 X$. At the free precision floor $u=1$ the marginal value is exactly

$$
\frac{NP_0^2}{4(\kappa+P_0)}
=\frac{g_0}{\sqrt{1+2v/\kappa}}.
$$

Takeuchi supplies the interior equation. Appendix C adds the free floor, the inequality at the corner and the interpretation as a unilateral deviation by a price taker.

* **A threshold with continuous updating.** Knochenhauer, Merkel and Zhang, [*Continuous-Time Dynamic Decision Making with Costly Information*](https://arxiv.org/pdf/2408.09693), Lemma 6.1 and Propositions 6.4–6.5, solve a discounted control problem. Their equation (38) gives the marginal value of reducing uncertainty in the inactive region at equilibrium. With baseline precision one, discount $\delta$, variance weight $N/2$ and stationary variance $P_0$, the corresponding marginal benefit of precision is $NP_0^2/[4(\kappa+P_0)+2\delta]$. Its zero-discount limit is C.9's number. Assumption 1 requires strictly convex costs and their equilibrium is a steady state of an individual control problem. The limiting comparison is my calculation.

I did not find the exact OU log-growth cutoff stated as a market equilibrium theorem. Describe it as a specialization and an interpretation. A claim of priority for the marginal test itself is untenable.

## Other comparisons requested in the brief

* Radner and Stiglitz, [*A Nonconcavity in the Value of Information*](https://pages.stern.nyu.edu/~rradner/publishedpapers/50Nonconcavity.pdf), §2 theorem and corollary (11), and especially §3 equations (20)–(26) and (20′)–(25′), make the units of signal quality consequential. In their Gaussian example the derivative of gross value at zero is zero in correlation units and positive in squared correlation units. C.9 prices precision $k$. With signal loading $a=\sqrt{k}$ the gross derivative with respect to $a$ at zero also vanishes. The two results are compatible.
* Cabrales, Gossner and Serrano, [*Entropy and the Value of Information for Investors*](https://www.eco.uc3m.es/~acabrales/research/informativeness.pdf), Theorem 1, characterize investment dominance at a given prior by expected entropy reduction. This ranks experiments under their investment assumptions. C.9 computes a particular flow payoff in a continuous-time experiment.
* Admati and Pfleiderer, [*A Monopolistic Market for Information*](https://www.gsb.stanford.edu/faculty-research/working-papers/monopolistic-market-information), ask why a seller might add noise and personalize signals to limit leakage into prices. C.9 takes the menu as given. I checked the authors' working-paper abstract only and draw no theorem-level conclusion about the 1986 article.
* Colaneri, Herzel and Nicolosi, [*The Value of Knowing the Market Price of Risk*](https://arxiv.org/pdf/1909.07837), §5, consider initial and continuing state information and willingness to pay in initial wealth. This provides a natural comparison for the difference between a one-time fee and C.9's recurring growth charge.
* Martin and Nagel, [*Market Efficiency in the Age of Big Data*](https://personal.lse.ac.uk/martiniw/HighDimRE_21.pdf), Propositions 4 and 6, distinguish an in-sample test with rejection probability tending to one from zero unconditional expected out-of-sample portfolio returns. Their asymptotic experiment also involves a growing number of characteristics and assets. Update frequency alone does not describe the difference.
