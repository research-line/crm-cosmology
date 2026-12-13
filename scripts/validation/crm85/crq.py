"""CRQCM controls. See README.md. Positive expanding branch only."""

import json, sys, datetime as dt, time
import numpy as np
from pathlib import Path
from scipy.special import expit
from scipy.interpolate import CubicSpline
from scipy.linalg import solve_triangular, cho_solve, cholesky
from scipy.optimize import differential_evolution, least_squares
import marginal as base
from marginal import sn, bao

if not __debug__:
    raise RuntimeError("Assertions required")
files = "crq.py fit.py joint.py marginal.py fetch_sn.py cov.txt mean.txt SN.dat SN.cov inputs.json".split()


def hashes(extra=()):
    return {f: bao.digest(f) for f in files + list(extra)}


def now():
    return dt.datetime.now(dt.timezone.utc).isoformat()


M = [(0.05, 0.6)]
C = [(0.05, 12.0), (0.0, 1.2)]
G = [(0.0, 3.0), (0.05, 3.0)]
Z = [(0.0, 1.0)]
BOUNDS = dict(
    mix=M + C + G + Z,
    shared=M + C + Z,
    tied=M + G + Z,
    linked=M + G,
    CRM_I=M + C,
    QCD_EXP=M + G,
    a_times_H=M + C,
    LCDM=M,
)
ends = dict(mix=["CRM_I", "QCD_EXP"], shared=["CRM_I", "a_times_H"], tied=["linked", "QCD_EXP"])


def parts(kind, p):
    m = p[:, 0:1]
    if kind == "mix":
        k, t, q, d, w = (p[:, j : j + 1] for j in range(1, 6))
    elif kind == "shared":
        k, t, w = (p[:, j : j + 1] for j in range(1, 4))
        q = d = None
    elif kind in ("tied", "linked"):
        q, d = p[:, 1:2], p[:, 2:3]
        t, k = 1 / (1 + q), (1 + q) ** 2 / (2 * d)
        w = p[:, 3:4] if kind == "tied" else np.zeros_like(m)
    else:
        raise ValueError(kind)
    return m, k, t, q, d, w


def value(z, kind, p):
    if kind not in (*ends, "linked"):
        return base.value(z, kind, p)
    x = 1 + np.atleast_1d(z)
    m, k, t, q, d, w = parts(kind, p)
    a = 1 / x
    c = np.sinh(k * a) / np.sinh(k) * np.cosh(k * (1 - t)) / np.cosh(k * (a - t))
    g = c if kind == "shared" else expit((q - z) / d) / expit(q / d)
    b = (1 - m) * w * g
    D = m * x**3 + (1 - m) * (1 - w) * c
    return 0.5 * (b + np.sqrt(b * b + 4 * D))


def quantities(kind, p, ds="joint", grid=base.grid):
    p = np.atleast_2d(p)
    z = base.allz if ds == "joint" else (sn.z if ds == "sn" else bao.UZ)
    y = value(grid, kind, p)
    assert np.min(y) > 0 and np.max(np.abs(y[:, 0] - 1)) < 5.0e-13
    anti = CubicSpline(grid, 1 / y, axis=1, extrapolate=False).antiderivative()
    dist = anti(z) - anti(0)[:, None]
    S = B = None
    if ds != "bao":
        S = sn.mags[:, None] - 5 * np.log10(dist[:, : len(sn.z)] * (1 + sn.zhel)).T
    if ds != "sn":
        dm = dist[:, -len(bao.UZ) :][:, bao.IZ]
        dh = (1 / value(bao.UZ, kind, p))[:, bao.IZ]
        pred = np.where(bao.T == "DM_over_rs", dm, dh)
        pred[:, 0] = np.cbrt(bao.Z[0] * dh[:, 0] * dm[:, 0] ** 2)
        B = solve_triangular(sn.Lb, pred.T, lower=True, check_finite=False)
    return S, B


def profiles(kind, p, ds="joint", grid=base.grid):
    S, B = quantities(kind, p, ds, grid)
    v = []
    y = []
    if S is not None:
        U = solve_triangular(sn.L, S, lower=True, check_finite=False)
        M = base.marg(U, sn.ones[:, None], 15.0, 30.0)
        y.append(U - sn.ones[:, None] * M[1])
        v.extend(M)
    if B is not None:
        A = base.marg(sn.bobs[:, None], B, 5.0, 80.0)
        y.append(sn.bobs[:, None] - B * A[1])
        v.extend(A)
    return np.column_stack(v), np.vstack(y)


def check():
    rng = np.random.default_rng(1282225)
    log = {}
    for kind in ends:
        lo, hi = np.array(BOUNDS[kind]).T
        p = np.r_[rng.uniform(lo, hi, size=(1024, len(lo))), [lo, hi]]
        z = np.linspace(0, 2.4, 97)
        E = value(z, kind, p)
        assert np.min(E) > 0 and np.max(abs(E[:, 0] - 1)) < 1.0e-12
        m, k, t, q, d, w = parts(kind, p)
        a = 1 / (1 + z)
        c = (
            np.expm1(-2 * k * a)
            / np.expm1(-2 * k)
            * (1 + np.exp(-2 * k * (1 - t)))
            / (1 + np.exp(-2 * k * (a - t)))
        )
        g = c if kind == "shared" else (1 + np.exp(-q / d)) / (1 + np.exp((z - q) / d))
        r = E**2 - m / a**3 - (1 - m) * ((1 - w) * c + w * g * E)
        arr = [float(abs(r).max())]
        for j, h in enumerate(ends[kind]):
            u = p.copy()
            u[:, -1] = j
            v = u[:, :3] if kind != "mix" or j == 0 else u[:, [0, 3, 4]]
            arr.append(float(abs(value(z, kind, u) - value(z, h, v)).max()))
        assert max(arr) < 2.0e-12
        log[kind] = arr
    return log


