#!/usr/bin/env python3
"""
From Goel, Jagadeesan, Kearns, Pi & Roth (2026), "The AI Efficient Market Hypothesis" (arXiv 2612.11677),
to the common-error share rho of prop:diversity (full read 2026-12-18, LOG entry 24; not in the tex).

Goel et al. report a groupwise statistic that Kim et al. do not: on MMLU (14,038 questions, HELM responses,
January 2025 market) the eight most accurate models, with error rates 15.2, 15.1, 15.1, 15.0, 13.6, 13.2,
12.8 and 12.4%, jointly miss ("error spread", union of errors) only 30.1% of the questions, against 70.2%
if their errors were independent (Fig. 7; Prop. C.1). Unparseable answers count as errors.

Mapping. The latent-Gaussian model of check_kim_mapping.py: model k scores option j as
    x_kj = d_k 1{j correct} + sqrt(rho) c_j + sqrt(1 - rho) u_kj,   all N(0, 1), K = 4,
and answers argmax_j x_kj. d_k is set so that model k's accuracy matches (accuracy depends on d_k only);
rho, the correlation of option-level errors across models, is the analogue of c_Sigma/(c_Sigma + psi_Sigma).
rho is chosen so that the simulated union of errors equals 30.1%.

Shared difficulty. The union is also small if some questions are hard for every model, even when the
directions of their errors are independent: x_kj = (d_k + s_d z_q) 1{j correct} + ..., z_q ~ N(0, 1)
common to all models. Shared difficulty is a common *scale* of errors (heteroskedasticity across
questions), not a common direction; pooling still cancels the idiosyncratic part, so it is not c in
prop:diversity. The union alone cannot separate s_d from rho. Panel D therefore fits rho to the union for
each s_d and uses the unanimous-correction counts, which need two models to pick the same answer, to
discriminate.

Label errors. If a share m of MMLU questions has a wrong key, accurate models all "err" there. That is a
shared error of the benchmark, not of the models. Adjustment: remove m from every error rate and from the
union, p_k' = (p_k - m)/(1 - m), U' = (U - m)/(1 - m), and invert again.

Out-of-sample check. Goel et al.'s best unanimous correction in the same market uses Claude 3.5 Sonnet
(Oct 2024, 12.4%) as default and DeepSeek V3 (13.2%) and Gemini 1.5 Pro 002 (13.6%) as panel: it overrides
707 of 14,038 answers, 394 to correct, 236 to wrong, 77 wrong to wrong; net gain 158 questions (1.13 pp).
With two panelists, unanimous correction equals plurality voting with ties to the default. The latent
model at the calibrated rho predicts these counts for a triple with those accuracies (the paper's triple
was chosen in hindsight, so its gain is, if anything, above that of a typical triple).

Output: data/superintelligence/results/goel_union.txt
NumPy only. Monte Carlo with a fixed seed and common random numbers across rho.
"""

from __future__ import annotations

import math
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
OUT_DIR = ROOT / "data" / "superintelligence" / "results"
LINES: list[str] = []

ERR8 = np.array([15.2, 15.1, 15.1, 15.0, 13.6, 13.2, 12.8, 12.4]) / 100.0
NAMES8 = ["GPT-4o May 24", "Llama 3.1 405B", "GPT-4o Aug 24", "Claude 3 Opus",
          "Gemini 1.5 Pro 002", "DeepSeek V3", "Sonnet Jun 24", "Sonnet Oct 24"]
UNION_OBS = 0.301
N_BENCH = 14_038
UC_OBS = {"override": 707, "fix": 394, "break": 236, "wrong_to_wrong": 77}
TRIPLE = (7, 5, 4)  # default Sonnet Oct 24, panel DeepSeek V3 and Gemini 1.5 Pro 002
K = 4
N_Q = 200_000


def log(msg: str = "") -> None:
    LINES.append(msg)
    print(msg)


_ZG = np.linspace(-10.0, 14.0, 12001)
_PHIK = (0.5 * (1.0 + np.vectorize(math.erf)(_ZG / math.sqrt(2.0)))) ** (K - 1)


def acc_exact(d: float) -> float:
    """P(N(d,1) > max of K-1 iid N(0,1)) by quadrature."""
    f = np.exp(-0.5 * (_ZG - d) ** 2) / math.sqrt(2 * math.pi) * _PHIK
    return float(np.sum((f[1:] + f[:-1]) * np.diff(_ZG)) / 2.0)


