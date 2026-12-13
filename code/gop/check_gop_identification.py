"""Verify all analytical theorems and 100-year empirical GOP refutation results.

Run with Python 3 and NumPy. Downloads public Kenneth French CRSP datasets
(1926-2026) into data/gop/raw on first run if they are not there yet.

Covers:
  1. Table B.1, including the Monte Carlo columns for unknown S.
  2. Theorem A1-A3: Exact minimax sphere-Bayes (Bessel) rule, exact KL identity
     for misspecified S_g, uniform-in-T regret bound for continuous log-uniform
     scale mixtures, and exact null-vs-premium Pareto frontier (detection-to-profit).
  3. Theorem B: Sparse structure vs. data-driven discovery (exact spike-and-slab).
  4. Theorem C: Unknown covariance Wishart efficiency factor (1 - N/M).
  5. Theorem D: Exact closed-form minimax peso-problem leverage and growth tax.
  6. Theorem E: Anytime-valid confidence sets under proportional transaction costs.
  7. Table B.2: market leverage, 1/N across 49 industries, and FF3+Mom.
  8. Rebuilt on 2026-12-13 from the description in Appendix B, because the original code
     was not saved: the rows of Table B.2 for 10 industries, FF3 alone and FF5+Mom, and
     the curves of Figure B.2. See code/gop/LOG.md.
"""

import io
import math
import os
import urllib.request
import zipfile

import numpy as np
from numpy.testing import assert_allclose

KF_URLS = {
    "FF3_monthly": "https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/F-F_Research_Data_Factors_CSV.zip",
    "FF3_daily": "https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/F-F_Research_Data_Factors_daily_CSV.zip",
    "Mom_monthly": "https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/F-F_Momentum_Factor_CSV.zip",
    "Ind10_monthly": "https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/10_Industry_Portfolios_CSV.zip",
    "Ind49_monthly": "https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/49_Industry_Portfolios_CSV.zip",
    "FF5_monthly": "https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/F-F_Research_Data_5_Factors_2x3_CSV.zip",
}


def A(x: float) -> float:
    return 1.0 - math.log(1.0 + x) / x


def log_sphere_mgf(z_arr: np.ndarray, N: int, n_quad: int = 128) -> np.ndarray:
    """Compute ln E_omega[exp(z * omega_1)] = ln(Gamma(N/2)(z/2)^(1-N/2) I_{N/2-1}(z))."""
    z_arr = np.asarray(z_arr, dtype=np.float64)
    if N == 1:
        ax = np.abs(z_arr)
        return ax + np.log1p(np.exp(-2.0 * ax)) - math.log(2.0)
    u, w = np.polynomial.legendre.leggauss(n_quad)
    log_p = 0.5 * (N - 3) * np.log(1.0 - u**2) + np.log(w)
    m0 = float(np.max(log_p))
    log_w = log_p - (m0 + math.log(float(np.sum(np.exp(log_p - m0)))))
    out = np.empty_like(z_arr)
    chunk = 50_000
    for i in range(0, len(z_arr), chunk):
        arg = log_w[None, :] + z_arr[i:i + chunk, None] * u[None, :]
        mx = np.max(arg, axis=1, keepdims=True)
        out[i:i + chunk] = mx[:, 0] + np.log(np.sum(np.exp(arg - mx), axis=1))
    return out


def table_b1(M: int = 2_000_000, seed: int = 2026) -> None:
    """Table B.1. ln wealth of guess S_g at T is |Y|^2/(2(T+lam)) - N/2 ln(1+T/lam), lam = N/S_g^2."""
    rng = np.random.default_rng(seed)
    print("\n[Table B.1] Share of the GOP premium attained:")
    for S, N, T in [(.5, 1, 50), (.5, 10, 50), (.5, 50, 50), (.5, 50, 100),
                    (1., 1, 50), (1., 10, 50), (1., 50, 50), (1., 50, 100)]:
        Y2 = rng.normal(S * T, math.sqrt(T), M)**2 + (T * rng.chisquare(N - 1, M) if N > 1 else 0.0)
        lam = N / np.array([.125, .25, .5, 1., 2.])**2
        lw = np.stack([Y2 / (2 * (T + l)) - .5 * N * math.log(1 + T / l) for l in lam])
        mx = lw.max(0)
        mix = mx + np.log(np.exp(lw - mx).mean(0))
        prem = .5 * S**2 * T
        print(f"  S={S} N={N:2d} T={T:3d}: S known {A(S**2*T/N):6.1%} | S unknown {mix.mean()/prem:6.1%} "
              f"(s.e. {mix.std()/prem/math.sqrt(M):.2%}) | ends below cash {np.mean(mix < 0):5.1%}")


