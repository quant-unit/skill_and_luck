#!/usr/bin/env python3
"""
Generate pure-theory numerical tables and PGFPlots .dat files for
"Flow-Clearing Asset Pricing" (v4, tex/flow_clearing/, Sections 2-3, Tables 1-2, Figures 1-2).

Outputs written to data/sdf/results/:
  - fig_fc_leverage.dat   (Figure 1a: Equity premium vs leverage cap L under elastic passive demand)
  - fig_fc_dual.dat       (Figure 1b: Exact finite-horizon conservation via transition generator)
  - fig_fc_gapspeed.dat   (Figure 2a: 30-year valuation E_0[V^m/V^a] across gap-closing regimes)
  - flagship_summary.txt  (Verified numerical ledger for Tables 1-2 and Sections 2-3 prose)

Run: python3 code/sdf/build_flagship_data.py
"""

import math
from pathlib import Path
import numpy as np

OUT = Path("data/sdf/results")
OUT.mkdir(parents=True, exist_ok=True)


def ncdf(z):
    return 0.5 * math.erfc(-z / math.sqrt(2.0))


def G_1(w, v):
    if w >= 1.0 or v <= 0.0:
        return 1.0
    y = -math.log(1.0 - w)
    sv = math.sqrt(v)
    return ncdf((0.5 * v + y) / sv) - (1.0 - w) * ncdf((0.5 * v - y) / sv)


def solve_capped_1d(L, gamma_p, sigma=0.16, nu=0.02):
    """Exact stationary moments of 1D log-growth active (cap a<=L) vs elastic myopic CRRA gamma_p."""
    L_eff = min(L, gamma_p)
    g_max = (L_eff - 1.0) * (sigma**2) * (gamma_p - 0.5 * (L_eff + 1.0))
    if g_max <= nu + 1e-6:
        return None
    w_bind = max(0.0, (1.0 / L - 1.0 / gamma_p) / (1.0 - 1.0 / gamma_p)) if L < gamma_p else 0.0

    def state(w):
        if w >= w_bind:
            b = sigma**2 / (w + (1.0 - w) / gamma_p)
            a = b / sigma**2
            lam = 0.0
        else:
            a = L
            p = (1.0 - L * w) / (1.0 - w)
            b = gamma_p * sigma**2 * p
            lam = b - L * sigma**2
        Th = (a - 1.0) * sigma
        Rc = (a - 1.0) * lam
        tgap = b / sigma - sigma
        return b, a, lam, Th, Rc, tgap

    y_g = np.linspace(-60.0, -1e-4, 60000)
    w_g = np.exp(y_g)
    vals = np.array([state(w) for w in w_g])
    b_g, a_g, lam_g, Th_g, Rc_g, tg_g = vals.T

    integ = 1.0 + 2.0 * (Rc_g - nu) / (Th_g**2)
    ref = np.argmin(np.abs(w_g - 0.3))
    dy = np.diff(y_g)
    cum = np.zeros_like(y_g)
    cum[1:] = np.cumsum(0.5 * (integ[:-1] + integ[1:]) * dy)
    cum -= cum[ref]
    lpy = cum - 2.0 * np.log(Th_g)
    lpy -= np.max(lpy)
    py = np.exp(lpy)
    py /= np.trapezoid(py, y_g)

    E = lambda arr: float(np.trapezoid(arr * py, y_g))
    E_b = E(b_g)
    E_SR = E(b_g / sigma)
    E_half_Th2 = E(0.5 * Th_g**2)
    E_Rc = E(Rc_g)
    E_tg2 = E(tg_g**2)
    E_slack = E(((L - a_g) ** 2) * (sigma**2)) / (2.0 * (L - 1.0)) if L < 50 else 0.0
    gam_eff = 1.0 + E_Rc / (2.0 * E_half_Th2)
    assert abs(gam_eff - E((a_g - 1.0) * (b_g - sigma**2)) / (2.0 * E_half_Th2)) < 1e-10
    P_bind = E((w_g < w_bind).astype(float))
    alpha_cap = 2.0 * (g_max - nu) / (((L_eff - 1.0) * sigma) ** 2)

    if L < 50:
        b_exact = 0.5 * (L + 1.0) * sigma**2 + nu / (L - 1.0) - E_slack
        assert abs(E_b - b_exact) < 1e-6
    assert abs((E_half_Th2 + E_Rc) - nu) < 1e-6
    return {
        "w_bind": w_bind,
        "P_bind": P_bind,
        "E_w": E(w_g),
        "E_b": E_b,
        "E_SR": E_SR,
        "RMS_Th": math.sqrt(2.0 * E_half_Th2),
        "RMS_gap": math.sqrt(E_tg2),
        "half_Th2": E_half_Th2,
        "R_coll": E_Rc,
        "slack_ded": E_slack,
        "gam_eff": gam_eff,
        "alpha_cap": alpha_cap,
    }


