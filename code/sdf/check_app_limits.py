"""
Numerical checks of return flows and the duration of portfolio limits (Appendix D).

One tree with volatility sigma, growth-optimal active capital with wealth share w, a gap
of volatility s, and money that returns to active capital at the rate h(w) per unit of
passive wealth. Under the growth-optimal deflator, taken as a density as long as w stays
away from zero, dw = (1-w) h(w) dt + s (1-w) dB.

Run one part by name or all of them:

    VECLIB_MAXIMUM_THREADS=1 python3 code/sdf/check_app_limits.py [threshold maxima value example]

    threshold  Proposition D.1: does the share reach zero when h(w) = C/w?
    maxima     Proposition D.2: tail of the running minimum with return flows
    value      Propositions D.3 and D.4: growth lost under a limit against the value of a release
    example    Proposition D.5: decisions with private risk against alternatives

Output: data/sdf/results/app_limits_<part>.txt
"""
import sys
from math import erf, exp, log, pi, sqrt
from pathlib import Path

import numpy as np

OUT = Path(__file__).resolve().parents[2] / "data" / "sdf" / "results"
LINES, FAIL = [], []
SIG, W0 = 0.16, 0.3


def say(s=""):
    print(s, flush=True)
    LINES.append(s)


def check(ok, s):
    say(f"  [{'ok' if ok else 'FAIL'}] {s}")
    if not ok:
        FAIL.append(s)


def N(x):
    return (1 + erf(x / sqrt(2))) / 2


def G(w, v, k):
    """Probability that a Brownian motion with drift k/2 from y = -log(1-w) stays positive up to v."""
    y, r = -log(1 - w), sqrt(v)
    return N((k * v / 2 + y) / r) - exp(-k * y) * N((k * v / 2 - y) / r)