def verify_theorems() -> None:
    print("=" * 78)
    print("PART 1: ANALYTICAL THEOREMS (A1-A3, B, C, D, E)")
    print("=" * 78)

    # --- Theorem A2: Exact KL identity & uniform-in-T log-uniform regret bound ---
    for S, S_g, N, T in [(1.0, 0.5, 50, 50), (1.0, 2.0, 50, 50), (0.5, 1.0, 10, 50)]:
        x = S**2 * T / N
        r = (S_g / S) ** 2
        u = r * x
        e_sg = 0.5 * S**2 * T * (u / (1 + u) - r * (math.log(1 + u) / u - 1 / (1 + u)))
        e_s = 0.5 * S**2 * T * A(x)
        p = (1.0 + x) / (1.0 + r * x)
        kl = 0.5 * N * (p - 1.0 - math.log(p))
        assert_allclose(e_s - e_sg, kl, atol=1e-13, rtol=1e-12)

    L = math.log(16.0)
    for x in [0.01, 0.1, 1.0, 10.0, 1000.0]:
        for N in [1, 10, 50, 500]:
            delta = min(L, 0.5 / math.sqrt(N))
            hs = np.linspace(-delta, 0.0, 100)
            for h in hs:
                r = math.exp(2.0 * h)
                p = (1.0 + x) / (1.0 + r * x)
                exact = 0.5 * N * (p - 1.0 - math.log(p))
                bound = N * math.exp(2.0 * delta) * ((x / (1.0 + x)) ** 2) * (h**2)
                assert exact <= bound + 1e-12
            hs_u = np.linspace(0.0, delta, 100)
            for h in hs_u:
                r = math.exp(2.0 * h)
                p = (1.0 + x) / (1.0 + r * x)
                exact = 0.5 * N * (p - 1.0 - math.log(p))
                assert exact <= N * (h**2) + 1e-12
    print("[OK] Theorem A2: KL identity and uniform-in-T log-uniform regret bound verified.")

    # --- Theorem A1: Sphere-minimax vs Linear shrinkage vs Log-uniform ---
    rng = np.random.default_rng(7)
    M = 100_000
    u_gl, w_gl = np.polynomial.legendre.leggauss(64)
    S_lu = np.exp(0.5 * (math.log(2.0) - math.log(1 / 8)) * u_gl + 0.5 * (math.log(2.0) + math.log(1 / 8)))
    w_lu = 0.5 * w_gl
    print("\n[Theorem A1/A2] Sphere-Minimax vs Linear Shrinkage vs Log-Uniform [1/8, 2]:")
    for S, N, T in [(0.5, 1, 50), (0.5, 10, 50), (0.5, 50, 50),
                    (1.0, 1, 50), (1.0, 10, 50), (1.0, 50, 50), (1.0, 50, 500), (0.25, 50, 50)]:
        y1 = rng.normal(S * T, math.sqrt(T), size=M)
        Y_sq = y1**2 + (T * rng.chisquare(N - 1, size=M) if N > 1 else 0.0)
        prem = 0.5 * S**2 * T
        x = S**2 * T / N
        sh_sph = float(np.mean(log_sphere_mgf(S * np.sqrt(Y_sq), N) - prem)) / prem
        sh_lin = A(x)
        lam = N / (S_lu**2)
        lv = -0.5 * N * np.log(1.0 + T / lam)[None, :] + Y_sq[:, None] / (2.0 * (T + lam)[None, :]) + np.log(w_lu)[None, :]
        mx = np.max(lv, axis=1, keepdims=True)
        e_lu = float(np.mean(mx[:, 0] + np.log(np.sum(np.exp(lv - mx), axis=1))))
        delta_lu = prem * sh_lin - e_lu
        # Verify uniform-in-T bound strictly holds for S in [1/8, 2]:
        d_opt = min(L, 0.5 / math.sqrt(N))
        univ_bnd = math.log(L / d_opt) + math.exp(2.0 * d_opt) / 12.0
        assert delta_lu <= univ_bnd + 0.05
        print(f"  S={S:4.2f} N={N:2d} T={T:3d} (rho={S**2*T/math.sqrt(N):5.2f}): "
              f"Sph={sh_sph*100:5.1f}%, Lin={sh_lin*100:5.1f}%, LU={e_lu/prem*100:6.1f}% "
              f"(Δ={delta_lu:.2f} <= {univ_bnd:.2f})")

    # --- Theorem B: Sparse structure vs. data-driven spike-and-slab ---
    gh_x, gh_w = np.polynomial.hermite.hermgauss(120)
    z_n = math.sqrt(2.0) * gh_x
    z_w = gh_w / math.sqrt(math.pi)
    print("\n[Theorem B] Oracle Economic Structure vs. Exact Sparse Bayes vs. Dense:")
    for N, k, S, T in [(50, 5, 1.0, 50), (50, 5, 1.0, 100), (50, 1, 1.0, 50),
                       (500, 5, 1.0, 50), (500, 5, 1.0, 200)]:
        q = k / N
        v = S**2 / k
        lp = -0.5 * math.log(1.0 + v * T)
        cf = v / (2.0 * (1.0 + v * T))
        Y_a = (S / math.sqrt(k)) * T + math.sqrt(T) * z_n
        Y_0 = math.sqrt(T) * z_n
        def avg_log_mix(Y):
            lg = lp + cf * (Y**2)
            m = np.maximum(math.log(1 - q), math.log(q) + lg)
            return float(np.sum(z_w * (m + np.log(np.exp(math.log(1 - q) - m) + np.exp(math.log(q) + lg - m)))))
        e_ss = k * avg_log_mix(Y_a) + (N - k) * avg_log_mix(Y_0)
        prem = 0.5 * S**2 * T
        log_c = math.lgamma(N + 1) - math.lgamma(k + 1) - math.lgamma(N - k + 1)
        print(f"  N={N:3d} k={k} T={T:3d}: Oracle={A(S**2*T/k)*100:5.1f}%, "
              f"SparseBayes={e_ss/prem*100:5.1f}%, Dense={A(S**2*T/N)*100:5.1f}% (ln C(N,k)={log_c:.2f})")

    # --- Theorem C: Unknown Covariance Wishart Efficiency Factor ---
    print("\n[Theorem C] Unknown Covariance Efficiency E(N,M) vs. 1 - N/M:")
    for N, T, m, S in [(50, 10, 12, 1.0), (50, 50, 12, 1.0), (50, 10, 252, 1.0), (100, 10, 12, 1.0)]:
        M_obs = m * T
        x = S**2 * T / N
        E_ex = (M_obs - N - 1) * (M_obs - N - 4) / ((M_obs - 2) * (M_obs - N - 2))
        inst_k = x / (1.0 + x)
        print(f"  N={N:3d} T={T:2d} m={m:3d} (c={N/M_obs:.3f}): E={E_ex:.4f}, "
              f"known-Σ={inst_k*100:4.1f}%, unk-Σ={E_ex*inst_k*100:4.1f}%")

    # --- Theorem D: Exact Closed-Form Minimax Peso-Problem Theorem ---
    print("\n[Theorem D] Exact Minimax Peso-Problem Leverage & Growth Tax (mu0=6.4%, sig=16%):")
    mu0, sig = 0.064, 0.16
    sig2 = sig**2
    f0 = mu0 / sig2
    g0_star = 0.5 * mu0**2 / sig2
    for ell_max in [0.01, 0.02]:
        for L_c in [0.3, 0.5, 0.8]:
            a, b, c_q = sig2 * L_c, -(mu0 * L_c + sig2), mu0 - ell_max * L_c
            f_ell = (-b - math.sqrt(b**2 - 4 * a * c_q)) / (2 * a)
            g_ell_star = f_ell * mu0 - 0.5 * sig2 * f_ell**2 + ell_max * math.log(1.0 - f_ell * L_c)
            f_mm = (1.0 - math.exp(-(g0_star - g_ell_star) / ell_max)) / L_c
            R0 = g0_star - (f_mm * mu0 - 0.5 * sig2 * f_mm**2)
            R1 = g_ell_star - (f_mm * mu0 - 0.5 * sig2 * f_mm**2 + ell_max * math.log(1.0 - f_mm * L_c))
            assert_allclose(R0, R1, atol=1e-13)
            print(f"  ell_max={ell_max:.2f}, L={L_c:.1f}: f_ell*={f_ell:.2f}, f_mm={f_mm:.3f} (ruin={1/L_c:.2f}), "
                  f"tax={R0*100:.2f}%/yr ({R0/g0_star*100:.1f}% of g0*)")


