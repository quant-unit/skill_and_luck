"""Numbers for Section 5 and Appendix B (tex/sdf): the laws of passive flow.

Notation: w = wealth share of growth-optimal ("active") capital, U = 1/w, m = aggregate risky weights,
p = weights of all other capital, s = volatility of the gap m - p, nu = net relative flow out of active capital,
f = fraction of the growth-optimal portfolio that active capital holds, gam = 1/f.

S1  premium formula b = c m + (U-1) c (m-p), growth gaps, random N-asset markets
S2  average laws E[(U-1)^2 s^2] = 2 E[nu] and E[s^2 (1-w)^2/w] = E[nu w]; closed form and two-regime economies
S3  critical point: tail indices 2 gam + 1 (date) and 2 gam - 1 (peak), exact hitting rate, growth law for any f
S4  recovery bound E[1/w_h] <= exp(nu h) (2 + sqrt(8/pi)/(s sqrt(h))) from any start
S5  no risk-neutral measure: E[deflator] < 1 for the bank account and for the market
S3b doubt about the drift leaves the tail indices at three and one
S6  selection: wealth-weighted Kelly fraction of competing active investors goes to one

S7  balance-sheet simulation, three assets: passive investors chase returns, flows chase performance

Python 3.11 + NumPy. Run from the top folder: python3 code/sdf/check_sec5_laws.py
"""
import math
import os
from concurrent.futures import ProcessPoolExecutor

import numpy as np

RES = os.path.join("data", "sdf", "results")
SIG, PHI, NU = 0.16, 0.6, 0.02


def s1():
    rng = np.random.default_rng(5)
    e1 = e2 = e3 = 0.0
    for _ in range(2000):
        n = rng.integers(1, 9)
        G = rng.normal(size=(n, n)) * 0.2
        c = G @ G.T + 0.01 * np.eye(n)
        m = rng.dirichlet(np.ones(n)) * rng.uniform(0.5, 1)
        p = m + rng.normal(size=n) * 0.3
        w = rng.uniform(0.02, 0.98)
        U = 1 / w
        a = (m - (1 - w) * p) / w                       # clearing
        b = c @ a                                       # growth-optimal demand
        e1 = max(e1, np.abs(b - (c @ m + (U - 1) * c @ (m - p))).max() / np.abs(b).max())
        gr = lambda x: x @ b - x @ c @ x / 2
        L2 = (U - 1)**2 * (m - p) @ c @ (m - p)
        e2 = max(e2, abs(gr(a) - gr(m) - L2 / 2) / (1 + abs(gr(a))))
        e3 = max(e3, abs(gr(a) - gr(p) - U**2 * (m - p) @ c @ (m - p) / 2) / (1 + abs(gr(a))))
    return [f"S1  2,000 random markets, 1 to 8 assets: premium formula error {e1:.1e}, active minus market growth "
            f"= Lambda^2/2 error {e2:.1e}, active minus passive = U^2 s^2/2 error {e3:.1e}"]


def tree_density(f, phi=PHI, sig=SIG, nu=NU, n=2000001, eps=0.0):
    """Stationary density of x = log(U-1) in the one-tree economy, with scale density; g = 1-phi.
    eps > 0: active capital maximizes worst-case growth over drift ambiguity of radius eps."""
    g, gam = 1 - phi, 1 / f
    x = np.linspace(-9, 40, n)
    Z = np.exp(x)
    U = 1 + Z
    th = phi + g * U
    drift = nu * U - Z * (gam - 1) * sig**2 * th * g * U - math.sqrt(2 * eps) * g * sig * U * Z
    var = (g * sig * U * Z)**2
    h = 2 * drift / var * Z                              # d/dx of log(1/s')
    I = np.concatenate([[0], np.cumsum((h[1:] + h[:-1]) / 2 * (x[1] - x[0]))])
    I -= np.interp(0.0, x, I)
    logm = I + math.log(2) - np.log(var) + x             # speed density in x
    logsp = -I                                           # scale density in U
    top = logm.max()
    mass = np.exp(logm - top).sum() * (x[1] - x[0])
    return x, Z, np.exp(logm - top) / mass, logsp, math.log(mass) + top


