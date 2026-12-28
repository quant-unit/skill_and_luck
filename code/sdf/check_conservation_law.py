#!/usr/bin/env python3
"""
Complete mathematical & numerical verification of Flow-Clearing Asset Pricing (v2):
  1. Theorem 2.2: Exact 5-term discrete Master Flow-Entropy-Bubble identity + multi-pool bound
  2. Theorem 3.1(e): Continuous Dual-Currency Flip (BOTH fixed w_0 and stationary w_0 ~ pi)
  3. Theorem 2.3 & General gamma_a: Global optimality floor & exact general-gamma_a slack term
  4. Theorem 2.4 (NEW): Multi-Asset (N=3) Preference-Free Equity Premium Law, Cross-Sectional
     Alpha Compression Offset, Garleanu-Pedersen Haircut Shadow Price E[psi], & BAB Intercept E[mu]

Run: python3 code/sdf/check_conservation_law.py
"""

import math
import numpy as np


def check_discrete_master_identity():
    print("=== 1. DISCRETE-TIME MASTER FLOW-ENTROPY-BUBBLE IDENTITY (JUMPS + MULTI-POOL) ===")
    probs = np.array([0.05, 0.15, 0.40, 0.25, 0.15])
    Rf = 1.02
    Rm = np.array([0.65, 0.90, 1.06, 1.16, 1.28])
    R2 = np.array([0.55, 0.85, 1.09, 1.18, 1.38])

    # Exact discrete-time GOP via Newton
    X_ex = np.column_stack([Rm - Rf, R2 - Rf])
    a = np.array([0.5, 0.5])
    for _ in range(30):
        Ra = Rf + X_ex @ a
        grad = (probs / Ra) @ X_ex
        hess = -((probs / (Ra**2))[:, None] * X_ex).T @ X_ex
        step = np.linalg.solve(hess, grad)
        t = 1.0
        while np.min(Rf + X_ex @ (a - t * step)) <= 1e-6:
            t *= 0.5
        a = a - t * step
        if np.linalg.norm(grad) < 1e-13:
            break
    best_a = tuple(a.tolist())
    R_gop = Rf + X_ex @ a
    M_gop = 1.0 / R_gop
    assert abs(np.sum(probs * M_gop * Rf) - 1.0) < 1e-12
    assert abs(np.sum(probs * M_gop * Rm) - 1.0) < 1e-12

    pools = [
        ("Unconstrained GOP", best_a, 0.30, 0.04),
        ("Leverage-capped L=1.5", (1.5, 0.0), 0.25, 0.02),
        ("Cautious tilt", (0.8, 0.4), 0.15, 0.015),
        ("Suboptimal concentrated", (0.3, 1.2), 0.10, 0.03),
    ]
    for m_label, M in [("No-bubble GOP SDF", M_gop), ("Bubble deflator (0.85*M_gop)", 0.85 * M_gop)]:
        Em = np.sum(probs * M * Rm)
        qm = (M * Rm) / Em
        lhs = np.sum(probs * np.log(1.0 / qm)) + math.log(1.0 / Em)
        bounds = []
        for pname, (a1, a2), w0, nu in pools:
            Ra = Rf + a1 * (Rm - Rf) + a2 * (R2 - Rf)
            w1 = w0 * math.exp(-nu) * (Ra / Rm)
            Ea = np.sum(probs * M * Ra)
            qa = (M * Ra) / Ea
            wedge = np.sum(probs * np.log(1.0 / qa)) + math.log(1.0 / Ea)
            fd = nu + np.sum(probs * np.log(w1 / w0))
            assert abs(lhs - (fd + wedge)) < 1e-12
            assert wedge >= -1e-12
            bounds.append(fd)
        assert lhs >= max(bounds) - 1e-12
        print(f"  {m_label:<30}: LHS={lhs:.6f} >= max_j(flow+drift)={max(bounds):.6f}, max_err < 1e-12 [PASS]")


