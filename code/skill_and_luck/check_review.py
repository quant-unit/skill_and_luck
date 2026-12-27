"""Numbers for the review "Skill and Luck in Financial Portfolios" that are ours and not quoted from a study.

R1  how long a track record must be, by information ratio (Figure 1, Appendix B.1)
R2  how far an estimated alpha should be shrunk (Fama and French 2010 inputs; Appendix B.1)
R3  rank persistence without skill: Bhootra et al. (2015) against funds that differ only in risk (Figure 4, Appendix B.3)
R4  Cornell (2009): skill share after removing luck, and what survivorship can do to it (Appendix B.2)
R5  Benhamou et al. (2019): autocorrelation adjustment, false alarms with the published thresholds (Table 3, Appendix B.4)
R6  Gao et al. (2026): column sums of their Table 3, Panel A
R7  published shares of skilled funds (Figure 2), quoted, with sources
R8  Pluchino et al. (2018): population share of the highly talented

Python 3.11 + NumPy. Run from the top folder: python3 code/skill_and_luck/check_review.py   (about 5 seconds)
Output: data/skill_and_luck/results/review_checks.txt and fig_*.dat
"""
import math
import os
from statistics import NormalDist

import numpy as np

RES = os.path.join("data", "skill_and_luck", "results")
LINES = []
Z = NormalDist().inv_cdf
PHI = NormalDist().cdf


def log(s=""):
    print(s)
    LINES.append(s)


def write_dat(name, header, rows):
    with open(os.path.join(RES, name), "w") as fh:
        fh.write(" ".join(header) + "\n")
        for r in rows:
            fh.write(" ".join(x if isinstance(x, str) else f"{x:.5g}" for x in r) + "\n")


# ---------------------------------------------------------------- R1
def r1():
    """t-statistic of alpha after T years is about N(IR sqrt(T), 1)."""
    years = lambda ir, a, b: ((Z(1 - a) + (Z(b) if b != 0.5 else 0.0)) / ir) ** 2
    log("R1  years of track record needed")
    log("    IR     expected t = 2   80% power, one fund   80% power, best of 1,000 funds (5%/1000)")
    for ir in (0.25, 0.5, 0.75, 1.0, 1.5):
        log(f"    {ir:<5}  {4 / ir**2:10.1f}   {years(ir, .05, .8):14.1f}   {years(ir, .05 / 1000, .8):20.1f}")
    log("    power of a one-sided 5% test: " + ", ".join(
        f"IR {ir} after {T} years {1 - PHI(Z(.95) - ir * math.sqrt(T)):.0%}" for ir, T in ((.5, 5), (.5, 10), (1., 5))))
    # check of the approximation with monthly returns and an estimated volatility
    rng = np.random.default_rng(11)
    ir, T = 0.5, 25
    x = rng.standard_normal((40000, 12 * T)) + ir / math.sqrt(12)
    t = x.mean(1) / x.std(1, ddof=1) * math.sqrt(12 * T)
    log(f"    simulated monthly returns, IR 0.5, {T} years: power {np.mean(t > 1.65):.3f} "
        f"(formula {1 - PHI(1.645 - ir * math.sqrt(T)):.3f})")
    log(f"    1,000 funds without skill: {1000 / 2**5:.0f} beat the median five years in a row; "
        f"average best t-statistic {rng.standard_normal((4000, 1000)).max(1).mean():.2f}")
    g = np.exp(np.linspace(math.log(0.2), math.log(1.5), 60))
    write_dat("fig_track_record.dat", ["IR", "T2", "One", "Best"],
              [(ir, 4 / ir**2, years(ir, .05, .8), years(ir, .05 / 1000, .8)) for ir in g])


# ---------------------------------------------------------------- R2
def r2():
    s, se = 1.25, 3.4
    w = s**2 / (s**2 + se**2)
    log(f"\nR2  true alpha SD {s}%, standard error {se}% per year: weight on the estimate {w:.3f}; "
        f"an estimated alpha of 5% implies {5 * w:.2f}%")


# ---------------------------------------------------------------- R3
N, T = 981, 15
PUB = {0.25: (0.245, 220.46), 0.50: (0.064, 16.40), 0.75: (0.262, 121.82)}
GRID = np.arange(0, 0.601, 0.005)


def gbd(p, th):
    """Number of successes in T years if P(success | r of k so far) = (1-th) p + th r/k (their Eq. 1)."""
    f = np.zeros(T + 1)
    f[0], f[1] = 1 - p, p
    r = np.arange(T + 1)
    for k in range(1, T):
        q = np.clip((1 - th) * p + th * r / k, 0, 1)
        g = f * (1 - q)
        g[1:] += f[:-1] * q[:-1]
        f = g
    return f


