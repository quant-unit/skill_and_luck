"""Numbers for Appendix B (tex/sdf/app_fragility.tex): the inverse active share and attempts to break the theorem.

w = share of active capital, U = 1/w, Z = U - 1 = passive over active capital, nu = net relative
inflow to passive, kap = (a-p)'(b - c a) = drift by which passive loses against active.

N1  pathwise identity 1/w_t = (1/w_0) exp(A_t) V^m_t/V^a_t with jumps, two-sided flows, any portfolios
N2  worked steady states: constant coefficients (GOP), under-betting, entry of active capital
N3  clearing economy: density, mean c/k, leakage = nu E[1/w]
N4  scalar criterion: volatility v0 U^q of the market relative to the GOP; mean finite iff q > 0
N5  learning: law holds on average over the prior, not for a fixed true drift (no longer quoted in the paper)
N6  discrete trading: one-step law exact, steady state exists, mean infinite, where the mass sits
N7  capped log investor in discrete time: finite mean without a bubble
N8  peak law: K P(max_{s<=T} 1/w_s >= K) -> nu T E[1/w], and the floor P(min w <= x) >= (1-exp(-nu T)) x
N9  passive capital pays out more than active: finite mean with a growth-optimal active pool

Python 3.11 + NumPy. Run from the top folder: python3 code/sdf/check_app_fragility.py
"""
import math
import os
from concurrent.futures import ProcessPoolExecutor

import numpy as np

RES = os.path.join("data", "sdf", "results")


def quad(f, lo, hi, n=400001):
    """Trapezoid rule in log(x)."""
    g = np.linspace(math.log(lo), math.log(hi), n)
    x = np.exp(g)
    v = f(x) * x
    return float(((v[1:] + v[:-1]) / 2).sum() * (g[1] - g[0]))


def n1():
    rng = np.random.default_rng(1)
    worst = 0.0
    for _ in range(200):
        Wa, Wp, lvm, lva, A = 0.4, 0.6, 0.0, 0.0, 0.0
        for _ in range(400):
            dt = 0.02
            jump = (rng.random() < 0.02) * rng.uniform(-0.5, 0.8)
            Ra = 1 + 1.3 * jump + 0.05 * rng.normal()
            Rp = 1 + 0.6 * jump + 0.03 * rng.normal()
            w = Wa / (Wa + Wp)
            Ra, Rp = max(Ra, 0.05), max(Rp, 0.05)
            lvm += math.log(w * Ra + (1 - w) * Rp)
            lva += math.log(Ra)
            Wa, Wp = Wa * Ra, Wp * Rp
            # flows between returns: exact solution of dW^j = W^j f^j dt, and nu = (1-w)(f^p - f^a)
            fa, fp = rng.uniform(-0.3, 0.3, 2)
            tot = Wa + Wp
            Wa, Wp = Wa * math.exp(fa * dt), Wp * math.exp(fp * dt)
            A += math.log((Wa + Wp) / tot) - fa * dt
        lhs = math.log((Wa + Wp) / Wa)
        worst = max(worst, abs(lhs - (math.log(1 / 0.4) + A + lvm - lva)))
    return [f"N1  max error of the log identity over 200 random paths with jumps: {worst:.1e}"]