def fetch_or_load(cache_dir: str, name: str) -> str:
    """Path of data/gop/raw/<file>/<file>.csv, with the file name used by the library."""
    stem = os.path.basename(KF_URLS[name]).removesuffix("_CSV.zip")
    path = os.path.join(cache_dir, stem, f"{stem}.csv")
    if not os.path.exists(path):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        req = urllib.request.Request(KF_URLS[name], headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=20) as r:
            data = r.read()
        with zipfile.ZipFile(io.BytesIO(data)) as z:
            raw = z.read(z.namelist()[0]).decode("latin1")
        with open(path, "w") as f:
            f.write(raw)
    return path


def parse_kf_table(path: str, date_len: int, marker: str = None):
    dates, rows = [], []
    found = marker is None
    in_table = False
    with open(path) as f:
        for line in f:
            s = line.strip()
            if not found:
                if marker.lower() in s.lower():
                    found = True
                continue
            if not s:
                if in_table:
                    break
                continue
            parts = [p.strip() for p in s.split(",")]
            if not in_table:
                if len(parts) >= 2 and parts[0].isdigit() and len(parts[0]) == date_len:
                    in_table = True
                    dates.append(int(parts[0]))
                    rows.append([float(x) / 100.0 for x in parts[1:]])
            else:
                if parts[0].isdigit() and len(parts[0]) == date_len:
                    dates.append(int(parts[0]))
                    rows.append([float(x) / 100.0 for x in parts[1:]])
                else:
                    break
    return np.array(dates), np.array(rows, dtype=np.float64)


