#!/usr/bin/env python3
"""
Semi-intelligent participants (sec:semi, app:semi): what does an investor lose who runs a
good but second-best system, to whom, and could the investor tell?

  A. prop:semi_bar on random markets, clearing solved numerically: the bar identity
     U(j) - U(forecast-free) = (tau_i/2)(|e_bar|^2 - |e_j|^2), its wealth-weighted mean, the
     two-tier split into transfer and uncompensated risk, and the bill with a coarse hedge.
  B. cor:semi_bar_N by simulation: when the superintelligent system itself clears the bar.
  C. Exit: clients move to the forecast-free portfolio whenever it is better.
  D. tab:semi: the two-tier calibration, and wealth paths from prop:clock.
  E. prop:app_semi_ree: self-aware semi-intelligent investors who read prices.
  F. app:semi_index: does the monoculture paradox survive when clients can also index?
  G. Smarter models versus better data: shared public-data core in cor:semi_bar_N, and
     non-nested orthogonal private data in linear CARA-Gaussian REE (app:semi_ree).

Outputs: data/superintelligence/results/semi_intelligent.txt, fig_semi.dat
Requires only NumPy. Fixed seeds. About 8 seconds.
"""

from __future__ import annotations

import math
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
OUT_DIR = ROOT / "data" / "superintelligence" / "results"
OUT_DIR.mkdir(parents=True, exist_ok=True)
LINES: list[str] = []

TAU = 0.5        # baseline risk tolerance
S2_SEMI = 0.09   # squared error norm of the semi-intelligent system (fig:phase_transition b)
S2_AI = 0.01     # squared error norm of the shared superintelligent system (same figure)
KAPPA = math.sqrt(S2_SEMI)
BP = 1e4


def log(msg: str = "") -> None:
    LINES.append(msg)
    print(msg)


