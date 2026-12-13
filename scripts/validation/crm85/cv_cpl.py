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
files = "cv_cpl.py cv_vier.py cv_pred.py mar_LCDM.json paper2.py cov.txt mean.txt cv_v3.py cv_v3.json marginal.py fit.py joint.py SN.dat SN.cov".split()
from scipy.special import ndtri

kind = sys.argv[2]
assert kind in ["CPL_DESI", "CPL_BOX"]
seeds = [57850, 483280, 390761, 24668, 142728, 51338, 53000, 88024]
exp = int(sys.argv[3])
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


def score(Q, z, h):
    v = 23.8 + z / h
    b = np.sqrt(h)
    mass = ndtr((30 - v) * b) - ndtr((15 - v) * b)
    assert np.min(mass) > 0.9999999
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


# First 36 columns for SN alone. Last 36 with BAO in the training data.
def value(grid, kind, P):
    if kind == "LCDM":
        return base.value(grid, kind, P)
    m, w, a = (x[:, None] for x in P.T)
    z = np.atleast_1d(grid)
    x = 1 + z
    return np.sqrt(
        m * x**3 + (1 - m) * np.exp(3 * ((1 + w) * np.log1p(z) + a * (np.log1p(z) - z / x)))
    )


def model(Pt, kind):
    anti = base.CubicSpline(
        base.grid, 1 / value(base.grid, kind, Pt), axis=1, extrapolate=False
    ).antiderivative()
    dist = anti(base.allz) - anti(0)[:, None]
    mag = 5 * np.log10(dist[:, :n] * (1 + sn.zhel))
    V = likelihood((sn.mags - mag).T)
    dm = dist[:, n:][:, bao.IZ]
    dh = (1 / value(bao.UZ, kind, Pt))[:, bao.IZ]
    D = np.where(bao.T == "DM_over_rs", dm, dh)
    D[:, 0] = np.cbrt(bao.Z[0] * dh[:, 0] * dm[:, 0] ** 2)
    B = solve_triangular(sn.Lb, D.T, lower=True, check_finite=False)
    b = base.marg(sn.bobs[:, None], B, 5.0, 80.0)[3]
    assert np.isfinite(V).all() and np.isfinite(b).all()
    return np.column_stack([V, V + b[:, None]])


def evaluate(Pt, kind):
    return np.vstack([model(Pt[i : i + 128], kind) for i in range(0, len(Pt), 128)])


def lcd(h):
    x, w = roots_legendre(h)
    pts = (0.05 + 0.55 * (1 + x) / 2)[:, None]
    return logsumexp(evaluate(pts, "LCDM"), b=w[:, None] / 2, axis=0)


def raw(V, density):
    data = {}
    for name, p in density.items():
        w = p[:, None] / len(p)
        z = logsumexp(V, axis=0, b=w)
        s = np.exp(V - z) * w
        assert np.allclose(s.sum(0), 1.0, atol=2.0e-10, rtol=0.0)
        data[name] = dict(z=z, ess=1 / (s * s).sum(0), count=w.sum())
    return data


def details(z):
    B = (z - R).reshape(2, 36)
    folds = -2 * (B[:, 0:1] - B[:, 1:]).reshape(2, -1, 5)
    return dict(
        ln_B_all=B[:, 0].tolist(), score=folds.sum(axis=2).tolist(), per_fold=folds.tolist()
    )


def merge(rows):
    data = {}
    for name in rows[0]:
        parts = [r[name] for r in rows]
        m = len(rows)
        Z = np.array([p["z"] for p in parts])
        z = logsumexp(Z, axis=0) - np.log(m)
        ess = 1 / np.sum(np.exp(2 * (Z - z)) / np.array([p["ess"] for p in parts]) / m**2, axis=0)
        prior = np.mean([p["count"] for p in parts])
        assert abs(prior - 1) < 0.01
        data[name] = dict(
            log_z=z.tolist(), ess_min=float(min(ess)), prior=float(prior), **details(z)
        )
    return data


