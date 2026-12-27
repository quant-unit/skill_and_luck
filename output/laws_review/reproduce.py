"""Run with python3 output/laws_review/reproduce.py (standard library).

Deterministic checks, no repository inputs or writes. The bounds use Itô's
formula and stopping, not simulated maxima. Parameter phi is a stock weight.
"""
from fractions import Fraction as Q
from math import exp, expm1, fsum, log1p, sqrt


def simpson(func, lo, hi, n):
    step = (hi - lo) / n
    interior = fsum((2 if j % 2 == 0 else 4) * func(lo + j * step)
                    for j in range(1, n))
    return step * (func(lo) + interior + func(hi)) / 3


def trimmed(sigma, phi, nu, cutoff, n):
    # From dw=[s^2(1-w)^2/w - nu*w]dt + s(1-w)dB, zero stationary
    # current gives density proportional to w^2(1-w)^(-2-k)exp(-k/(1-w)).
    # Change variable to t=-log(1-w). The second integral cancels w^2
    # algebraically and has a regular integrand even at t=0.
    s = sigma * (1 - phi)
    k = 2 * nu / s**2
    def weight(t):
        return exp(t + k * (t - expm1(t)))
    def density(t):
        return (-expm1(-t))**2 * weight(t)
    def square(t):
        return s**2 * exp(-2*t) * weight(t)
    def corrected(t):
        w = -expm1(-t)
        return 2 * nu * w * (w - cutoff) * weight(t)
    c = -log1p(-cutoff)
    # k >= 1.5625 here. At t=6 the log of weight is below -600
    # and decreasing with slope < -600.
    norm = simpson(density, 0, 6, n)
    retained = simpson(density, c, 6, n)
    unconditional = simpson(square, 0, 6, n) / norm
    conditional = simpson(square, c, 6, n) / retained
    rhs = simpson(corrected, c, 6, n) / retained
    assert abs(unconditional - 2*nu) < 1e-10
    assert abs(conditional - rhs) < 1e-10
    return 1-retained/norm, unconditional, conditional, rhs


def check_trimming():
    print("Stationary tree, nu=2%. The last two columns condition on w>cut.")
    print(" sigma   phi   cut   P(removed)  E[Theta^2]   trimmed     corrected")
    for cutoff in (0.01, 0.05):
        for sigma, phi in ((0.16, 0.0), (0.16, 0.6), (0.16, 0.9), (0.16, 0.95)):
            args = sigma, phi, 0.02, cutoff
            coarse, fine = (trimmed(*args, n) for n in (32768, 65536))
            assert max(abs(a-b) for a, b in zip(coarse, fine)) < 1e-10
            print(f"{sigma:6.2f} {phi:5.2f} {cutoff:5.2f}", *(f"{v:11.8f}" for v in fine))


def check_selection():
    # Active fractions (1/2,1,3/2), initially 1/10 of total wealth each.
    # For the cautious type z let L denote the instantaneous Sharpe ratio.
    # dz/z = [(g L-sigma)(L-sigma)-nu]dt + (g L-sigma)dB.
    # Compute the relative drift of z^(-p) as a polynomial in L.
    nu, sigma, z0 = Q(1, 50), Q(4, 25), Q(1, 10)
    g = Q(1, 2)
    p = 2/g - 1
    twice_ito = p*(p+1)
    a = -p*g + twice_ito*g**2/2
    b = p*(g+1)*sigma - twice_ito*g*sigma
    c = p*(nu-sigma**2) + twice_ito*sigma**2/2
    assert (p, a, b, c) == (3, 0, -3*sigma/2, 3*(nu+sigma**2))
    # Since L>0, exp(-ct) z^(-p) is a positive local supermartingale.
    # At w<=x we have z<=x. Integrate min(1,C/K^p) over K>0.
    print(f"\nMixed example. Drift of z^(-{p}) divided by itself = {c} + ({b}) L")
    for T in (1, 30, 500):
        C = exp(c*T) / float(z0**p)
        bound = p/(p-1) * C**(1/float(p))
        print(f"T={T:3}: P(min w<=x) <= {C:.7g} x^{p}, E[max 1/w] <= {bound:.7g}")


def check_gap():
    # m=1, a=2-w, p=1-w. For Z=(1-w)/w, drift is nu*(1+Z)
    # and diffusion is -sigma*Z. Its stationary density is inverse gamma:
    # Z=k/G for G standard gamma of shape 1-k, k=2nu/sigma^2.
    sigma, nu = Q(3, 10), Q(1, 50)
    k = 2*nu/sigma**2
    assert 0 < k < 1
    for w in (Q(1, 10**12), Q(1, 3), Q(999, 1000)):
        a, passive = 2-w, 1-w
        assert w*a+(1-w)*passive == 1
        s = sigma*(1-passive)
        Z = 1/w-1
        assert (1+Z)*Z*s == sigma*Z
        assert 0 < s and 0 < Z*s < sigma and sigma*a < 2*sigma
        # Verify zero probability current using the log-density derivative.
        slope = (k-2)/Z + k/Z**2
        assert nu*(1+Z) == sigma**2*(2*Z + Z**2*slope)/2
    print(f"\nPositive gap. Z inverse gamma(shape={1-k}, scale={k}); E[Z]=infinite.")
    print(f"Theta <= {float(sigma):g}, SDF volatility <= {float(2*sigma):g}.")
    print(f"At nu=.02 the full continuous-time squared-moment test has "
          f"asymptotic standard error {sqrt(8*nu):g}/sqrt(years).")


if __name__ == "__main__":
    check_trimming()
    check_selection()
    check_gap()