def part_a() -> None:
    log("A. The bar identity on 3,000 random markets (1-5 assets, 1-4 client types, 2-5 systems)")
    log("-" * 92)
    rng = np.random.default_rng(20261223)
    err = {"bar": 0.0, "mean": 0.0, "split": 0.0, "transfer": 0.0, "worst": 0, "coarse": 0.0}
    for _ in range(3000):
        n, n_i, n_j = rng.integers(1, 6), rng.integers(1, 5), rng.integers(2, 6)
        a = rng.normal(size=(n, n))
        sig = 0.02 * a @ a.T + 0.01 * np.eye(n)
        inv = np.linalg.inv(sig)
        d2 = lambda z: float(z @ inv @ z)
        s, tau = rng.dirichlet(np.ones(n_i)), rng.uniform(0.1, 2.0, n_i)
        h = 0.3 * rng.normal(size=(n_i, n))
        m = rng.dirichlet(np.ones(n))
        tb, hb = float(s @ tau), s @ h
        ff = h + np.outer(tau / tb, m - hb)          # forecast-free portfolios
        iota = rng.uniform(0.0, 0.9)                 # wealth share already forecast-free

        def clear(p: np.ndarray, e: np.ndarray) -> np.ndarray:
            """Excess drift that clears the market, from aggregate demand (no closed form used)."""
            rhs = (m - iota * (s @ ff)) / (1.0 - iota) - hb
            return np.linalg.solve(tb * inv, rhs) - p @ e

        def util(i: int, w: np.ndarray, mu: np.ndarray) -> float:
            return float(w @ mu - (w - h[i]) @ sig @ (w - h[i]) / (2.0 * tau[i]))

        # (i) any number of systems
        p, e = rng.dirichlet(np.ones(n_j)), 0.05 * rng.normal(size=(n_j, n))
        mu, eb = clear(p, e), p @ e
        for i in range(n_i):
            tot = 0.0
            for j in range(n_j):
                gain = util(i, h[i] + tau[i] * inv @ (mu + e[j]), mu) - util(i, ff[i], mu)
                err["bar"] = max(err["bar"], abs(gain - tau[i] / 2 * (d2(eb) - d2(e[j]))))
                tot += p[j] * gain
            disp = sum(p[j] * d2(e[j] - eb) for j in range(n_j))
            err["mean"] = max(err["mean"], abs(tot + tau[i] / 2 * disp))

        # (ii) two tiers, exact superintelligent forecast
        phi, e2 = rng.uniform(0.01, 0.99), 0.05 * rng.normal(size=n)
        k2 = d2(e2)
        mu = clear(np.array([phi, 1 - phi]), np.vstack([np.zeros(n), e2]))
        for i in range(n_i):
            w_si, w_se = h[i] + tau[i] * inv @ mu, h[i] + tau[i] * inv @ (mu + e2)
            g_si, g_se = util(i, w_si, mu) - util(i, ff[i], mu), util(i, w_se, mu) - util(i, ff[i], mu)
            err["split"] = max(err["split"], abs(g_si - tau[i] / 2 * (1 - phi) ** 2 * k2),
                               abs(g_se + tau[i] * phi * (1 - phi) * k2 + tau[i] / 2 * phi**2 * k2))
            # excess return of each tilt beyond its fair compensation Sigma(m - hb)/tb
            fair = sig @ (m - hb) / tb
            r_si, r_se = float((w_si - ff[i]) @ (mu - fair)), float((w_se - ff[i]) @ (mu - fair))
            err["transfer"] = max(err["transfer"], abs(phi * r_si + (1 - phi) * r_se),
                                  abs(r_se + tau[i] * phi * (1 - phi) * k2))
            # information ratio of the semi-intelligent tilt vs consensus forecast and vs own stated forecast
            te = math.sqrt(float((w_se - ff[i]) @ sig @ (w_se - ff[i])))
            err["transfer"] = max(err["transfer"], abs(r_se / te + (1 - phi) * math.sqrt(k2)))
            r_self = float((w_se - ff[i]) @ (-e2))
            err["transfer"] = max(err["transfer"], abs(r_self / te + math.sqrt(k2)))

        # the worse of two arbitrary systems is always below the bar
        e_pair = 0.05 * rng.normal(size=(2, n))
        bar = d2(phi * e_pair[0] + (1 - phi) * e_pair[1])
        err["worst"] += int(bar >= max(d2(e_pair[0]), d2(e_pair[1])))

        # coarse hedges with the right mean: exact bill, and cross terms vanish on average
        dh = 0.1 * rng.normal(size=(n_i, n))
        dh -= (s @ dh)                               # sum_i s_i (hh_i - h_i) = 0
        tot_err = 0.0
        for i in range(n_i):
            w = h[i] + dh[i] + tau[i] * inv @ (mu + e2)
            opt = h[i] + tau[i] * inv @ mu
            loss = util(i, opt, mu) - util(i, w, mu)
            bill = float(dh[i] @ sig @ dh[i]) / (2 * tau[i]) + float(dh[i] @ e2) + tau[i] / 2 * k2
            err["coarse"] = max(err["coarse"], abs(loss - bill))
            tot_err += s[i] * float(dh[i] @ e2)
        err["coarse"] = max(err["coarse"], abs(tot_err))
    log(f"  bar identity, max error                                   {err['bar']:.1e}")
    log(f"  wealth-weighted mean = -(tau/2) x forecast dispersion     {err['mean']:.1e}")
    log(f"  two-tier split (AI premium, transfer, wasted risk)        {err['split']:.1e}")
    log(f"  transfers net to zero; information ratio = -(1-phi)kappa  {err['transfer']:.1e}")
    log(f"  worse of two systems at or above the bar                  {err['worst']} of 3000")
    log(f"  coarse-hedge bill                                         {err['coarse']:.1e}")
    assert max(err["bar"], err["mean"], err["split"], err["transfer"], err["coarse"]) < 1e-11
    assert err["worst"] == 0
    log()


def phi_bar(n_mgr: int, s2h: float = S2_SEMI, s2a: float = S2_AI) -> float:
    return (s2h / n_mgr - s2a) / (s2h / n_mgr + s2a)


