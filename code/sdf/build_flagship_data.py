#!/usr/bin/env python3
"""
Generate pure-theory numerical tables and PGFPlots .dat files for
"Flow-Clearing Asset Pricing" (tex/flow_clearing/, Section 2, Table 1, Figure 1).

Empirical .dat files (Figures 2-4) and Tables 3-6 are generated exclusively by
code/sdf/check_empirical_clearing.py so there is zero overlap or duplication.

Outputs written to data/sdf/results/:
  - fig_fc_leverage.dat   (Figure 1a: Preference-free equity premium & gamma_eff vs L)
  - fig_fc_dual.dat       (Figure 1b: Dual-currency flip KL rate vs Bubble rate over T)
  - flagship_summary.txt  (Verified numerical ledger for Table 1 and Section 2 prose)

Run: python3 code/sdf/build_flagship_data.py
"""

import math
from pathlib import Path
import numpy as np

OUT = Path("data/sdf/results")
OUT.mkdir(parents=True, exist_ok=True)


def solve_capped_1d(L, gamma_p, sigma=0.16, nu=0.02):
    """Exact stationary moments of 1D log-growth active (cap a<=L) vs myopic CRRA gamma_p."""
    L_eff = min(L, gamma_p)
    # Exact iff stationarity condition at w -> 0 using L_eff = min(L, gamma_p):
    #   (L_eff - 1) * sigma^2 * (gamma_p - (L_eff + 1)/2) > nu
    # (for L >= gamma_p, reduces to 0.5*(gamma_p - 1)^2 * sigma^2 > nu)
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
    # Aggregate variance-weighted effective risk aversion:
    #   bar_gamma_eff = E[d_t (b_t - sigma^2)] / E[Theta_t^2] = 1 + E[R^coll] / E[Theta^2]
    gam_eff = 1.0 + E_Rc / (2.0 * E_half_Th2)
    gam_eff_check = E((a_g - 1.0) * (b_g - sigma**2)) / (2.0 * E_half_Th2)
    assert abs(gam_eff - gam_eff_check) < 1e-10
    P_bind = E((w_g < w_bind).astype(float))
    # Exact stationary left-tail exponent of w near 0: alpha_cap = 2 * mu_0 / sigma_0^2
    # where mu_0 = g_max - nu and sigma_0 = (L_eff - 1)*sigma
    alpha_cap = 2.0 * (g_max - nu) / (((L_eff - 1.0) * sigma) ** 2)

    if L < 50:
        b_exact_formula = 0.5 * (L + 1.0) * sigma**2 + nu / (L - 1.0) - E_slack
        assert abs(E_b - b_exact_formula) < 1e-6, f"Cor 2.5 mismatch: {E_b} vs {b_exact_formula}"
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

    log("=== TABLE 1: LEVERAGE-CAPPED EQUILIBRIUM (sigma=16%, nu=2%, gamma_a=1) ===")
    for gp in [3.0, 5.0, 10.0]:
        for L in [1.5, 2.0, 3.0, 100.0]:
            r = solve_capped_1d(L, gp, sigma, nu)
            Ls = f"{L:.1f}" if L < 50 else "inf"
            log(f"  gp={gp:4.1f}, L={Ls:>3}: w_bind={100*r['w_bind']:5.1f}%, P_bind={100*r['P_bind']:5.1f}%, "
                f"E[b]={100*r['E_b']:5.2f}%, SR={r['E_SR']:.3f}, RMS(Th)={100*r['RMS_Th']:5.2f}%, "
                f"RMS(gap)={100*r['RMS_gap']:5.2f}%, 0.5Th2={100*r['half_Th2']:.2f}%, Rcoll={100*r['R_coll']:.2f}%, "
                f"bar_gam_eff={r['gam_eff']:.2f}, alpha_cap={r['alpha_cap']:.2f}")

    # Dual-Currency Flip (Unconstrained Tree Economy phi=0.6 vs Capped L=2.0, gamma_p=10)
    s_tree = 0.40 * 0.16
    y_g = np.linspace(-20.0, -1e-4, 50000)
    w_g = np.exp(y_g)
    Th = (1.0 / w_g - 1.0) * s_tree
    integ = 1.0 - 2.0 * nu / (Th**2)
    ref = np.argmin(np.abs(w_g - 0.3))
    dy = np.diff(y_g)
    cum = np.zeros_like(y_g)
    cum[1:] = np.cumsum(0.5 * (integ[:-1] + integ[1:]) * dy)
    cum -= cum[ref]
    lpy = cum - 2.0 * np.log(Th)
    lpy -= np.max(lpy)
    py = np.exp(lpy)
    py /= np.trapezoid(py, y_g)
    E_w = float(np.trapezoid(w_g * py, y_g))
    E_inv_w = float(np.trapezoid((1.0 / w_g) * py, y_g))
    E_log_w = float(np.trapezoid(y_g * py, y_g))
    dkl_fixed = math.log(E_inv_w) + E_log_w
    dkl_stat = math.log(E_w) + math.log(E_inv_w)

    r_cap2 = solve_capped_1d(2.0, 10.0, sigma, nu)
    kl_cap2 = 0.5 * (r_cap2["RMS_gap"] ** 2)

    with open(OUT / "fig_fc_dual.dat", "w") as f:
        f.write("T kl_uncon bub_uncon kl_cap2\n")
        for T in [5, 6, 8, 10, 12, 15, 20, 25, 30, 40, 50, 60, 80, 100]:
            kl_u = min(nu, dkl_fixed / T)
            bub_u = nu - kl_u
            f.write(f"{T} {100*kl_u:.4f} {100*bub_u:.4f} {100*kl_cap2:.4f}\n")
    log(f"\nDual-currency flip (phi=0.6, sigma=16%, nu=2%):")
    log(f"  Fixed w_0 limit:      dkl_fixed = {dkl_fixed:.4f} nats (30y: {100*dkl_fixed/30:.2f}%/yr, 100y: {100*dkl_fixed/100:.2f}%/yr)")
    log(f"  Stationary w_0 ~ pi:  dkl_stat  = {dkl_stat:.4f} nats (30y: {100*dkl_stat/30:.2f}%/yr, 100y: {100*dkl_stat/100:.2f}%/yr)")
    log(f"  Capped L=2.0 (gp=10): kl_cap2   = {100*kl_cap2:.2f}%/yr (bubble = 0.00%/yr)")

    (OUT / "flagship_summary.txt").write_text("\n".join(log_lines) + "\n")
    log("\nWrote theory .dat files (fig_fc_leverage.dat, fig_fc_dual.dat) and flagship_summary.txt.")


if __name__ == "__main__":
    main()
