"""A check on the meaning of completeness in Law 4. Standard library only.

This is a counterexample for *terminal attainability*, not for completeness
defined by martingale representation or replication of the dynamic minimal
hedge. The distinction matters in a market with strict local martingales.

Construction. Take a bank paying zero and one total-return stock with
volatility .32, m=1, p=1-s/.32, a=1+(1/w-1)s/.32, b=.32^2 a. A unit of
stock is split across the two pools and the transfers are internal. Use a
Brownian filtration augmented as follows. At zero draw the regime s from
{.04,.32} with equal probabilities, then w from its stationary law pi_s.
Also at zero draw and announce an independent time H uniform on [1,2].
At H reveal a fresh regime j with probabilities pi_j(w_H)/sum_i pi_i(w_H).
Only this binary outcome is added to the filtration. Use the old regime at
H and the new one thereafter. Prices and wealth are continuous. Each pi_s
is positive on (0,1). A conditional redraw preserves the joint law of (w,s),
so the one-time distributions in 5.2(c) are stationary at every date.

Proof. In GOP units the bank has nonvanishing Brownian coefficient, and
martingale representation holds on each side of H. For any bounded nonnegative
payoff at T=3, let C_j be its conditional expectation in GOP units just after
the announcement in branch j. Self-financing wealth is continuous and in GOP
units a nonnegative local martingale, so it must have at least max_j C_j at H.
Replicate that maximum before H, then replicate the selected C_j after H.
The maximum is integrable since each C_j <= payoff bound / GOP_H. Put any
surplus into a nonnegative wealth that ends at zero. For instance in GOP
units use a Brownian stochastic exponential with integrand 1/(T-t) after H,
extended by zero at T. Its quadratic variation is finite a.s. for the wealth
integral (in Brownian time it is proportional to the integral of exp(2B_u-u)).
Equivalently, hold the market less its cheaper post-H hedge, scaled by the
surplus. The same argument works for each deterministic maturity (P(H=T)=0).

For the market payoff, C_j=(V^m_H/V^a_H) Pi_j(w_H,T-H). The paper prices the
conditional average instead of the maximum. These differ strictly on a set
of positive probability, as the following analytic bounds certify.

Under the density given by the market relative to the GOP, stopped at w=eps,
Girsanov gives dY=-nu Y dt + s(1-Y)dB until eps. On {min w>eps} this density
is the unstopped one. Sending eps to zero gives Pi_s(w,t)=P_w(tau_0>t)
for this killed diffusion. Before killing, Y<=1 (the SDE for 1-Y is linear
with positive immigration), so e^(nu t)Y has volatility at most s e^(nu t).
The Brownian reflection principle bounds the loss probability from above.
In the high regime use the recovery inequality of 5.3(c) over the last year
and Pi=w exp(-nu t) E[1/w_t]. These are bounds, not point estimates.
"""
from math import erf, expm1, pi, sqrt


def main():
    nu, low, high = 0.02, 0.04, 0.32
    left, right = 0.09, 0.10
    min_remaining, max_remaining = 1, 2
    max_clock = low**2 * expm1(2*nu*max_remaining) / (2*nu)
    lower = erf(left/sqrt(2*max_clock))
    upper = right*(2 + sqrt(8/pi)/(high*sqrt(min_remaining)))
    assert 0 < upper < lower < 1
    print("All w in [.09,.10], remaining time in [1,2] years")
    print(f"Pi_low >= {lower:.6f}, Pi_high <= {upper:.6f}")
    print(f"Branch cost difference >= {lower-upper:.6f} per unit of market.")
    print("Both conditional probabilities are strictly positive. "
          "The maximum exceeds the probability-weighted cost.")


if __name__ == "__main__":
    main()
