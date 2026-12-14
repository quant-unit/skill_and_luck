"""How tight would a ceiling on the Sharpe ratio of the GOP be if covariances were known?

Part (a): 95% ceilings when premia are constant, covariances are known and the number of sources N is given.
Part (b): share of the squared Sharpe ratio left in the average premium of a window if premia drift.
Simulation only, no data. Used in LOG.md, entry 16. Run: python3 code/gop/check_ceiling.py
"""
import numpy as np
rng=np.random.default_rng(1)
# (a) If covariances were known and premia constant: how far must / does a 95% ceiling lie above S?
# Q=|Y_T|^2/T ~ noncentral chi2(N, S^2 T); exact ceiling = largest S with P(Q' <= Q) >= 5%
def ceiling(Q,N,T):
    z=rng.standard_normal((20000,)); c=rng.chisquare(N-1,20000)
    lo,hi=0.,60.
    for _ in range(50):
        m=(lo+hi)/2; ok=np.mean((z+m*np.sqrt(T))**2+c<=Q)>=.05
        lo,hi=(m,hi) if ok else (lo,m)
    return lo
for S,N,T in [(7.4,5000,63),(5.0,5000,63),(2.0,3000,63),(0.0,3000,63),(0.5,3000,100)]:
    Q=(rng.standard_normal(400)+S*np.sqrt(T))**2+rng.chisquare(N-1,400)
    c=[ceiling(q,N,T) for q in Q[:60]]
    print(f"known covariances, S={S}, N={N}, T={T}: median 95% ceiling on S = {np.median(c):.2f}")
# (b) share of S^2 left in the average premium of a window if premia drift (OU), no competition
for hl in (5,10,20):
    k=np.log(2)/hl
    f=lambda T:2/(k*T)*(1-(1-np.exp(-k*T))/(k*T))
    print(f"half-life {hl}: share of S^2 in 20-year mean {f(20):.2f}, in 63-year mean {f(63):.2f}")
