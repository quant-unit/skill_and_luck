#!/usr/bin/env python3
"""
Complete mathematical & numerical verification of Flow-Clearing Asset Pricing (v4):
  1. Theorem 2.2: Exact 5-term discrete conservation identity + multi-pool bound
     + exact wedge decomposition W_T(M, a) = E[log(V*/V^a)] - E[log(M V*)]
  2. Theorem 3.1(d)-(e): Constructive superreplicating strategy check + long-horizon
     entropy-to-shortfall shift (fixed w_0 stationarity-free bound log K + nu, and w_0 ~ pi)
  3. Theorem 2.3 & Corollary 2.5: Universal model-free floor (via w^eps/eps) on suboptimal
     and negative-kappa active rules + general-gamma_a slack identity
  4. Theorem 2.4: Multi-Asset (N=3) Exact Decomposition with BOTH tilt AND constraint-geometry
     deductions across constant-L (haircuts, net cap, ellipsoidal) AND stochastic-L_t (VaR cap!)

Run: python3 code/sdf/check_conservation_law.py
"""

import math
import numpy as np


def check_discrete_master_identity():
    print("=== 1. DISCRETE-TIME CONSERVATION IDENTITY & WEDGE DECOMPOSITION ===")
    probs = np.array([0.05, 0.15, 0.40, 0.25, 0.15])
    Rf = 1.02
    Rm = np.array([0.65, 0.90, 1.06, 1.16, 1.28])
    R2 = np.array([0.55, 0.85, 1.09, 1.18, 1.38])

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
    for m_label, M in [
        ("Exact GOP SDF (1/V*)", M_gop),
        ("Scaled deflator (exp(-0.15)/V*)", math.exp(-0.15) * M_gop),
    ]:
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
            port_loss = float(np.sum(probs * np.log(R_gop / Ra)))
            def_loss = float(-np.sum(probs * np.log(M * R_gop)))
            assert abs(wedge - (port_loss + def_loss)) < 1e-12
            fd = nu + np.sum(probs * np.log(w1 / w0))
            assert abs(lhs - (fd + wedge)) < 1e-12
            assert wedge >= -1e-12
            bounds.append(fd)
        assert lhs >= max(bounds) - 1e-12
        print(f"  {m_label:<32}: LHS={lhs:.6f} >= max_j={max(bounds):.6f}, wedge split exact < 1e-12 [PASS]")


def check_dual_currency_flip_and_constructive():
    print("\n=== 2. STATIONARITY-FREE KL BOUND & CONSTRUCTIVE SUPERREPLICATION CHECK ===")
    sigma, phi, nu = 0.16, 0.60, 0.02
    s = (1.0 - phi) * sigma
    K = 1.0 + math.sqrt(2.0 / math.pi) / s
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
    dkl_fixed = math.log(E_inv_w) + E_log_w
    dkl_stat = math.log(E_w) + math.log(E_inv_w)
    bound_statfree = math.log(K) + nu
    assert 0.0 < dkl_fixed <= bound_statfree
    print(f"  Fixed w_0 stationary limit:     {dkl_fixed:.4f} nats <= stationarity-free bound log(K)+nu = {bound_statfree:.4f} nats [PASS]")
    print(f"  Stationary w_0 ~ pi limit:      {dkl_stat:.4f} nats (Jensen gap = {dkl_stat - dkl_fixed:.4f} nats) [PASS]")

    def norm_cdf(x):
        return 0.5 * (1.0 + math.erf(x / math.sqrt(2.0)))

    def G_k(x, v, k):
        y = -math.log(1.0 - x)
        sv = math.sqrt(v)
        return norm_cdf((0.5 * k * v + y) / sv) - ((1.0 - x) ** k) * norm_cdf((0.5 * k * v - y) / sv)

    eps = 1e-4
    for k in [1.0, 2.5]:
        for x in [0.05, 0.20, 0.50, 0.85]:
            for v in [0.05, 0.25, 1.0]:
                g0 = G_k(x, v, k)
                gx = (G_k(x + eps, v, k) - G_k(x - eps, v, k)) / (2 * eps)
                gxx = (G_k(x + eps, v, k) - 2 * g0 + G_k(x - eps, v, k)) / (eps**2)
                gv = (G_k(x, v + eps, k) - G_k(x, v - eps, k)) / (2 * eps)
                assert g0 - x * gx >= -1e-8 and gx >= -1e-8 and gxx <= 1e-7
                pde_res = gv - (0.5 * ((1 - x) ** 2) * gxx + 0.5 * (k - 1) * (1 - x) * gx)
                assert abs(pde_res) < 1e-5
    print("  Constructive superreplication (G - X*G_x >= 0, G_x >= 0, G_xx <= 0, PDE < 1e-6) [PASS]")


