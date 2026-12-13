"""Algebraic checks for the legacy vector action only. Python 3 and SymPy."""

import sympy as s
import json, hashlib, sys, pathlib

out = {}


def test(name, formula):
    residual = s.factor(s.simplify(s.trigsimp(formula)))
    assert residual == 0, (name, residual)
    out[name] = str(residual)


a, L, j, m, ref = s.symbols("a L j m ref", positive=True)
A, f, v, lam, ap, fd, vp, lp = s.symbols("A f v lambda ap fd vp lp", real=True)
n = j / a**3
q = s.Function("q")
rho = s.Function("rho")
qn = q(n)
qd = s.diff(q(j), j).subs(j, n)
rd = s.diff(rho(j), j).subs(j, n)
lag = L * a**3 * (lam * (1 - A**2 / L**2) - f * qn * A * v / L**2)
align = {A: -L, lam: f * qn * v / (2 * L)}
test("norm", s.diff(lag, lam).subs(align))
test("A0", s.diff(lag, A).subs(align))
test("energy", s.diff(lag, L).subs(align) / (-(a**3)))
pressure = s.diff(lag, a).subs(align) / (3 * L * a**2)
test("pressure", pressure - f * v / L * (qn - n * qd))
lag_m = -L * a**3 * rho(n) + j * lp
test("current", s.diff(lag + lag_m, j).subs(align) - lp + L * rd - f * v * qd)
test("matter_density", s.diff(lag_m, L) / (-(a**3)) - rho(n))
test("matter_pressure", s.diff(lag_m, a) / (3 * L * a**2) - n * rd + rho(n))
# d/dt of restricted momentum, after varying the unconstrained action
momentum = s.diff(lag, v).subs(align)
phi_el = (
    s.diff(lag, f).subs(align) * fd - s.diff(momentum, a) * ap - s.diff(momentum, f) * fd * v
) / (L * a**3)
test("scalar", phi_el + 3 * ap / (L * a) * f * (qn - n * qd))
test("energy_balance", phi_el * v / L + 3 * ap / (L * a) * pressure)
test("dust_pressure", pressure.subs(q, s.Lambda(j, m * j / ref)).doit())
test("dust_source", phi_el.subs(q, s.Lambda(j, m * j / ref)).doit())
test(
    "dust_shift",
    (lag.subs(q, s.Lambda(j, m * j / ref)).subs(A, -L) + j * lp) - j * (lp + m * f * v / ref),
)
# Pure exterior: metric, connection, curvature and equations from the definitions.
t, r, th, ph = s.symbols("t r theta phi", positive=True)
x = t, r, th, ph
N, D, T, R = [s.Function(key)(r) for key in ("N", "D", "T", "R")]
g = s.diag(-(N**2), D**2, r**2, r**2 * s.sin(th) ** 2)
ig = g.inv()
dx = lambda h, i: s.diff(h, x[i])
I = range(4)
Gm = [
    [
        [
            s.simplify(
                sum(ig[i, l] * (dx(g[l, k], j0) + dx(g[l, j0], k) - dx(g[j0, k], l)) for l in I) / 2
            )
            for k in I
        ]
        for j0 in I
    ]
    for i in I
]
Rc = s.Matrix(
    4,
    4,
    lambda i, j0: s.trigsimp(
        s.simplify(
            sum(
                dx(Gm[k][i][j0], k)
                - dx(Gm[k][i][k], j0)
                + sum(Gm[k][k][l] * Gm[l][i][j0] - Gm[k][j0][l] * Gm[l][i][k] for l in I)
                for k in I
            )
        )
    ),
)
G = (ig * Rc - s.eye(4) * (ig * Rc).trace() / 2).applyfunc(s.simplify)
prime = lambda z: s.diff(z, r)
u = r * prime(N) / N
lap = lambda z: prime(r**2 * prime(z) / D) / (D * r**2)
test("orbit", -(r**2) * Gm[1][0][0] / (Gm[1][3][3].subs(th, s.pi / 2) * N**2) - u)
test("Rtt", Rc[0, 0] / N**2 - lap(N) / N)
test("Gtt", G[0, 0] - (D ** (-2) - 1) / r**2 - prime(D ** (-2)) / r)
test("Grr", G[1, 1] - ((1 + 2 * u) / D**2 - 1) / r**2)
Av = s.Matrix([T, R, 0, 0])
F = s.Matrix(4, 4, lambda i, k: dx(Av[k], i) - dx(Av[i], k))
Fu = ig * F * ig
E = prime(T) / (N * D)
div = s.Matrix(
    [
        s.simplify(
            sum(
                dx(Fu[i, k], i) + sum(Gm[i][i][l] * Fu[l, k] + Gm[k][i][l] * Fu[i, l] for l in I)
                for i in I
            )
        )
        for k in I
    ]
)
test("div_t", div[0] + prime(r**2 * E) / (N * D * r**2))
for k in (1, 2, 3):
    test("div_" + str(k), div[k])
M2, K, j0, b, u0, N0, r0 = s.symbols("M2 K j0 b u0 N0 r0", positive=True)
norm = (Av.T * ig * Av)[0]
Max = K * (ig * F * ig * F.T - s.eye(4) * (F.T * Fu).trace() / 4)
for k, e in enumerate((-1, -1, 1, 1)):
    test("max_" + str(k), Max[k, k] - e * K * E**2 / 2)
Ein = M2 * G - Max + 2 * lam * ig * Av * Av.T
Vec = K * div + 2 * lam * ig * Av
al = {T: -N, R: s.Integer(0), lam: -K * lap(s.log(N)) / 2}
for k in I:
    test("aligned_" + str(k), Vec[k].subs(al).doit())
test("aligned_norm", (norm + 1).subs(al))
test(
    "aligned_rr",
    Ein[1, 1].subs(al).doit() * D**2 * r**2 / M2 - (1 + 2 * u + K / (2 * M2) * u**2 - D**2),
)
test("aligned_trace", (Ein[0, 0] - Ein.trace() / 2).subs(al).doit() + (M2 - K / 2) * lap(N) / N)
cr = {N: N0 * (r / r0) ** u0, D: 1 + u0, K: 2 * M2}
test("critical_lambda", al[lam].subs(cr).doit() + M2 * u0 / (r**2 * (1 + u0) ** 2))
for i in I:
    for k in I:
        test("critical_" + str(i) + str(k), Ein[i, k].subs(al).doit().subs(cr).doit())
z = s.Symbol("z", positive=True)
dd = 1 + 2 * z + b * z**2
test("slope", 1 + z - dd * (1 - z * s.diff(dd, z) / (2 * dd)))
h = 1 - 2 * m / r + K * j0**2 / (2 * M2 * r**2)
rn = {N: s.sqrt(h), D: 1 / s.sqrt(h), T: -j0 / r, lam: 0}
for i in I:
    test("tiltvec_" + str(i), Vec[i].subs(rn).doit())
    for k in I:
        test("tiltmet_" + str(i) + str(k), Ein[i, k].subs(rn).doit())
test(
    "tilt_polynomial",
    (u0 - u.subs(rn).doit()) * r**2 * h
    - u0 * r**2
    + (2 * u0 + 1) * m * r
    - (u0 + 1) * K * j0**2 / (2 * M2),
)
doc = dict(
    n=len(out),
    residuals=out,
    python=sys.version.split()[0],
    sympy=s.__version__,
    sourcehash=hashlib.sha256(pathlib.Path(__file__).read_bytes()).hexdigest(),
)
pathlib.Path("brown85.json").write_text(json.dumps(doc, indent=2) + "\n")
print("BROWN_OK", doc["n"], doc["sourcehash"])