_DG = np.linspace(-8.0, 12.0, 4001)
_ACC = np.array([acc_exact(d) for d in _DG])
_GH_X, _GH_W = np.polynomial.hermite_e.hermegauss(60)
_GH_W = _GH_W / _GH_W.sum()


def acc_het(d: float, s_d: float) -> float:
    """Accuracy with shared difficulty: E_z[acc_exact(d + s_d z)]."""
    return float(np.dot(_GH_W, np.interp(d + s_d * _GH_X, _DG, _ACC)))


def d_for_acc(acc: float, s_d: float = 0.0) -> float:
    lo, hi = -2.0, 10.0
    for _ in range(50):
        mid = 0.5 * (lo + hi)
        if acc_het(mid, s_d) < acc:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


class Bench:
    """Common random numbers: one common shock per question-option, one idiosyncratic shock per model."""

    def __init__(self, n_models: int, n: int, seed: int):
        rng = np.random.default_rng(seed)
        self.c = rng.standard_normal((n, K))
        self.u = rng.standard_normal((n_models, n, K))
        self.z = rng.standard_normal(n)

    def answers(self, rho: float, d: np.ndarray, idx=None, s_d: float = 0.0) -> np.ndarray:
        idx = range(len(d)) if idx is None else idx
        s, t = math.sqrt(rho), math.sqrt(1.0 - rho)
        out = []
        for k in idx:
            x = s * self.c + t * self.u[k]
            x[:, 0] += d[k] + s_d * self.z
            out.append(x.argmax(1))
        return np.array(out)


BENCH = Bench(len(ERR8), N_Q, 24)


def stats(rho: float, err: np.ndarray, s_d: float = 0.0) -> dict:
    d = np.array([d_for_acc(1.0 - e, s_d) for e in err])
    a = BENCH.answers(rho, d, s_d=s_d)
    wrong = a != 0
    out = {"union": wrong.any(0).mean(), "inter": wrong.all(0).mean(), "err": wrong.mean(1)}
    # pairwise: error-event correlation and agreement when both wrong
    cors, agr = [], []
    for i in range(len(err)):
        for j in range(i + 1, len(err)):
            cors.append(np.corrcoef(wrong[i], wrong[j])[0, 1])
            bw = wrong[i] & wrong[j]
            agr.append((a[i][bw] == a[j][bw]).mean())
    out["phi"] = float(np.mean(cors))
    out["agree"] = float(np.mean(agr))
    return out


def union_at(rho: float, err: np.ndarray, s_d: float = 0.0) -> float:
    d = np.array([d_for_acc(1.0 - e, s_d) for e in err])
    return float((BENCH.answers(rho, d, s_d=s_d) != 0).any(0).mean())


def invert_union(target: float, err: np.ndarray, s_d: float = 0.0) -> float:
    """rho matching the union; nan if even rho = 0 gives a union at or below the target."""
    if union_at(0.0, err, s_d) <= target:
        return float("nan")
    lo, hi = 0.0, 0.995
    for _ in range(22):
        mid = 0.5 * (lo + hi)
        if union_at(mid, err, s_d) > target:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def uc_counts(rho: float, err: np.ndarray, s_d: float = 0.0) -> dict:
    """Unanimous correction on TRIPLE (default first), scaled to the 14,038 MMLU questions."""
    d = np.array([d_for_acc(1.0 - e, s_d) for e in err])
    a0, a1, a2 = BENCH.answers(rho, d, TRIPLE, s_d=s_d)
    over = (a1 == a2) & (a1 != a0)
    fix = over & (a1 == 0)
    brk = over & (a0 == 0)
    ww = over & (a0 != 0) & (a1 != 0)
    s = N_BENCH / len(a0)
    return {"override": over.sum() * s, "fix": fix.sum() * s, "break": brk.sum() * s,
            "wrong_to_wrong": ww.sum() * s, "gain": (fix.sum() - brk.sum()) * s}