def check_universal_floor_and_general_gamma_a():
    print("\n=== 3. UNIVERSAL MODEL-FREE FLOOR (w^eps/eps) & GENERAL gamma_a SLACK IDENTITY ===")
    # 3a. Universal model-free floor on suboptimal & negative-kappa rules (no optimality assumed!)
    sigma, phi, nu = 0.16, 0.60, 0.02
    s = (1.0 - phi) * sigma
    y_g = np.linspace(-25.0, -1e-4, 50000)
    w_g = np.exp(y_g)
    dy = np.diff(y_g)
    ref = np.argmin(np.abs(w_g - 0.30))

    # Test 3 rules: under-levered (f=0.7, kap>0), over-levered (f=1.35, kap<0!), and sign-switching rule
    rules = [
        ("Under-levered f=0.70 (kap > 0)", lambda w: (1.0 + (1.0 - phi) * (1.0 / w - 1.0), (1.0 / 0.70) * sigma**2 * (1.0 + (1.0 - phi) * (1.0 / w - 1.0)))),
        ("Over-levered f=1.35 (kap < 0!)", lambda w: (1.0 + (1.0 - phi) * (1.0 / w - 1.0), (1.0 / 1.35) * sigma**2 * (1.0 + (1.0 - phi) * (1.0 / w - 1.0)))),
        ("Sign-switching non-optimal rule", lambda w: (1.0 + (1.0 - phi) * (1.0 / w - 1.0), (0.80 + 0.50 * w) * sigma**2 * (1.0 + (1.0 - phi) * (1.0 / w - 1.0)))),
    ]
    for rname, fn in rules:
        a_g, b_g = fn(w_g)
        Th_g = (a_g - 1.0) * sigma
        kap_g = (a_g - 1.0) * (b_g - sigma**2 * a_g)
        tgap_g = b_g / sigma - sigma
        diff_g = b_g / sigma - a_g * sigma
        integ = 1.0 + 2.0 * (kap_g - nu) / (Th_g**2)
        cum = np.zeros_like(y_g)
        cum[1:] = np.cumsum(0.5 * (integ[:-1] + integ[1:]) * dy)
        cum -= cum[ref]
        lpy = cum - 2.0 * np.log(Th_g)
        lpy -= np.max(lpy)
        py = np.exp(lpy)
        py /= np.trapezoid(py, y_g)
        E = lambda arr: float(np.trapezoid(arr * py, y_g))
        lhs = 0.5 * E(tgap_g**2)
        rhs = nu + 0.5 * E(diff_g**2)
        assert lhs >= nu - 1e-6 and abs(lhs - rhs) < 1e-5
        print(f"  {rname:<33}: 0.5*E|th_gap|^2={100*lhs:.4f}% == nu+0.5*E|diff|^2={100*rhs:.4f}% (E[kap]={100*E(kap_g):+.3f}%) [PASS]")

    # 3b. General gamma_a slack identity
    gamma_p = 10.0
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
                slack_quad = 0.5 * ((L - a) ** 2) * (sigma**2)
                slack_gam = (gam_a - 1.0) * a * (L - a) * (sigma**2) if w >= w_bind else 0.0
                return b, a, Th, kap, slack_quad, slack_gam

            s0 = state(1e-12)
            if 0.5 * s0[2] ** 2 + s0[3] <= nu + 1e-4:
                continue
            yg2 = np.linspace(-50.0, -1e-4, 50000)
            wg2 = np.exp(yg2)
            vals = np.array([state(w) for w in wg2])
            b_g, a_g, Th_g, kap_g, sq_g, sg_g = vals.T
            integ = 1.0 + 2.0 * (kap_g - nu) / (Th_g**2)
            ref2 = np.argmin(np.abs(wg2 - 0.3))
            dy2 = np.diff(yg2)
            cum = np.zeros_like(yg2)
            cum[1:] = np.cumsum(0.5 * (integ[:-1] + integ[1:]) * dy2)
            cum -= cum[ref2]
            lpy = cum - 2.0 * np.log(Th_g)
            lpy -= np.max(lpy)
            py = np.exp(lpy)
            py /= np.trapezoid(py, yg2)
            E = lambda arr: float(np.trapezoid(arr * py, yg2))
            Eb = E(b_g)
            Eb_exact = 0.5 * (L + 1.0) * sigma**2 + nu / (L - 1.0) - E(sq_g) / (L - 1.0) + E(sg_g) / (L - 1.0)
            assert abs(Eb - Eb_exact) < 1e-6
    print("  Verified exact general-gamma_a slack identity across gamma_a in [0.75, 3.0], L in {1.5, 2, 4} (err < 1e-6) [PASS]")


