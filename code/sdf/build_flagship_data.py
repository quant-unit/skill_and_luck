#!/usr/bin/env python3
"""
Generate all verified numerical tables and PGFPlots .dat files for the flagship
paper "Flow-Clearing Asset Pricing" (tex/flow_clearing/).

Outputs written to data/sdf/results/:
  - fig_fc_leverage.dat       (Figure 1a: Preference-free equity premium & gamma_eff vs L)
  - fig_fc_dual.dat           (Figure 1b: Dual-currency flip KL rate vs Bubble rate over T)
  - fig_fc_bound.dat          (Figure 2a: Real-data all-deflator bound G_k(w_0, s^2 T))
  - fig_fc_threshold.dat      (Figure 2b: Critical return speed h_crit(w)=s^2/(2w) vs HKM)
  - fig_fc_quintiles.dat      (Figure 3a: 12m US equity excess return & SR by HKM w quintile)
  - fig_fc_credit_bins.dat    (Figure 3b: 55-yr Moody's BAA-AAA spread vs 1/w_t binned)
  - fig_fc_global100.dat      (Figure 4a: Global 100 Size x BM predicted vs realized returns)
  - fig_fc_z1_series.dat      (Figure 4b: Fed Z.1 household phi_t & MF share of MF+ETF)
  - flagship_summary.txt      (Complete verified numerical ledger for all prose & tables)

Run: python3 code/sdf/build_flagship_data.py
"""

import csv
import math
from pathlib import Path
import numpy as np

OUT = Path("data/sdf/results")
OUT.mkdir(parents=True, exist_ok=True)


def norm_cdf(x):
    return 0.5 * (1.0 + math.erf(x / math.sqrt(2.0)))


def G_k(w, v, k):
    if w >= 1.0 or v <= 0.0:
        return 1.0
    y = -math.log(1.0 - w)
    sv = math.sqrt(v)
    return norm_cdf((0.5 * k * v + y) / sv) - ((1.0 - w) ** k) * norm_cdf((0.5 * k * v - y) / sv)


def solve_capped_1d(L, gamma_p, sigma=0.16, nu=0.02):
    """Exact stationary moments of 1D log-growth active (cap a<=L) vs CRRA gamma_p."""
    # Exact stationary feasibility condition at w -> 0:
    #   (L-1)*sigma^2*(gamma_p - (L+1)/2) > nu  (for L < gamma_p)
    #   0.5*(gamma_p - 1)^2 * sigma^2 > nu      (for L >= gamma_p)
    g_max = (L - 1.0) * (sigma**2) * (gamma_p - 0.5 * (L + 1.0)) if L < gamma_p else 0.5 * ((gamma_p - 1.0) ** 2) * (sigma**2)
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
    gam_eff = E(b_g - sigma**2) / E((a_g - 1.0) * sigma**2)
    P_bind = E((w_g < w_bind).astype(float))
    # Verify exact Corollary 2.3 identity for finite L
    if L < 50:
        b_exact_formula = 0.5 * (L + 1.0) * sigma**2 + nu / (L - 1.0) - E_slack
        assert abs(E_b - b_exact_formula) < 1e-6, f"Cor 2.3 mismatch: {E_b} vs {b_exact_formula}"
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
    }


def load_fred_monthly_eom(path):
    by_ym = {}
    with open(path) as f:
        r = csv.reader(f)
        next(r)
        for row in r:
            if len(row) < 2 or not row[1] or row[1] == ".":
                continue
            try:
                val = float(row[1])
            except ValueError:
                continue
            d = row[0].strip()
            by_ym[int(d[:4]) * 100 + int(d[5:7])] = val
    return by_ym


def load_fred_quarterly(path):
    m = {}
    with open(path) as f:
        r = csv.reader(f)
        next(r)
        for row in r:
            if len(row) >= 2 and row[1] and row[1] != ".":
                try:
                    m[row[0].strip()] = float(row[1])
                except ValueError:
                    pass
    return m