def mixture(u, lo, hi, mu, w, f):
    left = ndtr((lo - mu) / w)
    right = ndtr((hi - mu) / w)
    assert np.min(right - left) > 0.02

    def fd(x):
        t = (x - mu) / w
        z = f * (x - lo) / (hi - lo) + (1 - f) * (ndtr(t) - left) / (right - left)
        dens = f / (hi - lo) + (1 - f) * np.exp(-0.5 * t * t) / (
            w * np.sqrt(2 * np.pi) * (right - left)
        )
        return z, dens

    l = np.zeros_like(u) + lo
    r = np.zeros_like(u) + hi
    for _ in range(44):
        y = (l + r) / 2
        ok = fd(y)[0] < u
        l = np.where(ok, y, l)
        r = np.where(ok, r, y)
    y = (l + r) / 2
    z, d = fd(y)
    assert max(abs(z - u)) < 1.0e-11
    return y, d


def draw(u):
    m, p = mixture(u[:, 0], 0.05, 0.60, 0.325, 0.075, 0.25)
    cond = kind == "CPL_DESI"
    w, q = mixture(u[:, 1], -3.0, 1.0 if cond else 0.0, -0.84, 0.4, 0.32)
    lo = -3.0 if cond else -5.0
    hi = np.minimum(2.0, -w) if cond else 3.0
    a, r = mixture(u[:, 2], lo, hi, np.clip(-0.65 - 3.6 * (w + 0.84), lo, hi), 1.2, 0.36)
    W = 1 / (0.55 * p * q * r * (15.5 if cond else 24.0))
    if cond:
        assert np.max(w + a) < 0
    return np.c_[m, w, a], {"base": W}


def check2(P):
    g = np.linspace(0, 2.4, 401)
    h = value(g, kind, P)
    other = np.array([bao.expansion(g, "CPL", p) for p in P])
    lim = P.copy()
    lim[:, 1] = -1
    lim[:, 2] = 0
    err = max(
        np.max(abs(other / h - 1)), np.max(abs(value(g, kind, lim) - base.value(g, "LCDM", P)))
    )
    assert err < 1.0e-12
    return float(err)


out["control"] = verify()
out["formula"] = []
out["kind"] = kind
A = lcd(192)
R = lcd(768)
err = max(abs(R - A))
out["lcd"] = dict(dmax=err, log_z=R.tolist())
exp_lcd = np.array(json.loads(Path("mar_LCDM.json").read_text())["fine"]["base"]["log_z"])[[0, 2]]
assert err < 1.0e-7 and max(abs(R[[0, 36]] - exp_lcd)) < 1.0e-7
print("CHECKED", kind, out["control"], round(time.monotonic() - tic, 2), flush=True)
rows = []
coarse = []
mini = []
for seed in seeds:
    pts, w = draw(qmc.Sobol(3, scramble=True, seed=seed).random_base2(exp))
    out["formula"].append(check2(pts[:512]))
    V = evaluate(pts, kind)
    d = raw(V, w)
    rows.append(d)
    cut = len(V) // 4
    coarse.append(raw(V[:cut], {k: v[:cut] for k, v in w.items()}))
    mini.append({k: details(v["z"])["score"] for k, v in d.items()})
    print(kind, seed, round(time.monotonic() - tic, 2), flush=True)
out["replicates"] = mini
out["coarse"] = merge(coarse)
out["fine"] = merge(rows)

for name, a in out["fine"].items():
    c = out["coarse"][name]
    y = np.array([v[name] for v in mini])
    se = y.std(0, ddof=1) / np.sqrt(len(y))
    d = abs(np.array(c["score"]) - a["score"])
    a.update(
        delta=d.tolist(),
        se=se.tolist(),
        stable=bool(d.max() < 0.1 and se.max() < 0.05 and a["ess_min"] > 500),
    )
    print(
        kind,
        name,
        round(a["ess_min"]),
        np.round(np.array(a["score"])[:, [1, 6]], 4).tolist(),
        round(d.max(), 5),
        round(se.max(), 5),
        a["stable"],
        flush=True,
    )
out.update(runtime_s=time.monotonic() - tic, n=len(seeds) * 2**exp)
f = Path("cv_cpl_" + kind + "_" + str(exp) + ".json")
assert not f.exists()
f.write_text(json.dumps(out, indent=2, allow_nan=False) + "\n")
print("CPL_OK", kind, exp, round(out["runtime_s"]), flush=True)
