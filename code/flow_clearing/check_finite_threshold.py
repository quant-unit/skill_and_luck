#!/usr/bin/env python3
"""
Standalone numerical & analytical verification script for the Finite-Threshold
Valuation Theorem (Theorem 3.1) and Demand-System Classification in
"Flow-Clearing Asset Pricing" (v5).

Verifies:
  1. Analytical derivatives and PDE identity for F_k(x, eps, v):
       - d_v F = 0.5 (1-x)^2 d_xx F + ((k-1)/2)(1-x) d_x F on (eps, 1)
       - d_x F >= 0, d_xx F <= 0, d_v F <= 0 everywhere on (eps, 1) for k >= 1
       - C^infty smooth transition to 1 at x = 1, recovery of G_k as eps -> 0
  2. Exactness & sharpness of Theorem 3.1(a) (market value E[M_T V_T^m 1_{tau>T}])
     and Theorem 3.1(b) (money-account E[M_T 1_{tau>T}]) via both deterministic
     implicit PDE and fine-step Monte Carlo across (w0, eps, s, T, H, m_bar).
  3. Explicit PDE counterexample showing why eps > 0 requires an SDF (or
     unconstrained continuous-market factorization M = L*K), because
     F_k(x, eps, v) - x d_x F_k(x, eps, v) < 0 near x = eps allows a constrained
     strict-supermartingale pair (M V^m strict supermartingale, M V^a martingale)
     to exceed F_k(w0, eps, s^2 T).
  4. Exact PDE comparison of 6 passive demand systems at realistic finite threshold
     (w0 = 10%, eps = 2%, T = 10y, nu = 0, sigma = 16%):
       CRRA (gamma=10), Hard cap (phi=0.60), Log-price logit (Koijen-Yogo mapping),
       Exponential logit, Probit, and CRRA (gamma=3), plus 30y market valuation.
  5. Calibration table for Section 4.2: market-value distress share (1 - F_k),
     money-account knock-in put floor (1 - F_{k0}), exact PDE physical hitting
     probability P(tau <= T) under GOP, kernel tilt ratio, and binary KL entropy
     floor D_KL(P || Q^m).

Run: python3 code/flow_clearing/check_finite_threshold.py
"""

import math
from pathlib import Path
import numpy as np

OUT = Path("data/sdf/results")
OUT.mkdir(parents=True, exist_ok=True)


def ncdf(x: float) -> float:
    return 0.5 * (1.0 + math.erf(x / math.sqrt(2.0)))


def npdf(x: float) -> float:
    return math.exp(-0.5 * x * x) / math.sqrt(2.0 * math.pi)


def F_k(x: float, eps: float, v: float, k: float = 1.0) -> float:
    """Finite-threshold survival bound F_k(x, eps, v) for x in (eps, 1)."""
    if x <= eps:
        return 0.0
    if x >= 1.0 or v <= 0.0:
        return 1.0
    D = math.log((1.0 - eps) / (1.0 - x))
    sv = math.sqrt(v)
    return ncdf((0.5 * k * v + D) / sv) - math.exp(-k * D) * ncdf((0.5 * k * v - D) / sv)


def G_k(x: float, v: float, k: float = 1.0) -> float:
    return F_k(x, 0.0, v, k)


def solve_tridiag(a: np.ndarray, b: np.ndarray, c: np.ndarray, d: np.ndarray) -> np.ndarray:
    """Thomas algorithm for tridiagonal linear system."""
    n = len(d)
    c_ = np.empty(n - 1)
    d_ = np.empty(n)
    c_[0] = c[0] / b[0]
    d_[0] = d[0] / b[0]
    for i in range(1, n - 1):
        den = b[i] - a[i - 1] * c_[i - 1]
        c_[i] = c[i] / den
        d_[i] = (d[i] - a[i - 1] * d_[i - 1]) / den
    d_[n - 1] = (d[n - 1] - a[n - 2] * d_[n - 2]) / (b[n - 1] - a[n - 2] * c_[n - 2])
    x = np.empty(n)
    x[n - 1] = d_[n - 1]
    for i in range(n - 2, -1, -1):
        x[i] = d_[i] - c_[i] * x[i + 1]
    return x