def part_b() -> None:
    log("B. When does the superintelligent system itself clear the bar? (sigma_H^2 = 0.09, sigma_AI^2 = 0.01)")
    log("-" * 92)
    rng = np.random.default_rng(20261224)
    draws, n = 400_000, 2
    log("  N semi-int. systems   phi_bar    AI premium over forecast-free at phi = 0.25 / 0.50 / 0.90 (bp): exact [simulated]")
    for n_mgr in (1, 2, 5, 9, 20):
        e_ai = rng.normal(size=(draws, n)) * math.sqrt(S2_AI / n)
        e_h = rng.normal(size=(draws, n)) * math.sqrt(S2_SEMI / n / n_mgr)  # mean of N errors
        cells = []
        for phi in (0.25, 0.50, 0.90):
            exact = TAU / 2 * ((1 - phi) ** 2 * S2_SEMI / n_mgr + phi**2 * S2_AI - S2_AI)
            sim = TAU / 2 * float(np.mean(np.sum((phi * e_ai + (1 - phi) * e_h) ** 2, 1) - np.sum(e_ai**2, 1)))
            assert abs(exact - sim) < 3e-5
            assert (exact > 1e-15) == (phi < phi_bar(n_mgr) - 1e-12)
            cells.append(f"{BP*exact:7.2f} [{BP*sim:7.2f}]")
        log(f"  {n_mgr:>4}                 {phi_bar(n_mgr):8.3f}    " + "  ".join(cells))
    # equivalence with the paradox region of cor:finite_N, on a grid of parameters
    for _ in range(20000):
        s2h = rng.uniform(0.01, 1.0)
        s2a = s2h * rng.uniform(0.001, 0.999)
        n_mgr = int(rng.integers(1, 200))
        ph = np.linspace(0.0, 0.999, 400)
        clears = np.any((1 - ph) ** 2 * s2h / n_mgr + ph**2 * s2a > s2a * (1 + 1e-12))
        assert clears == (s2h / n_mgr > s2a * (1 + 1e-12)), (s2h, s2a, n_mgr)
        semi = (1 - ph[1:]) ** 2 * s2h / n_mgr + ph[1:] ** 2 * s2a - s2h
        assert np.all(semi < 0)
    log("  20,000 random (sigma_H, sigma_AI, N): the AI system clears the bar at some phi < 1 iff")
    log("  sigma_H^2/N > sigma_AI^2, i.e. exactly outside the paradox region of cor:finite_N; the")
    log("  semi-intelligent systems never clear it for phi > 0.")
    log()


def part_c() -> None:
    log("C. Exit to the forecast-free portfolio (two tiers, exact superintelligent forecast)")
    log("-" * 92)
    phi_a, path = 0.10, []
    stay_ai, stay_semi = 0.10, 0.90
    for _ in range(400):
        phi_a = stay_ai / (stay_ai + stay_semi)
        path.append((stay_semi, phi_a, TAU / 2 * (1 - phi_a) ** 2 * S2_SEMI * BP))
        stay_semi *= 0.95                            # 5% of the remaining semi-intelligent leave
    for k in (0, 45, 90, 399):
        log(f"  semi-intelligent wealth {path[k][0]:7.4f}   AI share of active capital {path[k][1]:6.3f}   "
            f"AI premium {path[k][2]:7.3f} bp")
    assert path[-1][2] < 1e-3
    fee = 10.0
    log(f"  A {fee:.0f} bp fee is covered by the AI premium only while the AI share of active capital stays")
    log(f"  below 1 - sqrt(2f/(tau kappa^2)) = {1 - math.sqrt(2 * fee / BP / (TAU * S2_SEMI)):.3f}")
    log()


