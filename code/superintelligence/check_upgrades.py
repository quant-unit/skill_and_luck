#!/usr/bin/env python3
"""
Verification script for three theoretical upgrades to the monograph:
  1. Model diversity (prop:diversity): separating private oracle decision loss L from
     aggregate social welfare E[U_bar] (which is invariant to K under universal pooling),
     exact GE exclusive-pooler optimum K_priv(s_i) with factor sqrt(1 - omega_i^2),
     and both under-provision (alpha_real > tau_bar) and pure-exchange over-provision
     (alpha_real < tau_bar).
  2. Price learning and the monoculture paradox (rem:price_learning, sec:phase):
     exact closed-form CARA-Gaussian noisy REE with shared AI signal vs. independent
     legacy signals, verifying (a) full-REE self-correction V_P(phi_eq)/V_P(0) =
     1 - phi_eq^2 u < 1 under pure signal choice, and (b) survival of the monoculture
     pricing paradox V_P(1) > V_P(0) when legacy managers ignore prices or when bundled
     tailoring/fee gains tip adoption to phi = 1 under sufficiently low noise sigma_x.
  3. Model-free funding cap for costly evidence (rem:funding_cap in sec:kyle, bridge to
     sec:private): single-round Bessel bound, CARA-Gaussian REE certainty-equivalent
     spending cap, multi-round Cauchy-Schwarz bound and discrete-to-continuous Kyle
     limit, plus unit-consistent calibration against prop:q_dwl.

Output: data/superintelligence/results/upgrades.txt
Requires only NumPy. Fixed seeds.
"""

from __future__ import annotations

import math
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
OUT_DIR = ROOT / "data" / "superintelligence" / "results"
OUT_DIR.mkdir(parents=True, exist_ok=True)
LINES: list[str] = []


def log(msg: str = "") -> None:
    LINES.append(msg)
    print(msg)


