"""Condensate and homogeneous-current consistency checks. No fit or survey likelihood."""

from pathlib import Path
import math, json, sympy as s, mpmath as mp
import numpy as np
from scipy.integrate import quad

B, Q, K, x, L, m = s.symbols("B Q K x L m", positive=True)
p, z, h = s.symbols("p z h", real=True)
b = 2 - B
D = 2 + B * L
U = 1 + L
F = b * L
S = K * Q**2
R = D * x + U * S
R0 = B * x + S
H = (
    z**2 / (4 * K)
    + (p + Q * z) ** 2 / (4 * x * B)
    - p**2 / (8 * x)
    - b * (p + Q * z) * h / B
    + b * x * D * h**2 / B
)
Hs = (
    b * x * D / B * (h - (p + Q * z) / (2 * x * D)) ** 2
    + R / (4 * K * D * x) * (z + U * K * Q * p / R) ** 2
    + (b * L * x - U * S) * p**2 / (8 * x * R)
)
hopt = (p + Q * z) / (2 * x * D)
zopt = -U * K * Q * p / R
minp = H.subs(h, hopt).subs(z, zopt)
V11 = m**2 * x * (b * x - S) / (2 * R0)
V22 = m**2 * Q**2 * ((B * F + 2 * b) * x + S * (b + F)) / (4 * R0)
V12sq = m**4 * Q**2 * x**3 * b**2 / (4 * R0**2)
C, H0 = s.symbols("C H0", positive=True)
eps = C / (K * Q)
kstar2 = S * U / (b * L)
dens = C * Q / (3 * H0**2)
fac = 2 * (b + F) / (b * F)
checks = {
    "squares": H - Hs,
    "grad_h": s.diff(H, h).subs(h, hopt),
    "grad_z": s.diff(H, z).subs(h, hopt).subs(z, zopt),
    "value": minp - (b * L * x - U * S) * p**2 / (8 * x * R),
    "at_zero": minp.subs(L, 0) + S * p**2 / (8 * x * (2 * x + S)),
    "determinant": V11 * V22 - V12sq - m**4 * Q**2 * x * b * (b * L * x - U * S) / (8 * R0),
    "lock": kstar2 * eps - s.Rational(3, 2) * H0**2 * dens * fac,
}
V = s.symbols("V", positive=True)
a = s.symbols("a", positive=True)
y = C / a**3
rho = Q * y + y**2 / (2 * K)
P = y**2 / (2 * K)
checks.update(
    {
        "quadratic_continuity": a * s.diff(rho, a) + 3 * (rho + P),
        "quadratic_w": P / rho - eps / (2 * a**3 + eps),
        "ca": s.diff(P, a) / s.diff(rho, a) - eps / (a**3 + eps),
    }
)
zero = {k: str(s.cancel(v)) for k, v in checks.items()}
assert all(v == "0" for v in zero.values())
# Check signs with explicit Hessians rather than the factored determinant.
matrix = s.lambdify([B, Q, K, x, L], s.hessian(H, (h, z, p)) / 2, "numpy")
state = {"negative": 0, "flat": 0, "positive": 0}
for B0 in [0.125, 0.5, 1, 1.3, 1.875]:
    for q0 in [0.25, 0.75, 1, 4]:
        for k2 in [0.5, 2, 6]:
            for l in [0, 0.025, 0.5, 2, 15]:
                for f in [0.01, 0.33, 0.9, 1, 1.1, 3, 200]:
                    x0 = k2 * q0**2 * ((1 + l) / ((2 - B0) * l) if l else 1) * f
                    hess = matrix(B0, q0, k2, x0, l)
                    # Equilibrate by positive diagonal congruence. All diagonal entries are positive.
                    r = 1 / np.sqrt(np.diag(hess))
                    eig = np.linalg.eigvalsh(r[:, None] * hess * r[None, :])
                    assert eig[1] > 1.0e-10
                    got = (
                        "negative"
                        if eig[0] < -1.0e-10
                        else ("positive" if eig[0] > 1.0e-10 else "flat")
                    )
                    assert got == (
                        "negative" if not l or f < 1 else ("flat" if f == 1 else "positive")
                    )
                    state[got] += 1
mp.mp.dps = 75
om = mp.mpf(".2642")
hh = mp.mpf(".0002248")
ae = mp.mpf("1e-4")
eta = mp.mpf(".02")
eps0 = mp.mpf("1.5") * om * hh**2
fac0 = eps0 / (2 * eta * ae**3)
quad_delta = eps0 / (2 * ae**3)
quad_w = quad_delta / (1 + quad_delta)
atol = 2 * eta * ae**3
epsw = 2 * eta * ae**3 / (1 - eta)
half = mp.sqrt(eps0 / atol)
numeric = dict(
    eps_min_ref=eps0,
    quadratic_delta=quad_delta,
    quadratic_w=quad_w,
    L_inf_ref=fac0,
    eps_max_quadratic_density=atol,
    eps_max_quadratic_w=epsw,
    k_min_ref=half,
    k_min_pressure=mp.sqrt(eps0 / epsw),
)
# Explicit non-quadratic examples. Normalise K2 and Q0 to 1 in the dimensionless integration.
cases = []
for mult in ["1.0001", "1.01", "2", "10"]:
    L0 = fac0 * mp.mpf(mult)
    bound = eps0 / (2 * L0 * ae**3)
    h0 = (eta - bound) / (2 * (1 - 1 / L0))
    worst = 0.0
    maxd = maxw = 0.0
    for j in range(81):
        y0 = eps0 * mp.power(10, mp.mpf(12) * j / 80)
        t = y0 / h0
        ex = mp.exp(-t)
        d = y0 / (2 * L0) + (1 - 1 / L0) * h0 * (1 + mp.expm1(-t) / t)
        p0 = y0 / (2 * L0) + (1 - 1 / L0) * h0 * (1 - (1 + t) * ex) / t
        w = p0 / (1 + d)
        assert 0 < d < eta and 0 < w < eta
        maxd = max(maxd, float(d))
        maxw = max(maxw, float(w))
        yy = float(y0)
        ll = float(L0)
        hh0 = float(h0)
        for i, ref in enumerate([d, p0]):

            def integ(v):
                return ((1.0 - v / yy) if i == 0 else v / yy) * (
                    1 / ll + (1.0 - 1 / ll) * math.exp(-v / hh0)
                )

            result = quad(
                integ,
                0.0,
                yy,
                points=[min(yy, q * hh0) for q in (1, 5, 20, 60)],
                epsabs=1.0e-13,
                epsrel=1.0e-13,
            )[0]
            worst = max(worst, abs(result - float(ref)))
    assert worst < 1.0e-12
    cases.append(dict(L=float(L0), h=float(h0), maxd=maxd, maxw=maxw, maxdiff=worst))
output = dict(
    algebra=zero,
    inertia=state,
    examples={k: mp.nstr(v, 38) for k, v in numeric.items()},
    shape_tests=cases,
    rows_per_shape=81,
    inputs=dict(
        d_s="0.2642", H0_in_inverse_Mpc="0.0002248", U_limit=1, kmax=1, ae="0.0001", eta="0.02"
    ),
)
with open("r3test85.json", "x") as f:
    json.dump(output, f, indent=2, allow_nan=False)
print("R3TEST_OK", state, output["examples"], cases)