def s2():
    out = ["S2  average laws, one-tree economy"]
    for phi, sig, nu in ((0.6, 0.16, 0.02), (0.6, 0.16, 0.005), (0.0, 0.16, 0.05), (0.9, 0.2, 0.01)):
        x, Z, m, _, _ = tree_density(1.0, phi, sig, nu)
        dx, s, U = x[1] - x[0], (1 - phi) * sig, 1 + Z
        L2 = (m * Z**2).sum() * dx * s * s
        lhs = (m * s * s * Z**2 / U).sum() * dx
        rhs = nu * (m / U).sum() * dx
        out.append(f"    phi={phi:.1f} sigma={sig:.0%} nu={nu:.1%}: E[Lambda^2] = {L2:.8f}, 2 nu = {2*nu:.8f}; "
                   f"E[s^2(1-w)^2/w] = {lhs:.8f}, E[nu w] = {rhs:.8f}; E[1/w] = {(m*U).sum()*dx:.4f}, "
                   f"bound 2+nu/s^2 = {2+nu/s**2:.4f}")
    return out


def rates(c, mu, D, dx):
    """Upwind-safe jump rates (up, down) out of each cell for the generator D f'' + mu f'."""
    pe = np.clip(mu * dx / D, -500, 500)
    B = lambda z: np.where(np.abs(z) < 1e-8, 1 - z / 2, z / np.expm1(np.where(np.abs(z) < 1e-8, 1.0, z)))
    return D / dx**2 * B(-pe), D / dx**2 * B(pe)


def regimes(job):
    """Two regimes for (s, nu), switching at rates q01, q10: stationary law by finite volumes in x = log(U-1)."""
    (s0, n0), (s1_, n1), q01, q10, n = job
    x = np.linspace(-6, 15, n + 1)
    c = (x[1:] + x[:-1]) / 2
    dx = x[1] - x[0]
    N = 2 * n
    A = np.zeros((N, N))
    for r, (s, nu) in enumerate(((s0, n0), (s1_, n1))):
        Uc = 1 + np.exp(c)
        up, dn = rates(c, nu * Uc / np.exp(c) - 0.5 * s * s * Uc**2, 0.5 * s * s * Uc**2, dx)
        i = np.arange(n - 1) + r * n
        A[i + 1, i] += up[:-1]
        A[i, i] -= up[:-1]
        A[i, i + 1] += dn[1:]
        A[i + 1, i + 1] -= dn[1:]
        A[(r + 1) * n - 1, (r + 1) * n - 1] -= up[-1]      # leak at the top re-enters at the lowest cell reached
        A[r * n + np.searchsorted(c, 0.0), (r + 1) * n - 1] += up[-1]
    i = np.arange(n)
    A[i, i] -= q01
    A[i + n, i] += q01
    A[i + n, i + n] -= q10
    A[i, i + n] += q10
    scale = np.abs(np.diag(A))
    A = A / scale[None, :]
    A[-1] = 1 / scale
    rhs = np.zeros(N)
    rhs[-1] = 1
    P = np.linalg.solve(A, rhs) / scale
    Z = np.exp(np.concatenate([c, c]))
    s = np.repeat([s0, s1_], n)
    nu = np.repeat([n0, n1], n)
    return (n, (P * s**2 * Z**2).sum(), 2 * (P * nu).sum(), (P * s**2 * Z**2 / (1 + Z)).sum(),
            (P * nu / (1 + Z)).sum())


def indices(f, eps=0.0):
    """Local tail indices on a date and within a period, far in the tail (1/w between e^20 and e^25)."""
    gam = 1 / f
    x, Z, m, logsp, _ = tree_density(f, eps=eps)
    dx, U = x[1] - x[0], 1 + Z
    surv = np.cumsum((m * dx)[::-1])[::-1]
    i, j = np.searchsorted(x, 20.0), np.searchsorted(x, 25.0)
    date = -(math.log(surv[j]) - math.log(surv[i])) / math.log(U[j] / U[i])
    k0 = np.searchsorted(x, 0.0)
    S = np.cumsum(np.exp(logsp[k0:j + 1]) * Z[k0:j + 1]) * dx
    peak = (math.log(S[-1]) - math.log(S[i - k0])) / math.log(U[j] / U[i])
    L = (1 - PHI) * SIG * Z
    law = (m * ((gam - 0.5) * L**2 + (gam - 1) * SIG * L + math.sqrt(2 * eps) * L)).sum() * dx
    return date, peak, law, (m * U).sum() * dx, math.sqrt((m * L**2).sum() * dx)