# ==============================================================================
# 1. Corrected Proposition 4.x (prop:diversity): welfare vs. decision loss & GE
# ==============================================================================
def part1_diversity_welfare() -> None:
    log("1. Model diversity: aggregate welfare invariance, GE exclusive pooler, and K_soc")
    log("-" * 88)
    rng = np.random.default_rng(20261222)

    # (a) Verify invariance of E[U_bar] to K under universal pooling (F=0), and verify
    #     exact GE exclusive-pooler coefficient -(1/2) * s_i * tau_i * (1 - omega_i^2)
    #     in multi-asset heterogeneous-(s_i, tau_i, h_i) markets.
    n_assets = 3
    A = rng.normal(0.0, 0.15, size=(n_assets, n_assets))
    Sig = A @ A.T + 0.02 * np.eye(n_assets)
    Sig_inv = np.linalg.inv(Sig)
    m = np.array([0.4, 0.35, 0.25])
    s_vec = np.array([0.15, 0.35, 0.50])
    tau_vec = np.array([0.80, 0.50, 0.30])
    tau_bar = float(s_vec @ tau_vec)
    h_mat = np.array([[0.2, -0.1, -0.1], [-0.1, 0.2, -0.1], [0.0, 0.0, 0.0]])
    h_bar = s_vec @ h_mat

    # Universal pooling: compare K=1 vs K=10 across 200,000 draws of (c, u_1..u_10)
    n_draws = 200_000
    c_draws = rng.normal(0.0, 0.01, size=(n_draws, n_assets))
    u1_draws = rng.normal(0.0, 0.01, size=(n_draws, n_assets))
    u10_draws = rng.normal(0.0, 0.01 / math.sqrt(10.0), size=(n_draws, n_assets))
    e1 = c_draws + u1_draws
    e10 = c_draws + u10_draws

    # Under universal pooling (F=0, h_hat = h), w_i is independent of e_bar:
    w_mat = h_mat + np.outer(tau_vec / tau_bar, m - h_bar)
    mu_base = (Sig @ (m - h_bar)) / tau_bar
    quad_pen = np.array([0.5 / tau_vec[i] * float((w_mat[i] - h_mat[i]) @ Sig @ (w_mat[i] - h_mat[i])) for i in range(3)])

    def eval_pool(e_draws: np.ndarray) -> tuple[float, float]:
        mu_d = mu_base[None, :] - e_draws
        # Aggregate utility U_bar = sum_i s_i (w_i' mu - quad_pen_i) = m' mu - sum_i s_i quad_pen_i
        U_bar = mu_d @ m - float(s_vec @ quad_pen)
        # Decision loss L = (tau_bar / 2) * ||e_bar||^2_{Sigma^-1}
        L_val = 0.5 * tau_bar * np.einsum("ij,jk,ik->i", e_draws, Sig_inv, e_draws)
        return float(U_bar.mean()), float(L_val.mean())

    U1, L1 = eval_pool(e1)
    U10, L10 = eval_pool(e10)
    psi_sig_mc = float(np.trace(Sig_inv)) * (0.01 ** 2)
    c_sig_mc = float(np.trace(Sig_inv)) * (0.01 ** 2)
    assert abs(U1 - U10) < 5e-5, (U1, U10)
    assert abs(L1 - 0.5 * tau_bar * (c_sig_mc + psi_sig_mc)) / L1 < 0.01
    assert abs(L10 - 0.5 * tau_bar * (c_sig_mc + psi_sig_mc / 10.0)) / L10 < 0.01
    log(f"  Universal pooling (200k MC, 3 assets): E[U_bar](K=1)={U1:.6f}, E[U_bar](K=10)={U10:.6f} "
        f"(invariant!); E[L](K=1)={L1*1e4:.2f} bp, E[L](K=10)={L10*1e4:.2f} bp.")

    # (b) Exclusive pooler GE check: client 0 (s_0=0.15, tau_0=0.80 -> omega_0 = 0.12 / 0.445 = 0.2697)
    omega_0 = s_vec[0] * tau_vec[0] / tau_bar
    u_other = rng.normal(0.0, 0.015, size=(n_draws, n_assets))
    for K, u_own in [(1, u1_draws), (10, u10_draws)]:
        e_own = c_draws + u_own
        e_oth = c_draws + u_other
        e_bar_ge = omega_0 * e_own + (1.0 - omega_0) * e_oth
        mu_d = mu_base[None, :] - e_bar_ge
        w0 = w_mat[0][None, :] + tau_vec[0] * (1.0 - omega_0) * ((e_own - e_oth) @ Sig_inv)
        diff0 = w0 - h_mat[0][None, :]
        U0 = np.einsum("ij,ij->i", w0, mu_d) - (0.5 / tau_vec[0]) * np.einsum("ij,jk,ik->i", diff0, Sig, diff0)
        if K == 1:
            U0_K1 = float(U0.mean())
        else:
            U0_K10 = float(U0.mean())
    gain_mc = s_vec[0] * (U0_K10 - U0_K1)
    gain_th = 0.5 * s_vec[0] * tau_vec[0] * (1.0 - omega_0 ** 2) * (1.0 - 1.0 / 10.0) * psi_sig_mc
    assert abs(gain_mc - gain_th) / gain_th < 0.02, (gain_mc, gain_th)
    log(f"  Exclusive pooler GE gain (s_0={s_vec[0]}, tau_0={tau_vec[0]}, omega_0={omega_0:.4f}, K=1->10): "
        f"MC={gain_mc*1e4:.3f} bp, exact={gain_th*1e4:.3f} bp (1-omega^2={1-omega_0**2:.4f}).")

    # (c) Baseline two-stock monograph calibration (rho_c = 50%, var_indiv = 1.25 pp^2, tau_bar = 0.5, c_M = 0.5 bp)
    sig2 = np.array([[0.15, 0.10], [0.15, -0.10]])
    Sig2_inv = np.linalg.inv(sig2 @ sig2.T)
    tr_inv = float(np.trace(Sig2_inv))
    var_indiv = 1.25e-4
    rho = 0.50
    psi_sig = tr_inv * (1.0 - rho) * var_indiv
    c_sig = tr_inv * rho * var_indiv
    tb = 0.5
    c_M = 0.5e-4
    alpha_real = 1.5
    s_priv = 0.10
    omega_priv = s_priv  # tau_i = tau_bar

    def best_K(weight: float, ps: float = psi_sig) -> int:
        if weight <= 0.0:
            return 1
        return min((0.5 * weight * ps / k + c_M * k, k) for k in range(1, 100))[1]

    k_priv_c = math.sqrt(s_priv * tb * (1.0 - omega_priv ** 2) * psi_sig / (2.0 * c_M))
    k_priv_pt = math.sqrt(s_priv * tb * psi_sig / (2.0 * c_M))
    k_lic_c = math.sqrt(tb * psi_sig / (2.0 * c_M))
    k_soc_c = math.sqrt(alpha_real * psi_sig / (2.0 * c_M))
    k_priv_i = best_K(s_priv * tb * (1.0 - omega_priv ** 2))
    k_lic_i = best_K(tb)
    k_soc_i = best_K(alpha_real)

    def true_soc_cost(k: float) -> float:
        return 0.5 * alpha_real * psi_sig / k + c_M * k

    gap_int_bp = (true_soc_cost(k_lic_i) - true_soc_cost(k_soc_i)) * 1e4
    gap_cont_bp = (true_soc_cost(k_lic_c) - true_soc_cost(k_soc_c)) * 1e4
    core_soc_bp = 0.5 * alpha_real * c_sig * 1e4
    core_share_soc = c_sig / (c_sig + psi_sig / k_soc_i) * 100.0

    log(f"  Baseline monograph calibration (rho=0.50, psi_Sigma=c_Sigma={psi_sig:.6f}, tau_bar={tb}, "
        f"alpha_real={alpha_real}, c_M=0.5 bp):")
    log(f"    K_single = 1")
    log(f"    K_priv(s=10%) = {k_priv_c:.2f} (int {k_priv_i}; price-taking approx {k_priv_pt:.2f})")
    log(f"    K_lic         = {k_lic_c:.2f} (int {k_lic_i})")
    log(f"    K_soc (true)  = {k_soc_c:.2f} (int {k_soc_i})")
    log(f"    Under-provision cost (K_lic={k_lic_i} vs K_soc={k_soc_i}): {gap_int_bp:.2f} bp/yr "
        f"(cont {gap_cont_bp:.2f} bp/yr)")
    log(f"    Shared-core real cost alpha_real*c_Sigma/2 = {core_soc_bp:.2f} bp/yr; "
        f"core share at K_soc={k_soc_i}: {core_share_soc:.1f}%.")

    for rho_s in (0.35, 0.80):
        ps_s = tr_inv * (1.0 - rho_s) * var_indiv
        cs_s = tr_inv * rho_s * var_indiv
        ks_c = math.sqrt(alpha_real * ps_s / (2.0 * c_M))
        ks_i = best_K(alpha_real, ps_s)
        kl_i = best_K(tb, ps_s)
        red10 = ps_s * 0.9 / (cs_s + ps_s) * 100.0
        log(f"    Sensitivity rho={rho_s:.2f}: K=10 MSE cut={red10:.1f}%, K_lic={kl_i}, K_soc={ks_c:.2f} (int {ks_i}).")

    # Pure-exchange over-provision (alpha_real = 0):
    waste_bp = (k_lic_i - 1) * c_M * 1e4
    fee_bp = 0.5 * tb * (1.0 - 1.0 / k_lic_i) * psi_sig * 1e4
    log(f"    Pure exchange (alpha_real=0): K_soc=1 < K_lic={k_lic_i}; licensing wastes {waste_bp:.2f} bp/yr "
        f"in model-building cost while extracting up to {fee_bp:.2f} bp/yr for zero gain in E[U_bar].")
    log("")