def n2():
    out = ["N2  constant coefficients, one asset, S = 0.50, sigma = 16%, passive all-equity, nu = 1%"]
    b, c, p, nu = 0.08, 0.0256, 1.0, 0.01
    for name, f in (("GOP", 1.0), ("2/3 of GOP", 2 / 3), ("half of GOP", 0.5)):
        a = f * b / c
        kap, s2 = (a - p) * (b - c * a), (a - p)**2 * c
        al, be = 1 + 2 * (kap - nu) / s2, 2 * nu / s2
        mean = 1 + be / (al - 1) if al > 1 + 1e-12 else math.inf
        bal = "" if al <= 1 + 1e-12 else f", kap E[Z] = {kap*(mean-1):.6f} = nu E[1/w] = {nu*mean:.6f}"
        out.append(f"    {name:12s} kap = {kap:7.4f}, tail index alpha = {al:.3f}, E[1/w] = {mean:.3f}{bal}")
    # entry: nu_t = nu - eta Z, GOP, volatility s of passive over GOP
    for nu, eta, s in ((0.02, 0.01, 0.2), (0.05, 0.02, 0.3)):
        d = lambda z: np.exp((2 * (nu - eta) / s**2 - 2) * np.log(z) - 2 * nu / (s**2 * z) - 2 * eta * z / s**2)
        n0 = quad(d, 1e-4, 1e5)
        m1 = quad(lambda z: d(z) * z, 1e-4, 1e5) / n0
        bal = quad(lambda z: d(z) * (nu - eta * z) * (1 + z), 1e-4, 1e5) / n0
        out.append(f"    entry nu = {nu:.0%}, eta = {eta:.0%}, s = {s:.0%}: E[1/w] = {1+m1:.4f}, E[nu_t/w] = {bal:.1e}")
    return out


def n3():
    out = ["N3  clearing economy (phi, sigma, nu): mean of 1/w and leakage"]
    for phi, sig, nu in ((0.6, 0.16, 0.02), (0.6, 0.16, 0.005), (0.0, 0.16, 0.05)):
        s = (1 - phi) * sig
        k = 2 * nu / s**2
        d = lambda y: np.exp(2 * np.log(y) + (k - 2) * np.log1p(y) - k * y)
        c = 1 / quad(d, 1e-9, 60 / k + 60)
        mean = 1 + c * quad(lambda y: d(y) / y, 1e-9, 60 / k + 60)
        out.append(f"    ({phi:.1f}, {sig:.0%}, {nu:.1%}): k = {k:.3f}, c/k = {c/k:.6f}, E[1/w] = {mean:.6f}, "
                   f"nu E[1/w] = {nu*mean:.6f}, boundary leakage s^2 c/2 = {0.5*s*s*c:.6f}")
    return out


def n4():
    out = ["N4  dU = nu U dt + v0 (U-1) U^q dB: E[U 1(U<M)] for M = 1e2, 1e4, 1e8, 1e16 (nu = 2%, v0 = 30%)"]
    nu, v0 = 0.02, 0.3
    for q in (0.0, 0.1, 0.5, 1.0):
        g = np.linspace(math.log(1e-3), math.log(1e16), 600001)      # x = U - 1
        x = np.exp(g)
        U = 1 + x
        a = (v0 * x * U**q)**2
        h = 2 * nu * U / a * x
        I = np.concatenate([[0], np.cumsum((h[1:] + h[:-1]) / 2 * (g[1] - g[0]))])
        I -= I[np.searchsorted(x, 1.0)]
        dens = np.exp(I) / a * x
        dens /= dens.sum()
        cum = np.cumsum(dens * U)
        vals = [cum[min(np.searchsorted(x, M), len(x) - 1)] for M in (1e2, 1e4, 1e8, 1e16 * 0.999)]
        out.append(f"    q = {q:.1f}: " + ", ".join(f"{v:.4g}" for v in vals)
                   + ("   -> diverges" if q == 0 else "   -> converges"))
    return out