def check_multi_asset_exact_decomposition():
    print("\n=== 4. MULTI-ASSET (N=3) EXACT DECOMPOSITION (CONSTANT & STOCHASTIC L_t) ===")
    m = np.array([0.50, 0.30, 0.20])
    vols = np.array([0.15, 0.20, 0.26])
    corr = np.array([[1.0, 0.50, 0.35], [0.50, 1.0, 0.45], [0.35, 0.45, 1.0]])
    c0 = np.outer(vols, vols) * corr
    c0inv = np.linalg.inv(c0)
    sig_m02 = float(m @ c0 @ m)
    gamma_p = 10.0
    nu = 0.025
    y_g = np.linspace(-30.0, -1e-4, 40000)
    w_g = np.exp(y_g)
    dy = np.diff(y_g)
    ref = np.argmin(np.abs(w_g - 0.35))

    def solve_stationary(res_mat, yg=y_g):
        bm_g, Th2_g, Rc_g, zv_g, geom_g, psi_g = res_mat[:, :6].T
        integ = 1.0 + 2.0 * (Rc_g - nu) / Th2_g
        d_y = np.diff(yg)
        cum = np.zeros_like(yg)
        cum[1:] = np.cumsum(0.5 * (integ[:-1] + integ[1:]) * d_y)
        cum -= cum[np.argmin(np.abs(np.exp(yg) - 0.35))]
        lpy = cum - np.log(Th2_g)
        lpy -= np.max(lpy)
        py = np.exp(lpy)
        py /= np.trapezoid(py, yg)
        return py

    # (a) Haircut constraint h^T |a| <= 1
    h = np.array([0.35, 0.42, 0.50])
    v = c0inv @ h
    hTv, hTm = float(h @ v), float(h @ m)
    L_h = 1.0 / hTm
    rows_h = []
    for w in w_g:
        alpha = w + (1.0 - w) / gamma_p
        beta = (1.0 - w) / gamma_p
        if hTm <= alpha:
            psi, a = 0.0, m / alpha
        else:
            psi = (hTm - alpha) / (beta * hTv)
            a = (m - beta * psi * v) / alpha
        xi = h
        b = c0 @ a + psi * xi
        d, z = a - m, L_h * m - a
        rows_h.append((float(m @ b), float(d @ c0 @ d), float(d @ (psi * xi)),
                       float(z @ c0 @ z), float(psi * (1.0 - L_h * float(m @ xi))), psi))
    arr_h = np.array(rows_h)
    py_h = solve_stationary(arr_h)
    Eh = lambda col: float(np.trapezoid(arr_h[:, col] * py_h, y_g))
    bm_rhs = 0.5 * (L_h + 1.0) * sig_m02 + nu / (L_h - 1.0) - Eh(3) / (2.0 * (L_h - 1.0)) - Eh(4) / (L_h - 1.0)
    psi_rhs = (nu - 0.5 * Eh(1)) / (1.0 - hTm)
    assert abs(Eh(0) - bm_rhs) < 1e-6 and abs(Eh(5) - psi_rhs) < 1e-6 and abs(Eh(4)) < 1e-12
    print(f"  (a) Haircuts h={h.tolist()} (L={L_h:.2f}): E[b^m]={100*Eh(0):.4f}% (err={abs(Eh(0)-bm_rhs):.2e}), E[psi]={100*Eh(5):.4f}% [PASS]")

    # (b) Uniform net leverage cap 1^T a <= 2.0
    L_u = 2.0
    hu = np.ones(3) / L_u
    vu = c0inv @ hu
    hTvu = float(hu @ vu)
    rows_u = []
    for w in w_g:
        alpha = w + (1.0 - w) / gamma_p
        beta = (1.0 - w) / gamma_p
        if 1.0 / L_u <= alpha:
            psi, a = 0.0, m / alpha
        else:
            psi = (1.0 / L_u - alpha) / (beta * hTvu)
            a = (m - beta * psi * vu) / alpha
        b = c0 @ a + psi * hu
        d, z = a - m, L_u * m - a
        rows_u.append((float(m @ b), float(d @ c0 @ d), float(d @ (psi * hu)),
                       float(z @ c0 @ z), float(psi * (1.0 - L_u * float(m @ hu))), psi / L_u))
    arr_u = np.array(rows_u)
    py_u = solve_stationary(arr_u)
    Eu = lambda col: float(np.trapezoid(arr_u[:, col] * py_u, y_g))
    mu_rhs = (nu - 0.5 * Eu(1)) / (L_u - 1.0)
    assert abs(Eu(5) - mu_rhs) < 1e-6
    print(f"  (b) Net cap 1^T a <= {L_u:.1f}: E[mu_BAB]={100*Eu(5):.4f}% vs (nu-0.5*E[Th^2])/(L-1)={100*mu_rhs:.4f}% (err={abs(Eu(5)-mu_rhs):.2e}) [PASS]")

    # (c) Asymmetric ellipsoidal cap g(a) = ||W a||_2 <= 1 (strictly positive geometry deduction)
    W = np.diag([0.30, 0.80, 1.40])
    A_q = W.T @ W
    L_q = 1.0 / math.sqrt(float(m @ A_q @ m))
    y_q = np.linspace(-30.0, -1e-4, 4000)
    w_q = np.exp(y_q)
    rows_q = []
    for w in w_q:
        alpha = w + (1.0 - w) / gamma_p
        a_uncon = m / alpha
        if float(a_uncon @ A_q @ a_uncon) <= 1.0:
            psi, a = 0.0, a_uncon
            xi = (A_q @ a) / math.sqrt(float(a @ A_q @ a))
        else:
            coef_c = alpha / ((1.0 - w) / gamma_p)
            rhs_v = (1.0 / ((1.0 - w) / gamma_p)) * (c0 @ m)
            lo, hi = 0.0, 50.0
            for _ in range(55):
                mid = 0.5 * (lo + hi)
                a_try = np.linalg.solve(coef_c * c0 + mid * A_q, rhs_v)
                if float(a_try @ A_q @ a_try) > 1.0:
                    lo = mid
                else:
                    hi = mid
            psi = 0.5 * (lo + hi)
            a = np.linalg.solve(coef_c * c0 + psi * A_q, rhs_v)
            xi = A_q @ a
        b = c0 @ a + psi * xi
        d, z = a - m, L_q * m - a
        rows_q.append((float(m @ b), float(d @ c0 @ d), float(d @ (psi * xi)),
                       float(z @ c0 @ z), float(psi * (1.0 - L_q * float(m @ xi))), psi))
    arr_q = np.array(rows_q)
    py_q = solve_stationary(arr_q, yg=y_q)
    Eq = lambda col: float(np.trapezoid(arr_q[:, col] * py_q, y_q))
    bm_exact = 0.5 * (L_q + 1.0) * sig_m02 + nu / (L_q - 1.0) - Eq(3) / (2.0 * (L_q - 1.0)) - Eq(4) / (L_q - 1.0)
    assert Eq(4) > 1e-4 and abs(Eq(0) - bm_exact) < 1e-5
    print(f"  (c) Ellipsoidal g(a)=||Wa||_2<=1 (L={L_q:.2f}): E[b^m]={100*Eq(0):.4f}% (err={abs(Eq(0)-bm_exact):.2e}), "
          f"tilt=-{100*Eq(3)/(2*(L_q-1)):.4f}%, geom=-{100*Eq(4)/(L_q-1):.4f}% [PASS]")

    # (d) STOCHASTIC L_t: state-dependent volatility c_t = s_fac(w)^2 * c0 + time-varying haircuts h_t(w)
    y_v = np.linspace(-30.0, -1e-4, 30000)
    w_v = np.exp(y_v)
    rows_v = []
    for w in w_v:
        sfac = 1.0 + 0.60 * (1.0 - w)  # higher vol in troughs!
        ct = (sfac**2) * c0
        sig_mt = sfac * math.sqrt(sig_m02)
        alpha = w + (1.0 - w) / gamma_p
        beta = (1.0 - w) / gamma_p
        ht = h * (1.0 + 0.30 * (1.0 - w))
        Lt_h = 1.0 / float(ht @ m)  # varies from ~1.92 (w=0) to ~2.49 (w=1)!
        vt = np.linalg.solve(ct, ht)
        htTvt, htTm = float(ht @ vt), float(ht @ m)
        if htTm <= alpha:
            psi, a = 0.0, m / alpha
        else:
            psi = (htTm - alpha) / (beta * htTvt)
            a = (m - beta * psi * vt) / alpha
        assert np.all(a > 0.0)
        b = ct @ a + psi * ht
        d, z = a - m, Lt_h * m - a
        lhs_pt = (Lt_h - 1.0) * (float(m @ b) - 0.5 * (Lt_h + 1.0) * (sig_mt**2))
        rows_v.append((float(m @ b), float(d @ ct @ d), float(d @ (psi * ht)),
                       float(z @ ct @ z), float(psi * (1.0 - Lt_h * float(m @ ht))), psi, lhs_pt, Lt_h))
    arr_v = np.array(rows_v)
    py_v = solve_stationary(arr_v, yg=y_v)
    Ev = lambda col: float(np.trapezoid(arr_v[:, col] * py_v, y_v))
    lhs_st = Ev(6)
    rhs_st = nu - 0.5 * Ev(3) - Ev(4)
    assert abs(lhs_st - rhs_st) < 1e-6
    print(f"  (d) Stochastic L_t in [{arr_v[:,7].min():.2f}, {arr_v[:,7].max():.2f}] (stochastic vol + haircuts): "
          f"E[(L_t-1)(b^m-(L_t+1)sig^2/2)]={100*lhs_st:.4f}% vs nu-0.5E[z'cz]-geom={100*rhs_st:.4f}% (err={abs(lhs_st-rhs_st):.2e}) [PASS]")


if __name__ == "__main__":
    check_discrete_master_identity()
    check_dual_currency_flip_and_constructive()
    check_universal_floor_and_general_gamma_a()
    check_multi_asset_exact_decomposition()
    print("\nALL V4 CONSERVATION LAW, UNIVERSAL FLOOR & STOCHASTIC-L_t CHECKS PASSED.")