# ==============================================================================
# 2. Price learning and the monoculture paradox (CARA-Gaussian noisy REE)
# ==============================================================================
def part2_price_learning_ree() -> None:
    log("2. Price learning and the monoculture paradox in CARA-Gaussian noisy REE")
    log("-" * 88)
    rng = np.random.default_rng(20261223)

    def solve_ree(phi: float, sig_h2: float, sig_ai2: float, sig_x2: float, gamma: float = 2.0):
        w_AIs = (1.0 / sig_ai2) / (1.0 + phi * (1.0 - phi) / (gamma ** 2 * sig_h2 * sig_x2))
        denom = phi * w_AIs + (1.0 - phi) / sig_h2
        a = (phi * w_AIs) / denom
        b = gamma / denom
        V_P = a ** 2 * sig_ai2 + b ** 2 * sig_x2
        tau_H = 1.0 / sig_h2 + 1.0 / V_P
        tau_AI = 1.0 / sig_ai2 + ((1.0 - a) ** 2) / (b ** 2 * sig_x2)
        return V_P, tau_AI, tau_H, a, b, w_AIs

    # (a) Monte Carlo verification of linear REE fixed point and posterior precisions
    phi_t, sig_t2, sig_h2, sig_ai2, sig_x2, gamma = 0.40, 1.0, 0.09, 0.01, 0.25, 2.0
    V_P, tau_AI, tau_H, a, b, w_AIs = solve_ree(phi_t, sig_h2, sig_ai2, sig_x2, gamma)
    n_mc = 300_000
    theta = rng.normal(0.0, math.sqrt(sig_t2), size=n_mc)
    c = rng.normal(0.0, math.sqrt(sig_ai2), size=n_mc)
    eps = rng.normal(0.0, math.sqrt(sig_h2), size=n_mc)
    x = rng.normal(0.0, math.sqrt(sig_x2), size=n_mc)
    s_AI = theta + c
    s_H = theta + eps
    z = theta + a * c - b * x
    # Regress theta on (s_AI, z) and on (s_H, z) to check conditional precisions
    X_AI = np.column_stack([s_AI, z])
    beta_AI = np.linalg.lstsq(X_AI, theta, rcond=None)[0]
    prec_AI_mc = 1.0 / float(np.var(theta - X_AI @ beta_AI))
    X_H = np.column_stack([s_H, z])
    beta_H = np.linalg.lstsq(X_H, theta, rcond=None)[0]
    prec_H_mc = 1.0 / float(np.var(theta - X_H @ beta_H))
    tau0 = 1.0 / sig_t2
    assert abs(prec_AI_mc / (tau0 + tau_AI) - 1.0) < 0.01
    assert abs(prec_H_mc / (tau0 + tau_H) - 1.0) < 0.01
    # Check demand slope on s_AI equals w_AIs / gamma:
    slope_sAI_mc = beta_AI[0] * prec_AI_mc
    assert abs(slope_sAI_mc / w_AIs - 1.0) < 0.01
    log(f"  Linear REE fixed point verified by 300k MC (phi={phi_t}): "
        f"prec_AI={prec_AI_mc:.2f} (th {tau0+tau_AI:.2f}), prec_H={prec_H_mc:.2f} (th {tau0+tau_H:.2f}), "
        f"w_AIs={slope_sAI_mc:.2f} (th {w_AIs:.2f}).")

    # (b) Verify exact full-REE self-correction across 50,000 random (nu, xi) economies:
    #     nu = sig_ai2 / sig_h2 in (0, 1), xi = 1 / (gamma^2 * sig_h2 * sig_x2) > 0.
    #     If xi <= 1 - nu -> phi_eq = 1, V_P(1)/V_P(0) = nu*(xi + nu) <= nu < 1.
    #     If xi > 1 - nu  -> unique interior phi_eq solving nu = (1 - phi^2 xi)/(1 + phi(1-phi)xi)^2,
    #                        with V_P(phi_eq)/V_P(0) = 1 - phi_eq^2 xi < 1 identically!
    nu_draws = rng.uniform(1e-3, 0.999, size=50_000)
    xi_draws = 10.0 ** rng.uniform(-3.0, 3.0, size=50_000)
    max_vp_ratio = 0.0
    max_id_err = 0.0
    for nu, xi in zip(nu_draws, xi_draws):
        if xi <= 1.0 - nu:
            vp_rat = nu * (xi + nu)
            assert vp_rat <= nu + 1e-12
        else:
            lo, hi = 0.0, min(1.0, 1.0 / math.sqrt(xi))
            for _ in range(70):
                phi = 0.5 * (lo + hi)
                rhs = (1.0 - (phi ** 2) * xi) / ((1.0 + phi * (1.0 - phi) * xi) ** 2)
                if rhs > nu:
                    lo = phi
                else:
                    hi = phi
            phi = 0.5 * (lo + hi)
            W = (phi / nu) / (1.0 + phi * (1.0 - phi) * xi)
            vp_rat = (xi * nu * W * W + 1.0) / ((W + 1.0 - phi) ** 2)
            id_err = abs(vp_rat - (1.0 - (phi ** 2) * xi))
            max_id_err = max(max_id_err, id_err)
        max_vp_ratio = max(max_vp_ratio, vp_rat)
    assert max_vp_ratio < 1.0 and max_id_err < 1e-11
    log(f"  Full-REE pure-signal choice (50,000 random (nu, xi)): max V_P(phi_eq)/V_P(0) = {max_vp_ratio:.12f} < 1, "
        f"identity error |V_P/V_P0 - (1 - phi^2 xi)| <= {max_id_err:.2e}.")

    # (c) Calibration matching fig:phase_transition(b) variance ratio: sig_h2=0.09, sig_ai2=0.01 (nu=1/9), gamma=2
    sig_h2_b, sig_ai2_b, gamma_b = 0.09, 0.01, 2.0
    nu_b = sig_ai2_b / sig_h2_b
    sig_x_crit = math.sqrt(sig_ai2_b / (gamma_b ** 2 * (sig_h2_b ** 2 - sig_ai2_b ** 2)))
    log(f"  Baseline calibration (sig_h^2=0.09, sig_ai^2=0.01, nu=1/9, gamma=2): "
        f"V_P(1) > V_P(0) iff sigma_x < {sig_x_crit:.4f}.")
    for sx in (0.10, 0.20, 0.50, 0.80):
        xi_v = 1.0 / (gamma_b ** 2 * sig_h2_b * sx ** 2)
        vp0 = gamma_b ** 2 * sig_h2_b ** 2 * sx ** 2
        vp1 = sig_ai2_b + gamma_b ** 2 * sig_ai2_b ** 2 * sx ** 2
        if xi_v <= 1.0 - nu_b:
            phi_eq = 1.0
            vp_eq = vp1
        else:
            lo, hi = 0.0, min(1.0, 1.0 / math.sqrt(xi_v))
            for _ in range(70):
                mid = 0.5 * (lo + hi)
                rhs = (1.0 - mid ** 2 * xi_v) / ((1.0 + mid * (1.0 - mid) * xi_v) ** 2)
                if rhs > nu_b:
                    lo = mid
                else:
                    hi = mid
            phi_eq = 0.5 * (lo + hi)
            vp_eq = vp0 * (1.0 - phi_eq ** 2 * xi_v)
        log(f"    sigma_x={sx:.2f} (xi={xi_v:6.2f}): full-REE phi_eq={phi_eq:.3f} "
            f"(V_P/V_P0={vp_eq/vp0:.3f}); tipped phi=1 gives V_P(1)/V_P(0)={vp1/vp0:.2f}x.")
    log("")