def check_dual_currency_flip_both():
    print("\n=== 2. DUAL-CURRENCY FLIP: FIXED w_0 vs STATIONARY w_0 ~ pi ===")
    sigma, phi, nu = 0.16, 0.60, 0.02
    s = (1.0 - phi) * sigma
    y_g = np.linspace(-20.0, -1e-4, 50000)
    w_g = np.exp(y_g)
    Th = (1.0 / w_g - 1.0) * s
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
    E_half_Th2 = float(np.trapezoid(0.5 * (Th**2) * py, y_g))
    assert abs(E_half_Th2 - nu) < 1e-8

    dkl_fixed = math.log(E_inv_w) + E_log_w
    dkl_stat = math.log(E_w) + math.log(E_inv_w)
    assert dkl_stat > dkl_fixed > 0
    print(f"  Stationary 0.5*E[Theta^2] = {E_half_Th2:.8f} (nu={nu:.8f})")
    print(f"  Fixed deterministic w_0:  DKL(P_0||Q^m_T) -> log E[1/w] + E[log w] = {dkl_fixed:.4f} nats (rate = O(1/T) -> 0)")
    print(f"  Stationary w_0 ~ pi:      DKL(P||Q^m_T)   -> log E[w] + log E[1/w] = {dkl_stat:.4f} nats (rate = O(1/T) -> 0)")
    print(f"  Jensen gap log(E[w]) - E[log w] = {dkl_stat - dkl_fixed:.4f} nats > 0 [PASS]")


def check_general_gamma_a_ep_law():
    print("\n=== 3. GENERAL gamma_a SLACK-ADJUSTED EQUITY PREMIUM LAW ===")
    sigma, gamma_p, nu = 0.16, 10.0, 0.02
    print(f"  {'gam_a':>5} {'L':>5} {'E[b]%':>7} {'Exact Formula%':>15} {'Err':>10} {'E[|th_gap|^2]':>14} {'2*nu+W2':>14}")
    for gam_a in [0.75, 1.0, 1.5, 2.0, 3.0]:
        for L in [1.5, 2.0, 4.0]:
            w_bind = max(0.0, (1.0 - L * gam_a / gamma_p) / (L * (1.0 - gam_a / gamma_p))) if L < gamma_p / gam_a else 0.0

            def state(w):
                if w >= w_bind:
                    b = sigma**2 / (w / gam_a + (1.0 - w) / gamma_p)
                    a = b / (gam_a * sigma**2)
                else:
                    a = L
                    p = (1.0 - L * w) / (1.0 - w)
                    b = gamma_p * sigma**2 * p
                Th = (a - 1.0) * sigma
                kap = (a - 1.0) * (b - sigma**2 * a)
                tgap = b / sigma - sigma
                wsq = ((b / sigma**2 - a) * sigma) ** 2
                slack_quad = 0.5 * ((L - a) ** 2) * (sigma**2)
                slack_gam = (gam_a - 1.0) * a * (L - a) * (sigma**2) if w >= w_bind else 0.0
                return b, a, Th, kap, tgap, wsq, slack_quad, slack_gam

            s0 = state(1e-12)
            if 0.5 * s0[2] ** 2 + s0[3] <= nu + 1e-4:
                continue
            y_g = np.linspace(-50.0, -1e-4, 50000)
            w_g = np.exp(y_g)
            vals = np.array([state(w) for w in w_g])
            b_g, a_g, Th_g, kap_g, tg_g, wsq_g, sq_g, sg_g = vals.T
            integ = 1.0 + 2.0 * (kap_g - nu) / (Th_g**2)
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

            Eb = E(b_g)
            Eb_exact = 0.5 * (L + 1.0) * sigma**2 + nu / (L - 1.0) - E(sq_g) / (L - 1.0) + E(sg_g) / (L - 1.0)
            err = abs(Eb - Eb_exact)
            assert err < 1e-6, f"General gamma_a EP mismatch: {Eb} vs {Eb_exact}"
            et2 = E(tg_g**2)
            ew2 = E(wsq_g)
            assert abs(et2 - (2.0 * nu + ew2)) < 1e-6
            assert et2 >= 2.0 * nu - 1e-6
            print(f"  {gam_a:5.2f} {L:5.1f} {100*Eb:7.3f} {100*Eb_exact:15.3f} {err:10.2e} {et2:14.8f} {2*nu+ew2:14.8f}")