def part_d() -> None:
    log("D. Table (tab:semi): kappa = 0.30, tau = 0.5, exact superintelligent forecast")
    log("-" * 92)
    log("    phi   AI over ff   semi vs ff   transfer   wasted risk   info ratio   years to |t|=2   TE of tilt   semi 30y   AI 30y")
    years = 30.0
    gap = TAU / 2 * S2_SEMI * BP
    drift = 0.5 * S2_SEMI * years
    for phi in (0.0, 0.10, 0.25, 0.50, 0.75, 0.90, 1.0):
        ai = TAU / 2 * (1 - phi) ** 2 * S2_SEMI * BP
        tr = TAU * phi * (1 - phi) * S2_SEMI * BP
        wr = TAU / 2 * phi**2 * S2_SEMI * BP
        ir = -(1 - phi) * KAPPA
        yrs = 4 / ir**2 if phi < 1 else math.inf
        assert abs(ai + tr + wr - gap) < 1e-9
        if 0 < phi < 1:
            odds = phi / (1 - phi) * math.exp(drift)
            x = odds / (1 + odds)
            w_semi, w_ai = (1 - x) / (1 - phi), x / phi
        else:                                        # limits phi -> 0 and phi -> 1
            w_semi, w_ai = (1.0, math.exp(drift)) if phi == 0 else (math.exp(-drift), 1.0)
        log(f"  {phi:5.2f}   {ai:10.2f}   {-tr-wr:10.2f}   {tr:8.2f}   {wr:11.2f}   {ir:10.3f}   {yrs:14.0f}   "
            f"{100*TAU*phi*KAPPA:9.1f}%   {w_semi:8.2f}   {w_ai:6.2f}")
    log(f"  Gap between the tiers: {gap:.0f} bp at every phi. Transfer per dollar peaks at phi = 1/2 "
        f"({TAU*0.25*S2_SEMI*BP:.1f} bp);")
    log("  wasted risk exceeds the transfer once phi > 2/3.")
    # simulate the wealth column (log mandate, prop:clock) from the clearing market itself
    rng = np.random.default_rng(20261225)
    n_path, dt = 40_000, 0.05
    for x0 in (0.10, 0.50, 0.90):
        w_ai, w_se = np.full(n_path, x0), np.full(n_path, 1 - x0)
        sig, mv = 0.15, 0.15**2                      # one asset, m = 1, log mandates
        e = KAPPA * sig
        for _ in range(int(years / dt)):
            x = w_ai / (w_ai + w_se)
            mu = mv - (1 - x) * e
            p_ai, p_se = mu / mv, (mu + e) / mv
            dz = rng.normal(size=n_path) * math.sqrt(dt)
            w_ai *= np.exp((p_ai * mu - 0.5 * p_ai**2 * mv) * dt + p_ai * sig * dz)
            w_se *= np.exp((p_se * mu - 0.5 * p_se**2 * mv) * dt + p_se * sig * dz)
        x = w_ai / (w_ai + w_se)
        med = float(np.median((1 - x) / (1 - x0)))
        odds = x0 / (1 - x0) * math.exp(drift)
        exact = 1 / (1 + odds) / (1 - x0)
        log(f"  simulated median semi-intelligent wealth relative to the market, x0 = {x0:.2f}: {med:.3f} (exact {exact:.3f})")
        assert abs(med - exact) < 0.02
    norm_dh = 0.06
    log(f"  Missing-hedge bill at a 6% hedge gap, tau = 0.5: {norm_dh**2/(2*TAU)*BP:.1f} bp a year at every phi.")
    log()


def ree_gap(phi: float, g: float, ss: float, se: float, sn: float, sx: float) -> tuple[float, float]:
    prec = 1 / ss**2 + 1 / sn**2 + (phi / (g * se**2 * sx)) ** 2
    v = 1 / prec
    return v, math.log(1 + v / se**2) / (2 * g)


