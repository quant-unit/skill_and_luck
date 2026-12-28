"""Rational lower certificates for the continuous insolvency probabilities.
Python 3.11 standard library. All comparisons use integers or fractions.
"""
from fractions import Fraction as F
from math import isqrt, factorial

Q = 10**23


def floor(x):
    return F(int(x*Q//1), Q)


def ceil(x):
    return -floor(-x)


def root(x):
    lo = F(isqrt(x.numerator*Q*Q//x.denominator), Q)
    return lo, lo+F(1,Q)


def atan_series(n, terms):
    return sum(F((-1)**i, (2*i+1)*n**(2*i+1)) for i in range(terms))


# Machin identity and alternating series for 1/sqrt(2*pi)
pi_lo = 16*atan_series(5,22)-4*atan_series(239,7)
pi_hi = 16*atan_series(5,23)-4*atan_series(239,6)
c_lo, c_hi = root(1/(2*pi_hi))[0], root(1/(2*pi_lo))[1]


def exp_bound(x, up):
    # Lagrange remainder on [-1,1]
    assert abs(x) <= 1
    v = sum(x**j/factorial(j) for j in range(24))
    err = F(3,factorial(24))
    return ceil(v+err) if up else floor(v-err)


def gaussian(z, up):
    # Integrated Taylor series. Terms decrease past j=5 for |z| <= 3.2.
    if z < 0:
        return 1-gaussian(-z, not up)
    assert z <= F(32,10)
    r = z*z/2
    # Fixed point enclosures for z*r^j/j!
    a, b = int(floor(z)*Q), int(ceil(z)*Q)
    lo, hi = 0, 0
    for j in range(56):
        m = 2*j+1
        if j%2:
            lo -= (b+m-1)//m
            hi -= a//m
        else:
            lo += a//m
            hi += (b+m-1)//m
        den = (j+1)*r.denominator
        a, b = a*r.numerator//den, (b*r.numerator+den-1)//den
    hi += b
    assert lo >= 0
    if up:
        return ceil(F(1,2)+F(hi,Q)*c_hi)
    return floor(F(1,2)+F(lo,Q)*c_lo)


def hit(distance, t, k, up):
    # Probability of hitting zero with drift k/2, outward rounding.
    l,r = root(t)
    def term(u):
        z = (max if up else min)(u/l, u/r)
        return gaussian(ceil(z) if up else floor(z),up)
    return term(-distance-k*t/2)+exp_bound(-k*distance,up)*term(-distance+k*t/2)


w, v = F(3,10), F(256,1000)
y_lo = floor(sum(w**i/i for i in range(1,50)))
y_hi = ceil(y_lo+F(1,Q)+w**50/(50*(1-w)))
delta_hi = hit(y_lo,v,1,True)


def verify(eps, levels):
    x = [F(z,100000) for z in levels]+[F(0)]
    lb = F(0)
    for i, (a,b) in enumerate(zip(x,x[1:]),start=1):
        t = i*v/20
        assert y_lo>a>b>=0
        # The threshold a lies strictly inside the insolvent set by date t
        # and at all earlier times.
        assert (exp_bound(a,True)-1)/(w*eps)+delta_hi/(1-w) < hit(a,v-t,-1,False)
        lb += (exp_bound(-b,False)-exp_bound(-a,True))*hit(y_hi-a,t,1,False)/w
    return lb


if __name__ == "__main__":
    for size,levels,target in [
        (F(1),[9201,9118,9031,8936,8835,8725,8606,8477,8334,8176,8000,
               7801,7574,7310,6996,6611,6118,5440,4353],F(123,1000)),
        (F(1,10),[1246,1245,1243,1241,1239,1237,1235,1232,1229,1225,
                  1221,1216,1210,1203,1194,1182,1165,1137,1079],F(162,10000))]:
        bound = verify(size,levels)
        assert bound > target
        print("scale",size,"lower bound rounded down",bound*10**8//1,"/ 10^8")