def tree_generator(n=1200, upper=0.90, s=0.064, nu=0.02):
    """Reversible nearest-neighbor Markov generator matching local drift & variance of Prop. B.1."""
    h = 1.0 / n
    w = np.arange(1, round(upper * n) + 1) * h
    var = (s * (1.0 - w)) ** 2
    mu = var / w - nu * w
    up = (var / h + mu) / (2.0 * h)
    down = (var / h - mu) / (2.0 * h)
    down[0] = 0.0
    up[-1] = 0.0
    assert min(up.min(), down.min()) >= 0.0
    logp = np.r_[0.0, np.cumsum(np.log(up[:-1] / down[1:]))]
    p = np.exp(logp - logp.max())
    p /= p.sum()
    root = np.sqrt(p)
    off = np.sqrt(up[:-1] * down[1:])
    eig, V = np.linalg.eigh(np.diag(-up - down) + np.diag(off, 1) + np.diag(off, -1))
    return w, p, root, eig, V


def solve_implicit_pde(theta_grid, h, T=30.0, nt=600):
    """Exponentially fitted implicit PDE solver for survival probability in log(w)."""
    D = 0.5 * theta_grid**2
    lo = D / h**2 * np.exp(h / 2.0)
    up = D / h**2 * np.exp(-h / 2.0)
    n = len(theta_grid)
    u = np.ones(n)
    dts = np.diff(np.r_[0.0, np.geomspace(1e-5, T, nt)])
    for dt in dts:
        a, c = -dt * lo[1:-1], -dt * up[1:-1]
        B, r = 1.0 - a - c, u[1:-1].copy()
        r[-1] -= c[-1]
        cp, rp = np.empty(n - 2), np.empty(n - 2)
        cp[0], rp[0] = c[0] / B[0], r[0] / B[0]
        for i in range(1, n - 2):
            m = B[i] - a[i] * cp[i - 1]
            cp[i], rp[i] = c[i] / m, (r[i] - a[i] * rp[i - 1]) / m
        s = rp
        for i in range(n - 4, -1, -1):
            s[i] -= cp[i] * s[i + 1]
        u[1:-1], u[0], u[-1] = s, 0.0, 1.0
    return u


def logit_probit_curve(kind, sig=0.16, npts=400001):
    """Matched at p(5%) = 0.6 and identical slope 4.8 at 5%."""
    b = np.linspace(sig**2 * (1.0 + 1e-7), 24.0 if kind == "logit" else 2.6, npts)
    if kind == "logit":
        ell = np.logaddexp(0.0, math.log(1.5) + 20.0 * (b - 0.05))
    else:
        beta = 4.8 / (math.exp(-0.2533471**2 / 2.0) / math.sqrt(2.0 * math.pi))
        z = 0.2533471 + beta * (b - 0.05)
        ell = -np.log(np.array([0.5 * math.erfc(t / math.sqrt(2.0)) for t in z]))
    y = np.logaddexp(0.0, np.log(b / sig**2 - 1.0) + ell)
    return y, (b - sig**2) / sig