def s3():
    out = [f"S3  critical point, one tree, phi={PHI}, sigma={SIG:.0%}, nu={NU:.0%}"]
    rows = []
    for f in (0.5, 2 / 3, 0.8, 1.0, 1.25, 1.5, 1.75):
        d, p, law, mean, rms = indices(f)
        rows.append((f, d, p))
        out.append(f"    f={f:.3f}: date index {d:.3f} (theory {2/f+1:.3f}), peak index {p:.3f} "
                   f"(theory {2/f-1:.3f}), growth law {law:.6f} = nu, E[1/w] = {mean:.4f}, rms Theta = {rms:.4f}")
    out.append("S3b doubt about the drift (radius eps, growth-optimal otherwise): indices stay at 3 and 1")
    for eps in (0.001, 0.005, 0.02):
        d, p, law, mean, rms = indices(1.0, eps)
        out.append(f"    eps={eps:.3f}, sqrt(2 eps)={math.sqrt(2*eps):.1%}: date index {d:.3f}, peak index {p:.3f}, "
                   f"growth law {law:.6f} = nu, E[1/w] = {mean:.4f}, rms Theta = {rms:.4f}")
    return out, rows


def doubt_sim(seed):
    """First-order condition of the doubting investor against a direct grid search over leverage, random cases."""
    rng = np.random.default_rng(seed)
    err = 0.0
    for _ in range(200):
        sig, b, eps = rng.uniform(0.1, 0.4), rng.uniform(0.05, 0.4), rng.uniform(1e-4, 5e-3)
        S = b / sig
        if S <= math.sqrt(2 * eps):
            continue
        a = np.linspace(0, 1.5 * b / sig**2, 400001)
        worst = a * b - math.sqrt(2 * eps) * sig * a - sig**2 * a**2 / 2
        err = max(err, abs(a[worst.argmax()] / (b / sig**2) - (1 - math.sqrt(2 * eps) / S)))
    return err


def averages():
    """Root mean square of Theta (%) against the flow for three economies: figure data."""
    rows = []
    for nu in (0.0025, 0.005, 0.01, 0.02, 0.03, 0.04, 0.05):
        r = [100 * nu]
        for phi, sig in ((0.0, 0.16), (0.6, 0.16), (0.9, 0.20)):
            x, Z, m, _, _ = tree_density(1.0, phi, sig, nu, 1000001)
            r.append(100 * (1 - phi) * sig * math.sqrt((m * Z**2).sum() * (x[1] - x[0])))
        rows.append(r)
    return rows


def hit(job):
    """P(max_{s<=T} 1/w_s >= K) from a stationary start, exact in time, against T/(mass S(K))."""
    f, K, T, n = job
    x, Z, m, logsp, logmass = tree_density(f)
    lo = x[np.argmax(np.log(m + 1e-300) > -80)]
    g = np.linspace(lo, math.log(K - 1), n + 1)
    d = g[1] - g[0]
    cc = (g[1:] + g[:-1]) / 2
    lm = np.log(np.maximum(m, 1e-300))
    mc = np.exp(np.interp(cc, x, lm))
    var = ((1 - PHI) * SIG * (1 + np.exp(g)))**2
    a = var * np.exp(np.interp(g, x, lm)) / 2 / d**2
    a[0] = 0
    dg = -(a[:-1] + a[1:]) / mc
    dg[-1] = -(a[-2] + 2 * a[-1]) / mc[-1]
    e = a[1:-1] / np.sqrt(mc[1:] * mc[:-1])
    lam, V = np.linalg.eigh(np.diag(dg) + np.diag(e, 1) + np.diag(e, -1))
    co = (V.T @ np.sqrt(mc * d))**2
    pin = (mc * d).sum()
    p = float(-(co * np.expm1(np.minimum(lam, 0) * T)).sum()) + float((m[x > math.log(K - 1)]).sum() * (x[1] - x[0]))
    # scale function normalised so that S grows like the integral of s' from U = 2
    dx = x[1] - x[0]
    k0, k1 = np.searchsorted(x, 0.0), np.searchsorted(x, math.log(K - 1))
    SK = (np.exp(logsp[k0:k1]) * Z[k0:k1]).sum() * dx
    return f, K, T, p, T / (math.exp(logmass) * SK), pin


