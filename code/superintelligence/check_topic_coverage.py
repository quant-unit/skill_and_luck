#!/usr/bin/env python3
"""
Selective AI queries, disagreement and accuracy (Huang, Shao, Song, Wang & Xue 2026 full read,
2026-12-19, LOG entry 27; not in the tex).

Huang et al. find that during conversations with a generative-AI assistant, the dispersion of users'
expressed beliefs about a firm falls within a topic but rises across topics, so total dispersion rises,
while the AI's answers are informative. Users persist with the topics they started on.

Model (rational Bayesian, no behavioural bias). Firm value v = sum_d theta_d over D topics, theta_d ~ N(0, s2)
iid. User j's prior mean on theta_d is eta_jd ~ N(0, sig_eta2) iid (heterogeneous opinions). A user who asks
the AI about topic d receives y_j = theta_d + a_d + eps_j: a_d ~ N(0, sig_a2) is the AI's error on that topic,
common to every user (one model), eps_j ~ N(0, sig_eps2) is response noise. The posterior mean on theta_d is
(1 - w) eta_jd + w y_j with w = s2 / (s2 + sig_a2 + sig_eps2). Each user asks about a random fraction f of
the topics (coverage); the others keep the prior mean.

User j's forecast error e_j = m_j - v. In the monograph's notation (prop:phase): e_H = mean error of these
(legacy) users, V_H = cross-user dispersion of e_j, mean squared error = V_H + e_H^2 (identity used in
sec4_portfolio.tex). Closed forms per topic (large number of users), summed over the D topics:
  V_H(f)   = D [ sig_eta2 - f (w(2-w) sig_eta2 - w^2 sig_eps2) + f(1-f) w^2 (s2 + sig_a2) ]
  e_H^2(f) = D [ (1 - f w)^2 s2 + f^2 w^2 sig_a2 ]
  MSE(f)   = D [ sig_eta2 + s2 - f (w(2-w) sig_eta2 + w s2) ]
So accuracy and the consensus error improve monotonically in coverage, while dispersion has a term
f(1-f) w^2 (s2 + sig_a2) from users learning different things: it is hump-shaped if s2 > (2 - w) sig_eta2
(slope at f = 0). At f = 1 (the system forms the whole forecast) the hump term vanishes: alignment.
The common share of users' errors, rho = e_H^2 / MSE, first falls (selective learning decorrelates errors)
and then rises (everyone absorbs the same answers, including a_d).

The paper's own measures are beliefs about the topic asked (tone of the prompt): within-topic dispersion
sig_eta2 -> (1-w)^2 sig_eta2 + w^2 sig_eps2; between-topic dispersion 0 -> (1 - 1/D) w^2 (s2 + sig_a2).

Output: data/superintelligence/results/topic_coverage.txt
NumPy only. Fixed seed.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
OUT_DIR = ROOT / "data" / "superintelligence" / "results"
LINES: list[str] = []

D = 15            # topics (the paper's 15 categories)
S2 = 1.0          # variance of each topic's value component
SIG_ETA2 = 0.3    # dispersion of users' prior opinions per topic
SIG_A2 = 0.2      # AI's common error per topic (one model)
SIG_EPS2 = 0.3    # response noise per answer
W = S2 / (S2 + SIG_A2 + SIG_EPS2)


def log(msg: str = "") -> None:
    LINES.append(msg)
    print(msg)


def closed(f, s2=S2, se=SIG_ETA2, sa=SIG_A2, sn=SIG_EPS2, d=D):
    w = s2 / (s2 + sa + sn)
    vh = d * (se - f * (w * (2 - w) * se - w ** 2 * sn) + f * (1 - f) * w ** 2 * (s2 + sa))
    eh = d * ((1 - f * w) ** 2 * s2 + f ** 2 * w ** 2 * sa)
    mse = d * (se + s2 - f * (w * (2 - w) * se + w * s2))
    return vh, eh, mse


def simulate(rng, f, n_users=400, n_firms=6000):
    """Monte Carlo over firms: per firm draw theta, a; users draw priors, coverage, noise.
    Returns means and standard errors of V_H, e_H^2 and MSE across firms."""
    out = np.empty((n_firms, 3))
    for i in range(n_firms):
        theta = rng.normal(0, np.sqrt(S2), D)
        a = rng.normal(0, np.sqrt(SIG_A2), D)
        eta = rng.normal(0, np.sqrt(SIG_ETA2), (n_users, D))
        ask = rng.random((n_users, D)) < f
        y = theta + a + rng.normal(0, np.sqrt(SIG_EPS2), (n_users, D))
        post = np.where(ask, (1 - W) * eta + W * y, eta)
        e = post.sum(1) - theta.sum()
        out[i] = e.var(), e.mean() ** 2, (e ** 2).mean()
    return out.mean(0), out.std(0) / np.sqrt(n_firms)


def topic_measures(rng, n_per_topic=400, n_firms=400):
    """The paper's measures: beliefs about the topic asked, before (prior) and after one answer."""
    w1 = b1 = w2 = b2 = 0.0
    for _ in range(n_firms):
        theta = rng.normal(0, np.sqrt(S2), D)
        a = rng.normal(0, np.sqrt(SIG_A2), D)
        eta = rng.normal(0, np.sqrt(SIG_ETA2), (n_per_topic, D))
        y = theta + a + rng.normal(0, np.sqrt(SIG_EPS2), (n_per_topic, D))
        post = (1 - W) * eta + W * y
        for r, x in ((1, eta), (2, post)):
            within = x.var(0).mean()
            between = x.mean(0).var()
            if r == 1:
                w1 += within; b1 += between
            else:
                w2 += within; b2 += between
    k = n_firms
    return w1 / k, b1 / k, w2 / k, b2 / k


