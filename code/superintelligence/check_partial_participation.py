#!/usr/bin/env python3
"""
Partial participation in thm:ai_transition at a fixed cash rate (step 1 of the Maresca bridge;
drafted 2026-12-18, LOG entry 20; not in the tex).

Setting: sec6_market.tex, thm:ai_transition. Two stocks (T, A), symmetric covariance (v, rho), equal
dividends and true growth g, cash rate r fixed, common risk tolerance tau, uniform shared growth error e.
Workers hold wealth share s_W with after-transfer hedge (1 - theta) h_W, h_W = (-eta, eta) over (T, A);
capital owners (share 1 - s_W) have h = 0. New: only a fraction phi of workers' wealth can hold stocks
(Maresca 2026: bond-only "savers"); non-participants hold cash. Owners participate fully.

Substitution lemma. thm:clearing aggregates first-order conditions over the agents who hold stocks
only, so  mu = Sigma (m - hbar_P) / tau_P  with
    tau_P  = s_P tau,            s_P = 1 - s_W (1 - phi)   (participating wealth share)
    h_P    = phi s_W (1 - theta) eta                       (hedge carried by participants)
Every closed form of thm:ai_transition parts (i)-(ii) holds with tau -> tau_P and h_eff -> h_P:
    Delta_P = Delta / s_P,  a0_P(e) = r - g - e + v(1+rho)/(2 s_P tau),
    m_A* - 1/2 = Delta_P h_P / (2 a0_P + Delta_P) = Delta h_P / (2 s_P y + 2 v / tau),  y = r - g - e.
Participants are levered: their risky exposure is 1 / s_P per dollar (non-participants' cash).

Results derived here (proofs in the notes, asserted on a grid below):
  (a) AI tilt m_A* - 1/2 rises strictly with phi (dT/dphi has the sign of 2 y (1 - s_W) + 2 v / tau,
      positive whenever the full-participation equilibrium exists); zero at phi = 0.
  (b) Complementarity per unit of displacement exposure, d2 m_A / (d eta d e)
      = s_W (1 - theta) phi * 2 s_P Delta / (2 s_P y + 2 v / tau)^2, rises strictly with phi.
  (c) Basak-Cuoco channel at fixed r: symmetric premium v(1+rho)/(2 s_P tau) rises as phi falls;
      multiples fall; the divergence threshold e_max = r - g + v(1+rho)/(2 s_P tau) rises.
  (d) Cost of exclusion for a non-participating worker (certainty equivalent, e = 0):
      L = h'mu + tau mu'Sigma^{-1}mu / 2 + ||h||^2 / (2 tau), with the pure hedging part
      ||h||^2/(2 tau) = Delta (1 - theta)^2 eta^2.
Step 2 (not here): with an endogenous safe rate, non-participants' bond demand lowers r (Maresca),
which works against (c).

Output: data/superintelligence/results/partial_participation.txt
NumPy only. No randomness.
"""

from __future__ import annotations

import math
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
OUT_DIR = ROOT / "data" / "superintelligence" / "results"
OUT_DIR.mkdir(parents=True, exist_ok=True)
LINES: list[str] = []

# tex baseline (sec6_market.tex): r = 2%, g = 2.5%, tau = 0.5, v = 0.0325, rho = 5/13, s_W = 0.5
BASE = dict(r=0.02, g=0.025, tau=0.5, v=0.0325, rho=5.0 / 13.0, s_W=0.5, theta=0.0)


def log(msg: str = "") -> None:
    LINES.append(msg)
    print(msg)