def aux(job):
    """E[density] for dU = nu U dt + s U (U-1)(-dB): kind 'market' or 'bank'; 1 - P(aux diffusion explodes by T)."""
    kind, w0, T, n = job
    s = (1 - PHI) * SIG
    x = np.linspace(-6, 14, n + 1)
    c = (x[1:] + x[:-1]) / 2
    dx = x[1] - x[0]
    Z = np.exp(c)
    U = 1 + Z
    # volatility of the density: market s(U-1), bank account sigma(1 + (1-phi)(U-1)); of x = log(U-1): s U
    vol = s * Z if kind == "market" else SIG * (1 + (1 - PHI) * Z)
    mu = NU * U / Z - 0.5 * s * s * U**2 + s * U * vol
    up, dn = rates(c, mu, 0.5 * s * s * U**2, dx)
    A = np.zeros((n, n))
    i = np.arange(n - 1)
    A[i, i + 1] += up[:-1]
    A[i, i] -= up[:-1]
    A[i + 1, i] += dn[1:]
    A[i + 1, i + 1] -= dn[1:]
    A[-1, -1] -= up[-1]                                   # killed at the top
    # implicit Euler with Richardson extrapolation
    res = []
    for steps in (400, 800):
        M = np.linalg.inv(np.eye(n) - A * T / steps)
        v = np.ones(n)
        for _ in range(steps):
            v = M @ v
        res.append(v)
    v = 2 * res[1] - res[0]
    # steady-state average with weights 1/w; the law says exp(-nu T) for the market portfolio
    xs, Zs, m, _, _ = tree_density(1.0)
    wt = m * (1 + Zs)
    avg = float((wt * np.interp(xs, c, v)).sum() / wt.sum())
    return kind, w0, T, float(np.interp(math.log(1 / w0 - 1), c, v)), avg


def s4(job):
    """E[1/w_h] from w0 by finite volumes (absorbing far above), against the bound."""
    w0, hs, n = job
    s = (1 - PHI) * SIG
    x = np.linspace(-6, 14, n + 1)
    c = (x[1:] + x[:-1]) / 2
    dx = x[1] - x[0]
    U = 1 + np.exp(c)
    mu = NU * U / np.exp(c) - 0.5 * s * s * U**2
    up, dn = rates(c, mu, 0.5 * s * s * U**2, dx)
    A = np.zeros((n, n))
    i = np.arange(n - 1)
    A[i, i + 1] += up[:-1]
    A[i, i] -= up[:-1]
    A[i + 1, i] += dn[1:]
    A[i + 1, i + 1] -= dn[1:]
    A[-1, -1] -= up[-1]                                   # paths that reach the top contribute zero
    out = []
    for h in hs:
        res = []
        for steps in (300, 600):
            M = np.linalg.inv(np.eye(n) - A * h / steps)
            v = 1 + np.exp(c)
            for _ in range(steps):
                v = M @ v
            res.append(v)
        v = 2 * res[1] - res[0]
        out.append((w0, h, float(np.interp(math.log(1 / w0 - 1), c, v)),
                    math.exp(NU * h) * (2 + math.sqrt(8 / math.pi) / (s * math.sqrt(h)))))
    return out


def spells():
    """Average length of a visit below x: time below x per year over the chance of a visit within a year."""
    x, Z, m, _, _ = tree_density(1.0)
    out = []
    for K in (20, 100, 1000):
        date = float(m[x > math.log(K - 1)].sum() * (x[1] - x[0]))
        year = hit((1.0, K, 1.0, 1200))[3]
        out.append(f"    active share below {1/K:.1%}: date {date:.3e}, within a year {year:.3e}, "
                   f"days below per year with a visit {365*date/year:.1f}")
    return out


def s6(seed):
    """Three active investors with Kelly fractions 0.5, 1, 1.5; common outflow; one tree; 2,000 paths, 2,000 years."""
    rng = np.random.default_rng(seed)
    fr = np.array([0.5, 1.0, 1.5])
    n, dt, T = 1000, 0.02, 2000
    g = 1 - PHI
    la = np.log(np.full((n, 3), 1 / 3))                   # log shares within the active pool
    lw = np.full(n, math.log(0.3))
    snap = {}
    for k in range(int(T / dt) + 1):
        if k % int(20 / dt) == 0:
            q = np.exp(la)
            snap[int(round(k * dt))] = ((q * fr).sum(1).mean(), np.mean(q[:, 1]), np.exp(lw).mean(), np.mean(q[:, 0]), np.mean(q[:, 2]))
        q = np.exp(la)
        F = (q * fr).sum(1)
        w = np.exp(lw)
        th = PHI + g / w                                  # leverage of the whole active pool
        lam = SIG * th / F                                # price of risk
        dB = math.sqrt(dt) * rng.normal(size=n)
        ex = fr[None, :] * lam[:, None]                   # volatility of investor i
        dl = (ex * lam[:, None] - ex**2 / 2) * dt + ex * dB[:, None]
        va, vm = SIG * th, SIG
        lw_new = lw + (va * lam - va**2 / 2 - vm * lam + vm**2 / 2 - NU) * dt + (va - vm) * dB
        la = la + dl
        la -= np.log(np.exp(la - la.max(1, keepdims=True)).sum(1, keepdims=True)) + la.max(1, keepdims=True)
        lw = np.minimum(lw_new, -1e-6)
    return snap


