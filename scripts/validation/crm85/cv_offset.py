"""Conditional log-predictive density with full parameter integration and correlated data."""

from pathlib import Path
import numpy as np
from scipy.special import logsumexp, ndtr, roots_legendre
from scipy.linalg import solve, cho_solve, cholesky, solve_triangular
from scipy.stats import qmc
import datetime as dt, time, json, sys
import cv_v3 as fit
from cv_v3 import sn, bao, residual
import marginal as base

if not __debug__:
    raise RuntimeError("Assertions required")
tic = time.monotonic()
first = json.loads(Path("cv_v3.json").read_text())
assert first["complete"] and len(first["sets"]) == 9
assert all(bao.digest(k) == v for k, v in first["hashes"].items())
files = (
    "cv_pred.py cv_offset.py cv_v3.py cv_v3.json marginal.py fit.py joint.py SN.dat SN.cov".split()
)
seeds = [825, 1503, 72791, 95413, 707972, 500007, 4266, 571205]
exp = int(sys.argv[2])
out = dict(
    start_utc=dt.datetime.now(dt.timezone.utc).isoformat(),
    inputs={k: bao.digest(k) for k in files},
    seeds=seeds,
    power=exp,
)
splits = {k: v["folds"] for k, v in first["sets"].items() if "conditional" in v["summary"]}
assert len(splits) == 7
out["order"] = list(splits)
n = len(sn.z)
one = np.ones(n)
P = cho_solve((sn.L, True), np.eye(n))
P = (P + P.T) / 2
a = P @ one
h = one @ a
blocks = []
for k, rows in splits.items():
    for r in rows:
        te = np.array(r["held"])
        L = cholesky(P[np.ix_(te, te)], lower=True)
        s = solve_triangular(L, a[te], lower=True, check_finite=False)
        blocks.append((te, L, s, h - s @ s))
assert len(blocks) == 35
ranges = []


def score(Q, z, h):
    v = 23.8 + z / h
    b = np.sqrt(h)
    mass = ndtr((30 - v) * b) - ndtr((15 - v) * b)
    assert np.min(mass) > 0.9999999
    ranges.append([v.min(), v.max(), ((v - 15) * b).min(), ((30 - v) * b).min(), mass.min()])
    return -0.5 * (Q - z**2 / h) + 0.5 * np.log(2 * np.pi) - np.log(15 * b) + np.log(mass)


def likelihood(R):
    y = R - 23.8
    u = P @ y
    z = a @ y
    Q = (y * u).sum(0)
    ans = [score(Q, z, h)]
    for te, L, s, t in blocks:
        q = solve_triangular(L, u[te], lower=True, check_finite=False)
        ans.append(score(Q - (q * q).sum(0), z - s @ q, t))
    return np.column_stack(ans)


def verify():
    R = np.column_stack(
        [
            residual(k, p)
            for k, p in [
                ("LCDM", [0.3]),
                ("CRM_I", [0.31, 7.0, 0.38]),
                ("CRM_I", [0.4, 49.0, 0.63]),
            ]
        ]
    )
    v = likelihood(R)
    worst = 0.0
    for i, te in enumerate([[]] + [m[0] for m in blocks]):
        tr = np.setdiff1d(np.arange(n), np.asarray(te, dtype=int))
        g = sn.cov[np.ix_(tr, tr)]
        p = solve(g, np.c_[R[tr], one[tr]], assume_a="pos")
        b = sum(p[:, -1])
        m = p[:, :-1].sum(0) / b
        y = R[tr] - m
        q = np.sum(y * (p[:, :-1] - np.outer(p[:, -1], m)), 0)
        ref = -q / 2 + np.log(np.sqrt(2 * np.pi / b) / 15)
        assert np.min((m - 15) * np.sqrt(b)) > 10 and np.min((30 - m) * np.sqrt(b)) > 10
        worst = max(worst, max(abs(v[:, i] - ref)))
    assert worst < 1.0e-6
    return float(worst)


def model(Pt, kind):
    from scipy.interpolate import CubicSpline

    grid = fit.grid
    anti = CubicSpline(
        grid, 1 / base.value(grid, kind, Pt), axis=1, extrapolate=False
    ).antiderivative()
    U = (anti(sn.z) - anti(0)[:, None]) * (1 + sn.zhel)
    return likelihood((sn.mags - 5 * np.log10(U)).T)


def evaluate(Pt, kind):
    return np.vstack([model(Pt[i : i + 128], kind) for i in range(0, len(Pt), 128)])


def lcd(lo, hi, n):
    x, w = roots_legendre(n)
    pts = (lo + (hi - lo) * (1 + x) / 2)[:, None]
    return logsumexp(evaluate(pts, "LCDM"), b=w[:, None] / 2, axis=0)


