#!/usr/bin/env python3
"""
Partial participation in thm:ai_transition with an endogenous safe rate (step 2 of the Maresca bridge;
drafted 2026-12-18, LOG entry 21; not in the tex). Step 1 (fixed r): check_partial_participation.py.

Setting as in step 1: two stocks (T, A), symmetric covariance (v, rho), D_T = D_A = 1, true growth g,
uniform shared growth error e, common risk tolerance tau. Owners (wealth share 1 - s_W) and a share phi
of workers' wealth hold stocks; the other workers hold cash (zero net supply: they lend to participants).
Workers carry the per-dollar displacement exposure h_W = (1 - theta) eta (-1, 1).

Safe-rate block (new). Every agent has Epstein-Zin preferences with risk aversion 1/tau, EIS psi and
time preference delta, and faces constant (perceived) investment opportunities, so the consumption-
wealth ratio is  kappa_i = psi delta + (1 - psi)(r + U_i*), where U_i* is the agent's optimised
Sharpe-Tint value (eq:client): the certainty-equivalent excess growth of surplus. Labor income is
consumed as it arrives; financial wealth finances the rest, so the goods market reads
    sum_i kappa_i W_i = D_T + D_A,   i.e.  D / P_tot = c_bar - g - e = sum_i s_i kappa_i.
Wealth shares are held fixed (the contemporaneous, frozen-multiple convention of sec3/sec6).

Derived closed forms (chi = 1/psi; s_P, tau_P = s_P tau, h_P, Delta_P as in step 1;
pi_s = v(1+rho)/(2 tau_P) the symmetric premium; N = (1-phi) s_W ||h_W||^2/(2 tau)
= (1-phi) s_W Delta (1-theta)^2 eta^2 the non-participants' unhedged displacement risk):
    U_bar = (sigma_M^2 - ||hbar_P||^2)/(2 tau_P) - N
    r     = delta + chi (g + e) - chi (sigma_M^2 - m' Sigma hbar_P)/tau_P + (chi - 1) U_bar
    a0    = A(e) + B(dm),  A(e) = delta - (1 - chi)(g + e - pi_s/2 - N),
            B(dm) = -2 chi Delta_P dm (dm - h_P) + (chi - 1) Delta_P (dm^2 - h_P^2),
    dm    = m_A - 1/2 = Delta_P h_P / (2 a0 + Delta_P)        (thm:ai_transition, any r)
An interior equilibrium exists iff A(e) > 0; as A -> 0, dm -> h_P and a0 -> 0, so for psi > 1
    e_max = delta psi/(psi - 1) - g + v(1+rho)/(4 s_P tau) + (1-phi) s_W Delta (1-theta)^2 eta^2,
and for psi <= 1 there is no divergence under optimism (rem:eis (a), (c)).
Special cases: phi = 1, eta = 0 gives rem:eis's Ramsey rule r(e) = r0 + e/psi exactly, with
r0 = delta + g/psi - (1 + 1/psi) sigma_M^2/(2 tau); psi = 1, tau = 1, eta = 0 gives Basak-Cuoco (1998):
r = delta + g + e - sigma_M^2/s_P, premium sigma_M^2/s_P.
Participation effects at eta = 0 (pi_s rises by dpi as phi falls):
    r falls by (1 + 1/psi)/2 * dpi for every psi;
    the aggregate required return (and a0) moves by (1 - 1/psi)/2 * dpi: up if psi > 1, down if psi < 1;
    e_max (psi > 1) rises by dpi/2, half the step-1 rise, independent of psi.
N raises r if psi > 1 and lowers it if psi < 1 (the exposure is per dollar of wealth, so it acts like
return risk). psi -> inf pins the aggregate certainty-equivalent return r + U_bar = delta, not r: it is
not a pegged rate once participation or hedges matter (step 1 is the pegged rate).

Calibration: delta(psi) is set so that r = 2% at phi = 1, eta = 0, e = 0 (tex baseline, a0 = 4%).

Output: data/superintelligence/results/participation_safe_rate.txt
NumPy only. No randomness.
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check_partial_participation import closed_form as step1  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
OUT_DIR = ROOT / "data" / "superintelligence" / "results"
LINES: list[str] = []

R0, G, TAU, V, RHO, S_W = 0.02, 0.025, 0.5, 0.0325, 5.0 / 13.0, 0.5
PSIS = (0.5, 1.0, 1.5, 3.0, math.inf)


def log(msg: str = "") -> None:
    LINES.append(msg)
    print(msg)


def chi_of(psi: float) -> float:
    return 0.0 if math.isinf(psi) else 1.0 / psi


def psi_label(psi: float) -> str:
    return "inf" if math.isinf(psi) else f"{psi:g}"


def pieces(phi, eta, theta=0.0, s_W=S_W, tau=TAU, v=V, rho=RHO):
    s_P = 1.0 - s_W * (1.0 - phi)
    tau_P = s_P * tau
    h = phi * s_W * (1.0 - theta) * eta
    Dp = v * (1.0 - rho) / tau_P
    pi_s = v * (1.0 + rho) / (2.0 * tau_P)
    N = (1.0 - phi) * s_W * (1.0 - theta) ** 2 * eta ** 2 * v * (1.0 - rho) / tau
    return s_P, tau_P, h, Dp, pi_s, N


def calibrate_delta(psi, g=G, tau=TAU, v=V, rho=RHO, r0=R0) -> float:
    """delta such that r = r0 at phi = 1, eta = 0, e = 0."""
    chi = chi_of(psi)
    pi0 = v * (1.0 + rho) / (2.0 * tau)
    return r0 + pi0 - g + (1.0 - chi) * (g - pi0 / 2.0)


def A_of(e, chi, delta, pi_s, N, g=G):
    return delta - (1.0 - chi) * (g + e - pi_s / 2.0 - N)


def B_of(dm, chi, Dp, h):
    return -2.0 * chi * Dp * dm * (dm - h) + (chi - 1.0) * Dp * (dm * dm - h * h)


def solve(phi, eta, e, psi, delta=None, theta=0.0, s_W=S_W, tau=TAU, v=V, rho=RHO, g=G,
          check_unique=False) -> dict | None:
    """Closed-form reduction: scalar root for dm on (0, h_P). Returns None if no equilibrium."""
    chi = chi_of(psi)
    if delta is None:
        delta = calibrate_delta(psi, g, tau, v, rho)
    s_P, tau_P, h, Dp, pi_s, N = pieces(phi, eta, theta, s_W, tau, v, rho)
    A = A_of(e, chi, delta, pi_s, N, g)
    if A <= 0.0:
        return None
    if h == 0.0:
        dm = 0.0
    else:
        Gf = lambda x: x * (2.0 * (A + B_of(x, chi, Dp, h)) + Dp) - Dp * h
        if check_unique:
            xs = np.linspace(0.0, h, 4001)
            vals = np.array([Gf(x) for x in xs])
            assert np.sum(np.diff(np.sign(vals)) != 0) == 1, "multiple roots"
        lo, hi = 0.0, h
        for _ in range(200):
            mid = 0.5 * (lo + hi)
            if Gf(mid) < 0.0:
                lo = mid
            else:
                hi = mid
        dm = 0.5 * (lo + hi)
    a0 = A + B_of(dm, chi, Dp, h)
    assert a0 > 0.0
    yA = a0 + Dp * (dm - h)
    yT = a0 - Dp * (dm - h)
    r = a0 - pi_s + g + e
    e_max = delta / (1.0 - chi) - g + pi_s / 2.0 + N if chi < 1.0 else math.inf
    Bp = -2.0 * chi * Dp * (2.0 * dm - h) + 2.0 * (chi - 1.0) * Dp * dm
    ddm_de = 2.0 * (1.0 - chi) * dm / (2.0 * a0 + Dp + 2.0 * dm * Bp)   # implicit differentiation
    return dict(phi=phi, eta=eta, e=e, psi=psi, chi=chi, delta=delta, s_P=s_P, h=h, Dp=Dp, pi_s=pi_s, N=N,
                A=A, a0=a0, dm=dm, mA=0.5 + dm, PiA=1.0 / yA, PiT=1.0 / yT, ratio=(0.5 + dm) / (0.5 - dm),
                r=r, e_max=e_max, ddm_de=ddm_de)


def solve_direct(phi, eta, e, psi, delta, theta=0.0, s_W=S_W, tau=TAU, v=V, rho=RHO, g=G):
    """Independent check: unknowns (log P_T, log P_A, r). Stock clearing from each group's dollar demand,
    goods market from each group's own optimised Sharpe-Tint value (no aggregation algebra)."""
    chi = chi_of(psi)
    Sig = v * np.array([[1.0, rho], [rho, 1.0]])
    Si = np.linalg.inv(Sig)
    hW = (1.0 - theta) * eta * np.array([-1.0, 1.0])

    def F(x):
        P = np.exp(x[:2])
        r = x[2]
        W = P.sum()
        f = 1.0 / P + g + e - r
        wW = hW + tau * Si @ f
        wK = tau * Si @ f
        UW = wW @ f - (wW - hW) @ Sig @ (wW - hW) / (2 * tau)
        UK = wK @ f - wK @ Sig @ wK / (2 * tau)
        UN = -(hW @ Sig @ hW) / (2 * tau)
        shares = (phi * s_W, 1.0 - s_W, (1.0 - phi) * s_W)
        kap_chi = sum(s * (delta + (chi - 1.0) * (r + U)) for s, U in zip(shares, (UW, UK, UN)))
        dem = (phi * s_W * wW + (1.0 - s_W) * wK) * W
        return np.concatenate([dem / P - 1.0, [kap_chi - 2.0 * chi / W]])

    cf = solve(phi, eta, e, psi, delta, theta, s_W, tau, v, rho, g)
    x = np.array([math.log(cf["PiT"]) + 0.2, math.log(cf["PiA"]) - 0.15, cf["r"] + 0.003])
    for _ in range(200):
        fx = F(x)
        if np.max(np.abs(fx)) < 1e-14:
            break
        J = np.empty((3, 3))
        for j in range(3):
            d = np.zeros(3)
            d[j] = 1e-7
            J[:, j] = (F(x + d) - F(x - d)) / 2e-7
        x = x + np.clip(np.linalg.solve(J, -fx), -0.3, 0.3)
    assert np.max(np.abs(F(x))) < 1e-11, np.max(np.abs(F(x)))
    return float(math.exp(x[1])), float(math.exp(x[0])), float(x[2]), cf