def closed_form(phi: float, eta: float, e: float, r=BASE["r"], g=BASE["g"], tau=BASE["tau"], v=BASE["v"],
                rho=BASE["rho"], s_W=BASE["s_W"], theta=BASE["theta"]) -> dict:
    s_P = 1.0 - s_W * (1.0 - phi)
    tau_P = s_P * tau
    h = phi * s_W * (1.0 - theta) * eta
    Delta = v * (1.0 - rho) / tau_P
    a0 = r + v * (1.0 + rho) / (2.0 * tau_P) - g - e
    assert a0 > 0 and abs(h) < 0.5 + a0 / Delta, "no interior equilibrium"
    dm = Delta * h / (2.0 * a0 + Delta)
    mA = 0.5 + dm
    yA = a0 + Delta * (dm - h)
    yT = a0 - Delta * (dm - h)
    cA, cT = yA + g + e, yT + g + e
    vM = v * ((1 + rho) / 2 + 2 * (1 - rho) * dm ** 2)
    alpha = v * (1 - rho) * (1 - 2 * dm) / vM * h * (e * Delta / (2 * a0 + Delta) - v * (1 + rho) / (2 * tau_P))
    comp_h = 2.0 * Delta / (2.0 * a0 + Delta) ** 2               # d2 m_A / (d h_P d e)
    comp_eta = s_W * (1.0 - theta) * phi * comp_h                 # d2 m_A / (d eta d e)
    wAW = (1.0 - theta) * eta + (mA - h) / s_P                   # participating worker
    wAK = (mA - h) / s_P                                         # owner
    gopA = (mA - h) / tau_P - e / (v * (1 + rho))
    own_W = phi * s_W * wAW / mA                                 # workers' share of AI market cap
    return dict(phi=phi, s_P=s_P, h=h, Delta=Delta, a0=a0, mA=mA, PiA=1 / yA, PiT=1 / yT, ratio=mA / (1 - mA),
                cA=cA, cT=cT, alpha=alpha, comp_h=comp_h, comp_eta=comp_eta, wAW=wAW, wAK=wAK, gopA=gopA,
                own_W=own_W, e_max=r - g + v * (1 + rho) / (2 * tau_P), prem=v * (1 + rho) / (2 * tau_P))


def solve_direct(phi: float, eta: float, e: float, r=BASE["r"], g=BASE["g"], tau=BASE["tau"], v=BASE["v"],
                 rho=BASE["rho"], s_W=BASE["s_W"], theta=BASE["theta"]) -> tuple[float, float]:
    """Independent check: clear dollar demands of each group, no substitution lemma.
    Prices P = (P_T, P_A), D = 1, perceived excess drift mu_k = 1/P_k + g + e - r; total wealth W = P_T + P_A.
    Participating workers (wealth phi s_W W) and owners ((1 - s_W) W) hold w_i = h_i + tau Sigma^{-1} mu;
    non-participants hold cash. Clearing: sum_i s_i w_i W = P."""
    Sig = v * np.array([[1.0, rho], [rho, 1.0]])
    Si = np.linalg.inv(Sig)
    hW = (1.0 - theta) * np.array([-eta, eta])

    def F(logP: np.ndarray) -> np.ndarray:
        P = np.exp(logP)
        W = P.sum()
        mu = 1.0 / P + g + e - r
        wW = hW + tau * Si @ mu
        wK = tau * Si @ mu
        demand = (phi * s_W * wW + (1.0 - s_W) * wK) * W
        return demand / P - 1.0

    cf = closed_form(phi, eta, e, r, g, tau, v, rho, s_W, theta)
    x = np.log(np.array([cf["PiT"], cf["PiA"]])) + np.array([0.3, -0.2])  # start away from the answer
    for _ in range(100):
        f = F(x)
        J = np.empty((2, 2))
        for j in range(2):
            d = np.zeros(2)
            d[j] = 1e-7
            J[:, j] = (F(x + d) - F(x - d)) / 2e-7
        step = np.linalg.solve(J, -f)
        x = x + np.clip(step, -0.5, 0.5)
        if np.max(np.abs(f)) < 1e-13:
            break
    assert np.max(np.abs(F(x))) < 1e-11
    P = np.exp(x)
    return float(P[1]), float(P[0])  # P_A, P_T (D = 1, so these are the multiples)