# ==============================================================================
# 3. Model-free funding cap (1-round, CARA-REE, multi-round, q-theory units)
# ==============================================================================
def solve_discrete_kyle(K: int) -> tuple[float, float]:
    """Exact discrete K-period Kyle (1985) with Sigma_0 = 1, total noise var = 1."""
    du2 = 1.0 / K
    l = 1.0
    lb = 0.5
    S_after = l ** 2 * du2 / lb
    S_prev = S_after / (1.0 - lb)
    lambdas = [l]
    S_end_raw = S_after
    a_prev = 1.0 / (4.0 * l)
    for _ in range(K - 1, 0, -1):
        rhs = (S_prev / du2) * (a_prev ** 2)
        lo, hi = 0.0, 0.5 - 1e-15
        for _ in range(100):
            mid = 0.5 * (lo + hi)
            if (mid ** 2) * 2.0 * (1.0 - mid) / (1.0 - 2.0 * mid) < rhs:
                lo = mid
            else:
                hi = mid
        x = 0.5 * (lo + hi)
        l = x / a_prev
        lb = (1.0 - 2.0 * x) / (2.0 * (1.0 - x))
        S_after = S_prev
        S_prev = S_after / (1.0 - lb)
        lambdas.append(l)
        a_prev = 1.0 / (4.0 * l * (1.0 - x))
    scale = math.sqrt(S_prev)
    R2 = 1.0 - S_end_raw / S_prev
    profit = sum(lam / scale for lam in lambdas) * du2
    return R2, profit


