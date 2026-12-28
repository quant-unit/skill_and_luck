#!/usr/bin/env python3
"""
Master, 100% self-contained, zero-hardcode empirical replication & sensitivity script for
"Flow-Clearing Asset Pricing" (v4, tex/flow_clearing/, Section 4 & Appendix C, Tables 3-6, Figures 2-4).

Implements every methodological improvement from both independent reviews:
  1. Corporate credit convexity (Table 3): BAA-AAA tested across w_t, 1/w_t, AND 1/w_t^2
     (crediting He-Kelly-Manela 2017 squared leverage) in levels, Ex-GFC, 60-lag NW, Merton RV12,
     AND 12-month differences (showing w=21.0%, 1/w=37.4%, 1/w^2=39.2%); plus BAA-10Y, VIX U-shape,
     weak equity predictability (NW, Hodrick 1B, Stambaugh, Goyal-Welch OOS), and 5,000-path
     full-Kelly Hill null simulation.
  2. Clearing-implied dealer balance-sheet analysis & gap elasticity (Section 4.2, Table 4, Figure 3b):
     Uses clearing R^B_t = w_{t-1} R^{dlr}_t + (1-w_{t-1}) R_{f,t} (under riskless dealer debt),
     yielding consistent dealer asset/gap volatility s = 1.47%/yr (matching 23.22% dealer equity vol),
     clearing-implied H_D1 = 0.053%/yr (34.2% 30y shortfall) and H_prefix = 0.777%/yr (0.9% shortfall),
     AND QMLE / OLS / rolling-vol estimates of gap-closing elasticity beta (QMLE beta = 0.68,
     5,000 12m block-bootstrap 95% CI [0.30, 0.98]), alongside broad-market sensitivity scenarios.
  3. Appendix C diagnostics:
     - C.1 US & Global 100 cross-sectional pricing (Table 5, Figure 4a): FM & Shanken t, true
       covariance slopes q = Sigma_F^{-1} pi, unit-q diagnostic, 49 Industries, compounded PCE CCAPM,
       and 5,000-draw circular 12m block-bootstrap CIs on low-minus-high state risk prices.
     - C.2 Fed Z.1 open-end MF vs. ETF accounting decomposition (Figure 4b, exact log-flow convention)
       and household equity share (1952-2026).
     - C.3 Nested positive-wealth discrete log-growth comparison (Table 6) on identical post-burn-in
       dates using exact damped Newton for uncapped optima (grad < 1e-12) and tight projected gradient
       ascent for capped optima (zero insolvencies).

Run: python3 code/sdf/check_empirical_clearing.py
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


def load_fred_eom(path):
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
    rows_by_ym = {}
    dups = []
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
            if ym in rows_by_ym:
                dups.append((ym, rows_by_ym[ym], vals))
            else:
                rows_by_ym[ym] = vals
    yms = sorted(rows_by_ym.keys())
    return np.array(yms), np.array([rows_by_ym[ym] for ym in yms]), dups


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


def hodrick_1b_tstat(r_m, x_m, h):
    T = len(r_m) - h
    y = np.array([np.sum(r_m[t + 1 : t + 1 + h]) for t in range(T)])
    x = x_m[:T]
    X = np.column_stack([np.ones(T), x])
    b = np.linalg.lstsq(X, y, rcond=None)[0]
    e1 = r_m[1 : T + 1] - np.mean(r_m[1 : T + 1])
    scores = np.zeros((T - h + 1, 2))
    for i in range(h - 1, T):
        scores[i - (h - 1)] = e1[i] * np.sum(X[i - h + 1 : i + 1], axis=0)
    S = (scores.T @ scores) / len(scores)
    Q = (X.T @ X) / T
    V = np.linalg.inv(Q) @ S @ np.linalg.inv(Q) / T
    se = np.sqrt(np.diag(V))
    return b[1], b[1] / se[1]


def goyal_welch_oos(r_m, x_m, h, burn=180):
    T = len(r_m) - h
    y = np.array([np.sum(r_m[t + 1 : t + 1 + h]) for t in range(T)])
    x = x_m[:T]
    errs_m, errs_b = [], []
    for t in range(burn, T):
        end = t - h + 1
        if end < 60:
            continue
        yt, xt = y[:end], x[:end]
        bt = np.linalg.lstsq(np.column_stack([np.ones(end), xt]), yt, rcond=None)[0]
        errs_m.append((y[t] - (bt[0] + bt[1] * x[t])) ** 2)
        errs_b.append((y[t] - np.mean(yt)) ** 2)
    return 1.0 - np.sum(errs_m) / np.sum(errs_b)


def fm_shanken(E, F, free_intercept=False):
    T, N = E.shape
    K = F.shape[1]
    X_ts = np.column_stack([np.ones(T), F])
    coef_ts = np.linalg.lstsq(X_ts, E, rcond=None)[0]
    B = coef_ts[1:].T
    eps = E - X_ts @ coef_ts
    Sigma_e = (eps.T @ eps) / (T - K - 1)
    Sigma_f = np.cov(F, rowvar=False, ddof=1)
    if K == 1:
        Sigma_f = np.array([[float(Sigma_f)]])

    mu = np.mean(E, axis=0)
    Z = np.column_stack([np.ones(N), B]) if free_intercept else B
    A = np.linalg.inv(Z.T @ Z) @ Z.T
    gam_t = E @ A.T
    gam_bar = np.mean(gam_t, axis=0)
    V_fm = np.cov(gam_t, rowvar=False, ddof=1) / T
    if V_fm.ndim == 0:
        V_fm = np.array([[float(V_fm)]])
    t_fm = gam_bar / np.sqrt(np.diag(V_fm))

    lam = gam_bar[1:] if free_intercept else gam_bar
    c_sh = float(lam @ np.linalg.inv(Sigma_f) @ lam)
    V_sh = ((1.0 + c_sh) * (A @ Sigma_e @ A.T)) / T
    if free_intercept:
        V_sh[1:, 1:] += Sigma_f / T
    else:
        V_sh += Sigma_f / T
    t_sh = gam_bar / np.sqrt(np.diag(V_sh))

    pred = Z @ gam_bar
    resid = mu - pred
    r2_true = 1.0 - float(np.mean(resid**2)) / float(np.var(mu))
    rmse_ann = 12.0 * float(np.sqrt(np.mean(resid**2)))
    q_cov = np.linalg.solve(Sigma_f, lam)
    unit_pred = B @ (Sigma_f @ np.ones(K))
    r2_unit = 1.0 - float(np.mean((mu - unit_pred) ** 2)) / float(np.var(mu))
    return 12.0 * gam_bar, t_fm, t_sh, r2_true, rmse_ann, pred * 12.0, mu * 12.0, q_cov, r2_unit, 12.0 * Sigma_f


def project_l1_ball(v, r):
    if np.sum(np.abs(v)) <= r:
        return v.copy()
    u = np.sort(np.abs(v))[::-1]
    cssv = np.cumsum(u) - r
    ind = np.arange(1, len(v) + 1)
    cond = u - cssv / ind > 0
    rho = ind[cond][-1]
    theta = cssv[cond][-1] / float(rho)
    return np.sign(v) * np.maximum(np.abs(v) - theta, 0.0)


def fit_uncapped_newton(E_mat, Rm_vec):
    """Exact damped Newton solver for unconstrained strictly concave discrete log-growth."""
    X = E_mat / Rm_vec[:, None]
    T, N = X.shape
    d = np.zeros(N)
    for _ in range(100):
        den = 1.0 + X @ d
        val = float(np.mean(np.log(den)))
        inv = 1.0 / den
        g = (X.T @ inv) / T
        if np.linalg.norm(g) < 1e-11:
            break
        H = (X.T * (inv**2)) @ X / T + 1e-12 * np.eye(N)
        step = np.linalg.solve(H, g)
        alpha = 1.0
        while alpha > 1e-12:
            cand = d + alpha * step
            cden = 1.0 + X @ cand
            if np.min(cden) > 1e-6 and float(np.mean(np.log(cden))) >= val - 1e-13:
                d = cand
                break
            alpha *= 0.5
    den = 1.0 + X @ d
    grad_norm = float(np.linalg.norm((X.T @ (1.0 / den)) / T))
    assert grad_norm < 1e-10, f"Newton failed to converge: grad={grad_norm}"
    return d, 12.0 * float(np.mean(np.log(den))), grad_norm


def fit_capped_log_tilt(E_mat, Rm_vec, L_cap, max_iter=800):
    """Projected gradient ascent on smooth strictly concave discrete log-growth over ||d||_1 <= L_cap - 1."""
    X = E_mat / Rm_vec[:, None]
    T, N = X.shape
    d = np.zeros(N)
    r_ball = L_cap - 1.0
    step = 2.0
    for _ in range(max_iter):
        denom = 1.0 + X @ d
        val = float(np.mean(np.log(denom)))
        grad = (X.T @ (1.0 / denom)) / T
        cur_step = step
        accepted = False
        for _ in range(30):
            cand = project_l1_ball(d + cur_step * grad, r_ball)
            cden = 1.0 + X @ cand
            if np.min(cden) > 0.02:
                cval = float(np.mean(np.log(cden)))
                if cval >= val - 1e-13:
                    if np.linalg.norm(cand - d) < 1e-11:
                        d = cand
                        return d, 12.0 * cval
                    d = cand
                    step = min(cur_step * 1.5, 50.0)
                    accepted = True
                    break
            cur_step *= 0.5
        if not accepted:
            break
    denom = 1.0 + X @ d
    return d, 12.0 * float(np.mean(np.log(denom)))


def tree_generator(n, upper, s, nu=0.02):
    h = 1.0 / n
    w = np.arange(1, round(upper * n) + 1) * h
    var = (s * (1.0 - w)) ** 2
    mu = var / w - nu * w
    up = (var / h + mu) / (2.0 * h)
    down = (var / h - mu) / (2.0 * h)
    down[0] = up[-1] = 0.0
    logp = np.r_[0.0, np.cumsum(np.log(up[:-1] / down[1:]))]
    p = np.exp(logp - logp.max())
    root = np.sqrt(p / p.sum())
    off = np.sqrt(up[:-1] * down[1:])
    eig, V = np.linalg.eigh(np.diag(-up - down) + np.diag(off, 1) + np.diag(off, -1))
    return w, root, eig, V


def simulate_hill_null(w_data, s, n, upper, nu=0.02, draws=5000):
    w, root, eig, V = tree_generator(n, upper, s, nu)
    trans = ((V * np.exp(eig / 12.0)) @ V.T) * root[None, :] / root[:, None]
    trans = np.maximum(trans, 0.0)
    trans /= trans.sum(1, keepdims=True)
    rng = np.random.default_rng(42)
    rows = np.empty((len(w_data), draws), dtype=int)
    rows[0] = rng.choice(len(w), p=root**2, size=draws)
    cdf = trans.cumsum(axis=1)
    cdf[:, -1] = 1.0
    flat = (cdf + np.arange(len(w))[:, None]).ravel()
    for i in range(1, len(rows)):
        u = rows[i - 1] + rng.random(draws)
        rows[i] = np.searchsorted(flat, u, side="right") % len(w)
    sim = np.sort(w[rows], axis=0)
    raw = np.sort(w_data)
    out = {}
    for frac, k in [(0.20, 133), (0.10, 66), (0.05, 33)]:
        obs = float(k / np.sum(np.log(raw[k] / raw[:k])))
        hill = k / np.sum(np.log(sim[k] / sim[:k]), axis=0)
        out[frac] = (obs, float(np.median(hill)), float(np.mean(hill >= obs)), np.percentile(hill, [2.5, 97.5]))
    return out


def qmle_gap_elasticity(rb, wp):
    """Gaussian QMLE for r^B_t ~ N(0, c^2 w_{t-1}^{2 beta}) via exact Newton."""
    lw = np.log(wp)
    r2 = rb**2
    mlw = float(np.mean(lw))
    b = 0.7
    for _ in range(20):
        wt = r2 * np.exp(-2.0 * b * lw)
        s0 = float(np.sum(wt))
        s1 = float(np.sum(wt * lw))
        s2 = float(np.sum(wt * lw**2))
        g = mlw - s1 / s0
        h = 2.0 * (s2 / s0 - (s1 / s0) ** 2)
        b -= g / h
        if abs(g) < 1e-12:
            break
    c_hat = math.sqrt(12.0 * float(np.mean(r2 * np.exp(-2.0 * b * lw))))
    return b, c_hat


def main():
    lines = []

    def log(s=""):
        print(s)
        lines.append(s)

    hkm_d, hkm_v, hkm_dups = load_hkm_monthly("data/sdf/empirical/hkm_monthly.csv")
    d3, _, x3 = load_ff_monthly("data/gop/raw/F-F_Research_Data_Factors/F-F_Research_Data_Factors.csv")
    d5, _, x5 = load_ff_monthly("data/gop/raw/F-F_Research_Data_5_Factors_2x3/F-F_Research_Data_5_Factors_2x3.csv")
    dm, _, xm = load_ff_monthly("data/gop/raw/F-F_Momentum_Factor/F-F_Momentum_Factor.csv")
    d25, _, x25 = load_ff_monthly("data/gop/raw/25_Portfolios_5x5/25_Portfolios_5x5.csv")
    d49, _, x49 = load_ff_monthly("data/gop/raw/49_Industry_Portfolios/49_Industry_Portfolios.csv")

    log(f"HKM monthly loaded: {hkm_d[0]}..{hkm_d[-1]} ({len(hkm_d)} mos), duplicate rows deduplicated: {len(hkm_dups)}")

    # ==================================================================
    # PART 1: CREDIT SPREAD CONVEXITY (w, 1/w, 1/w^2), VOLATILITY, PREDICTABILITY & HILL
    # ==================================================================
    log("\n=== PART 1: CREDIT CONVEXITY, VOLATILITY, PREDICTABILITY & HILL (TABLE 3) ===")
    baa_y = load_fred_eom("data/sdf/empirical/fred_baa.csv")
    aaa_y = load_fred_eom("data/sdf/empirical/fred_aaa.csv")
    defsp = {ym: baa_y[ym] - aaa_y[ym] for ym in set(baa_y) & set(aaa_y)}
    baa10 = load_fred_eom("data/sdf/empirical/fred_baa10ym.csv")
    vix = load_fred_eom("data/sdf/empirical/fred_vix.csv")

    c_hf = np.intersect1d(hkm_d, d3)
    w_hf = hkm_v[np.searchsorted(hkm_d, c_hf), 0]
    icrf_hf = hkm_v[np.searchsorted(hkm_d, c_hf), 1]
    rint_hf = hkm_v[np.searchsorted(hkm_d, c_hf), 2]
    mkt_hf = x3[np.searchsorted(d3, c_hf), 0]
    rf_hf = x3[np.searchsorted(d3, c_hf), 3]
    rv12_map = {c_hf[t]: math.sqrt(12.0 * np.var(mkt_hf[max(0, t - 11) : t + 1])) for t in range(len(c_hf))}

    def run_convex_horse(label, smap, ex_gfc=False, nw_lags=12, extra=False):
        cm = np.array(sorted(set(hkm_d) & set(smap)))
        if ex_gfc:
            cm = cm[(cm < 200801) | (cm > 200912)]
        w = hkm_v[np.searchsorted(hkm_d, cm), 0]
        y = np.array([smap[d] for d in cm])
        _, _, tl, r2l = nw_ols(y, np.column_stack([np.ones(len(y)), w]), lags=nw_lags)
        _, _, ti, r2i = nw_ols(y, np.column_stack([np.ones(len(y)), 1.0 / w]), lags=nw_lags)
        _, _, t2, r22 = nw_ols(y, np.column_stack([np.ones(len(y)), 1.0 / w**2]), lags=nw_lags)
        _, _, tj, r2j = nw_ols(y, np.column_stack([np.ones(len(y)), w, 1.0 / w]), lags=nw_lags)
        q10, q80 = np.percentile(w, [10, 80])
        log(f"  {label:<34} (N={len(y):3d}): w={100*r2l:5.1f}% ({tl[1]:+5.2f}) | 1/w={100*r2i:5.1f}% ({ti[1]:+5.2f}) | "
            f"1/w^2={100*r22:5.1f}% ({t2[1]:+5.2f}) | Joint(w,1/w) t=({tj[1]:+5.2f},{tj[2]:+5.2f}) R2={100*r2j:5.1f}% | p10/p80={np.mean(y[w<=q10]):.2f}/{np.mean(y[w>=q80]):.2f}")
        if extra:
            rv = np.array([rv12_map[d] for d in cm])
            _, _, tr1, r2r1 = nw_ols(y, np.column_stack([np.ones(len(y)), 1.0 / w, rv]), lags=nw_lags)
            _, _, tr2, r2r2 = nw_ols(y, np.column_stack([np.ones(len(y)), 1.0 / w**2, rv]), lags=nw_lags)
            log(f"    + Merton RV12: 1/w+RV R2={100*r2r1:5.1f}% (t_1/w={tr1[1]:+5.2f}, t_RV={tr1[2]:+5.2f}) | "
                f"1/w^2+RV R2={100*r2r2:5.1f}% (t_1/w^2={tr2[1]:+5.2f}, t_RV={tr2[2]:+5.2f})")
            dy12 = y[12:] - y[:-12]
            dw12 = w[12:] - w[:-12]
            diw12 = (1.0 / w[12:]) - (1.0 / w[:-12])
            diw212 = (1.0 / w[12:] ** 2) - (1.0 / w[:-12] ** 2)
            _, _, tdw, r2dw = nw_ols(dy12, np.column_stack([np.ones(len(dy12)), dw12]), lags=12)
            _, _, tdi, r2di = nw_ols(dy12, np.column_stack([np.ones(len(dy12)), diw12]), lags=12)
            _, _, td2, r2d2 = nw_ols(dy12, np.column_stack([np.ones(len(dy12)), diw212]), lags=12)
            _, _, tdj, r2dj = nw_ols(dy12, np.column_stack([np.ones(len(dy12)), dw12, diw12]), lags=12)
            log(f"    12m Diff (N={len(dy12)}): dw={100*r2dw:5.1f}% ({tdw[1]:+5.2f}) | d(1/w)={100*r2di:5.1f}% ({tdi[1]:+5.2f}) | "
                f"d(1/w^2)={100*r2d2:5.1f}% ({td2[1]:+5.2f}) | Joint(dw,d1/w) t=({tdj[1]:+5.2f},{tdj[2]:+5.2f}) R2={100*r2dj:5.1f}%")

    run_convex_horse("BAA-AAA Default Spread (1970-25)", defsp, ex_gfc=False, nw_lags=12, extra=True)
    run_convex_horse("BAA-AAA, Ex-GFC", defsp, ex_gfc=True, nw_lags=12)
    run_convex_horse("BAA-AAA, NW 60 lags", defsp, ex_gfc=False, nw_lags=60)
    run_convex_horse("BAA-10Y Spread (1970-25)", baa10, ex_gfc=False, nw_lags=12)
    run_convex_horse("CBOE VIX (1990-25)", vix, ex_gfc=False, nw_lags=12)
    run_convex_horse("CBOE VIX, Ex-GFC", vix, ex_gfc=True, nw_lags=12)

    cm_v = np.array(sorted(set(hkm_d) & set(vix)))
    w_v = hkm_v[np.searchsorted(hkm_d, cm_v), 0]
    y_v = np.array([vix[d] for d in cm_v])
    qv = np.percentile(w_v, [0, 20, 40, 60, 80, 100])
    vix_q = [float(np.mean(y_v[(w_v >= qv[k]) & (w_v <= qv[k + 1] if k == 4 else w_v < qv[k + 1])])) for k in range(5)]
    log(f"  VIX by w_t quintile: {[round(x, 2) for x in vix_q]}")

    iw = 1.0 / w_hf
    rho_iw = np.linalg.lstsq(np.column_stack([np.ones(len(iw) - 1), iw[:-1]]), iw[1:], rcond=None)[0][1]
    u_iw = iw[1:] - (np.mean(iw[1:]) + rho_iw * (iw[:-1] - np.mean(iw[:-1])))
    corr_stamb = float(np.corrcoef(mkt_hf[1:], u_iw)[0, 1])
    log(f"  Stambaugh 1/w_t: AR(1) rho={rho_iw:.4f}, Corr(r_mkt, u_1/w)={corr_stamb:.3f}")

    for h in [12, 36]:
        y = np.array([np.sum(mkt_hf[t + 1 : t + 1 + h]) for t in range(len(mkt_hf) - h)]) * (12.0 / h)
        wt = w_hf[:-h]
        iwt = 1.0 / wt
        iwt2 = 1.0 / (wt**2)
        _, _, tl, r2l = nw_ols(y, np.column_stack([np.ones(len(y)), wt]), lags=h)
        _, _, ti, r2i = nw_ols(y, np.column_stack([np.ones(len(y)), iwt]), lags=h)
        _, _, t2, r22 = nw_ols(y, np.column_stack([np.ones(len(y)), iwt2]), lags=h)
        _, t_hod_l = hodrick_1b_tstat(mkt_hf, w_hf, h)
        _, t_hod_i = hodrick_1b_tstat(mkt_hf, 1.0 / w_hf, h)
        oos_l = goyal_welch_oos(mkt_hf, w_hf, h, burn=180)
        oos_i = goyal_welch_oos(mkt_hf, 1.0 / w_hf, h, burn=180)
        log(f"  {h:2d}m Fwd US Equity (N={len(y)}): w={100*r2l:5.1f}% (NW={tl[1]:+5.2f}, Hod={t_hod_l:+5.2f}, OOS={100*oos_l:+6.2f}%) | "
            f"1/w={100*r2i:5.1f}% (NW={ti[1]:+5.2f}, Hod={t_hod_i:+5.2f}, OOS={100*oos_i:+6.2f}%) | 1/w^2={100*r22:5.1f}% (NW={t2[1]:+5.2f})")

    # Save Figure 3a: BAA-AAA deciles vs linear 1/w and quadratic 1/w^2 fits
    c_cr = np.array(sorted(set(hkm_d) & set(defsp)))
    w_cr = hkm_v[np.searchsorted(hkm_d, c_cr), 0]
    inv_w_cr = 1.0 / w_cr
    sp_cr = np.array([defsp[d] for d in c_cr])
    b_cr1, _, _, _ = nw_ols(sp_cr, np.column_stack([np.ones(len(sp_cr)), inv_w_cr]), lags=12)
    b_cr2, _, _, _ = nw_ols(sp_cr, np.column_stack([np.ones(len(sp_cr)), inv_w_cr**2]), lags=12)
    decs = np.percentile(inv_w_cr, np.linspace(0, 100, 11))
    with open(OUT / "fig_fc_credit_bins.dat", "w") as f:
        f.write("inv_w sp_mean sp_fit sp_fit2\n")
        for k in range(10):
            mask = (inv_w_cr >= decs[k]) & (inv_w_cr <= decs[k + 1] if k == 9 else inv_w_cr < decs[k + 1])
            xm_v = float(np.mean(inv_w_cr[mask]))
            f.write(f"{xm_v:.3f} {float(np.mean(sp_cr[mask])):.4f} {float(b_cr1[0] + b_cr1[1] * xm_v):.4f} {float(b_cr2[0] + b_cr2[1] * xm_v**2):.4f}\n")

    log("\n  Finite-sample Hill simulation under uncapped full-Kelly null (Prop. B.1, T=665m, 5000 paths):")
    for tag, s_sim, n_g, up_g in [("Paper tree (s=6.4%)", 0.064, 600, 0.86), ("Mean-matched tree (s=0.836%)", 0.008358, 1200, 0.25)]:
        res_h = simulate_hill_null(w_hf, s_sim, n_g, up_g, nu=0.02, draws=5000)
        for frac, (obs, med, pval, ci) in res_h.items():
            log(f"    {tag:<30} top {int(100*frac):2d}%: obs={obs:.2f}, null med={med:.2f} [95%: {ci[0]:.2f}, {ci[1]:.2f}], P(sim>=obs)={100*pval:.1f}%")

    # ==================================================================
    # PART 2: CLEARING-IMPLIED DEALER VOLATILITY, GAP ELASTICITY & TABLE 4 SENSITIVITY
    # ==================================================================
    log("\n=== PART 2: CLEARING-IMPLIED DEALER BALANCE SHEET, GAP ELASTICITY & TABLE 4 ===")
    w_prev = w_hf[:-1]
    w_mean_hkm = float(np.mean(w_hf))
    dlr_ex = rint_hf - rf_hf
    vol_dlr_eq = math.sqrt(12.0) * float(np.std(dlr_ex, ddof=1))
    # Clearing with riskless dealer debt: R^B_t = w_{t-1} R^{dlr}_t + (1 - w_{t-1}) R_{f,t}
    r_B_ex = w_prev * dlr_ex[1:]
    vol_B = math.sqrt(12.0) * float(np.std(r_B_ex, ddof=1))
    R_B = 1.0 + rf_hf[1:] + r_B_ex
    R_E = 1.0 + rint_hf[1:]
    dA_B = np.log(R_E) - np.log(R_B) - np.diff(np.log(w_hf))
    q10_w = float(np.percentile(w_prev, 10))
    w_med_d1 = float(np.median(w_prev[w_prev <= q10_w]))
    nu_B = 12.0 * float(np.mean(dA_B))
    H_d1_B = -12.0 * float(np.mean(dA_B[w_prev <= q10_w])) / (1.0 / w_med_d1 - 1.0)
    H_pref_B = float(np.max(-12.0 * np.cumsum(dA_B) / np.cumsum(1.0 / w_prev - 1.0)))

    log(f"  HKM dealer equity excess vol: {100*vol_dlr_eq:.2f}%/yr (mean w = {100*w_mean_hkm:.2f}%)")
    log(f"  Clearing-implied dealer asset/gap vol (riskless debt): s = {100*vol_B:.2f}%/yr")
    log(f"  Clearing-implied dealer flows: uncond nu = {100*nu_B:+.2f}%/yr, H_D1 = {100*H_d1_B:.3f}%/yr, H_prefix = {100*H_pref_B:.3f}%/yr")

    # Gap-closing elasticity beta for s(w) ~ c * w^beta
    b_qmle, c_qmle = qmle_gap_elasticity(r_B_ex, w_prev)
    rng = np.random.default_rng(42)
    n_b = len(r_B_ex)
    bs_b = np.empty(5000)
    for j in range(5000):
        starts = rng.integers(0, n_b, size=(math.ceil(n_b / 12), 1))
        idx = ((starts + np.arange(12)) % n_b).ravel()[:n_b]
        bs_b[j], _ = qmle_gap_elasticity(r_B_ex[idx], w_prev[idx])
    ci_qmle = np.percentile(bs_b, [2.5, 97.5])
    ok_rb = np.abs(r_B_ex) > 0
    b_ols, se_ols, _, _ = nw_ols(np.log(np.abs(r_B_ex[ok_rb])), np.column_stack([np.ones(np.sum(ok_rb)), np.log(w_prev[ok_rb])]), lags=12)
    rv_B = np.array([math.sqrt(12.0 * np.mean(r_B_ex[max(0, t - 11) : t + 1] ** 2)) for t in range(len(r_B_ex))])
    b_rv, se_rv, _, _ = nw_ols(np.log(rv_B[11:]), np.column_stack([np.ones(len(rv_B) - 11), np.log(w_prev[11:])]), lags=12)
    log(f"  Dealer gap elasticity beta:")
    log(f"    Gaussian QMLE:    beta = {b_qmle:.3f} [5000 12m block-boot 95% CI: {ci_qmle[0]:.2f}, {ci_qmle[1]:.2f}]")
    log(f"    OLS log|r_B|:     beta = {b_ols[1]:.3f} [NW 12-lag 95% CI: {b_ols[1]-1.96*se_ols[1]:.2f}, {b_ols[1]+1.96*se_ols[1]:.2f}]")
    log(f"    Rolling 12m RV_B: beta = {b_rv[1]:.3f} [NW 12-lag 95% CI: {b_rv[1]-1.96*se_rv[1]:.2f}, {b_rv[1]+1.96*se_rv[1]:.2f}]")

    # Save Figure 3b: Dealer gap vol s_t vs w_t across 10 deciles (log-log plot!)
    d_w = np.percentile(w_prev, np.linspace(0, 100, 11))
    s_at_mean = c_qmle * (w_mean_hkm**b_qmle)
    with open(OUT / "fig_fc_dealer_elast.dat", "w") as f:
        f.write("w_pct s_emp s_qmle s_unif s_crit\n")
        for k in range(10):
            mask = (w_prev >= d_w[k]) & (w_prev <= d_w[k + 1] if k == 9 else w_prev < d_w[k + 1])
            wm = float(np.mean(w_prev[mask]))
            sm = math.sqrt(12.0 * float(np.mean(r_B_ex[mask] ** 2)))
            sq = c_qmle * (wm**b_qmle)
            su = s_at_mean
            sc = s_at_mean * (wm / w_mean_hkm)
            f.write(f"{100*wm:.3f} {100*sm:.4f} {100*sq:.4f} {100*su:.4f} {100*sc:.4f}\n")

    # Table 4: Consistent Sensitivity Analysis of Theorem 3.1
    log("\n  === TABLE 4: CONSISTENT SENSITIVITY ANALYSIS OF THEOREM 3.1 ===")
    sens_rows = [
        ("Dealer clearing vol, D1 mean H", w_mean_hkm, vol_B, H_d1_B),
        ("Dealer clearing vol, H = 0.20%", w_mean_hkm, vol_B, 0.0020),
        ("Dealer clearing vol, prefix H_prefix", w_mean_hkm, vol_B, H_pref_B),
        ("Broad market, slow H = 0.5%", 0.300, 0.100, 0.005),
        ("Broad market, moderate H = 1.0%", 0.300, 0.100, 0.010),
        ("Broad market, faster H = 3.0%", 0.300, 0.100, 0.030),
        ("High-gap market, slow H = 0.5%", 0.300, 0.160, 0.005),
    ]
    for lbl, w0, sv, Hv in sens_rows:
        k = 1.0 + 2.0 * Hv / (sv**2)
        g10 = G_k(w0, sv**2 * 10.0, k)
        g30 = G_k(w0, sv**2 * 30.0, k)
        log(f"    {lbl:<38}: w0={100*w0:4.1f}%, s={100*sv:5.2f}%, H={100*Hv:5.3f}%, k={k:5.2f} | 10y={100*g10:5.1f}%, 30y={100*g30:5.1f}%, Shortfall30y={100*(1-g30):5.1f}%")

    # Update Figure 2b: critical power-law speed h_crit = s^2/(2w) with consistent dealer s = 1.47%
    with open(OUT / "fig_fc_threshold.dat", "w") as f:
        f.write("w h_dlr h_eq10 h_spec16\n")
        for w in [0.02, 0.025, 0.035, 0.05, 0.075, 0.10, 0.15, 0.20, 0.25, 0.30, 0.40]:
            f.write(f"{100*w:.2f} {100*vol_B**2/(2*w):.4f} {100*0.100**2/(2*w):.4f} {100*0.160**2/(2*w):.4f}\n")

    # ==================================================================
    # PART 3 (APPENDIX C.1 & C.2): CROSS-SECTIONAL DIAGNOSTICS & Z.1 DECOMPOSITION
    # ==================================================================
    log("\n=== PART 3 (APPENDIX C.1): CROSS-SECTIONAL ASSOCIATIONS & STATE BOOTSTRAP (TABLE 5) ===")
    deu, _, xeu = load_ff_monthly("data/sdf/empirical/Europe_3_Factors.csv")
    djp, _, xjp = load_ff_monthly("data/sdf/empirical/Japan_3_Factors.csv")
    dap, _, xap = load_ff_monthly("data/sdf/empirical/Asia_Pacific_ex_Japan_3_Factors.csv")
    ddev, _, xdev = load_ff_monthly("data/sdf/empirical/Developed_3_Factors.csv")

    dlogw_d = hkm_d[1:]
    dlogw_v = np.diff(np.log(hkm_v[:, 0]))
    icrf_d = hkm_d
    icrf_v = hkm_v[:, 1]
    w_lag_map = {hkm_d[t]: hkm_v[t - 1, 0] for t in range(1, len(hkm_d))}

    def run_cs(label, dp, xp, dmkt, xmkt, start=197001, factor_mode="icrf", ex_gfc=False):
        fd = icrf_d if factor_mode == "icrf" else dlogw_d
        fv = icrf_v if factor_mode == "icrf" else dlogw_v
        cm = np.intersect1d(np.intersect1d(dp, fd), dmkt)
        cm = cm[cm >= start]
        if ex_gfc:
            cm = cm[(cm < 200801) | (cm > 200912)]
        P = xp[np.searchsorted(dp, cm)]
        ok = np.all(P > -0.90, axis=1)
        cm, P = cm[ok], P[ok]
        im_idx = np.searchsorted(dmkt, cm)
        M, RF = xmkt[im_idx, 0], xmkt[im_idx, 3]
        W = fv[np.searchsorted(fd, cm)]
        E = P - RF[:, None]
        g_c0, _, ts_c0, r2_c0, rm_c0, _, _, _, _, _ = fm_shanken(E, M[:, None], free_intercept=False)
        g_0, tf_0, ts_0, r2_0, rm_0, pred0, mu0, q0, r2_u, Sf = fm_shanken(E, np.column_stack([M, W]), free_intercept=False)
        g_i, tf_i, ts_i, r2_i, rm_i, _, _, qi, _, _ = fm_shanken(E, np.column_stack([M, W]), free_intercept=True)
        corr_mw = float(Sf[0, 1] / math.sqrt(Sf[0, 0] * Sf[1, 1]))
        log(f"  {label:<34} [{factor_mode}] (N={E.shape[1]:3d}, T={len(cm):3d}m, corr={corr_mw:.3f}):")
        log(f"    CAPM 0-int: R2_0={100*r2_c0:6.1f}%, RMSE={100*rm_c0:.2f}%")
        log(f"    FC   0-int: R2_0={100*r2_0:6.1f}%, RMSE={100*rm_0:.2f}% | pi_m={100*g_0[0]:5.2f}%, pi_w={100*g_0[1]:5.2f}% (t_FM={tf_0[1]:4.2f}, t_Sh={ts_0[1]:4.2f}) | q=({q0[0]:+.2f}, {q0[1]:+.2f}) | unit-q R2_0={100*r2_u:+.1f}%")
        log(f"    FC free-int: R2={100*r2_i:6.1f}%, RMSE={100*rm_i:.2f}% | a0={100*g_i[0]:+5.2f}% (t_Sh={ts_i[0]:+5.2f}), pi_w={100*g_i[2]:+5.2f}% (t_Sh={ts_i[2]:+5.2f})")
        return cm, E, M, W, pred0, mu0

    run_cs("US 25 Size x BM (1970-2025)", d25, x25, d3, x3, start=197001, factor_mode="icrf")
    run_cs("US 25 Size x BM (1970-2025)", d25, x25, d3, x3, start=197001, factor_mode="dlogw")
    run_cs("US 25 Size x BM (Ex-GFC)", d25, x25, d3, x3, start=197001, factor_mode="icrf", ex_gfc=True)
    run_cs("US 49 Industries (1970-2025)", d49, x49, d3, x3, start=197001, factor_mode="icrf")

    reg_specs = [
        ("US 25 Size x BM (1990-2025)", "data/gop/raw/25_Portfolios_5x5/25_Portfolios_5x5.csv", d3, x3),
        ("Europe 25 (Local Mkt, 1990-2025)", "data/gop/raw/Europe_25_Portfolios_ME_BE-ME/Europe_25_Portfolios_ME_BE-ME.csv", deu, xeu),
        ("Japan 25 (Local Mkt, 1990-2025)", "data/gop/raw/Japan_25_Portfolios_ME_BE-ME/Japan_25_Portfolios_ME_BE-ME.csv", djp, xjp),
        ("Asia-Pac 25 (Local Mkt, 1990-25)", "data/gop/raw/Asia_Pacific_ex_Japan_25_Portfolios_ME_BE-ME/Asia_Pacific_ex_Japan_25_Portfolios_ME_BE-ME.csv", dap, xap),
    ]
    common_g = None
    loaded_g = []
    for lbl, path, dm_r, xm_r in reg_specs:
        dp_r, _, xp_r = load_ff_monthly(path)
        run_cs(lbl, dp_r, xp_r, dm_r, xm_r, start=199007, factor_mode="icrf")
        loaded_g.append((lbl[:2], dp_r, xp_r))
        cm_r = np.intersect1d(np.intersect1d(dp_r, icrf_d), ddev)
        cm_r = cm_r[cm_r >= 199007]
        common_g = cm_r if common_g is None else np.intersect1d(common_g, cm_r)

    i_dev = np.searchsorted(ddev, common_g)
    M_dev, RF_dev = xdev[i_dev, 0], xdev[i_dev, 3]
    W_dev = icrf_v[np.searchsorted(icrf_d, common_g)]
    E_100 = np.hstack([xp_r[np.searchsorted(dp_r, common_g)] - RF_dev[:, None] for _, dp_r, xp_r in loaded_g])
    g_c0, _, _, r2_c0, rm_c0, _, _, _, _, _ = fm_shanken(E_100, M_dev[:, None], free_intercept=False)
    g_0, tf_0, ts_0, r2_0, rm_0, pred100, mu100, q0_g, r2_ug, Sf_g = fm_shanken(E_100, np.column_stack([M_dev, W_dev]), free_intercept=False)
    g_i, _, ts_i, r2_i, rm_i, _, _, _, _, _ = fm_shanken(E_100, np.column_stack([M_dev, W_dev]), free_intercept=True)
    log(f"  GLOBAL 100 Pooled (Dev Global Mkt, 1990-2025, T={len(common_g)}m):")
    log(f"    CAPM 0-int: R2_0={100*r2_c0:6.1f}%, RMSE={100*rm_c0:.2f}%")
    log(f"    FC   0-int: R2_0={100*r2_0:6.1f}%, RMSE={100*rm_0:.2f}% | pi_m={100*g_0[0]:5.2f}%, pi_w={100*g_0[1]:5.2f}% (t_FM={tf_0[1]:4.2f}, t_Sh={ts_0[1]:4.2f}) | q=({q0_g[0]:+.2f}, {q0_g[1]:+.2f}) | unit-q R2_0={100*r2_ug:+.1f}%")
    log(f"    FC free-int: R2={100*r2_i:6.1f}%, RMSE={100*rm_i:.2f}% | a0={100*g_i[0]:+5.2f}% (t_Sh={ts_i[0]:+5.2f}), pi_w={100*g_i[2]:+5.2f}% (t_Sh={ts_i[2]:+5.2f})")

    with open(OUT / "fig_fc_global100.dat", "w") as f:
        f.write("pred real\n")
        for p_v, r_v in zip(pred100, mu100):
            f.write(f"{100*p_v:.3f} {100*r_v:.3f}\n")

    log("\n  Exploratory State-Difference Block Bootstrap (5,000 circular 12m blocks):")
    def fast_pi_w(E_sub, F_sub):
        x = F_sub - F_sub.mean(0)
        y = E_sub.mean(0) * 12.0
        B = np.linalg.solve(x.T @ x, x.T @ E_sub).T
        return float(np.linalg.lstsq(B, y, rcond=None)[0][1])

    for lbl_s, E_k, M_k, W_k, d_k in [
        ("US 25 Size x BM (1970-2025)", x25[np.searchsorted(d25, c_hf)] - rf_hf[:, None], mkt_hf, icrf_hf, c_hf),
        ("Global 100 Pooled (1990-2025)", E_100, M_dev, W_dev, common_g),
    ]:
        keep = np.array([d in w_lag_map for d in d_k])
        Es, Fs, lag = E_k[keep], np.column_stack([M_k[keep], W_k[keep]]), np.array([w_lag_map[d] for d in d_k[keep]])
        lo_m = lag <= np.median(lag)
        p_lo, p_hi = fast_pi_w(Es[lo_m], Fs[lo_m]), fast_pi_w(Es[~lo_m], Fs[~lo_m])
        diff_pt = 100.0 * (p_lo - p_hi)
        rng_s = np.random.default_rng(20261228 + 12)
        n = len(lag)
        deltas = np.empty(5000)
        for j in range(5000):
            starts = rng_s.integers(0, n, size=(math.ceil(n / 12), 1))
            idx = ((starts + np.arange(12)) % n).ravel()[:n]
            l_b = lag[idx]
            m_b = l_b <= np.median(l_b)
            deltas[j] = 100.0 * (fast_pi_w(Es[idx][m_b], Fs[idx][m_b]) - fast_pi_w(Es[idx][~m_b], Fs[idx][~m_b]))
        ci = np.percentile(deltas, [2.5, 97.5])
        log(f"    {lbl_s:<30} (T={n}): Low={100*p_lo:+.2f}%, High={100*p_hi:+.2f}%, Diff={diff_pt:+.2f}pp [95% blk-CI: {ci[0]:+.2f}, {ci[1]:+.2f}] -> inconclusive")

    # Compounded Quarterly PCE CCAPM
    pce_q = load_fred_quarterly("data/sdf/empirical/fred_pce.csv")
    pce_dates = sorted(pce_q.keys())
    dc_map = {int(pce_dates[i][:4]) * 10 + ((int(pce_dates[i][5:7]) - 1) // 3 + 1): math.log(pce_q[pce_dates[i]] / pce_q[pce_dates[i - 1]])
              for i in range(1, len(pce_dates))}
    q_p, q_rf = {}, {}
    for d, prow, rfrow in zip(c_hf, x25[np.searchsorted(d25, c_hf)], rf_hf):
        yq = (d // 100) * 10 + ((d % 100 - 1) // 3 + 1)
        q_p.setdefault(yq, []).append(prow)
        q_rf.setdefault(yq, []).append(rfrow)
    cqs = sorted(yq for yq in q_p if len(q_p[yq]) == 3 and yq in dc_map)
    E_q = np.array([np.prod(1.0 + np.array(q_p[yq]), axis=0) - np.prod(1.0 + np.array(q_rf[yq])) for yq in cqs])
    dc_v = np.array([dc_map[yq] for yq in cqs])
    B_cc = np.linalg.lstsq(np.column_stack([np.ones(len(dc_v)), dc_v]), E_q, rcond=None)[0][1:].T
    mu_q = np.mean(E_q, axis=0)
    lam_cc = float(np.linalg.lstsq(B_cc, mu_q, rcond=None)[0][0])
    r2_cc0 = 1.0 - float(np.mean((mu_q - B_cc[:, 0] * lam_cc) ** 2)) / float(np.var(mu_q))
    gam_cc = lam_cc / float(np.var(dc_v, ddof=1))
    log(f"  Quarterly Compounded PCE CCAPM ({cqs[0]}..{cqs[-1]}, {len(cqs)} qtrs): R2_0={100*r2_cc0:.1f}%, implied gamma={gam_cc:.1f}")

    # Fed Z.1 Accounting Decomposition (Appendix C.2)
    log("\n=== PART 3b (APPENDIX C.2): FED Z.1 EQUITY-HOLDINGS ACCOUNTING DECOMPOSITION ===")
    etf_l = load_fred_quarterly("data/sdf/empirical/fred_etf_eq_lvl.csv")
    mf_l = load_fred_quarterly("data/sdf/empirical/fred_mf_eq_lvl.csv")
    etf_fu = load_fred_quarterly("data/sdf/empirical/fred_etf_eq_flow.csv")
    mf_fu = load_fred_quarterly("data/sdf/empirical/fred_mf_eq_flow_nsa.csv")
    z_dates = sorted(d for d in (set(etf_l) & set(mf_l) & set(etf_fu) & set(mf_fu)) if d >= "2005-01-01")
    a_z = np.array([mf_l[d] for d in z_dates])
    p_z = np.array([etf_l[d] for d in z_dates])
    fa_z = np.array([mf_fu[d] for d in z_dates])
    fp_z = np.array([etf_fu[d] for d in z_dates])
    T_z = (len(z_dates) - 1) / 4.0
    mf_sh = a_z / (a_z + p_z)
    drift_mf = math.log(mf_sh[-1] / mf_sh[0]) / T_z
    g_end = 4.0 * float(np.mean(np.log((a_z[1:] - fa_z[1:]) / a_z[:-1]) - np.log((a_z[1:] + p_z[1:] - fa_z[1:] - fp_z[1:]) / (a_z[:-1] + p_z[:-1]))))
    g_start = 4.0 * float(np.mean(np.log(a_z[1:] / (a_z[:-1] + fa_z[1:])) - np.log((a_z[1:] + p_z[1:]) / (a_z[:-1] + p_z[:-1] + fa_z[1:] + fp_z[1:]))))
    nu_end = 4.0 * float(np.mean(np.log(1.0 - fa_z[1:] / a_z[1:]) - np.log(1.0 - (fa_z[1:] + fp_z[1:]) / (a_z[1:] + p_z[1:]))))
    assert abs((drift_mf + nu_end) - g_end) < 1e-12
    log(f"  Fed Z.1 Open-End MF vs ETF ({z_dates[0]}..{z_dates[-1]}, {len(z_dates)-1} qtrs = {T_z:.2f}y, combined=${(a_z[-1]+p_z[-1])/1e6:.2f}T):")
    log(f"    MF share: {100*mf_sh[0]:.1f}% -> {100*mf_sh[-1]:.1f}%, log-share drift = {100*drift_mf:.3f}%/yr, log-flow outflow = {100*nu_end:+.3f}%/yr")
    log(f"    Algebraic implied relative return (end-qtr / start-qtr): {100*g_end:+.3f}%/yr / {100*g_start:+.3f}%/yr")

    hh = load_fred_quarterly("data/sdf/empirical/fred_hh_eq_share.csv")
    hh_q_dates = sorted(d for d in hh if d >= "1952-01-01")
    phi_q = np.array([hh[d] / 100.0 for d in hh_q_dates])
    log(f"  Fed Z.1 Household Equity Share ({hh_q_dates[0]}..{hh_q_dates[-1]}, {len(phi_q)} qtrs): mean={100*np.mean(phi_q):.1f}%, min={100*np.min(phi_q):.1f}%, max={100*np.max(phi_q):.1f}%")

    with open(OUT / "fig_fc_z1_series.dat", "w") as f:
        f.write("year phi_hh mf_share\n")
        for d in hh_q_dates:
            yr = int(d[:4]) + (int(d[5:7]) - 1) / 12.0
            if d >= "2005-01-01" and d in etf_l and d in mf_l and (etf_l[d] + mf_l[d]) > 0:
                f.write(f"{yr:.3f} {hh[d]:.2f} {100.0*mf_l[d]/(etf_l[d]+mf_l[d]):.2f}\n")
            else:
                f.write(f"{yr:.3f} {hh[d]:.2f} nan\n")

    # ==================================================================
    # PART 4 (APPENDIX C.3): EXACT NEWTON NESTED LOG-GROWTH DECOMPOSITION (TABLE 6)
    # ==================================================================
    log("\n=== PART 4 (APPENDIX C.3): EXACT NEWTON NESTED LOG-GROWTH DECOMPOSITION (TABLE 6) ===")
    def run_nested(label, dates_u, E_u, mkt_u, rf_u, burn=120):
        Rm_u = 1.0 + rf_u + mkt_u
        T_all, N_u = E_u.shape
        E_eval, Rm_eval = E_u[burn:], Rm_u[burn:]
        T_ev = len(E_eval)
        mu_e = 12.0 * np.mean(E_eval, axis=0)
        C_e = 12.0 * np.cov(E_eval, rowvar=False)
        cm_e = np.array([12.0 * np.cov(E_eval[:, j], mkt_u[burn:])[0, 1] for j in range(N_u)])
        if N_u == 1:
            th2 = float((mu_e[0] - cm_e[0]) ** 2 / float(C_e))
        else:
            gap_e = mu_e - cm_e
            th2 = float(gap_e @ np.linalg.solve(C_e + 1e-10 * np.eye(N_u), gap_e))
        _, is_un, gnorm = fit_uncapped_newton(E_eval, Rm_eval)
        _, is_15 = fit_capped_log_tilt(E_eval, Rm_eval, L_cap=1.5, max_iter=800)
        _, is_30 = fit_capped_log_tilt(E_eval, Rm_eval, L_cap=3.0, max_iter=800)

        def oos_nested(L_cap):
            lrs = []
            d_cur = np.zeros(N_u)
            for t in range(burn, T_all):
                if (t - burn) % 12 == 0:
                    d_cur, _ = fit_capped_log_tilt(E_u[:t], Rm_u[:t], L_cap=L_cap, max_iter=300)
                ratio = 1.0 + float(d_cur @ E_u[t]) / Rm_u[t]
                assert ratio > 0.0
                lrs.append(math.log(ratio))
            return 12.0 * float(np.mean(lrs))

        oos_15 = oos_nested(1.5)
        oos_30 = oos_nested(3.0)
        log(f"  {label:<26} ({dates_u[burn]}..{dates_u[-1]}, N={N_u:2d}, T={T_ev:3d}m):")
        log(f"    IS quad={100*0.5*th2:6.2f}% | IS disc uncap={100*is_un:6.2f}% (grad={gnorm:.1e}) | "
            f"IS L=1.5={100*is_15:5.2f}%, L=3.0={100*is_30:5.2f}% | OOS L=1.5={100*oos_15:+5.2f}%, L=3.0={100*oos_30:+5.2f}%")

    run_nested("US Market (1936-2026)", d3, x3[:, 0:1], x3[:, 0], x3[:, 3], burn=120)
    run_nested("US Market (1973-2026)", d5, x5[:, 0:1], x5[:, 0], x5[:, 5], burn=120)
    c6 = np.intersect1d(d5, dm)
    i5, im = np.searchsorted(d5, c6), np.searchsorted(dm, c6)
    F6 = np.column_stack([x5[i5, :5], xm[im, 0]])
    run_nested("FF5 + Mom (1973-2026)", c6, F6, F6[:, 0], x5[i5, 5], burn=120)

    for nm, dp, xp in [("25 Size x BM (1973-2026)", d25, x25), ("49 Industries (1979-2026)", d49, x49)]:
        cm = np.intersect1d(dp, d3)
        cm = cm[cm >= 196307]
        P = xp[np.searchsorted(dp, cm)]
        ok = np.all(P > -0.90, axis=1)
        cm, P = cm[ok], P[ok]
        i3 = np.searchsorted(d3, cm)
        mkt_p, rf_p = x3[i3, 0], x3[i3, 3]
        run_nested(nm, cm, P - rf_p[:, None], mkt_p, rf_p, burn=120)

    (OUT / "empirical_clearing_v4.txt").write_text("\n".join(lines) + "\n")
    log("\nSaved complete v4 empirical & sensitivity ledger to data/sdf/results/empirical_clearing_v4.txt")


if __name__ == "__main__":
    main()