def n5(job):
    fixed, seed = job
    rng = np.random.default_rng(seed)
    N, dt, T, nu, sig, p, w0 = 400000, 1 / 12, 15, 0.02, 0.16, 0.6, 0.3
    b0, v0 = 0.05, 0.03**2
    b = np.full(N, b0) if fixed else b0 + math.sqrt(v0) * rng.normal(size=N)
    m, v, U = np.full(N, b0), v0, np.full(N, 1 / w0)
    for _ in range(int(T / dt)):
        a = (m + 0.5 * p * v * dt) / (sig**2 + 0.5 * v * dt)     # log-optimal up to O(dt), exact law
        R = b * dt + sig * math.sqrt(dt) * rng.normal(size=N)
        U = (1 + (U - 1) * np.exp((p - a) * R - 0.5 * (p * p - a * a) * sig**2 * dt)) * math.exp(nu * dt)
        gain = v * dt / (sig**2 * dt + v * dt * dt)
        m = m + gain * (R - m * dt)
        v = v * (1 - gain * dt)
    return U.mean(), U.std() / math.sqrt(N), math.exp(nu * T) / w0


def binom_maps(w, phi, sig, h, nu):
    """Active share next period (up, down): log investor clears a two-state stock market."""
    u, d = math.exp(sig * math.sqrt(h)), math.exp(-sig * math.sqrt(h))
    D = u - d
    th = (1 - phi * (1 - w)) / w
    # Rf solves (u-Rf)/(Rf+th(u-Rf)) = (Rf-d)/(Rf-th(Rf-d)); with y = Rf-d, x = D-y: Rf(x-y) = 2 th x y
    A, B, C = 2 * th - 2, D - 2 * d - 2 * th * D, d * D          # A y^2 + B y + C = 0
    y = np.where(np.abs(A) < 1e-13, -C / B, 2 * C / (-B + np.sqrt(np.maximum(B * B - 4 * A * C, 0))))
    Rf = d + y
    up, dn = Rf + th * (u - Rf), Rf - th * y
    g = 1 - math.exp(-nu * h)
    return w * up / u * (1 - g), w * dn / d * (1 - g), up, dn, g


def n6(job):
    phi, sig, nu, h, lo = job
    n = 40001
    y = np.linspace(lo, 0, n)[:-1]
    dy = y[1] - y[0]
    w = np.exp(y)
    wu, wd, up, dn, g = binom_maps(w, phi, sig, h, nu)
    law = np.max(np.abs((0.5 / wu + 0.5 / wd) * (1 - g) * w - 1))
    ok = bool((dn > 0).all())
    idx, wt = [], []
    for t in (wu, wd):
        z = np.clip((np.log(t) - lo) / dy, 0, n - 2.000001)
        i = z.astype(int)
        idx.append(i)
        wt.append(z - i)
    P = np.exp(-0.5 * ((w - 0.3) / 0.1)**2) * w
    P /= P.sum()
    m = len(w)
    for it in range(60000):
        Q = np.zeros(m)
        for i, f in zip(idx, wt):
            Q += np.bincount(i, 0.5 * P * (1 - f), m) + np.bincount(np.minimum(i + 1, m - 1), 0.5 * P * f, m)
        if it % 200 == 0 and np.abs(Q - P).sum() < 1e-13:
            break
        P = Q
    cdf = np.cumsum(P)
    F = lambda x: float(np.interp(math.log(x), y, cdf))
    return dict(job=job, law=law, ok=ok, w=w, cdf=cdf, F=F, P=P, g=g, it=it,
                tr=lambda x: None, mean={e: float((P / w)[w > 10.0**-e].sum()) for e in (2, 3, 4, 6, 8)})


def n6_wrap(job):
    r = n6(job)
    F = r.pop("F")
    r.pop("tr")
    r["slopes"] = {x: math.log(F(x) / F(x / 2)) / math.log(2) for x in (0.2, 0.1, 0.05, 1e-2, 1e-3, 1e-5)}
    r["pr"] = {x: F(x) for x in (0.1, 0.05, 0.02, 0.01, 1e-3)}
    r["curve"] = [(x, F(x)) for x in np.logspace(-4, -0.3, 60)]
    for k in ("w", "cdf", "P"):
        r.pop(k)
    return r