def ranges(p):
    """Ten ranges of equal binomial probability; an outcome on a border is split in proportion."""
    c = np.concatenate([[0], np.cumsum(gbd(p, 0.0))])
    edge = np.linspace(0, 1, 11)
    W = np.zeros((10, T + 1))
    for j in range(T + 1):
        for i in range(10):
            W[i, j] = max(0.0, min(edge[i + 1], c[j + 1]) - max(edge[i], c[j])) / (c[j + 1] - c[j])
    return W


WR = {p: ranges(p) for p in PUB}
EXP = {p: np.array([WR[p] @ gbd(p, th) for th in GRID]) * N for p in PUB}


def fit(success, p):
    """theta by minimum chi-square, as they describe; chi-square of the binomial and of the fitted distribution."""
    obs = WR[p] @ np.bincount(success, minlength=T + 1)
    chi = ((obs - EXP[p])**2 / EXP[p]).sum(1)
    return GRID[chi.argmin()], chi[0], chi.min()


def r3():
    rng = np.random.default_rng(3)
    lo, mid, hi = (math.sqrt(2 * math.log(x)) for x in (2.05 / 1.85, 2.1 / 1.8, 2.15 / 1.75))
    cc = math.sqrt(math.log(1 + (3.23 / 6.72)**2))
    cc2 = math.sqrt(2 * math.log(6.72 / 6.13))
    log("\nR3  rank persistence, 981 funds, 15 years, nobody has skill, 200 simulated samples each")
    log(f"    spread of risk (SD of log tracking error): Crane and Crotty active funds {cc:.2f} from mean and SD, "
        f"{cc2:.2f} from mean and median; Barras et al. reply {mid:.2f} (rounding: {lo:.2f} to {hi:.2f})")
    log("    published               theta: top 25% 0.245, top 50% 0.064, avoid bottom 25% 0.262; "
        "chi2 220, 16, 122; after the fit 11, 7, 5")
    implied = [((EXP[p][g] - EXP[p][0])**2 / EXP[p][0]).sum() for p, g in ((.25, 49), (.50, 13), (.75, 52))]
    log("    chi2 that our ten ranges give at the published theta: " + ", ".join(f"{x:.0f}" for x in implied)
        + " (the first published value is twice as large, so their ranges differ from ours; compare theta, not chi2)")
    rows = [("published", *(x for p in PUB for x in (PUB[p][0], 0, 0)))]
    cases = [("same risk", 0.0, None), ("risk spread 0.43", cc2, None), ("risk spread 0.46", cc, None),
             ("risk spread 0.56", mid, None), ("0.46, fat tails t(5)", cc, 5), ("0.46, ranked by t-stat", cc, "t")]
    for name, s, kind in cases:
        th, ch, cf = np.zeros((3, 200, 3))
        for m in range(200):
            sig = np.exp(s * rng.standard_normal(N))[:, None]
            if kind == 5:      # twelve fat-tailed months behind every annual alpha
                a = sig * rng.standard_t(5, (N, T, 12)).mean(2)
            elif kind == "t":  # studentized with 7 degrees of freedom
                a = rng.standard_normal((N, T)) / np.sqrt(rng.chisquare(7, (N, T)) / 7)
            else:
                a = sig * rng.standard_normal((N, T))
            u = (a.argsort(0).argsort(0) + 0.5) / N
            for j, p in enumerate(PUB):
                th[m, j], ch[m, j], cf[m, j] = fit((u > 1 - p).sum(1), p)
        q = np.percentile(th, [5, 95], axis=0)
        log(f"    {name:<23} theta {th[:, 0].mean():.3f} [{q[0, 0]:.3f}, {q[1, 0]:.3f}], "
            f"{th[:, 1].mean():.3f} [{q[0, 1]:.3f}, {q[1, 1]:.3f}], {th[:, 2].mean():.3f} [{q[0, 2]:.3f}, {q[1, 2]:.3f}]; "
            f"chi2 {ch[:, 0].mean():.0f}, {ch[:, 1].mean():.0f}, {ch[:, 2].mean():.0f}; "
            f"chi2 after the fit {cf[:, 0].mean():.0f}, {cf[:, 1].mean():.0f}, {cf[:, 2].mean():.0f}")
        mean = th.mean(0)
        rows.append((name.replace(" ", "_").replace(",", ""),
                     *(x for j in range(3) for x in (mean[j], mean[j] - q[0, j], q[1, j] - mean[j]))))
    # one line per rank test, one column per case; m and p are the distances to the 5% and 95% points
    keep = {"published": "Pub", "same_risk": "Same", "risk_spread_0.46": "Risk"}
    cols = [r for r in rows if r[0] in keep]
    write_dat("fig_rank_persistence.dat", ["X"] + [keep[r[0]] + e for r in cols for e in ("", "m", "p")],
              [(j + 1, *(x for r in cols for x in r[1 + 3 * j:4 + 3 * j])) for j in range(3)])