def load_hkm_monthly(path):
    seen = set()
    rows = []
    with open(path) as f:
        r = csv.reader(f)
        next(r)
        for row in r:
            if len(row) < 5:
                continue
            try:
                ym = int(row[0].strip())
                vals = [float(x) for x in row[1:5]]
            except ValueError:
                continue
            if ym not in seen:
                seen.add(ym)
                rows.append((ym, vals))
    rows.sort(key=lambda t: t[0])
    return np.array([t[0] for t in rows]), np.array([t[1] for t in rows])


def load_ff_monthly(path, first_table_only=True):
    rows = []
    headers = None
    with open(path) as f:
        for line in f:
            s = line.strip()
            if not s:
                if rows and first_table_only:
                    break
                continue
            parts = [p.strip() for p in s.split(",")]
            if parts[0].isdigit() and len(parts[0]) == 6:
                rows.append((int(parts[0]), [float(x) / 100.0 for x in parts[1:]]))
            elif headers is None and len(parts) >= 2 and parts[0] == "":
                headers = parts[1:]
    return np.array([r[0] for r in rows]), headers, np.array([r[1] for r in rows])


def nw_ols(y, X, lags=12):
    XtX_inv = np.linalg.inv(X.T @ X)
    b = XtX_inv @ (X.T @ y)
    e = y - X @ b
    S = (X * e[:, None]).T @ (X * e[:, None])
    for l in range(1, lags + 1):
        wl = 1.0 - l / (lags + 1.0)
        G = (X[l:] * e[l:, None]).T @ (X[:-l] * e[:-l, None])
        S += wl * (G + G.T)
    se = np.sqrt(np.diag(XtX_inv @ S @ XtX_inv))
    r2 = 1.0 - np.var(e) / np.var(y)
    return b, se, b / se, r2


