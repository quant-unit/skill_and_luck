"""False-alarm rate of test_learning_cost.py: how often does it reject the formula
when the formula is true? Simulated data only, NumPy only, about seven minutes.

Run once before the download of the real data; the result is quoted in
prereg_learning_cost.md. Bands are simulated on a grid of S and interpolated at the S
that each simulated world would have estimated, as in the real test.
"""
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import test_learning_cost as c

rec, orig = [], c.s2_unbiased


def spy(R):
    rec.append(orig(R))
    return rec[-1]


print("False alarms when the formula is true (target 0.83% per gap, 1.67% for either)")
q = [c.LEVEL / 2, 1 - c.LEVEL / 2]
for N, use in ((25, c.WINDOWS), (49, c.WINDOWS[1:])):
    grid = np.array([0, .5, 1, 1.5, 2, 2.5])
    bands = []
    for g in grid:
        sim, _ = c.simulate(g * g / 12, N, 1204, 480, use, 600, seed=21)
        bands.append([*np.quantile(sim[:, 0], q), *np.quantile(sim[:, 1], q)])
    bands = np.array(bands)
    for s in (1.0, 1.5, 2.0):
        c.s2_unbiased = spy
        rec.clear()
        sim, _ = c.simulate(s * s / 12, N, 1204, 480, use, 600, seed=77)
        c.s2_unbiased = orig
        e = np.sqrt(12 * np.array(rec))
        b = [np.interp(e, grid, bands[:, j]) for j in range(4)]
        lev = (sim[:, 0] < b[0]) | (sim[:, 0] > b[1])
        length = (sim[:, 1] < b[2]) | (sim[:, 1] > b[3])
        print(f"   N={N}, true S={s}: level {lev.mean():.2%}, length {length.mean():.2%}, "
              f"either {(lev | length).mean():.2%}", flush=True)