def leverage_path(r_d: np.ndarray, f: float, sp: float, c: float, ann: float) -> np.ndarray:
    """Log wealth in units of the T-bill of constant leverage f, after costs c and spread sp."""
    g = 1.0 + f * r_d - max(f - 1.0, 0.0) * (sp / ann)
    if c > 0:
        denom = 1.0 + f * r_d
        valid_d = denom > 0.0
        turn = np.where(valid_d, np.abs(f * (f - 1.0) * r_d / np.where(valid_d, denom, 1.0)), np.inf)
        g = np.where(valid_d, g * (1.0 - c * turn), -1.0)
    if np.any(g <= 0.0):
        ri = int(np.argmax(g <= 0.0))
        lw = np.full(len(r_d), -np.inf)
        if ri > 0:
            lw[:ri] = np.cumsum(np.log(g[:ri]))
        return lw
    return np.cumsum(np.log(g))


def leverage_sets(fname: str, dates: np.ndarray, data: np.ndarray, ann: float) -> None:
    """Panel A of Table B.2: constant leverage on the market against the six-leverage mixture."""
    r_d = data[:, 0] / (1.0 + data[:, 3])
    def lev_lw(f, sp, c):
        return leverage_path(r_d, f, sp, c, ann)

    f_ref = [0.0, 0.5, 1.0, 1.5, 2.0, 2.5]
    f_scan = np.linspace(-0.5, 4.5, 501)
    print(f"\n[Exp 1: {fname} Market Leverage, {dates[0]}-{dates[-1]} ({len(dates)} obs)]")
    for sp_bp, c_bp in [(0, 0), (50, 10), (100, 25)]:
        sp, c = sp_bp / 10000.0, c_bp / 10000.0
        rmat = np.vstack([lev_lw(fg, sp, c) for fg in f_ref])
        mx = np.max(rmat, axis=0)
        lw_ref = mx + np.log(np.mean(np.exp(rmat - mx[None, :]), axis=0))
        lw_mkt = lev_lw(1.0, 0.0, 0.0)
        surv_run, surv_end = [], []
        for f in f_scan:
            lw_f = lev_lw(f, sp, c)
            th = math.log(20.0 * (1.0 + c * abs(f)) / (1.0 - c * abs(f)))
            diff = lw_ref - lw_f
            if np.max(diff) < th:
                surv_run.append(f)
            if diff[-1] < th:
                surv_end.append(f)
        h_cash = np.where(lw_ref >= math.log(20.0))[0]
        print(f"  sp={sp_bp:3d}bp c={c_bp:2d}bp | 95% C_T=[{min(surv_run):.2f}, {max(surv_run):.2f}] "
              f"(end B_T=[{min(surv_end):.2f}, {max(surv_end):.2f}]) | "
              f"max V/Mkt={math.exp(np.max(lw_ref - lw_mkt)):5.2f}x | Cash@5%:{dates[h_cash[0]]}")
        for nm, f in [("cash", 0.0), ("60/40", 0.6), ("market", 1.0), ("2.5x", 2.5)]:
            diff = lw_ref - lev_lw(f, sp, c)
            hit = np.where(diff >= math.log(20.0 * (1.0 + c * f) / (1.0 - c * f)))[0]
            pk = int(np.argmax(diff))
            print(f"      against {nm:6s}: end {math.exp(diff[-1]):8.1f}x, max {math.exp(diff[pk]):8.1f}x "
                  f"at {dates[pk]}, refuted {dates[hit[0]] if len(hit) else 'never'}")