def s7(job):
    """Wealth of both pools from returns and flows, no law imposed. Passive weights react to trailing returns, the
    flow (1% to 4% a year) to trailing relative performance. kap > 0: each path takes the step min(dt, kap/Theta^2),
    which approximates continuous trading in a crisis; kap = 0: trading at fixed dates.
    Returns per-path time averages after a burn-in of 100 years."""
    seed, dt, kap = job
    rng = np.random.default_rng(seed)
    vol = np.array([0.15, 0.20, 0.30])
    cor = np.array([[1, 0.6, 0.4], [0.6, 1, 0.5], [0.4, 0.5, 1]])
    L = np.linalg.cholesky(cor * np.outer(vol, vol))
    c = L @ L.T
    m = np.array([0.5, 0.3, 0.2])
    mcm = m @ c @ m
    n, burn, T = 1000, 100.0, 500.0
    la, lp = np.full(n, math.log(0.3)), np.full(n, math.log(0.7))
    trend, perf, t = np.zeros((n, 3)), np.zeros(n), np.zeros(n)
    th2, nus, out, dur = np.zeros(n), np.zeros(n), np.zeros(n), np.zeros(n)
    smin = 1.0
    while True:
        live = t < T
        if not live.any():
            break
        U = 1 + np.exp(lp - la)
        pw = 0.6 * m + 0.25 * m * np.tanh(4 * trend)       # return chasing
        g = m - pw
        s2 = np.einsum("ij,ij->i", g, g @ c)
        T2 = (U - 1)**2 * s2
        h = np.where(live, np.minimum(dt, kap / T2) if kap else dt, 0.0)
        a = pw + U[:, None] * g                            # clearing
        b = a @ c                                          # growth-optimal demand
        nu = 0.025 - 0.015 * np.tanh(3 * perf)             # money chases relative performance
        R = b * h[:, None] + (np.sqrt(h)[:, None] * rng.normal(size=(n, 3))) @ L.T
        ra = np.einsum("ij,ij->i", a, R) - np.einsum("ij,ij->i", a, b) / 2 * h
        rp = np.einsum("ij,ij->i", pw, R) - np.einsum("ij,ij->i", pw, pw @ c) / 2 * h
        rm = R @ m - mcm / 2 * h
        on = live & (t >= burn)
        smin = min(smin, math.sqrt(s2.min()))
        th2 += on * T2 * h
        nus += on * nu * h
        out += on * (ra - rm)
        dur += on * h
        la, lp = la + ra, lp + rp
        lp = np.logaddexp(lp, la + np.log(np.maximum(nu * h, 1e-300)))   # the fraction nu of active capital converts
        la = la + np.log1p(-nu * h)
        trend += R - trend * h[:, None]
        perf += (ra - rm) - perf * h
        t += h
    return (dt, kap), th2 / dur, nus / dur, out / dur, smin


