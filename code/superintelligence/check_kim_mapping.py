#!/usr/bin/env python3
"""
From Kim, Garg, Peng & Garg (ICML 2025), "Correlated Errors in Large Language Models", to the common-error
share rho of prop:diversity (full read 2026-12-18, LOG entry 22; not in the tex).

Kim et al. measure, for each pair of models, the agreement rate when both are wrong on multiple-choice
questions (HELM: MMLU, 4 options, 71 models; HuggingFace: MMLU questions, mostly 10 options, 349 models)
and the Pearson correlation of residuals (model score - human score) on RESUMES (20 models).

Two ways to turn the agreement rate A into a common-error share:
  (1) Linear excess share (used in the first-pass notes): q = (A - A0)/(1 - A0), A0 = random baseline
      (1/3 on HELM, 0.127 on HuggingFace). Exact for a mixture model in which, with probability q, both
      models make "the same" error and otherwise pick wrong options independently and uniformly.
  (2) Latent-Gaussian share (the analogue of rho = c_Sigma/(c_Sigma + psi_Sigma)): model k scores option j
      as x_kj = d 1{j correct} + sqrt(rho) c_j + sqrt(1 - rho) u_kj, with c_j common to all models and
      u_kj idiosyncratic, all N(0, 1); the model answers argmax_j x_kj. rho is the correlation of the two
      models' option-level errors, exactly as in prop:diversity. Accuracy depends on d and K only.
On RESUMES the residual correlation is already a Pearson correlation of errors, i.e. rho directly
(an upper bound, because the single human label's noise is common to all residuals).

Paper numbers used (Table 1, Tables 2, 5, 8; text p. 4): mean agreement 0.600 (HELM), 0.423 (HuggingFace);
regression intercepts (pairs from different companies, and different architectures on HuggingFace, at
mean standardized covariates) 0.6018, 0.3984; RESUMES intercept 0.6534; accuracy coefficients
HELM 0.0549, 0.0544, interaction 0.0264; HuggingFace 0.0138, 0.0131, 0.0227 (per standard deviation).
Mean accuracies are not reported in the text, so the latent mapping is shown for a range of accuracies.

Output: data/superintelligence/results/kim_mapping.txt
NumPy only. Monte Carlo with a fixed seed and common random numbers across rho.
"""

from __future__ import annotations

import math
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
OUT_DIR = ROOT / "data" / "superintelligence" / "results"
LINES: list[str] = []

A0_HELM = 1.0 / 3.0
A0_HF = 0.127
# HuggingFace option mix: ">80% of questions have 10 choices" (fn. 2) and baseline sum p_k/(k-1) = 0.127.
# Proxy: K = 10 with weight p10 and K = 5 with 1 - p10, solved to hit 0.127 exactly.
P10 = (A0_HF - 0.25) / (1.0 / 9.0 - 0.25)
N_Q = 400_000


def log(msg: str = "") -> None:
    LINES.append(msg)
    print(msg)


def q_share(A: float, A0: float) -> float:
    return (A - A0) / (1.0 - A0)


class Latent:
    """Common random numbers for one option count K."""

    def __init__(self, K: int, n: int, seed: int):
        rng = np.random.default_rng(seed)
        self.K = K
        self.c = rng.standard_normal((n, K))
        self.u1 = rng.standard_normal((n, K))
        self.u2 = rng.standard_normal((n, K))

    def counts(self, rho: float, d: float) -> tuple[int, int, int, int]:
        """(questions, correct by model 1, both wrong, both wrong and same answer)."""
        mu = np.zeros(self.K)
        mu[0] = d
        s, t = math.sqrt(rho), math.sqrt(1.0 - rho)
        a1 = (mu + s * self.c + t * self.u1).argmax(1)
        a2 = (mu + s * self.c + t * self.u2).argmax(1)
        bw = (a1 != 0) & (a2 != 0)
        return len(a1), int((a1 == 0).sum()), int(bw.sum()), int((a1[bw] == a2[bw]).sum())


