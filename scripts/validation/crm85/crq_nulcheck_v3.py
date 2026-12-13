"""Constant controls. Joint profile, independent adaptive checks and comparison at fixed parameters."""

import time, sys, math, json
import numpy as np
from pathlib import Path
from scipy.linalg import solve_triangular
from scipy.integrate import quad
from scipy.optimize import least_squares, differential_evolution
from crq_null_v2 import BOUNDS, value, quantities, base, sn, bao, now, hashes, files, evaluate
from verify_marginal import numeric
from verify_sn import z, hel, mags, sym
import verify as b
import crq as c
import verify_crq
from verify_crq import independent

src = json.loads(Path("cv_v3.json").read_text())
verify_crq.ix = [
    r["held"] for k, s in src["sets"].items() if "conditional" in s["summary"] for r in s["folds"]
]
assert len(verify_crq.ix) == 35
from crq_plus import mapped

tic = time.monotonic()
if not __debug__:
    raise RuntimeError("Assertions required")


def prof(shape, p):
    S, B = quantities(shape, np.atleast_2d(p))
    U = solve_triangular(sn.L, S, lower=True, check_finite=False)
    M = base.marg(U, sn.ones[:, None], 15.0, 30.0)
    A = base.marg(sn.bobs[:, None], B, 5.0, 80.0)
    return np.vstack([U - sn.ones[:, None] * M[1], sn.bobs[:, None] - B * A[1]])


def fit(shape, extra):
    def f(x):
        return np.sum(prof(shape, x.T) ** 2, axis=0)

    def r(x):
        return prof(shape, x)[:, 0]

    box = BOUNDS[shape]
    trials = []
    raw = []
    for seed in [24654, 8091, 8312]:
        fit = differential_evolution(
            f,
            box,
            seed=seed,
            tol=2e-8,
            atol=2e-8,
            maxiter=180,
            popsize=11,
            vectorized=True,
            polish=False,
            updating="deferred",
        )
        trials.append(fit.x)
        raw.append([fit.x.tolist(), fit.fun, bool(fit.success)])
    rows = []
    for p in trials + extra:
        res = least_squares(
            r,
            np.array(p).clip(*box.T),
            bounds=box.T,
            ftol=1.0e-13,
            xtol=1.0e-10,
            gtol=1.0e-9,
            max_nfev=300,
        )
        rows.append(
            dict(
                p=res.x.tolist(),
                chi2=2 * res.cost,
                success=bool(res.success),
                active=res.active_mask.tolist(),
            )
        )
    rows.sort(key=lambda t: t["chi2"])
    return dict(p=rows[0]["p"], chi2=rows[0]["chi2"], raw=raw, rows=rows)


def validate(shape, P):
    m, u, v, w = map(float, P)
    q, d = (1 - v, 0.5 / u) if shape == "tgc" else (u, v)

    def inv(z):
        exp = (1 + math.exp(-q / d)) / (1 + math.exp((z - q) / d))
        ratio = (1 - m) * w * exp
        h = m * (1 + z) ** 3 + (1 - m) * (1 - w)
        return (
            1 / math.sqrt(h + ratio)
            if shape == "g"
            else 1 / (ratio / 2 + math.sqrt(h + ratio**2 / 4))
        )

    def dist(z):
        r, e = quad(
            inv, 0, float(z), points=[q] if 0 < q < z else [], epsabs=5.0e-13, epsrel=5.0e-13
        )
        assert e < 1.0e-9
        return r

    y = mags - 5 * np.log10((1 + hel) * np.array([dist(v) for v in z]))
    dm = np.array([dist(r) for r in b.z])
    dh = np.array([inv(float(r)) for r in b.z])
    D = np.where([t[2][:2] == "DM" for t in b.data], dm, dh)
    D[0] = (b.z[0] * dh[0] * dm[0] ** 2) ** (1 / 3)
    a = numeric(b.obs, D, b.cov, 5, 80)
    s = numeric(y, np.ones_like(y), sym, 15, 30)
    ref = np.r_[s[0] + a[0], s[-1], s[-1] + a[-1], a[-1]]
    obs = np.r_[(prof(shape, P) ** 2).sum(), evaluate(np.atleast_2d(P), shape)[0, [0, 36, -1]]]
    diff = max(abs(ref - obs))
    return dict(p=np.array(P).tolist(), diff=diff, ref=ref.tolist())


out = dict(
    start=now(),
    inputs=hashes(
        files
        + [
            "crq_limits.json",
            "crq_profile_all.json",
            "crq_nulcheck_v3.py",
            "verify_crq.py",
            "verify_marginal.py",
            "verify.py",
            "verify_sn.py",
            "crq_plus.py",
        ]
    ),
    checks={},
    cases={},
    matched={},
)
source = json.loads(Path("crq_limits.json").read_text())["profiles"]
CP = source["carbon"]["physical"]
MP = json.loads(Path("crq_profile_all.json").read_text())["models"]["joint"]["mix"]["p"]
for name, p in [("tgc", CP), ("eg", MP)]:
    m, k, t, q, d, w = p
    u = np.array([m, k, t, w]) if name == "tgc" else np.array([m, q, d, w])
    C = base.value(np.array([2.33]), "CRM_I", np.array([[m, k, t]]))[0, 0]
    C = (C * C - m * 3.33**3) / (1 - m)
    Y = c.value(base.grid, "mix", np.atleast_2d(p))
    H = value(base.grid, name, u[None, :])
    a = base.CubicSpline(base.grid, 1 / Y, axis=1).antiderivative()
    b0 = base.CubicSpline(base.grid, 1 / H, axis=1).antiderivative()
    rel = abs((a(base.allz) - a(0)[:, None]) / (b0(base.allz) - b0(0)[:, None]) - 1)
    out["matched"][name] = dict(
        p=p,
        reduced=u.tolist(),
        max_change_C=1 - C,
        dH_grid=max(abs(Y / H - 1)[0]),
        dD_points=np.max(rel),
        chi2_null=(prof(name, u) ** 2).sum(),
        chi2_original=(c.profiles("mix", p)[1] ** 2).sum(),
    )
    print(name, out["matched"][name], flush=True)
for name in BOUNDS:
    guessed = out["matched"]["eg" if name == "g" else name]["reduced"]
    best = fit(name, [guessed, [0.31, 1.0, 0.51, 0.1], [0.31, 0.45, 0.54, 1.0]])
    out["cases"][name] = best
    pts = [best["p"], guessed, BOUNDS[name][:, 0], BOUNDS[name][:, 1], np.mean(BOUNDS[name], 1)]
    out["checks"][name] = [validate(name, u) for u in pts]
    print(name, best["chi2"], best["p"], flush=True)
for kind in ["carbon", "carbon_end", "wide"]:
    import crq_plus as pl

    p = np.asarray(pl.BOUNDS[kind])
    u = np.array([p[:, 0], p[:, 1], np.mean(p, 1)])
    obs = pl.evaluate(u, kind)
    for i, pt in enumerate(mapped(kind, u)):
        _, _, ref, _ = independent("mix", pt, True)
        d = max(abs(ref - obs[i]))
        out["checks"].setdefault(kind, []).append(dict(p=pt.tolist(), diff=d))
worst = max(a["diff"] for t in out["checks"].values() for a in t)
out.update(
    max_diff=worst, n=sum(map(len, out["checks"].values())), runtime_s=time.monotonic() - tic
)
print("WORST", worst, flush=True)
assert worst < 1.0e-4
with open("crq_nulcheck.json", "x") as f:
    json.dump(out, f, indent=2, allow_nan=False, default=lambda u: u.tolist())
print("NULL_CHECK_OK")