def comp_fd(phi, eta, psi, e=0.0, deta=1e-4, de=1e-5) -> float:
    m = lambda et, ee: solve(phi, et, ee, psi)["mA"]
    return (m(eta + deta, e + de) - m(eta + deta, e - de) - m(eta - deta, e + de) + m(eta - deta, e - de)) \
        / (4 * deta * de)


def checks() -> None:
    log("Checks")
    # 1. rem:eis nesting: full participation, no displacement
    for psi in PSIS:
        c0 = solve(1.0, 0.0, 0.0, psi)
        assert abs(c0["r"] - R0) < 1e-15 and abs(c0["a0"] - 0.04) < 1e-15
        for e in (0.005, 0.01, 0.02):
            c = solve(1.0, 0.0, e, psi)
            if c is not None:
                assert abs(c["r"] - c0["r"] - chi_of(psi) * e) < 1e-15
    log("  phi = 1, eta = 0: r = 2% and a0 = 4% at e = 0, and r(e) - r(0) = e/psi exactly (rem:eis's Ramsey rule).")
    # 2. Basak-Cuoco (1998) log case: psi = 1, tau = 1
    for phi in (1.0, 0.6, 0.2, 0.0):
        d = 0.03
        PA, PT, r, cf = solve_direct(phi, 0.0, 0.0, 1.0, d, tau=1.0)
        s_P = 1 - S_W * (1 - phi)
        sM2 = V * (1 + RHO) / 2
        assert abs(r - (d + G - sM2 / s_P)) < 1e-12 and abs(1 / PA - d) < 1e-12
    log("  psi = 1, tau = 1, eta = 0 (direct solver): r = delta + g - sigma_M^2/s_P and D/P = delta, as in")
    log("  Basak-Cuoco (1998) with log utility.")
    # 3. direct solver vs closed-form reduction
    worst = 0.0
    n = 0
    for psi in PSIS:
        delta = calibrate_delta(psi)
        for phi in (1.0, 0.6, 0.25, 0.0):
            for eta in (0.0, 0.3, 0.6):
                for e in (0.0, 0.01):
                    for theta in (0.0, 0.5):
                        if solve(phi, eta, e, psi, check_unique=True) is None:
                            continue
                        PA, PT, r, cf = solve_direct(phi, eta, e, psi, delta, theta=theta)
                        cf = solve(phi, eta, e, psi, theta=theta)
                        worst = max(worst, abs(PA / cf["PiA"] - 1), abs(PT / cf["PiT"] - 1), abs(r - cf["r"]))
                        n += 1
    assert worst < 1e-9, worst
    log(f"  direct clearing (group demands + group consumption rules) matches the closed-form reduction")
    log(f"  on {n} points (max error {worst:.1e}); the dm root is unique on every point.")
    # 4. e_max closed form
    for psi in (1.5, 3.0, math.inf):
        for phi in (1.0, 0.5, 0.1):
            for eta in (0.0, 0.3, 0.6):
                c = solve(phi, eta, 0.0, psi)
                em = c["e_max"]
                assert abs(A_of(em, c["chi"], c["delta"], c["pi_s"], c["N"])) < 1e-14
                near = solve(phi, eta, em - 1e-7, psi)
                assert near is not None and near["a0"] < 1e-6 and abs(near["dm"] - near["h"]) < 1e-4
                assert solve(phi, eta, em + 1e-7, psi) is None
                c1 = solve(1.0, eta, 0.0, psi)
                assert abs((em - c1["e_max"]) - ((c["pi_s"] - c1["pi_s"]) / 2 + c["N"])) < 1e-14
    log("  e_max closed form: A(e_max) = 0, a0 -> 0 and m_A -> 1/2 + h_P just below it, no equilibrium above;")
    log("  its participation effect is half the step-1 premium effect plus N.")
    # 5. psi = 1: no complementarity; psi = inf limit
    for phi in (1.0, 0.5, 0.1):
        assert abs(comp_fd(phi, 0.6, 1.0)) < 1e-6
        assert abs(solve(phi, 0.6, 0.01, 1.0)["a0"] - solve(phi, 0.6, 0.0, 1.0)["a0"]) < 1e-15
        a, b = solve(phi, 0.6, 0.0, math.inf), solve(phi, 0.6, 0.0, 1e12)
        assert abs(a["r"] - b["r"]) < 1e-10 and abs(a["mA"] - b["mA"]) < 1e-10
    log("  psi = 1: a0 does not depend on e and d2 m_A/(d eta d e) = 0; psi = inf equals psi = 1e12.")
    # 6. implicit derivative vs finite difference
    for psi in PSIS:
        for phi in (1.0, 0.5):
            c = solve(phi, 0.6, 0.0, psi)
            fd = (solve(phi, 0.6, 1e-6, psi)["mA"] - solve(phi, 0.6, -1e-6, psi)["mA"]) / 2e-6
            assert abs(fd - c["ddm_de"]) < 1e-7, (psi, phi, fd, c["ddm_de"])
    log("  d m_A/de: implicit-differentiation formula = finite differences.")
    # 7. comparative statics on a grid
    phis = np.linspace(0.0, 1.0, 101)
    for psi in PSIS:
        for eta in (0.0, 0.3, 0.6):
            cs = [solve(p, eta, 0.0, psi) for p in phis]
            r = np.array([c["r"] for c in cs])
            tilt = np.array([c["dm"] for c in cs])
            assert np.all(np.diff(r) > 0), (psi, eta)            # r falls as participation falls
            if eta > 0:
                assert np.all(np.diff(tilt) > 0), (psi, eta)     # tilt rises with phi
            if not math.isinf(psi) and psi > 1 or math.isinf(psi):
                em = np.array([c["e_max"] for c in cs])
                assert np.all(np.diff(em) < 0)                    # e_max rises as phi falls
            if eta == 0.0:
                a0 = np.array([c["a0"] for c in cs])
                sgn = np.sign(1 - chi_of(psi))
                if sgn != 0:
                    assert np.all(np.sign(-np.diff(a0)) == sgn), (psi,)
                else:
                    assert np.max(np.abs(np.diff(a0))) < 1e-15
    log("  on a 101-point phi grid, eta in {0, 0.3, 0.6}, every psi: r rises with phi; the AI tilt rises with phi;")
    log("  e_max falls with phi (psi > 1); at eta = 0, a0 falls with phi iff psi > 1 and is flat at psi = 1.")
    log("")


