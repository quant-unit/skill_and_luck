#!/usr/bin/env python3
"""
Stage 2 of the Dou-Goldstein-Ji (2025) conjecture: repeated Kyle game with imperfect public monitoring
(Green-Porter 1984), in prop:kyle_mono's signal structure (drafted 2026-12-18, LOG entry 17; not in the tex).

Question. Stage 1 (check_kyle_collusion.py) found two opposing effects of signal correlation rho_y:
  incentives: the critical discount factor delta* = 1 - 1/(x^2 + x + 1) rises with rho_y (harder);
  monitoring: rivals' unpredictable orders, which hide a deviation, shrink as rho_y -> 1 (easier).
Which effect wins once monitoring is noisy?

Game.
  - Infinitely repeated (Holden-Subrahmanyam 1992: with a known last period, stage Nash every period is
    the unique outcome). Discount factor delta per period.
  - Each period: fresh s_t, c_t, eps_jt, u_t; manager j sees y_jt = s_t + c_t + eps_jt and trades
    q_jt = beta y_jt; competitive market maker sets P_t = lambda Q_t. The value s_t is revealed at the end
    of the period. The market maker knows the phase (it is public) and prices it correctly.
  - Collusive phase: all trade beta in [beta_C, beta_K] at lambda(beta). Punishment phase: Nash for T periods
    (T = inf allowed), then back. Restriction: Nash reversion, not optimal stick-and-carrot penal codes
    (Abreu-Pearce-Stacchetti 1986), so the results are a lower bound on sustainable collusion.
  - Public trigger: with anchor A_t and residual R_t = Q_t - N beta A_t, punish iff R_t A_t > kappa.
    R_t A_t is the score statistic for a rise in beta ("order flow ran ahead of the anchor").
    Monitoring regimes (what colluders observe in common at period end):
      P (price and value):              A_t = s_t;          on-path noise in R: beta^2 (N^2 s_c^2 + N s_e^2) + s_u^2
      M (price, value, model output):   A_t = s_t + c_t;    on-path noise in R: beta^2 N s_e^2 + s_u^2
    M fits a shared model whose output anyone can reproduce after the fact; P fits models whose common
    error cannot be observed. With independent errors (s_c = 0) the two coincide. Triggers that use each
    colluder's private signal would make monitoring private (no common trigger); not modelled.
  - A deviator's one-period gain against beta at lambda(beta) is weighed against the rise in trigger
    probability (one-shot deviation principle, all beta' on a grid, both directions).
  - The planner picks (beta, kappa, T) to maximise the collusive value V.

Range. Kyle orders hide in noise trading, so one round barely reveals a deviator: nothing is sustainable
for 1 - delta >= 1e-4 per round. Results are reported for 1 - delta = 1e-4 ... 1e-8 per trading round.

Outputs. g = ((1 - delta) V - pi_N) / (pi_C - pi_N): share of the full-collusion gain captured, net of
punishment episodes. Benchmark: perfect monitoring (grim trigger, partial collusion allowed).
Scale: sigma_u drops out (managers scale orders to noise trading), so noise-trading volume alone does
not make monitoring harder in this model; asserted below.

Output: data/superintelligence/results/kyle_greenporter.txt
NumPy only. Fixed seed.
"""

from __future__ import annotations

import math
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
OUT_DIR = ROOT / "data" / "superintelligence" / "results"
OUT_DIR.mkdir(parents=True, exist_ok=True)

LINES: list[str] = []
INF = 10**9
TS = (1, 2, 3, 5, 8, 13, 21, 34, 55, 100, 200, INF)
OMEGAS = (1e-4, 1e-5, 1e-6, 1e-7, 1e-8)  # 1 - delta per trading round
NS = (2, 5, 9)
CASES = (  # label, sigma_c^2, sigma_eps^2  (sigma_s^2 = 1), as in check_kyle_collusion.py
    ("independent errors", 0.0, 1.0),
    ("distinct models (rho = 0.5)", 0.125, 0.135),
    ("shared model", 0.25, 0.01),
    ("identical information", 0.0, 0.0),
)


def log(msg: str = "") -> None:
    LINES.append(msg)
    print(msg)


