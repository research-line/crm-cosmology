"""Dimensional checks of the metric R+epsilon R^2 illustration, independent of the EFT fits."""

import json, sys, math
from pathlib import Path
from scipy.optimize import brentq
import sympy as sp

ep, r = sp.symbols("epsilon R", positive=True)
f = r + ep * r**2
fr = sp.diff(f, r)
frr = sp.diff(fr, r)
d = sp.symbols("dR")
x = sp.symbols("x", positive=True)
checks = [
    (fr / frr - r) / 3 - 1 / (6 * ep),
    fr * r - 2 * f + r,
    r * frr / fr - 2 * (r * fr / f - 1) / (r * fr / f),
    sp.diff(sp.tanh(x) ** 2, x, 2) - 2 * (1 - sp.tanh(x) ** 2) * (1 - 3 * sp.tanh(x) ** 2),
    3 * sp.diff(fr, r) * d - 6 * ep * d,
]
zeros = [str(sp.simplify(s)) for s in checks]
assert set(zeros) == {"0"}
H0 = 67.4
c = 299792.458
m = 0.315
rad = 0.000092
dist = c / H0


def E(z):
    x = 1 + z
    return math.sqrt(m * x**3 + rad * x**4 + 1 - m - rad)


def scale(wl):
    x = 2 * math.pi * dist / wl
    z = brentq(lambda z: E(z) - x, 0, 1e6) if x >= 1 else None
    if z is not None:
        assert abs(E(z) / x - 1) < 5e-14
    return dict(wavelength=wl, mass=x, inv_mass=wl / (2 * math.pi), z=z)


mass = 1 / math.sqrt(12)
o = dict(
    H0=H0,
    Om=m,
    Or=rad,
    Lambda=1 - m - rad,
    zeros=zeros,
    sympy=sp.__version__,
    python=sys.version,
    examples=[scale(w) for w in [956, 100, 2 * math.pi * dist / mass]],
    limits={
        str(z): dict(E=E(z), wavelength=2 * math.pi * dist / E(z), inv_mass=dist / E(z))
        for z in (1090, m / rad - 1)
    },
    proxy_best=dict(am0=0.00234, n=0.273, am_today=0.273 * 0.00234 / 1.00234),
)
print(json.dumps(o))
Path("gravity85.json").write_text(json.dumps(o, indent=2) + "\n")