def part3_funding_cap() -> None:
    log("3. Model-free funding cap for costly evidence (1-round, CARA-REE, multi-round)")
    log("-" * 88)
    rng = np.random.default_rng(20261224)

    # (a) 20,000 random non-Gaussian / nonlinear one-round semi-strong markets
    #     Construct exact discrete distribution on M states so P = E[theta | Q] is EXACT!
    max_ratio_1rd = 0.0
    for _ in range(20_000):
        # 8-state discrete joint law with Cov(theta, x) = 0 enforced exactly:
        theta = rng.standard_t(df=5, size=24)
        theta -= theta.mean()
        x = rng.exponential(scale=1.0, size=24) - 1.0
        # Orthogonalize x against 1 and theta:
        x = x - x.mean() - (np.dot(x, theta) / np.dot(theta, theta)) * theta
        sig_t = math.sqrt(float(np.mean(theta ** 2)))
        sig_x = math.sqrt(float(np.mean(x ** 2)))
        # Random partition of states into 4 public price buckets (arbitrary nonlinear strategy!)
        buckets = rng.integers(0, 4, size=24)
        P = np.zeros(24)
        for b in range(4):
            mask = buckets == b
            if np.any(mask):
                P[mask] = theta[mask].mean()
        R2 = float(np.mean(P ** 2)) / (sig_t ** 2)
        if R2 < 1e-10 or R2 > 1.0 - 1e-10:
            continue
        pi_inf = float(np.mean(P * x))
        bound = sig_x * sig_t * math.sqrt(R2 * (1.0 - R2))
        max_ratio_1rd = max(max_ratio_1rd, abs(pi_inf) / bound)
    assert max_ratio_1rd <= 1.0 + 1e-12
    log(f"  20,000 random non-Gaussian nonlinear 1-round markets: max |Pi_inf| / bound = {max_ratio_1rd:.8f} <= 1.")

    # (b) Exact attainment in symmetric N-trader Kyle with perfect signals (sigma_c = sigma_e = 0)
    for N in (1, 2, 10, 100):
        R2 = N / (N + 1.0)
        pi_kyle = math.sqrt(N) / (N + 1.0)
        bound = math.sqrt(R2 * (1.0 - R2))
        assert abs(pi_kyle - bound) < 1e-15
    log("  Symmetric N-trader Kyle (perfect signals, N=1,2,10,100): attains bound with equality (<1e-15).")

    # (c) CARA-Gaussian noisy REE (Grossman-Stiglitz & Verrecchia) aggregate expenditure cap
    #     lambda * v_info <= (1/2) * sig_x * sig_t * sqrt(R^2 (1 - R^2)) <= (1/4) * sig_x * sig_t.
    max_v, max_gs = 0.0, 0.0
    for _ in range(50_000):
        sx = float(rng.uniform(0.05, 2.0))
        st = float(rng.uniform(0.05, 2.0))
        gm = float(rng.uniform(0.2, 8.0))
        lm = float(rng.uniform(0.05, 4.0))
        se = float(rng.uniform(0.05, 3.0))
        a = lm / (gm * se * se)
        # Verrecchia (independent signals)
        vt_P = 1.0 / (1.0 / (st * st) + (a * a) / (sx * sx))
        R2_v = 1.0 - vt_P / (st * st)
        vt_sP = 1.0 / (1.0 / vt_P + 1.0 / (se * se))
        spend_v = lm * (0.5 / gm) * math.log(vt_P / vt_sP)
        if R2_v > 1e-8 and R2_v < 1.0 - 1e-8:
            max_v = max(max_v, spend_v / (0.5 * sx * st * math.sqrt(R2_v * (1.0 - R2_v))))
        # Grossman-Stiglitz (common signal)
        vt_P_gs = 1.0 / (1.0 / (st * st) + 1.0 / (se * se + (sx * sx) / (a * a)))
        R2_gs = 1.0 - vt_P_gs / (st * st)
        vt_s = 1.0 / (1.0 / (st * st) + 1.0 / (se * se))
        spend_gs = lm * (0.5 / gm) * math.log(vt_P_gs / vt_s)
        if R2_gs > 1e-8 and R2_gs < 1.0 - 1e-8:
            max_gs = max(max_gs, spend_gs / (0.5 * sx * st * math.sqrt(R2_gs * (1.0 - R2_gs))))
    assert max_v <= 1.0 + 1e-9 and max_gs <= 1.0 + 1e-9
    log(f"  CARA-Gaussian REE (50,000 random economies): max spend / [(1/2)sig_x*sig_t*sqrt(R^2(1-R^2))] = "
        f"{max_v:.6f} (Verrecchia), {max_gs:.6f} (Grossman-Stiglitz).")

    # (d) Multi-round discrete Kyle approaching continuous-time Kyle (1985): R^2 -> 1, Profit -> sig_x * sig_t
    log("  Multi-round discrete Kyle (Sigma_0=1, total noise var=1):")
    for K in (1, 2, 5, 10, 50, 200, 1000):
        r2_k, prof_k = solve_discrete_kyle(K)
        assert prof_k <= math.sqrt(r2_k) + 1e-12
        log(f"    K={K:4d}: R^2={r2_k:.6f}, Profit/(sig_x*sig_t)={prof_k:.6f} <= sqrt(R^2)={math.sqrt(r2_k):.6f}")

    # (e) Unit- and R^2-consistent comparison with prop:q_dwl (Pi_0 = 25, q = 1, phi_q = 10, e = 1 pp -> sig_theta = 25%)
    pi0, phi_q, e_perm = 25.0, 10.0, 0.01
    sig_P = pi0 * e_perm  # 0.25 (25% price uncertainty)
    dwl_full_bp = (sig_P ** 2) / (2.0 * phi_q) * 1e4  # 31.25 bp (R^2 = 1)
    dwl_half_bp = 0.5 * dwl_full_bp                    # 15.625 bp (R^2 = 0.5)
    sx_ex = 0.10
    cap_1rd_half_bp = 0.5 * sx_ex * sig_P * 1e4                # 125.0 bp (1-round at R^2=0.5)
    cap_multi_half_bp = math.sqrt(0.5) * sx_ex * sig_P * 1e4   # 176.8 bp (multi-round at R^2=0.5)
    cap_multi_full_bp = 1.0 * sx_ex * sig_P * 1e4              # 250.0 bp (multi-round at R^2=1.0)
    sx_be_1rd_half = sig_P / (2.0 * phi_q)                     # 0.0125 (1.25%, matches R^2=0.5 on both sides)
    sx_be_multi_half = sig_P / (2.0 * math.sqrt(2.0) * phi_q)  # 0.008839 (0.884%, matches R^2=0.5 on both sides)
    sx_be_multi_full = sig_P / (2.0 * phi_q)                   # 0.0125 (1.25%, matches R^2=1.0 on both sides)
    assert abs(0.5 * sx_be_1rd_half * sig_P * 1e4 - dwl_half_bp) < 1e-12
    assert abs(math.sqrt(0.5) * sx_be_multi_half * sig_P * 1e4 - dwl_half_bp) < 1e-12
    assert abs(1.0 * sx_be_multi_full * sig_P * 1e4 - dwl_full_bp) < 1e-12
    log(f"  Unit- and R^2-consistent q-theory comparison (Pi_0=25, phi_q=10, q=1, permanent e=1 pp => sig_theta=25%):")
    log(f"    Linearized DWL avoided (one-time per unit capital): {dwl_half_bp:.2f} bp (R^2=0.5), {dwl_full_bp:.2f} bp (R^2=1.0).")
    log(f"    At sigma_x=10%: 1-round (R^2=0.5) cap = {cap_1rd_half_bp:.1f} bp; "
        f"multi-round cap = {cap_multi_half_bp:.1f} bp (R^2=0.5) to {cap_multi_full_bp:.1f} bp (R^2=1.0).")
    log(f"    Matched-R^2 underpayment thresholds: sigma_x < {sx_be_1rd_half*100:.2f}% (1-round at R^2=0.5 or multi-round at R^2=1.0), "
        f"< {sx_be_multi_half*100:.2f}% (multi-round at R^2=0.5).")
    log("")


def main() -> None:
    part1_diversity_welfare()
    part2_price_learning_ree()
    part3_funding_cap()
    out = OUT_DIR / "upgrades.txt"
    out.write_text("\n".join(LINES) + "\n", encoding="utf-8")
    print(f"Wrote {out}")


if __name__ == "__main__":
    main()
