#!/usr/bin/env python3
"""
Verification script for the four new analytical extensions integrated into the monograph:
  1. Gaussian epsilon-AIEMH lower bound on the cross-model error share rho (sec:diversity).
  2. Existential risk lambda_x in rem:eis (rate-duration divergence) and prop:payout (survival cutoff).
  3. Unknown-direction learning (DNX S_OPT) plugged into prop:clock and prop:payout (sec:selection).
  4. Reduced-form market-maker markup eta >= 1 in prop:kyle_mono (app_collusion).
  5. Mirror-image active-tilt covariance between AI and legacy consensus in eq:w_phi (Chen-Sialm-Xu).

Output: data/superintelligence/results/new_extensions.txt
NumPy only.
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_detection_unknown as dnx  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
OUT_DIR = ROOT / "data" / "superintelligence" / "results"
LINES: list[str] = []


def log(msg: str = "") -> None:
    LINES.append(msg)
    print(msg)


# ---------------------------------------------------------------------------
# 1. Gaussian epsilon-AIEMH lower bound on rho
# ---------------------------------------------------------------------------
def part1_aiemh_bound() -> None:
    log("1. Gaussian epsilon-AIEMH lower bound on cross-model share rho (sec:diversity)")
    log("-" * 88)
    # With k symmetric models of individual MSE sigma^2 = c_Sigma + psi_Sigma and rho = c_Sigma / sigma^2,
    # an equal-weight k-model ensemble has MSE sigma^2 [rho + (1 - rho)/k].
    # If no k-model ensemble beats the frontier by more than eps, i.e.
    #   sigma^2 [rho + (1 - rho)/k] >= sigma^2 - Delta_scale(k) - eps,
    # then rho >= 1 - [k / (k - 1)] * (Delta_scale(k) + eps) / sigma^2.
    rng = np.random.default_rng(20261221)
    # Monte Carlo check of ensemble MSE identity
    for rho in (0.50, 0.80):
        for k in (2, 3, 10):
            c = rng.normal(0.0, math.sqrt(rho), size=(300_000, 1))
            u = rng.normal(0.0, math.sqrt(1.0 - rho), size=(300_000, k))
            ens = c[:, 0] + np.mean(u, axis=1)
            th = rho + (1.0 - rho) / k
            assert abs(float(np.var(ens)) - th) < 0.005
    log("  Check: k-model ensemble MSE = sigma^2 [rho + (1 - rho)/k] verified by Monte Carlo (300k draws).")

    ks = [2, 3, 5, 10, math.inf]
    hdr = "  Delta/sigma^2  eps/sigma^2 | " + " ".join(f"{'k='+('inf' if math.isinf(k) else str(k)):>7s}" for k in ks)
    log(hdr)
    for d in (0.20, 0.10, 0.05, 0.02):
        for eps in (0.0, 0.02):
            vals = []
            for k in ks:
                mult = 1.0 if math.isinf(k) else k / (k - 1.0)
                lb = max(0.0, 1.0 - mult * (d + eps))
                vals.append(f"{lb:7.3f}")
            log(f"  {d:13.2f}  {eps:11.2f} | " + " ".join(vals))

    # Plug rho = 0.85 (k=3, Delta/sigma^2 = 0.10, eps = 0) into prop:diversity (baseline total MSE 0.009028)
    tot_mse = 0.009028
    rho_ex = 0.85
    red10 = (1.0 - rho_ex) * 0.9
    gain10 = 0.5 * 0.5 * (1.0 - rho_ex) * tot_mse * 0.9 * 10000.0
    log(f"  At rho = 0.85 (k=3 bound for 10% scale gain, eps=0): K=10 cuts consensus MSE by {100*red10:.1f}% "
        f"(client gain {gain10:.2f} bp/yr at tau=0.5).")
    log("")


# ---------------------------------------------------------------------------
# 2. Existential risk lambda_x in rem:eis and prop:payout
# ---------------------------------------------------------------------------
def part2_existential_risk() -> None:
    log("2. Existential risk lambda_x in rem:eis and prop:payout")
    log("-" * 88)
    # (a) rem:eis: r(e, lambda_x) = r0 + e/psi + lambda_x;
    #     effective net optimism e_tilde = (1 - 1/psi) e - lambda_x.
    #     Compare fixed-c_k partial-equilibrium ratio against the exact endogenous-weight
    #     Theorem 3.6 equilibrium at the sec3_pricing.tex baseline (v=0.0325, rho_S=5/13,
    #     tau_bar=0.5, r0=2%, D1=D2=1, Pi1^0=25, Pi2^0=50, m2^0=2/3).
    pi1, pi2 = 25.0, 50.0
    v_b, rho_s, tau_b, r0_b = 0.0325, 5.0 / 13.0, 0.5, 0.02
    delta_b = v_b * (1.0 - rho_s) / tau_b  # 0.04
    c1_m0 = r0_b + v_b / tau_b
    c2_m0 = r0_b + v_b * rho_s / tau_b
    g1_b = (c1_m0 - delta_b * (2.0 / 3.0)) - 1.0 / pi1
    g2_b = (c2_m0 + delta_b * (2.0 / 3.0)) - 1.0 / pi2

    def endo_ratio(e_tilde: float) -> float:
        # Exact two-stock endogenous-weight clearing (thm:endo_gordon) with D1 = D2 = 1:
        # m2 * (c2_m0 + Delta*m2 - g2 - e_tilde) = (1 - m2) * (c1_m0 - Delta*m2 - g1 - e_tilde)
        a1 = c1_m0 - g1_b - e_tilde
        a2 = c2_m0 - g2_b - e_tilde
        m2 = a1 / (a1 + a2 + delta_b)
        y1 = a1 - delta_b * m2
        y2 = a2 + delta_b * m2
        assert 0.0 < m2 < 1.0 and y1 > 0.0 and y2 > 0.0
        ratio = (1.0 / y2) / (1.0 / y1)
        assert abs(ratio - m2 / (1.0 - m2)) < 1e-12
        return ratio

    assert abs(endo_ratio(0.0) - 2.0) < 1e-12
    assert abs(endo_ratio((1.0 - 1.0 / 1.5) * 0.01) - 19.0 / 9.0) < 1e-12  # 2.1111...
    assert abs(endo_ratio(-0.01) - 23.0 / 13.0) < 1e-12                    # 1.7692...

    log("  A. rem:eis separation of aligned-TAI growth optimism (e=+1 pp) vs x-risk (lambda_x=+1 pp)")
    log(f"     Baseline multiples Pi_1^0={pi1:.0f}, Pi_2^0={pi2:.0f} (P_2^*/P_1^* = {pi2/pi1:.2f}).")
    log(f"     {'psi_EIS':>7s} | {'dr(e)':>7s} {'et(e)':>8s} {'endo(e)':>8s} {'fix(e)':>8s} | "
        f"{'dr(lam)':>7s} {'et(lam)':>8s} {'endo(l)':>8s} {'fix(l)':>8s}")
    for psi in (0.50, 0.74, 1.00, 1.50, 3.00):
        e_val = 0.01
        lam_val = 0.01
        dr_e = e_val / psi
        et_e = (1.0 - 1.0 / psi) * e_val
        r_e_fix = (pi2 / pi1) * (1.0 - et_e * pi1) / (1.0 - et_e * pi2)
        r_e_end = endo_ratio(et_e)
        dr_l = lam_val
        et_l = -lam_val
        r_l_fix = (pi2 / pi1) * (1.0 - et_l * pi1) / (1.0 - et_l * pi2)
        r_l_end = endo_ratio(et_l)
        log(f"     {psi:7.2f} | {100*dr_e:+6.2f}% {100*et_e:+7.2f}% {r_e_end:8.3f} {r_e_fix:8.3f} | "
            f"{100*dr_l:+6.2f}% {100*et_l:+7.2f}% {r_l_end:8.3f} {r_l_fix:8.3f}")
    log("     Note: for psi_EIS > 1, e > 0 and lambda_x > 0 BOTH raise r, yet move P_2^*/P_1^* in OPPOSITE directions.")
    log("     At psi_EIS = 1.5, endogenous-weight P_2^*/P_1^* moves 2.00 -> 2.11 (growth) vs 1.77 (x-risk),")
    log("     damped relative to fixed-c_k (2.20 vs 1.67).")
    log("")

    # (b) prop:payout with subjective extinction hazard lambda_x for living humans vs perpetual AI pool (c_A = 0):
    #     Under Epstein-Zin (app:participation), c_i^cw = psi_EIS*(delta_pref + lambda_x) + (1 - psi_EIS)*(r + U_i^*).
    #     - Under rem:eis Ramsey adjustment (dr/dlambda_x = 1), dc_i^cw/dlambda_x = psi_EIS + (1 - psi_EIS) = 1,
    #       so psi_EIS cancels identically and the payout gap rises by lambda_x regardless of EIS.
    #     - Holding r fixed (partial equilibrium / idiosyncratic human belief), dc_i^cw/dlambda_x = psi_EIS * lambda_x.
    log("  B. prop:payout survival cutoff under subjective extinction hazard lambda_x:")
    log("     Ramsey endogenous r (dr = dlam_x): eff_gap = delta + lam_x (EIS cancels identically)")
    log("     Fixed-r partial equilibrium:       eff_gap = delta + psi_EIS * lam_x")
    kappa_mkt = 1.0 / 15.0  # 1 pp market error at 15% vol -> 22.22 bp/yr
    gross_bp = 0.5 * kappa_mkt ** 2 * 10000.0
    sigma_mkt = 0.15
    assert abs(gross_bp - 22.2222222) < 1e-5
    log(f"     Market benchmark: kappa = 1/15 (1 pp error, 15% vol) => kappa^2/2 = {gross_bp:.2f} bp/yr.")
    log(f"     {'regime':>10s} {'delta':>6s} {'psi':>5s} {'lam_x':>6s} {'eff_gap':>8s} {'net_drift':>10s} "
        f"{'T_half_odds':>12s} {'crit_err_pp':>12s} {'crit_Tz_yr':>11s}")
    for regime, delta, psi, lam in [
        ("base",     0.00, 1.00, 0.000),
        ("Ramsey",   0.00, 0.74, 0.010),
        ("fixed-r",  0.00, 0.74, 0.010),
        ("base",     0.04, 1.00, 0.000),
        ("Ramsey",   0.04, 1.00, 0.005),
        ("Ramsey",   0.04, 0.74, 0.010),
        ("fixed-r",  0.04, 0.74, 0.010),
        ("Ramsey",   0.04, 1.00, 0.020),
    ]:
        dc = lam if regime == "Ramsey" else psi * lam
        gap = delta + dc
        net = 0.5 * kappa_mkt ** 2 - gap
        t_med = math.log(2.0) / abs(net) if abs(net) > 1e-12 else math.inf
        crit_kappa = math.sqrt(2.0 * gap)
        crit_err_pp = 100.0 * crit_kappa * sigma_mkt
        crit_tz = 2.0 / gap if gap > 0 else math.inf
        t_str = f"{t_med:8.1f} yr" if not math.isinf(t_med) else "      inf"
        tz_str = f"{crit_tz:8.1f} yr" if not math.isinf(crit_tz) else "      inf"
        log(f"     {regime:>10s} {100*delta:5.1f}% {psi:5.2f} {100*lam:5.1f}% {10000*gap:7.1f}bp {10000*net:+9.1f}bp "
            f"{t_str:>12s} {crit_err_pp:10.2f}pp {tz_str:>11s}")
    log(f"     Under Ramsey adjustment, lam_x=1% (100 bp/yr) alone exceeds 1 pp market edge ({gross_bp:.1f} bp/yr) "
        f"by {100.0/gross_bp:.2f}x for every psi_EIS (cutoff 4.74 pp with 4% withdrawal; 4.62 pp at fixed r, psi=0.74).")
    log("")


# ---------------------------------------------------------------------------
# 3. Unknown-direction learning (DNX S_OPT) plugged into prop:clock & prop:payout
# ---------------------------------------------------------------------------
def part3_dnx_selection() -> None:
    log("3. Unknown-direction learning (DNX S_OPT) in prop:clock and prop:payout (T = 50 yr)")
    log("-" * 88)
    # Reuse exact Gauss-Hermite S_OPT/kappa from check_detection_unknown.py
    c = 0.01 / 0.30  # 1 pp error, 30% residual vol
    T_learn = 50.0
    delta_pay = 0.04  # 4% retirement payout gap
    log(f"  Per-stock error 1 pp, residual vol 30% (c = 1/30), learning sample T = {T_learn:.0f} yr, payout delta = 4%.")
    log(f"  {'k':>5s} {'n':>5s} {'kappa':>6s} {'S_OPT/k':>8s} {'oracle_bp':>10s} {'feas_bp':>9s} {'slowdown':>9s} "
        f"{'T2_orac':>8s} {'T2_feas':>8s} {'net4%_orac':>11s} {'net4%_feas':>11s} {'leader(4%)':>12s}")
    for k, n in [(100, 100), (500, 500), (3000, 3000), (10, 500), (1, 500)]:
        rho_sp = k / n
        kap = math.sqrt(k) * c
        ratio = dnx.sopt_ratio(math.sqrt(T_learn) * c, rho_sp)
        s_opt = ratio * kap
        drift_orac = 0.5 * kap * kap
        drift_feas = 0.5 * s_opt * s_opt
        slowdown = drift_orac / drift_feas
        t2_orac = math.log(2.0) / drift_orac
        t2_feas = math.log(2.0) / drift_feas
        net_orac = drift_orac - delta_pay
        net_feas = drift_feas - delta_pay
        leader = "Informed" if net_feas > 0 else "Biased"
        orac_lead = "I" if net_orac > 0 else "B"
        flip = f"{orac_lead}->{leader}"
        log(f"  {k:5d} {n:5d} {kap:6.3f} {ratio:8.4f} {10000*drift_orac:10.1f} {10000*drift_feas:9.2f} "
            f"{slowdown:8.1f}x {t2_orac:7.2f}y {t2_feas:7.1f}y {10000*net_orac:+10.1f}bp "
            f"{10000*net_feas:+10.1f}bp {flip:>12s}")

    # Monte Carlo verification of realized log-growth advantage for dense n=500, T=50:
    rng = np.random.default_rng(20261222)
    n, theta = 500, math.sqrt(T_learn) * c
    n_rep = 8_000
    signs = rng.choice([-1.0, 1.0], size=(n_rep, n))
    z = theta * signs + rng.standard_normal(size=(n_rep, n))
    g = np.tanh(theta * z)  # Bayes-optimal posterior sign vector
    # Optimal log-utility tilt relative to biased market: delta_w_i = (c / sigma_i) * g_i,
    # Wait: in standardized units (sigma_i = 1, alpha_i = c * signs_i),
    # excess log-growth drift per unit time is (w' alpha) - 0.5 ||w||^2 = c * sum(g * signs) - 0.5 * c^2 * sum(g^2)
    # Wait: with w_i = c * g_i, E[w' alpha - 0.5 ||w||^2] = c^2 E[sum(g * signs) - 0.5 sum(g^2)]
    # By tower property E[signs | z] = g, so E[sum(g * signs)] = E[sum(g^2)], hence drift = 0.5 * c^2 * E[sum(g^2)] = 0.5 * S_OPT^2!
    mc_drift = float(np.mean(c * c * (np.sum(g * signs, axis=1) - 0.5 * np.sum(g * g, axis=1))))
    th_ratio = dnx.sopt_ratio(theta, 1.0)
    th_drift = 0.5 * (th_ratio * math.sqrt(n) * c) ** 2
    assert abs(mc_drift / th_drift - 1.0) < 0.02, (mc_drift, th_drift)
    # Also compute median odds halving time for n=500 dense under delta=4%
    t_half_500 = math.log(2.0) / abs(th_drift - delta_pay)
    log(f"  Monte Carlo check (n=500 dense, T=50, 8,000 draws): simulated log-growth drift "
        f"{10000*mc_drift:.2f} bp/yr vs exact 0.5*S_OPT^2 = {10000*th_drift:.2f} bp/yr.")
    log(f"  For n=500 dense against 4% payout: net drift flips {10000*(0.5*(math.sqrt(n)*c)**2 - delta_pay):+.1f} -> "
        f"{10000*(th_drift - delta_pay):+.1f} bp/yr (median odds halve in {t_half_500:.1f} yr).")
    log("")


# ---------------------------------------------------------------------------
# 4. Reduced-form market-maker markup eta >= 1 in prop:kyle_mono (app_collusion)
# ---------------------------------------------------------------------------
def kyle_markup_closed(N: int, sc: float, se: float, eta: float, ss: float = 1.0, su: float = 1.0) -> dict:
    sy2 = ss * ss + sc * sc + se * se
    sy = math.sqrt(sy2)
    a = (ss * ss) / sy2
    rho_y = (ss * ss + sc * sc) / sy2
    K_N = 2.0 + (N - 1.0) * rho_y
    F_N = 1.0 + (eta - 1.0) * K_N
    beta_K = su / (sy * math.sqrt(N))
    lam_K = (a * sy * math.sqrt(N)) / (K_N * su)
    R2_K = (N * a) / K_N

    beta = beta_K / math.sqrt(F_N)
    lam = lam_K * math.sqrt(F_N)
    R2 = R2_K / eta
    pi_inf = (lam_K * su * su) / math.sqrt(F_N)
    pi_mm = ((eta - 1.0) * K_N / F_N) * lam * su * su
    return dict(beta=beta, lam=lam, R2=R2, pi_inf=pi_inf, pi_mm=pi_mm,
                beta_K=beta_K, lam_K=lam_K, R2_K=R2_K, F_N=F_N, K_N=K_N)


def part4_kyle_markup() -> None:
    log("4. Reduced-form market-maker markup lambda = eta * Cov(s,Q)/Var(Q) in prop:kyle_mono")
    log("-" * 88)
    # Monte Carlo + FOC verification
    rng = np.random.default_rng(20261223)
    for N, sc, se, eta in [(2, 0.5, 0.1, 1.5), (10, 0.5, 0.1, 1.5), (5, math.sqrt(0.125), math.sqrt(0.135), 2.0)]:
        d = kyle_markup_closed(N, sc, se, eta)
        # Zero-sum check: pi_inf + pi_mm == lam * su^2
        assert abs(d["pi_inf"] + d["pi_mm"] - d["lam"]) < 1e-14
        # Monte Carlo check (400k draws)
        n_mc = 400_000
        s = rng.standard_normal(n_mc)
        c = rng.normal(0.0, sc, size=n_mc)
        eps = rng.normal(0.0, se, size=(n_mc, N))
        y = s[:, None] + c[:, None] + eps
        u = rng.standard_normal(n_mc)
        Q_inf = d["beta"] * np.sum(y, axis=1)
        Q = Q_inf + u
        P = d["lam"] * Q
        # Check lambda = eta * Cov(s, Q)/Var(Q)
        lam_mc = eta * np.cov(s, Q)[0, 1] / np.var(Q)
        R2_mc = np.corrcoef(s, P)[0, 1] ** 2
        pi_inf_mc = float(np.mean((s - P) * Q_inf))
        pi_mm_mc = float(np.mean((P - s) * Q))
        assert abs(lam_mc / d["lam"] - 1.0) < 0.015
        assert abs(R2_mc / d["R2"] - 1.0) < 0.015
        assert abs(pi_inf_mc - d["pi_inf"]) < 0.008
        assert abs(pi_mm_mc - d["pi_mm"]) < 0.008
        # Check individual best response: marginal profit wrt beta_1 around beta is 0
        # E[(s - lam*(b1*y1 + b*sum_{j>1} y_j + u)) * b1*y1]
        for db in (-0.05, 0.05):
            b1 = d["beta"] + db
            Q_dev = b1 * y[:, 0] + d["beta"] * np.sum(y[:, 1:], axis=1) + u
            pi1_dev = float(np.mean((s - d["lam"] * Q_dev) * (b1 * y[:, 0])))
            assert pi1_dev <= d["pi_inf"] / N + 0.003
    log("  Checks: zero-sum identity, lambda = eta*Cov(s,Q)/Var(Q), Corr(s,P)^2 = R_K^2/eta,")
    log("  profits and individual best-response optimality verified by Monte Carlo (400k draws).")

    # Table for Shared monoculture (sc=0.5, se=0.1) and Distinct models (sc^2=0.125, se^2=0.135)
    for label, sc, se in [
        ("Shared monoculture (sc=0.5, se=0.1)", 0.5, 0.1),
        ("Distinct models (sc^2=0.125, se^2=0.135)", math.sqrt(0.125), math.sqrt(0.135)),
    ]:
        log(f"  {label}:")
        log(f"    {'eta':>4s} {'N':>5s} {'lambda':>8s} {'R2':>7s} {'Pi_inf':>8s} {'Pi_MM':>8s}")
        for eta in (1.0, 1.25, 1.50, 2.00):
            for N in (2, 10, 100):
                d = kyle_markup_closed(N, sc, se, eta)
                log(f"    {eta:4.2f} {N:5d} {d['lam']:8.4f} {100*d['R2']:6.2f}% {d['pi_inf']:8.4f} {d['pi_mm']:8.4f}")
            # Exact N -> inf limit
            lam_inf = (1.0 / math.sqrt(1.0 + sc * sc)) * math.sqrt(eta - 1.0)
            r2_inf = 1.0 / (eta * (1.0 + sc * sc))
            log(f"    {eta:4.2f} {'inf':>5s} {lam_inf:8.4f} {100*r2_inf:6.2f}% {0.0:8.4f} {lam_inf:8.4f}")
    log("")


# ---------------------------------------------------------------------------
# 5. Mirror-image active-tilt covariance in eq:w_phi (Chen-Sialm-Xu Table 8B)
# ---------------------------------------------------------------------------
def part5_active_tilt_sign() -> None:
    log("5. Active-tilt covariance between AI and legacy consensus in eq:w_phi (Chen-Sialm-Xu)")
    log("-" * 88)
    # Under common tau and h=0, w_AI - m = tau Sigma^-1 (1 - phi)(e_SI - e_H),
    # w_H - m = -tau Sigma^-1 phi (e_SI - e_H).
    # Their Sigma-inner product is -tau^2 phi (1 - phi) ||e_SI - e_H||^2_{Sigma^-1} < 0.
    # For a single non-AI peer with e_j = e_H + u_j (E[u_j] = 0), E[(w_AI - m)' Sigma (w_j - m)] < 0 as well.
    rng = np.random.default_rng(20261224)
    n = 50
    A = rng.normal(0.0, 0.2, size=(n, n))
    Sig = A @ A.T + 0.04 * np.eye(n)
    Si = np.linalg.inv(Sig)
    tau, phi = 0.5, 0.10
    e_SI = rng.normal(0.0, 0.005, size=n)
    e_H = rng.normal(0.0, 0.015, size=n)
    w_AI_act = tau * (1.0 - phi) * (Si @ (e_SI - e_H))
    w_H_act = -tau * phi * (Si @ (e_SI - e_H))
    ip_exact = -tau * tau * phi * (1.0 - phi) * float((e_SI - e_H) @ Si @ (e_SI - e_H))
    ip_num = float(w_AI_act @ Sig @ w_H_act)
    assert abs(ip_exact - ip_num) < 1e-15 and ip_num < 0.0
    # Also check unweighted cross-sectional correlation for isotropic Sigma = sigma^2 I
    corr_iso = float(np.corrcoef(e_SI - e_H, -(e_SI - e_H))[0, 1])
    assert abs(corr_iso + 1.0) < 1e-14
    log(f"  Verified: (w_AI - m)' Sigma (w_H - m) = -tau^2 phi (1 - phi) ||e_SI - e_H||_*^2 = {ip_num:.6e} < 0.")
    log("  Consistent with Chen-Sialm-Xu Table 8B (Peer x AI = -0.124**): AI active tilts lean against")
    log("  legacy consensus tilts whenever e_SI != e_H.")


def main() -> None:
    log("New analytical extensions for On the Superintelligent Portfolio")
    log("=" * 88)
    part1_aiemh_bound()
    part2_existential_risk()
    part3_dnx_selection()
    part4_kyle_markup()
    part5_active_tilt_sign()

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    out = OUT_DIR / "new_extensions.txt"
    out.write_text("\n".join(LINES) + "\n")
    print(f"\nWritten: {out}")


if __name__ == "__main__":
    main()