def part_e() -> None:
    log("E. Self-aware semi-intelligent investors who read prices (prop:app_semi_ree)")
    log("-" * 92)
    g, ss, se, sn, sx = 2.0, 0.10, 0.15, 0.10, 1.0
    log(f"  gamma = {g:.0f}, sigma_s = {ss:.2f}, sigma_eps = {se:.2f}, sigma_eta = {sn:.2f}, sigma_x = {sx:.0f}")
    rng = np.random.default_rng(20261226)
    last = math.inf
    for phi in (0.0, 0.10, 0.25, 0.50, 0.75, 0.90, 1.0):
        v, gap = ree_gap(phi, g, ss, se, sn, sx)
        assert gap < last
        last = gap
        txt = ""
        if phi in (0.10, 0.50, 0.90):
            k, vs = g * se**2 / phi, v + se**2
            est = []
            for _ in range(8):
                z = rng.normal(size=(4, 1_000_000))
                s = ss * z[0]
                y, x, th = s + sn * z[1], sx * z[2], s + se * z[3]
                post = v * (y / sn**2 + (s - k * x) / (k * sx) ** 2)
                a, b = phi / (g * se**2), (1 - phi) / (g * vs)
                price = (a * s + b * post - x) / (a + b)
                ce = lambda q: -math.log(float(np.mean(np.exp(-g * q * (th - price))))) / g
                est.append(ce((s - price) / (g * se**2)) - ce((post - price) / (g * vs)))
            sim, sd = float(np.mean(est)), float(np.std(est, ddof=1) / math.sqrt(len(est)))
            assert abs(sim - gap) < 5 * sd + 2e-5
            txt = f"   simulated {BP*sim:6.1f} (s.e. {BP*sd:.1f})"
        log(f"  phi = {phi:4.2f}: certainty-equivalent gap {BP*gap:6.1f} bp{txt}")
    v, gap = ree_gap(0.10, g, ss, se, sn, 1e-4)
    log(f"  sigma_x -> 0 at phi = 0.10: gap {BP*gap:.4f} bp (prices reveal the better signal)")
    log()


def switching(n_mgr: int, start: tuple[float, float, float], speed: float = 1.0,
              hedge: float = 0.0, years: float = 1500.0, dt: float = 0.05) -> tuple[np.ndarray, float]:
    """Shares (legacy, AI, index) under proportional switching, dx_k/dt = speed x_k (u_k - mean u),
    in log-ratio form (Heun steps). hedge = net benefit bundled with the AI system, utility units."""
    def slope(z: np.ndarray) -> np.ndarray:          # z = (log legacy/index, log AI/index)
        phi = 1.0 / (1.0 + math.exp(min(z[0] - z[1], 700.0)))
        bar = (1 - phi) ** 2 * S2_SEMI / n_mgr + phi**2 * S2_AI
        return speed * 1e2 * np.array([TAU / 2 * (bar - S2_SEMI), TAU / 2 * (bar - S2_AI) + hedge])
    z = np.log(np.array(start[:2]) / start[2])
    for _ in range(int(years / dt)):
        k1 = slope(z)
        z = z + dt / 2 * (k1 + slope(z + dt * k1))
    x = np.array([math.exp(z[0] - max(z.max(), 0)), math.exp(z[1] - max(z.max(), 0)), math.exp(-max(z.max(), 0))])
    x /= x.sum()
    phi = x[1] / (x[0] + x[1])
    return x, (1 - phi) ** 2 * S2_SEMI / n_mgr + phi**2 * S2_AI


