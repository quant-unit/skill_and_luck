"""How much does the row "Shrinkage 10 VW Ind. (lev.)" of Table B.2 depend on the leverage rule?

The original code was not saved and the printed numbers (end 0.8, max 5.0, never refuted)
could not be reproduced. This script runs the rule as described in the paper and eleven other
readings of it. Exploratory: twelve tries are themselves hindsight, so a refutation by one of
them would need a peak of 12 x 20 = 240, which none reaches. Output:
data/gop/results/industry_shrinkage_variants.txt. See entry 7 in code/gop/LOG.md.
"""
import math
import pathlib
import sys

import numpy as np

here = pathlib.Path(__file__).resolve()
sys.path.insert(0, str(here.parent))
import check_gop_identification as c

raw = str(here.parents[2] / "data" / "gop" / "raw")
P=c.parse_kf_table; F=c.fetch_or_load
d,m=P(F(raw,"FF3_monthly"),6); RF=m[:,3]; mk=m[:,0]/(1+RF); lm=np.cumsum(np.log(1+mk))
_,i10=P(F(raw,"Ind10_monthly"),6,"Average Value Weighted Returns -- Monthly")
r=(i10-RF[:,None])/(1+RF)[:,None]; N=10
def weights(lo=False,cap=1.5,vcap=.4,gross=None,net=None,prior_rho=0.0,shrink=.9,half=1.0):
    T=len(r); s=np.zeros(N); sd=.18
    S=3*sd**2*((1-prior_rho)*np.eye(N)+prior_rho); W=np.zeros((5,T,N))
    for t in range(T):
        y=t/12; C=S/(3+y); C=shrink*C+(1-shrink)*np.diag(np.diag(C))
        x=np.zeros(N) if t==0 else np.linalg.solve(C,s)
        for k,g in enumerate(c.S_GRID):
            w=half*np.clip(x/(y+N/g**2),0 if lo else -cap,cap)
            if gross and np.abs(w).sum()>gross: w*=gross/np.abs(w).sum()
            v=math.sqrt(w@C@w)
            if v>vcap: w*=vcap/v
            W[k,t]=w
        s+=r[t]; S+=np.outer(r[t],r[t])
    return W
z=dict(is_ls=np.zeros(N,bool),int_turn=np.zeros(N))
print("printed in the paper: end 0.8, max 5.0 at 193205, never refuted (no costs)")
for nm,kw in [("as described: |w|<=1.5, vol<=40%",{}),("weights >= 0, each <=1.5, vol<=40%",dict(lo=True)),
  ("weights >= 0, sum <=1.5",dict(lo=True,gross=1.5)),("weights >= 0, sum <=2",dict(lo=True,gross=2)),("weights >= 0, sum <=2.5",dict(lo=True,gross=2.5)),
  ("gross <=1.5",dict(gross=1.5)),("gross <=2.5",dict(gross=2.5)),("vol<=60%, |w|<=2.5",dict(cap=2.5,vcap=.6)),("vol<=25%",dict(vcap=.25)),
  ("prior correlation 0.6",dict(prior_rho=.6)),("no covariance shrinkage",dict(shrink=1.0)),("covariance shrunk by half",dict(shrink=.5))]:
    W=weights(**kw); o=[]
    for cc,sp in ((0,0),(.001,.005)):
        x=c.shrinkage_wealth(r,W,0,cc,sp,**z)-lm; h=np.where(x>=math.log(20*(1+cc)/(1-cc)))[0]; k=int(np.argmax(x))
        o.append(f"end {math.exp(x[-1]):6.1f} max {math.exp(x[k]):6.1f} at {d[k]} refuted {d[h[0]] if len(h) else 'never':>6}")
    print(f"  {nm:36s} no costs: {o[0]} | 10/50bp: {o[1]}")