def main():
    log_lines = []

    def log(s=""):
        print(s)
        log_lines.append(s)

    sigma, nu = 0.16, 0.02
    L_vals = [1.30, 1.40, 1.45, 1.50, 1.65, 1.80, 2.00, 2.25, 2.50, 3.00, 3.50, 4.00, 5.00]
    with open(OUT / "fig_fc_leverage.dat", "w") as f:
        f.write("L b_bound b_gp3 b_gp10 g_gp3 g_gp10\n")
        for L in L_vals:
            b_bnd = 0.5 * (L + 1.0) * sigma**2 + nu / (L - 1.0)
            r3 = solve_capped_1d(L, 3.0, sigma, nu)
            r10 = solve_capped_1d(L, 10.0, sigma, nu)
            b3 = f"{100*r3['E_b']:.4f}" if r3 is not None else "nan"
            g3 = f"{r3['gam_eff']:.4f}" if r3 is not None else "nan"
            b10 = f"{100*r10['E_b']:.4f}" if r10 is not None else "nan"
            g10 = f"{r10['gam_eff']:.4f}" if r10 is not None else "nan"
            f.write(f"{L:.2f} {100*b_bnd:.4f} {b3} {b10} {g3} {g10}\n")

    log("=== TABLE 1: ELASTIC-PASSIVE LEVERAGE-CAPPED BENCHMARK (sigma=16%, nu=2%, gamma_a=1) ===")
    for gp in [3.0, 5.0, 10.0]:
        for L in [1.5, 2.0, 3.0, 100.0]:
            r = solve_capped_1d(L, gp, sigma, nu)
            Ls = f"{L:.1f}" if L < 50 else "inf"
            log(f"  gp={gp:4.1f}, L={Ls:>3}: w_bind={100*r['w_bind']:5.1f}%, P_bind={100*r['P_bind']:5.1f}%, "
                f"E[b]={100*r['E_b']:5.2f}%, slack={10000*r['slack_ded']:5.1f}bps, SR={r['E_SR']:.3f}, "
                f"RMS(Th)={100*r['RMS_Th']:5.2f}%, RMS(gap)={100*r['RMS_gap']:5.2f}%, "
                f"0.5Th2={100*r['half_Th2']:.2f}%, Rcoll={100*r['R_coll']:.2f}%, "
                f"bar_gam_eff={r['gam_eff']:.2f}, alpha_cap={r['alpha_cap']:.2f}")

    # ------------------------------------------------------------------
    # FIGURE 1b: EXACT FINITE-HORIZON CONSERVATION (REVERSIBLE GENERATOR)
    # ------------------------------------------------------------------
    w, p_stat, root, eig, V = tree_generator(n=1200, upper=0.90, s=0.064, nu=nu)
    E_w_stat = float(p_stat @ w)
    E_inv_stat = float(p_stat @ (1.0 / w))
    E_log_stat = float(p_stat @ np.log(w))
    dkl_fixed_inf = math.log(E_inv_stat) + E_log_stat
    dkl_stat_inf = math.log(E_w_stat) + math.log(E_inv_stat)

    pos30 = int(round(0.30 * 1200)) - 1
    w0 = w[pos30]
    proj_inv = V.T @ (root * (1.0 / w))
    proj_log = V.T @ (root * np.log(w))
    proj_w0 = V.T @ (root * w)

    T_grid = [2, 3, 5, 7, 10, 15, 20, 25, 30, 40, 50, 60, 80, 100]
    log("\n=== EXACT FINITE-HORIZON CONSERVATION (Prop. B.1 tree, s=6.4%, nu=2.0%) ===")
    log(f"  Stationary constants: fixed-start lim DKL = {dkl_fixed_inf:.4f} nats, stationary-start lim DKL = {dkl_stat_inf:.4f} nats")
    with open(OUT / "fig_fc_dual.dat", "w") as f:
        f.write("T kl_30 bub_30 drift_30 kl_stat bub_stat\n")
        for T in T_grid:
            exp_e = np.exp(T * eig)
            uT = float((V[pos30] @ (exp_e * proj_inv)) / root[pos30])
            lT = float((V[pos30] @ (exp_e * proj_log)) / root[pos30])
            kl_30 = (math.log(uT) + lT) / T
            bub_30 = nu - math.log(w0 * uT) / T
            drift_30 = (lT - math.log(w0)) / T
            assert abs((kl_30 + bub_30) - (nu + drift_30)) < 1e-11
            E_ratio = float(proj_w0 @ (exp_e * proj_inv))
            kl_st = math.log(E_ratio) / T
            bub_st = nu - kl_st
            assert abs((kl_st + bub_st) - nu) < 1e-12
            f.write(f"{T} {100*kl_30:.4f} {100*bub_30:.4f} {100*drift_30:.4f} {100*kl_st:.4f} {100*bub_st:.4f}\n")
            if T in (5, 10, 30, 100):
                log(f"  T={T:3d}y | w0=30%: KL={100*kl_30:.3f}%, Shortfall={100*bub_30:.3f}%, Drift={100*drift_30:+.3f}% | "
                    f"Stat-start: KL={100*kl_st:.3f}%, Shortfall={100*bub_st:.3f}% (sum={100*(kl_st+bub_st):.3f}%)")

    # ------------------------------------------------------------------
    # FIGURE 2a & SECTION 3.3: GAP-CLOSING SPEED (UNIFORM, SQRT, LOGIT, PROBIT, CRRA)
    # ------------------------------------------------------------------
    log("\n=== GAP-CLOSING SPEED 30-YEAR VALUATION (sigma=16%, nu=0, T=30y) ===")
    # 1. Power gap s(w) = 0.16 * sqrt(w)
    y_sq = -np.linspace(40.0, 1e-3, 2501)
    w_sq = np.exp(y_sq)
    th_sq = (1.0 / w_sq - 1.0) * (sigma * np.sqrt(w_sq))
    u_sq = solve_implicit_pde(th_sq, y_sq[1] - y_sq[0], T=30.0, nt=800)

    # 2. Logit & Probit matched at p(5%) = 0.6, slope 4.8
    yc_lg, th_lg = logit_probit_curve("logit", sigma)
    yc_pr, th_pr = logit_probit_curve("probit", sigma)
    y_lg = -np.linspace(100.0, 1e-3, 3001)
    u_lg = solve_implicit_pde(np.interp(-y_lg, yc_lg, th_lg), y_lg[1] - y_lg[0], T=30.0, nt=1200)

    w0_plot = [0.02, 0.04, 0.06, 0.08, 0.10, 0.12, 0.15, 0.20, 0.25, 0.30, 0.35, 0.40, 0.45, 0.50]
    with open(OUT / "fig_fc_gapspeed.dat", "w") as f:
        f.write("w0 unif sqrt_w logit exact\n")
        for x0 in w0_plot:
            v_unif = G_1(x0, 0.064**2 * 30.0)
            v_sq = float(np.interp(math.log(x0), y_sq, u_sq))
            v_lg = float(np.interp(math.log(x0), y_lg, u_lg))
            f.write(f"{100*x0:.1f} {100*v_unif:.2f} {100*v_sq:.2f} {100*v_lg:.2f} 100.00\n")
            if x0 in (0.10, 0.30):
                log(f"  w0={100*x0:4.1f}% | Uniform(6.4%): {100*v_unif:5.1f}% | 0.16*sqrt(w): {100*v_sq:5.1f}% | Logit: {100*v_lg:5.1f}% | CRRA/Probit: 100.0%")

    # Truncation table for Logit vs Probit at w0 = 10%, T = 30y
    log("  Truncation survival above w = e^{-Y} at w0 = 10%, T = 30y:")
    for kind, yc, thc in [("Logit", yc_lg, th_lg), ("Probit", yc_pr, th_pr)]:
        vals = []
        for Y in (25, 100, 390):
            yg = -np.linspace(float(Y), 1e-3, 3001)
            ug = solve_implicit_pde(np.interp(-yg, yc, thc), yg[1] - yg[0], T=30.0, nt=1200)
            vals.append(float(np.interp(math.log(0.10), yg, ug)))
        log(f"    {kind:<8}: Y=25 -> {100*vals[0]:5.1f}%, Y=100 -> {100*vals[1]:5.1f}%, Y=390 -> {100*vals[2]:5.1f}%")

    (OUT / "flagship_summary.txt").write_text("\n".join(log_lines) + "\n")
    log("\nWrote exact theory .dat files (fig_fc_leverage.dat, fig_fc_dual.dat, fig_fc_gapspeed.dat) and flagship_summary.txt.")


if __name__ == "__main__":
    main()
