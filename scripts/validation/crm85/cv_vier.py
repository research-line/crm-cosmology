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
files = "cv_vier.py cv_pred.py marginal_focus.py mar_LCDM.json cov.txt mean.txt cv_v3.py cv_v3.json marginal.py fit.py joint.py SN.dat SN.cov".split()
seeds = [825, 1503, 72791, 95413, 707972, 500007, 4266, 571205]
import marginal_focus as q

kind = sys.argv[2]
assert kind in ["CRM_I", "QCD_EXP", "a_times_H", "z_direct"]
previous = "mar2_" + kind + ".json"
files.append(previous)
ref = json.loads(Path(previous).read_text())
seeds = q.seeds
assert seeds == ref["seeds"] and all(bao.digest(k) == v for k, v in ref["inputs"].items())
exp = int(sys.argv[3])
assert exp >= ref["power"]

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
def model(Pt, kind):
    anti = base.CubicSpline(
        base.grid, 1 / base.value(base.grid, kind, Pt), axis=1, extrapolate=False
    ).antiderivative()
    dist = anti(base.allz) - anti(0)[:, None]
    mag = 5 * np.log10(dist[:, :n] * (1 + sn.zhel))
    V = likelihood((sn.mags - mag).T)
    dm = dist[:, n:][:, bao.IZ]
    dh = (1 / base.value(bao.UZ, kind, Pt))[:, bao.IZ]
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


out["control"] = verify()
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
pilot = []
mini = []
for seed in seeds:
    pts, rho = q.draw(kind, qmc.Sobol(3, scramble=True, seed=seed).random_base2(exp))
    V = evaluate(pts, kind)
    w = {k: v / rho for k, v in base.priors(kind, pts).items()}
    d = raw(V, w)
    rows.append(d)
    cut = len(V) // 4
    coarse.append(raw(V[:cut], {k: v[:cut] for k, v in w.items()}))
    nx = 2 ** ref["power"]
    pilot.append(d if nx == len(V) else raw(V[:nx], {k: v[:nx] for k, v in w.items()}))
    mini.append({k: details(v["z"])["score"] for k, v in d.items()})
    print(kind, seed, round(time.monotonic() - tic, 2), flush=True)
out["replicates"] = mini
out["coarse"] = merge(coarse)
out["fine"] = merge(rows)
old = merge(pilot)
for name, a in out["fine"].items():
    gap = abs(np.array(old[name]["ln_B_all"]) - np.array(ref["fine"][name]["lnB"])[[0, 2]])
    assert max(gap) < 1.0e-7, (name, gap)
    c = out["coarse"][name]
    y = np.array([v[name] for v in mini])
    se = y.std(0, ddof=1) / np.sqrt(len(y))
    d = abs(np.array(c["score"]) - a["score"])
    a.update(
        delta=d.tolist(),
        se=se.tolist(),
        replay=gap.tolist(),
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
f = Path("cv_vier_" + kind + "_" + str(exp) + ".json")
assert not f.exists()
f.write_text(json.dumps(out, indent=2, allow_nan=False) + "\n")
print("VIER_OK", kind, exp, round(out["runtime_s"]), flush=True)