def pde_1d_survival(wg: np.ndarray, mu: np.ndarray, sig2: np.ndarray, kill: np.ndarray,
                    T: float, n_t: int = 4000, upwind: bool = False) -> np.ndarray:
    """Implicit Euler solver for u_t = -kill*u + mu*u_w + 0.5*sig2*u_ww,
    u(w, 0) = 1 (w > eps), u(eps, t) = 0, u(1, t) = 1."""
    N = len(wg)
    dw = wg[1] - wg[0]
    dt = T / n_t
    u = np.ones(N)
    u[0] = 0.0
    a = np.zeros(N - 1)
    b = np.ones(N)
    c = np.zeros(N - 1)
    for i in range(1, N - 1):
        if upwind:
            if mu[i] >= 0.0:
                cm = 0.5 * sig2[i] / (dw * dw)
                cz = -kill[i] - mu[i] / dw - sig2[i] / (dw * dw)
                cp = mu[i] / dw + 0.5 * sig2[i] / (dw * dw)
            else:
                cm = -mu[i] / dw + 0.5 * sig2[i] / (dw * dw)
                cz = -kill[i] + mu[i] / dw - sig2[i] / (dw * dw)
                cp = 0.5 * sig2[i] / (dw * dw)
        else:
            cm = -mu[i] / (2.0 * dw) + 0.5 * sig2[i] / (dw * dw)
            cz = -kill[i] - sig2[i] / (dw * dw)
            cp = mu[i] / (2.0 * dw) + 0.5 * sig2[i] / (dw * dw)
        a[i - 1] = -dt * cm
        b[i] = 1.0 - dt * cz
        c[i] = -dt * cp
    for _ in range(n_t):
        rhs = u.copy()
        rhs[0] = 0.0
        rhs[N - 1] = 1.0
        u = solve_tridiag(a, b, c, rhs)
    return u


def check_1_analytical_properties():
    print("=== CHECK 1: ANALYTICAL DERIVATIVES & PDE IDENTITY FOR F_k(x, eps, v) ===")
    max_pde_err = 0.0
    max_fxx = -1e9
    max_fv = -1e9
    min_fx = 1e9
    min_f_minus_xfx = 1e9
    for eps in [0.005, 0.02, 0.05, 0.15]:
        for k in [1.0, 1.5, 3.0, 8.0]:
            for v in [0.005, 0.04, 0.25, 1.0]:
                sv = math.sqrt(v)
                for x in np.linspace(eps + 1e-4, 0.995, 40):
                    D = math.log((1.0 - eps) / (1.0 - x))
                    a = (0.5 * k * v + D) / sv
                    b = (0.5 * k * v - D) / sv
                    gp = (2.0 / sv) * npdf(a) + k * math.exp(-k * D) * ncdf(b)
                    gpp = -(2.0 * k / sv + 2.0 * D / (v * sv)) * npdf(a) - (k * k) * math.exp(-k * D) * ncdf(b)
                    fx = gp / (1.0 - x)
                    fxx = (gpp + gp) / ((1.0 - x) ** 2)
                    # Analytical d_v F = 0.5 (1-x)^2 fxx + 0.5 (k-1) (1-x) fx
                    fv_pde = 0.5 * ((1.0 - x) ** 2) * fxx + 0.5 * (k - 1.0) * (1.0 - x) * fx
                    dv = 1e-6 * v
                    fv_num = (F_k(x, eps, v + dv, k) - F_k(x, eps, v - dv, k)) / (2.0 * dv)
                    max_pde_err = max(max_pde_err, abs(fv_pde - fv_num))
                    max_fxx = max(max_fxx, fxx)
                    max_fv = max(max_fv, fv_pde)
                    min_fx = min(min_fx, fx)
                    val = F_k(x, eps, v, k)
                    min_f_minus_xfx = min(min_f_minus_xfx, val - x * fx)
    # Check eps -> 0 recovery
    rec_err = abs(F_k(0.10, 1e-12, 0.064**2 * 10.0, 2.5) - G_k(0.10, 0.064**2 * 10.0, 2.5))
    print(f"  max |d_v F - L F|   = {max_pde_err:.3e}  (PASS < 1e-6)")
    print(f"  max d_xx F          = {max_fxx:.3e}  (<= 0 everywhere)")
    print(f"  max d_v F           = {max_fv:.3e}  (<= 0 everywhere)")
    print(f"  min d_x F           = {min_fx:.3e}  (>= 0 everywhere)")
    print(f"  min (F - x d_x F)   = {min_f_minus_xfx:.4f}  (< 0 near x = eps!)")
    print(f"  |F(eps=1e-12) - G|  = {rec_err:.3e}")
    assert max_pde_err < 1e-5 and max_fxx <= 0.0 and max_fv <= 0.0 and min_fx >= 0.0
    assert min_f_minus_xfx < 0.0 and rec_err < 1e-9


