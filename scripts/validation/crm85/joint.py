"""Audit the flat CRM-I branch. Exploratory supernovae-only and joint analyses.
See README.md. All offsets are profiled. Historical defects: negative controls ONLY.
"""

import json, time, datetime as dt, platform
from pathlib import Path
import numpy as np
from scipy.integrate import cumulative_simpson, cumulative_trapezoid
from scipy.linalg import solve_triangular, cholesky
from scipy.optimize import differential_evolution, least_squares, minimize_scalar
from scipy.interpolate import CubicSpline
import fit as bao
from fetch_sn import get_inputs

BOX = dict(bao.BASE)
BOX["a_times_H"] = BOX["CRM_I"]
BOX["z_direct"] = BOX["QCD_EXP"]
REPL = {"LCDM": [(0.05, 0.60)], "CRM_I": [(0.10, 0.50), (0.5, 50), (0.20, 0.75)]}
T0 = time.monotonic()
snfiles = get_inputs(False)
tab = np.genfromtxt(
    "SN.dat", names=True, usecols=("zHD", "zHEL", "m_b_corr", "m_b_corr_err_DIAG"), dtype=float
)
cut = tab["zHD"] > 0.01
assert len(tab) == 1701 and cut.sum() == 1590
z, zhel, mags, sig = [tab[k][cut] for k in tab.dtype.names]
assert (sig > 0).all() and np.isfinite(np.array([z, zhel, mags, sig])).all()
raw = np.loadtxt("SN.cov")
assert int(raw[0]) == 1701
Kept = raw[1:].reshape(1701, 1701)[cut][:, cut]
asym = abs(Kept - Kept.T).max()
assert asym < 3.1e-8
cov = (Kept + Kept.T) / 2
L = cholesky(cov, lower=True)
Lb = cholesky(bao.C, lower=True)


def white(a, w=L):
    return solve_triangular(w, a, lower=True, check_finite=False)


# Historical wrong association uses the unsorted covariance with sorted SN.
idx = np.argsort(z, kind="quicksort")
assert (idx != np.arange(len(idx))).any()
grid = {}


def magnitude(kind, p, method="simpson", hel=True, N=2000):
    if N not in grid:
        grid[N] = np.linspace(0, z.max() * 1.05, N)
    g = grid[N]
    inverse = 1 / bao.expansion(g, kind, p)
    if method == "legacy":
        integ = np.cumsum(inverse) * g[1]
        integ[0] = 0
        dist = np.interp(z, g, integ)
    elif method == "trap":
        dist = np.interp(z, g, cumulative_trapezoid(inverse, g, initial=0))
    elif method == "simpson":
        integ = cumulative_simpson(inverse, dx=g[1], initial=0)
        dist = CubicSpline(g, integ)(z)
    else:
        raise ValueError(method)
    return 5 * np.log10((1 + (zhel if hel else z)) * dist)


def sn_chi(kind, p, mode="full", method="simpson", hel=True, N=2000):
    delta = mags - magnitude(kind, p, method, hel, N)
    if mode == "diag":
        v, a = delta / sig, ones_diag
    elif mode == "wrong":
        v, a = white(delta[idx]), ones
    elif mode == "full":
        v, a = white(delta), ones
    else:
        raise ValueError(mode)
    offset = (v @ a) / (a @ a)
    return v - offset * a, offset


ones = white(np.ones(len(z)))
ones_diag = 1 / sig
bobs = white(bao.Y, Lb)


def calc(kind, p, dataset, **kw):
    if dataset == "bao":
        r, offset = np.empty(0), None
    else:
        r, offset = sn_chi(kind, p, **kw)
    alpha = None
    br = np.empty(0)
    if dataset != "sn":
        v = white(bao.distances(kind, p), Lb)
        alpha = (v @ bobs) / (v @ v)
        br = alpha * v - bobs
    return np.concatenate([r, br]), dict(
        chi2_sn=r @ r, chi2_bao=br @ br, M=offset, hrd=None if alpha is None else 2997.92458 / alpha
    )