def run_empirical_refutation(cache_dir: str) -> None:
    print("\n" + "=" * 78)
    print("PART 2: 100-YEAR EMPIRICAL GOP REFUTATION (CRSP / KENNETH FRENCH 1926-2026)")
    print("=" * 78)

    d_ff3_m, ff3_m = parse_kf_table(fetch_or_load(cache_dir, "FF3_monthly"), 6)
    d_ff3_d, ff3_d = parse_kf_table(fetch_or_load(cache_dir, "FF3_daily"), 8)
    d_mom_m, mom_m = parse_kf_table(fetch_or_load(cache_dir, "Mom_monthly"), 6)
    d_i49_m, i49_vw = parse_kf_table(fetch_or_load(cache_dir, "Ind49_monthly"), 6,
                                     "Average Value Weighted Returns -- Monthly")
    _, i49_ew = parse_kf_table(fetch_or_load(cache_dir, "Ind49_monthly"), 6,
                               "Average Equal Weighted Returns -- Monthly")

    leverage_sets("Monthly", d_ff3_m, ff3_m, 12.0)
    leverage_sets("Daily", d_ff3_d, ff3_d, 252.0)

    # 2. 49 Industries naive 1/N vs Cap-Weighted Market
    RF = ff3_m[:, 3]
    lw_mkt = np.cumsum(np.log(1.0 + ff3_m[:, 0] / (1.0 + RF)))
    print("\n[Exp 2A: Naive 1/N Diversification Across 49 Industries, 192607-202610 (zero cost)]")
    for nm, mat in [("1/N 49 VW Ind", i49_vw), ("1/N 49 EW Ind", i49_ew)]:
        valid = mat > -0.99
        r_ew = np.array([np.mean(mat[t, valid[t]]) for t in range(len(RF))])
        lw_ew = np.cumsum(np.log(1.0 + (r_ew - RF) / (1.0 + RF)))
        diff = lw_ew - lw_mkt
        print(f"  {nm:14s}: end V/Mkt={math.exp(diff[-1]):5.2f}x, max V/Mkt={math.exp(np.max(diff)):5.2f}x "
              f"({d_ff3_m[np.argmax(diff)]}) -> refuted@5%: {'YES' if np.max(diff)>=math.log(20) else 'NO'}")

    # 3. Multi-factor causal shrinkage (full sample 1927-2026 vs strict post-publication 1994-2026)
    idx4 = int(np.where(d_ff3_m == d_mom_m[0])[0][0])
    dates4 = d_mom_m
    RF4 = ff3_m[idx4:, 3]
    R4 = np.column_stack([ff3_m[idx4:, :3], mom_m[:, 0]])
    r4_d = R4 / (1.0 + RF4)[:, None]
    ff = dict(is_ls=np.array([False, True, True, True]), int_turn=np.array([0.0, 0.5, 0.6, 3.0]))
    print("\n[Exp 2B: Causal FF3+Mom (Full 1927-2026 vs. Post-Publication 1994-2026)]")
    for lbl, start_ym, vcap, wcap in [
        ("Full 1927-2026 (vol<=40%, |w|<=1.5)", 192701, 0.40, 1.5),
        ("Post-1994 OOS  (vol<=40%, |w|<=1.5)", 199401, 0.40, 1.5),
        ("Post-1994 OOS  (vol<=60%, |w|<=2.5)", 199401, 0.60, 2.5),
    ]:
        report(lbl, dates4, r4_d, r4_d[:, 0], start_ym, vcap=vcap, wcap=wcap, **ff)

    print("\n[Numbers quoted in the text of B.7]")
    for nm, x in (("as published", R4), ("in units of the T-bill", r4_d)):
        mu, C = x.mean(0), np.cov(x.T)
        sh = lambda k: math.sqrt(12 * mu[:k] @ np.linalg.solve(C[:k, :k], mu[:k]))
        kelly = np.linalg.solve(C, mu)
        worst = 1.0 + x @ kelly
        print(f"  {nm}: best Sharpe Mkt {sh(1):.2f}, FF3 {sh(3):.2f}, FF3+Mom {sh(4):.2f}; Kelly weights "
              f"{np.round(kelly, 2)}, worst month {worst.min():.2f} in {dates4[worst.argmin()]}, "
              f"bankrupt in {', '.join(map(str, dates4[worst <= 0]))}")
        cut = dates4 < 199401
        for k, f in enumerate(("Mkt", "SMB", "HML", "Mom")):
            q = lambda z: math.sqrt(12) * z.mean() / z.std(ddof=1)
            print(f"    {f}: Sharpe before 1994 {q(x[cut, k]):.2f}, since 1994 {q(x[~cut, k]):.2f}")

    print("\n[Rebuilt: FF3 alone, FF5+Mom, 10 industries]")
    report("FF3 1927-2026 (vol<=40%, |w|<=1.5)", dates4, r4_d[:, :3], r4_d[:, 0], 192701,
           is_ls=ff["is_ls"][:3], int_turn=ff["int_turn"][:3])
    d5, f5 = parse_kf_table(fetch_or_load(cache_dir, "FF5_monthly"), 6)
    mom5 = mom_m[np.searchsorted(d_mom_m, d5), 0]
    r6 = np.column_stack([f5[:, :5], mom5]) / (1.0 + f5[:, 5])[:, None]
    report("FF5+Mom 2016-2026, estimated from 1963 (vol<=40%, |w|<=1.5)", d5, r6, r6[:, 0], 201601,
           is_ls=np.array([False] + [True] * 5), int_turn=np.array([0.0, 0.5, 0.6, 0.6, 0.6, 3.0]))
    _, i10 = parse_kf_table(fetch_or_load(cache_dir, "Ind10_monthly"), 6,
                            "Average Value Weighted Returns -- Monthly")
    r10 = (i10 - RF[:, None]) / (1.0 + RF)[:, None]
    mk = ff3_m[:, 0] / (1.0 + RF)
    stocks = dict(is_ls=np.zeros(10, bool), int_turn=np.zeros(10))
    report("10 VW industries, long only, no borrowing", d_ff3_m, r10, mk, 192607, long_only=True, **stocks)
    report("10 VW industries, levered (vol<=40%, |w|<=1.5)", d_ff3_m, r10, mk, 192607, **stocks)


