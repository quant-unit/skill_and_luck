"""
Numerical checks of the theorems on limited participation (Section 5, Appendix B).

Every check compares two computations that do not share a formula: the left
side of a theorem is computed from the dynamics of the wealth shares, the right
side from the statement. Run one part by name or all of them:

    VECLIB_MAXIMUM_THREADS=1 python3 code/sdf/check_sec5_theorems.py [average clt peaks decay measure tails pool]

    average  cutoff identity for the mean square of the fragility price of risk
    clt      asymptotic law of its time average
    peaks    tail constant of the maximum, with and without flow
    decay    long-run decay of the fundamental value under a random flow
    measure  no SDF prices the market portfolio, whatever active capital holds
    tails    tail exponents, three assets, fraction that varies with the state
    pool     the most cautious investor determines the extreme tail

Output: data/sdf/results/sec5_theorems_<part>.txt and fig_sec5_pool.dat
"""
import sys
import time
from pathlib import Path

import numpy as np

OUT = Path(__file__).resolve().parents[2] / "data" / "sdf" / "results"
SIG = 0.16                                     # volatility of the tree
FAIL = []


class Log:
    def __init__(self, part):
        self.f = open(OUT / f"sec5_theorems_{part}.txt", "w")

    def __call__(self, s=""):
        print(s, flush=True)
        self.f.write(s + "\n")

    def check(self, ok, s):
        self(f"  [{'ok' if ok else 'FAIL'}] {s}")
        if not ok:
            FAIL.append(s)


# ------------------------------------------------------------------ one tree
def chain(s, nu, n=1500, lo=np.log(1e-6), hi=9.0):
    """Birth-death chain for y = log(w/(1-w)) with the drift and variance of
    dw = [s^2 (1-w)^2/w - nu w] dt + (1-w) s dB. Returns y, w, rates, law."""
    y = np.linspace(lo, hi, n)
    h = y[1] - y[0]
    w = 1 / (1 + np.exp(-y))
    mu, v = s * s * (1 - w) ** 2 / w - nu * w, (s * (1 - w)) ** 2
    g1, g2 = 1 / (w * (1 - w)), (2 * w - 1) / (w * (1 - w)) ** 2
    m, q = mu * g1 + 0.5 * v * g2, v * g1 ** 2
    up, dn = q / (2 * h * h) + m / (2 * h), q / (2 * h * h) - m / (2 * h)
    bad = (up < 0) | (dn < 0)
    up = np.where(bad, q / (2 * h * h) + np.maximum(m, 0) / h, up)
    dn = np.where(bad, q / (2 * h * h) + np.maximum(-m, 0) / h, dn)
    dn[0] = up[-1] = 0
    lp = np.concatenate([[0], np.cumsum(np.log(up[:-1]) - np.log(dn[1:]))])
    p = np.exp(lp - lp.max())
    return y, w, up, dn, p / p.sum()


def gen(up, dn):
    return np.diag(-(up + dn)) + np.diag(up[:-1], 1) + np.diag(dn[1:], -1)


def logit(w):
    return np.log(w / (1 - w))


# -------------------------------------------------------------- three assets
A3 = np.array([[.18, 0, 0], [.09, .16, 0], [.05, .04, .2]])
M3 = np.array([.5, .3, .2])


def passive3(w):
    """Passive weights that react to the state of the economy."""
    p = np.empty((len(w), 3))
    p[:, 0] = .3 + .05 * np.sin(np.log(w))
    p[:, 1] = .25 + .1 * w
    p[:, 2] = .02
    return p