def draw(u):
    v = u[:, 0]

    def F(m):
        l = ndtr((0.1 - 0.34) / 0.06)
        r = ndtr((0.5 - 0.34) / 0.06)
        t = (m - 0.34) / 0.06
        return (
            0.3 * (m - 0.1) / 0.4 + 0.7 * (ndtr(t) - l) / (r - l),
            0.3 / 0.4 + 0.7 * np.exp(-t * t / 2) / (0.06 * np.sqrt(2 * np.pi) * (r - l)),
        )

    x = np.linspace(0.1, 0.5, 8193)
    m = np.interp(v, F(x)[0], x)
    for _ in range(3):
        q, p = F(m)
        m -= (q - v) / p
    q, p = F(m)
    assert max(abs(q - v)) < 1e-12
    # Uniform log k proposal with Jacobian for linear target
    k = 0.5 * np.exp(np.log(100) * u[:, 1])
    t = 0.2 + 0.55 * u[:, 2]
    base_weight = 1 / (0.4 * p)
    weights = {}
    for name, hi in [("k50", 50), ("k12", 12)]:
        w = base_weight * (k < hi) * np.log(100.0)
        weights[name] = w * k / (hi - 0.5)
        weights[name + "_log"] = w / np.log(hi / 0.5)
        assert (
            abs(weights[name].mean() - 1) < 0.01 and abs(weights[name + "_log"].mean() - 1) < 0.01
        )
    return np.c_[m, k, t], weights


def summary(y, density):
    data = {}
    for name, t in density.items():
        w = t[:, None] / len(t)
        z = logsumexp(y, axis=0, b=w)
        s = np.exp(y - z) * w
        assert np.allclose(s.sum(0), 1.0, atol=1.0e-10, rtol=0.0)
        D = data[name] = dict(log_z=z.tolist(), ess_min=float(min(1 / (s * s).sum(0))), score={})
        for l, ref in refs.items():
            B = z - ref
            folds = -2 * (B[0] - B[1:]).reshape(-1, 5)
            D["score"][l] = dict(
                ln_B_all=float(B[0]), sum=folds.sum(axis=1).tolist(), per_fold=folds.tolist()
            )
    return data


out["control"] = verify()
refs = {}
for label, lo, hi in [("common", 0.10, 0.50), ("original", 0.05, 0.60)]:
    A = lcd(lo, hi, 192)
    B = lcd(lo, hi, 480)
    err = max(abs(B - A))
    assert err < 1.0e-7
    refs[label] = B
    out[label] = dict(dmax=err, log_z=B.tolist())
print("CHECKED", out["control"], round(time.monotonic() - tic, 2), flush=True)
rows = []
weights = []
for seed in seeds:
    pts, w = draw(qmc.Sobol(3, scramble=True, seed=seed).random_base2(exp))
    rows.append(evaluate(pts, "CRM_I"))
    weights.append(w)
    print("SOBOL", seed, round(time.monotonic() - tic, 2), flush=True)
out["replicates"] = [summary(v, w) for v, w in zip(rows, weights)]
V = np.vstack(rows)
W = {k: np.concatenate([w[k] for w in weights]) for k in weights[0]}
idx = np.arange(len(V)) % (2**exp) < 2 ** (exp - 2)
out["coarse"] = summary(V[idx], {k: w[idx] for k, w in W.items()})
out["fine"] = summary(V, W)
for name, q in out["fine"].items():
    r = q["score"]["common"]
    C = out["coarse"][name]
    y = np.array([v[name]["score"]["common"]["sum"] for v in out["replicates"]])
    se = y.std(0, ddof=1) / np.sqrt(len(y))
    d = abs(np.array(C["score"]["common"]["sum"]) - r["sum"])
    q.update(delta=d.tolist(), se=se.tolist(), stable=bool(max(d) < 0.1 and max(se) < 0.05))
    print(
        name,
        round(q["ess_min"]),
        np.round(r["sum"], 4),
        round(max(d), 5),
        round(max(se), 5),
        q["stable"],
        flush=True,
    )
R = np.array(ranges)
out["limits"] = [R[:, 0].min(), R[:, 1].max(), R[:, 2].min(), R[:, 3].min(), R[:, 4].min()]
print("M_RANGE", out["limits"])
prev = json.loads(Path("cv_pred_15.json").read_text())
assert out["fine"] == prev["fine"] and out["replicates"] == prev["replicates"]
out.update(runtime_s=time.monotonic() - tic, n=len(V))
f = Path("cv_offset.json")
assert not f.exists()
f.write_text(json.dumps(out, indent=2, allow_nan=False) + "\n")
print("OFFSETS_OK", exp, round(out["runtime_s"]), flush=True)