def erfc(x: np.ndarray) -> np.ndarray:
    """Vectorised erfc, Numerical Recipes 'erfcc' (fractional error < 1.2e-7)."""
    z = np.abs(x)
    t = 1.0 / (1.0 + 0.5 * z)
    poly = -z * z - 1.26551223 + t * (1.00002368 + t * (0.37409196 + t * (0.09678418 + t * (
        -0.18628806 + t * (0.27886807 + t * (-1.13520398 + t * (1.48851587 + t * (
            -0.82215223 + t * 0.17087277))))))))
    r = t * np.exp(poly)
    return np.where(x >= 0, r, 2.0 - r)


def norm_sf(x: np.ndarray) -> np.ndarray:
    return 0.5 * erfc(x / math.sqrt(2.0))


class Market:
    def __init__(self, N: int, sc2: float, se2: float, su2: float = 1.0):
        self.N, self.sc2, self.se2, self.su2 = N, sc2, se2, su2
        self.vy = 1.0 + sc2 + se2
        self.a = 1.0 / self.vy
        self.ry = (1.0 + sc2) / self.vy
        self.R = 1.0 + (N - 1) * self.ry
        self.D = 2.0 + (N - 1) * self.ry
        su = math.sqrt(su2)
        self.beta_C = su / math.sqrt(self.vy * N * self.R)
        self.beta_K = su / math.sqrt(self.vy * N)
        self.pi_N = self.profit(self.beta_K, self.beta_K)
        self.pi_C = self.profit(self.beta_C, self.beta_C)

    def lam(self, beta: float) -> float:
        N, vy = self.N, self.vy
        return N * beta * self.a * vy / (N * beta * beta * vy * self.R + self.su2)

    def profit(self, b_own, b_oth: float, lam: float | None = None):
        lam = self.lam(b_oth) if lam is None else lam
        return self.vy * (b_own * self.a - lam * b_own * b_own - lam * b_own * b_oth * (self.N - 1) * self.ry)

    def r2(self, beta: float) -> float:
        return self.N * self.lam(beta) * beta  # sigma_s = 1

    def iota(self, beta: float) -> float:
        return (self.profit(beta, beta) - self.pi_N) / (self.pi_C - self.pi_N)

    def monitor(self, regime: str, beta: float, b_dev: np.ndarray) -> tuple[float, np.ndarray, float]:
        """Anchor sd, residual variance under deviation (per b_dev), on-path residual variance."""
        N, sc2, se2, su2 = self.N, self.sc2, self.se2, self.su2
        d = b_dev - beta
        if regime == "P":
            sA = 1.0
            v_dev = (N * beta + d) ** 2 * sc2 + (N - 1) * beta ** 2 * se2 + b_dev ** 2 * se2 + su2
        else:
            sA = math.sqrt(1.0 + sc2)
            v_dev = (N - 1) * beta ** 2 * se2 + b_dev ** 2 * se2 + su2
        v0 = (N * beta) ** 2 * sc2 + N * beta ** 2 * se2 + su2 if regime == "P" else N * beta ** 2 * se2 + su2
        return sA, v_dev, v0


Z = np.linspace(1e-6, 8.0, 601)
WZ = 2.0 * np.exp(-0.5 * Z * Z) / math.sqrt(2.0 * math.pi)


def trig_prob(k: np.ndarray, d: np.ndarray, sA: float, v_dev: np.ndarray, v0: float,
              z: np.ndarray = Z, wz: np.ndarray = WZ) -> np.ndarray:
    """P(R A > k sqrt(v0) sA) for shift d (array over b_dev); returns [len(k), len(d)]."""
    kap = k[:, None, None] * math.sqrt(v0) * sA
    arg = (kap / (sA * z[None, None, :]) - d[None, :, None] * sA * z[None, None, :]) / np.sqrt(v_dev)[None, :, None]
    return np.trapezoid(norm_sf(arg) * wz, z, axis=2)


def value(pi: float, pi_N: float, p0: float, delta: float, T: int) -> float:
    dT = 0.0 if T >= INF else delta ** T
    return (pi + p0 * delta * (1.0 - dT) / (1.0 - delta) * pi_N) / (1.0 - delta * (1.0 - p0) - p0 * delta * dT)