def check_2_pde_and_mc_sharpness():
    print("\n=== CHECK 2: EXACTNESS & SHARPNESS VIA PDE AND MONTE CARLO ===")
    # Under Q^m (market measure, tilt M_T V_T^m = V_T^m/V_T^a in tree with reverse conversion H):
    # In y = -log(1-w): dy = 0.5 k s^2 dt + s dB^Q, hitting y_eps = -log(1-eps).
    # In w: dw = (1-w) H dt + (1-w) s dB^Q  (since d log(1-w) = -H dt - 0.5 s^2 dt - s dB^Q? Check!)
    # Check: y = -log(1-w), 1-w = e^{-y}, dw = e^{-y} dy - 0.5 e^{-y} (dy)^2 = (1-w)(0.5 k s^2 - 0.5 s^2) dt + (1-w) s dB^Q
    #        = (1-w) * H dt + (1-w) s dB^Q  (since 0.5 (k-1) s^2 = H)!!
    # For money-account measure Q (part (b), m_bar = (1 - beta_p) * sigma >= 0 or general m_bar):
    # With passive portfolio p = phi = 0.60, sigma = 0.16, s = 0.064:
    # Under Q (tilt M_T = 1/V_T^a): d(V^m)/V^m = sigma dB^Q_m? Under Q, M V^m is a local martingale,
    # Wait: in the tree with constant stock weight omega = 0 (money account), Appendix B shows
    # dy = 0.5 k_0 s^2 dt + s dB^Q_0 with k_0 = 1 + 2H/s^2 - 2/(1-phi) when p_t = phi < 1!
    # Here (p - m) c m = -(1 - phi) sigma^2 < 0, so m_bar = 0 gives upper bound k_0 = 1 + 2H/s^2,
    # while for p_t > m_t (say p_t = 1 + delta), (p - m) c m = +delta sigma^2 = +(delta sigma / (delta sigma)) * sigma * s = +sigma * s,
    # so m_bar = sigma gives exact sharpness k_0 = 1 + 2H/s^2 + 2 sigma / s!
    cases = [
        ("Part (a) H=0",       0.10, 0.02, 0.064, 10.0, 0.000, 0.00),
        ("Part (a) H=1%/yr",   0.10, 0.02, 0.064, 10.0, 0.010, 0.00),
        ("Part (a) H=2%/yr",   0.30, 0.05, 0.100, 20.0, 0.020, 0.00),
        ("Part (b) m_bar=0.16",0.10, 0.02, 0.064, 10.0, 0.005, 0.16),
    ]
    rng = np.random.default_rng(2026)
    for label, w0, eps, s, T, H, mbar in cases:
        k = 1.0 + 2.0 * H / (s * s) + 2.0 * mbar / s
        v = s * s * T
        exact = F_k(w0, eps, v, k)
        # 1) Deterministic PDE in w on [eps, 1]
        N = 600
        wg = np.linspace(eps, 1.0, N)
        mu_w = (1.0 - wg) * (0.5 * (k - 1.0) * s * s)
        sig2_w = ((1.0 - wg) * s) ** 2
        u = pde_1d_survival(wg, mu_w, sig2_w, np.zeros(N), T, n_t=4000)
        pde_val = float(np.interp(w0, wg, u))
        # 2) Exact Brownian-bridge Monte Carlo in y = log((1-eps)/(1-w))
        D0 = math.log((1.0 - eps) / (1.0 - w0))
        n_steps = 2000
        dt = T / n_steps
        n_paths = 40000
        y = np.full(n_paths, D0)
        alive = np.ones(n_paths, dtype=bool)
        drift = 0.5 * k * s * s * dt
        vol = s * math.sqrt(dt)
        for _ in range(n_steps):
            y_new = y + drift + vol * rng.standard_normal(n_paths)
            # Brownian bridge continuous-crossing adjustment on (y > 0 & y_new > 0)
            p_hit_step = np.where((y > 0) & (y_new > 0), np.exp(-2.0 * y * y_new / (s * s * dt)), 1.0)
            alive &= (y_new > 0) & (rng.random(n_paths) > p_hit_step)
            y = y_new
        mc_val = float(np.mean(alive))
        mc_se = math.sqrt(mc_val * (1.0 - mc_val) / n_paths)
        print(f"  {label:20s}: exact={exact:.5f}, PDE={pde_val:.5f} (err={abs(pde_val-exact):.2e}), MC={mc_val:.5f} +/- {2*mc_se:.4f}")
        assert abs(pde_val - exact) < 5e-4
        assert abs(mc_val - exact) < 4.0 * mc_se


