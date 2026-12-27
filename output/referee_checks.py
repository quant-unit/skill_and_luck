"""Independent spot checks for Beyond the Stochastic Discount Factor, dated 2026-12-27.

Run with Python 3 and NumPy. No file I/O. Table 2 uses the manuscript code's
seed, cash transfers, wealth floor, clipping, search interval and bisection.
The alternate runs change a single shock scale or hold the ceiling fixed.
"""
import math
import numpy as np


def simulate(flow_sd, compress):
    rng = np.random.default_rng(20261228)
    price, dividend, flow = 240.0, 1.0, 0.0
    rf = math.exp(0.02/12)
    total = price/(0.72*0.68 + 0.28*1.80)
    shares = (total*0.72*0.68/price, total*0.28*1.80/price)
    cash = (total*0.72 - shares[0]*price, total*0.28 - shares[1]*price)
    rows = []
    for _ in range(5000):
        d, f = rng.standard_normal(2)  # Keep both draws even with zero flow.
        dividend *= math.exp(0.04/12 + 0.06/math.sqrt(12)*d)
        flow = 0.88*flow + flow_sd*f
        passive = min(0.9, max(0.45, 0.68 + flow))

        def market(p):
            a, b = [max(1e-6, n*(p+dividend) + rf*c) for n, c in zip(shares, cash)]
            w = b/(a+b)
            cap = 3.0
            if compress and w < 0.25:
                cap = 0.35 + 2.65*max(0.0, (w-0.14)/(0.25-0.14))**2.2
            raw = 1.8 + 2.0*(240/(p/dividend)-1)
            active = min(cap, max(0, raw))
            return a*passive+b*active-p, a, b, active, w, raw >= cap-1e-9

        lo, hi = 36*dividend, 1200*dividend
        while market(lo)[0] < 0:
            lo *= 0.5
        while market(hi)[0] > 0:
            hi *= 1.5
        for _ in range(70):
            mid = (lo+hi)/2
            if market(mid)[0] > 0:
                lo = mid
            else:
                hi = mid
            if hi-lo < 1e-11*max(1.0, mid):
                break
        new = (lo+hi)/2
        residual, a, b, active, w, binding = market(new)
        assert abs(residual) < 1e-7*new
        rows.append((math.log((new+dividend)/price), w < 0.25, binding))
        shares = (a*passive/new, b*active/new)
        cash = (a-shares[0]*new + ((0.019/12)*(a+b) - (0.032/12)*a),
                b-shares[1]*new + ((0.0095/12)*(a+b) - (0.048/12)*b))
        price = new

    r, stress, bind = np.array(rows[200:]).T
    kurt = np.mean(((r-r.mean())/r.std())**4)-3
    ac = np.corrcoef(abs(r[:-1]), abs(r[1:]))[0, 1]
    print(f"flow={flow_sd:.3f} compress={compress!s:5} vol={r.std()*math.sqrt(12):.4%}"
          f" kurtosis={kurt:.5f} lag1={ac:.5f} stress={stress.sum():.0f}"
          f" stress_and_cap_binds={stress@bind:.0f}")
    if flow_sd and compress:
        assert (round(r.std()*math.sqrt(12),4), stress.sum(), stress@bind) == (0.1618,614,368)


def margin_check():
    prices = np.array([40,25,18,7,10])
    flows = np.array([1.2,0.8,-0.9,-0.7,-0.4])
    h = np.array([0.15,0.25,0.20,0.50,0.45])
    for capital, passive, multiplier in ((40,0.55,0),(18,0.68,0.045)):
        holdings = (1-passive)*prices - flows
        margin = h @ abs(holdings)
        print(f"W={capital} D={holdings} margin={margin:.4f} slack={capital-margin:.4f}"
              f" psi*slack={multiplier*(capital-margin):.5f}")
        if capital == 18:
            assert np.isclose(margin, 7.962) and multiplier*(capital-margin)>0


def figure_five():
    # Solve (25) at theta=0 by exponential tilting under the calibration E[Y]=Rf.
    p = np.array([.08,.18,.40,.24,.10])
    rf = 1.03
    y = np.array([.72,.90,1.04,1.18,1.38])-rf
    x = np.array([.65,1.38,.94,1.24,.86])

    def calibrated(beta):
        lo, hi = -200, 200
        for _ in range(90):
            a = (lo+hi)/2
            z = beta*x + a*y
            w = p*np.exp(z-z.max())
            w /= w.sum()
            if w@y > 0:
                hi = a
            else:
                lo = a
        assert abs(w@y) < 1e-12
        return w, w@np.log(w/p)

    print("minimum KL to calibrate Y",calibrated(0)[1])
    assert calibrated(0)[1] < .05  # A saddle at the all-cash position by Jensen.
    for sign in (-1,1):
        lo, hi = 0, 10
        assert calibrated(sign*hi)[1] > .05
        for _ in range(70):
            b = (lo+hi)/2
            w, kl = calibrated(sign*b)
            if kl > .05:
                hi = b
            else:
                lo = b
        assert abs(kl-.05)<1e-12
        print("marginal", "bid" if sign<0 else "ask", (w@x)/rf)


def counterexamples():
    p, y = np.array([5,13])/18, np.array([0,2])
    wealth = 1+(y-.5)*.5-.5*.5**2
    assert np.isclose(p@((y-1)/wealth),0)
    penalty = .5*(p@(y/wealth)-.5)**2
    print("zero-claim ask from (28)", -penalty, "bid", penalty)
    p, ret = np.array([.25,.75]), np.array([.5,1.5])
    assert np.isclose(p@(1/ret),1)
    print("expected excess return",p@ret-1,"variance",p@((ret-p@ret)**2))


if __name__ == "__main__":
    counterexamples()
    figure_five()
    margin_check()
    for sd in (.024,0):
        for compress in (True,False):
            simulate(sd,compress)