def exclusion_cost(phi: float, eta: float, tau=BASE["tau"], v=BASE["v"], rho=BASE["rho"],
                   theta=BASE["theta"]) -> tuple[float, float]:
    """CE loss (per year, fraction of wealth) of a non-participating worker at e = 0, and its hedging part."""
    cf = closed_form(phi, eta, 0.0)
    Sig = v * np.array([[1.0, rho], [rho, 1.0]])
    m = np.array([1 - cf["mA"], cf["mA"]])
    hbar = np.array([-cf["h"], cf["h"]])
    mu = Sig @ (m - hbar) / (cf["s_P"] * tau)
    h = (1.0 - theta) * np.array([-eta, eta])
    L = h @ mu + tau * mu @ np.linalg.solve(Sig, mu) / 2 + h @ Sig @ h / (2 * tau)
    return float(L), float(h @ Sig @ h / (2 * tau))


def checks() -> None:
    log("Checks")
    # 1. phi = 1 reproduces the tex numbers (sec6_market.tex, bullets after thm:ai_transition)
    c = closed_form(1.0, 0.30, 0.0)
    assert abs(c["h"] - 0.15) < 1e-12
    assert abs(c["PiA"] - 27.78) < 0.005 and abs(c["PiT"] - 22.73) < 0.005 and abs(c["mA"] - 0.55) < 1e-9
    assert abs(c["cA"] - 0.0610) < 1e-9 and abs(c["cT"] - 0.0690) < 1e-9 and abs(c["alpha"] * 1e4 + 53.8) < 0.05
    assert abs(c["wAW"] - 0.70) < 1e-9 and abs(c["wAK"] - 0.40) < 1e-9 and abs(c["gopA"] - 0.80) < 1e-9
    c = closed_form(1.0, 0.60, 0.0)
    assert abs(c["PiA"] - 31.25) < 0.005 and abs(c["PiT"] - 20.83) < 0.005 and abs(c["ratio"] - 1.5) < 1e-9
    assert abs(c["mA"] - 0.60) < 1e-9 and abs(c["alpha"] * 1e4 + 94.3) < 0.05
    assert abs(c["wAW"] - 0.90) < 1e-9 and abs(c["wAK"] - 0.30) < 1e-9
    c = closed_form(1.0, 0.60, 0.01)
    assert abs(c["PiA"] - 43.86) < 0.005 and abs(c["ratio"] - 1.632) < 0.0005 and abs(c["mA"] - 0.62) < 1e-9
    c = closed_form(1.0, 0.80, 0.01)
    assert abs(c["ratio"] - 1.941) < 0.0005 and abs(c["mA"] - 0.66) < 1e-9
    log("  phi = 1 reproduces every number in sec6_market.tex (multiples, weights, required returns,")
    log("  alpha -53.8 / -94.3 bp, holdings, GOP 80%, e = 1 pp cases).")
    # 2. independent demand-clearing solver vs closed form (substitution lemma), on a grid
    worst = 0.0
    for phi in (1.0, 0.7, 0.4, 0.1, 0.0):
        for eta in (0.0, 0.3, 0.6):
            for e in (0.0, 0.01, 0.02):
                for theta in (0.0, 0.5):
                    cf = closed_form(phi, eta, e, theta=theta)
                    PA, PT = solve_direct(phi, eta, e, theta=theta)
                    worst = max(worst, abs(PA / cf["PiA"] - 1), abs(PT / cf["PiT"] - 1))
    assert worst < 1e-9, worst
    log(f"  direct clearing of group dollar demands matches the substitution lemma on a 90-point grid")
    log(f"  (max relative price error {worst:.1e}).")
    # 3. physical alpha closed form vs definition; complementarity vs finite differences
    for phi in (1.0, 0.5, 0.2):
        for e in (0.0, 0.01):
            cf = closed_form(phi, 0.3, e)
            v, rho = BASE["v"], BASE["rho"]
            Sig = v * np.array([[1.0, rho], [rho, 1.0]])
            m = np.array([1 - cf["mA"], cf["mA"]])
            hbar = np.array([-cf["h"], cf["h"]])
            mu_phys = Sig @ (m - hbar) / (cf["s_P"] * BASE["tau"]) - e
            beta = Sig @ m / (m @ Sig @ m)
            alpha = mu_phys[1] - beta[1] * (m @ mu_phys)
            assert abs(alpha - cf["alpha"]) < 1e-13
            de, deta = 1e-5, 1e-4
            f = lambda et, ee: closed_form(phi, et, ee)["mA"]
            fd = (f(0.3 + deta, e + de) - f(0.3 + deta, e - de) - f(0.3 - deta, e + de) + f(0.3 - deta, e - de)) \
                / (4 * de * deta)
            assert abs(fd / cf["comp_eta"] - 1) < 1e-5, (phi, e, fd, cf["comp_eta"])
    log("  physical CAPM alpha: closed form = definition; d2 m_A/(d eta d e): closed form = finite differences.")
    # 4. monotonicity in phi (results a, b, c) over a wide parameter grid
    phis = np.linspace(0.0, 1.0, 201)
    n_cases = 0
    for r in (0.0, 0.02, 0.05, 0.08):
        for g in (0.0, 0.025, 0.05):
            for s_W in (0.2, 0.5, 0.8):
                for eta in (0.1, 0.3, 0.6):
                    try:
                        cs = [closed_form(p, eta, 0.0, r=r, g=g, s_W=s_W) for p in phis]
                    except AssertionError:
                        continue
                    n_cases += 1
                    tilt = np.array([c["mA"] - 0.5 for c in cs])
                    comp = np.array([c["comp_eta"] for c in cs])
                    prem = np.array([c["prem"] for c in cs])
                    assert np.all(np.diff(tilt) > 0) and np.all(np.diff(comp) > 0) and np.all(np.diff(prem) < 0)
    log(f"  tilt and complementarity per unit eta rise strictly with phi, the premium falls ({n_cases} parameter")
    log("  sets: r in 0-8%, g in 0-5%, s_W in 0.2-0.8, eta in 0.1-0.6, phi on a 201-point grid).")
    # 5. exclusion cost: hedging part = Delta (1-theta)^2 eta^2 at full-participation Delta
    L, Lh = exclusion_cost(1.0, 0.3)
    Delta1 = BASE["v"] * (1 - BASE["rho"]) / BASE["tau"]
    assert abs(Lh - Delta1 * 0.09) < 1e-15
    log("  exclusion cost: hedging part = Delta (1 - theta)^2 eta^2.")
    log("")