def check_3_strict_supermartingale_counterexample():
    print("\n=== CHECK 3: CONSTRAINED STRICT-SUPERMARTINGALE COUNTEREXAMPLE (eps > 0) ===")
    # Take M V^a = 1 (martingale) and d(M V^m)/(M V^m) = -alpha(w) dt - Theta dB (strict supermartingale, alpha >= 0),
    # A_t = 0, s = 6.4%, w0 = 10%, eps = 2%, T = 10y.
    # Under Q (Girsanov dB^Q = dB + Theta dt): E_P[M_T V_T^m 1_{tau>T}] = E_Q[exp(-int_0^T alpha(w_u) du) 1_{tau>T}],
    # where dw = w * alpha(w) dt + (1-w) s dB^Q.
    # Because F - x F_x < 0 near x = eps, positive alpha(w) localized near eps pushes w away from eps
    # faster than the discounting exp(-int alpha dt) shrinks the payoff, VIOLATING F_1(w0, eps, s^2 T)!
    w0, eps, s, T = 0.10, 0.02, 0.064, 10.0
    exact = F_k(w0, eps, s * s * T, 1.0)
    N = 600
    wg = np.linspace(eps, 1.0, N)
    sig2 = ((1.0 - wg) * s) ** 2
    for name, al_fn in [
        ("alpha = 0 (SDF)",          lambda w: np.zeros_like(w)),
        ("alpha = 2 on w < 0.04",    lambda w: 2.0 * (w < 0.04).astype(float)),
        ("alpha = 20 on w < 0.03",   lambda w: 20.0 * (w < 0.03).astype(float)),
        ("alpha = 200 on w < 0.025", lambda w: 200.0 * (w < 0.025).astype(float)),
    ]:
        al = al_fn(wg)
        u = pde_1d_survival(wg, wg * al, sig2, al, T, n_t=4000, upwind=True)
        val = float(np.interp(w0, wg, u))
        print(f"  {name:26s}: E[M_T V_T^m 1_{{tau>T}}] = {val:.5f}  (vs F_1 = {exact:.5f}, diff = {val - exact:+.5f})")
    al_big = 200.0 * (wg < 0.025).astype(float)
    val_big = float(np.interp(w0, wg, pde_1d_survival(wg, wg * al_big, sig2, al_big, T, n_t=4000, upwind=True)))
    assert val_big > exact + 0.05, "Expected strict violation > +5 pp!"