def main() -> None:
    log("Partial participation in thm:ai_transition with an endogenous safe rate (step 2)")
    log("=" * 96)
    log("Baseline as in sec6_market.tex: g = 2.5%, tau = 0.5, v = 0.0325, rho = 5/13, s_W = 0.5, theta = 0.")
    log("Safe rate from Epstein-Zin consumption-wealth rules and goods-market clearing; delta(psi) set so that")
    log("r = 2% at phi = 1, eta = 0, e = 0. Step 1 = fixed r = 2%.")
    log("delta(psi): " + ", ".join(f"psi = {psi_label(p)}: {100 * calibrate_delta(p):.3f}%" for p in PSIS))
    log("")
    checks()
    log("A. eta = 0.30, e = 0. r = safe rate, prem = symmetric premium pi_s, Pi = price-dividend ratios")
    hdr = f"{'phi':>5s} {'r':>7s} {'prem':>6s} {'Pi_A':>7s} {'Pi_T':>7s} {'m_A':>6s} {'e_max':>7s}"
    for psi in ("step1",) + PSIS:
        log(f"  {'Step 1 (fixed r)' if psi == 'step1' else 'psi = ' + psi_label(psi)}")
        log("  " + hdr)
        for phi in (1.0, 0.5, 0.25, 0.1, 0.0):
            if psi == "step1":
                c = step1(phi, 0.3, 0.0)
                r, em = R0, c["e_max"]
            else:
                c = solve(phi, 0.3, 0.0, psi)
                r, em = c["r"], c["e_max"]
            ems = "  none" if math.isinf(em) else f"{100 * em:6.2f}%"
            prem = c["prem"] if psi == "step1" else c["pi_s"]
            log(f"  {phi:5.2f} {100 * r:6.2f}% {100 * prem:5.2f}% {c['PiA']:7.2f} {c['PiT']:7.2f} "
                f"{100 * c['mA']:5.1f}% {ems}")
        log("")
    log("B. phi = 1 -> 0.1 at eta = 0.30: decomposition of the change in r and in e_max (pp)")
    log(f"  {'psi':>5s} {'dr':>7s} {'premium ch.':>12s} {'unhedged ch.':>13s} {'d a0':>7s} {'d e_max':>8s} "
        f"{'step-1 d e_max':>15s}")
    s1 = step1(0.1, 0.3, 0.0)["e_max"] - step1(1.0, 0.3, 0.0)["e_max"]
    for psi in PSIS:
        c1, c0 = solve(1.0, 0.3, 0.0, psi), solve(0.1, 0.3, 0.0, psi)
        chi = chi_of(psi)
        dpi = c0["pi_s"] - c1["pi_s"]
        prem_ch = -(1 + chi) / 2 * dpi
        unh_ch = (1 - chi) * (c0["N"] - c1["N"])
        dem = "     n/a" if math.isinf(c0["e_max"]) else f"{100 * (c0['e_max'] - c1['e_max']):8.2f}"
        log(f"  {psi_label(psi):>5s} {100 * (c0['r'] - c1['r']):7.2f} {100 * prem_ch:12.2f} {100 * unh_ch:13.2f} "
            f"{100 * (c0['a0'] - c1['a0']):7.2f} {dem} {100 * s1:15.2f}")
    log("  premium ch. = -(1 + 1/psi)/2 x rise in pi_s; unhedged ch. = (1 - 1/psi) x rise in N; the rest of dr")
    log("  comes from the hedge terms (dm, h_P), which are small.")
    log("")
    log("C. The AI transition (eta = 0 -> 0.3 -> 0.6) and the safe rate, e = 0")
    log(f"  {'psi':>5s} {'phi':>5s} {'r eta=0':>8s} {'r eta=.3':>9s} {'r eta=.6':>9s} {'m_A eta=.3':>11s} {'m_A eta=.6':>11s}")
    for psi in PSIS:
        for phi in (1.0, 0.5, 0.1):
            c = [solve(phi, eta, 0.0, psi) for eta in (0.0, 0.3, 0.6)]
            log(f"  {psi_label(psi):>5s} {phi:5.2f} {100 * c[0]['r']:7.3f}% {100 * c[1]['r']:8.3f}% "
                f"{100 * c[2]['r']:8.3f}% {100 * c[1]['mA']:10.2f}% {100 * c[2]['mA']:10.2f}%")
    log("")
    log("D. Complementarity with shared optimism, d2 m_A/(d eta d e) at eta = 0.6, e = 0")
    log("  fixed-r value = s_W (1-theta) phi 2 Delta_P/(2 a0 + Delta_P)^2 at the same equilibrium a0")
    log(f"  {'psi':>5s} {'1-1/psi':>8s} {'phi':>5s} {'endogenous r':>13s} {'fixed r, same a0':>17s} {'ratio':>7s} "
        f"{'step 1 (r = 2%)':>16s}")
    for psi in PSIS:
        for phi in (1.0, 0.5, 0.1):
            c = solve(phi, 0.6, 0.0, psi)
            fixed = S_W * phi * 2 * c["Dp"] / (2 * c["a0"] + c["Dp"]) ** 2
            cfd = comp_fd(phi, 0.6, psi)
            log(f"  {psi_label(psi):>5s} {1 - chi_of(psi):8.3f} {phi:5.2f} {cfd:13.3f} {fixed:17.3f} "
                f"{cfd / fixed:7.3f} {step1(phi, 0.6, 0.0)['comp_eta']:16.3f}")
    log("")
    log("Reading")
    log("  - The safe rate falls with limited participation for every EIS (Basak-Cuoco): the premium rises")
    log("    and r absorbs (1 + 1/psi)/2 of the rise. This is Maresca's sign; r can turn negative here because")
    log("    the model has no zero lower bound.")
    log("  - Whether valuations rise or fall depends on the EIS. The required return moves by (1 - 1/psi)/2 of")
    log("    the premium rise: multiples fall if psi > 1 (step 1's direction, damped), stay put at psi = 1 and")
    log("    rise if psi < 1 (Maresca's EIS of 0.5).")
    log("  - Fragility to shared optimism exists only for psi > 1 (rem:eis). There, limited participation")
    log("    raises e_max by half of the step-1 amount, for every psi, plus the unhedged-risk term N: the")
    log("    falling-r channel halves step 1's result but does not overturn it.")
    log("  - The AI tilt still needs participants (zero at phi = 0) and rises with phi for every psi.")
    log("  - Complementarity with shared optimism has the sign of net optimism (1 - 1/psi): it vanishes")
    log("    exactly at psi = 1 and reverses at psi < 1. Its size is about (1 - 1/psi) times the fixed-r value")
    log("    at the same a0, damped a further 10-26% for psi > 1 by the tilt's feedback on r. This holds at")
    log("    full participation too, so eq:ai_comp is a fixed-r (or psi > 1) result, like simultaneous")
    log("    divergence in rem:eis.")
    log("  - psi -> inf is not a pegged rate here: it pins the aggregate certainty-equivalent return, so r")
    log("    still moves with participation and the tilt (e_max 4.84% at phi = 0.5 vs 5.50% with r pegged).")
    log("  - The AI transition itself (eta up at fixed phi) moves r little: it lowers r only if psi < 1 and")
    log("    phi < 1 (-33 bp at phi = 0.5, eta 0 -> 0.6) and raises it slightly otherwise. The large fall in")
    log("    r here is a level effect of participation, not of the transition.")
    log("  - N (non-participants' unhedged displacement risk) raises r if psi > 1 and lowers it if psi < 1,")
    log("    because the exposure is per dollar of wealth and acts like return risk. Additive labor-income")
    log("    risk would give precautionary saving (lower r) for any psi; that is not modelled here.")
    log("  - Not included: Maresca's human-wealth level channel (the labor share falls, human wealth")
    log("    evaporates). It concerns the labor share rather than participation and needs a block for")
    log("    human wealth (e.g. perpetual youth).")
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    out = OUT_DIR / "participation_safe_rate.txt"
    out.write_text("\n".join(LINES) + "\n")
    print(f"\nWritten: {out}")


if __name__ == "__main__":
    main()