# ==================================================================== parts
def average():
    log = Log("average")
    log("Cutoff identity: E[Theta^2 1(w>k)] = 2 E[nu (1-k/w)_+]")
    log("(1) One tree, exact stationary law of the discretized share, nu = 2%")
    worst = 0
    for phi in (0, .6, .9, .95):
        s = SIG * (1 - phi)
        y, w, up, dn, p = chain(s, .02, 12000, np.log(1e-5), 9.0)
        th = (s * (1 / w - 1)) ** 2
        for k in (.5, .1, .01, 0):
            a = w > k
            l, r = p[a] @ th[a], .04 * (p[a] @ (1 - k / w[a]))
            worst = max(worst, abs(l / r - 1)) if r > 1e-6 else worst
            log(f"  phi={phi:<4} k={k:<5} left {l:.5f}  right {r:.5f}  P(w<=k)={p[~a].sum():.4f}")
    log.check(worst < .01, f"largest relative error {worst:.1e}")
    log("(2) Three assets, passive weights and flow react to the state, simulated shares")
    rng = np.random.default_rng(3)
    n, T, burn = 4000, 400.0, 100.0
    lw, t = np.full(n, np.log(.4)), np.zeros(n)
    ks = (.3, .1, 0.0)
    L, R = np.zeros((3, n)), np.zeros((3, n))
    while (t < T).any():
        w = np.exp(lw)
        D = (1 / w - 1)[:, None] * ((M3 - passive3(w)) @ A3)
        d2 = (D * D).sum(1)
        nu = .02 + .015 * np.cos(8 * w)
        dt = np.where(t < T, np.minimum(.05, .003 / d2), 0)
        on = t > burn
        for i, k in enumerate(ks):
            c = np.maximum(1 - k / w, 0)
            L[i] += on * dt * d2 * (w > k)
            R[i] += on * dt * 2 * nu * c
        lw = np.minimum(lw + (.5 * d2 - nu) * dt + np.sqrt(d2 * dt) * rng.standard_normal(n), -1e-9)
        t += dt
    for i, k in enumerate(ks):
        l, r = L[i] / (T - burn), R[i] / (T - burn)
        se = (l - r).std() / np.sqrt(n)
        log(f"  k={k:<4} left {l.mean():.5f}  right {r.mean():.5f}  difference {(l-r).mean():+.5f} (s.e. {se:.5f})")
        log.check(abs((l - r).mean()) < 3.5 * se + 2e-4, "within simulation error")


def clt():
    log = Log("clt")
    log("Time average of Theta^2 over T years: sqrt(T)(average - 2 nu) -> N(0, 8 nu)")
    rng = np.random.default_rng(5)
    nu, n = .02, 6000
    for name, s in (("phi=0", SIG), ("phi=0.6", .4 * SIG), ("phi=0.9", .1 * SIG)):
        y, w, up, dn, p = chain(s, nu, 4000, np.log(1e-5), 9.0)
        lw = np.log(rng.choice(w, n, p=p))
        t, Q = np.zeros(n), np.zeros(n)
        for T in (100., 400., 1600.):
            while (t < T).any():
                d2 = (s * (np.exp(-lw) - 1)) ** 2
                dt = np.minimum(np.where(t < T, np.minimum(.25, .01 / d2), 0), np.maximum(T - t, 0))
                Q += d2 * dt
                lw = np.minimum(lw + (.5 * d2 - nu) * dt + np.sqrt(d2 * dt) * rng.standard_normal(n), -1e-9)
                t = np.where(T - t - dt < 1e-9, T, t + dt)
            z = np.sqrt(T) * (Q / T - 2 * nu) / np.sqrt(8 * nu)
            log(f"  {name:<8} T={T:<6.0f} mean of average {Q.mean()/T:.5f}  sd of average {Q.std()/T:.5f} "
                f"(theory {np.sqrt(8*nu/T):.5f})  standardized: mean {z.mean():+.3f} sd {z.std():.3f} "
                f"P(|z|<1.96)={np.mean(np.abs(z)<1.96):.3f}")
        log.check(abs(z.std() - 1) < .06 and abs(z.mean()) < .06, "sd within 6% of one at 1,600 years")