def checks() -> None:
    log("Checks")
    indep = 1.0 - np.prod(1.0 - ERR8)
    assert abs(indep - 0.702) < 0.0005
    st0 = stats(0.0, ERR8)
    assert np.all(np.abs(st0["err"] - ERR8) < 0.003)
    assert abs(st0["union"] - indep) < 0.003 and abs(st0["phi"]) < 0.01
    st1 = stats(0.995, ERR8)
    assert st1["union"] < 0.20 and st1["agree"] > 0.95
    for s_d in (0.5, 1.5):
        d = np.array([d_for_acc(1.0 - e, s_d) for e in ERR8])
        a = BENCH.answers(0.3, d, s_d=s_d)
        assert np.all(np.abs((a != 0).mean(1) - ERR8) < 0.003)
    us = [union_at(r, ERR8) for r in np.linspace(0.0, 0.95, 12)]
    assert all(b < a for a, b in zip(us, us[1:]))
    # unanimous correction with two panelists = plurality with ties to the default
    d = np.array([d_for_acc(1.0 - e) for e in ERR8])
    a0, a1, a2 = BENCH.answers(0.5, d, TRIPLE)
    uc = np.where((a1 == a2) & (a1 != a0), a1, a0)
    votes = np.stack([(np.stack([a0, a1, a2]) == j).sum(0) for j in range(K)], 1)
    top = votes.max(1)
    plur = np.where(votes[np.arange(len(a0)), a0] == top, a0, votes.argmax(1))
    assert np.array_equal(uc, plur)
    log("  independence baseline 1 - prod(1 - p_k) = 70.2% (paper: 70.2%); rho = 0 reproduces each error rate,")
    log("  the independent union and zero error-event correlation; with shared difficulty the calibrated d_k")
    log("  still reproduce each error rate; the union falls monotonically in rho;")
    log("  unanimous correction on three models = plurality vote with ties to the default.")
    log("")