def check_multi_asset_preference_free_law():
    print("\n=== 4. MULTI-ASSET (N=3) PREFERENCE-FREE EQUITY PREMIUM & HAIRCUT-BASIS LAW ===")
    # 1) Strictly interior long-only haircuts h = [0.35, 0.42, 0.50] -> exact equality in Multi-Asset Law!
    m = np.array([0.50, 0.30, 0.20])
    h = np.array([0.35, 0.42, 0.50])
    vols = np.array([0.15, 0.20, 0.26])
    corr = np.array([[1.0, 0.50, 0.35], [0.50, 1.0, 0.45], [0.35, 0.45, 1.0]])
    c = np.outer(vols, vols) * corr
    cinv = np.linalg.inv(c)
    v = cinv @ h
    hTv = float(h @ v)
    hTm = float(h @ m)
    L_eff = 1.0 / hTm
    sig_m2 = float(m @ c @ m)
    gamma_p = 10.0
    nu = 0.025

    def solve_kkt(w):
        alpha = w + (1.0 - w) / gamma_p
        beta = (1.0 - w) / gamma_p
        if hTm <= alpha:
            psi = 0.0
            a = m / alpha
        else:
            psi = (hTm - alpha) / (beta * hTv)
            a = (m - beta * psi * v) / alpha
        assert np.all(a > 0.0), f"a became nonpositive at w={w}: {a}"
        lam = psi * h
        b = c @ a + lam
        bm = float(m @ b)
        d = a - m
        Th2 = float(d @ c @ d)
        R_coll = float(d @ lam)
        z = L_eff * m - a  # includes both slackness AND cross-sectional tilt!
        z_var = float(z @ c @ z)
        # Verify pointwise multi-asset identity:
        #   (L_eff - 1) * (bm - 0.5*(L_eff+1)*sig_m2) == (0.5*Th2 + R_coll) - 0.5*z_var
        lhs_pt = (L_eff - 1.0) * (bm - 0.5 * (L_eff + 1.0) * sig_m2)
        rhs_pt = (0.5 * Th2 + R_coll) - 0.5 * z_var
        assert abs(lhs_pt - rhs_pt) < 1e-12
        # Verify haircut basis between asset 3 (h=0.70) and asset 1 (h=0.25) net of covariance term:
        basis_31 = (b[2] - (c @ a)[2]) - (b[0] - (c @ a)[0])
        assert abs(basis_31 - (h[2] - h[0]) * psi) < 1e-12
        return bm, Th2, R_coll, z_var, psi

    y_g = np.linspace(-30.0, -1e-4, 40000)
    w_g = np.exp(y_g)
    res = np.array([solve_kkt(w) for w in w_g])
    bm_g, Th2_g, Rc_g, zv_g, psi_g = res.T
    integ = 1.0 + 2.0 * (Rc_g - nu) / Th2_g
    ref = np.argmin(np.abs(w_g - 0.35))
    dy = np.diff(y_g)
    cum = np.zeros_like(y_g)
    cum[1:] = np.cumsum(0.5 * (integ[:-1] + integ[1:]) * dy)
    cum -= cum[ref]
    lpy = cum - np.log(Th2_g)
    lpy -= np.max(lpy)
    py = np.exp(lpy)
    py /= np.trapezoid(py, y_g)
    E = lambda arr: float(np.trapezoid(arr * py, y_g))

    E_bm = E(bm_g)
    E_Th2 = E(Th2_g)
    E_Rc = E(Rc_g)
    E_zv = E(zv_g)
    E_psi = E(psi_g)

    bm_formula = 0.5 * (L_eff + 1.0) * sig_m2 + nu / (L_eff - 1.0) - E_zv / (2.0 * (L_eff - 1.0))
    psi_formula = (nu - 0.5 * E_Th2) / (1.0 - hTm)

    print(f"  N=3 correlated assets, h={h.tolist()}, h^T m={hTm:.2f} -> L_eff={L_eff:.2f}, sig_m={100*math.sqrt(sig_m2):.2f}%, nu={100*nu:.2f}%:")
    print(f"    E[b^m] = {100*E_bm:.4f}% vs Multi-Asset Formula = {100*bm_formula:.4f}% (err={abs(E_bm - bm_formula):.2e})")
    print(f"      Breakdown: (L+1)/2*sig_m^2 = {100*0.5*(L_eff+1)*sig_m2:.3f}% + nu/(L-1) = {100*nu/(L_eff-1):.3f}% - tilt/slack = -{100*E_zv/(2*(L_eff-1)):.3f}%")
    print(f"    E[psi] = {100*E_psi:.4f}% vs Haircut-Shadow Formula (nu-0.5*E[Th^2])/(1-h^T m) = {100*psi_formula:.4f}% (err={abs(E_psi - psi_formula):.2e})")
    print(f"    Haircut basis (h3-h1)*E[psi] = {100*(h[2]-h[0])*E_psi:.3f}%/yr")
    assert abs(E_bm - bm_formula) < 1e-6
    assert abs(E_psi - psi_formula) < 1e-6

    # Also test net leverage cap 1^T a <= L = 2.0 (BAB zero-beta intercept E[mu] = (nu - 0.5*E[Th^2])/(L-1))
    L_net = 2.0
    h_u = np.ones(3) / L_net  # 1^T a <= 2.0 <=> h_u^T a <= 1
    v_u = cinv @ h_u
    hTv_u = float(h_u @ v_u)
    hTm_u = float(h_u @ m)  # 1/L_net = 0.5
    res_u = []
    for w in w_g:
        alpha = w + (1.0 - w) / gamma_p
        beta = (1.0 - w) / gamma_p
        if hTm_u <= alpha:
            psi = 0.0
            a = m / alpha
        else:
            psi = (hTm_u - alpha) / (beta * hTv_u)
            a = (m - beta * psi * v_u) / alpha
        mu_bab = psi / L_net  # b = c*a + mu_bab * 1
        d = a - m
        Th2 = float(d @ c @ d)
        Rc = float(d @ (psi * h_u))
        res_u.append((Th2, Rc, mu_bab))
    res_u = np.array(res_u)
    Th2_u, Rc_u, mu_u = res_u.T
    integ_u = 1.0 + 2.0 * (Rc_u - nu) / Th2_u
    cum_u = np.zeros_like(y_g)
    cum_u[1:] = np.cumsum(0.5 * (integ_u[:-1] + integ_u[1:]) * dy)
    cum_u -= cum_u[ref]
    lpy_u = cum_u - np.log(Th2_u)
    lpy_u -= np.max(lpy_u)
    py_u = np.exp(lpy_u)
    py_u /= np.trapezoid(py_u, y_g)
    E_u = lambda arr: float(np.trapezoid(arr * py_u, y_g))
    E_mu = E_u(mu_u)
    mu_form = (nu - 0.5 * E_u(Th2_u)) / (L_net - 1.0)
    print(f"  Uniform leverage cap 1^T a <= {L_net:.1f}: E[mu_BAB] = {100*E_mu:.4f}% vs (nu-0.5*E[Th^2])/(L-1) = {100*mu_form:.4f}% (err={abs(E_mu - mu_form):.2e}) [PASS]")
    assert abs(E_mu - mu_form) < 1e-6


if __name__ == "__main__":
    check_discrete_master_identity()
    check_dual_currency_flip_both()
    check_general_gamma_a_ep_law()
    check_multi_asset_preference_free_law()
    print("\nALL V2 CONSERVATION LAW & MULTI-ASSET CHECKS PASSED.")