def peaks():
    log = Log("peaks")
    log("K P(max 1/w >= K) -> 1/w0 + E int nu/w dt - E[1/w_T] from a fixed start w0 = 0.3, T = 20 years")
    T, w0, steps = 20.0, .3, 500

    def march(M, u):
        for _ in range(steps):
            u = M @ u
        return u

    for nu in (0.0, .02):
        s = SIG
        # right side: E[U_T] from the backward equation
        y, w, up, dn, p = chain(s, nu, 1200, np.log(1e-5), 9.0)
        G = gen(up, dn)
        M = np.linalg.inv(np.eye(len(y)) - T / steps * G)
        u, acc = 1 / w, np.zeros(len(y))
        for _ in range(steps):
            acc += .5 * T / steps * u
            u = M @ u
            acc += .5 * T / steps * u
        rhs = np.interp(logit(w0), y, 1 / w + nu * acc - u)
        # left side: hitting probabilities on a grid that ends at 1/K
        vals = []
        for K in (100, 1000, 10000):
            y, w, up, dn, p = chain(s, nu, 1200, logit(1 / K), 9.0)
            G = gen(up, dn)
            G[0] = 0
            v = np.zeros(len(y))
            v[0] = 1
            v = march(np.linalg.inv(np.eye(len(y)) - T / steps * G), v)
            vals.append(K * np.interp(logit(w0), y, v))
        log(f"  nu={nu:<5} K P at K=100, 1000, 10000: " + ", ".join(f"{v:.3f}" for v in vals) + f"   limit from the theorem {rhs:.3f}")
        log.check(abs(vals[-1] / rhs - 1) < .02, "agree within 2%")
        if nu == 0:
            log(f"  zero flow: E[R_T] = {1 - rhs * w0:.4f} < 1, although no money ever leaves active capital")
    log("Gap that closes with the active share: m=1, p=1-w, sigma=0.3 gives Theta = (1-w) sigma < 0.3")
    rng = np.random.default_rng(7)
    lw, mx = np.full(20000, np.log(.5)), 0
    for _ in range(4000):
        w = np.exp(lw)
        a = (1 - (1 - w) * (1 - w)) / w
        th = .3 * (a - 1)
        mx = max(mx, th.max())
        lw = np.minimum(lw + (.5 * th * th - .02) * .05 + th * np.sqrt(.05) * rng.standard_normal(20000), -1e-12)
    log(f"  largest Theta on 20,000 paths of 200 years: {mx:.4f}")
    log.check(mx < .3, "bounded, so positivity of the gap is not enough")


def decay():
    log = Log("decay")
    log("Fundamental value under a random flow: Pi(T) = w0 E[exp(-A_T)/w_T] against a bond with short rate nu")
    s, rates, sw = .4 * SIG, (.01, .04), .1               # flow switches between 1% and 4%, once in ten years
    n = 700
    blocks, W = [], None
    for nu in rates:
        y, w, up, dn, p = chain(s, nu, n, np.log(1e-5), 9.0)
        blocks.append(gen(up, dn))
        W = w
    I = np.eye(n)
    G = np.block([[blocks[0] - (rates[0] + sw) * I, sw * I], [sw * I, blocks[1] - (rates[1] + sw) * I]])
    B2 = np.array([[-rates[0] - sw, sw], [sw, -rates[1] - sw]])
    rate = -np.linalg.eigvalsh(B2).max()
    C = 2 + np.sqrt(8 / np.pi) / s
    dt = .25
    M = np.linalg.inv(np.eye(2 * n) - dt * G)
    m = np.linalg.inv(np.eye(2) - dt * B2)
    log(f"  principal decay rate of the bond {rate:.5f}; mean flow {np.mean(rates):.5f}; bound C e^nu = {C*np.exp(rates[1]):.1f}")
    u, b, t = np.concatenate([1 / W, 1 / W]), np.ones(2), 0.0
    ok, keep = True, {}
    for T in (30, 100, 300, 1000):
        while t < T - 1e-9:
            u, b, t = M @ u, m @ b, t + dt
        row = []
        for w0 in (.03, .3, .8):
            pi = w0 * np.interp(logit(w0), y, u[:n])
            row.append(f"w0={w0}: Pi/bond {pi/b[0]:.3f}, rate {-np.log(pi)/T:.4f}")
            keep[T, w0] = np.log(pi)
            ok &= w0 <= pi / b[0] * 1.0001 and pi / b[0] <= w0 * C * np.exp(rates[1])
        log(f"  T={T:<5}" + "; ".join(row))
    log.check(ok, "w0 <= Pi/bond <= w0 C e^nu at every horizon and start")
    # the constant in front adds log(constant)/T to the average rate, so compare the slope between two horizons
    sl = [-(keep[1000, w0] - keep[300, w0]) / 700 for w0 in (.03, .3, .8)]
    log("  decay per year between 300 and 1,000 years: " + ", ".join(f"{x:.5f}" for x in sl) + f"   bond {rate:.5f}")
    log.check(max(abs(x - rate) for x in sl) < 1e-4, "decay rate equals that of the bond from every start")