def opt(kind, box, dataset="sn", seeds=bao.SEEDS, pt=None, **kw):
    def res(t):
        return calc(kind, t, dataset, **kw)[0]

    def obj(t):
        v = res(t)
        return v @ v

    attempts = []
    if pt is not None:
        theta = np.array(pt)
    elif len(box) == 1:
        v = minimize_scalar(
            lambda t: obj([t]), bounds=box[0], method="bounded", options={"xatol": 1e-12}
        )
        assert v.success
        theta = np.array([v.x])
    else:
        for seed in seeds:
            raw = differential_evolution(
                obj,
                box,
                seed=seed,
                tol=1.0e-9,
                atol=1.0e-9,
                maxiter=240,
                popsize=10,
                polish=False,
                workers=1,
            )
            ref = least_squares(
                res,
                raw.x,
                bounds=np.array(box).T,
                ftol=1e-13,
                xtol=1e-13,
                gtol=1e-13,
                max_nfev=1000,
                x_scale="jac",
            )
            assert ref.success
            attempts.append(
                dict(
                    seed=seed,
                    global_converged=bool(raw.success),
                    global_chi2=raw.fun,
                    params=ref.x.tolist(),
                    chi2=obj(ref.x),
                )
            )
        theta = np.array(min(attempts, key=lambda a: a["chi2"])["params"])
    v, info = calc(kind, theta, dataset, **kw)
    k = (0 if pt is not None else len(box)) + (2 if dataset == "joint" else 1)
    chi = v @ v
    flags = (
        []
        if pt is not None
        else [
            j
            for j, (lo, hi) in enumerate(box)
            if min(theta[j] - lo, hi - theta[j]) < 1e-5 * (hi - lo)
        ]
    )
    info.update(
        params=theta.tolist(),
        chi2=chi,
        k=k,
        nominal_aic=chi + 2 * k,
        boundary_indices=flags,
        attempts=attempts,
    )
    return info


def suite(kinds, **kw):
    rows = {}
    for name, b in kinds.items():
        rec = rows[name] = opt(name, b, **kw)
        print(
            name,
            round(rec["chi2"], 6),
            [round(x, 6) for x in rec["params"]],
            rec["boundary_indices"],
            flush=True,
        )
    return bao.compare(rows, rows["LCDM"])


def run():
    report = dict(
        start_utc=dt.datetime.now(dt.timezone.utc).isoformat(),
        inputs=snfiles,
        scripts={s: bao.digest(s) for s in ("fetch_sn.py", "joint.py", "fit.py", "verify.py")},
        box=BOX,
        historical_bounds=REPL,
        n=len(z),
        asymmetry=asym,
        rows_displaced=int((idx != np.arange(len(z))).sum()),
    )
    hist = report["historical"] = {}
    for mode, method, hel in [
        ("diag", "legacy", False),
        ("wrong", "legacy", False),
        ("full", "legacy", False),
        ("wrong", "trap", False),
        ("full", "trap", False),
        ("diag", "trap", False),
        ("diag", "simpson", True),
        ("full", "simpson", True),
    ]:
        key = mode + "_" + method + ("_hel" if hel else "_hd")
        print(key, flush=True)
        hist[key] = suite(REPL, seeds=[42, 131226], mode=mode, method=method, hel=hel)
    for name in ("bao", "sn", "joint"):
        print("MAIN", name, flush=True)
        report[name] = suite(BOX, dataset=name)
        if name == "sn":
            assert abs(report[name]["LCDM"]["params"][0] - 0.334) < 0.010, "Pantheon+ control"
    report["points"] = {
        k: opt(k, [], dataset="joint", pt=v) for k, v in dict(bao.FIXED, LCDM=[0.244]).items()
    }
    report["splits"] = {}
    for k in BOX:
        b, s, j = [report[block][k] for block in ("bao", "sn", "joint")]
        report["splits"][k] = dict(
            loss_joint=j["chi2"] - b["chi2"] - s["chi2"],
            sn_at_bao=calc(k, b["params"], "sn")[1]["chi2_sn"],
            bao_at_sn=calc(k, s["params"], "bao")[1]["chi2_bao"],
        )
    report["runtime_s"] = time.monotonic() - T0
    Path("joint.json").write_text(json.dumps(report, indent=2, allow_nan=False) + "\n")
    print("JOINT_OK", bao.digest("joint.json"), flush=True)


if __name__ == "__main__":
    run()
