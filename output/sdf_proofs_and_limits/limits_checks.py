"""Independent illustrations for the appendix. Python >= 3.11, standard library.
The differential equation computation is exploratory. The proof uses no grid.
"""
from math import exp, log, log1p, erf, sqrt

sigma, kappa, lam, delta, c, rho = .16, 5/3, .01, .02, 10., .04
s0 = sigma*(1-1/kappa)


def quantities(x):
    lo, hi = 0., 1/kappa
    for _ in range(65):
        p = (lo+hi)/2
        if sigma**2*(1-p)*(1-kappa*p)*(1+kappa*p) > lam*x*kappa**2*p:
            lo = p
        else:
            hi = p
    p = (lo+hi)/2
    s = sigma*(1-p)
    a = p+(1-p)/x
    g = .5*(s/x)**2 - .5*lam*(log(1-kappa*p)+log1p(kappa*p))
    hcrit = .5*s*s*(1-x)/x+delta*x/(1-x)
    return p, a, g, hcrit, s


def congestion(x):
    # Average precision per dollar equals the fraction verified.
    eta = 2/3
    p = 1/(1+eta)
    a = p+(1-p)/x
    s = sigma*(1-p)
    g = .5*sigma**2*a*(a-p)
    hcrit = .5*s*s*(1-x)/x+delta*x/(1-x)
    return p, a, g, hcrit, s


def solve(L, R, n, parameters=quantities):
    """Tridiagonal Newton step for the increasing logit coordinate y.
    Approximate the drift by centered differences where monotone,
    otherwise use the one-sided derivative in the drift direction.
    """
    dy = (L+R)/n
    x = [1/(1+exp(L-i*dy)) for i in range(n+1)]
    params = [parameters(t) for t in x]
    g = [p[2] for p in params]
    B = [.5*(p[4]/t)**2 for p, t in zip(params, x)]
    d = [-log(t) for t in x]
    for it in range(60):
        # row i after eliminating all variables to the left:
        # change[i] = off[i] * change[i+1] + rhs[i].
        off, rhs = [1.], [dy+d[1]-d[0]]
        for i in range(1, n):
            t, u = x[i], d[i]
            b = B[i] - delta/(1-t) + u/(c*t)
            if abs(b)*dy <= 2*B[i]:
                dl, dr = -.5/dy, .5/dy
            elif b > 0:
                dl, dr = 0., 1/dy
            else:
                dl, dr = -1/dy, 0.
            left, right = B[i]/dy**2+b*dl, B[i]/dy**2+b*dr
            slope = dl*(d[i-1]-u) + dr*(d[i+1]-u)
            F = (left*(d[i-1]-u)+right*(d[i+1]-u)+g[i]
                 -(rho+delta)*u-u*u/(2*c))
            diag = left+right+rho+delta+u/c-slope/(c*t)
            den = diag-left*off[-1]
            off.append(right/den)
            rhs.append((F+left*rhs[-1])/den)
        change = [0.]*(n+1)
        change[n] = (rhs[-1]+d[n-1]-d[n])/(1-off[-1])
        for i in range(n-1, -1, -1):
            change[i] = off[i]*change[i+1]+rhs[i]
        d = [v+z for v, z in zip(d, change)]
        if max(map(abs, change)) < 1e-10:
            break
    else:
        raise ArithmeticError("Newton step did not converge")
    assert min(d) > 0 and max(v-u for u, v in zip(d, d[1:])) < 1e-9

    def advantage(t):
        pos = (L+log(t/(1-t)))/dy
        i = min(n-1, max(0, int(pos)))
        return d[i]+(pos-i)*(d[i+1]-d[i])
    return advantage


def statistics(L, R, n, adv, parameters=quantities):
    # Normalize P(0)=1, use the trapezoid rule in logit coordinates.
    M = flow = mean = logp = 0.
    dy = (L+R)/n
    for i in range(n+1):
        x = 1/(1+exp(L-i*dy))
        s = parameters(x)[4]
        nu = delta-(1-x)*adv(x)/(c*x)
        dp = 2*nu*x*x/(s*s*(1-x))
        if i:
            logp += .5*dy*(dp+last)
        last = dp
        m = 2*x**3/(s*s*(1-x))*exp(-logp)*dy
        if i in (0, n):
            m *= .5
        M += m
        flow += nu*m
        mean += m*x
    return mean/M, flow/M, 1/M