def acc_exact(K: int, d: float) -> float:
    """P(N(d,1) > max of K-1 iid N(0,1)) by quadrature."""
    z = np.linspace(-10.0, 12.0, 20001)
    phi = np.exp(-0.5 * (z - d) ** 2) / math.sqrt(2 * math.pi)
    Phi = 0.5 * (1.0 + np.vectorize(math.erf)(z / math.sqrt(2.0)))
    f = phi * Phi ** (K - 1)
    return float(np.sum((f[1:] + f[:-1]) * np.diff(z)) / 2.0)


LAT4 = Latent(4, N_Q, 11)
LAT10 = Latent(10, N_Q, 12)
LAT5 = Latent(5, N_Q, 13)


def agree_helm(rho: float, d: float) -> float:
    n, _, bw, same = LAT4.counts(rho, d)
    return same / bw


def agree_hf(rho: float, d: float) -> float:
    """Pooled over questions with the K-mix (agreements / both-wrong events, as in the paper)."""
    _, _, bw10, s10 = LAT10.counts(rho, d)
    _, _, bw5, s5 = LAT5.counts(rho, d)
    return (P10 * s10 + (1 - P10) * s5) / (P10 * bw10 + (1 - P10) * bw5)


def acc_hf(d: float) -> float:
    return P10 * acc_exact(10, d) + (1 - P10) * acc_exact(5, d)


def invert(f, target: float, d: float) -> float:
    lo, hi = 0.0, 0.999
    if f(lo, d) >= target:
        return 0.0
    for _ in range(40):
        mid = 0.5 * (lo + hi)
        if f(mid, d) < target:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def checks() -> None:
    log("Checks")
    for lat in (LAT4, LAT10, LAT5):
        n, _, bw, same = lat.counts(0.0, 1.0)
        assert abs(same / bw - 1.0 / (lat.K - 1)) < 0.004, (lat.K, same / bw)
        n, _, bw, same = lat.counts(0.999999, 1.0)
        assert same / bw > 0.995
        for d in (0.5, 1.5):
            n, cor, _, _ = lat.counts(0.3, d)
            assert abs(cor / n - acc_exact(lat.K, d)) < 0.004
    e1 = math.sqrt(0.4) * LAT4.c[:, 1] + math.sqrt(0.6) * LAT4.u1[:, 1]
    e2 = math.sqrt(0.4) * LAT4.c[:, 1] + math.sqrt(0.6) * LAT4.u2[:, 1]
    assert abs(np.corrcoef(e1, e2)[0, 1] - 0.4) < 0.005
    assert abs(P10 / 9 + (1 - P10) / 4 - A0_HF) < 1e-12 and P10 > 0.8
    vals = [agree_helm(r, 1.5) for r in np.linspace(0, 0.95, 20)]
    assert all(b > a for a, b in zip(vals, vals[1:]))
    log("  rho = 0 gives the random baselines 1/(K-1) and rho -> 1 gives agreement 1; simulated accuracy")
    log("  matches the quadrature formula and does not depend on rho; option-level error correlation = rho;")
    log(f"  HuggingFace K-mix proxy: {100 * P10:.1f}% of questions with 10 options, the rest with 5")
    log("  (baseline 0.127 exactly); agreement rises monotonically in rho.")
    log("")