def run(kind, ds, fixed=None, starts=(), global_search=2):
    box = np.array(BOUNDS[kind])
    if fixed != None:
        box = box[:-1]
    lo, hi = box.T
    indexes = [
        j
        for j in (
            [1, 4]
            if kind == "mix"
            else [1]
            if kind in ("CRM_I", "shared", "a_times_H")
            else [2]
            if kind in ("tied", "linked", "QCD_EXP")
            else []
        )
    ]

    def pt(x):
        x = np.atleast_2d(x)
        p = lo + x * (hi - lo)
        for j in indexes:
            p[:, j] = lo[j] * np.exp(np.log(hi[j] / lo[j]) * x[:, j])
        return p if fixed is None else np.c_[p, np.full(len(p), fixed)]

    def inv(p):
        p = np.asarray(p)[: len(lo)]
        x = (p - lo) / (hi - lo)
        for j in indexes:
            x[j] = np.log(p[j] / lo[j]) / np.log(hi[j] / lo[j])
        return x.clip(0, 1)

    def score(x):
        r = profiles(kind, pt(x.T), ds)[1]
        return (r * r).sum(0)

    def residual(x):
        return profiles(kind, pt(x), ds)[1][:, 0]

    trials = []
    raw = []
    for seed in [14791, 85421, 6815][:global_search]:
        res = differential_evolution(
            score,
            [(0.0, 1.0)] * len(lo),
            seed=seed,
            tol=3e-8,
            atol=1e-8,
            maxiter=165,
            popsize=9,
            updating="deferred",
            vectorized=True,
            polish=False,
        )
        trials.append(res.x)
        raw.append(
            dict(
                seed=seed,
                nit=res.nit,
                converged=bool(res.success),
                chi2=res.fun,
                p=pt(res.x)[0].tolist(),
            )
        )
    trials.extend(inv(p) for p in starts)
    trials.append(np.full(len(lo), 0.5))
    a = []
    for x in trials:
        res = least_squares(
            residual, x, bounds=(0, 1), xtol=5.0e-11, ftol=1.0e-13, gtol=2.0e-9, max_nfev=300
        )
        p = pt(res.x)
        v, r = profiles(kind, p, ds)
        c = (r * r).sum()
        a.append(
            dict(
                p=p[0].tolist(),
                chi2=c,
                active=res.active_mask.tolist(),
                success=bool(res.success),
                nfev=res.nfev,
                opt=res.optimality,
            )
        )
    a.sort(key=lambda t: t["chi2"])
    top = a[0]
    v, r = profiles(kind, top["p"], ds, np.linspace(0, base.grid[-1], 16001))
    chi = np.sum(r * r)
    assert abs(chi - top["chi2"]) < 5.0e-5
    return dict(p=top["p"], chi2=chi, full=v[0].tolist(), trials=a, de=raw)


def entry(target):
    tic = time.monotonic()
    out = dict(start=now(), hashes=hashes(), bounds=BOUNDS, check=check(), models={})
    for ds in ("joint", "sn", "bao"):
        results = out["models"][ds] = {}
        parents = list(
            dict.fromkeys(
                ["LCDM"] + ([x for k in ends for x in ends[k]] if target == "all" else ends[target])
            )
        )
        for kind in parents:
            ref = []
            if ds == "joint" and kind in base.ref["joint"]:
                ref = [base.ref[ds][kind]["params"]]
            # The endpoint fit is always rerun on identical bounds.
            results[kind] = run(kind, ds, None, ref, 1 if kind == "LCDM" else 2)
            print(
                ds,
                kind,
                round(results[kind]["chi2"], 6),
                round(time.monotonic() - tic, 1),
                flush=True,
            )
        for kind in list(ends) if target == "all" else [target]:
            e0, e1 = (results[j] for j in ends[kind])
            p0, p1 = e0["p"], e1["p"]
            if kind == "mix":
                p0 = p0 + p1[1:]
                p1 = [p1[0]] + p0[1:3] + p1[1:]
            curve = {
                "0": dict(chi2=e0["chi2"], p=p0 + [0.0]),
                "1": dict(chi2=e1["chi2"], p=p1 + [1.0]),
            }
            s0 = p0 + [0.0]
            s1 = p1 + [1.0]
            trials = [s0, s1]
            for f in (0.5, 0.25, 0.75):
                fixed = run(kind, ds, f, trials, 1)
                curve[str(f)] = fixed
                trials.append(fixed["p"])
            free = run(kind, ds, None, trials, 3)
            best = min([free] + list(curve.values()), key=lambda x: x["chi2"])
            assert best["chi2"] <= min(e0["chi2"], e1["chi2"]) + 1e-7
            for u in curve.values():
                if len(u["p"]) == len(BOUNDS[kind]):
                    s, r = profiles(kind, u["p"], ds, np.linspace(0, base.grid[-1], 16001))
                    assert abs((r * r).sum() - u["chi2"]) < 1.0e-6
            results[kind] = dict(free=free, curve=curve, p=best["p"], chi2=best["chi2"])
            print(
                ds,
                kind,
                round(best["chi2"], 6),
                np.round(best["p"], 6),
                [round(curve[k]["chi2"], 5) for k in ["0", "0.25", "0.5", "0.75", "1"]],
                round(time.monotonic() - tic, 1),
                flush=True,
            )
    out.update(runtime_s=time.monotonic() - tic, end=now())
    with open("crq_profile_" + target + ".json", "x") as h:
        json.dump(out, h, indent=2, allow_nan=False, default=lambda v: v.item())
    print("PROFILE_OK", target, flush=True)


if __name__ == "__main__":
    entry(sys.argv[1])