# ---------------------------------------------------------------- splitting
def split3(frac, w0, T, levels, n, rng, nu=.02):
    """P(min w <= x) for three assets when active capital holds frac(w) of the GOP."""
    P, lw, t, out = 1.0, np.full(n, np.log(w0)), np.zeros(n), []
    Mk = M3 @ A3
    for x in levels:
        W, tt, hw, ht = lw.copy(), t.copy(), [], []
        while len(tt):
            w = np.exp(W)
            hit = w <= x
            if hit.any():
                hw.append(W[hit])
                ht.append(tt[hit])
            k = ~hit & (tt < T)
            W, tt, w = W[k], tt[k], w[k]
            if not len(tt):
                break
            D = (1 / w - 1)[:, None] * ((M3 - passive3(w)) @ A3)
            d2 = (D * D).sum(1)
            lam = (Mk + D) / frac(w)[:, None]
            e = np.clip(.25 * np.log(w / x), .015, .08)
            dt = np.minimum(e * e / d2, np.minimum(.02, T - tt + 1e-15))
            W = np.minimum(W + ((D * (lam - Mk)).sum(1) - .5 * d2 - nu) * dt
                           + np.sqrt(d2 * dt) * rng.standard_normal(len(dt)), -1e-12)
            tt = tt + dt
        k = sum(map(len, ht))
        P *= k / n
        out.append(P)
        if k < 30:
            break
        hw, ht = np.concatenate(hw), np.concatenate(ht)
        i = rng.integers(0, k, n)
        lw, t = hw[i], ht[i]
    return np.array(out)


def tails():
    log = Log("tails")
    log("Three assets: local slope of log P(min w <= x) in log x, x halving from 1e-2; theory 2/f - 1")
    rng = np.random.default_rng(11)
    lv = [.01 / 2 ** i for i in range(6)]
    cases = [("constant fraction 0.7", lambda w: np.full(len(w), .7), .7),
             ("constant fraction 1", lambda w: np.ones(len(w)), 1.),
             ("constant fraction 1.5", lambda w: np.full(len(w), 1.5), 1.5),
             ("fraction 0.7 + w, tends to 0.7", lambda w: .7 + w, .7),
             ("fraction 1/(1 + w), tends to 1", lambda w: 1 / (1 + w), 1.)]
    for name, fr, f in cases:
        t0 = time.time()
        # large bets converge slowly, so follow them further into the tail
        r = split3(fr, .02, .25, lv if f < 1.2 else [.01 / 2 ** i for i in range(13)], 8000, rng)
        sl = np.diff(np.log(r)) / np.log(.5)
        log(f"  {name:<32} slopes " + " ".join(f"{x:.2f}" for x in sl) + f"   theory {2/f-1:.2f}   ({time.time()-t0:.0f}s)")
        log.check(abs(sl[-3:].mean() - (2 / f - 1)) < .08, "mean of the last three slopes within 0.08")