def main() -> None:
    log("Kim et al. (2025): from agreement on errors to the common-error share rho of prop:diversity")
    log("=" * 96)
    checks()

    helm = dict(mean=0.600, icpt=0.6018, b1=0.0549, b2=0.0544, b12=0.0264)
    hf = dict(mean=0.423, icpt=0.3984, b1=0.0138, b2=0.0131, b12=0.0227)

    def at_sd(p, k):  # both models k standard deviations above mean accuracy, other covariates at intercept
        return p["icpt"] + (p["b1"] + p["b2"]) * k + p["b12"] * k * k

    log("A. Paper numbers and the first-pass linear excess share q = (A - A0)/(1 - A0)")
    log(f"  {'statistic':52s} {'A':>7s} {'q':>6s}")
    rows = [
        ("HELM mean agreement (all pairs)", helm["mean"], A0_HELM),
        ("HELM intercept (different companies, mean acc.)", helm["icpt"], A0_HELM),
        ("HELM, both models +1 sd accuracy (Table 5)", at_sd(helm, 1), A0_HELM),
        ("HELM, both models +2 sd accuracy (extrapolated)", at_sd(helm, 2), A0_HELM),
        ("HuggingFace mean agreement", hf["mean"], A0_HF),
        ("HuggingFace intercept (diff. company+arch., mean)", hf["icpt"], A0_HF),
        ("HuggingFace, both +1 sd accuracy (Table 2)", at_sd(hf, 1), A0_HF),
        ("HuggingFace, both +2 sd accuracy (extrapolated)", at_sd(hf, 2), A0_HF),
    ]
    for name, A, A0 in rows:
        log(f"  {name:52s} {A:7.3f} {q_share(A, A0):6.3f}")
    log("  RESUMES residual correlation, intercept (Table 8): 0.653 = rho directly (upper bound: common")
    log("  human-label noise). The paper reports no mean; Figure 9b's scale runs from 0.5 to 1.")
    log("")

    log("B. Latent-Gaussian model: agreement when both wrong, by rho and accuracy")
    rhos = (0.0, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8)
    ds = (1.0, 1.5, 2.0, 2.5)
    log("  HELM (K = 4)")
    log("  " + f"{'acc':>6s} " + " ".join(f"rho={r:.1f}" for r in rhos))
    for d in ds:
        log("  " + f"{acc_exact(4, d):6.2f} " + " ".join(f"{agree_helm(r, d):7.3f}" for r in rhos))
    log("  HuggingFace (K-mix)")
    log("  " + f"{'acc':>6s} " + " ".join(f"rho={r:.1f}" for r in rhos))
    for d in (0.5, 1.0, 1.5, 2.0):
        log("  " + f"{acc_hf(d):6.2f} " + " ".join(f"{agree_hf(r, d):7.3f}" for r in rhos))
    log("")

    log("C. Implied latent rho (inverting B), against the linear q")
    log(f"  {'statistic':52s} {'q':>6s}  implied rho at accuracy:")
    log(f"  {'HELM accuracies':52s} {'':6s}  " + "  ".join(f"{acc_exact(4, d):.2f}" for d in ds))
    for name, A, A0 in rows[:4]:
        imp = [invert(agree_helm, A, d) for d in ds]
        log(f"  {name:52s} {q_share(A, A0):6.3f}  " + "  ".join(f"{x:.2f}" for x in imp))
    dsh = (0.5, 1.0, 1.5, 2.0)
    log(f"  {'HuggingFace accuracies':52s} {'':6s}  " + "  ".join(f"{acc_hf(d):.2f}" for d in dsh))
    for name, A, A0 in rows[4:]:
        imp = [invert(agree_hf, A, d) for d in dsh]
        log(f"  {name:52s} {q_share(A, A0):6.3f}  " + "  ".join(f"{x:.2f}" for x in imp))
    log("")

    log("Reading")
    log("  - q is not a variance share: agreement on one of several wrong options is convex in rho. It")
    log("    understates the latent share by about 0.25 on HuggingFace (mostly 10 options); on HELM (4")
    log("    options) by up to 0.1 at moderate accuracy, and not at all at about 90% accuracy.")
    log("  - Read consistently as rho, the average cross-provider pair gives about 0.4-0.6: HELM 0.39-0.52")
    log("    (depending on accuracy), HuggingFace 0.51-0.62, RESUMES at most 0.65. HELM pairs one sd above")
    log("    mean accuracy give 0.62-0.75.")
    log("  - rho = 0.5 sits in the middle of the average-pair range and below the range for accurate pairs:")
    log("    a reasonable baseline, conservative for frontier models. The first-pass range 0.35-0.65 was")
    log("    about right, but its low end came from HuggingFace's linear q, which is the most biased.")
    log("  - Both mappings are model-based. Label errors in the benchmark (wrong 'correct' answers) inflate")
    log("    agreement on errors, more so for accurate models; the paper does not address this.")
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    out = OUT_DIR / "kim_mapping.txt"
    out.write_text("\n".join(LINES) + "\n")
    print(f"\nWritten: {out}")


if __name__ == "__main__":
    main()