def part_f() -> None:
    log("F. The monoculture paradox when clients can also index (sigma_H^2 = 0.09, sigma_AI^2 = 0.01)")
    log("-" * 92)
    rng = np.random.default_rng(20261227)
    # index holders do not move the consensus error: clear markets with random index shares
    worst = 0.0
    for _ in range(2000):
        n = int(rng.integers(1, 5))
        a = rng.normal(size=(n, n))
        sig = 0.02 * a @ a.T + 0.01 * np.eye(n)
        s, tau = rng.dirichlet(np.ones(3)), rng.uniform(0.1, 2.0, 3)
        h, m = 0.3 * rng.normal(size=(3, n)), rng.dirichlet(np.ones(n))
        tb, hb, iota = float(s @ tau), s @ h, rng.uniform(0, 0.99)
        phi, e_ai, e_h = rng.uniform(), 0.05 * rng.normal(size=n), 0.05 * rng.normal(size=n)
        eb = phi * e_ai + (1 - phi) * e_h
        ff = s @ (h + np.outer(tau / tb, m - hb))
        mu = np.linalg.solve(tb * np.linalg.inv(sig), (m - iota * ff) / (1 - iota) - hb) - eb
        worst = max(worst, float(np.max(np.abs(sig @ (m - hb) / tb - mu - eb))))
    log(f"  implied consensus error = active-wealth error for index shares 0-99%, max error {worst:.1e}")
    assert worst < 1e-10
    b0 = TAU / 2 * BP
    log("  Clients move toward better options in proportion to expected utility (legacy / AI / index):")
    for n_mgr in (20, 100):
        for start in ((0.80, 0.10, 0.10), (0.89, 0.01, 0.10), (0.50, 0.10, 0.40)):
            phi0 = start[1] / (start[0] + start[1])
            p0 = (1 - phi0) ** 2 * S2_SEMI / n_mgr + phi0**2 * S2_AI
            x, p1 = switching(n_mgr, start)
            y, _ = switching(n_mgr, start, speed=0.5, years=3000.0)
            # Exact closed-form limit for log((a/b)_inf / (a/b)_0) at B = 0
            s2_n = S2_SEMI / n_mgr
            log_ratio_exact = ((s2_n - S2_AI) * math.log(1.0 / phi0) - (s2_n + S2_AI) * (1.0 - phi0)) / (S2_SEMI - S2_AI)
            ab_inf = (start[1] / start[2]) * math.exp(log_ratio_exact)
            a_exact = ab_inf / (1.0 + ab_inf)
            assert abs(x[1] - a_exact) < 5e-4, (x[1], a_exact)
            assert np.max(np.abs(x - y)) < 1e-3 and abs(p1 - S2_AI) < 1e-6 and x[0] < 1e-6 and x[1] > 0.01
            log(f"    N = {n_mgr:>3}  start {start[0]:.2f}/{start[1]:.2f}/{start[2]:.2f}  ->  end {x[0]:.3f}/{x[1]:.3f}/{x[2]:.3f} "
                f"(exact {a_exact:.3f})  consensus wedge {b0*p0:5.2f} -> {b0*p1:5.2f} bp (legacy only {b0*S2_SEMI/n_mgr:5.2f})")
    log("    End shares match the exact closed form and do not depend on switching speed.")
    # Check positive AI fee B = -f < 0 (e.g., 10 bp fee over indexing): active share drains while phi_act -> 1
    x_fee, p_fee = switching(20, (0.80, 0.10, 0.10), hedge=-10.0 / BP, years=4000.0)
    assert x_fee[2] > 0.999 and abs(p_fee - S2_AI) < 1e-6
    log(f"  With a 10 bp AI fee over indexing (B = -10 bp): end {x_fee[0]:.3f}/{x_fee[1]:.3f}/{x_fee[2]:.3f}, "
        f"active consensus wedge still {b0*p_fee:5.2f} bp (phi_act -> 1).")
    phi = np.linspace(0, 1, 200_001)
    for n_mgr in (10, 20, 100, 10**9):
        short = b0 * (S2_AI - (1 - phi) ** 2 * S2_SEMI / n_mgr - phi**2 * S2_AI)
        assert short.max() < b0 * S2_AI + 1e-9
        log(f"    N = {n_mgr:>10}: largest shortfall of the AI system against the index {short.max():5.2f} bp")
    hedge = 0.06**2 / (2 * TAU)
    x, p1 = switching(20, (0.80, 0.10, 0.10), hedge=hedge)
    log(f"  With a tailored hedge worth {BP*hedge:.0f} bp only for AI clients: end {x[0]:.3f}/{x[1]:.3f}/{x[2]:.3f}, "
        f"consensus loss {b0*p1:.2f} bp")
    log(f"  Hedge gap that covers the shortfall for every N: tau sigma_AI = {100*TAU*math.sqrt(S2_AI):.1f}% volatility")
    assert x[1] > 0.999
    log()