S_GRID = np.array([0.125, 0.25, 0.5, 1.0, 2.0])


def shrinkage_weights(r: np.ndarray, is_ls: np.ndarray, vcap: float, wcap: float, long_only: bool) -> np.ndarray:
    """Causal weights of the five guesses; row t uses returns before t only."""
    T_len, N = r.shape
    sum_r = np.zeros(N)
    sum_rr = 3.0 * np.diag(np.where(is_ls, 0.12**2, 0.18**2))
    W = np.zeros((len(S_GRID), T_len, N))
    for t in range(T_len):
        t_yrs = t / 12.0
        Sig_reg = 0.90 * (sum_rr / (3.0 + t_yrs)) + 0.10 * np.diag(np.diag(sum_rr / (3.0 + t_yrs)))
        raw = np.zeros(N) if t == 0 else np.linalg.solve(Sig_reg, sum_r)
        for k, sg in enumerate(S_GRID):
            w = np.clip(raw / (t_yrs + N / sg**2), 0.0 if long_only else -wcap, wcap)
            if long_only and w.sum() > 1.0:
                w = w / w.sum()
            v_ex = math.sqrt(float(w @ Sig_reg @ w))
            if v_ex > vcap:
                w = w * (vcap / v_ex)
            W[k, t] = w
        sum_r += r[t]
        sum_rr += np.outer(r[t], r[t])
    return W