def main():
    log_lines = []

    def log(s=""):
        print(s)
        log_lines.append(s)

    # ------------------------------------------------------------------
    # FIGURE 1a: Equity Premium & Effective Risk Aversion vs Leverage Cap L
    # ------------------------------------------------------------------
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
                f"RMS(gap)={100*r['RMS_gap']:5.2f}%, 0.5Th2={100*r['half_Th2']:.2f}%, Rcoll={100*r['R_coll']:.2f}%, gam_eff={r['gam_eff']:.2f}")

    # ------------------------------------------------------------------
    # FIGURE 1b: Dual-Currency Flip (Unconstrained Bubble vs Capped L=2.0)
    # ------------------------------------------------------------------
    # Unconstrained tree economy (sigma=0.16, phi=0.60, nu=0.02)
    s_tree = 0.40 * 0.16
    y_g = np.linspace(-18.0, -1e-4, 50000)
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
    E_inv_w = float(np.trapezoid((1.0 / w_g) * py, y_g))
    E_log_w = float(np.trapezoid(y_g * py, y_g))
    dkl_inf = math.log(E_inv_w) + E_log_w  # 0.0916 nats

    # Capped L=2.0, gamma_p=10: true martingale, constant KL rate = 0.5*E[|th_gap|^2], bubble=0
    r_cap2 = solve_capped_1d(2.0, 10.0, sigma, nu)
    kl_cap2 = 0.5 * (r_cap2["RMS_gap"] ** 2)

    with open(OUT / "fig_fc_dual.dat", "w") as f:
        f.write("T kl_uncon bub_uncon kl_cap2\n")
        for T in [5, 6, 8, 10, 12, 15, 20, 25, 30, 40, 50, 60, 80, 100]:
            kl_u = min(nu, dkl_inf / T)
            bub_u = nu - kl_u
            f.write(f"{T} {100*kl_u:.4f} {100*bub_u:.4f} {100*kl_cap2:.4f}\n")
    log(f"\nDual-currency flip: dkl_inf = {dkl_inf:.4f} nats, kl_cap2 = {100*kl_cap2:.2f}%/yr")

    # ------------------------------------------------------------------
    # FIGURE 2a & 2b: Real-Data Bound G_k and Critical Return Speed h_crit(w)
    # ------------------------------------------------------------------
    H_emp = 0.0037
    s_mean, s_min, s_spec, s_hyp = 0.121, 0.082, 0.160, 0.064
    with open(OUT / "fig_fc_bound.dat", "w") as f:
        f.write("T g_z1mean g_z1min g_spec g_hyp\n")
        for T in [0.5, 1, 2, 3, 5, 7, 10, 15, 20, 25, 30, 40, 50]:
            g1 = G_k(0.30, s_mean**2 * T, 1.0 + 2 * H_emp / s_mean**2)
            g2 = G_k(0.30, s_min**2 * T, 1.0 + 2 * H_emp / s_min**2)
            g3 = G_k(0.30, s_spec**2 * T, 1.0 + 2 * H_emp / s_spec**2)
            g4 = G_k(0.30, s_hyp**2 * T, 1.0 + 2 * 0.03 / s_hyp**2)
            f.write(f"{T:.1f} {100*g1:.3f} {100*g2:.3f} {100*g3:.3f} {100*g4:.3f}\n")

    with open(OUT / "fig_fc_threshold.dat", "w") as f:
        f.write("w h_mean h_min h_spec\n")
        for w in [0.02, 0.025, 0.035, 0.05, 0.075, 0.10, 0.15, 0.20, 0.25, 0.30, 0.40]:
            f.write(f"{100*w:.2f} {100*s_mean**2/(2*w):.3f} {100*s_min**2/(2*w):.3f} {100*s_spec**2/(2*w):.3f}\n")

    # ------------------------------------------------------------------
    # FIGURE 3a & 3b: HKM Quintiles & 55-yr BAA-AAA Credit Spread vs 1/w
    # ------------------------------------------------------------------
    hkm_d, hkm_v = load_hkm_monthly("data/sdf/empirical/hkm_monthly.csv")
    d3, _, x3 = load_ff_monthly("data/gop/raw/F-F_Research_Data_Factors/F-F_Research_Data_Factors.csv")
    c_hf = np.intersect1d(hkm_d, d3)
    w_hf = hkm_v[np.searchsorted(hkm_d, c_hf), 0]
    mkt_hf = x3[np.searchsorted(d3, c_hf), 0]

    fwd12 = np.array([np.sum(mkt_hf[i + 1 : i + 13]) for i in range(len(mkt_hf) - 12)])
    wf = w_hf[:-12]
    qs = np.percentile(wf, [0, 20, 40, 60, 80, 100])
    with open(OUT / "fig_fc_quintiles.dat", "w") as f:
        f.write("q w_mid ret12 sr12\n")
        for k in range(5):
            mask = (wf >= qs[k]) & (wf <= qs[k + 1] if k == 4 else wf < qs[k + 1])
            m12 = float(np.mean(fwd12[mask]))
            s12 = float(np.std(fwd12[mask]))
            f.write(f"{k+1} {100*np.median(wf[mask]):.2f} {100*m12:.2f} {m12/s12:.3f}\n")

    baa = load_fred_monthly_eom("data/sdf/empirical/fred_baa.csv")
    aaa = load_fred_monthly_eom("data/sdf/empirical/fred_aaa.csv")
    defsp = {ym: baa[ym] - aaa[ym] for ym in set(baa) & set(aaa)}
    c_cr = np.array(sorted(set(hkm_d) & set(defsp)))
    w_cr = hkm_v[np.searchsorted(hkm_d, c_cr), 0]
    inv_w = 1.0 / w_cr
    sp = np.array([defsp[ym] for ym in c_cr])
    b_cr, _, t_cr, r2_cr = nw_ols(sp, np.column_stack([np.ones(len(sp)), inv_w]), lags=12)

    # 10 equal-count decile bins of 1/w_t for clean visual scatter + OLS line
    deciles = np.percentile(inv_w, np.linspace(0, 100, 11))
    with open(OUT / "fig_fc_credit_bins.dat", "w") as f:
        f.write("inv_w sp_mean sp_fit\n")
        for k in range(10):
            mask = (inv_w >= deciles[k]) & (inv_w <= deciles[k + 1] if k == 9 else inv_w < deciles[k + 1])
            xm = float(np.mean(inv_w[mask]))
            ym_val = float(np.mean(sp[mask]))
            yf = float(b_cr[0] + b_cr[1] * xm)
            f.write(f"{xm:.3f} {ym_val:.4f} {yf:.4f}\n")
    log(f"\nBAA-AAA credit spread on 1/w_t: intercept={b_cr[0]:.3f}%, slope={b_cr[1]:.4f}% per unit 1/w, R2={100*r2_cr:.1f}%, NW t={t_cr[1]:.2f}")

    # ------------------------------------------------------------------
    # FIGURE 4a: Global 100 Size x BM Predicted vs Realized Returns
    # ------------------------------------------------------------------
    regions = [
        ("US", "data/gop/raw/25_Portfolios_5x5/25_Portfolios_5x5.csv"),
        ("EU", "data/gop/raw/Europe_25_Portfolios_ME_BE-ME/Europe_25_Portfolios_ME_BE-ME.csv"),
        ("JP", "data/gop/raw/Japan_25_Portfolios_ME_BE-ME/Japan_25_Portfolios_ME_BE-ME.csv"),
        ("AP", "data/gop/raw/Asia_Pacific_ex_Japan_25_Portfolios_ME_BE-ME/Asia_Pacific_ex_Japan_25_Portfolios_ME_BE-ME.csv"),
    ]
    reg_loaded = []
    common_g = None
    for code, path in regions:
        dp, _, xp = load_ff_monthly(path)
        reg_loaded.append((code, dp, xp))
        cm = np.intersect1d(np.intersect1d(dp, hkm_d), d3)
        cm = cm[cm >= 199007]
        common_g = cm if common_g is None else np.intersect1d(common_g, cm)
    M_g = x3[np.searchsorted(d3, common_g), 0]
    RF_g = x3[np.searchsorted(d3, common_g), 3]
    W_g = hkm_v[np.searchsorted(hkm_d, common_g), 1]

    E_list = []
    reg_tags = []
    for code, dp, xp in reg_loaded:
        P = xp[np.searchsorted(dp, common_g)]
        E_list.append(P - RF_g[:, None])
        reg_tags.extend([code] * P.shape[1])
    E_100 = np.hstack(E_list)
    mu_100 = 12.0 * np.mean(E_100, axis=0)
    B_fc = np.linalg.lstsq(np.column_stack([np.ones(len(M_g)), M_g, W_g]), E_100, rcond=None)[0][1:]
    lam_fc = np.linalg.lstsq(B_fc.T, mu_100, rcond=None)[0]
    pred_100 = B_fc.T @ lam_fc
    r2_g100 = 1.0 - np.var(mu_100 - pred_100) / np.var(mu_100)
    with open(OUT / "fig_fc_global100.dat", "w") as f:
        f.write("pred real reg\n")
        for p_v, r_v, tag in zip(pred_100, mu_100, reg_tags):
            f.write(f"{100*p_v:.3f} {100*r_v:.3f} {tag}\n")
    log(f"Global 100 Size x BM (1990-2025, 419 mos): R2={100*r2_g100:.1f}%, lam_m={100*lam_fc[0]:.2f}%, lam_w={100*lam_fc[1]:.2f}%")

    # ------------------------------------------------------------------
    # FIGURE 4b: Fed Z.1 Household Share phi_t (1945-2026) & MF Share (2005-2026)
    # ------------------------------------------------------------------
    hh = load_fred_quarterly("data/sdf/empirical/fred_hh_eq_share.csv")
    etf_l = load_fred_quarterly("data/sdf/empirical/fred_etf_eq_lvl.csv")
    mf_l = load_fred_quarterly("data/sdf/empirical/fred_mf_eq_lvl.csv")
    all_d = sorted(hh.keys())
    with open(OUT / "fig_fc_z1_series.dat", "w") as f:
        f.write("year phi_hh mf_share\n")
        for d in all_d:
            yr = int(d[:4]) + (int(d[5:7]) - 1) / 12.0
            phi_v = hh[d]
            if d >= "2005-01-01" and d in etf_l and d in mf_l and (etf_l[d] + mf_l[d]) > 0:
                mfs = 100.0 * mf_l[d] / (etf_l[d] + mf_l[d])
                f.write(f"{yr:.3f} {phi_v:.2f} {mfs:.2f}\n")
            else:
                f.write(f"{yr:.3f} {phi_v:.2f} nan\n")

    (OUT / "flagship_summary.txt").write_text("\n".join(log_lines) + "\n")
    log("\nWrote all 8 flagship .dat files and flagship_summary.txt successfully.")


if __name__ == "__main__":
    main()