def write_figure() -> None:
    phi = np.linspace(0, 1, 101)
    c = TAU / 2 * BP
    rows = np.column_stack([
        phi, c * (1 - phi) ** 2 * S2_SEMI, -c * (1 - (1 - phi) ** 2) * S2_SEMI,
        -2 * c * phi * (1 - phi) * S2_SEMI,
        c * ((1 - phi) ** 2 * S2_SEMI + phi**2 * S2_AI),
        c * ((1 - phi) ** 2 * S2_SEMI / 20 + phi**2 * S2_AI)])
    with open(OUT_DIR / "fig_semi.dat", "w", encoding="utf-8") as f:
        f.write("phi ai_bp semi_bp transfer_bp bar1_bp bar20_bp\n")
        for r in rows:
            f.write(" ".join(f"{v:.6f}" for v in r) + "\n")


def solve_orth_ree(phi: float, g: float, s1: float, s2: float, se: float, sx: float) -> tuple[float, float, float, float, float]:
    """Solve coupled linear REE for orthogonal private signals theta = mu0 + s1 + s2 + eps."""
    k1 = phi / (g * (se**2 + s2**2))
    k2 = (1.0 - phi) / (g * (se**2 + s1**2))
    for _ in range(500):
        v1 = 1.0 / (1.0 / s2**2 + (k2 / sx) ** 2) if s2 > 0 else 0.0
        v2 = 1.0 / (1.0 / s1**2 + (k1 / sx) ** 2) if s1 > 0 else 0.0
        a1 = phi / (g * (se**2 + v1))
        a2 = (1.0 - phi) / (g * (se**2 + v2))
        k1_new = a1 / (1.0 + a1 * v1 * k2 / sx**2)
        k2_new = a2 / (1.0 + a2 * v2 * k1 / sx**2)
        if max(abs(k1_new - k1), abs(k2_new - k2)) < 1e-14:
            k1, k2 = k1_new, k2_new
            break
        k1, k2 = 0.5 * k1 + 0.5 * k1_new, 0.5 * k2 + 0.5 * k2_new
    v1 = 1.0 / (1.0 / s2**2 + (k2 / sx) ** 2)
    v2 = 1.0 / (1.0 / s1**2 + (k1 / sx) ** 2)
    a1 = phi / (g * (se**2 + v1))
    a2 = (1.0 - phi) / (g * (se**2 + v2))
    p1 = (a1 + a2 * v2 * k1**2 / sx**2) / (a1 + a2)
    p2 = (a2 + a1 * v1 * k2**2 / sx**2) / (a1 + a2)
    px = (1.0 + a1 * v1 * k2 / sx**2 + a2 * v2 * k1 / sx**2) / (a1 + a2)
    assert abs(p1 / px - k1) < 1e-12 and abs(p2 / px - k2) < 1e-12
    gap = math.log((se**2 + v2) / (se**2 + v1)) / (2.0 * g)
    return v1, v2, k1, k2, gap