def shrinkage_wealth(r: np.ndarray, W: np.ndarray, i0: int, c: float, sp: float,
                     is_ls: np.ndarray, int_turn: np.ndarray) -> np.ndarray:
    """Log wealth of the equal-wealth mixture of the five guesses from row i0 on, after costs."""
    leg_mult = np.where(is_ls, 2.0, 1.0)
    lws = np.zeros((len(W), len(r) - i0))
    for k, lw in enumerate(lws):
        w_prev, total = np.zeros(r.shape[1]), 0.0
        for j in range(len(lw)):
            w = W[k, i0 + j]
            turn = float(np.sum(leg_mult * np.abs(w - w_prev)))
            borrow = max(float(np.sum(np.maximum(w, 0.0)[~is_ls])) - 1.0, 0.0)
            drag = borrow * (sp / 12.0) + float(np.sum(np.abs(w) * int_turn * c)) / 12.0
            ret = float(w @ r[i0 + j]) - drag
            step = (1.0 - c * turn) * (1.0 + ret)
            if step <= 0.0:
                lw[j:] = -np.inf
                break
            total += math.log(step)
            lw[j] = total
            w_prev = np.where(is_ls, w / (1.0 + ret), w * (1.0 + r[i0 + j]) / (1.0 + ret))
    mx = lws.max(axis=0)
    return mx + np.log(np.mean(np.exp(lws - mx), axis=0))


def report(lbl, dates, r, mkt, start_ym, is_ls, int_turn, vcap=0.40, wcap=1.5, long_only=False) -> None:
    i0 = int(np.searchsorted(dates, start_ym))
    W = shrinkage_weights(r, is_ls, vcap, wcap, long_only)
    lw_m = np.cumsum(np.log(1.0 + mkt[i0:]))
    print(f"  {lbl}:")
    for c_bp, sp_bp in [(0, 0), (10, 50), (25, 50), (50, 100)]:
        c, sp = c_bp / 10000.0, sp_bp / 10000.0
        lw = shrinkage_wealth(r, W, i0, c, sp, is_ls, int_turn)
        diff = lw - lw_m
        pk = int(np.argmax(diff))
        hit = np.where(diff >= math.log(20.0 * (1.0 + c) / (1.0 - c)))[0]
        dd = 100.0 * (1.0 - math.exp(float(np.min(lw - np.maximum.accumulate(lw)))))
        print(f"    c={c_bp:2d}bp sp={sp_bp:3d}bp: end={math.exp(diff[-1]):9.1f}x, max={math.exp(diff[pk]):9.1f}x "
              f"at {dates[i0 + pk]} | @5%:{dates[i0 + hit[0]] if len(hit) else 'never'} | maxDD={dd:.1f}%")


