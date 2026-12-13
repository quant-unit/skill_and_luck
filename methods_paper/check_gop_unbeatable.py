"""Verify every closed form and number in Appendix C, "Unbeatable Is Not Optimal".

Run with Python 3 and NumPy only; no data are downloaded.

  1. Evidence is growth: converse (binary relative entropy) and the closed-form
     power of the best anytime-valid test, against simulation.
  2. A floor but no ceiling: the level an honest upper bound must reach.
  3. Hidden-growth law h^2 = N kappa g / (1 + k), and the numbers of Table C.1.
  4. Crowding: learnable growth shrinks, hidden growth does not, the price
     history becomes white noise, and outside information keeps its value.
  5. Attainability formula of Appendix B against published Sharpe ratios of
     Da, Nagel and Xiu (2024).
"""
import math

import numpy as np

LN2 = math.log(2.0)


def Phi(x):
    return 0.5 * math.erfc(-x / math.sqrt(2.0))


def kl(p, q):
    return p * math.log(p / q) + (1 - p) * math.log((1 - p) / (1 - q))


def power(shortfall, alpha=0.05):
    """P(sup_{t<=T} V*/V^pi >= 1/alpha) when ln(V*/V^pi) is a Brownian motion
    with drift whose expected value at T is the growth shortfall."""
    d = math.sqrt(2.0 * shortfall)
    a = math.log(1.0 / alpha)
    return Phi(d / 2 - a / d) + Phi(-d / 2 - a / d) / alpha


def bisect(f, lo, hi):
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        lo, hi = (mid, hi) if f(mid) < 0 else (lo, mid)
    return 0.5 * (lo + hi)


def steady(N, kappa, S2, k=0.0):
    """Attainable growth g and hidden growth h in the steady state."""
    v = S2 / N
    q = 1.0 + k
    P = (-kappa + math.sqrt(kappa**2 + 2 * kappa * q * v)) / q
    return 0.5 * N * (v - P), 0.5 * N * P


def part1():
    print("1. EVIDENCE IS GROWTH")
    need = kl(0.8, 0.05)
    print(f"   shortfall needed by any 5% test with 80% power: {need:.3f} nats "
          f"(wealth factor {math.exp(need):.2f})")
    for pw in (0.5, 0.8, 0.95):
        print(f"   anytime-valid test, true GOP known: {pw:.0%} power needs "
              f"{bisect(lambda s: power(s) - pw, 0.01, 60):.2f} nats")
    sig, fstar = 0.16, 2.5
    r = math.sqrt(2 * need / 100) / sig
    print(f"   century blind spot around f*=2.5 at vol 16%: [{fstar-r:.2f}, {fstar+r:.2f}]")
    rng = np.random.default_rng(3)
    fs = np.array([0, .5, 1, 1.5, 2, 2.5])
    n, m, mu = 100_000, 12, fstar * sig**2
    Y = np.zeros(n)
    hm, hg = np.zeros(n, bool), np.zeros(n, bool)
    marks = set(range(10, 201, 10)) | {36, 155}  # also the coordinates of Fig. C.1(a)
    thr = math.log(20)
    for j in range(1, 200 * m + 1):
        Y += mu / m + sig / math.sqrt(m) * rng.standard_normal(n)
        t = j / m
        e = np.zeros(n)
        for f in fs:
            e += np.exp((f - 1) * Y - 0.5 * (f * f - 1) * sig**2 * t) / 6
        hm |= e >= 20
        hg |= (fstar - 1) * Y - 0.5 * (fstar**2 - 1) * sig**2 * t >= thr
        if j % m == 0 and j // m in marks:
            T = j // m
            s = 0.5 * sig**2 * (fstar - 1)**2 * T
            print(f"   T={T:3d}: shortfall of 1x {s:5.2f} nats | power, GOP known: "
                  f"formula {power(s):.3f}, monthly simulation {hg.mean():.3f} | mixture {hm.mean():.3f}")


def part2():
    print("\n2. A FLOOR BUT NO CEILING")
    rho = 0.5
    miss = 0.5 * math.sqrt(math.exp(rho**2 / 2) - 1)
    print(f"   rho=0.5: an honest 95% upper bound exceeds the truth by 0.25*sqrt(N-1) nats "
          f"with probability >= {1-0.05-miss:.3f}; attainable part <= {rho**2/2:.3f} nats")
    for N in (50, 500, 3000, 1_000_000):
        print(f"   N={N:>9,}: {0.25*math.sqrt(N-1):7.1f} nats")