def check_4_six_model_distress_table():
    print("\n=== CHECK 4: 6-MODEL DISTRESS-PATH VALUE & ASYMPTOTIC VERDICT (w0=10%, eps=2%, T=10y, nu=0) ===")
    sigma = 0.16
    eps = 0.02
    w0 = 0.10
    T = 10.0

    # Match logit (exp), log-price logit (Koijen-Yogo), and probit at p(0.05) = 0.60 with slope p'(0.05) = 4.8
    # (and for log-price logit, r - mu_D = 0.01 so b + r - mu_D = 0.06 at b = 0.05; check exact matching!):
    # 1) Exp logit: p(b) = 1/(1 + exp(-(alpha + eta b))), p' = eta p(1-p) => eta = 4.8 / 0.24 = 20.0
    eta_exp = 4.8 / 0.24
    alpha_exp = math.log(0.6 / 0.4) - eta_exp * 0.05

    # 2) Log-price logit (Koijen-Yogo Section II under Gordon growth P = D/(b + c0), c0 = r - mu_D = 0.01):
    #    p(b)/(1 - p(b)) = C * (b + c0)^{eta_P}
    #    p'(b) = eta_P * p(1-p) / (b + c0) = 4.8 at b = 0.05 => eta_P = 4.8 * 0.06 / 0.24 = 1.20
    c0_ky = 0.01
    eta_ky = 4.8 * (0.05 + c0_ky) / 0.24
    C_ky = (0.6 / 0.4) / ((0.05 + c0_ky) ** eta_ky)

    # 3) Probit: p(b) = N(alpha + eta b), p(0.05)=0.60, p'(0.05)=4.8
    z0 = 0.2533471031357997  # norm.ppf(0.60)
    eta_prob = 4.8 / npdf(z0)
    alpha_prob = z0 - eta_prob * 0.05

    def solve_s_grid(wg, p_fn):
        sv = np.empty_like(wg)
        for i, wv in enumerate(wg):
            if wv <= 0.0:
                sv[i] = 0.0
                continue
            lo, hi = 0.0, 20.0
            while wv * (hi / (sigma * sigma)) + (1.0 - wv) * p_fn(hi) < 1.0:
                hi *= 2.0
            for _ in range(70):
                mid = 0.5 * (lo + hi)
                if wv * (mid / (sigma * sigma)) + (1.0 - wv) * p_fn(mid) < 1.0:
                    lo = mid
                else:
                    hi = mid
            b = 0.5 * (lo + hi)
            sv[i] = sigma * (1.0 - p_fn(b))
        return sv

    N = 600
    wg = np.linspace(eps, 1.0, N)
    models = [
        ("CRRA (gamma=10)",          "exact",  sigma * 9.0 * wg / (1.0 + 9.0 * wg)),
        ("Hard cap (phi=0.60)",      "fails",  np.full_like(wg, 0.40 * sigma)),
        ("Log-price logit (KY)",     "fails",  solve_s_grid(wg, lambda b: (C_ky * (b + c0_ky) ** eta_ky) / (1.0 + C_ky * (b + c0_ky) ** eta_ky))),
        ("Exponential logit",        "fails",  solve_s_grid(wg, lambda b: 1.0 / (1.0 + math.exp(-(alpha_exp + eta_exp * b))))),
        ("Probit",                   "exact",  solve_s_grid(wg, lambda b: ncdf(alpha_prob + eta_prob * b))),
        ("CRRA (gamma=3)",           "exact",  sigma * 2.0 * wg / (1.0 + 2.0 * wg)),
    ]

    lines = []
    lines.append(f"{'Passive demand':24s} | {'Asymp.':6s} | {'s(10%)':6s} | {'s(2%)':6s} | {'Q^m(tau<=10y)':13s} | {'P(tau<=10y)':11s} | {'Tilt Q/P':8s} | {'KL floor':8s}")
    lines.append("-" * 102)
    rows = []
    for name, verdict, sv in models:
        sig2 = ((1.0 - wg) * sv) ** 2
        # Under Q^m (nu = 0, GOP): dw = (1-w) s(w) dB^Q (driftless!)
        u_q = pde_1d_survival(wg, np.zeros(N), sig2, np.zeros(N), T, n_t=4000)
        q_dist = 1.0 - float(np.interp(w0, wg, u_q))
        # Under P (nu = 0, GOP): dw = ((1-w)s(w))^2 / w dt + (1-w)s(w) dB
        u_p = pde_1d_survival(wg, sig2 / wg, sig2, np.zeros(N), T, n_t=4000)
        p_dist = 1.0 - float(np.interp(w0, wg, u_p))
        kl = p_dist * math.log(p_dist / q_dist) + (1.0 - p_dist) * math.log((1.0 - p_dist) / (1.0 - q_dist))
        s10 = float(np.interp(0.10, wg, sv))
        s02 = float(sv[0])
        line = f"{name:24s} | {verdict:6s} | {100*s10:5.2f}% | {100*s02:5.2f}% | {100*q_dist:12.1f}% | {100*p_dist:10.1f}% | {q_dist/p_dist:7.2f}x | {kl:8.3f}"
        lines.append(line)
        rows.append((name, verdict, s10, s02, q_dist, p_dist, kl))
    print("\n".join(lines))

    # Also compute 30y market valuation E[V^m_30 / V^a_30] for Log-price logit (KY) at w0=10% and 30%
    # using exponentially fitted (Scharfetter-Gummel) scheme on y = log(1/w) in [0, Y_max] with uniform dt!
    print("\n  30y market valuation for Log-price logit (Koijen-Yogo, eta_P=1.20, c0=1%, exp-fitted uniform-dt):")
    ky_p_fn = lambda b: (C_ky * (b + c0_ky) ** eta_ky) / (1.0 + C_ky * (b + c0_ky) ** eta_ky)

    def solve_ky_30y_expfit(Y_max=25.0, M=1501, n_t=2500):
        # y = -log(w) in [0, Y_max], w = exp(-y).
        # Under Q^m: dy = +0.5 Theta(w)^2 dt - Theta(w) dB^Q  (drift mu_y = +0.5 th2, diff D_y = 0.5 th2).
        # Operator: L u = D_y u_yy + mu_y u_y with mu_y / D_y = +1 identically!
        # Scharfetter-Gummel / Il'in exponential fitting for constant Peclet pe = mu*h / D = h:
        #   phi(pe) = (pe/2) * coth(pe/2)
        #   L_h u_i = D_y * phi(h) * (u_{i+1} - 2 u_i + u_{i-1})/h^2 + mu_y * (u_{i+1} - u_{i-1})/(2h)
        # Boundary conditions: u(y=0, t) = 1 (w=1), u(y=Y_max, t) = 0 (w=e^{-Y_max}).
        yg = np.linspace(0.0, Y_max, M)
        h = yg[1] - yg[0]
        ww = np.exp(-yg)
        sv_ky = solve_s_grid(ww, ky_p_fn)
        th2 = (((1.0 - ww) / ww) * sv_ky) ** 2
        D_y = 0.5 * th2
        mu_y = 0.5 * th2
        phi_h = (0.5 * h) / math.tanh(0.5 * h)
        dt = 30.0 / n_t
        u = np.ones(M)
        u[-1] = 0.0
        a = np.zeros(M - 1)
        b = np.ones(M)
        c = np.zeros(M - 1)
        for i in range(1, M - 1):
            cm = D_y[i] * phi_h / (h * h) - mu_y[i] / (2.0 * h)
            cz = -2.0 * D_y[i] * phi_h / (h * h)
            cp = D_y[i] * phi_h / (h * h) + mu_y[i] / (2.0 * h)
            a[i - 1] = -dt * cm
            b[i] = 1.0 - dt * cz
            c[i] = -dt * cp
        for _ in range(n_t):
            rhs = u.copy()
            rhs[0] = 1.0
            rhs[-1] = 0.0
            u = solve_tridiag(a, b, c, rhs)
        return float(np.interp(-math.log(0.10), yg, u)), float(np.interp(-math.log(0.30), yg, u))

    ky10_c, ky30_c = solve_ky_30y_expfit(Y_max=20.0, M=1001, n_t=2000)
    ky10_f, ky30_f = solve_ky_30y_expfit(Y_max=25.0, M=2001, n_t=3500)
    print(f"    Y=20 (M=1001, nt=2000): w0=10% -> {100*ky10_c:.3f}%, w0=30% -> {100*ky30_c:.3f}%")
    print(f"    Y=25 (M=2001, nt=3500): w0=10% -> {100*ky10_f:.3f}%, w0=30% -> {100*ky30_f:.3f}%")
    assert abs(ky10_f - ky10_c) < 5e-4 and abs(ky30_f - ky30_c) < 5e-4
    lines.append("")
    lines.append(f"Log-price logit (KY, eta_P=1.20, c0=1%) 30y market valuation (exp-fitted, Y=25): w0=10% -> {100*ky10_f:.2f}%, w0=30% -> {100*ky30_f:.2f}%")
    return rows, lines


