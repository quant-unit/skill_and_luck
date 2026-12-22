#!/usr/bin/env python3
"""
Calibration sensitivity for Proposition 4.6 (prop:diversity, model pooling and
the misprovision of diversity) in tex/superintelligence/sec4_portfolio.tex.

Updated 2026-12-22 to use the corrected social-welfare objective (since E[U_bar]
is invariant to K under universal pooling) and the general-equilibrium exclusive-
pooler factor sqrt(1 - omega_i^2):
  K_priv(s_i) = max(1, sqrt(s_i * tau_i * (1 - omega_i^2) * psi_Sigma / (2 c_M)))
  K_lic       = max(1, sqrt(tau_bar * psi_Sigma / (2 c_M)))
  K_soc       = max(1, sqrt(alpha_real * psi_Sigma / (2 c_M)))

Design: hold individual error variance per stock fixed at 1.25 pp^2 (sd 1.12 pp)
and vary the cross-model common share rho_c = c_Sigma / (c_Sigma + psi_Sigma),
with baseline rho_c = 50% (sd_c = sd_u = 0.791 pp).

Output: data/superintelligence/results/diversity_calibration.txt
Requires only NumPy. Fixed seed.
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


# Baseline two-stock covariance used throughout sec4 (same as check_monograph.py)
SIG = np.array([[0.15, 0.10], [0.15, -0.10]])
SIGMA = SIG @ SIG.T
SIGMA_INV = np.linalg.inv(SIGMA)
TR_SIGMA_INV = float(np.trace(SIGMA_INV))

TAU_BAR = 0.5
ALPHA_REAL = 1.5
C_M = 0.5e-4          # 0.5 bp of aggregate wealth per independent model per year
S_PRIV = 0.10          # wealth share of the exclusive pooler
VAR_INDIV_PP2 = 1.25   # individual error variance per stock in pp^2 (0.5^2 + 1.0^2)


def sigma_norms(sd_c_pp: float, sd_u_pp: float) -> tuple[float, float]:
    """Return (c_Sigma, psi_Sigma) for isotropic per-stock errors in pp."""
    c_sig = TR_SIGMA_INV * (sd_c_pp / 100.0) ** 2
    psi_sig = TR_SIGMA_INV * (sd_u_pp / 100.0) ** 2
    return c_sig, psi_sig


def k_cont(weight: float, psi_sig: float, c_m: float = C_M) -> float:
    return max(1.0, math.sqrt(weight * psi_sig / (2.0 * c_m)))


def k_int(weight: float, psi_sig: float, c_m: float = C_M) -> int:
    vals = [(0.5 * weight * psi_sig / k + c_m * k, k) for k in range(1, 200)]
    return min(vals)[1]


def social_cost(k: float, psi_sig: float, c_m: float = C_M) -> float:
    """Expected K-dependent real-economy social cost (since E[U_bar] is invariant to K)."""
    return 0.5 * ALPHA_REAL * psi_sig / k + c_m * k


def stats(sd_c_pp: float, sd_u_pp: float) -> dict[str, float]:
    c_sig, psi_sig = sigma_norms(sd_c_pp, sd_u_pp)
    out: dict[str, float] = {"c_sig": c_sig, "psi_sig": psi_sig,
                             "rho": c_sig / (c_sig + psi_sig)}
    for k in (2, 5, 10):
        out[f"red_{k}"] = psi_sig * (1.0 - 1.0 / k) / (c_sig + psi_sig) * 100.0
        out[f"gain_{k}"] = 0.5 * TAU_BAR * (1.0 - 1.0 / k) * psi_sig * 1e4
    out["gain_10_tau1"] = 0.5 * 1.0 * (1.0 - 1.0 / 10) * psi_sig * 1e4
    omega_priv = S_PRIV  # equal risk tolerances tau_i = tau_bar
    out["kpriv_c"] = k_cont(S_PRIV * TAU_BAR * (1.0 - omega_priv ** 2), psi_sig)
    out["klic_c"] = k_cont(TAU_BAR, psi_sig)
    out["ksoc_c"] = k_cont(ALPHA_REAL, psi_sig)
    out["kpriv"] = k_int(S_PRIV * TAU_BAR * (1.0 - omega_priv ** 2), psi_sig)
    out["klic"] = k_int(TAU_BAR, psi_sig)
    out["ksoc"] = k_int(ALPHA_REAL, psi_sig)
    # Real-allocation welfare cost of stopping at K_lic instead of K_soc (bp/yr),
    # evaluated at continuous optima (and integer optima in gap_int_bp).
    out["gap_lic_bp"] = (social_cost(out["klic_c"], psi_sig)
                         - social_cost(out["ksoc_c"], psi_sig)) * 1e4
    out["gap_int_bp"] = (social_cost(out["klic"], psi_sig)
                         - social_cost(out["ksoc"], psi_sig)) * 1e4
    # K-dependent social cost at K_soc itself, for scale
    out["cost_soc_bp"] = social_cost(out["ksoc_c"], psi_sig) * 1e4
    # K-independent real-economy cost of the shared core, alpha_real * c_Sigma / 2 (bp/yr)
    out["core_bp"] = 0.5 * ALPHA_REAL * c_sig * 1e4
    # Share of the remaining consensus error that is the irreducible common core at K_soc
    out["core_share_soc"] = c_sig / (c_sig + psi_sig / out["ksoc"]) * 100.0
    # Pure-exchange (alpha_real = 0) licensing waste: (K_lic - 1) * c_M (bp/yr)
    out["pe_waste_bp"] = (out["klic"] - 1) * C_M * 1e4
    return out


# ------------------------------------------------------------------------------
# 1. Reproduce the numbers currently printed in sec4_portfolio.tex (rho_c = 50%)
# ------------------------------------------------------------------------------
def check_current_text() -> None:
    sd_base = math.sqrt(0.50 * VAR_INDIV_PP2)
    s = stats(sd_base, sd_base)
    log("1. Baseline monograph calibration (sd_c = sd_u = 0.791 pp, rho_c = 50%)")
    log(f"   psi_Sigma={s['psi_sig']:.6f}, c_Sigma={s['c_sig']:.6f}")
    log(f"   K=10 consensus MSE reduction {s['red_10']:.1f}%; atomistic pooling gain tau=0.5: "
        f"K=2 {s['gain_2']:.2f}, K=5 {s['gain_5']:.2f}, K=10 {s['gain_10']:.2f} bp; "
        f"tau=1, K=10 {s['gain_10_tau1']:.1f} bp")
    log(f"   K_priv(10%)={s['kpriv_c']:.2f} (int {s['kpriv']}), K_lic={s['klic_c']:.2f} "
        f"(int {s['klic']}), K_soc={s['ksoc_c']:.2f} (int {s['ksoc']})")
    log(f"   Under-provision gap (int K_lic vs K_soc): {s['gap_int_bp']:.2f} bp/yr; "
        f"shared-core real cost: {s['core_bp']:.2f} bp/yr ({s['core_share_soc']:.1f}% of residual); "
        f"pure-exchange waste (alpha_real=0): {s['pe_waste_bp']:.2f} bp/yr")
    # The tex prints these values; fail loudly if the reproduction drifts.
    assert f"{s['psi_sig']:.6f}" == "0.004514" and f"{s['c_sig']:.6f}" == "0.004514"
    assert f"{s['red_10']:.1f}" == "45.0"
    assert (f"{s['gain_2']:.2f}", f"{s['gain_5']:.2f}", f"{s['gain_10']:.2f}") == ("5.64", "9.03", "10.16")
    assert f"{s['gain_10_tau1']:.1f}" == "20.3"
    assert (f"{s['kpriv_c']:.2f}", f"{s['klic_c']:.2f}", f"{s['ksoc_c']:.2f}") == ("1.49", "4.75", "8.23")
    assert (s["kpriv"], s["klic"], s["ksoc"]) == (2, 5, 8)
    assert f"{s['gap_int_bp']:.2f}" == "1.04" and f"{s['core_bp']:.1f}" == "33.9"
    assert f"{s['core_share_soc']:.1f}" == "88.9" and f"{s['pe_waste_bp']:.1f}" == "2.0"
    log("   Reproduces every number in sec4_portfolio.tex (asserted).")
    log()


# ------------------------------------------------------------------------------
# 2. What the evidence says about the cross-model common share
# ------------------------------------------------------------------------------
def evidence() -> None:
    log("2. Evidence on cross-model error correlation (Kim, Garg, Peng and Garg, ICML 2025)")
    # Agreement rate conditional on both models being wrong, and its random baseline.
    # Mixture reading: with probability pi the two wrong answers come from a shared error
    # (identical), otherwise they are independent draws among the wrong options.
    for name, agree, base in (("HELM (71 LLMs)", 0.600, 1.0 / 3.0),
                              ("HuggingFace (349 LLMs)", 0.423, 0.127)):
        pi = (agree - base) / (1.0 - base)
        log(f"   {name}: agreement when both wrong {agree:.3f} vs random {base:.3f} "
            f"-> shared-error share pi = {pi:.3f}")
    log("   RESUMES (20 LLMs): mean residual correlation ~0.65 (Table 8 intercept 0.6534, "
        "standardized covariates).")
    log("     This is an upper bound: residuals are measured against a noisy human rating,")
    log("     and that label noise is common to every model's residual.")
    log("   More accurate models have more correlated errors (Kim et al., Table 2), so the")
    log("   frontier share should sit above the cross-sectional averages.")
    log("   Caveats: benchmark errors are not return-forecast errors, and pi is a share of")
    log("   joint errors in a mixture, not exactly a Gaussian variance share.")
    log()


# ------------------------------------------------------------------------------
# 3. Sensitivity in the common share at fixed individual error variance
# ------------------------------------------------------------------------------
def sensitivity() -> list[dict[str, float]]:
    log(f"3. Sensitivity in rho at fixed individual error variance {VAR_INDIV_PP2} pp^2 per stock")
    log(f"   (tau_bar={TAU_BAR}, alpha_real={ALPHA_REAL}, c_M={C_M*1e4:.1f} bp, exclusive pool s={S_PRIV:.0%})")
    hdr = ("  rho  sd_c  sd_u   psi_Sig   red10  g2    g5    g10   g10t1 "
           " Kpriv  Klic        Ksoc        gap_bp cost_bp core_bp core%")
    log(hdr)
    rows = []
    for rho in (0.0, 0.2, 0.35, 0.4, 0.5, 0.65, 0.8, 0.9):
        sd_c = math.sqrt(rho * VAR_INDIV_PP2)
        sd_u = math.sqrt((1.0 - rho) * VAR_INDIV_PP2)
        s = stats(sd_c, sd_u)
        rows.append({"rho_in": rho, "sd_c": sd_c, "sd_u": sd_u, **s})
        log(f"  {rho:4.2f} {sd_c:5.3f} {sd_u:5.3f}  {s['psi_sig']:.6f}  {s['red_10']:5.1f} "
            f"{s['gain_2']:5.2f} {s['gain_5']:5.2f} {s['gain_10']:5.2f} {s['gain_10_tau1']:5.2f} "
            f" {s['kpriv_c']:4.2f}({s['kpriv']:d}) {s['klic_c']:5.2f}({s['klic']:2d}) "
            f"  {s['ksoc_c']:5.2f}({s['ksoc']:2d})   {s['gap_lic_bp']:5.2f}  {s['cost_soc_bp']:5.2f}  {s['core_bp']:6.2f}  {s['core_share_soc']:5.1f}")
    log("   red10 = % cut in E||e_bar||^2 at K=10; g = pooling gain in bp/yr (tau=0.5; g10t1 at tau=1);")
    log("   K continuous (integer optimum); gap_bp = real-economy loss of K_lic vs K_soc, bp/yr")
    log("   (continuous optima); cost_bp = K-dependent social cost at K_soc, alpha_real*psi/(2K)+c_M K;")
    log("   core_bp = real-economy cost of the common core, alpha_real*c_Sigma/2, which no K removes;")
    log("   core% = share of remaining consensus error that is the common core c at K_soc.")
    log()
    # Closed forms: every K scales with sqrt(1 - rho); pooling gains and reductions with (1 - rho).
    base = rows[1]
    for r in rows:
        if r["rho_in"] >= 1.0:
            continue
        ratio = math.sqrt((1.0 - r["rho_in"]) / (1.0 - base["rho_in"]))
        assert abs(r["ksoc_c"] - max(1.0, base["ksoc_c"] * ratio)) < 1e-9
    return rows


# ------------------------------------------------------------------------------
# 4. Monte Carlo check of the consensus-error formula E||e_bar||^2 = c_Sig + psi_Sig/K
# ------------------------------------------------------------------------------
def monte_carlo(rng: np.random.Generator) -> None:
    log("4. Monte Carlo check of E||e_bar||^2_{Sigma^-1} = c_Sigma + psi_Sigma / K (400,000 draws)")
    n_draw = 400_000
    for rho in (0.2, 0.5, 0.8):
        sd_c = math.sqrt(rho * VAR_INDIV_PP2) / 100.0
        sd_u = math.sqrt((1.0 - rho) * VAR_INDIV_PP2) / 100.0
        c_sig, psi_sig = sigma_norms(sd_c * 100.0, sd_u * 100.0)
        for k in (1, 10):
            c = rng.normal(0.0, sd_c, size=(n_draw, 2))
            u_bar = rng.normal(0.0, sd_u / math.sqrt(k), size=(n_draw, 2))
            e_bar = c + u_bar
            mc = float(np.mean(np.einsum("ij,jk,ik->i", e_bar, SIGMA_INV, e_bar)))
            exact = c_sig + psi_sig / k
            assert abs(mc / exact - 1.0) < 0.01, (rho, k, mc, exact)
            log(f"   rho={rho:.1f}, K={k:2d}: simulated {mc:.6f}, closed form {exact:.6f}")
    log()


def main() -> None:
    rng = np.random.default_rng(20261218)
    check_current_text()
    evidence()
    sensitivity()
    monte_carlo(rng)
    out = OUT_DIR / "diversity_calibration.txt"
    out.write_text("\n".join(LINES) + "\n", encoding="utf-8")
    print(f"Wrote {out}")


if __name__ == "__main__":
    main()