def part3():
    print("\n3. HIDDEN-GROWTH LAW")
    for N, kap, S2, k in [(1, .3, .2, 0), (50, .1, 1, 0), (3000, .14, 4, 3), (10, 2, 9, 20)]:
        g, h = steady(N, kap, S2, k)
        assert abs(h * h - N * kap * g / (1 + k)) < 1e-9 * max(1, h * h)
        assert abs(g + h - S2 / 2) < 1e-12
    print("   identity h^2 = N kappa g/(1+k) and g + h = S^2/2: OK")
    print("      N  half-life   g0    h      S    share  learner  oracle  k(half)")
    for N, hl, g in [(1, 5, .01), (50, 5, .01), (500, 5, .01), (3000, 5, .01),
                     (3000, 5, .03), (3000, 2, .01), (3000, 20, .01)]:
        kap = LN2 / hl
        h = math.sqrt(N * kap * g)
        S2 = 2 * (g + h)
        k = 4 * N * kap / S2 - 1
        print(f"   {N:5d} {hl:6d}    {g:.2f}  {h:.3f}  {math.sqrt(S2):.2f}  {g/(g+h):6.2%}  "
              f"{math.log(20)/g:6.0f}  {math.log(20)/(g+h):6.1f}  {k:6.0f}")
    kap = LN2 / 5
    h = math.sqrt(3000 * kap * .01)
    S = math.sqrt(2 * (h + .01))
    print(f"   per-source Sharpe s.d. {S/math.sqrt(3000):.4f}; alpha s.d. at 30% vol {S/math.sqrt(3000)*.3:.2%}/yr")
    print(f"   Sharpe form: feasible {math.sqrt(.02):.3f}, "
          f"S from F^2+F*sqrt(2 N kappa) = {math.sqrt(.02+math.sqrt(.02)*math.sqrt(2*3000*kap)):.2f}")
    for target in (.01, .05, .10):
        S2 = S * S
        k = bisect(lambda q: steady(3000, kap, S2)[1] - steady(3000, kap, S2, q)[1] - target, 0, 1e5)
        print(f"   outside information needed to earn {target:.0%}/yr in the crowded market: k = {k:.2f}")


def part4():
    print("\n4. CROWDING (simulation)")
    rng = np.random.default_rng(5)
    N, kap, S2, k = 400, LN2 / 5, 2.0, 25.0
    v = S2 / N
    g0, h0 = steady(N, kap, S2)
    gk, hk = steady(N, kap, S2, k)
    P, Pk = 2 * h0 / N, 2 * hk / N
    dt, years, burn, R = 1 / 100, 260, 60, 40
    sd, rk = math.sqrt(dt), math.sqrt(k)
    for phi_omega in (0.0, 1.0, math.inf):
        a = 1.0 if math.isinf(phi_omega) else phi_omega / (1 + phi_omega)
        th = math.sqrt(v) * rng.standard_normal((R, N))
        mm, mk = np.zeros((R, N)), np.zeros((R, N))
        gl = gi = go = 0.0
        cnt = 0
        ann, acc = [], np.zeros((R, N))
        for j in range(int(years / dt)):
            lam = th - a * mm
            dY = lam * dt + sd * rng.standard_normal((R, N))
            dU = rk * th * dt + sd * rng.standard_normal((R, N))
            if j * dt >= burn:
                b = (1 - a) * mm
                bi = mk - a * mm
                gl += np.mean(np.sum(b * lam - .5 * b * b, 1))
                gi += np.mean(np.sum(bi * lam - .5 * bi * bi, 1))
                go += np.mean(np.sum(.5 * lam * lam, 1))
                cnt += 1
                acc += dY
                if (j + 1) % int(1 / dt) == 0:
                    ann.append(acc)
                    acc = np.zeros((R, N))
            dX = dY + a * mm * dt
            mk = mk - kap * mk * dt + Pk * (dX - mk * dt) + rk * Pk * (dU - rk * mk * dt)
            mm = mm - kap * mm * dt + P * (dX - mm * dt)
            th = th - kap * th * dt + math.sqrt(2 * kap * v * dt) * rng.standard_normal((R, N))
        A = np.array(ann)
        ac = np.mean(A[1:] * A[:-1])
        print(f"   phi*omega={phi_omega:4}: price learner {gl/cnt:.4f} (theory {(1-a)**2*g0:.4f}) | "
              f"oracle minus learner {(go-gl)/cnt:.4f} (theory {h0:.4f}) | "
              f"informed k=25 {gi/cnt:.4f} (theory {(1-a)**2*g0+h0-hk:.4f}) | "
              f"annual autocovariance {ac:+.5f} (s.e. {1/math.sqrt(A[1:].size):.5f})")


def part5():
    print("\n5. PUBLISHED SHARPE RATIOS (Da, Nagel, Xiu 2024, individual stocks)")
    S, N = 4.81, 2833
    for T in (3, 5, 7):
        x = S * S * T / N
        print(f"   T={T}: x={x:.4f}, share {x/(1+x):.2%}, predicted feasible Sharpe {S*math.sqrt(x/(1+x)):.2f}")
    for F in (.62, .70, .82):
        kap = ((S * S - F * F) / F)**2 / (2 * N)
        print(f"   feasible {F:.2f}: growth {F*F/2:.2f} vs {S*S/2:.1f} nats/yr; implied half-life {LN2/kap:.1f} years")


if __name__ == "__main__":
    part1(); part2(); part3(); part4(); part5()
