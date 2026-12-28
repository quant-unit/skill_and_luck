"""Independent checks for Part 1, Python 3.11 standard library.
No inputs, network or file writes. Time is in years except in variance time.
"""
from math import erf, erfc, exp, expm1, fsum, log, log1p, pi, sqrt


def cdf(z):
    return .5 * erfc(-z/sqrt(2))


def survival(y, v, k):
    if not v:
        return 1.
    return cdf((y+.5*k*v)/sqrt(v))-exp(-k*y)*cdf((.5*k*v-y)/sqrt(v))


def integrate_density(y, v, k, n=8000):
    # Terminal Gaussian conditional on the endpoints times Brownian bridge survival
    root = sqrt(v)
    mu = y + .5*k*v
    left, right = max(-12., -mu/root), 12.
    h = (right-left)/n
    def integrand(j):
        z = left + j*h
        return exp(-z*z/2)*(-expm1(-2*y*(mu+root*z)/v))
    return h/3/sqrt(2*pi)*fsum((1 if j in (0,n) else 2 if not j%2 else 4)
                               * integrand(j) for j in range(n+1))


def insolvent(eps, n, years=10, sigma=.16, w0=.30):
    """First passage to a moving boundary. Midpoint product integration.
    Under drift +1/2, a hit at b has physical mass (1-exp(-b))/w0.
    """
    y = -log1p(-w0)
    v = years*sigma**2
    delta = 1-survival(y,v,1)
    dt = v/n

    def boundary(rem):
        if rem <= 0:
            return 0.
        l, r = 0., log1p(eps*w0)
        for _ in range(52):
            z = (l+r)/2
            if expm1(z)/w0 > eps*(1-survival(z,rem,-1)-delta/(1-w0)):
                r = z
            else:
                l = z
        return (l+r)/2

    mid = [boundary((n-j-.5)*dt) for j in range(n)]
    # For endpoints i=1,...,n the lag from bin j is (i-j-.5)*dt.
    inv = [1/sqrt(2*(j+.5)*dt) for j in range(n)]
    mean = [.5*(j+.5)*dt for j in range(n)]
    masses = []
    for i in range(1,n+1):
        end = boundary((n-i)*dt)
        rhs = cdf((end-y-.5*i*dt)/sqrt(i*dt))
        past = .5*fsum(masses[j]*erfc((mid[j]+mean[i-1-j]-end)*inv[i-1-j])
                       for j in range(i-1))
        diag = .5*erfc((mid[i-1]+mean[0]-end)*inv[0])
        masses.append((rhs-past)/diag)
    return delta, fsum(-expm1(-z)*p for z,p in zip(mid,masses))/w0, masses[-1]


def steady(s=.064, nu=.02, n=40000):
    # Speed density on y=w/(1-w), in log coordinates
    k = 2*nu/s**2
    def moment(j):
        def term(i):
            z = -36+(i+.5)*42/n
            return exp((3-j)*z+(k-2)*log1p(exp(z))-k*exp(z))
        return fsum(term(i) for i in range(n))
    norm = moment(0)
    first, second = s*moment(1)/norm, s**2*moment(2)/norm
    assert abs(second-2*nu) < 1.e-11
    return first, second, .5*(second+2*s*first+s**2)


def flow_price(cash, n, steps, w0=.3, s=.064, sigma=.16, nu=.02, years=30):
    # Independent discretization of the killed diffusion in y=-log(1-w).
    # At y=4 use inward drift only. Implicit time stepping with half-step mesh check.
    h = 4/n
    dt = years/steps
    d = .5*s**2/(h*h)
    low, off, pivot = [[0.]*(n+1) for _ in range(3)]
    for j in range(1,n+1):
        mu = .5*s*s - nu*expm1(j*h) - cash*s*sigma
        up, down = d+mu/(2*h), d-mu/(2*h)
        if up < 0:
            up, down = d, d-mu/h
        if j == n:
            up, down = 0., -mu/h
        low[j] = dt*down
        pivot[j] = 1/(1+dt*(up+down)-low[j]*off[j-1])
        off[j] = dt*up*pivot[j]
    u = [0.]+[1.]*n
    for _ in range(steps):
        for j in range(1,n+1):
            u[j] = (u[j]+low[j]*u[j-1])*pivot[j]
        for j in range(n-1,0,-1):
            u[j] += off[j]*u[j+1]
    q = -log1p(-w0)/h
    j = int(q)
    return u[j]+(q-j)*(u[j+1]-u[j])


if __name__ == "__main__":
    y0 = -log1p(-.3)
    print("C.1, columns market, passive, bank. Printed figures in parentheses are rounded.")
    for phi in [0.,.6]:
        for t in (1,5,10,30):
            vals = []
            for xi in (1.,phi,0.):
                k = 1-2*(1-xi)/(1-phi)
                v = (.16*(1-phi))**2*t
                a = survival(y0,v,k)
                assert abs(a-integrate_density(y0,v,k)) < 1.e-10
                vals.append(a)
            print(phi,t,*[f"{a:.10f} ({a:.1%})" for a in vals])
    print("B.6",*[survival(y0,t,1) for t in (1,5)])
    print("independent BES(3) factor, R0=1 T=1",erf(1/sqrt(2)))
    print("steady E Theta, E Theta^2, mean loss",steady())
    print("exp(-nu T), nu=.02, T=30",exp(-.02*30))
    for scale in (1.,.1):
        print("position, intervals, gain, crossing probability, final bin of Brownian mass")
        for size in (400,800,1600,3200):
            print(scale,size,*insolvent(scale,size))
    for bank in (False,True):
        for size in (400,800,1600):
            v1=flow_price(bank,size,size)
            v2=flow_price(bank,size,2*size)
            print("bank",bank,"grid",size,"extrapolated",2*v2-v1)