def split_pool(f, z0, phi, T, levels, n, rng, nu=.02):
    """One tree, several active investors with constant fractions f and shares z0 of total wealth."""
    f = np.asarray(f, float)
    P, lz, t, out = 1.0, np.tile(np.log(z0), (n, 1)), np.zeros(n), []
    for x in levels:
        Z, tt, hz, ht = lz.copy(), t.copy(), [], []
        while len(tt):
            z = np.exp(Z)
            w = z.sum(1)
            hit = w <= x
            if hit.any():
                hz.append(Z[hit])
                ht.append(tt[hit])
            k = ~hit & (tt < T)
            Z, tt, z, w = Z[k], tt[k], z[k], w[k]
            if not len(tt):
                break
            F = z @ f / w
            lam = SIG * (phi + (1 - phi) / w) / F
            V = lam[:, None] * f - SIG
            e = np.clip(.3 * np.log(w / x), .02, .1)
            dt = np.minimum(e * e / (V * V).max(1), np.minimum(.05, T - tt + 1e-15))
            Z = Z + (V * (lam - SIG)[:, None] - .5 * V * V - nu) * dt[:, None] \
                + V * (np.sqrt(dt) * rng.standard_normal(len(dt)))[:, None]
            s = np.exp(Z).sum(1)
            Z = np.where((s >= 1)[:, None], Z - np.log(np.maximum(s, 1) * 1.000001)[:, None], Z)
            tt = tt + dt
        k = sum(map(len, ht))
        P *= k / n
        out.append(P)
        if k < 30:
            break
        hz, ht = np.concatenate(hz), np.concatenate(ht)
        i = rng.integers(0, k, n)
        lz, t = hz[i], ht[i]
    return np.array(out)


def pool():
    log = Log("pool")
    phi, T, nu, w0 = .6, 10.0, .02, .3
    log("One tree, phi=0.6, nu=2%, active share 0.3 at the start, horizon ten years")
    rng = np.random.default_rng(13)
    lv = .1 / 2.0 ** np.arange(12)

    def bound(g, z0, x):
        d = 2 / g - 1
        C = d * (nu + (1 - g) * SIG ** 2 / g)
        return np.minimum(1, np.exp(C * T) * (x / z0) ** d)

    res = {}
    for name, f, z in (("growth-optimal only", [1.], [.3]),
                       ("1% of wealth at half the bet", [.5, 1.], [.01, .29]),
                       ("10% of wealth at half the bet", [.5, 1.], [.10, .20]),
                       ("fractions 0.5, 1, 1.5", [.5, 1., 1.5], [.1, .1, .1])):
        t0 = time.time()
        r = split_pool(f, z, phi, T, lv, 5000, rng)
        res[name] = r
        sl = np.diff(np.log(r)) / np.log(.5)
        log(f"  {name:<30} ({time.time()-t0:.0f}s)")
        log("     P(min w<=x): " + " ".join(f"{x:.1e}" for x in r))
        log("     slopes:      " + " ".join(f"{x:.2f}" for x in sl))
        if len(f) > 1:
            b = bound(f[0], z[0], lv[:len(r)])
            log(f"     probability / bound at the last three levels: " + " ".join(f"{x:.3f}" for x in (r / b)[-3:]))
            log.check((r <= b * 1.05).all(), "below the bound e^{CT}(x/z0)^d at every level")
    # exact reference for the growth-optimal pool
    ex = []
    for x in lv:
        y, w, up, dn, p = chain(SIG * (1 - phi), nu, 900, logit(x), 9.0)
        G = gen(up, dn)
        G[0] = 0
        v = np.zeros(len(y))
        v[0] = 1
        M = np.linalg.inv(np.eye(len(y)) - T / 400 * G)
        for _ in range(400):
            v = M @ v
        ex.append(np.interp(logit(w0), y, v))
    ex = np.array(ex)
    r = res["growth-optimal only"]
    log("  growth-optimal only, exact:    " + " ".join(f"{x:.1e}" for x in ex))
    log.check(np.abs(r[:9] / ex[:9] - 1).max() < .2, "simulation and exact solution agree within 20% down to x = 4e-4")
    log("Closed-form bound on the expected maximum of 1/w within T years, (2-g)/(2(1-g)) e^{(nu+(1-g) sigma^2/g) T}/z0")
    for g, z0, TT in ((.5, .1, 1), (.5, .01, 10), (.9, .01, 10), (.99, .01, 10)):
        log(f"  g={g:<5} z0={z0:<5} T={TT:<3}: {(2-g)/(2*(1-g))*np.exp((nu+(1-g)*SIG**2/g)*TT)/z0:.1f}")
    a, b = res["1% of wealth at half the bet"], res["10% of wealth at half the bet"]
    with open(OUT / "fig_sec5_pool.dat", "w") as fh:
        fh.write("x GOP One Ten\n")
        for i, x in enumerate(lv):
            fh.write(f"{x:.6e} {ex[i]:.6e} " + " ".join(f"{v[i]:.6e}" if i < len(v) else "nan" for v in (a, b)) + "\n")