# ---------------------------------------------------------------- R4
def r4():
    sp, s15, n = 5.47, 1.57, 15
    v = (s15**2 - sp**2 / n) * n / (n - 1)
    log(f"\nR4  Cornell: published skill share {s15**2 / sp**2:.3f}; luck removed {v / sp**2:.3f} (skill SD {math.sqrt(v):.2f}%)")
    z = np.sort(np.random.default_rng(4).standard_normal(1_000_000))
    for keep in (0.9, 2 / 3, 1 / 3):
        ratio = z[int((1 - keep) * z.size):].std()     # spread of survivors relative to all funds
        w = ((s15 / ratio)**2 - sp**2 / n) * n / (n - 1)
        log(f"    only the best {keep:.0%} by 15-year return survive: spread of survivors is {ratio:.2f} of the full spread, "
            f"skill share {w / sp**2:.3f}")
    log(f"    cross-check with Fama and French: (1.25 / 5.47)^2 = {(1.25 / 5.47)**2:.3f}")


# ---------------------------------------------------------------- R5
def delta(r, q=252):
    return math.sqrt(1 + 2 * r / (1 - r) * (1 - (1 - r**q) / (q * (1 - r)))) if r else 1.0


def r5():
    rng = np.random.default_rng(5)
    base = Z(0.95) / math.sqrt(500 / 252)
    log("\nR5  Benhamou et al.: annualized Sharpe ratio needed over 500 days, one-sided 5%")
    for r in (0.9, 0.2, 0.0, -0.2, -0.9):
        pub, right = base / delta(r), base * delta(r)
        x = np.zeros((20000, 700))
        e = rng.standard_normal(x.shape)
        for t in range(1, 700):
            x[:, t] = r * x[:, t - 1] + e[:, t]
        x = x[:, 200:]
        sr = x.mean(1) / x.std(1) * math.sqrt(252)
        log(f"    rho {r:+.1f}: delta {delta(r):.3f}; as published {pub:.2f}, corrected {right:.2f}; "
            f"managers without skill who pass: published {np.mean(sr > pub):.1%}, corrected {np.mean(sr > right):.1%}")


# ---------------------------------------------------------------- R6
def r6():
    a = (1.01, 7.99, 12.29, 15.17, 17.75)
    b = (98.89, 96.42, 94.64, 93.26, 91.85)
    c = (0.09, -0.04, -0.17, -0.06, 0.22)
    log("\nR6  Gao et al. Table 3, Panel A, sum of the three shares at 1, 12, 24, 36, 60 months: "
        + ", ".join(f"{x + y + z:.2f}" for x, y, z in zip(a, b, c)))


# ---------------------------------------------------------------- R7
def r7():
    rows = [  # share in percent, source
        (0.6, "Barras et al. 2010, Table II: skilled after expenses, 1975-2006"),
        (9.6, "Barras et al. 2010: skilled before expenses, 1975-2006"),
        (8.6, "Crane and Crotty 2018, Table 4 Panel B: active funds, gross, Carhart, 1995-2013"),
        (21.3, "Crane and Crotty 2018, Table 4 Panel B: index funds, same test"),
        (10.7, "Crane and Crotty 2018, Table 4 Panel D: active funds, index-based benchmark"),
        (29.1, "Crane and Crotty 2018, Table 4 Panel D: index funds, index-based benchmark"),
        (37.1, "Barras et al. 2022: positive net alpha, 1975-2019"),
        (60.0, "Barras et al. 2022: positive value added"),
        (83.1, "Barras et al. 2022: positive first-dollar alpha"),
    ]
    log("\nR7  published shares of skilled funds (quoted, percent)")
    for v, s in rows:
        log(f"    {v:5.1f}  {s}")
    pick = [r for r in rows if "Panel D" not in r[1]]
    write_dat("fig_skilled_share.dat", ["Row", "Active", "Index"],
              [(len(pick) - i, *(("nan", v) if "index funds" in t else (v, "nan"))) for i, (v, t) in enumerate(pick)])


# ---------------------------------------------------------------- R8
def r8():
    log(f"\nR8  talent N(0.6, 0.1): {1 - PHI((0.8 - 0.6) / 0.1):.1%} of agents have talent above 0.8; they finish first in 3% of runs")


if __name__ == "__main__":
    os.makedirs(RES, exist_ok=True)
    for f in (r1, r2, r3, r4, r5, r6, r7, r8):
        f()
    with open(os.path.join(RES, "review_checks.txt"), "w") as fh:
        fh.write("\n".join(LINES) + "\n")