def n6_paths(job):
    """What a simulator sees: sample mean of 1/w across many discrete-time economies."""
    phi, sig, nu, h, T, seed = job
    rng = np.random.default_rng(seed)
    w = np.full(40000, 0.3)
    for _ in range(int(round(T / h))):
        wu, wd, *_ = binom_maps(w, phi, sig, h, nu)
        w = np.where(rng.random(len(w)) < 0.5, wu, wd)
    return (1 / w).mean(), math.exp(nu * T) / 0.3


def n7():
    rng = np.random.default_rng(7)
    b, sig, Rf, g = 0.08, 0.15, 1.0, 0.03
    N, U = 200000, np.full(200000, 3.0)
    r = math.exp(-b + sig**2)                                 # E[Rf/R], R lognormal with E log R = b - sig^2/2
    acc = []
    for t in range(600):
        R = np.exp(b - sig**2 / 2 + sig * rng.normal(size=N))
        U = (1 + (U - 1) * Rf / R) / (1 - g)
        if t >= 300 and t % 20 == 0:
            acc.append(U.mean())
    R = np.exp(b - sig**2 / 2 + sig * rng.normal(size=2000000))
    slope = np.mean((R - Rf) / R)                             # d/dx E log(Rf + x(R-Rf)) at x = 1
    return [f"N7  log investor capped at 100% stock, passive in cash, 3% converts per year: E[Rf/R] = {r:.4f}, "
            f"slope of growth at the cap = {slope:+.4f} (cap binds)",
            f"    E[1/w] = (1-r)/(1-g-r) = {(1-r)/(1-g-r):.4f}, simulated {np.mean(acc):.4f}"]


def n8(job, Ks=(5.0, 20.0, 100.0, 1000.0), Ts=(1.0, 10.0)):
    """dU = nu U dt + v0 (U-1) U^q dB in x = log(U-1); exact-in-time first-passage law from a stationary start."""
    q, v0, nu, n = job
    out = []
    lo = -8.0
    G = np.linspace(lo, 60, 2000001)
    Zg = np.exp(G)
    a = (v0 * (1 + Zg)**q)**2                       # variance rate of x
    gp = 2 * nu * (1 + Zg) / Zg / a                 # d/dx of int 2 nu U/(v0^2 (U-1)^2 U^2q) dU
    I = np.concatenate([[0], np.cumsum((gp[1:] + gp[:-1]) / 2 * (G[1] - G[0]))])
    I -= np.interp(0.0, G, I)
    logm = I - np.log(a) - G                        # stationary density of x, up to a constant
    top = logm.max()
    norm = np.exp(logm - top).sum() * (G[1] - G[0])
    m = np.exp(logm - top) / norm
    mean = float((m * (1 + Zg)).sum() * (G[1] - G[0])) if q > 0 else math.inf
    keep = np.argmax(logm - top > -200)
    for K in Ks:
        hi = math.log(K - 1)
        x = np.linspace(max(lo, G[keep]), hi, n + 1)
        dx = x[1] - x[0]
        c = (x[1:] + x[:-1]) / 2
        f = lambda t: np.interp(t, G, logm - top)
        mc = np.exp(f(c)) / norm
        af = (v0 * (1 + np.exp(x))**q)**2 * np.exp(f(x)) / norm / 2 / dx**2      # flux weights at faces
        af[0] = 0.0
        d = -(af[:-1] + af[1:]) / mc
        d[-1] = -(af[-2] + 2 * af[-1]) / mc[-1]                                 # absorbing at U = K
        e = af[1:-1] / np.sqrt(mc[1:] * mc[:-1])
        lam, V = np.linalg.eigh(np.diag(d) + np.diag(e, 1) + np.diag(e, -1))
        r = np.sqrt(mc * dx)
        co = (V.T @ r)**2
        pin = float((mc * dx).sum())
        trunc = float((mc * dx * (1 + np.exp(c))).sum())
        for T in Ts:
            hit = pin - float((co * np.exp(np.minimum(lam, 0) * T)).sum())       # started below K, reached K
            tot = 1 - pin + hit
            out.append((q, K, T, tot, nu * T * mean / K, (1 - pin) + (1 - math.exp(-nu * T)) * trunc / K,
                        (1 - math.exp(-nu * T)) / K))
    return mean, out