def main():
    lines = []

    def say(t=""):
        print(t, flush=True)
        lines.append(t)

    with ProcessPoolExecutor(max_workers=min(5, max(1, (os.cpu_count() or 2) // 2))) as ex:
        a = [ex.submit(f) for f in (s1, s2, s3)]
        rg = [ex.submit(regimes, ((0.05, 0.01), (0.15, 0.04), 0.2, 0.1, n)) for n in (700, 1400)]
        hs = [ex.submit(hit, j) for j in ((0.5, 20, 1.0, 1200), (0.5, 100, 1.0, 1200), (1.0, 100, 1.0, 1200),
                                          (1.0, 1000, 1.0, 1200), (0.5, 400, 1.0, 1200), (1.5, 1000, 1.0, 1200), (1.5, 100000, 1.0, 1600))]
        au = [ex.submit(aux, (k, 0.3, T, n)) for k in ("market", "bank") for T in (10.0, 30.0) for n in (500, 700)]
        av, dbt = ex.submit(averages), ex.submit(doubt_sim, 9)
        rec = [ex.submit(s4, (w0, (1.0, 10.0), 700)) for w0 in (1e-2, 1e-4)]
        sel = [ex.submit(s6, 60 + i) for i in range(4)]
        kinds = ((0.02, 0.04), (0.02, 0.01), (0.02, 0.0), (0.01, 0.0))
        bal = [ex.submit(s7, (80 + i, *k)) for k in kinds for i in range(4)]
        for t in a[0].result() + a[1].result():
            say(t)
        for r in rg:
            n, l, r2, lh, rh = r.result()
            say(f"    two regimes (s, nu) = (5%, 1%), (15%, 4%), {n} cells: E[Lambda^2] = {l:.6f}, 2E[nu] = {r2:.6f}; "
                f"E[s^2(1-w)^2/w] = {lh:.6f}, E[nu w] = {rh:.6f}")
        text, idx = a[2].result()
        for t in text:
            say(t)
        say(f"    bet fraction 1 - sqrt(2 eps)/S against grid search: largest error {dbt.result():.1e}")
        for r in hs:
            f, K, T, p, th, pin = r.result()
            say(f"    f={f:.1f}, K={K}: P(peak within {T:.0f} year) = {p:.4e}, hitting-rate law {th:.4e}")
        for t in ex.submit(spells).result():
            say(t)
        say("S4  recovery from a tiny active share")
        for r in rec:
            for w0, h, v, bd in r.result():
                say(f"    w0={w0:g}, h={h:.0f}: E[1/w_h] = {v:.3f}, bound {bd:.3f}")
        say("S5  expected growth-optimal deflator, start w0 = 0.3")
        for r in au:
            k, w0, T, v, avg = r.result()
            say(f"    {k}, T={T:.0f}: {v:.5f}; steady-state average with weights 1/w: {avg:.5f}"
                + (f" (law exp(-nu T) = {math.exp(-NU*T):.5f})" if k == "market" else ""))
        say("S6  selection among active investors with Kelly fractions 0.5, 1, 1.5 (4,000 paths)")
        sn = [r.result() for r in sel]
        for t in (0, 500, 1000, 1500, 2000):
            m = np.mean([q[t] for q in sn], axis=0)
            say(f"    year {t}: wealth-weighted fraction {m[0]:.3f}, Kelly share of active {m[1]:.3f}, active share {m[2]:.3f}")
        say("S7  balance sheets, three assets, return-chasing passive investors, performance-chasing flows (4,000 paths, 400 years)")
        res = [q.result() for q in bal]
        for k in kinds:
            z = [np.concatenate([np.atleast_1d(q[i]) for q in res if q[0] == k]) for i in (1, 2, 3)]
            se = [v.std(ddof=1) / math.sqrt(len(v)) for v in z]
            what = f"steps min({k[0]}, {k[1]}/Theta^2)" if k[1] else f"trading at fixed dates every {k[0]} years"
            say(f"    {what}: E[Theta^2] = {z[0].mean():.5f} (s.e. {se[0]:.5f}), 2E[nu] = {2*z[1].mean():.5f}; "
                f"active minus market growth {z[2].mean():.5f} (s.e. {se[2]:.5f}), E[nu] = {z[1].mean():.5f}")
        say(f"    smallest gap volatility {min(q[4] for q in res):.2%}; at fixed dates E[Theta^2] is infinite (Prop. B.13)")
        rows = av.result()
        say(f"FIG rms Theta against sqrt(2 nu), 21 economies: largest relative error "
            f"{max(abs(v / (10 * math.sqrt(2 * r[0])) - 1) for r in rows for v in r[1:]):.1e}")
    os.makedirs(RES, exist_ok=True)

    def table(name, head, data):
        with open(os.path.join(RES, name), "w") as fh:
            fh.write(head + "\n" + "\n".join(" ".join(f"{v:.6g}" for v in r) for r in data) + "\n")

    table("fig_sec5_average.dat", "nu A B C", rows)
    table("fig_sec5_indices.dat", "f Date Peak", idx)
    path = [(t, *np.mean([q[t] for q in sn], axis=0)[[3, 1, 4]]) for t in sorted(sn[0]) if t <= 1000]
    table("fig_sec5_selection.dat", "Year Low Kelly High", path)
    with open(os.path.join(RES, "sec5_laws.txt"), "w") as fh:
        fh.write("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