def main() -> None:
    rng = np.random.default_rng(27)
    log("Selective AI queries: disagreement versus accuracy")
    log("=" * 88)
    log(f"D = {D} topics; s2 = {S2}, prior opinion dispersion {SIG_ETA2}, common AI error {SIG_A2}, "
        f"response noise {SIG_EPS2}; weight on the answer w = {W:.3f}.")
    log("")

    log("Checks")
    for f in (0.0, 0.3, 0.7, 1.0):
        c, (m, se) = closed(f), simulate(rng, f)
        log(f"  f = {f:.1f}: closed form V_H {c[0]:6.3f}, e_H^2 {c[1]:6.3f}, MSE {c[2]:6.3f} | "
            f"simulation {m[0]:6.3f}, {m[1]:6.3f}, {m[2]:6.3f} (s.e. {se[1]:.2f} for e_H^2)")
        # finite users add V_H/n_users to the simulated e_H^2 and MSE; allow 4 s.e. plus that bias
        assert all(abs(x - y) < 4 * s + 0.02 for x, y, s in zip(c, m, se))
        assert abs(c[0] + c[1] - c[2]) < 1e-9
    log("  V_H + e_H^2 = MSE holds in every case.")
    wt = topic_measures(rng)
    wt_cf = (SIG_ETA2, 0.0, (1 - W) ** 2 * SIG_ETA2 + W ** 2 * SIG_EPS2, (1 - 1 / D) * W ** 2 * (S2 + SIG_A2))
    log(f"  Paper's measures (beliefs about the topic asked), simulation vs closed form:")
    log(f"    within-topic  before {wt[0]:.3f} ({wt_cf[0]:.3f}), after {wt[2]:.3f} ({wt_cf[2]:.3f})")
    log(f"    between-topic before {wt[1]:.3f} ({wt_cf[1]:.3f} plus sampling), after {wt[3]:.3f} ({wt_cf[3]:.3f})")
    assert abs(wt[0] - wt_cf[0]) < 0.01 and abs(wt[2] - wt_cf[2]) < 0.01 and abs(wt[3] - wt_cf[3]) < 0.05
    log("")

    log("A. Coverage f (share of topics a user has the AI answer), values summed over topics")
    log(f"  {'f':>5s} {'V_H (dispersion)':>17s} {'e_H^2 (consensus)':>18s} {'MSE':>8s} {'rho = e_H^2/MSE':>16s}")
    for f in (0.0, 0.1, 0.25, 0.5, 0.75, 0.9, 1.0):
        vh, eh, mse = closed(f)
        log(f"  {f:5.2f} {vh:17.3f} {eh:18.3f} {mse:8.3f} {eh / mse:16.3f}")
    fs = np.linspace(0, 1, 1001)
    vhs = np.array([closed(f)[0] for f in fs])
    log(f"  Dispersion peaks at f = {fs[vhs.argmax()]:.2f} ({vhs.max() / vhs[0] - 1:+.0%} relative to f = 0); "
        f"at f = 1 it is {vhs[-1] / vhs[0] - 1:+.0%}.")
    log(f"  Hump condition s2 > (2 - w) sig_eta2: {S2} > {(2 - W) * SIG_ETA2:.3f}.")
    log("")

    log("B. When does dispersion rise at low coverage? Slope of V_H at f = 0, per topic")
    log("  " + f"{'sig_eta2':>9s} | " + " ".join(f"s2 = {s:<4.2f}" for s in (0.25, 0.5, 1.0, 2.0)))
    for se in (0.1, 0.3, 0.6, 1.0):
        row = []
        for s2 in (0.25, 0.5, 1.0, 2.0):
            w = s2 / (s2 + SIG_A2 + SIG_EPS2)
            row.append(-(w * (2 - w) * se - w ** 2 * SIG_EPS2) + w ** 2 * (s2 + SIG_A2))
        log("  " + f"{se:9.2f} | " + " ".join(f"{v:+9.3f}" for v in row))
    log("  Positive where topics differ more in value (s2) than users' opinions do (sig_eta2).")
    log("")

    log("C. Welfare accounting (eq:loss with z_Sigma = 0, Shat = Sigma): disagreement + common error")
    log("   = (tau/2) x mean MSE, so rising disagreement with falling consensus error need not raise the loss.")
    vh0, eh0, m0 = closed(0.0)
    vh5, eh5, m5 = closed(0.5)
    log(f"  f = 0 -> 0.5: disagreement term {vh0:.2f} -> {vh5:.2f}, common error {eh0:.2f} -> {eh5:.2f}, "
        f"total {m0:.2f} -> {m5:.2f}")
    log("")
    log("Reading")
    log("  - The paper's pattern (within-topic convergence, between-topic divergence, informative answers,")
    log("    more trading) follows from partial, heterogeneous coverage alone. Topic persistence keeps coverage")
    log("    partial; it is not needed for the sign.")
    log("  - Accuracy and the consensus error improve monotonically; disagreement and the common share rho are")
    log("    non-monotone. Alignment (e_j - e_bar -> 0) is the f = 1 limit, where the system forms the whole")
    log("    forecast; the transition with human-directed queries can raise disagreement and volume.")
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    out = OUT_DIR / "topic_coverage.txt"
    out.write_text("\n".join(LINES) + "\n")
    print(f"\nWritten: {out}")


if __name__ == "__main__":
    main()