def market_loss(L, R, n, steps, adv, x0=.3, T=30., parameters=quantities):
    # Solve the auxiliary hitting-probability equation. Boundary values
    # are one at the lower end and zero derivative at the upper end.
    # Implicit Euler. Eliminate the time-independent matrix only once.
    dy = (L+R)/n
    lower, upper, diag = [0.], [0.], [1.]
    for i in range(1, n):
        x = 1/(1+exp(L-i*dy))
        s = parameters(x)[4]
        B = .5*(s/x)**2
        b = B*(2*x-1)-delta/(1-x)+adv(x)/(c*x)
        if abs(b)*dy <= 2*B:
            dl, dr = -.5/dy, .5/dy
        else:
            dl, dr = (-1/dy, 0.) if b < 0 else (0., 1/dy)
        l = (B/dy**2+b*dl)*T/steps
        r = (B/dy**2+b*dr)*T/steps if i < n-1 else 0.
        lower.append(l)
        diag.append(1/(1+l+r-l*upper[-1]))
        upper.append(r*diag[-1])
    v = [1.]+[0.]*(n-1)
    for _ in range(steps):
        for i in range(1,n):
            v[i] = (v[i]+lower[i]*v[i-1])*diag[i]
        for i in range(n-2,0,-1):
            v[i] += upper[i]*v[i+1]
    pos = (L+log(x0/(1-x0)))/dy
    i = int(pos)
    return v[i]+(pos-i)*(v[i+1]-v[i])


if __name__ == "__main__":
    print("sigma, kappa, lambda, delta, c, rho, floor, floor^2/2")
    print(sigma, kappa, lam, delta, c, rho, s0, s0**2/2)
    xs = [.3, .1, .01, .001, .0001]
    estimates = []
    for grid in [(14, 6, 1000), (18, 8, 2600), (22, 10, 6400),
                 (24, 10, 13600)]:
        adv = solve(*grid)
        hs = [adv(x)/c for x in xs]
        estimates.append(hs)
        print("stationary mean w, mean net flow, tail coefficient per year",
              *statistics(*grid, adv))
        print("grid", grid, "h", *("%.9f" % e for e in hs))
    print("maximum h change on final refinement",
          max(abs(a-b) for a, b in zip(*estimates[-2:])))
    print("x, p, a, g, h, h_1, q, nu")
    for x, h in zip(xs, hs):
        p, a, g, h1, s = quantities(x)
        nu = delta-(1-x)*h/x
        q = -2*x*x*nu/(s*(1-x))**2
        print(*(f"{v:.9g}" for v in (x, p, a, g, h, h1, q, nu)))
    for grid in [(14, 6, 1000, 750), (18, 8, 2600, 1500), (22, 10, 4800, 3000)]:
        print("30-year market loss from .3", grid, market_loss(*grid, adv))
    y, v = -log(.7), s0*s0*30
    cdf = lambda x: .5*(1+erf(x/sqrt(2)))
    print("loss at G1 bound", 1-cdf((v/2+y)/sqrt(v))+.7*cdf((v/2-y)/sqrt(v)))

    eta = 2/3
    print("Unrestricted weights and scarce precision, eta =", eta)
    for grid in [(18, 8, 2600), (22, 10, 6400), (24, 10, 13600)]:
        adv = solve(*grid, parameters=congestion)
        print(grid, "stationary mean w, flow, tail", *statistics(*grid, adv, congestion))
        print("x, p, a, volatility per position dollar, owner volatility, g, h, h1")
        for x in xs:
            p, a, g, h1, s = congestion(x)
            vol = sigma*sqrt(eta/x)
            print(*(f"{v:.9g}" for v in (x, p, a, vol, p*vol, g, adv(x)/c, h1)))
    for grid in [(14, 6, 1000, 750), (18, 8, 2600, 1500), (22, 10, 4800, 3000)]:
        print("30-year market loss from .3", grid,
              market_loss(*grid, adv, parameters=congestion))
    for q in (0, 1):
        print(("Precision model, release hazard", "Local q=1 reference")[q])
        for i in range(5, 41):
            x = 10.**(-i/10)
            value = congestion(x)[3] if q else adv(x)/c
            print(f"({i/10:.1f},{value:.7f})", end="\n" if i%5==4 else " ")
        print()
