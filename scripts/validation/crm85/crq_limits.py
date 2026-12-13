"""Sensitivity of the profile at active bounds. Joint SN+BAO only."""

from pathlib import Path
import numpy as np
from scipy.optimize import least_squares, differential_evolution
import json, time, sys
from crq import base, hashes, profiles, now
import crq as c
from crq_plus import mapped
from verify_crq import independent

if not __debug__:
    raise RuntimeError("Assertions required")
box = c.BOUNDS
BOUNDS = {**box, "carbon": c.M + c.C + c.Z, "carbon_end": c.M + c.C}


def phys(kind, p):
    return mapped(kind, np.atleast_2d(p))[0] if kind.startswith("carbon") else np.asarray(p)


def evaluate_fit(kind, p, ds, grid=None):
    if grid is None:
        grid = (
            np.linspace(0, base.grid[-1], 6001)
            if kind == "mix" and BOUNDS[kind][4][0] < 0.05
            else base.grid
        )
    if kind.startswith("carbon"):
        return profiles("mix", mapped(kind, np.atleast_2d(p)), ds, grid)
    return profiles(kind, p, ds, grid)


def run(kind, ds, fixed=None, starts=(), global_search=2):
    box = np.array(BOUNDS[kind])
    if fixed is not None:
        box = box[:-1]
    lo, hi = box.T
    indexes = [
        j
        for j in (
            [1, 4]
            if kind == "mix"
            else [1]
            if kind in ("CRM_I", "shared", "a_times_H", "carbon", "carbon_end")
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
        r = evaluate_fit(kind, pt(x.T), ds)[1]
        return (r * r).sum(0)

    def residual(x):
        return evaluate_fit(kind, pt(x), ds)[1][:, 0]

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
        v, r = evaluate_fit(kind, p, ds)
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
    v, r = evaluate_fit(kind, top["p"], ds, np.linspace(0, base.grid[-1], 32001))
    chi = np.sum(r * r)
    assert abs(chi - top["chi2"]) < 5.0e-5
    return dict(p=top["p"], chi2=chi, full=v[0].tolist(), trials=a, de=raw)


if __name__ == "__main__":
    tic = time.monotonic()
    files = "crq_profile_all.json crq_limits.py crq_plus.py crq_int.py verify_crq.py".split()
    data = json.loads(Path(files[0]).read_text())
    out = dict(utc=now(), inputs=hashes(files), profiles={})
    joints = data["models"]["joint"]

    def record(label, k, r):
        p = phys(k, r["p"])
        s, a, vals, hh = independent("mix" if k.startswith("carbon") else k, p, False)
        diff = abs(s[0] + a[0] - r["chi2"])
        print(label, r["chi2"], np.round(p, 6), diff, round(time.monotonic() - tic, 2), flush=True)
        assert diff < 1.0e-4
        out["profiles"][label] = dict(
            **r, box=BOUNDS[k], physical=p.tolist(), direct_delta=diff, hist=hh
        )

    r = run("carbon_end", "joint", global_search=3)
    record("carbon_end", "carbon_end", r)
    r0 = joints["CRM_I"]["p"] + [0.0]
    r1 = r["p"] + [1.0]
    cr = run("carbon", "joint", starts=[r0, r1], global_search=3)
    record("carbon", "carbon", cr)
    best = [joints["mix"]["p"]] + [r["p"] for r in joints["mix"]["curve"].values()]
    for hi, top, dlo in [
        (12, 3, 0.10),
        (12, 3, 0.01),
        (50, 3, 0.10),
        (50, 3, 0.05),
        (50, 3, 0.01),
        (50, 5, 0.05),
    ]:
        BOUNDS["mix"] = c.M + [(0.05, hi), (0.0, 1.2), (0.0, top), (dlo, top)] + c.Z
        r = run("mix", "joint", starts=best, global_search=3)
        best.append(r["p"])
        record("k%d_q%d_d%03d" % (hi, top, round(100 * dlo)), "mix", r)
    out.update(runtime_s=time.monotonic() - tic)
    with open("crq_limits.json", "x") as h:
        json.dump(out, h, indent=2, allow_nan=False, default=lambda u: u.item())
    print("LIMITS_OK")