def measure():
    log = Log("measure")
    w0, phi, nu, T = .3, 0., .02, 5.
    s = SIG * (1 - phi)
    log("Mean of Z_T V^m_T for the SDF Z of the tree economy, active capital at the fraction f of the GOP")
    log(f"phi={phi}, nu={nu}, w0={w0}, T={T}. The proof of Theorem 5.4(a) says: this is the probability that")
    log("dw = -nu w dt + (1-w) s dB does not reach zero before T, for every f. An SDF that prices the market gives 1.")
    n = 1201
    w = np.linspace(0, 1, n)
    h = w[1]
    v = ((1 - w) * s) ** 2
    up, dn = v / (2 * h * h), v / (2 * h * h) + nu * w / h
    up[0] = dn[0] = up[-1] = 0
    M = np.linalg.inv(np.eye(n) - T / 1000 * gen(up, dn))
    u = np.ones(n)
    u[0] = 0
    for _ in range(1000):
        u = M @ u
    ex = np.interp(w0, w, u)
    log(f"  survival probability (grid): {ex:.4f}")
    rng = np.random.default_rng(21)
    N = 200000
    for f in (1., .7, 1.4):
        lw, lz, t = np.full(N, np.log(w0)), np.zeros(N), np.zeros(N)
        while (k := np.nonzero(t < T)[0]).size:
            a = phi + (1 - phi) * np.exp(-lw[k])
            lam, D = SIG * a / f, SIG * (a - 1)
            d = np.minimum(np.minimum(.02, .004 / np.maximum(lam, D) ** 2), T - t[k] + 1e-15)
            dB = np.sqrt(d) * rng.standard_normal(len(k))
            lz[k] += (SIG - lam) * dB - .5 * (SIG - lam) ** 2 * d
            lw[k] = np.minimum(lw[k] + (D * (lam - SIG) - .5 * D * D - nu) * d + D * dB, -1e-12)
            t[k] += d
        z = np.exp(lz)
        se = z.std() / N ** .5
        log(f"  f={f}: E[Z_T V^m_T] = {z.mean():.4f} (s.e. {se:.4f})")
        log.check(abs(z.mean() - ex) < 3 * se + .002, "equals the survival probability, below one")


PARTS = dict(average=average, clt=clt, peaks=peaks, decay=decay, measure=measure, tails=tails, pool=pool)
if __name__ == "__main__":
    t0 = time.time()
    for k in sys.argv[1:] or PARTS:
        PARTS[k]()
    print(f"{'ALL CHECKS PASSED' if not FAIL else 'FAILED: ' + '; '.join(FAIL)}  ({time.time()-t0:.0f}s)")
    sys.exit(bool(FAIL))