def check_5_calibration_table():
    print("\n=== CHECK 5: CALIBRATED FINITE-THRESHOLD DISTRESS BOUNDS (SECTION 4.2 TABLE) ===")
    # Columns: scenario, w0, eps, s, T, H, m_bar, Q^m(tau<=T) >= 1-F_k, Q(tau<=T) >= 1-F_{k0} (if m_bar=0: same; or m_bar=0.16),
    #          GOP P(tau<=T), tilt Q^m/P, binary KL(P||Q^m)
    scenarios = [
        ("Broad market, zero inflows",    0.10, 0.02, 0.064, 10.0, 0.000),
        ("Broad market, H = 0.5%/yr",     0.10, 0.02, 0.064, 10.0, 0.005),
        ("Broad market, H = 1.0%/yr",     0.10, 0.02, 0.064, 10.0, 0.010),
        ("Broad market, tighter eps=1%",  0.10, 0.01, 0.064, 10.0, 0.000),
        ("Broad market, w0=30%, eps=5%",  0.30, 0.05, 0.100, 10.0, 0.000),
        ("Broad market, w0=30%, H=1%",    0.30, 0.05, 0.100, 10.0, 0.010),
        ("High-gap market, w0=30%, T=10", 0.30, 0.05, 0.160, 10.0, 0.005),
        ("Low-vol/dealer scale (s=1.47%)",0.063,0.02, 0.0147,10.0, 0.000),
        ("Low-vol/dealer scale (s=3.0%)", 0.063,0.02, 0.030, 10.0, 0.000),
    ]
    out_lines = []
    hdr = f"{'Scenario':32s} | {'w0':5s} | {'eps':4s} | {'s':5s} | {'H':5s} | {'Q^m>=1-F':8s} | {'P_GOP':6s} | {'Tilt':6s} | {'KL>=nats':8s} | {'eps=0 val':9s}"
    out_lines.append(hdr)
    out_lines.append("-" * len(hdr))
    for name, w0, eps, s, T, H in scenarios:
        k = 1.0 + 2.0 * H / (s * s)
        v = s * s * T
        q_dist = 1.0 - F_k(w0, eps, v, k)
        val_zero = G_k(w0, v, k)
        # Physical hitting prob under GOP with constant reverse inflow H (nu = -H(1/w - 1)):
        # dw = ((1-w)^2 s^2 / w + H(1-w)) dt + (1-w) s dB
        N = 600
        wg = np.linspace(eps, 1.0, N)
        sig2 = ((1.0 - wg) * s) ** 2
        mu_p = sig2 / wg + H * (1.0 - wg)
        u_p = pde_1d_survival(wg, mu_p, sig2, np.zeros(N), T, n_t=4000)
        p_hit = 1.0 - float(np.interp(w0, wg, u_p))
        kl = p_hit * math.log(p_hit / q_dist) + (1.0 - p_hit) * math.log((1.0 - p_hit) / (1.0 - q_dist)) if p_hit < q_dist else 0.0
        out_lines.append(
            f"{name:32s} | {100*w0:4.1f}% | {100*eps:3.0f}% | {100*s:4.1f}% | {100*H:4.1f}% | {100*q_dist:7.1f}% | {100*p_hit:5.1f}% | {q_dist/p_hit:5.2f}x | {kl:8.3f} | {100*val_zero:8.1f}%"
        )
    print("\n".join(out_lines))
    return out_lines