def n8_mc(seed):
    """Independent check of n8: simulated paths of w with a Brownian-bridge crossing correction, T = 1."""
    rng = np.random.default_rng(seed)
    s, nu, n, m = 0.064, 0.02, 100000, 2000
    k, dt = 2 * nu / s**2, 1 / 2000
    y = np.linspace(1e-6, 8, 400001)
    F = np.cumsum(np.exp(2 * np.log(y) + (k - 2) * np.log1p(y) - k * y))
    Y = np.interp(rng.random(n), F / F[-1], y)
    w = Y / (1 + Y)
    alive = {K: np.where(w > 1 / K, 1.0, 0.0) for K in (5.0, 20.0)}
    for _ in range(m):
        vol = s * (1 - w)
        new = w + (vol**2 / w - nu * w) * dt + vol * math.sqrt(dt) * rng.normal(size=n)
        for K, a in alive.items():
            gap = np.maximum(w - 1 / K, 0) * np.maximum(new - 1 / K, 0)
            a *= -np.expm1(-2 * gap / (vol**2 * dt))
        w = np.maximum(new, 1e-4)
    return [(K, 1 - a.mean(), a.std() / math.sqrt(n)) for K, a in alive.items()]


def peak_curve(Ks):
    return n8((1.0, 0.064, 0.02, 900), Ks, (1.0,))[1]


def n9():
    nu, dl, s = 0.02, 0.04, 0.2                      # dZ = [nu(1+Z) - dl Z]dt + s Z dB, inverse gamma
    d = lambda z: np.exp((2 * (nu - dl) / s**2 - 2) * np.log(z) - 2 * nu / (s**2 * z))
    n0 = quad(d, 1e-4, 1e12)
    m1 = quad(lambda z: d(z) * z, 1e-4, 1e12) / n0
    return [f"N9  passive pays out 4 points a year more, nu = 2%, s = 20%, active GOP: E[1/w] = {1+m1:.4f} "
            f"(formula {1+nu/(dl-nu):.4f}), E[nu_t/w] = {nu*(1+m1)-dl*m1:.1e}"]


