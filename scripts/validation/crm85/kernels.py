"""Scalar formulae for the late-time examples in Papers I, III and IV (edition 8.5).

Use z>=0 in the fitted range. Radiation and curvature are omitted here.
The two transition functions are normalized separately at z=0.
"""

import math


def shape(a, k, t):
    """Boundary-shifted tanh, evaluated without subtracting two saturated values."""
    if not (0 <= a <= 1 and 0 < k <= 100 and 0 <= t <= 1.2):
        raise ValueError("outside the supported scale-factor box")
    return math.sinh(k * a) / math.sinh(k) * math.cosh(k * (1 - t)) / math.cosh(k * (a - t))


def logistic(z, q, d):
    """Normalized EXP convention, with a redshift width d, not a tanh width."""
    if not (z >= 0 and q >= 0 and d > 0):
        raise ValueError("invalid logistic arguments")
    u = (z - q) / d
    r = math.exp(-abs(u))
    return (1 + math.exp(-q / d)) * ((r if u >= 0 else 1.0) / (1 + r))


def hybrid(z, m, k, t, q, d, weight):
    """Positive root of E^2 = m(1+z)^3 + (1-m)[(1-weight) S + weight B E]."""
    if not (0 < m < 1 and 0 <= weight <= 1 and z >= 0):
        raise ValueError("invalid matter density, redshift or mixing fraction")
    x = 1 + z
    term = m * x**3 + (1 - m) * (1 - weight) * shape(1 / x, k, t)
    linear = 0.5 * (1 - m) * weight * logistic(z, q, d)
    return linear + math.sqrt(linear**2 + term)


def dust_ceiling(m, k, t, zmax=2.33):
    """Return max location and ceiling. Exact reconstruction also needs regularity."""
    if not (0 < m < 1 and 0 < k <= 100 and 0 <= t <= 1.2 and zmax > 0):
        raise ValueError("invalid parameters")
    lo, hi = t, t + 3 / k
    for _ in range(90):
        mid = (lo + hi) / 2
        if k * mid * math.tanh(k * (mid - t)) < 2:
            lo = mid
        else:
            hi = mid
    a = min(1.0, max(1.0 / (1 + zmax), (lo + hi) / 2))
    # The denominator in the paper equals sinh(k)/(cosh(k*t)*cosh(k*(1-t))).
    den = math.sinh(k) / (math.cosh(k * t) * math.cosh(k * (1 - t)))
    slope = k / (den * math.cosh(k * (a - t)) ** 2)
    return a, m - (1 - m) * a**4 * slope / 3


def penalties(delta_chi, delta_parameters, n):
    """Nominal candidate-minus-reference differences for a common data vector."""
    if n < 1:
        raise ValueError("empty data vector")
    return delta_chi + 2 * delta_parameters, delta_chi + math.log(n) * delta_parameters