def part_g() -> None:
    log("G. Smarter models versus better data (sec:semi, app:semi_proof, app:semi_ree)")
    log("-" * 92)
    rng = np.random.default_rng(20261228)
    # (1) Shared public-data core in cor:semi_bar_N: e_j = e_pub + u_j, e_SI = e_pub + a
    draws, n = 400_000, 2
    s2_pub, s2_u = 0.04, 0.09
    for s2_a in (0.0, 0.01):
        for n_mgr in (1, 20):
            e_pub = rng.normal(size=(draws, n)) * math.sqrt(s2_pub / n)
            u_bar = rng.normal(size=(draws, n)) * math.sqrt(s2_u / n / n_mgr)
            a_err = rng.normal(size=(draws, n)) * math.sqrt(s2_a / n)
            e_si = e_pub + a_err
            e_h = e_pub + u_bar
            for phi in (0.25, 0.90):
                eb = phi * e_si + (1.0 - phi) * e_h
                exact = TAU / 2 * (1.0 - phi) * ((1.0 - phi) * s2_u / n_mgr - (1.0 + phi) * s2_a)
                sim = TAU / 2 * float(np.mean(np.sum(eb**2, 1) - np.sum(e_si**2, 1)))
                assert abs(exact - sim) < 4e-5, (exact, sim)
                if s2_a == 0.0:
                    assert exact > 0.0
    log("  Shared public-data core (s2_pub=0.04, s2_u=0.09): s2_pub cancels identically;")
    log("  pure intelligence superiority (s2_a=0) stays strictly above the bar for all phi<1, N>=1.")

    # (2) Non-nested orthogonal private data in linear CARA-Gaussian REE
    g, s1, s2, se, sx = 2.0, 0.10, 0.05, 0.15, 1.0
    sx_star = 1.0 / (g * (se**2 + s2**2) * math.sqrt(1.0 / s2**2 - 1.0 / s1**2))
    log(f"  Orthogonal-data REE: gamma={g:.0f}, sigma_1={s1:.2f}, sigma_2={s2:.2f}, "
        f"sigma_eps={se:.2f}, sigma_x={sx:.2f} (reversal threshold sigma_x*={sx_star:.4f})")
    for phi in (0.10, 0.50, 0.75, 0.90, 0.999999):
        v1, v2, k1, k2, gap = solve_orth_ree(phi, g, s1, s2, se, sx)
        # Monte Carlo verification of clearing and CE gap
        txt = ""
        if phi in (0.10, 0.50, 0.90):
            a1 = phi / (g * (se**2 + v1))
            a2 = (1.0 - phi) / (g * (se**2 + v2))
            p1 = (a1 + a2 * v2 * k1**2 / sx**2) / (a1 + a2)
            p2 = (a2 + a1 * v1 * k2**2 / sx**2) / (a1 + a2)
            px = (1.0 + a1 * v1 * k2 / sx**2 + a2 * v2 * k1 / sx**2) / (a1 + a2)
            est = []
            max_clear = 0.0
            for _ in range(8):
                z = rng.normal(size=(4, 500_000))
                sig1, sig2, x, eps = s1 * z[0], s2 * z[1], sx * z[2], se * z[3]
                th = sig1 + sig2 + eps
                price = p1 * sig1 + p2 * sig2 - px * x
                q1 = (price - p1 * sig1) / p2
                q2 = (price - p2 * sig2) / p1
                m1 = sig1 + (v1 * k2**2 / sx**2) * q1
                m2 = sig2 + (v2 * k1**2 / sx**2) * q2
                d1 = (m1 - price) / (g * (se**2 + v1))
                d2 = (m2 - price) / (g * (se**2 + v2))
                max_clear = max(max_clear, float(np.max(np.abs(phi * d1 + (1.0 - phi) * d2 - x))))
                ce = lambda d: -math.log(float(np.mean(np.exp(-g * d * (th - price))))) / g
                est.append(ce(d1) - ce(d2))
            sim, sd = float(np.mean(est)), float(np.std(est, ddof=1) / math.sqrt(len(est)))
            assert max_clear < 1e-11, max_clear
            assert abs(sim - gap) < 5 * sd + 3e-5, (sim, gap, sd)
            txt = f"   simulated {BP*sim:6.1f} (s.e. {BP*sd:.1f}, clear err {max_clear:.1e})"
        lbl = "1.00" if phi > 0.999 else f"{phi:4.2f}"
        log(f"    phi = {lbl}: V1^0.5={100*math.sqrt(v1):4.2f}%, V2^0.5={100*math.sqrt(v2):4.2f}%, "
            f"CE_AI - CE_loc = {BP*gap:6.1f} bp{txt}")
    # Also check tighter supply noise sx = 0.50 at phi -> 1
    v1_lo, v2_lo, _, _, gap_lo = solve_orth_ree(0.999999, g, s1, s2, se, 0.50)
    assert gap_lo < 0.0
    log(f"    At sigma_x = 0.50, phi -> 1: CE_AI - CE_loc = {BP*gap_lo:6.1f} bp (local data strictly beats AI)")
    log()


def main() -> None:
    log("Semi-intelligent participants (sec:semi, app:semi)")
    log("=" * 92)
    log()
    part_a()
    part_b()
    part_c()
    part_d()
    part_e()
    part_f()
    part_g()
    write_figure()
    (OUT_DIR / "semi_intelligent.txt").write_text("\n".join(LINES) + "\n", encoding="utf-8")
    print("Written: semi_intelligent.txt, fig_semi.dat")


if __name__ == "__main__":
    main()