def main() -> None:
    log("Goel et al. (2026): common-error share implied by the union of errors of the top eight models")
    log("=" * 96)
    log("MMLU, January 2025 market; error rates " + ", ".join(f"{100 * e:.1f}" for e in ERR8) + "%;")
    log(f"observed union {100 * UNION_OBS:.1f}%, independent union {100 * (1 - np.prod(1 - ERR8)):.1f}%. Latent-Gaussian model, K = 4.")
    log("")
    checks()

    log("A. Union of errors at given rho (no label errors)")
    log(f"  {'rho':>5s} {'union':>7s} {'all wrong':>10s} {'error-event corr':>17s} {'agree | both wrong':>19s}")
    for rho in (0.0, 0.2, 0.35, 0.5, 0.65, 0.8, 0.9):
        st = stats(rho, ERR8)
        log(f"  {rho:5.2f} {100 * st['union']:6.1f}% {100 * st['inter']:9.1f}% {st['phi']:17.3f} {st['agree']:19.3f}")
    log("")

    log("B. Implied rho, with a share m of mislabelled questions on which all eight models err")
    log(f"  {'m':>5s} {'target union':>13s} {'implied rho':>12s} {'error-event corr':>17s} {'agree | both wrong':>19s}")
    implied = {}
    for m in (0.0, 0.02, 0.04, 0.06):
        err = (ERR8 - m) / (1 - m)
        tgt = (UNION_OBS - m) / (1 - m)
        rho = invert_union(tgt, err)
        st = stats(rho, err)
        implied[m] = rho
        log(f"  {m:5.2f} {100 * tgt:12.1f}% {rho:12.3f} {st['phi']:17.3f} {st['agree']:19.3f}")
    log("")

    log("C. Out-of-sample: unanimous correction, default Sonnet Oct 24, panel DeepSeek V3 + Gemini 1.5 Pro 002")
    log("   (counts per 14,038 questions; observed in Goel et al. Section 6.2)")
    log(f"  {'':>22s} {'overrides':>10s} {'to correct':>11s} {'to wrong':>9s} {'wrong->wrong':>13s} {'net gain':>9s}")
    log(f"  {'observed':>22s} {UC_OBS['override']:10d} {UC_OBS['fix']:11d} {UC_OBS['break']:9d} "
        f"{UC_OBS['wrong_to_wrong']:13d} {UC_OBS['fix'] - UC_OBS['break']:9d}")
    for label, rho, m in (("rho = 0.20 (tex)", 0.20, 0.0), ("rho = 0.50 (draft)", 0.50, 0.0),
                          (f"implied, m = 0", implied[0.0], 0.0), (f"implied, m = 0.04", implied[0.04], 0.04)):
        err = (ERR8 - m) / (1 - m)
        u = uc_counts(rho, err)
        sc = 1 - m  # questions outside the mislabelled share
        log(f"  {label:>22s} {u['override'] * sc:10.0f} {u['fix'] * sc:11.0f} {u['break'] * sc:9.0f} "
            f"{u['wrong_to_wrong'] * sc:13.0f} {u['gain'] * sc:9.0f}")
    log("  (with m > 0 the counts are for the correctly labelled questions; on mislabelled ones all three err,")
    log("   so no override changes the score there)")
    log("")

    log("D. Shared difficulty s_d: rho fitted to the union for each s_d, then the unanimous-correction counts")
    log("   (no label errors; observed: 707 overrides, 394 to correct, 236 to wrong, 77 wrong->wrong, gain 158)")
    log(f"  {'s_d':>5s} {'rho':>6s} {'event corr':>11s} {'agree|bw':>9s} {'overrides':>10s} {'to correct':>11s} "
        f"{'to wrong':>9s} {'w->w':>6s} {'gain':>6s}")
    fits = []
    for s_d in (0.0, 0.5, 1.0, 1.5, 2.0, 2.5):
        rho = invert_union(UNION_OBS, ERR8, s_d)
        if math.isnan(rho):
            log(f"  {s_d:5.2f}   (union below 30.1% even at rho = 0)")
            continue
        st = stats(rho, ERR8, s_d)
        u = uc_counts(rho, ERR8, s_d)
        fits.append((s_d, rho, u))
        log(f"  {s_d:5.2f} {rho:6.3f} {st['phi']:11.3f} {st['agree']:9.3f} {u['override']:10.0f} {u['fix']:11.0f} "
            f"{u['break']:9.0f} {u['wrong_to_wrong']:6.0f} {u['gain']:6.0f}")
    log("")
    log("E. Fit of (s_d, m), rho from the union: chi2 = sum (obs - pred)^2/obs over to-correct, to-wrong and")
    log("   wrong->wrong overrides (Poisson variances); chi2_nf leaves out to-correct, which hindsight selection")
    log("   of the triple pushes up. Counts per 14,038 questions.")
    log(f"  {'m':>5s} {'s_d':>5s} {'rho':>6s} {'to correct':>11s} {'to wrong':>9s} {'w->w':>6s} {'chi2':>7s} {'chi2_nf':>8s}")
    obs = np.array([UC_OBS["fix"], UC_OBS["break"], UC_OBS["wrong_to_wrong"]], float)
    grid = []
    for m in (0.0, 0.02, 0.04):
        err, tgt = (ERR8 - m) / (1 - m), (UNION_OBS - m) / (1 - m)
        for s_d in (0.0, 0.25, 0.5, 0.75, 1.0, 1.25, 1.5, 2.0):
            rho = invert_union(tgt, err, s_d)
            if math.isnan(rho):
                continue
            u = uc_counts(rho, err, s_d)
            pred = (1 - m) * np.array([u["fix"], u["break"], u["wrong_to_wrong"]])
            c2 = float(np.sum((obs - pred) ** 2 / obs))
            c2nf = float(np.sum((obs[1:] - pred[1:]) ** 2 / obs[1:]))
            grid.append((m, s_d, rho, c2, c2nf))
            log(f"  {m:5.2f} {s_d:5.2f} {rho:6.3f} {pred[0]:11.0f} {pred[1]:9.0f} {pred[2]:6.0f} {c2:7.2f} {c2nf:8.2f}")
    log(f"  observed               {obs[0]:11.0f} {obs[1]:9.0f} {obs[2]:6.0f}")
    for k, name in ((3, "chi2"), (4, "chi2_nf")):
        best = min(g[k] for g in grid)
        ok = [g for g in grid if g[k] <= best + 2.3]
        b = min(grid, key=lambda g: g[k])
        log(f"  {name}: best m = {b[0]:.2f}, s_d = {b[1]:.2f}, rho = {b[2]:.2f}; rho over the grid points within "
            f"{name}_min + 2.3: {min(g[2] for g in ok):.2f} to {max(g[2] for g in ok):.2f}")
    log("")
    log("Reading")
    log("  - The union of errors alone does not identify rho: shared question difficulty can produce the same")
    log("    concentration with rho anywhere from about 0.2 to 0.86 (panel D).")
    log("  - The composition of the unanimous-correction overrides does: wrong->wrong overrides need both")
    log("    panelists to pick the same wrong answer. Fitting it gives the rho range in panel E, well above")
    log("    the 0.2 in the tex and above the 0.5 drafted for prop:diversity; rho = 0.2 or 0.5 with no")
    log("    shared difficulty would predict an ensemble gain four to six times the observed one (panel C).")
    log("  - The eight models include two GPT-4o and two Claude 3.5 Sonnet versions, whose errors are likely")
    log("    more correlated; the triple that identifies rho is cross-provider. Everything rests on the")
    log("    latent-Gaussian model with one rho for all pairs.")
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    out = OUT_DIR / "goel_union.txt"
    out.write_text("\n".join(LINES) + "\n")
    print(f"\nWritten: {out}")


if __name__ == "__main__":
    main()