def main() -> None:
    log("Partial participation in thm:ai_transition at a fixed cash rate (step 1)")
    log("=" * 84)
    log("Baseline as in sec6_market.tex: r = 2%, g = 2.5%, tau = 0.5, v = 0.0325, rho = 5/13, s_W = 0.5,")
    log("theta = 0. phi = share of workers' wealth that can hold stocks; owners always participate.")
    log("")
    checks()
    for eta in (0.30, 0.60):
        log(f"A. eta = {eta:.2f} (full-participation h_eff = {BASE['s_W'] * eta:.2f}), e = 0")
        log(f"{'phi':>5s} {'s_P':>5s} {'h_P':>6s} {'prem':>6s} {'Pi_A':>7s} {'Pi_T':>7s} {'P_A/P_T':>8s} {'m_A':>6s} "
            f"{'c_A':>6s} {'c_T':>6s} {'alpha':>7s} {'w_A^W':>6s} {'w_A^K':>6s} {'AI own':>7s} {'e_max':>6s}")
        for phi in (1.0, 0.75, 0.5, 0.25, 0.1, 0.0):
            c = closed_form(phi, eta, 0.0)
            log(f"{phi:5.2f} {c['s_P']:5.3f} {c['h']:6.3f} {100 * c['prem']:5.2f}% {c['PiA']:7.2f} {c['PiT']:7.2f} "
                f"{c['ratio']:8.3f} {100 * c['mA']:5.1f}% {100 * c['cA']:5.2f}% {100 * c['cT']:5.2f}% "
                f"{1e4 * c['alpha']:6.1f}bp {100 * c['wAW']:5.0f}% {100 * c['wAK']:5.0f}% {100 * c['own_W']:6.1f}% "
                f"{100 * c['e_max']:5.2f}%")
        log("")
    log("B. Complementarity with shared optimism (eta = 0.60): effect of e = 0 -> 1 pp")
    log(f"{'phi':>5s} {'d2m/(dh_P de)':>14s} {'d2m/(deta de)':>14s} {'m_A e=0':>8s} {'m_A e=1pp':>10s} "
        f"{'ratio e=0':>10s} {'ratio e=1pp':>12s} {'Pi_A e=0':>9s} {'Pi_A e=1pp':>11s}")
    for phi in (1.0, 0.75, 0.5, 0.25, 0.1):
        c0, c1 = closed_form(phi, 0.60, 0.0), closed_form(phi, 0.60, 0.01)
        log(f"{phi:5.2f} {c0['comp_h']:14.2f} {c0['comp_eta']:14.2f} {100 * c0['mA']:7.1f}% {100 * c1['mA']:9.1f}% "
            f"{c0['ratio']:10.3f} {c1['ratio']:12.3f} {c0['PiA']:9.2f} {c1['PiA']:11.2f}")
    log("")
    log("C. Cost of exclusion for a non-participating worker (e = 0), per year, in bp of wealth")
    log(f"{'phi':>5s} {'eta=0.30 total':>15s} {'hedging part':>13s} {'eta=0.60 total':>15s} {'hedging part':>13s}")
    for phi in (1.0, 0.5, 0.1, 0.0):
        L3, H3 = exclusion_cost(phi, 0.30)
        L6, H6 = exclusion_cost(phi, 0.60)
        log(f"{phi:5.2f} {1e4 * L3:15.1f} {1e4 * H3:13.1f} {1e4 * L6:15.1f} {1e4 * H6:13.1f}")
    log("")
    log("Columns: prem = symmetric equity premium v(1+rho)/(2 s_P tau); alpha = physical CAPM alpha of AI;")
    log("w_A^W, w_A^K = AI weight of a participating worker and of an owner (per dollar of own wealth;")
    log("participants are levered 1/s_P); AI own = workers' share of AI market capitalisation;")
    log("e_max = shared error at which valuations diverge. Exclusion cost = certainty-equivalent gain a")
    log("non-participant would get from trading at current prices (hedging part = Delta (1-theta)^2 eta^2).")
    log("")
    log("Reading")
    log("  - At a fixed cash rate, partial participation is the full-participation model with tau -> s_P tau")
    log("    and h_eff -> phi s_W (1 - theta) eta. Every closed form of thm:ai_transition (i)-(ii) carries over.")
    log("  - The displacement tilt needs participants: AI's weight, multiple premium, negative alpha and")
    log("    workers' ownership of AI capital all shrink with phi and vanish at phi = 0 (Maresca's corner).")
    log("  - Complementarity with shared optimism per unit of displacement exposure also shrinks with phi.")
    log("    Per unit of the hedge that participants actually carry it falls too, roughly in proportion to")
    log("    s_P: a smaller risk-bearing base raises required returns and shortens duration.")
    log("  - Basak-Cuoco at fixed r: the premium rises to v(1+rho)/(2 s_P tau), multiples fall and valuation")
    log("    divergence needs a larger shared error (e_max rises). With an endogenous safe rate (step 2),")
    log("    non-participants' bond demand would lower r instead, working against this.")
    log("  - Excluded workers carry their displacement risk unhedged: Delta (1-theta)^2 eta^2 per year")
    log("    (36 bp at eta = 0.3, 144 bp at eta = 0.6 with theta = 0), plus forgone equity exposure.")
    out = OUT_DIR / "partial_participation.txt"
    out.write_text("\n".join(LINES) + "\n")
    print(f"\nWritten: {out}")


if __name__ == "__main__":
    main()