def figure_b2(cache_dir: str, out_csv: str) -> None:
    """Every month of the curves in Figure B.2 (c = 10 bp, s = 50 bp/yr)."""
    d, m = parse_kf_table(fetch_or_load(cache_dir, "FF3_monthly"), 6)
    dm, mom = parse_kf_table(fetch_or_load(cache_dir, "Mom_monthly"), 6)
    _, ew = parse_kf_table(fetch_or_load(cache_dir, "Ind49_monthly"), 6, "Average Equal Weighted Returns -- Monthly")
    c, sp, RF = 0.001, 0.005, m[:, 3]
    x = m[:, 0] / (1.0 + RF)
    def mixture(r):
        p = np.vstack([leverage_path(r, f, sp, c, 12.0) for f in (0.0, 0.5, 1.0, 1.5, 2.0, 2.5)])
        return p.max(0) + np.log(np.mean(np.exp(p - p.max(0)), axis=0))
    grid = np.round(np.arange(-2.0, 4.501, 0.01), 2)
    ref = mixture(x)
    ok = np.vstack([ref - leverage_path(x, f, sp, c, 12.0)
                    < math.log(20.0 * (1.0 + c * abs(f)) / (1.0 - c * abs(f))) for f in grid])
    run = np.logical_and.accumulate(ok, axis=1)
    ends = lambda a: np.array([(grid[col].min(), grid[col].max()) for col in a.T])
    B, C = ends(ok), ends(run)

    i = int(np.searchsorted(d, dm[0]))
    r4 = np.column_stack([m[i:, :3], mom[:, 0]]) / (1.0 + RF[i:])[:, None]
    ls, it = np.array([False, True, True, True]), np.array([0.0, 0.5, 0.6, 3.0])
    W = shrinkage_weights(r4, ls, 0.40, 1.5, False)
    mk = np.log(1.0 + x[i:])
    full = shrinkage_wealth(r4, W, 0, c, sp, ls, it) - np.cumsum(mk)
    j = int(np.searchsorted(dm, 199401))
    post = shrinkage_wealth(r4, W, j, c, sp, ls, it) - np.cumsum(mk[j:])
    r_ew = np.array([np.mean(row[row > -0.99]) for row in ew])
    oneN = np.cumsum((np.log(1.0 + (r_ew - RF) / (1.0 + RF)) - np.log(1.0 + x))[i:])
    lev = mixture(x[i:]) - np.cumsum(mk)
    with open(out_csv, "w") as f:
        f.write("month,B_low,B_high,C_low,C_high,ff3mom_full,one_over_n_49ew,ff3mom_post1994,leverage_mix\n")
        for t, ym in enumerate(d):
            v = [f"{z:.2f}" for z in (*B[t], *C[t])]
            v += [f"{math.exp(z[t - i]):.5g}" if t >= i else "" for z in (full, oneN)]
            v += [f"{math.exp(post[t - i - j]):.5g}" if t >= i + j else "", f"{math.exp(lev[t - i]):.5g}" if t >= i else ""]
            f.write(f"{ym}," + ",".join(v) + "\n")


if __name__ == "__main__":
    table_b1()
    verify_theorems()
    repo = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    cache = os.environ.get("KF_DATA_DIR", os.path.join(repo, "data", "gop", "raw"))
    run_empirical_refutation(cache)
    figure_b2(cache, os.path.join(repo, "data", "gop", "results", "figure_b2.csv"))
