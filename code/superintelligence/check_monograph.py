#!/usr/bin/env python3
"""
Verification, simulation, and figure-data generator for the rewritten monograph:
  On the Superintelligent Portfolio:
  Forecast Convergence, Human Agency, Monoculture, and Reflexivity

Prints every new and recalibrated number to data/superintelligence/results/monograph.txt
and writes pgfplots data tables to data/superintelligence/results/fig_*.dat.
Requires only NumPy. Deterministic seeds throughout.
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


def norm_cdf(x: float | np.ndarray) -> float | np.ndarray:
    if isinstance(x, np.ndarray):
        return 0.5 * (1.0 + np.vectorize(math.erf)(x / math.sqrt(2.0)))
    return 0.5 * (1.0 + math.erf(x / math.sqrt(2.0)))


def write_dat(name: str, header: list[str], rows: list[tuple[float, ...]]) -> None:
    path = OUT_DIR / name
    with path.open("w", encoding="utf-8") as f:
        f.write(" ".join(header) + "\n")
        for row in rows:
            parts = []
            for v in row:
                if v is None or (isinstance(v, float) and (math.isnan(v) or math.isinf(v))):
                    parts.append("nan")
                else:
                    parts.append(f"{v:.8f}")
            f.write(" ".join(parts) + "\n")


def random_spd(rng: np.random.Generator, n: int, scale: float = 0.08) -> np.ndarray:
    a = rng.normal(0.0, scale, size=(n, n))
    return a @ a.T + (scale ** 2) * 0.5 * np.eye(n)


# ==============================================================================
# 1. Section 2: Conditional clearing with Sigma_hat and hedge-proxy error eta_i
# ==============================================================================
def check_unified_clearing(rng: np.random.Generator) -> None:
    max_err_mu = 0.0
    max_err_loss = 0.0
    for _ in range(500):
        n = int(rng.integers(2, 6))
        I = int(rng.integers(2, 5))
        J = int(rng.integers(2, 5))
        Sig = random_spd(rng, n)
        Sig_inv = np.linalg.inv(Sig)
        Sig_hat = random_spd(rng, n)
        Shat_inv = np.linalg.inv(Sig_hat)

        s = rng.dirichlet(np.ones(I))
        p = rng.dirichlet(np.ones(J))
        # Group client types into categories with constant tau inside each
        cat = rng.integers(0, max(1, I - 1), size=I)
        tau_cat = rng.uniform(0.25, 2.0, size=I)
        tau = tau_cat[cat]
        tau_bar = float(s @ tau)
        T2 = float(s @ (tau ** 2))

        h = rng.normal(0.0, 0.4, size=(I, n))
        h_cond = np.zeros_like(h)
        for c_id in np.unique(cat):
            mask = cat == c_id
            h_cond[mask] = (s[mask] @ h[mask]) / s[mask].sum()
        eta = rng.normal(0.0, 0.15, size=(I, n))
        h_hat = h_cond + eta
        h_bar = s @ h
        eta_bar = s @ eta

        m = rng.normal(0.0, 1.0, size=n)
        m = m / m.sum() if abs(m.sum()) > 0.2 else np.ones(n) / n

        e = rng.normal(0.0, 0.03, size=(J, n))
        e_bar = p @ e

        z_sig = (Sig - Sig_hat) @ (m - h_bar) / tau_bar
        z_eta = Sig_hat @ eta_bar / tau_bar
        mu = Sig @ (m - h_bar) / tau_bar - (e_bar + z_sig + z_eta)

        # Solve each account's FOC and verify clearing
        w = np.zeros((I, J, n))
        for i in range(I):
            for j in range(J):
                w[i, j] = h_hat[i] + tau[i] * (Shat_inv @ (mu + e[j]))
        agg = np.einsum("i,j,ijn->n", s, p, w)
        max_err_mu = max(max_err_mu, float(np.max(np.abs(agg - m))))

        # Verify loss decomposition
        # w_i^o = h_i + tau_i Sig^-1 mu
        L_direct = 0.0
        for i in range(I):
            w_opt = h[i] + tau[i] * (Sig_inv @ mu)
            for j in range(J):
                diff = w_opt - w[i, j]
                L_direct += s[i] * p[j] * (diff @ Sig @ diff) / (2.0 * tau[i])

        v_i = np.einsum("j,ijn->in", p, w)
        F = 0.0
        for i in range(I):
            for j in range(J):
                dv = w[i, j] - v_i[i]
                F += s[i] * p[j] * (dv @ Sig @ dv)
        # Disagreement + common + mismatch + cross between (h_i - h_hat_i) and -(e_bar + z_sig + z_eta)
        hedge_term = 0.0
        for i in range(I):
            dh = h[i] - h_hat[i]
            hedge_term += s[i] * (dh @ Sig @ dh) / (2.0 * tau[i])
        z_tot = e_bar + z_sig + z_eta
        z_port = e_bar + (Sig - Sig_hat) @ (m - h_bar - eta_bar) / tau_bar
        assert np.max(np.abs(z_tot - (z_port + Sig @ eta_bar / tau_bar))) < 1e-12
        common_term = 0.5 * tau_bar * float(z_port @ Sig_inv @ z_port)
        cross_term = float(eta_bar @ z_port)
        L_formula = (tau_bar / (2.0 * T2)) * F + hedge_term + common_term + cross_term
        max_err_loss = max(max_err_loss, abs(L_direct - L_formula))

    assert max_err_mu < 1e-12, max_err_mu
    assert max_err_loss < 1e-12, max_err_loss
    log(f"Thm 2.3  Conditional clearing (Sigma_hat + eta_i): 500 random markets passed "
        f"(max clearing err {max_err_mu:.2e}, max loss err {max_err_loss:.2e}).")


# ==============================================================================
# 2. Section 3.3: Characteristic-based Bayesian floor & Matrix covariance test
# ==============================================================================
def check_learning_and_cov_detection(rng: np.random.Generator) -> None:
    # (a) Characteristic-based Bayesian floor: Delta d_t = X theta + eps_t
    n, p, T = 20, 5, 40
    X = rng.normal(0.0, 1.0, size=(n, p))
    Sig = random_spd(rng, n, scale=0.12)
    Sig_inv = np.linalg.inv(Sig)
    Om = random_spd(rng, p, scale=0.05)
    Om_inv = np.linalg.inv(Om)
    G_X = X.T @ Sig_inv @ X
    V_T = np.linalg.inv(Om_inv + T * G_X)
    exact_floor = float(np.trace(G_X @ V_T))
    # Eigenvalue representation
    evals_om, evecs_om = np.linalg.eigh(Om)
    Om_half = evecs_om @ np.diag(np.sqrt(evals_om)) @ evecs_om.T
    lams = np.linalg.eigvalsh(Om_half @ G_X @ Om_half)
    eig_floor = float(np.sum(lams / (1.0 + T * lams)))
    assert abs(exact_floor - eig_floor) < 1e-12

    # Monte Carlo check
    n_mc = 40_000
    chol_om = np.linalg.cholesky(Om)
    chol_sig = np.linalg.cholesky(Sig)
    thetas = rng.normal(size=(n_mc, p)) @ chol_om.T
    # Sufficient statistic: S_bar = (1/T) sum Delta d_t = X theta + eps_bar, eps_bar ~ N(0, Sig/T)
    eps_bar = rng.normal(size=(n_mc, n)) @ (chol_sig.T / math.sqrt(T))
    d_bar = thetas @ X.T + eps_bar
    theta_hat = (T * (d_bar @ Sig_inv @ X)) @ V_T.T
    err = theta_hat - thetas
    e_bar = err @ X.T
    mc_floor = float(np.mean(np.einsum("mi,ij,mj->m", e_bar, Sig_inv, e_bar)))
    log(f"Prop 3.4 Characteristic learning floor (n={n}, p={p}, T={T}): "
        f"exact={exact_floor:.6f}, eig={eig_floor:.6f}, MC={mc_floor:.6f}; "
        f"diffuse p/T={p/T:.4f}, n/T={n/T:.4f}.")
    # Structural break with T_pre = inf, Sigma_Delta = 0.02^2 I, X orthonormal in Sig^-1 (G_X = I/0.15^2)
    for T_post in [5, 10, 20, 50]:
        lam_break = (0.02 ** 2) / (0.15 ** 2)
        fl = p * lam_break / (1.0 + T_post * lam_break)
        log(f"         Post-break (p={p}, sd_break=2pp, vol=15%, T_post={T_post:2d} yr): "
            f"E||e_bar||^2={fl:.5f} (kappa_rms={math.sqrt(fl):.3f}, diffuse rms={math.sqrt(p/T_post):.3f}, p/T={p/T_post:.3f}).")

    # (b) Scalar variance vs. unknown-direction n x n matrix covariance test (Nagao 1973)
    # Scalar log-variance test: Z_N = (log S_N^2 - log v_hat) / sqrt(2/N), v_hat = alpha * v_true
    # Under H1, N S_N^2 / v_true ~ chi2_N, E[log(chi2_N/N)] = psi(N/2) - log(N/2)
    def scalar_needed(alpha: float) -> tuple[float, int]:
        asymp = 8.0 / (math.log(alpha) ** 2)
        # Exact digamma via recurrence/asymptotic or Monte Carlo with 200k draws
        target = 2.0
        for N_r in range(10, 300):
            # E[log(chi2_N/N)] via exact simulation (cached quickly)
            x = rng.chisquare(df=N_r, size=200_000) / N_r
            ez = float(np.mean(np.log(x) - math.log(alpha))) / math.sqrt(2.0 / N_r)
            if ez >= target:
                return asymp, N_r
        return asymp, -1

    a79, n79 = scalar_needed(7.0 / 9.0)
    a59, n59 = scalar_needed(5.0 / 9.0)
    log(f"Sec 3.3  Scalar variance test E[z]=2: alpha=7/9 (vol 13.23% vs 15%) -> asymp={a79:.1f}, sim={n79} obs; "
        f"alpha=5/9 (vol 11.18% vs 15%) -> asymp={a59:.1f}, sim={n59} obs.")

    # Full matrix Nagao test: Q = tr((S_N - I_n)^2) for Y_t ~ N(0, I_n) vs Y_t ~ N(0, D)
    # Under H0 (known mean 0): E[Q] = n(n+1)/N. Exact variance check via MC for n=10, N=200.
    # For rank-1 alternative D = I + (c - 1) e_1 e_1', c = 1/alpha:
    # Leading-order null sd of Q is 2 sqrt(n(n+1)) / N (since (N/2) tr((S-I)^2) -> chi2_{n(n+1)/2} up to shift;
    # specifically for Wishart, Z_Nagao = (N/2) tr((S-I)^2) has mean n(n+1)/2, var = n(n+1) as N -> inf,
    # wait: chi2_df has mean df, var 2*df! With df = n(n+1)/2, var = n(n+1), so sd(Q) = 2 sqrt(n(n+1)) / N!).
    # Verify exact var of (N/2) tr((S_N - I)^2) for n=10, N=5000 (10000 draws):
    n_t, N_t = 10, 5000
    df_t = n_t * (n_t + 1) / 2.0
    qs = np.empty(8000)
    for k in range(8000):
        Z = rng.normal(size=(N_t, n_t))
        S = (Z.T @ Z) / N_t
        qs[k] = 0.5 * N_t * np.sum((S - np.eye(n_t)) ** 2)
    log(f"         Nagao check (n={n_t}, N={N_t}): mean={qs.mean():.2f} (df={df_t:.1f}), "
        f"var={qs.var():.2f} (2*df={2*df_t:.1f}).")
    # Signal under D = I + (c-1) e_1 e_1': delta_E[Q] = (c-1)^2 + [(c^2-1) + 2n(c-1) + (c-1)^2]/N
    # So E[Z_Nagao] - df = (N/2)(c-1)^2 + [n(c-1) + c(c-1)], sd_0 = sqrt(2 df) = sqrt(n(n+1)).
    # For E[(Z_Nagao - df)/sqrt(2 df)] >= 2 (using asymptotic null sd):
    # N_mat = ceil((4 sqrt(n(n+1)) - 2 (n+c)(c-1)) / (c-1)^2).
    # Note: the (n+c)(c-1) term also scales as O(n) at fixed c, so keep the exact mean shift.
    for label, alpha in [("7/9", 7.0 / 9.0), ("5/9", 5.0 / 9.0)]:
        c_alt = 1.0 / alpha
        df2 = (c_alt - 1.0) ** 2
        for n_mat in [10, 100, 500]:
            N_exact = math.ceil((4.0 * math.sqrt(n_mat * (n_mat + 1)) - 2.0 * (n_mat + c_alt) * (c_alt - 1.0)) / df2)
            N_lead = 4.0 * math.sqrt(n_mat * (n_mat + 1)) / df2
            log(f"         Nagao unknown-dir rank-1 (alpha={label}, n={n_mat:3d}): "
                f"exact N = {N_exact} obs (leading-only {N_lead:.0f}).")
        # Also verify small finite-sample check (n=10, c=9/5)
    c_chk = 9.0 / 5.0
    n_chk = 10
    N_chk = 200
    d_sqrt = np.ones(n_chk)
    d_sqrt[0] = math.sqrt(c_chk)
    df_chk = n_chk * (n_chk + 1) / 2.0
    z_alt = np.empty(6000)
    for k in range(6000):
        Z = rng.normal(size=(N_chk, n_chk)) * d_sqrt
        S = (Z.T @ Z) / N_chk
        z_alt[k] = (0.5 * N_chk * np.sum((S - np.eye(n_chk)) ** 2) - df_chk) / math.sqrt(2.0 * df_chk)
    exact_shift = (0.5 * N_chk * (c_chk - 1) ** 2 + n_chk * (c_chk - 1) + c_chk * (c_chk - 1)) / math.sqrt(2.0 * df_chk)
    log(f"         Nagao alt verify (n={n_chk}, c=9/5, N={N_chk}): MC E[z]={z_alt.mean():.3f}, "
        f"exact={exact_shift:.3f}.")
    # Note: the trace-centered Nagao statistic (Q - (tr(S)^2 + tr(S^2))/N) removes the O(n) null shift only under H0;
    # for the classic Frobenius test tr((S-I)^2) the O(n(c-1)) finite-sample variance shift is positive when c>1 and negative when c<1.
    # For an orthogonal/correlation-only perturbation D = I + r (e1 e2' + e2 e1') (same diagonal variances!):
    # tr(D) = n, tr(D^2) = n + 2 r^2, tr((D-I)^2) = 2 r^2 -> exact shift = (N/2)(2 r^2) + r^2 = (N+1) r^2!
    # So E[z] = 2 iff N + 1 = 2 sqrt(n(n+1)) / r^2! Wait—verify!
    for r_corr in [0.2, 0.4, 0.5]:
        for n_mat in [10, 100, 500]:
            N_corr = math.ceil(2.0 * math.sqrt(n_mat * (n_mat + 1)) / (r_corr ** 2) - 1.0)
            log(f"         Nagao off-diag corr error (r={r_corr:.1f}, n={n_mat:3d}): exact N = {N_corr} obs.")
    # Compare scalar vs known-pair vs Nagao: for a pair of correlated unit-var normals, cov test N = 4*(1+r^2)/r^2
    log(f"         Known-pair corr test (r=0.4): null-SD N ~ {4/0.16:.0f} obs "
        f"(alt-SD {4*(1+0.16)/0.16:.0f}); at r=0.2: {4/0.04:.0f} obs (alt-SD {4*(1+0.04)/0.04:.0f}).")


# ==============================================================================
# 3. Section 3.4: Foresight figure data (reproducing Appendix A.4 cleanly)
# ==============================================================================
def check_foresight() -> None:
    rows_a = []
    for H in range(0, 21):
        vals = []
        for Pi in [10.0, 25.0, 50.0]:
            rho = Pi / (1.0 + Pi)
            vals.append(rho ** H)
        rows_a.append((float(H), vals[0], vals[1], vals[2]))
    write_dat("fig_foresight_vol.dat", ["H", "pi10", "pi25", "pi50"], rows_a)

    # Panel B: r = 2%, tau = 0.75, at H=0: premium=3%, R=1.05, vol=15%, Pi=25 -> G = R * 25/26
    r = 0.02
    tau = 0.75
    R0 = 1.05
    G = R0 * 25.0 / 26.0
    # R0^2 (exp(s^2) - 1) = 0.15^2
    es2_m1 = (0.15 ** 2) / (R0 ** 2)
    rows_b = []
    for H in range(0, 31):
        # Solve R - (1+r) = (G/R)^(2H) * R^2 * es2_m1 / tau by bisection on R in (1+r, 1.15)
        lo, hi = 1.0 + r, 1.15
        for _ in range(100):
            mid = 0.5 * (lo + hi)
            lhs = mid - (1.0 + r)
            rhs = ((G / mid) ** (2 * H)) * (mid ** 2) * es2_m1 / tau
            if lhs < rhs:
                lo = mid
            else:
                hi = mid
        R_eq = 0.5 * (lo + hi)
        prem = (R_eq - (1.0 + r)) * 100.0
        vol = math.sqrt(tau * (R_eq - (1.0 + r))) * 100.0
        pi_eq = G / (R_eq - G)
        rows_b.append((float(H), prem, vol, pi_eq))
    write_dat("fig_foresight_mkt.dat", ["H", "prem", "vol", "pi"], rows_b)
    log(f"Sec 3.4  Foresight data written: H=0 prem={rows_b[0][1]:.2f}%, Pi={rows_b[0][3]:.1f}; "
        f"H=5 prem={rows_b[5][1]:.2f}%, Pi={rows_b[5][3]:.1f}; "
        f"H=10 prem={rows_b[10][1]:.2f}%, Pi={rows_b[10][3]:.1f}; "
        f"H=inf Pi={G/(1+r-G):.1f}.")


# ==============================================================================
# 4. Section 3.5: Endogenous-weight multi-asset Gordon equilibrium
# ==============================================================================
def solve_endo_2stock(
    e1: float, e2: float, r: float, v: float, rho: float, tau_bar: float,
    g1: float, g2: float, h1: float = 0.0, h2: float = 0.0,
    D1: float = 1.0, D2: float = 1.0,
) -> tuple[float, float, float, float, float] | None:
    """Solve m2 / (1 - m2) = (D2/D1) * (c1(m2) - g1 - e1) / (c2(m2) - g2 - e2) on (0, 1)."""
    def req(m2: float) -> tuple[float, float]:
        n1 = (1.0 - m2) - h1
        n2 = m2 - h2
        c1 = r + (v / tau_bar) * (n1 + rho * n2)
        c2 = r + (v / tau_bar) * (rho * n1 + n2)
        return c1, c2

    # Feasible lower bound: c2(m2) > g2 + e2
    # c2(m2) = c2(0) + (v(1-rho)/tau_bar) * m2
    c1_0, c2_0 = req(0.0)
    c1_1, c2_1 = req(1.0)
    if c2_1 <= g2 + e2:
        return None
    if c1_0 <= g1 + e1:
        return None
    slope = v * (1.0 - rho) / tau_bar
    lo = max(1e-12, (g2 + e2 - c2_0) / slope + 1e-12) if slope > 0 else 1e-12
    hi = min(1.0 - 1e-12, (c1_0 - g1 - e1) / slope - 1e-12) if slope > 0 else 1.0 - 1e-12
    if lo >= hi:
        return None

    def f(m2: float) -> float:
        c1, c2 = req(m2)
        return m2 * D1 * (c2 - g2 - e2) - (1.0 - m2) * D2 * (c1 - g1 - e1)

    if f(lo) >= 0 or f(hi) <= 0:
        return None
    for _ in range(120):
        mid = 0.5 * (lo + hi)
        if f(mid) < 0:
            lo = mid
        else:
            hi = mid
    m2 = 0.5 * (lo + hi)
    c1, c2 = req(m2)
    P1 = D1 / (c1 - g1 - e1)
    P2 = D2 / (c2 - g2 - e2)
    return m2, P1, P2, c1, c2


def check_endogenous_gordon() -> None:
    # Calibrate so at e=0: Pi1=25, Pi2=50, D1=D2=1 -> m2=2/3, m1=1/3
    v = 0.0325
    rho = 0.0125 / 0.0325
    tau_bar = 0.5
    r = 0.02
    Delta = v * (1.0 - rho) / tau_bar  # 0.04
    m2_0 = 2.0 / 3.0
    c1_0 = r + (v / tau_bar) * ((1.0 - m2_0) + rho * m2_0)
    c2_0 = r + (v / tau_bar) * (rho * (1.0 - m2_0) + m2_0)
    g1 = c1_0 - 1.0 / 25.0
    g2 = c2_0 - 1.0 / 50.0
    e_max_fixed = 1.0 / 50.0
    m2_crit = 0.5 + (g2 - g1) / (2.0 * Delta)
    if m2_crit < 1.0:
        e_max_endo = r + v * (1.0 + rho) / (2.0 * tau_bar) - 0.5 * (g1 + g2)
    else:
        m2_crit = 1.0
        e_max_endo = r + v / tau_bar - g2
    damp_0 = 1.0 / (1.0 + m2_0 * (1.0 - m2_0) * Delta * (25.0 + 50.0))

    # Check finite-difference derivative d log(P2/P1) / de at e=0
    eps = 1e-7
    sp = solve_endo_2stock(eps, eps, r, v, rho, tau_bar, g1, g2)
    sm = solve_endo_2stock(-eps, -eps, r, v, rho, tau_bar, g1, g2)
    assert sp is not None and sm is not None
    fd = (math.log(sp[2] / sp[1]) - math.log(sm[2] / sm[1])) / (2.0 * eps)
    exact_deriv = (50.0 - 25.0) * damp_0
    assert abs(fd - exact_deriv) < 1e-6

    # Check n-stock Jacobian in a random 4-stock economy
    rng_loc = np.random.default_rng(42)
    a4 = rng_loc.uniform(0.0, 0.15, size=(4, 4))
    Sig4 = a4 @ a4.T + 0.02 * np.eye(4)
    D4 = np.ones(4)
    g4 = np.array([0.01, 0.015, 0.02, 0.025])
    r4 = 0.06
    m4 = np.ones(4) / 4.0
    for _ in range(2000):
        c4 = r4 + (Sig4 @ m4) / 0.5
        P4 = D4 / (c4 - g4)
        m4 = 0.5 * m4 + 0.5 * (P4 / P4.sum())
    c4 = r4 + (Sig4 @ m4) / 0.5
    P4 = D4 / (c4 - g4)
    assert np.all(P4 > 0)
    Pi4 = P4 / D4
    M4 = np.diag(m4) - np.outer(m4, m4)
    J4 = np.linalg.solve(np.eye(4) + np.diag(Pi4) @ (Sig4 / 0.5) @ M4, Pi4)
    # Perturb e by eps * 1 (central difference)
    def solve4(de: float) -> np.ndarray:
        mp = m4.copy()
        for _ in range(3000):
            cp = r4 + (Sig4 @ mp) / 0.5
            Pp = D4 / (cp - g4 - de)
            mp = 0.5 * mp + 0.5 * (Pp / Pp.sum())
        return D4 / (r4 + (Sig4 @ mp) / 0.5 - g4 - de)
    fd4 = (np.log(solve4(1e-7)) - np.log(solve4(-1e-7))) / 2e-7
    assert np.max(np.abs(J4 - fd4)) < 1e-6

    log(f"Thm 3.7  Endogenous-weight Gordon (v={v:.4f}, rho={rho:.4f}, tau={tau_bar}, r={r:.2%}, Delta={Delta:.4f}):")
    log(f"         Base e=0: c1={c1_0:.4%}, c2={c2_0:.4%}, g1={g1:.4%}, g2={g2:.4%}, Pi1=25, Pi2=50, m2=66.67%.")
    log(f"         Blow-up threshold: fixed-c e_max={e_max_fixed:.4%}, endo e_max={e_max_endo:.4%} (m2_crit={m2_crit*100:.2f}%).")
    log(f"         d log(P2/P1)/de at e=0: fixed-c=25.00, endo={exact_deriv:.4f} (FD={fd:.4f}, damping={damp_0:.4f}); "
        f"4-stock Jacobian max err={np.max(np.abs(J4-fd4)):.2e}.")

    for e_pp in [0.0, 0.5, 1.0, 1.5, 2.0, 2.5, 2.9]:
        e = e_pp / 100.0
        sol = solve_endo_2stock(e, e, r, v, rho, tau_bar, g1, g2)
        assert sol is not None
        m2, P1, P2, c1, c2 = sol
        ratio_endo = P2 / P1
        ratio_fix = (2.0 * (1.0 - 25.0 * e) / (1.0 - 50.0 * e)) if e < 0.02 else float("inf")
        log(f"         e={e_pp:3.1f} pp: fixed P2/P1={ratio_fix:6.3f}, endo P2/P1={ratio_endo:6.3f}, "
            f"P1={P1:7.2f}, P2={P2:7.2f}, m2={m2*100:5.2f}%, c1={c1*100:5.2f}%, c2={c2*100:5.2f}%, "
            f"spread={(c2-c1)*100:5.2f}%.")

    rows = []
    for k in range(0, 59):
        e_pp = k * 0.05  # 0 to 2.90 pp
        e = e_pp / 100.0
        sol = solve_endo_2stock(e, e, r, v, rho, tau_bar, g1, g2)
        assert sol is not None
        m2, P1, P2, c1, c2 = sol
        ratio_fix = (2.0 * (1.0 - 25.0 * e) / (1.0 - 50.0 * e)) if e <= 0.0175 else float("nan")
        rows.append((e_pp, ratio_fix, P2 / P1, m2 * 100.0, (c2 - c1) * 100.0))
    write_dat("fig_endogenous_m.dat", ["e_pp", "ratio_fix", "ratio_endo", "m2_pct", "spread_pct"], rows)


def check_common_human_error(rng_seed: int) -> None:
    """Cor 4.2 generalized (2026-12-18, LOG entry 13): legacy errors e_j = e_c + u_j with a
    common human part (variance s_c) and idiosyncratic parts (variance s_u); shared-system error
    with variance s_ai and covariance kappa with e_c (uncorrelated with every u_j).
    E||e_bar(phi)||^2 = (1-phi)^2 A_N + 2 phi (1-phi) kappa + phi^2 s_ai, A_N = s_c + s_u / N."""
    def cons(phi: float, s_c: float, s_u: float, n: int, s_ai: float, kappa: float) -> float:
        a_n = s_c + s_u / n
        return (1 - phi) ** 2 * a_n + 2 * phi * (1 - phi) * kappa + phi ** 2 * s_ai

    # Monte Carlo check in 2 dimensions with isotropic errors (Sigma = I for simplicity).
    rng = np.random.default_rng(rng_seed)
    n_draw, dim = 200_000, 2
    for (s_c, s_u, n, s_a, inherit) in [(0.045, 0.045, 20, 0.01, False),
                                         (0.045, 0.045, 20, 0.005, True),
                                         (0.02, 0.07, 5, 0.03, False)]:
        e_c = rng.normal(0, math.sqrt(s_c / dim), (n_draw, dim))
        u = rng.normal(0, math.sqrt(s_u / dim), (n_draw, n, dim))
        e_h = e_c + u.mean(axis=1)
        a = rng.normal(0, math.sqrt(s_a / dim), (n_draw, dim))
        e_si = e_c + a if inherit else a
        s_ai = s_c + s_a if inherit else s_a
        kappa = s_c if inherit else 0.0
        for phi in (0.0, 0.4, 1.0):
            e_bar = (1 - phi) * e_h + phi * e_si
            mc = float(np.mean(np.sum(e_bar ** 2, axis=1)))
            exact = cons(phi, s_c, s_u, n, s_ai, kappa)
            assert abs(mc / exact - 1.0) < 0.01, (s_c, s_u, n, s_a, inherit, phi, mc, exact)
    log("Cor 4.2 (common human error): E||e_bar||^2 = (1-phi)^2(s_c+s_u/N) + 2phi(1-phi)kappa + phi^2 s_AI "
        "confirmed by Monte Carlo (200,000 draws, 3 cases incl. inherited core).")

    # Example of Fig. 4(b): sig_H^2 = 0.09, sig_AI^2 = 0.01, large crowd (N -> inf), independent AI.
    sig_H2, sig_AI2, tau_bar = 0.09, 0.01, 0.5
    thr = sig_AI2 / sig_H2
    log(f"         Large crowd, independent AI: full adoption worsens consensus iff common human share "
        f"rho_H < sig_AI^2/sig_H^2 = {thr:.4f}.")
    for rho_h in (0.0, 0.05, 1.0 / 9.0, 0.25, 0.5):
        c0 = 0.5 * tau_bar * rho_h * sig_H2 * 1e4
        c1 = 0.5 * tau_bar * sig_AI2 * 1e4
        log(f"         rho_H={rho_h:.4f}: consensus loss {c0:6.2f} bp (phi=0) -> {c1:5.2f} bp (phi=1).")
    # Inherited common core: e_SI = e_c + a. Then the condition is s_u/N < s_a < s_u.
    s_c, s_u, s_a = 0.045, 0.045, 0.005
    for n in (5, 9, 10, 100):
        worse = cons(1.0, s_c, s_u, n, s_c + s_a, s_c) > cons(0.0, s_c, s_u, n, s_c + s_a, s_c)
        assert worse == (s_u / n < s_a < s_u)
    log(f"         Inherited core (rho_H=0.5, s_a={s_a}): paradox iff s_u/N < s_a < s_u, i.e. N > {s_u/s_a:.0f} "
        f"(asserted for N = 5, 9, 10, 100).")


# ==============================================================================
# 5. Section 4.1 & 4.2: Adoption rotation in phi + Four-regime calibration
# ==============================================================================
def check_portfolio_regimes() -> None:
    # Phase transition in phi:
    # Base: S_M = 0.30 (tau=0.5, m vol 15%, prem 4.5%), orthogonal legacy bias kappa_H = 2.0 (mega-cap hidden Sharpe ~ 2.02)
    # Client hedge active vol ||b_i||_Sigma = 0.06 (6%), tau_i = 0.5
    S_M = 0.30
    kappa_H = 2.0
    b_vol = 0.06
    tau_i = 0.5
    rows_pt = []
    for k in range(0, 101):
        phi = k / 100.0
        S_star = math.sqrt(S_M ** 2 + ((1.0 - phi) * kappa_H) ** 2)
        alpha_vol = tau_i * (1.0 - phi) * kappa_H
        hedge_share = (b_vol ** 2) / (b_vol ** 2 + alpha_vol ** 2) * 100.0
        rows_pt.append((phi, S_star, alpha_vol * 100.0, hedge_share))
    write_dat("fig_phase_sharpe.dat", ["phi", "S_star", "alpha_vol_pct", "hedge_share_pct"], rows_pt)
    log(f"Prop 4.1 Adoption rotation (S_M={S_M}, kappa_H={kappa_H}, ||b||=6%, tau=0.5):")
    for idx in [0, 50, 90, 95, 99, 100]:
        phi, ss, av, hs = rows_pt[idx]
        log(f"         phi={phi:4.2f}: S*={ss:.3f}, alpha_vol={av:6.2f}%, hedge_share={hs:6.2f}%.")

    # Kleinberg-Raghavan pricing paradox:
    # Humans have independent zero-mean errors with individual MSE sigma_H^2 = 0.09 (kappa_H = 0.30, K_H -> inf, so e_bar_H = 0)
    # Shared AI has error sigma_AI^2 = 0.01 (kappa_AI = 0.10, 9x lower individual MSE!)
    sig_H2 = 0.09
    sig_AI2 = 0.01
    tau_bar = 0.5
    rows_kr = []
    for k in range(0, 101):
        phi = k / 100.0
        avg_indiv = (1.0 - phi) * sig_H2 + phi * sig_AI2
        cons_mse = (phi ** 2) * sig_AI2
        avg_loss_bp = 0.5 * tau_bar * avg_indiv * 1e4
        cons_loss_bp = 0.5 * tau_bar * cons_mse * 1e4
        rows_kr.append((phi, avg_indiv, cons_mse, avg_loss_bp, cons_loss_bp))
    write_dat("fig_phase_paradox.dat", ["phi", "indiv_mse", "cons_mse", "indiv_bp", "cons_bp"], rows_kr)
    priv_gain_bp = 0.5 * tau_bar * (sig_H2 - sig_AI2) * 1e4
    log(f"         KR paradox (sig_H^2={sig_H2}, sig_AI^2={sig_AI2}, tau=0.5): "
        f"private gain={priv_gain_bp:.1f} bp; indiv loss {rows_kr[0][3]:.1f} -> {rows_kr[100][3]:.1f} bp; "
        f"consensus loss {rows_kr[0][4]:.1f} -> {rows_kr[100][4]:.1f} bp.")
    check_common_human_error(rng_seed=20261218)

    # Four-regime calibration (tau = 0.5, sigma = [[0.15, 0.10], [0.15, -0.10]], z = 0.01 * 1)
    sig = np.array([[0.15, 0.10], [0.15, -0.10]])
    Sig = sig @ sig.T
    Sig_inv = np.linalg.inv(Sig)
    m = np.array([0.5, 0.5])
    d = np.array([0.3, -0.3])
    tau = 0.5
    mu_B = (Sig @ m) / tau  # 0.045 * 1
    d_norm = math.sqrt(float(d @ Sig @ d))  # 0.06
    z = np.array([0.01, 0.01])
    L_dis = 0.5 * (d_norm ** 2) / tau * 1e4  # 36 bp
    L_hdg = 0.5 * (d_norm ** 2) / tau * 1e4  # 36 bp
    L_A = L_dis + L_hdg  # 72 bp
    L_C = 0.5 * tau * float(z @ Sig_inv @ z) * 1e4  # 11.111 bp
    # Equivalent Sigma_hat = alpha * Sigma with (1 - alpha) * 0.045 = 0.01 -> alpha = 7/9
    alpha_sig = 7.0 / 9.0
    vol_hat_m = math.sqrt(alpha_sig) * 0.15
    vol_hat_s = math.sqrt(alpha_sig * Sig[0, 0])
    # Cash shift for an informed tau=0.5 client at C_mu prices (3.50% vs 4.50%):
    # w_i^o = h_i + (7/9) m -> holds 2/9 in cash!
    # Growth gap g(m) - g_bar = 0.5 * D = 0.5 * 0.0036 = 18 bp
    # Break-even bias z* offsetting full 72 bp: 0.25 * (z*/0.15)^2 = 0.0072 -> z* = 0.15 * sqrt(0.0288)
    z_star = 0.15 * math.sqrt(2.0 * (L_A / 1e4) / tau)
    log(f"Sec 4.2  Four-regime table (tau={tau}, ||d||={d_norm*100:.1f}%, stock vol={math.sqrt(Sig[0,0])*100:.2f}%, "
        f"corr={Sig[0,1]/Sig[0,0]:.4f}):")
    log(f"         Base prem={mu_B[0]*100:.2f}%, S_M={mu_B[0]/0.15:.2f}, g(m)-gbar={0.5*d_norm**2*1e4:.1f} bp.")
    log(f"         L_A={L_A:.1f} bp (dis {L_dis:.1f} + hdg {L_hdg:.1f}), L_agree={L_hdg:.1f} bp, "
        f"L_B=0 bp, L_Cmu=L_Csig={L_C:.2f} bp (true prem {(mu_B[0]-0.01)*100:.2f}%).")
    log(f"         C_Sigma: alpha=7/9, mkt vol {vol_hat_m*100:.2f}%, stock vol {vol_hat_s*100:.2f}%, "
        f"informed cash shift=2/9={2/9*100:.1f}%, break-even z*={z_star*100:.2f} pp.")
    # Matching statistic M = sum (s_i/tau_i) ||delta_i||^2 = 72 bp (twice the 36 bp disclosure gain)
    log(f"         Matching value V_match (Regime B/C) = {d_norm**2/tau*1e4:.1f} bp; GOP in B = 2m, in C = (14/9)m.")

    # Hidden risk tolerance (tau_1 = 0.25, tau_2 = 0.75 -> mean 0.50, harmonic mean = 2/(4 + 4/3) = 0.375)
    t1, t2 = 0.25, 0.75
    t_harm = 1.0 / (0.5 / t1 + 0.5 / t2)
    t_mean = 0.5 * (t1 + t2)
    vM = 0.0225
    log(f"Sec 4.3  Hidden tolerance (tau=0.25, 0.75): harm={t_harm:.3f}, mean={t_mean:.3f}.")
    log(f"         No hedges: prem {vM/t_harm*100:.2f}% -> {vM/t_mean*100:.2f}%.")
    h_tilt = t_harm * (0.5 * 1.0 / t1)  # 0.75
    log(f"         h1=m, h2=0: eff h={h_tilt:.2f} -> 0.50; prem {(1-h_tilt)*vM/t_harm*100:.2f}% -> {0.5*vM/t_mean*100:.2f}%.")


# ==============================================================================
# 6. Section 4.4: Kim-Omberg (1996) exact intertemporal hedge calibration
# ==============================================================================
def check_kim_omberg() -> None:
    """
    Exact single-factor Kim-Omberg (1996) ODE verification for CRRA utility J(W, X, s) = W^(1-g)/(1-g) * phi(X, s),
    where X_t = sigma_M / tau_bar_t is the market Sharpe ratio (mean-reverting OU):
      dR = (r + sigma_M X_t) dt + sigma_M dZ_t
      dX = k_X (X_bar - X_t) dt + sigma_X dB_t,   corr(dZ, dB) = rho_X.
    Write phi(X, s) = exp(A(s) + B(s) X + 0.5 C(s) X^2), s = T - t remaining horizon.
    """
    def solve_ko(gamma: float, k_X: float, X_bar: float, sig_X: float, rho_X: float, s_max: float) -> tuple[float, float, float]:
        # HJB: phi_s = (1-g)r phi + (1-g)/(2g) X^2 phi + (k_X(X_bar-X) + (1-g)/g rho_X sig_X X) phi_X
        #              + 0.5 sig_X^2 (phi_XX + (1-g)/g rho_X^2 phi_X^2 / phi)
        # Plug phi = exp(A + B X + 0.5 C X^2), phi_X/phi = B + C X, phi_XX/phi = C + (B + C X)^2:
        # C' = (1-g)/g + 2 (-k_X + (1-g)/g rho_X sig_X) C + sig_X^2 (1 + (1-g)/g rho_X^2) C^2
        # B' = k_X X_bar C + (-k_X + (1-g)/g rho_X sig_X) B + sig_X^2 (1 + (1-g)/g rho_X^2) B C
        q = (1.0 - gamma) / gamma
        a0 = q
        a1 = -k_X + q * rho_X * sig_X
        a2 = (sig_X ** 2) * (1.0 + q * (rho_X ** 2))
        dt = 0.001
        steps = int(round(s_max / dt))
        B = 0.0
        C = 0.0
        for _ in range(steps):
            def rhs(b: float, c: float) -> tuple[float, float]:
                dc = a0 + 2.0 * a1 * c + a2 * c * c
                db = k_X * X_bar * c + a1 * b + a2 * b * c
                return db, dc
            k1b, k1c = rhs(B, C)
            k2b, k2c = rhs(B + 0.5 * dt * k1b, C + 0.5 * dt * k1c)
            k3b, k3c = rhs(B + 0.5 * dt * k2b, C + 0.5 * dt * k2c)
            k4b, k4c = rhs(B + dt * k3b, C + dt * k3c)
            B += (dt / 6.0) * (k1b + 2 * k2b + 2 * k3b + k4b)
            C += (dt / 6.0) * (k1c + 2 * k2c + 2 * k3c + k4c)
        return B, C, B + C * X_bar

    sig_M = 0.15
    X_bar = 0.30  # corresponds to tau_bar = 0.5 (premium 4.5%, vol 15%)
    k_X = 0.20    # half-life ~ 3.47 years
    sig_X = 0.10
    rho_X = -0.80  # when aggregate risk aversion X rises, market falls (discount-rate news!)
    log(f"Prop 4.5 Kim-Omberg intertemporal hedge (partial eq., X_bar={X_bar}, k_X={k_X}, sig_X={sig_X}, rho_X={rho_X}, sig_M={sig_M}):")
    for gamma in [1.0, 2.0, 4.0]:
        tau_i = 1.0 / gamma
        myopic = X_bar / (gamma * sig_M)
        for hor in [1.0, 10.0, 30.0]:
            B, C, dlogphi = solve_ko(gamma, k_X, X_bar, sig_X, rho_X, hor)
            hedge = (tau_i / sig_M) * rho_X * sig_X * dlogphi
            log(f"         gamma={gamma:.0f} (tau={tau_i:.2f}), T={hor:2.0f} yr: "
                f"myopic={myopic*100:6.1f}%, hedge={hedge*100:+6.1f}%, total={(myopic+hedge)*100:6.1f}% "
                f"(hedge/myopic={hedge/myopic*100:+5.1f}%).")


# ==============================================================================
# 7. Section 4.5: Endogenous model diversity
# ==============================================================================
def check_model_diversity() -> None:
    sig = np.array([[0.15, 0.10], [0.15, -0.10]])
    Sig = sig @ sig.T
    Sig_inv = np.linalg.inv(Sig)
    # Individual error variance 1.25 pp^2 per stock, split by the common share rho
    # (2026-12-18: rho = 0.5, up from 0.2 = sd 0.5 pp common / 1.0 pp specific; LOG entry 10).
    # c ~ N(0, rho * 1.25e-4 I_2), u_k ~ N(0, (1 - rho) * 1.25e-4 I_2)
    var_indiv = 1.25e-4
    rho = 0.5
    psi_sig = float(np.trace(Sig_inv)) * (1.0 - rho) * var_indiv
    c_sig = float(np.trace(Sig_inv)) * rho * var_indiv
    tau_bar = 0.5
    log(f"Prop 4.6 Model diversity (rho={rho:.2f}, sd_c=sd_u={math.sqrt(rho*var_indiv)*100:.3f} pp, "
        f"psi_Sigma={psi_sig:.6f}, c_Sigma={c_sig:.6f}, tau_bar={tau_bar}):")
    for K in [1, 2, 5, 10]:
        pool_bp = 0.5 * tau_bar * (1.0 - 1.0 / K) * psi_sig * 1e4
        red = (psi_sig * (1.0 - 1.0 / K)) / (c_sig + psi_sig) * 100.0
        log(f"         K={K:2d}: pooling gain (tau=0.5)={pool_bp:5.2f} bp/yr, consensus MSE reduction={red:5.1f}%.")
    # True social optimum minimizes real-allocation externality + model cost (since E[U_bar] is invariant to K under pooling):
    #   K_soc = sqrt(alpha_real * psi_sig / (2 c_M)),
    #   K_lic = sqrt(tau_bar * psi_sig / (2 c_M)),
    #   K_priv(s_i) = sqrt(s_i * tau_i * (1 - omega_i^2) * psi_sig / (2 c_M)), omega_i = s_i * tau_i / tau_bar.
    c_M = 0.5e-4  # 0.5 bp of aggregate wealth per independent model per year
    alpha_real = 1.5  # real-economy + pricing externality weight = 3x tau_bar
    omega_10 = 0.10  # tau_i = tau_bar
    K_lic = math.sqrt(tau_bar * psi_sig / (2.0 * c_M))
    K_soc = math.sqrt(alpha_real * psi_sig / (2.0 * c_M))
    K_s10 = math.sqrt(0.10 * tau_bar * (1.0 - omega_10 ** 2) * psi_sig / (2.0 * c_M))
    # Exact integer optimum minimizing (w/2) * psi_sig / K + c_M * K
    def best_K(w: float) -> int:
        if w <= 0.0:
            return 1
        vals = [(0.5 * w * psi_sig / K + c_M * K, K) for K in range(1, 50)]
        return min(vals)[1]
    log(f"         At c_M=0.5 bp/yr, alpha_real={alpha_real}: K_single=1, "
        f"K_priv(s=10%)={K_s10:.2f} (int {best_K(0.1*tau_bar*(1.0 - omega_10**2))}), "
        f"K_lic={K_lic:.2f} (int {best_K(tau_bar)}), K_soc={K_soc:.2f} (int {best_K(alpha_real)}).")
    # Welfare stakes: true real-economy under-provision (K_lic instead of K_soc, integer optima) versus the
    # common core that no K removes; share of the consensus error left at K_soc that is core.
    def soc_cost(K: float) -> float:
        return 0.5 * alpha_real * psi_sig / K + c_M * K
    k_lic_i, k_soc_i = best_K(tau_bar), best_K(alpha_real)
    gap_bp = (soc_cost(k_lic_i) - soc_cost(k_soc_i)) * 1e4
    core_bp = 0.5 * alpha_real * c_sig * 1e4
    core_share = c_sig / (c_sig + psi_sig / k_soc_i) * 100.0
    log(f"         Under-provision cost K_lic={k_lic_i} vs K_soc={k_soc_i}: {gap_bp:.2f} bp/yr; "
        f"common-core real cost alpha_real*c_Sigma/2 = {core_bp:.2f} bp/yr; core share of "
        f"consensus error at K_soc = {core_share:.1f}%.")
    # Sensitivity in rho at fixed individual error variance
    for rho_s in (0.35, 0.80):
        psi_s = float(np.trace(Sig_inv)) * (1.0 - rho_s) * var_indiv
        c_s = float(np.trace(Sig_inv)) * rho_s * var_indiv
        red_s = psi_s * 0.9 / (c_s + psi_s) * 100.0
        k_soc_s = math.sqrt(alpha_real * psi_s / (2.0 * c_M))
        vals_s = [(0.5 * alpha_real * psi_s / K + c_M * K, K) for K in range(1, 50)]
        log(f"         Sensitivity rho={rho_s:.2f}: K=10 consensus MSE reduction={red_s:.1f}%, "
            f"K_soc={k_soc_s:.2f} (int {min(vals_s)[1]}).")
    # Also note for c_M = 1 bp/yr
    c_M2 = 1.0e-4
    log(f"         At c_M=1.0 bp/yr, alpha_real={alpha_real}: "
        f"K_lic={math.sqrt(tau_bar*psi_sig/(2*c_M2)):.2f}, "
        f"K_soc={math.sqrt(alpha_real*psi_sig/(2*c_M2)):.2f}.")


# ==============================================================================
# 8. Section 5.3: Closed-loop risk model & self-confirming equilibrium
# ==============================================================================
def check_risk_loop() -> None:
    """
    Exact nonlinear within-period pricing with share phi of adaptive risk managers:
      v_hat_{t+1} = (1 - rho_v) v_bar + rho_v v* + lambda * (u_t^2 - v*)  [around steady state v_bar = v*]
      Wait: enforce positivity v_hat_{t+1} = max(v_min, v* + lambda (u_t^2 - v*))
      Using exact Prop 5.3 clearing multiplier:
        Delta c(u^2; v*, phi) = (v*/tau_bar) * [ phi * x / (1 + (1 - phi) * x) ],  x = lambda * (u^2 - v*) / v*
      Note x > -1 iff lambda < 1 (since u^2 >= 0 => x >= -lambda > -1 automatically!).
      Return surprise equation:
        g(u) := u + D_v * (Delta c(u^2; v*, phi) - m_c) = eps
      where m_c = E[Delta c(u^2; v*, phi)] ensures E[u] = 0 identically, and v* = E[u^2]!
    """
    sig_0 = 0.15
    v_0 = sig_0 ** 2
    tau_bar = 0.5
    rho = 0.96
    rho_v = 0.85
    lam = 0.08
    D_v = rho / (1.0 - rho * rho_v)
    theta_1 = lam * D_v / tau_bar

    def dc(u: float | np.ndarray, vstar: float, phi: float) -> float | np.ndarray:
        x = lam * (u * u - vstar) / vstar
        return (vstar / tau_bar) * (phi * x) / (1.0 + (1.0 - phi) * x)

    def dc_du(u: float | np.ndarray, vstar: float, phi: float) -> float | np.ndarray:
        x = lam * (u * u - vstar) / vstar
        denom = 1.0 + (1.0 - phi) * x
        return (2.0 * phi * lam / tau_bar) * u / (denom * denom)

    # Check exact threshold phi_fold where min_u g'(u) = 0 (at v* = v_0 and at self-confirming v*)
    def min_gprime(vstar: float, phi: float) -> tuple[float, float]:
        us = np.linspace(-3.0, 0.0, 60001)
        gp = 1.0 + D_v * dc_du(us, vstar, phi)
        idx = int(np.argmin(gp))
        return float(gp[idx]), float(us[idx])

    # Bisect phi_fold at fixed v* = v_0
    # Wait: g'(u) = 1 + 2 theta u / (1 + (1-phi) x)^2, theta = phi lam D_v / tau_bar
    lo, hi = 0.01, 1.0
    for _ in range(80):
        mid = 0.5 * (lo + hi)
        if min_gprime(v_0, mid)[0] > 0:
            lo = mid
        else:
            hi = mid
    phi_fold_v0 = 0.5 * (lo + hi)
    gp1, u1 = min_gprime(v_0, 1.0)
    # Also exact analytical min of u / (a + b u^2)^2: occurs at u = -sqrt(a / (3 b)),
    # where a = 1 - (1-phi)*lam, b = (1-phi)*lam / v*.
    # Check: d/du [u (a + b u^2)^-2] = (a - 3 b u^2)/(a + b u^2)^3 = 0 => u^2 = a/(3 b)!
    # Value of u/(a+bu^2)^2 at min: -sqrt(a/(3b)) / (4a/3)^2 = -(3 sqrt(3)) / (16 a^(3/2) sqrt(b)).
    # So min_u g'(u) = 1 - (2 phi lam D_v / tau_bar) * 3 sqrt(3) / (16 a^(3/2) sqrt((1-phi) lam / v*))
    #                = 1 - (3 sqrt(3) / 8) * (phi sqrt(lam v*) D_v / tau_bar) / (sqrt(1-phi) * (1 - (1-phi) lam)^(3/2))!
    def min_gp_exact(vstar: float, phi: float) -> float:
        a = 1.0 - (1.0 - phi) * lam
        b = (1.0 - phi) * lam / vstar
        return 1.0 - (2.0 * phi * lam * D_v / tau_bar) * (3.0 * math.sqrt(3.0)) / (16.0 * (a ** 1.5) * math.sqrt(b))

    assert abs(min_gp_exact(v_0, phi_fold_v0)) < 1e-6

    # Panel A: plot u(eps) on normal branch (and full inverse curve eps(u)) at v* = v_0 for phi = 0, 0.7, 0.9, 1.0
    # Use small-phi m_c = 0 baseline for clean visualization of response curve around steady state
    rows_resp = []
    # For phi=1: exact quadratic theta_1 u^2 + u - theta_1 v_0 = eps -> fold at u = -1/(2 theta_1), eps = -1/(4 theta_1) - theta_1 v_0
    eps_fold_1 = -1.0 / (4.0 * theta_1) - theta_1 * v_0
    u_fold_1 = -1.0 / (2.0 * theta_1)

    def invert_g_upper(eps_val: float, vstar: float, phi: float, m_c: float) -> float:
        if phi == 0.0:
            return eps_val
        if phi >= 1.0 - 1e-12:
            disc = 1.0 + 4.0 * theta_1 * (eps_val + theta_1 * vstar + D_v * m_c)
            if disc < 0:
                return float("nan")
            return (-1.0 + math.sqrt(disc)) / (2.0 * theta_1)
        # Find local min of g(u) if non-monotone
        a = 1.0 - (1.0 - phi) * lam
        b = (1.0 - phi) * lam / vstar
        u_lo_grid = -5.0
        if min_gp_exact(vstar, phi) < 0:
            # Find the upper turning point where g'(u) = 0, which is between -sqrt(a/(3b)) and 0
            u_inf = -math.sqrt(a / (3.0 * b))
            l2, h2 = u_inf, 0.0
            for _ in range(80):
                m2 = 0.5 * (l2 + h2)
                if 1.0 + D_v * dc_du(m2, vstar, phi) < 0:
                    l2 = m2
                else:
                    h2 = m2
            u_turn = 0.5 * (l2 + h2)
            g_turn = u_turn + D_v * (dc(u_turn, vstar, phi) - m_c)
            if eps_val < g_turn:
                return float("nan")
            u_lo_grid = u_turn
        lo2, hi2 = u_lo_grid, 5.0
        for _ in range(90):
            m2 = 0.5 * (lo2 + hi2)
            gv = m2 + D_v * (dc(m2, vstar, phi) - m_c)
            if gv < eps_val:
                lo2 = m2
            else:
                hi2 = m2
        return 0.5 * (lo2 + hi2)

    for k in range(-60, 61):
        eps_val = k * 0.01  # -0.60 to +0.60
        u0 = eps_val * 100.0
        u70 = invert_g_upper(eps_val, v_0, 0.70, 0.0) * 100.0
        u90 = invert_g_upper(eps_val, v_0, 0.90, 0.0) * 100.0
        u100 = invert_g_upper(eps_val, v_0, 1.00, 0.0) * 100.0
        rows_resp.append((eps_val * 100.0, u0, u70, u90, u100))
    write_dat("fig_risk_response.dat", ["eps", "u0", "u70", "u90", "u100"], rows_resp)

    # Panel B: Self-confirming fixed point (v*, m_c) via exact u-space change-of-variables
    # quadrature on the strictly increasing regime B(phi; v*) <= 1 (avoiding inversion near steep folds).
    U_grid = np.linspace(-6.0, 6.0, 6001)
    dU = float(U_grid[1] - U_grid[0])

    def bisect_root(fn, lo: float, hi: float, iters: int = 50) -> float:
        s_lo = math.copysign(1.0, fn(lo))
        assert s_lo * fn(hi) <= 0.0, (lo, hi, fn(lo), fn(hi))
        for _ in range(iters):
            mid = 0.5 * (lo + hi)
            if s_lo * fn(mid) > 0.0:
                lo = mid
            else:
                hi = mid
        return 0.5 * (lo + hi)

    def sigma_limit_for(phi: float, lam_v: float = lam, dv_v: float = D_v) -> float:
        if phi <= 0.0:
            return float("inf")
        a_v = 1.0 - (1.0 - phi) * lam_v
        return 8.0 * tau_bar * math.sqrt(1.0 - phi) * (a_v ** 1.5) / (
            3.0 * math.sqrt(3.0 * lam_v) * phi * dv_v
        )

    def moments_u_space(phi: float, sig: float, lam_v: float = lam, dv_v: float = D_v):
        if phi <= 0.0:
            return v_0 - sig * sig, 0.0, 0.0, 0.0
        v_s = sig * sig
        x_u = lam_v * ((U_grid / sig) ** 2 - 1.0)
        den = 1.0 + (1.0 - phi) * x_u
        gp = 1.0 + 2.0 * dv_v * phi * lam_v / tau_bar * U_grid / (den ** 2)
        dc_u = (v_s / tau_bar) * phi * x_u / den
        g0 = U_grid + dv_v * dc_u
        fac = gp * dU / (math.sqrt(2.0 * math.pi) * sig_0)
        mc_v = 0.0
        for _ in range(25):
            gv = g0 - dv_v * mc_v
            w = fac * np.exp(-0.5 * (gv / sig_0) ** 2)
            mean_u = float(w @ U_grid)
            if abs(mean_u) < 1e-13:
                break
            deriv = float(w @ (U_grid * gv)) * dv_v / v_0
            mc_v -= mean_u / deriv
        assert abs(mean_u) < 1e-12 and abs(float(w.sum()) - 1.0) < 1e-10, (phi, sig, mean_u, float(w.sum()))
        assert abs(float(w @ dc_u) - mc_v) < 1e-11
        var_u = float(w @ (U_grid ** 2))
        skew_u = float(w @ (U_grid ** 3)) / (sig ** 3)
        kurt_u = float(w @ (U_grid ** 4)) / (sig ** 4) - 3.0
        return var_u - v_s, mc_v, skew_u, kurt_u

    def check_shock_bisect(phi: float, sig: float, mc_v: float):
        z = np.linspace(-10.0, 10.0, 131073)
        eps_s = sig_0 * z
        w = np.exp(-0.5 * z * z) * (z[1] - z[0]) / math.sqrt(2.0 * math.pi)
        lo_u, hi_u = np.full_like(z, -6.0), np.full_like(z, 6.0)
        v_s = sig * sig
        for _ in range(56):
            mid_u = 0.5 * (lo_u + hi_u)
            xm = lam * ((mid_u / sig) ** 2 - 1.0)
            dcm = (v_s / tau_bar) * phi * xm / (1.0 + (1.0 - phi) * xm)
            below = mid_u + D_v * (dcm - mc_v) < eps_s
            lo_u = np.where(below, mid_u, lo_u)
            hi_u = np.where(below, hi_u, mid_u)
        xm = lam * ((mid_u / sig) ** 2 - 1.0)
        dcm = (v_s / tau_bar) * phi * xm / (1.0 + (1.0 - phi) * xm)
        assert max(abs(float(w @ mid_u)), abs(float(w @ (mid_u ** 2)) - v_s), abs(float(w @ dcm) - mc_v)) < 1e-10
        return float(w @ (mid_u ** 3)) / (sig ** 3), float(w @ (mid_u ** 4)) / (sig ** 4) - 3.0

    # Locate exact baseline upper-branch edge (min g' = 0) and moment-fold turning point
    def turning_sig(phi: float, lam_v: float = lam, dv_v: float = D_v) -> float:
        h_s = 1e-7
        sl = sigma_limit_for(phi, lam_v, dv_v)
        return bisect_root(
            lambda s: moments_u_space(phi, s + h_s, lam_v, dv_v)[0] - moments_u_space(phi, s - h_s, lam_v, dv_v)[0],
            0.16, sl - 2.0 * h_s, iters=45,
        )

    phi_edge = bisect_root(lambda p: moments_u_space(p, sigma_limit_for(p) - 1e-12)[0], 0.89, 0.896)
    phi_turn = bisect_root(lambda p: moments_u_space(p, turning_sig(p))[0], 0.895, 0.897)
    sig_edge = sigma_limit_for(phi_edge)
    sig_turn = turning_sig(phi_turn)
    _, mc_edge, sk_edge, ku_edge = moments_u_space(phi_edge, sig_edge - 1e-12)
    _, mc_turn, sk_turn, ku_turn = moments_u_space(phi_turn, sig_turn)

    log(f"Thm 5.4  Closed-loop risk model (sig_0={sig_0:.2%}, tau={tau_bar}, rho={rho}, rho_v={rho_v}, "
        f"lam={lam}, D_v={D_v:.4f}, theta_1={theta_1:.4f}):")
    log(f"         At fixed (v_0,0): phi_fold={phi_fold_v0:.4f}; at phi=1.0: eps_fold={eps_fold_1*100:.2f}% "
        f"({eps_fold_1/sig_0:.2f} sigma), u_fold={u_fold_1*100:.2f}%.")
    # Trace lower (Picard-stable) branch on [0, phi_turn] and upper (Picard-unstable) branch on [phi_edge, phi_turn]
    phi_lower = [k / 100.0 for k in range(0, 80, 2)] + [k / 100.0 for k in range(80, 90, 1)] + [
        0.892, 0.894, 0.8945, 0.895, 0.8955, 0.896, phi_turn
    ]
    rows_sc = []
    for phi in phi_lower:
        if phi == 0.0:
            rows_sc.append((0.0, sig_0 * 100.0, 0.0, 0.0))
            continue
        if abs(phi - phi_turn) < 1e-12:
            sig_sol, mc_sol, sk_sol, ku_sol = sig_turn, mc_turn, sk_turn, ku_turn
        else:
            hi_s = turning_sig(phi) if phi >= phi_edge else min(sigma_limit_for(phi) - 1e-10, 0.25)
            # Bracket where gap drops below 0
            while moments_u_space(phi, hi_s)[0] > 0.0:
                hi_s = 0.5 * (hi_s + sigma_limit_for(phi))
            sig_sol = bisect_root(lambda s: moments_u_space(phi, s)[0], sig_0, hi_s)
            _, mc_sol, sk_sol, ku_sol = moments_u_space(phi, sig_sol)
        rows_sc.append((phi, sig_sol * 100.0, sk_sol, ku_sol))
        if phi in (0.40, 0.60, 0.80, 0.85, 0.88, 0.89, 0.895, 0.896):
            log(f"         lower phi={phi:.4f}: vol*={sig_sol*100:8.4f}%, m_c={mc_sol:+.9f}, "
                f"min_gp={1.0 - sig_sol/sigma_limit_for(phi):.6f}, skew={sk_sol:+.4f}, ex_kurt={ku_sol:+.4f}.")
    write_dat("fig_risk_sc.dat", ["phi", "vol_pct", "skew", "kurt"], rows_sc)

    phi_upper = [phi_turn, 0.896, 0.8958, 0.8955, 0.895, 0.8947, phi_edge]
    rows_sc_up = []
    for phi in phi_upper:
        if abs(phi - phi_turn) < 1e-12:
            sig_sol, mc_sol, sk_sol, ku_sol = sig_turn, mc_turn, sk_turn, ku_turn
        elif abs(phi - phi_edge) < 1e-12:
            sig_sol, mc_sol, sk_sol, ku_sol = sig_edge, mc_edge, sk_edge, ku_edge
        else:
            lo_s = turning_sig(phi)
            hi_s = sigma_limit_for(phi) - 1e-11
            sig_sol = bisect_root(lambda s: moments_u_space(phi, s)[0], lo_s, hi_s)
            _, mc_sol, sk_sol, ku_sol = moments_u_space(phi, sig_sol)
        rows_sc_up.append((phi, sig_sol * 100.0, sk_sol, ku_sol))
        if phi in (0.895, 0.896):
            log(f"         upper phi={phi:.4f}: vol*={sig_sol*100:8.4f}%, m_c={mc_sol:+.9f}, "
                f"min_gp={1.0 - sig_sol/sigma_limit_for(phi):.6f}, skew={sk_sol:+.4f}, ex_kurt={ku_sol:+.4f}.")
    write_dat("fig_risk_sc_upper.dat", ["phi", "vol_pct", "skew", "kurt"], rows_sc_up)
    log(f"         Upper edge (min g'=0): phi={phi_edge:.6f}, vol*={sig_edge*100:.4f}%, m_c={mc_edge:+.9f}, skew={sk_edge:+.4f}, ex_kurt={ku_edge:+.4f}.")
    log(f"         Moment fold (turn):    phi={phi_turn:.6f}, vol*={sig_turn*100:.4f}%, min_gp={1.0-sig_turn/sigma_limit_for(phi_turn):.6f}, "
        f"m_c={mc_turn:+.9f}, skew={sk_turn:+.4f}, ex_kurt={ku_turn:+.4f}.")

    # Independent shock-space bisection cross-check + Picard slopes at phi = 0.895
    for label_b, row_b in [("lower", [r for r in rows_sc if abs(r[0] - 0.895) < 1e-12][0]),
                           ("upper", [r for r in rows_sc_up if abs(r[0] - 0.895) < 1e-12][0])]:
        sb = row_b[1] / 100.0
        _, mcb, sk_u, ku_u = moments_u_space(0.895, sb)
        sk_e, ku_e = check_shock_bisect(0.895, sb, mcb)
        assert abs(sk_u - sk_e) < 1e-6 and abs(ku_u - ku_e) < 1e-5
        hs = 1e-5
        slope_picard = 1.0 + (moments_u_space(0.895, sb + hs)[0] - moments_u_space(0.895, sb - hs)[0]) / (4.0 * hs * sb)
        log(f"         phi=0.895 {label_b}: shock-space verified; Picard dE[u^2]/dv* = {slope_picard:.4f}.")

    # Robustness of two-branch window at higher feedback (annual)
    for lam_r, rv_r, p1, p2 in [(0.12, 0.85, 0.790, 0.820), (0.08, 0.90, 0.785, 0.820)]:
        dv_r = rho / (1.0 - rho * rv_r)
        pe = bisect_root(lambda p: moments_u_space(p, sigma_limit_for(p, lam_r, dv_r) - 1e-10, lam_r, dv_r)[0], p1, p2)
        pt = bisect_root(lambda p: moments_u_space(p, turning_sig(p, lam_r, dv_r), lam_r, dv_r)[0], pe, p2)
        log(f"         Robustness (lam={lam_r:.2f}, rho_v={rv_r:.2f}): two-branch window [{pe:.5f}, {pt:.5f}] (width {(pt-pe)*100:.2f} pp).")

    # Two-sided time-unit, persistence, and rebalancing-frequency sensitivity (tab:risk_branches Panel B)
    def solve_risk_general(sig0_g: float, lam_g: float, rho_g: float, rhov_g: float):
        dv_g = rho_g / (1.0 - rho_g * rhov_g)
        u_g = np.linspace(-30.0 * sig0_g, 30.0 * sig0_g, 6001)
        du_g = float(u_g[1] - u_g[0])

        def slim_g(phi_v: float) -> float:
            a_v = 1.0 - (1.0 - phi_v) * lam_g
            return 8.0 * tau_bar * math.sqrt(1.0 - phi_v) * (a_v ** 1.5) / (
                3.0 * math.sqrt(3.0 * lam_g) * phi_v * dv_g
            )

        def mom_g(phi_v: float, sig_v: float):
            v_s = sig_v * sig_v
            x_u = lam_g * ((u_g / sig_v) ** 2 - 1.0)
            den = 1.0 + (1.0 - phi_v) * x_u
            gp = 1.0 + 2.0 * dv_g * phi_v * lam_g / tau_bar * u_g / (den ** 2)
            dc_u = (v_s / tau_bar) * phi_v * x_u / den
            g0 = u_g + dv_g * dc_u
            fac = gp * du_g / (math.sqrt(2.0 * math.pi) * sig0_g)
            mc_v = 0.0
            for _ in range(30):
                gv = g0 - dv_g * mc_v
                w = fac * np.exp(-0.5 * (gv / sig0_g) ** 2)
                mean_u = float(w @ u_g)
                if abs(mean_u) < 1e-13:
                    break
                mc_v -= mean_u / (float(w @ (u_g * gv)) * dv_g / (sig0_g * sig0_g))
            var_u = float(w @ (u_g ** 2))
            skew_u = float(w @ (u_g ** 3)) / (var_u ** 1.5)
            return var_u - v_s, skew_u

        def has_eq(phi_v: float) -> bool:
            sl = slim_g(phi_v)
            if sl <= sig0_g:
                return False
            grid_s = np.linspace(sig0_g, min(sl * (1.0 - 1e-9), sig0_g * 2.5), 140)
            return min(mom_g(phi_v, float(sv))[0] for sv in grid_s) <= 0.0

        lo_p, hi_p = 0.01, 0.99999
        for _ in range(36):
            mid_p = 0.5 * (lo_p + hi_p)
            if has_eq(mid_p):
                lo_p = mid_p
            else:
                hi_p = mid_p
        phi_t = 0.5 * (lo_p + hi_p)

        sk80 = None
        if phi_t > 0.80:
            sl80 = slim_g(0.80)
            grid80 = np.linspace(sig0_g, min(sl80 * (1.0 - 1e-9), sig0_g * 2.0), 160)
            for idx in range(len(grid80) - 1):
                g_a = mom_g(0.80, float(grid80[idx]))[0]
                g_b = mom_g(0.80, float(grid80[idx + 1]))[0]
                if g_a * g_b <= 0.0:
                    s_sol = bisect_root(lambda sv: mom_g(0.80, sv)[0], float(grid80[idx]), float(grid80[idx + 1]), iters=42)
                    sk80 = mom_g(0.80, s_sol)[1]
                    break
        return dv_g, sk80, phi_t

    log("         Time-unit, persistence, and frequency sensitivity (sigma_ann=15%, tau=0.5):")
    sens_cases = [
        ("Annual, 4.3-yr HL (baseline)", 0.15, 0.08, 0.96, 0.85),
        ("Annual, 1.0-yr HL", 0.15, 0.08, 0.96, 0.50),
        ("Annual, 0.5-yr HL", 0.15, 0.08, 0.96, 0.25),
        ("Annual, 6.6-yr HL", 0.15, 0.08, 0.96, 0.90),
        ("Annual, 4.3-yr HL, lam=0.12", 0.15, 0.12, 0.96, 0.85),
        ("Monthly, 4.3-mo HL (rhov=0.85)", 0.15 / math.sqrt(12.0), 0.08, 0.96 ** (1.0 / 12.0), 0.85),
        ("Monthly, 1.0-yr HL (rhov=0.944)", 0.15 / math.sqrt(12.0), 0.08, 0.96 ** (1.0 / 12.0), 0.5 ** (1.0 / 12.0)),
        ("Monthly, 13.5-mo HL (rhov=0.95)", 0.15 / math.sqrt(12.0), 0.08, 0.96 ** (1.0 / 12.0), 0.95),
        ("Daily (252), 3-mo HL, lam=0.06", 0.15 / math.sqrt(252.0), 0.06, 0.96 ** (1.0 / 252.0), 0.5 ** (1.0 / 63.0)),
        ("Daily (252), 6-mo HL, lam=0.06", 0.15 / math.sqrt(252.0), 0.06, 0.96 ** (1.0 / 252.0), 0.5 ** (1.0 / 126.0)),
    ]
    for lbl, s0_g, l_g, r_g, rv_g in sens_cases:
        dv_g, sk80_g, pt_g = solve_risk_general(s0_g, l_g, r_g, rv_g)
        sk_s = f"{sk80_g:+.3f}" if sk80_g is not None else "folded"
        log(f"           {lbl:<32s} rho_v={rv_g:.4f} D_v={dv_g:6.2f} skew(0.8)={sk_s:>7s} phi_turn={pt_g:.4f}")

    # Verify non-monotone B(phi) for lambda = 0.99 > (2+sqrt(3))/4
    def B_val(phi: float, lam_v: float, sv: float, dv_over_tau: float) -> float:
        return (3.0 * math.sqrt(3.0) / 8.0) * phi * math.sqrt(lam_v) * sv * dv_over_tau / (
            math.sqrt(1.0 - phi) * ((1.0 - (1.0 - phi) * lam_v) ** 1.5)
        )
    bs_99 = [B_val(p, 0.99, 0.15, 3.5) for p in (0.0, 0.02, 0.50, 0.90)]
    assert bs_99[0] < 1 < bs_99[1] and bs_99[2] < 1 < bs_99[3]
    log(f"         B(phi) non-monotone check (lam=0.99): {[round(x, 3) for x in bs_99]}.")

    # Exact closed-form check of linear-in-v_hat quadratic u = eps - theta (u^2 - v_0) for tiny theta (lam -> 0):
    nodes, weights = np.polynomial.hermite.hermgauss(120)
    eps_gh = math.sqrt(2.0 * v_0) * nodes
    w_gh = weights / math.sqrt(math.pi)
    th_tiny = 0.001
    u_lin = (-1.0 + np.sqrt(1.0 + 4.0 * th_tiny * (eps_gh + th_tiny * v_0))) / (2.0 * th_tiny)
    var_lin = float(w_gh @ (u_lin ** 2))
    skew_lin = float(w_gh @ (u_lin ** 3)) / (var_lin ** 1.5)
    log(f"         Quadratic (lam->0) Taylor coeff at theta=0.001: Skew/(theta sig0)={skew_lin/(th_tiny*sig_0):.4f} (exact -6).")
    # Check lower/upper branch jump at phi=0.95, v*=v_0
    a95 = 1.0 - 0.05 * lam
    b95 = 0.05 * lam / v_0
    u_inf95 = -math.sqrt(a95 / (3.0 * b95))
    l2, h2 = u_inf95, 0.0
    for _ in range(80):
        m2 = 0.5 * (l2 + h2)
        if 1.0 + D_v * dc_du(m2, v_0, 0.95) < 0:
            l2 = m2
        else:
            h2 = m2
    u_turn95 = 0.5 * (l2 + h2)
    eps_turn95 = u_turn95 + D_v * dc(u_turn95, v_0, 0.95)
    log(f"         At phi=0.95, v*=v_0: upper turning point u={u_turn95*100:.2f}%, eps={eps_turn95*100:.2f}% ({eps_turn95/sig_0:.2f} sigma).")


# ==============================================================================
# 9. Section 5.2 & 5.5: Two-tier echo & Symmetric Kyle-monoculture equilibrium
# ==============================================================================
def check_echo_and_kyle(rng: np.random.Generator) -> None:
    # Two-tier echo: G = phi * psi, alpha = G/N (manager-aware) vs G/M (model-aware)
    log("Prop 5.1 Two-tier echo (G=0.90):")
    G = 0.90
    for label, GN in [("Blind", G), ("N=100 mgr-aware", G * 0.99), ("N=10 mgr-aware", G * 0.9),
                      ("M=4 model-aware", G * 0.75), ("M=2 model-aware", G * 0.5), ("M=1 fully aware", 0.0)]:
        vr = math.sqrt(1.0 + (G ** 2) / (1.0 - GN ** 2))
        lr = 1.0 + G / (1.0 - GN)
        ac = G * (1.0 - GN ** 2 + G * GN) / (1.0 - GN ** 2 + G ** 2)
        log(f"         {label:18s}: vol_ratio={vr:.3f}, ac1={ac:.3f}, long_run={lr:.2f}.")

    # Symmetric Kyle-monoculture equilibrium verification
    for _ in range(100):
        N = int(rng.integers(1, 20))
        sig_s2 = float(rng.uniform(0.01, 0.25))
        sig_c2 = float(rng.uniform(0.0, 0.25))
        sig_e2 = float(rng.uniform(0.001, 0.25))
        sig_u2 = float(rng.uniform(0.1, 2.0))
        var_y = sig_s2 + sig_c2 + sig_e2
        a = sig_s2 / var_y
        rho_y = (sig_s2 + sig_c2) / var_y
        lam = a * math.sqrt(N * var_y) / (math.sqrt(sig_u2) * (2.0 + (N - 1) * rho_y))
        beta = math.sqrt(sig_u2 / (N * var_y))
        # Check FOC: a - 2 lam beta - lam (N-1) beta rho_y == 0
        assert abs(a - lam * beta * (2.0 + (N - 1) * rho_y)) < 1e-12
        # Check market maker: Cov(s, Q) / Var(Q) == lam
        cov_sQ = N * beta * sig_s2
        var_Q = N * (beta ** 2) * var_y * (1.0 + (N - 1) * rho_y) + sig_u2
        assert abs(cov_sQ / var_Q - lam) < 1e-12
        # Check R^2 = lam * N * beta == N a / (2 + (N-1) rho_y)
        r2_1 = (cov_sQ ** 2) / (var_Q * sig_s2)
        r2_2 = N * a / (2.0 + (N - 1) * rho_y)
        assert abs(r2_1 - r2_2) < 1e-12
        # Check total profit = lam * sig_u2
        prof = N * beta * sig_s2 - lam * (N * (beta ** 2) * var_y * (1.0 + (N - 1) * rho_y))
        assert abs(prof - lam * sig_u2) < 1e-12

    log("Prop 5.6 Symmetric Kyle-monoculture equilibrium: 100 random economies passed.")
    # Illustrative 2x2 table: sig_s = 1, sig_u = 1.
    # (2026-12-18, LOG entry 12) Columns compare the SAME pool of models used jointly or separately,
    # at equal individual accuracy. Each model's error has variance 0.25, of which a share
    # rho = 0.5 is common across models (as in prop:diversity); each manager adds noise 0.01.
    #   Shared model (monoculture): common = full model error 0.25 -> sc = 0.5, se = 0.1 (unchanged).
    #   Distinct models: common = 0.125, idiosyncratic = 0.125 + 0.01 = 0.135.
    # The former "diverse" column (sc = 0, se = 1, fully independent weak managers) is kept as a
    # sensitivity: it needs zero cross-model common error.
    rho_x = 0.5
    var_model, var_mgr = 0.25, 0.01
    sc_dist = math.sqrt(rho_x * var_model)
    se_dist = math.sqrt((1.0 - rho_x) * var_model + var_mgr)

    def kyle(N: int, sc2: float, se2: float) -> tuple[float, float, float]:
        vy = 1.0 + sc2 + se2
        a = 1.0 / vy
        ry = (1.0 + sc2) / vy
        r2 = N * a / (2.0 + (N - 1) * ry)
        lam = a * math.sqrt(N * vy) / (2.0 + (N - 1) * ry)
        return r2, a, lam

    for label, N, sc, se in [
        ("Concentrated distinct  (N=2,   sc^2=0.125, se^2=0.135)", 2, sc_dist, se_dist),
        ("Competitive distinct   (N=100, sc^2=0.125, se^2=0.135)", 100, sc_dist, se_dist),
        ("Limit comp. distinct   (N=inf, sc^2=0.125, se^2=0.135)", 100000, sc_dist, se_dist),
        ("Concentrated monocult. (N=2,   sc=0.5, se=0.1)", 2, 0.5, 0.1),
        ("Competitive monocult.  (N=100, sc=0.5, se=0.1)", 100, 0.5, 0.1),
        ("Limit comp. monocult.  (N=inf, sc=0.5, se=0.1)", 100000, 0.5, 0.1),
        ("Weak independent       (N=2,   sc=0,   se=1.0)", 2, 0.0, 1.0),
        ("Weak independent       (N=100, sc=0,   se=1.0)", 100, 0.0, 1.0),
    ]:
        r2, a, lam = kyle(N, sc ** 2, se ** 2)
        log(f"         {label}: R^2={r2*100:5.2f}%, indiv_R^2={a*100:5.2f}%, lambda={lam:.4f}.")
    assert abs(kyle(2, sc_dist ** 2, se_dist ** 2)[1] - kyle(2, 0.25, 0.01)[1]) < 1e-12  # equal accuracy
    # Weak managers (error variance 1) whose errors carry a cross-model common share rho_w
    for rho_w in (0.1, 0.2, 0.25, 0.5):
        r2, _, _ = kyle(100, rho_w, 1.0 - rho_w)
        log(f"         Weak managers, cross-model common share {rho_w:.2f}: R^2(N=100)={r2*100:5.2f}%, "
            f"limit={100.0 / (1.0 + rho_w):5.2f}%.")
    # Limit comparison: R^2 -> sig_s^2 / (sig_s^2 + common variance), independent of se
    r2_a = kyle(10 ** 7, 0.25, 0.0)[0]
    r2_b = kyle(10 ** 7, 0.25, 5.0)[0]
    assert abs(r2_a - r2_b) < 1e-5 and abs(r2_a - 0.8) < 1e-5
    log("         Limit N->inf: R^2 = 1/(1 + common variance), whatever se; distinct beats shared "
        "iff cross-model common variance < shared-model error variance.")


# ==============================================================================
# 10. Section 6.1 & 6.2: AI-Transition Proposition & q-theory DWL
# ==============================================================================
def check_ai_transition() -> None:
    # Two-stock economy: AI capital (A) and traditional (T)
    # Symmetric baseline: D_A = D_T = 1, g_A = g_T = g, v = 0.0325, rho = 5/13, tau_bar = 0.5, r = 0.02
    # At h_eff = 0, e = 0: m_A = 0.5, c_A = c_T = 0.02 + 2 * 0.0225 = 0.065. Choose g = 0.025 so Pi_A = Pi_T = 25!
    v = 0.0325
    rho = 0.0125 / 0.0325
    tau_bar = 0.5
    r = 0.02
    g = 0.025
    # Wait: in solve_endo_2stock, stock 2 is the high-growth/AI stock (index 2) so h2 = h_eff, h1 = -h_eff!
    log(f"Prop 6.1 AI-transition (r={r:.2%}, g={g:.2%}, tau={tau_bar}, base Pi=25, c=6.50%, v={v:.4f}):")
    rows_ai = []
    for k in range(0, 41):
        he = k * 0.01  # 0 to 0.40
        s0 = solve_endo_2stock(0.0, 0.0, r, v, rho, tau_bar, g, g, h1=-he, h2=he)
        s1 = solve_endo_2stock(0.01, 0.01, r, v, rho, tau_bar, g, g, h1=-he, h2=he)
        assert s0 is not None and s1 is not None
        mA0, PT0, PA0, cT0, cA0 = s0
        mA1, PT1, PA1, cT1, cA1 = s1
        # Verify exact closed form m_A* = 0.5 + Delta / (2 a_0(e) + Delta) * h_eff
        Delta_ai = v * (1.0 - rho) / tau_bar
        a0_0 = r + v * (1.0 + rho) / (2.0 * tau_bar) - g
        a0_1 = a0_0 - 0.01
        assert abs(mA0 - (0.5 + Delta_ai / (2.0 * a0_0 + Delta_ai) * he)) < 1e-12
        assert abs(mA1 - (0.5 + Delta_ai / (2.0 * a0_1 + Delta_ai) * he)) < 1e-12
        assert abs(cT0 - cA0 - (4.0 * a0_0 * Delta_ai / (2.0 * a0_0 + Delta_ai)) * he) < 1e-12
        # GOP weight in AI: (m_A - h_eff) / tau_bar (note with tau_bar=0.5, GOP is 2*(m - h_bar), so share of risky is m_A - h_eff)
        gop_A0 = (mA0 - he) / tau_bar
        # Worker weight (assuming s_W=0.5, theta_tr=0 => h_W = 2*he): h_W + (m_A - he) = m_A + he
        w_W0 = mA0 + he
        w_K0 = mA0 - he
        rows_ai.append((he, PA0, PA1, mA0 * 100.0, mA1 * 100.0, w_K0 * 100.0, w_W0 * 100.0, (cT0 - cA0) * 1e4))
        if k in [0, 15, 30, 40]:
            rhoA = PA0 / (1.0 + PA0)
            rhoT = PT0 / (1.0 + PT0)
            # CAPM alpha of AI relative to endogenous market m0
            Sig = np.array([[v, rho * v], [rho * v, v]])
            mvec = np.array([1.0 - mA0, mA0])
            hvec = np.array([-he, he])
            mu_ex = Sig @ (mvec - hvec) / tau_bar
            vM = float(mvec @ Sig @ mvec)
            beta_A = float((Sig @ mvec)[1]) / vM
            alpha_A = float(mu_ex[1] - beta_A * (mvec @ mu_ex))
            log(f"         h_eff={he:.2f}: [e=0] Pi_A={PA0:5.2f}, Pi_T={PT0:5.2f}, m_A={mA0*100:5.2f}%, "
                f"c_A={cA0*100:4.2f}%, c_T={cT0*100:4.2f}%, alpha_A={alpha_A*1e4:+5.1f} bp, "
                f"w_W={w_W0*100:5.1f}%, w_K={w_K0*100:5.1f}%, gop_A={gop_A0*100:5.1f}% | "
                f"[e=1pp] Pi_A={PA1:5.2f}, Pi_A/Pi_T={PA1/PT1:.3f}, m_A={mA1*100:5.2f}% | "
                f"vol_cut(H=5): AI={(1-rhoA**5)*100:4.1f}%, T={(1-rhoT**5)*100:4.1f}%.")
    write_dat("fig_ai_transition.dat", ["he", "PiA0", "PiA1", "mA0", "mA1", "wK0", "wW0", "spread_bp"], rows_ai)

    # Panel B of Fig 7: Survival boundary delta = kappa^2 / 2 (in bp/yr)
    rows_surv = []
    for k in range(0, 101):
        kap = k * 0.005  # 0 to 0.50
        delta_bp = 0.5 * (kap ** 2) * 1e4
        # Also delta = kappa^2/2 - 18 bp (when informed fund also hedges a 6% orthogonal/traded hedge under log benchmark)
        delta_hdg_bp = max(0.0, delta_bp - 18.0)
        rows_surv.append((kap, delta_bp, delta_hdg_bp))
    write_dat("fig_survival.dat", ["kappa", "delta_bp", "delta_hdg_bp"], rows_surv)

    # Section 6.2: q-theory real-investment deadweight loss
    # DWL = q^2 / (2 phi_q) * (e Pi / (1 - e Pi))^2
    q, phi_q, e = 1.0, 10.0, 0.01
    log(f"Prop 6.2 q-theory real-investment DWL (q={q}, phi_q={phi_q}, e={e:.2%}):")
    for Pi in [10.0, 25.0, 50.0, 80.0]:
        eps_q = (e * Pi) / (1.0 - e * Pi)
        dwl = (q ** 2) / (2.0 * phi_q) * (eps_q ** 2)
        log(f"         Pi={Pi:4.0f}: overval={eps_q*100:6.1f}%, DWL={dwl*100:6.2f}% of capital ({dwl*1e4:7.1f} bp).")

    # Also check Section 6.3 payout reversal with tau=1 (matching Appendix B.3/B.9)
    # kappa = 1/15 (1 pp on 15% vol): 22.22 bp; kappa = 0.10 (1.5 pp on 15% vol): 50 bp
    log(f"Sec 6.3  Break-even error for delta=4% at 15% vol: {0.15*math.sqrt(2*0.04)*100:.2f} pp (T_z={2/0.04:.0f} yr).")
    # Sharpe ceiling check at S_M = 0.30, tau_bar = 0.50 (baseline gamma=2):
    for S_tgt in [2.2, 5.0, 7.4]:
        u_req = 0.50 * math.sqrt(S_tgt ** 2 - 0.30 ** 2)
        log(f"Sec 3.2  Sharpe ceiling (S_M=0.30, tau=0.50): S*={S_tgt:.1f} needs ||u||_Sigma={u_req*100:.0f}%.")
    # And Nagao exact MC check for off-diagonal correlation r=0.4, n=10, N=130
    rng_n = np.random.default_rng(7)
    n_c, N_c, r_c = 10, 130, 0.4
    D_c = np.eye(n_c)
    D_c[0, 1] = D_c[1, 0] = r_c
    L_c = np.linalg.cholesky(D_c)
    df_c = n_c * (n_c + 1) / 2.0
    zs = np.empty(6000)
    for k in range(6000):
        Y = rng_n.normal(size=(N_c, n_c)) @ L_c.T
        S = (Y.T @ Y) / N_c
        zs[k] = (0.5 * N_c * np.sum((S - np.eye(n_c)) ** 2) - df_c) / math.sqrt(2.0 * df_c)
    log(f"Sec 3.3  Nagao off-diag MC (n=10, r=0.4, N=130): E[z]={zs.mean():.3f} (exact={(N_c+1)*r_c**2/math.sqrt(2*df_c):.3f}).")
    # Also check new zero-net-supply wage contract and short-sale constraint at tau = 0.5:
    # Wage contract: opposite orthogonal 6% vol shocks (v_eta * h_eta = +-0.06), tau = 0.5 -> gain = 0.06^2 / (2 * 0.5) = 36 bp each
    log(f"Sec 4.6  Wage contract (6% orthog vol, tau=0.5): gain={0.06**2/(2*0.5)*1e4:.1f} bp/yr each; TE=6.00% -> {math.sqrt(2)*6:.2f}%.")
    # Short-sale constraint: zeta in {0, 0.8, 0, -0.8}, spread vol 20%, tau = 0.5:
    # Pooled q = +-0.4 -> TE = 0.20*0.4 = 8%; disclosed q = {0, 0.5, 0, -0.5} -> TE = 0.20*sqrt(0.125) = 7.071%
    # MSE(q - zeta): 0.16 -> (0.3^2 + 0.3^2)/4 = 0.045; gain = (0.20^2 / (2*0.5)) * (0.16 - 0.045) = 46 bp
    log(f"App A    Short-sale constraint (tau=0.5): TE={0.20*0.4*100:.2f}% -> {0.20*math.sqrt(0.125)*100:.2f}%, "
        f"gain={(0.20**2/(2*0.5))*(0.16-0.045)*1e4:.1f} bp/yr (at tau=1: {(0.20**2/2)*(0.16-0.045)*1e4:.1f} bp/yr).")
    # Exact S* vs S_M in AI-transition at h_eff = 0.15, tau = 0.5:
    Sig_ai = np.array([[0.0325, 0.0125], [0.0125, 0.0325]])
    m_15 = np.array([0.45, 0.55])
    h_15 = np.array([-0.15, 0.15])
    mu_15 = Sig_ai @ (m_15 - h_15) / 0.5
    s_star_15 = math.sqrt(float(mu_15 @ np.linalg.solve(Sig_ai, mu_15)))
    s_mkt_15 = float(m_15 @ mu_15) / math.sqrt(float(m_15 @ Sig_ai @ m_15))
    log(f"Sec 6.1  AI-transition h_eff=0.15 (e=0, tau=0.5): S_M={s_mkt_15:.4f}, S*={s_star_15:.4f}, diff={(s_star_15-s_mkt_15):.4f}.")
    # Check physical CAPM alpha flip when r > g and e is large:
    a0_f = 0.06 + 0.0325 * (1.0 + 5.0 / 13.0) / 1.0 - 0.02 - 0.08
    Del_f = 0.0325 * (1.0 - 5.0 / 13.0) / 0.5
    mA_f = 0.5 + Del_f * 0.15 / (2.0 * a0_f + Del_f)
    m_f = np.array([1.0 - mA_f, mA_f])
    mu_f = Sig_ai @ (m_f - h_15) / 0.5 - 0.08 * np.ones(2)
    beta_f = (Sig_ai @ m_f) / float(m_f @ Sig_ai @ m_f)
    alpha_f = float(mu_f[1] - beta_f[1] * (m_f @ mu_f))
    assert abs(alpha_f * 1e4 - 18.77) < 0.05
    log(f"Prop 6.1 CAPM alpha reversal (r=6%, g=2%, e=8%, h_eff=0.15): alpha_A={alpha_f*1e4:+.2f} bp.")
    # Check n-stock equicorrelated Theorem 3.7(iv) (n=5, p=2, q=2, r=1) and exact s* limit:
    Del_n = 0.04 * 0.75 / 0.5  # 0.06
    D_n = np.array([1.0, 2.5, 0.8, 1.7, 3.0])
    a_star = np.array([0.04, 0.02, 0.0, 0.0, -0.03])
    delta_n = 1e-6
    av = a_star - delta_n
    lo_t, hi_t = 0.0, 40.0
    for _ in range(100):
        mt = 0.5 * (lo_t + hi_t)
        Tv = math.exp(mt)
        if float(np.sum((av + np.sqrt(av * av + 4.0 * Del_n * D_n / Tv)) / (2.0 * Del_n))) > 1.0:
            lo_t = mt
        else:
            hi_t = mt
    Tv = math.exp(0.5 * (lo_t + hi_t))
    lo_s, hi_s = 0.0, 5.0
    for _ in range(100):
        ms = 0.5 * (lo_s + hi_s)
        if 6.0 * ms - (math.sqrt(ms * ms + 4.0 * Del_n * D_n[2]) + math.sqrt(ms * ms + 4.0 * Del_n * D_n[3])) < 0.0:
            lo_s = ms
        else:
            hi_s = ms
    s_star = 0.5 * (lo_s + hi_s)
    assert abs(delta_n * math.sqrt(Tv) - s_star) < 1e-4
    log(f"Thm 3.7  n=5 equicorrelated knife-edge (p=2,q=2): delta*sqrt(P_tot)={delta_n*math.sqrt(Tv):.6f}, exact s*={s_star:.6f}.")


def main() -> None:
    rng = np.random.default_rng(20261218)
    check_unified_clearing(rng)
    check_learning_and_cov_detection(rng)
    check_foresight()
    check_endogenous_gordon()
    check_portfolio_regimes()
    check_kim_omberg()
    check_model_diversity()
    check_risk_loop()
    check_echo_and_kyle(rng)
    check_ai_transition()
    out_file = OUT_DIR / "monograph.txt"
    out_file.write_text("\n".join(LINES) + "\n", encoding="utf-8")
    print(f"\nWrote {out_file} and pgfplots .dat files.")


if __name__ == "__main__":
    main()
