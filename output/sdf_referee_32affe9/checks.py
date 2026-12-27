"""Independent numerical exhibits for the review of 32affe9.

Run with Python 3.11 or later. Uses only the standard library, reads no data
and writes only to stdout. The diffusion calculation approximates a PDE.
"""

from decimal import Decimal as D, localcontext
from math import erf, exp, fsum, log, log1p, sqrt


def alignment(n, samples, squared_signal):
    """Poisson mixture of central beta means, with a bound on truncation."""
    with localcontext() as ctx:
        ctx.prec = 45
        intensity = samples * D(str(squared_signal)) / 2
        mass = (-intensity).exp()
        answer = D(0)
        for j in range(5000):
            answer += mass * (1 + 2*j) / (n + 2*j)
            mass *= intensity / (j + 1)
            ratio = intensity / (j + 2)
            if ratio < 1 and mass/(1-ratio) < D('1e-32'):
                bound = (1 + 2*intensity)/(n + 2*intensity)
                assert answer <= bound
                return answer, bound
    raise ArithmeticError("Poisson sum did not converge")


def survival(sigma, phi, nu, horizon, cash, n, steps):
    """Backward equation in w for a killed one-tree diffusion, w(0) = .3.

    Spatial grid i/n. The left endpoint kills the process. At the right
    endpoint the diffusion vanishes and the drift points weakly inward.
    Use central rates where positive and one-sided drift otherwise.
    Implicit Euler and a reused tridiagonal factorization give O(n*steps).
    """
    assert n % 10 == 0
    dt = horizon / steps
    s = sigma*(1-phi)
    lower = [0.] * (n+1)
    upper = [0.] * (n+1)
    inv = [0.] * (n+1)
    for i in range(1, n+1):
        w = i/n
        drift = -nu*w - (sigma*s*(1-w) if cash else 0)
        variance = (s*(1-w))**2
        a, b = .5*variance*n*n, .5*drift*n
        down, up = (a-b, a+b) if a >= abs(b) else (a-2*b, a)
        lower[i] = dt*down
        inv[i] = 1/(1+dt*(up+down)-lower[i]*upper[i-1])
        upper[i] = dt*up*inv[i]
    u = [0.] + [1.]*n
    for _ in range(steps):
        for i in range(1, n+1):
            u[i] = (u[i]+lower[i]*u[i-1])*inv[i]
        for i in range(n-1, 0, -1):
            u[i] += upper[i]*u[i+1]
    assert 0 < u[3*n//10] < 1
    return u[3*n//10]


def extrapolate(params, n):
    return 2*survival(*params, n, 2*n) - survival(*params, n, n)


def zero_flow(s, horizon):
    """Market survival. -log(1-w) is Brownian with positive drift."""
    y = -log1p(-.3)
    v = s*s*horizon
    cdf = lambda x: (1+erf(x/sqrt(2)))/2
    return cdf((y+v/2)/sqrt(v))-exp(-y)*cdf((-y+v/2)/sqrt(v))


def stationary(phi, cutoff, n=50000):
    """Midpoint rule in log odds for the GOP tree. Split at the cutoff."""
    s, nu = .16*(1-phi), .02
    k = 2*nu/s**2
    def integrate(lo, hi):
        dt = (hi-lo)/n
        m, l, r = [], [], []
        for j in range(n):
            t = lo+(j+.5)*dt
            y = exp(t)
            p = exp(3*t+(k-2)*log1p(y)-k*y)
            m.append(p)
            l.append(p*(s/y)**2)
            r.append(p*2*nu*(1-cutoff*(1+1/y)))
        return tuple(dt*fsum(v) for v in (m,l,r))
    cut = log(cutoff/(1-cutoff))
    mass_low = integrate(-40,cut)[0]
    mass_high, lhs, rhs = integrate(cut,8)
    total = mass_low+mass_high
    assert abs(lhs-rhs)/total < 1.e-8
    return mass_low/total, lhs/total, rhs/total


def bernoulli_kl(q,p):
    return q*log(q/p)+(1-q)*log((1-q)/(1-p))


def endpoints(p=.1, radius=.02):
    # Both roots are interior at these parameters.
    def root(a,b):
        for _ in range(60):
            q = (a+b)/2
            if bernoulli_kl(q,p) < radius:
                a = q
            else:
                b = q
        return (a+b)/2
    lo, hi = root(p,0.), root(p,1.)
    mid = (lo+hi)/2
    assert bernoulli_kl(mid,p) < radius
    assert (hi-lo)/2 < max(hi-p,p-lo)
    return lo, hi, mid, max(hi-p,p-lo), (hi-lo)/2


def main():
    print("2.10(d)   N, T, theta^2, minimax value, upper bound")
    for args in [(2,1,.25),(65,120,.25),(105,120,.25),(650,1200,.25)]:
        a, b = alignment(*args)
        print(*args, f"{a:.12f} {b:.12f}")
    print("4.2(b)    four equiprobable states")
    for weights in [(0,.5,.5,0),(0,1/3,1/3,1/3)]:
        kl = fsum(x*log(4*x) for x in weights if x)
        assert kl <= .7 < log(4)
        print(f"KL {kl:.9f}   log wealth at theta = 0, .5, .99",
              *[round(fsum(x*log(1+t*y) for x,y in zip(weights,(-1,0,0,1))),7)
                for t in (0,.5,.99)])
    print("5.2(b)    phi, excluded mass at .01, left, right")
    for phi in [0,.6,.95]:
        print(phi, *(f"{v:.9f}" for v in stationary(phi,.01)))
    print("5.4       sigma, phi, nu, T, cash, extrapolated values for n=400,800,1600")
    for pars in [(.16,0,0,5,False),(.16,0,.02,5,False),
                 (.16,.6,.02,30,False),(.16,.6,.02,30,True)]:
        vals = [extrapolate(pars,n) for n in (400,800,1600)]
        print(*pars, *(f"{x:.9f}" for x in vals))
        assert abs(vals[-1]-vals[-2]) < 2.e-5
        if pars[2] == 0:
            exact = zero_flow(pars[0],pars[3])
            print(f"zero-flow reflection formula {exact:.9f}")
            assert abs(vals[-1]-exact) < 2.e-6
    print("5.9(b)    W, own response, absolute cross response")
    for w in (.2,.1):
        det = 1+8*w+12*w*w
        print(w, (1+4*w)/det, 2*w/det)
    print("P9        lo, hi, midpoint, worst loss at projection, minimax loss")
    print(*(f"{v:.9f}" for v in endpoints()))


if __name__ == "__main__":
    main()