def foc_parts(mk: Market, regime: str, beta: float, ks: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """On-path trigger probability p0(k) and its slope dp/dbeta' at beta' = beta (central difference)."""
    eps = 1e-6 * beta
    bd = np.array([beta - eps, beta, beta + eps])
    sA, v_dev, v0 = mk.monitor(regime, beta, bd)
    p = trig_prob(ks, bd - beta, sA, v_dev, v0)
    return p[:, 1], (p[:, 2] - p[:, 0]) / (2 * eps)


def scheme_L(mk: Market, pi: float, p0, delta: float, T: int):
    V = value(pi, mk.pi_N, p0, delta, T)
    dT = 0.0 if T >= INF else delta ** T
    return V, delta * (1.0 - dT) * (V - mk.pi_N / (1.0 - delta))


def best_noisy(mk: Market, regime: str, delta: float, betas: np.ndarray) -> dict:
    """Green-Porter equilibrium: beta must be the deviator's own optimum given the trigger scheme.
    For each (beta, T), solve the first-order condition  dpi/dbeta' = (dp/dbeta') L  for the threshold k,
    then check global optimality over beta' (both directions)."""
    best = dict(g=0.0, beta=mk.beta_K, k=float("nan"), T=0, p0=0.0, V=mk.pi_N / (1 - delta))
    ks = np.linspace(0.0, 20.0, 2001)
    b_dev = np.linspace(0.0, 2.5 * mk.beta_K, 401)
    for beta in betas:
        lam = mk.lam(beta)
        pi = mk.profit(beta, beta)
        if pi <= best["V"] * (1 - delta) + 1e-15:
            continue
        gprime = mk.vy * (mk.a - lam * beta * mk.D)  # marginal one-period gain at beta' = beta
        p0s, dps = foc_parts(mk, regime, beta, ks)
        for T in TS:
            V, L = scheme_L(mk, pi, p0s, delta, T)
            F = gprime - dps * L
            for i in np.nonzero(np.sign(F[:-1]) * np.sign(F[1:]) < 0)[0]:
                lo, hi = ks[i], ks[i + 1]
                flo = F[i]
                for _ in range(50):
                    mid = 0.5 * (lo + hi)
                    p0m, dpm = foc_parts(mk, regime, beta, np.array([mid]))
                    fm = gprime - dpm[0] * scheme_L(mk, pi, p0m[0], delta, T)[1]
                    if np.sign(fm) == np.sign(flo):
                        lo, flo = mid, fm
                    else:
                        hi = mid
                k = 0.5 * (lo + hi)
                p0k = float(foc_parts(mk, regime, beta, np.array([k]))[0][0])
                Vk, Lk = scheme_L(mk, pi, p0k, delta, T)
                if Vk <= best["V"] or Lk <= 0:
                    continue
                gain = mk.profit(b_dev, beta, lam) - pi
                sA, v_dev, v0 = mk.monitor(regime, beta, b_dev)
                pk = trig_prob(np.array([k]), b_dev - beta, sA, v_dev, v0)[0]
                if np.all(gain - (pk - p0k) * Lk <= 1e-9 * mk.pi_C):
                    best = dict(g=((1 - delta) * Vk - mk.pi_N) / (mk.pi_C - mk.pi_N), beta=float(beta),
                                k=float(k), T=T, p0=p0k, V=Vk)
    return best


def solve_noisy(mk: Market, regime: str, delta: float) -> dict:
    betas = np.linspace(mk.beta_C, mk.beta_K, 61)[:-1]
    b = best_noisy(mk, regime, delta, betas)
    if b["T"] == 0:
        return b
    db = betas[1] - betas[0]
    fine = np.clip(np.linspace(b["beta"] - db, b["beta"] + db, 21), mk.beta_C, mk.beta_K * (1 - 1e-9))
    b2 = best_noisy(mk, regime, delta, np.unique(fine))
    return b2 if b2["V"] >= b["V"] else b


def solve_perfect(mk: Market, delta: float) -> float:
    """Most collusive beta sustainable with grim trigger under perfect monitoring; returns g."""
    for beta in np.linspace(mk.beta_C, mk.beta_K, 4001):
        lam = mk.lam(beta)
        bd = (mk.a - lam * beta * (mk.N - 1) * mk.ry) / (2 * lam)
        pi = mk.profit(beta, beta)
        if mk.profit(bd, beta, lam) - pi <= delta / (1 - delta) * (pi - mk.pi_N) + 1e-15:
            return mk.iota(beta)
    return 0.0


def checks(rng: np.random.Generator) -> None:
    log("Checks")
    x = np.linspace(-6, 6, 2001)
    ref = np.array([math.erfc(v) for v in x])
    assert np.max(np.abs(erfc(x) / ref - 1.0)) < 2e-7
    mk = Market(5, 0.125, 0.135)
    # quadrature accuracy
    for regime in ("P", "M"):
        beta = 0.5 * (mk.beta_C + mk.beta_K)
        bd = np.array([beta, 1.3 * beta, 0.8 * beta])
        sA, v_dev, v0 = mk.monitor(regime, beta, bd)
        ks = np.array([0.5, 2.0])
        zf = np.linspace(1e-6, 9.0, 6001)
        wf = 2.0 * np.exp(-0.5 * zf * zf) / math.sqrt(2.0 * math.pi)
        assert np.max(np.abs(trig_prob(ks, bd - beta, sA, v_dev, v0) - trig_prob(ks, bd - beta, sA, v_dev, v0, zf, wf))) < 2e-5
    # deep-tail accuracy (thresholds used at delta near 1): p0 and dp/p0 vs a finer, longer grid
    for regime in ("P", "M"):
        beta = 0.9 * mk.beta_K + 0.1 * mk.beta_C
        ks = np.array([8.0, 12.0, 16.0, 20.0])
        zf = np.linspace(1e-6, 10.0, 8001)
        wf = 2.0 * np.exp(-0.5 * zf * zf) / math.sqrt(2.0 * math.pi)
        eps = 1e-6 * beta
        bd = np.array([beta - eps, beta, beta + eps])
        sA, v_dev, v0 = mk.monitor(regime, beta, bd)
        pc = trig_prob(ks, bd - beta, sA, v_dev, v0)
        pf = trig_prob(ks, bd - beta, sA, v_dev, v0, zf, wf)
        assert np.max(np.abs(pc[:, 1] / pf[:, 1] - 1.0)) < 1e-3
        rc = (pc[:, 2] - pc[:, 0]) / pc[:, 1]
        rf = (pf[:, 2] - pf[:, 0]) / pf[:, 1]
        assert np.max(np.abs(rc / rf - 1.0)) < 1e-3
    log("  erfc vs math.erfc (rel. error < 2e-7); trigger quadrature vs a 10x finer grid (< 2e-5);")
    log("  deep tails (k = 8..20): p0 and dp/p0 within 0.1% of a finer, longer grid.")
    # Monte Carlo trigger probabilities, both regimes
    reps = 1_000_000
    for regime in ("P", "M"):
        beta = 0.6 * mk.beta_C + 0.4 * mk.beta_K
        for bdev, k in ((beta, 1.0), (1.5 * beta, 1.0), (0.7 * beta, 0.3)):
            s = rng.standard_normal(reps)
            c = rng.standard_normal(reps) * math.sqrt(mk.sc2)
            e = rng.standard_normal((reps, mk.N)) * math.sqrt(mk.se2)
            u = rng.standard_normal(reps) * math.sqrt(mk.su2)
            y = (s + c)[:, None] + e
            Q = beta * y[:, 1:].sum(axis=1) + bdev * y[:, 0] + u
            A = s if regime == "P" else s + c
            sA, v_dev, v0 = mk.monitor(regime, beta, np.array([bdev]))
            S = (Q - mk.N * beta * A) * A
            mc = float(np.mean(S > k * math.sqrt(v0) * sA))
            ex = float(trig_prob(np.array([k]), np.array([bdev - beta]), sA, v_dev, v0)[0, 0])
            se = math.sqrt(ex * (1 - ex) / reps)
            assert abs(mc - ex) < 4.5 * se, (regime, bdev, k, mc, ex)
            log(f"  regime {regime}, beta'/beta = {bdev / beta:.1f}, k = {k}: trigger prob exact {ex:.4f}, "
                f"Monte Carlo {mc:.4f} (1,000,000 draws)")
    # value recursion vs simulated phase chain
    pi, pN, p0, delta, T = 0.12, 0.10, 0.07, 0.9, 5
    V = value(pi, pN, p0, delta, T)
    paths, H = 20_000, 250
    state = np.zeros(paths, dtype=int)  # 0 collusive, >0 punishment periods left
    disc = np.zeros(paths)
    for t in range(H):
        coll = state == 0
        disc += delta ** t * np.where(coll, pi, pN)
        trig = coll & (rng.random(paths) < p0)
        state = np.where(coll, np.where(trig, T, 0), state - 1)
    se = float(np.std(disc)) / math.sqrt(paths)
    assert abs(float(np.mean(disc)) - V) < 4.5 * se + delta ** H * pi / (1 - delta)
    log(f"  value recursion {V:.4f} vs simulated phase chain {np.mean(disc):.4f} (20,000 paths)")
    # sigma_u invariance
    g1 = solve_noisy(Market(5, 0.25, 0.01, 1.0), "M", 1 - 1e-6)["g"]
    g4 = solve_noisy(Market(5, 0.25, 0.01, 4.0), "M", 1 - 1e-6)["g"]
    assert abs(g1 - g4) < 1e-6 and g1 > 0, (g1, g4)
    log(f"  sigma_u invariance: g = {g1:.4f} at sigma_u^2 = 1 and {g4:.4f} at sigma_u^2 = 4.")
    # perfect monitoring reproduces stage 1 delta*
    for N in NS:
        m2 = Market(N, 0.25, 0.01)
        xx = m2.D / (2 * math.sqrt(m2.R))
        dstar = 1 - 1 / (xx * xx + xx + 1)
        assert solve_perfect(m2, dstar + 1e-4) == 1.0 and solve_perfect(m2, dstar - 0.01) < 1.0
    log("  perfect-monitoring benchmark reaches full collusion exactly at stage 1's delta*.")
    # closed forms of the decomposition (table C)
    for _, sc2, se2 in CASES:
        for N in NS:
            m3 = Market(N, sc2, se2)
            m = (N - 1) * m3.ry
            for regime in ("P", "M"):
                gam, det, ns = decomposition(m3, regime)
                assert abs(gam / (2 + 4 / m) - 1) < 1e-3, (N, sc2, gam)
                if regime == "M":
                    det_cf = math.sqrt((1 + sc2) / (N * (m3.vy + se2)))
                    ns_cf = se2 / (m3.vy + se2)
                else:
                    det_cf = 1 / math.sqrt(N * (m3.vy + N * sc2 + se2))
                    ns_cf = (N * sc2 + se2) / (m3.vy + N * sc2 + se2)
                assert abs(det / det_cf - 1) < 1e-12 and abs(ns - ns_cf) < 1e-12
    log("  table C closed forms: temptation per rent = 2 + 4/m, m = (N-1) rho_y;")
    log("    detectability M = sqrt((1 + s_c^2) / (N (s_y^2 + s_e^2))), P = 1 / sqrt(N (s_y^2 + N s_c^2 + s_e^2)).")
    log("")


def decomposition(mk: Market, regime: str) -> tuple[float, float, float]:
    """Near Nash: marginal temptation per unit rent, detectability of a unit deviation, noise share."""
    beta = mk.beta_K - 1e-4 * (mk.beta_K - mk.beta_C)
    lam = mk.lam(beta)
    gamma = mk.vy * (mk.a - lam * beta * mk.D) / (mk.profit(beta, beta) - mk.pi_N)
    sA, _, v0 = mk.monitor(regime, mk.beta_K, np.array([mk.beta_K]))
    return gamma * mk.beta_K, mk.beta_K * sA / math.sqrt(v0), 1.0 - mk.su2 / v0


def main() -> None:
    rng = np.random.default_rng(20261218)
    log("Repeated Kyle game with noisy public monitoring (Green-Porter), prop:kyle_mono signals")
    log("=" * 92)
    log("")
    checks(rng)
    rows = []
    for label, sc2, se2 in CASES:
        regimes = ("M",) if sc2 == 0.0 else ("P", "M")
        for N in NS:
            mk = Market(N, sc2, se2)
            xx = mk.D / (2 * math.sqrt(mk.R))
            dstar = 1 - 1 / (xx * xx + xx + 1)
            for regime in regimes:
                res = [solve_noisy(mk, regime, 1 - om) for om in OMEGAS]
                rows.append((label, regime if sc2 > 0 else "P=M", N, mk, dstar, res))

    head = " ".join(f"{om:>7.0e}" for om in OMEGAS)
    log("A. Share of the full-collusion gain captured, g, by 1 - delta (per trading round)")
    log("   delta* = full collusion under perfect monitoring (stage 1); every delta here exceeds it,")
    log("   so with perfect monitoring g = 1 in every cell.")
    log("")
    for N in NS:
        log(f"N = {N}")
        log(f"{'signals':30s} {'rho_y':>6s} {'monitor':>8s} {'delta*':>7s}   g at 1-delta = {head}")
        for label, reg, n, mk, dstar, res in rows:
            if n != N:
                continue
            log(f"{label:30s} {mk.ry:6.3f} {reg:>8s} {dstar:7.3f}                  "
                f"{' '.join(format(r['g'], '7.3f') for r in res)}")
        log("")

    om_b = 1e-6
    ib = OMEGAS.index(om_b)
    log(f"B. Best noisy-monitoring scheme at 1 - delta = {om_b:g}")
    log(f"{'signals':30s} {'N':>2s} {'monitor':>8s} {'g':>6s} {'on-path':>8s} {'k':>6s} {'T':>5s} {'false':>9s} "
        f"{'R2':>6s} {'R2':>6s}")
    log(f"{'':30s} {'':>2s} {'':>8s} {'':>6s} {'iota':>8s} {'':>6s} {'':>5s} {'alarm':>9s} "
        f"{'Nash':>6s} {'path':>6s}")
    for label, reg, n, mk, dstar, res in rows:
        r = res[ib]
        if r["T"] == 0:
            log(f"{label:30s} {n:2d} {reg:>8s} {0.0:6.3f}   (no collusion sustainable)")
            continue
        Tlab = "inf" if r["T"] >= INF else str(r["T"])
        log(f"{label:30s} {n:2d} {reg:>8s} {r['g']:6.3f} {mk.iota(r['beta']):8.3f} {r['k']:6.2f} {Tlab:>5s} "
            f"{r['p0']:9.2e} {100 * mk.r2(mk.beta_K):5.1f}% {100 * mk.r2(r['beta']):5.1f}%")
    log("")

    log("C. Why: the two ratios that decide sustainability near the Nash point")
    log(f"{'signals':30s} {'N':>2s} {'monitor':>8s} {'temptation':>11s} {'detect-':>8s} {'noise':>7s} {'ratio':>7s}")
    log(f"{'':30s} {'':>2s} {'':>8s} {'per rent':>11s} {'ability':>8s} {'share':>7s} {'':>7s}")
    for label, reg, n, mk, dstar, res in rows:
        gam, det, ns = decomposition(mk, "P" if reg == "P" else "M")
        log(f"{label:30s} {n:2d} {reg:>8s} {gam:11.2f} {det:8.3f} {100 * ns:6.1f}% {gam / det:7.1f}")
    log("")
    log("Columns (A, B): g = share of the full-collusion gain captured net of punishment (0 = Nash,")
    log("1 = cartel); iota = collusion intensity on the collusive path; k = trigger threshold (sd of R A")
    log("on path); T = punishment length; false alarm = trigger probability per round on path.")
    log("Columns (C), at beta just below Nash: temptation per rent = (dpi/dbeta') / (pi - pi_N), times")
    log("beta_K (scale-free); detectability = beta_K sd(A) / sd(R), the shift in the trigger statistic")
    log("per unit relative deviation; noise share = part of sd(R)^2 from signal errors; ratio =")
    log("temptation / detectability (lower = collusion sustainable at a lower 1 - delta).")
    log("")
    log("Reading")
    log("  - Within one round a deviator is nearly invisible: Kyle orders are sized to hide in noise")
    log("    trading. Single-round triggers with Nash reversion sustain collusion only for 1 - delta of")
    log("    order 1e-5 or smaller per round, with rare triggers (false alarm ~1e-5) and permanent reversion.")
    log("  - If each round's signal and noise both scale with the round length, the stage game is scale-")
    log("    invariant (sigma_u drops out), so only delta per round matters. Shorter rounds raise delta:")
    log("    the patience needed is a matter of trading frequency, which favours algorithms.")
    log("  - Where collusion is sustainable, correlation helps on both margins that matter: the rent per")
    log("    unit of marginal temptation rises with rho_y, and so does detectability. Stage 1's opposite")
    log("    incentive effect (delta* rising with rho_y) concerns full collusion under perfect monitoring,")
    log("    which noisy monitoring never reaches.")
    log("  - Monoculture helps monitoring only if colluders can see the shared model's output (regime M).")
    log("    If its common error stays hidden (regime P), it adds noise that grows with N: at N = 9 the")
    log("    shared model then does no better than distinct models.")
    log("  - N is non-monotone: temptation per rent (2 + 4/m) falls with N, detectability falls like")
    log("    1/sqrt(N). Collusion is easiest at intermediate N (5 here); at N = 2 the prize is small.")
    log("  - T = inf: collusion ends for good at the first false alarm, after about 1/p0 rounds on average.")
    log("  - Lower bound: single-round triggers and Nash reversion only. Review strategies that pool rounds")
    log("    (Abreu-Milgrom-Pearce 1991) or harsher penal codes (Abreu-Pearce-Stacchetti 1986) sustain more.")

    out = OUT_DIR / "kyle_greenporter.txt"
    out.write_text("\n".join(LINES) + "\n")
    print(f"\nWritten: {out}")


if __name__ == "__main__":
    main()