def main():
    check_1_analytical_properties()
    check_2_pde_and_mc_sharpness()
    check_3_strict_supermartingale_counterexample()
    _, model_lines = check_4_six_model_distress_table()
    cal_lines = check_5_calibration_table()

    # Save data for Figure 3(b): Finite-threshold distress-value floor 1 - F_k(w0, eps, s^2 T)
    # across horizon T = 1..30 yr at w0 = 10%, s = 6.4%
    fig_path = OUT / "fig_fc_finite_thresh.dat"
    with open(fig_path, "w") as f:
        f.write("T dist_e2_h0 dist_e2_h1 dist_e1_h0 short_e0_h0\n")
        for T_yr in [1, 2, 3, 4, 5, 6, 8, 10, 12, 15, 18, 20, 25, 30]:
            v_yr = (0.064 ** 2) * T_yr
            k0 = 1.0
            k1 = 1.0 + 2.0 * 0.010 / (0.064 ** 2)
            d_e2_h0 = 100.0 * (1.0 - F_k(0.10, 0.02, v_yr, k0))
            d_e2_h1 = 100.0 * (1.0 - F_k(0.10, 0.02, v_yr, k1))
            d_e1_h0 = 100.0 * (1.0 - F_k(0.10, 0.01, v_yr, k0))
            s_e0_h0 = 100.0 * (1.0 - G_k(0.10, v_yr, k0))
            f.write(f"{T_yr} {d_e2_h0:.3f} {d_e2_h1:.3f} {d_e1_h0:.3f} {s_e0_h0:.3f}\n")
    print(f"Saved distress-curve data to {fig_path}")

    # Save reproducible summary ledger
    out_file = OUT / "finite_threshold_v5.txt"
    with open(out_file, "w") as f:
        f.write("=== FINITE-THRESHOLD VALUATION THEOREM (v5) LEDGER ===\n\n")
        f.write("1. Six-Model Distress-Path Value Table (w0=10%, eps=2%, T=10y, nu=0, sigma=16%):\n")
        f.write("\n".join(model_lines) + "\n\n")
        f.write("2. Calibrated Finite-Threshold Bounds (Section 4.2):\n")
        f.write("\n".join(cal_lines) + "\n")
    print(f"\nSaved ledger to {out_file}")


if __name__ == "__main__":
    main()
