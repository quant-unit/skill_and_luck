"""Check formulas and calibrations in Appendix C, "Unbeatable Is Not Optimal".

Run with Python 3 and NumPy only; no data are downloaded.

  1. Evidence is growth: converse (binary relative entropy) and the closed-form
     power of the oracle wealth-ratio crossing test, against simulation.
  2. Dimension penalty for a confidence bound on the expected premium.
  3. Hidden-growth law h^2 = N kappa g / (1 + k), and the numbers of Table C.1.
  4. Crowding: learnable growth shrinks, hidden growth does not, normalized
     returns become white noise in the limit, and outside information keeps its value.
  5. Attainability formula of Appendix B against published Sharpe ratios of
     Da, Nagel and Xiu (2024).
  6. Price and signal examples: price levels and volatility respond to learning, informed
     traders reveal what they know, and the demand for costly information.
     Growth rates are measured from simulated price levels, not from the formulas.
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
        print(f"   oracle wealth-ratio crossing test: {pw:.0%} power needs "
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
    print("\n2. WIDTH OF A CONFIDENCE BOUND")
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
        print(f"   feasible {F:.2f}: growth {F*F/2:.2f} vs {S*S/2:.1f} nats/yr; uncrowded illustration, implied half-life {LN2/kap:.1f} years")


def post_var(kappa, v, q=1.0):
    """Positive root P of 2 kappa (v - P) = q P^2."""
    return (-kappa + math.sqrt(kappa**2 + 2 * kappa * q * v)) / q


def absorbed(cap, P, r, kappa):
    """Share a of public news in the price; cap = omega (r+kappa) r^2 / (eta sigma_D^2)."""
    return bisect(lambda a: a / (1 - a) - cap / (1 + a * P / (r + kappa))**2, 0.0, 1 - 1e-15)


def informed_equilibrium(I, W, kappa, v, r, sd_u, eta=1.0, delta=None):
    """Linear equilibrium P = D/r + A xhat + C (x - xhat) - B u with sigma_D = 1.

    I and W are the risk capital of informed traders and of price-based investors,
    eta the demand slope of investors who value the asset at D/r, u the noise supply.
    """
    delta = kappa if delta is None else delta
    sx2, su2 = 2 * kappa * v, 2 * delta * sd_u**2
    A, B, C, S = 0.0, 0.1, 0.0, v
    for _ in range(200_000):
        ss2 = C * C * sx2 + B * B * su2
        c1 = C * (delta - kappa)
        a, b = 1 + c1 * c1 / ss2, 2 * kappa + 2 * c1 * C * sx2 / ss2
        c = -(sx2 - (C * sx2)**2 / ss2)
        Sn = (-b + math.sqrt(b * b - 4 * a * c)) / (2 * a)
        Ks, ss = (Sn * c1 + C * sx2) / ss2, math.sqrt(ss2)
        qD, qs = 1 / r + (A - C) * Sn, ss * (1 + (A - C) * Ks)
        q2 = qD * qD + qs * qs
        L, T = qD + qs * c1 / ss, I + W
        An = (T / r / q2) / (eta + T * (kappa + r) / q2)
        Bn = 1 / (eta + T * (delta + r) / q2)
        Cn = I * L * Bn / q2
        d = max(abs(An - A), abs(Bn - B) / B, abs(Cn - C), abs(Sn - S) / S)
        A, B, C, S = A + .2 * (An - A), B + .2 * (Bn - B), C + .2 * (Cn - C), S + .2 * (Sn - S)
        if d < 1e-13:
            break
    else:
        raise RuntimeError("no convergence")
    return dict(A=A, B=B, C=C, S=S, qD=qD, qs=qs, q2=q2, L=L, Ks=Ks,
                rho=C / B * math.sqrt(v) / sd_u, h=0.5 * S * L * L / q2)


def part6():
    print("\n6. PRICE AND SIGNAL EXAMPLES")
    r, kap = 0.03, LN2 / 5
    h = math.sqrt(3000 * kap * .01)
    v = 2 * (h + .01) / 3000
    P = post_var(kap, v)
    z = 1 + P / kap
    print(f"   r={r:.0%}, N=3000, half-life 5y, g0=1%: largest volatility multiple {1+P/(r+kap):.4f}")
    for cap in (0, 1, 3, 9, 99):
        a = absorbed(cap, P, r, kap) if cap else 0.0
        m = 1 + a * P / (r + kap)
        print(f"   capital {cap:3d}: news in price a={a:.3f}, volatility x{m:.4f}, "
              f"learner {.01*(1-a)**2/m**2:.5f}, hidden {h:.3f}")
    print("   informed traders, position size rho relative to noise:")
    for rho in (0, .1, .25, .5, 1, 2, 3):
        print(f"     rho={rho}: hidden {0.5*3000*post_var(kap, v/(1+rho*rho)):.3f} "
              f"({post_var(kap, v/(1+rho*rho))/P:.1%})")
    print("   costly information, small investor in the crowded market:")
    slope = .01 / z
    print(f"     marginal value at zero precision {slope:.5f}/yr; hidden growth {h:.2f}/yr")
    for frac in (.9, .5, .25, .1, .01):
        def excess(k):
            Pk = post_var(kap, v, 1 + k)
            return frac * slope - 3000 * Pk**2 / (4 * (kap + (1 + k) * Pk))
        k = bisect(excess, 0.0, 1e8)
        print(f"     price {frac:.2f} of that: buys k={k:9.1f}, still hidden from them "
              f"{post_var(kap, v, 1+k)/P:.1%}")

    print("   numerical equilibrium with informed traders (posterior variance relative to I=0):")
    for nm, vv in (("N=3000 source", v), ("strong source", .3)):
        P0 = post_var(kap, vv)
        for I in (0.0, .03, .1, .3):
            out = []
            for W in (.01, 1, 10, 100):
                e = informed_equilibrium(I / r**2, W / r**2, kap, vv, r, sd_u=.1)
                if I:
                    assert abs(e["S"] - post_var(kap, vv / (1 + e["rho"]**2))) < 1e-9
                out.append(f"rho={e['rho']:.2f} S={e['S']/P0:.3f} vol={math.sqrt(e['q2'])*r:.2f}")
            print(f"     {nm}, I={I:4}: W=0.01,1,10,100 -> " + " | ".join(out))

    print("   same, noise of different persistence (N=3000 source, I=0.1, W=0.01 -> 100):")
    for mlt in (.5, 3):
        ss = [informed_equilibrium(.1 / r**2, W / r**2, kap, v, r, sd_u=.15, delta=mlt * kap)["S"]
              for W in (.01, 100)]
        print(f"     delta={mlt} kappa: public posterior variance {ss[0]/P:.3f} -> {ss[1]/P:.3f}")

    rng = np.random.default_rng(11)
    R, dt, burn, years = 20_000, 1 / 100, 20, 60
    sd, vv = math.sqrt(dt), .3
    P0 = post_var(kap, vv)
    g0, h0 = P0**2 / (4 * kap), P0 / 2
    print(f"   simulation from price levels, strong source: g0={g0:.4f}, h={h0:.4f}")
    for cap in (1, 9, 1e6):
        a = absorbed(cap, P0, r, kap)
        mult = 1 + a * P0 / (r + kap)
        x = math.sqrt(vv) * rng.standard_normal(R)
        m = math.sqrt(vv - P0) * rng.standard_normal(R)
        x = m + math.sqrt(P0) * rng.standard_normal(R)
        D = np.zeros(R)
        price = D / r + a * m / (r * (r + kap))
        gl, gk, var, n = np.zeros(R), np.zeros(R), 0.0, 0
        for j in range(int(years / dt)):
            dD = x * dt + sd * rng.standard_normal(R)
            mn = m - kap * m * dt + P0 * (dD - m * dt)
            xn = x - kap * x * dt + math.sqrt(2 * kap * vv * dt) * rng.standard_normal(R)
            Dn = D + dD
            pn = Dn / r + a * mn / (r * (r + kap))
            ret = (pn - price + (D - r * price) * dt) * r / mult
            if j * dt >= burn:
                bl = (1 - a) * m / mult
                bk = bl + x - m
                gl += bl * ret - .5 * bl * bl * dt
                gk += bk * ret - .5 * bk * bk * dt
                var += np.mean(ret**2)
                n += 1
            x, m, D, price = xn, mn, Dn, pn
        yrs = n * dt
        se = np.std(gk - gl) / yrs / math.sqrt(R)
        print(f"     a={a:.3f}: volatility x{mult:.3f} (check {math.sqrt(var/n/dt):.3f}) | learner {gl.mean()/yrs:+.4f} "
              f"(theory {g0*(1-a)**2/mult**2:.4f}) | knower minus learner {(gk-gl).mean()/yrs:.4f} "
              f"(theory {h0:.4f}, s.e. {se:.4f})")

    e = informed_equilibrium(.05 / r**2, 1 / r**2, kap, vv, r, sd_u=1.0)
    A, B, C, S, Ks = e["A"], e["B"], e["C"], e["S"], e["Ks"]
    u = 1.0 * rng.standard_normal(R)
    x = math.sqrt(vv) * rng.standard_normal(R)
    m = np.zeros(R)
    s = C * x - B * u
    D = np.zeros(R)
    price = D / r + s + (A - C) * m
    err, gl, gk, n = 0.0, np.zeros(R), np.zeros(R), 0
    for j in range(int(years / dt)):
        dD = x * dt + sd * rng.standard_normal(R)
        xn = x - kap * x * dt + math.sqrt(2 * kap * vv * dt) * rng.standard_normal(R)
        un = u - kap * u * dt + math.sqrt(2 * kap * dt) * rng.standard_normal(R)
        sn = C * xn - B * un
        mn = m - kap * m * dt + S * (dD - m * dt) + Ks * (sn - s + kap * s * dt)
        Dn = D + dD
        pn = Dn / r + sn + (A - C) * mn
        ret = pn - price + (D - r * price) * dt
        if j * dt >= burn:
            uh = (C * m - s) / B
            mf = m * (1 / r - (kap + r) * A) + (kap + r) * B * uh
            mg = mf + e["L"] * (x - m)
            for acc, mu in ((gl, mf), (gk, mg)):
                acc += mu / e["q2"] * ret - .5 * mu * mu / e["q2"] * dt
            err += np.mean((x - m)**2)
            n += 1
        x, u, m, s, D, price = xn, un, mn, sn, Dn, pn
    yrs = n * dt
    print(f"   informed traders, rho={e['rho']:.2f}: posterior variance {err/n:.4f} "
          f"(theory {post_var(kap, vv/(1+e['rho']**2)):.4f}, without them {P0:.4f}) | "
          f"informed minus learner {(gk-gl).mean()/yrs:.4f} (theory {e['h']:.4f}, "
          f"s.e. {np.std(gk-gl)/yrs/math.sqrt(R):.4f})")


if __name__ == "__main__":
    part1(); part2(); part3(); part4(); part5(); part6()