class Share:
    """The share as a birth-death chain in z = log(w/(1-w)) with drift m(w) and volatility s(1-w) of w.
    The lower end is absorbing or, for resolvents, reflecting."""

    def __init__(self, drift, s, low, n=4000, high=9.0):
        z = np.linspace(log(low / (1 - low)), high, n)
        d = z[1] - z[0]
        w = 1 / (1 + np.exp(-z))
        g1, g2 = 1 / (w * (1 - w)), (2 * w - 1) / (w * (1 - w)) ** 2
        v = (s * (1 - w)) ** 2
        m, q = drift(w) * g1 + v * g2 / 2, v * g1 ** 2
        up, dn = q / (2 * d * d) + m / (2 * d), q / (2 * d * d) - m / (2 * d)
        bad = (up < 0) | (dn < 0)
        self.up = np.where(bad, q / (2 * d * d) + np.maximum(m, 0) / d, up)
        self.dn = np.where(bad, q / (2 * d * d) + np.maximum(-m, 0) / d, dn)
        self.up[-1] = 0
        self.w, self.z = w, z

    def solve(self, shift, scale, absorbing):
        """Factor (shift - scale L); returns a function that solves for a right side."""
        up, dn = self.up.copy(), self.dn.copy()
        if absorbing:
            up[0] = dn[0] = 0
        else:
            dn[0] = 0
        a, c, b = -scale * dn, -scale * up, shift + scale * (up + dn)
        n = len(b)
        cp, piv = [0.0] * n, [0.0] * n
        prev = 0.0
        A, B, C = a.tolist(), b.tolist(), c.tolist()
        for i in range(n):
            piv[i] = 1 / (B[i] - A[i] * prev)
            prev = cp[i] = C[i] * piv[i]

        def run(rhs):
            x, last = rhs.tolist(), 0.0
            for i in range(n):
                last = x[i] = (x[i] - A[i] * last) * piv[i]
            for i in range(n - 2, -1, -1):
                last = x[i] = x[i] - cp[i] * last
            return np.array(x)
        return run

    def hit(self, T, start=W0, steps=150):
        """Probability of reaching the lower end before T, implicit steps that grow geometrically, extrapolated."""
        out = []
        for k in (steps, 2 * steps):
            grid = T * ((np.linspace(0, 1, 7)) ** 2)
            v = np.zeros(len(self.w))
            v[0] = 1.0
            for t0, t1 in zip(grid[:-1], grid[1:]):
                run = self.solve(1.0, (t1 - t0) / (k // 6), True)
                for _ in range(k // 6):
                    v = run(v)
            out.append(np.interp(log(start / (1 - start)), self.z, v))
        return 2 * out[1] - out[0]


def threshold():
    say("threshold: h(w) = C/w, gap 16%, start .3, thirty years; probability of reaching x under the auxiliary law")
    s, T, lows = SIG, 30.0, (1e-2, 1e-4, 1e-8, 1e-16)
    say("  2C/s^2      " + "".join(f"x={x:.0e}   " for x in lows) + "   bound of the proof at the last level")
    res = {}
    for q in (0.0, 0.5, 0.9, 1.0, 1.5):
        C = q * s * s / 2
        res[q] = [Share(lambda w: (1 - w) * C / w, s, x, 6000).hit(T) for x in lows]
        # scale function S(x) = -int_x^{1/2} ((1-z)/z)^q dz, S(1) = int_{1/2}^1
        u = np.linspace(log(lows[-1]), log(0.5), 400001)
        z = np.exp(u)
        f = ((1 - z) / z) ** q * z
        cum = np.concatenate([[0], np.cumsum((f[1:] + f[:-1]) / 2 * np.diff(u))])
        S = lambda x: np.interp(log(x), u, cum) - cum[-1]
        z1 = np.linspace(.5, 1, 100001)
        top = float(np.sum(((1 - z1) / z1) ** q) * (z1[1] - z1[0]))
        bound = (top - S(W0)) / -S(lows[-1])
        say(f"  {q:4.1f}        " + "".join(f"{p:.5f}   " for p in res[q]) + f"   {bound:.4f}")
        if q >= 1:
            check(res[q][-1] <= bound + 1e-4, "not above the bound of the proof")
    check(abs(res[0.0][-1] - (1 - G(W0, s * s * T, 1))) < 2e-4, f"C=0: loss {1 - G(W0, s * s * T, 1):.5f} by the closed form")
    check(res[0.5][-1] > .1 and abs(res[0.5][-1] / res[0.5][-2] - 1) < .01, "2C/s^2 = .5: the probability settles at a positive value")
    check(res[1.0][-1] < .55 * res[1.0][-2] and res[1.5][-1] < 1e-3 * res[1.5][-2] + 1e-6, "2C/s^2 >= 1: the probability vanishes, at the critical value like 1/log(1/x)")
    k = 1 + 2 * .03 / s ** 2
    p = Share(lambda w: (1 - w) * .03, s, 1e-9, 6000).hit(T)
    check(abs(p - (1 - G(W0, s * s * T, k))) < 2e-4, f"constant rate of 3%: loss {p:.5f}, closed form {1 - G(W0, s * s * T, k):.5f}")
    for lab, sg in (("6.4%", .064), ("16%", .16)):
        say(f"  critical rate s^2/(2w) per unit of passive wealth, gap {lab}: " + ", ".join(f"w={w:.0%}: {100 * sg ** 2 / 2 / w:.2f}% a year" for w in (.3, .1, .01)))


def maxima():
    say("maxima: probability that w falls to x within ten years under the physical law, start .3, gap 16%")
    s, T, lows = SIG, 10.0, (1e-2, 1e-3, 1e-4, 1e-5)
    cases = [("no return", lambda w: 0 * w, 1.0), ("constant rate of 5%", lambda w: .05 + 0 * w, 1.0),
             ("h = C/w, 2C/s^2 = .5", lambda w: .25 * s * s / w, 1.5)]
    for name, h, r in cases:
        p = [Share(lambda w: s * s * (1 - w) ** 2 / w + (1 - w) * h(w), s, x, 5000).hit(T) for x in lows]
        c = [a / x ** r for a, x in zip(p, lows)]
        say(f"  {name}: probability / x^{r}: " + ", ".join(f"{v:.4f}" for v in c))
        check(c[-1] > 0 and abs(c[-1] / c[-2] - 1) < .02, f"tail exponent {r}, so the expected maximum of 1/w is {'infinite' if r <= 1 else 'finite'}")
    # Proposition D.2(b): confirm drift of w^{-r} is strictly negative everywhere on (0,1) for 1 < r < 1 + 2C/s^2
    w_grid = np.linspace(1e-4, 1 - 1e-4, 5000)
    C_test, r_test = 0.25 * s * s, 1.25
    drift_wr = 0.5 * r_test * s * s * (1 - w_grid) ** 2 * w_grid ** (-r_test - 2) * (r_test - 1 - 2 * C_test / (s * s * (1 - w_grid)))
    check((drift_wr < 0).all(), f"Prop D.2(b): drift of w^(-{r_test}) strictly negative on (0,1), max={drift_wr.max():.2e}")


def value():
    say("value: growth lost under a limit and value of a release, in units of log wealth; gap 6.4%, lapses 2% a year, discount rate 4%")
    s, nu, rho = .064, .02, .04
    pts = np.array([.3, .1, .01, .001])
    say("  growth lost, s^2/(2 w^2) a year: " + ", ".join(f"w={x:.1%}: {100 * s * s / 2 / x ** 2:.1f}%" for x in pts))
    for H in (0.0, .03):
        c = Share(lambda w: s * s * (1 - w) ** 2 / w + (1 - w) * H - nu * w, s, 1e-7, 6000)
        run = c.solve(rho, 1.0, False)
        th = s * (1 / c.w - 1)
        half, full = run(th ** 2 / 2), run((th + s) ** 2 / 2)
        z = np.log(pts / (1 - pts))
        L = np.log(1 / pts) + nu / rho
        a, b = np.interp(z, c.z, half), np.interp(z, c.z, full)
        cap = (np.sqrt(L) + s / sqrt(2 * rho)) ** 2
        say(f"  return at {H:.0%} a year: value of a release " + ", ".join(f"w={x:.1%}: {v:.3f} (bound {u:.3f})" for x, v, u in zip(pts, b, cap)))
        say(f"    value at w=1% in months of the growth lost there: {12 * b[2] / (s * s / 2 / 1e-4):.2f}")
        check((a <= L).all() and (b <= cap).all(), "discounted square of Theta and value of a release below their bounds")
        inc = (b[3] - b[2]) / log(10)
        check(abs(inc - 1) < .1, f"the value rises by {inc:.3f} per unit of log(1/w) in deep troughs")
    say("  effort cost c e^2/2 with c = 10: chosen intensity at most value/c: " + ", ".join(f"w={x:.1%}: {100 * u / 10:.0f}% a year" for x, u in zip(pts, cap)))


def example():
    phi, eta, H, rho = .6, 2 / 3, .03, .04
    s = (1 - phi) * SIG
    say(f"example: nobody's weight is limited; private variance eta sigma^2/w with eta = 2/3, so that 1/(1+eta) = {1 / (1 + eta):.1f}")
    w = np.logspace(-4, -.01, 400)
    a = phi + (1 - phi) / w
    v = eta * SIG ** 2 / w
    x = np.linspace(-3, 3, 60001)
    best = np.array([x[np.argmax(SIG ** 2 * A * x - (SIG ** 2 + V) * x ** 2 / 2)] for A, V in zip(a, v)])
    check(np.abs(best - phi).max() < 2e-4, "the growth-maximizing weight of unverified investors is .6 at every share")
    check(np.abs(w * a + (1 - w) * phi - 1).max() < 1e-12, "the stock market clears")
    g = SIG ** 2 * a ** 2 / 2 - (SIG ** 2 * a * phi - (SIG ** 2 + v) * phi ** 2 / 2)
    check(np.abs(g / (SIG ** 2 * a * (a - phi) / 2) - 1).max() < 1e-9 and (g > 0).all(), "verification always raises growth, by sigma^2 a (a - phi)/2")
    say("  private volatility of wealth: " + ", ".join(f"w={u:.0%}: {100 * phi * SIG * sqrt(eta / u):.1f}%" for u in (.3, .1, .01)))
    # simulation: log wealth of unverified investors for several weights, and time spent verified for several intensities
    rng = np.random.default_rng(4)
    M, T, h = 60000, 10.0, .004
    n = int(T / h)
    lw, t = np.full(M, log(W0)), 0.0
    rules = {"0.6": lambda A: phi + 0 * A, "0.4": lambda A: .4 + 0 * A, "0.8": lambda A: .8 + 0 * A, "1": lambda A: 1 + 0 * A, "a/2": lambda A: A / 2}
    lv = {k: np.zeros(M) for k in rules}
    gain = {e: np.zeros(M) for e in (0.0, .015, .03)}
    ver = {e: np.zeros(M) for e in gain}
    market = np.zeros(M)
    for i in range(n):
        W = np.exp(lw)
        A = phi + (1 - phi) / W
        th = s * (1 / W - 1)
        dB, dZ = sqrt(h) * rng.standard_normal((2, M))
        for k, f in rules.items():
            q = f(A)
            tot = SIG ** 2 * (1 + eta / W)
            lv[k] += (SIG ** 2 * A * q - tot * q * q / 2) * h + q * SIG * dB + q * SIG * np.sqrt(eta / W) * dZ
        G_ = SIG ** 2 * A * (A - phi) / 2
        for e in gain:
            gain[e] += exp(-rho * i * h) * ver[e] * G_ * h
            ver[e] += (e * (1 - ver[e]) - .02 * ver[e]) * h
        lw = np.minimum(lw + (th * th / 2 - .02 + H * (1 / W - 1)) * h + th * dB, -1e-9)
    for k in rules:
        if k != "0.6":
            d = lv[k] - lv["0.6"]
            z = d.mean() / (d.std() / sqrt(M))
            check(z < -3, f"unverified, weight {k}: mean log wealth after ten years {d.mean():+.4f} against the weight .6 (z = {z:.0f})")
    m = [gain[e].mean() for e in gain]
    check(m[0] < m[1] < m[2], "discounted growth from verification rises with the intensity: " + ", ".join(f"e={e:.1%}: {v:.4f}" for e, v in zip(gain, m)))
    k = 1 + 2 * H / s ** 2
    say(f"  value of the market without lapses, w_0 = .3, return at 3%: " + ", ".join(f"T={T}: {100 * G(W0, s * s * T, k):.2f}%" for T in (10, 30)))


if __name__ == "__main__":
    parts = {f.__name__: f for f in (threshold, maxima, value, example)}
    for name in sys.argv[1:] or parts:
        LINES.clear()
        parts[name]()
        (OUT / f"app_limits_{name}.txt").write_text("\n".join(LINES) + "\n")
    print("all checks passed" if not FAIL else f"{len(FAIL)} FAILED")
    raise SystemExit(bool(FAIL))