def main():
    lines = []

    def say(t=""):
        print(t)
        lines.append(t)

    base = (0.6, 0.16, 0.02)
    with ProcessPoolExecutor(max_workers=min(5, max(1, (os.cpu_count() or 2) // 2))) as ex:
        f5 = [ex.submit(n5, j) for j in ((False, 51), (True, 52))]
        f6 = [ex.submit(n6_wrap, base + j) for j in ((1.0, -40.0), (0.25, -40.0), (1 / 12, -40.0))]
        f6p = [ex.submit(n6_paths, base + (1.0, 200, 61)), ex.submit(n6_paths, base + (0.25, 200, 62))]
        small = [ex.submit(f) for f in (n1, n2, n3, n4, n7, n9)]
        grid = np.logspace(math.log10(2.5), 4, 32)
        fc = [ex.submit(peak_curve, tuple(grid[i::4])) for i in range(4)]
        fm = [ex.submit(n8_mc, 80 + i) for i in range(8)]
        f8 = [ex.submit(n8, j) for j in ((1.0, 0.064, 0.02, 900), (1.0, 0.064, 0.02, 1800),
                                         (0.5, 0.3, 0.02, 1800), (0.0, 0.3, 0.02, 1800))]
        for f in small[:4]:
            for t in f.result():
                say(t)
        (m, se, law), (mf, sf, _) = f5[0].result(), f5[1].result()
        say(f"N5  Bayesian log investor, 15 years, nu = 2%: mean of 1/w = {m:.3f} (s.e. {se:.3f}), law {law:.3f}")
        say(f"    same rule, true drift fixed at the prior mean: {mf:.3f} (s.e. {sf:.3f})")
        s = 0.4 * 0.16
        k = 2 * 0.02 / s**2
        dens = lambda y: np.exp(2 * np.log(y) + (k - 2) * np.log1p(y) - k * y)
        c0 = quad(dens, 1e-9, 60 / k + 60)
        cont = lambda x: quad(dens, 1e-9, x / (1 - x)) / c0
        say("N6  discrete trading, clearing economy phi = 0.6, sigma = 16%, nu = 2%")
        curves = {}
        for f in f6:
            r = f.result()
            h = r["job"][3]
            qs = math.log(2) / (math.log(2) - math.log(1 - r["g"]))
            say(f"    step {h:.4f} yr: one-step law max rel. error {r['law']:.1e}, active wealth positive: {r['ok']}, "
                f"limit tail index q* = {qs:.4f} ({r['it']} iterations)")
            say("      local tail index at w = " + ", ".join(f"{x:g}: {v:.2f}" for x, v in r["slopes"].items()))
            say("      P(w<x), discrete / continuous: "
                + ", ".join(f"{x:g}: {v:.2e}/{cont(x):.2e}" for x, v in r["pr"].items()))
            say("      E[1/w; w > 10^-e]: " + ", ".join(f"e={e}: {v:.4f}" for e, v in r["mean"].items()))
            curves[h] = r["curve"]
        for f, h in zip(f6p, (1.0, 0.25)):
            m, law = f.result()
            say(f"      step {h:.2f} yr, 40,000 simulated economies after 200 years: sample mean {m:.3f}, true mean {law:.1f}")
        for f in small[4:]:
            for t in f.result():
                say(t)
        say("N8  chance that 1/w reaches K within T years, from a steady-state start (nu = 2%)")
        for f, name in zip(f8, ("clearing, 900 cells", "clearing, 1800 cells", "q = 0.5, v0 = 30%", "q = 0, v0 = 30%")):
            mean, rows = f.result()
            say(f"    {name}: E[1/w] = {mean:.4f}")
            for q, K, T, tot, law, bound, floor in rows:
                say(f"      K = {K:6.0f}, T = {T:3.0f}: exact {tot:.4e}, peak law {law:.4e}, "
                    f"bound {bound:.4e}, floor {floor:.4e}, bound holds: {tot >= bound * (1 - 1e-6)}")
        mc = [f.result() for f in fm]
        for i, K in enumerate((5.0, 20.0)):
            ps = [r[i][1] for r in mc]
            say(f"    clearing, simulated {len(mc)*100000:,} paths, K = {K:.0f}, T = 1: {np.mean(ps):.4e} "
                f"(s.e. {math.sqrt(sum(r[i][2]**2 for r in mc))/len(mc):.1e})")
        peak = sorted((r for f in fc for r in f.result()), key=lambda r: r[1])
    os.makedirs(RES, exist_ok=True)
    with open(os.path.join(RES, "fig_fragility_peak.dat"), "w") as fh:
        fh.write("w Exact Law Floor Date\n")
        for q, K, T, tot, law, bound, floor in peak:
            fh.write(f"{1/K:.6g} {tot:.6g} {law:.6g} {floor:.6g} {cont(1/K):.6g}\n")
    with open(os.path.join(RES, "app_fragility.txt"), "w") as fh:
        fh.write("\n".join(lines) + "\n")
    with open(os.path.join(RES, "fig_fragility_tail.dat"), "w") as fh:
        fh.write("w Cont Year Quarter Month\n")
        for i in range(60):
            x = curves[1.0][i][0]
            fh.write(f"{x:.6g} {cont(x):.6g} " + " ".join(f"{curves[h][i][1]:.6g}" for h in (1.0, 0.25, 1 / 12)) + "\n")


if __name__ == "__main__":
    main()
