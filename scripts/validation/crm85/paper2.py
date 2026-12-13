"""Audit of the five Paper II SN rows. See README.md."""

import datetime as dt, json, time, sys
from pathlib import Path
import numpy as np
from scipy.integrate import cumulative_simpson
from scipy.interpolate import CubicSpline
from scipy.optimize import least_squares, differential_evolution
import fit as bao
import joint as sn

start = time.monotonic()
BOX = {
    "LCDM": [(0.05, 0.60)],
    "CRM_I": [(0.10, 0.50), (0.5, 50), (0.2, 0.75)],
    "A": [(0.1, 100), (0.05, 0.95)],
    "B": [(0.03, 0.07), (0.1, 100), (0.05, 0.95)],
    "C": [(0.1, 100), (0.05, 0.95), (0.01, 0.5), (0.5, 4)],
    "C_beta3": [(0.1, 100), (0.05, 0.95), (0.01, 0.5)],
    "C_mcmc": [(0.5, 50), (0.05, 0.99), (0.05, 0.70), (1.0, 3.5)],
}
published = dict(LCDM=729.0, CRM_I=716.8, A=945.5, B=894.7, C=702.7)
grid = {}


def parse(name, p):
    if name == "LCDM":
        return p[0], None, None, 0, 3
    if name == "CRM_I" or name == "B":
        return (*p, 0, 3)
    if name == "A":
        return (0.05, *p, 0, 3)
    if name == "C_beta3":
        return (0.05, *p, 3)
    return (0.05, *p)


def expansion(z, name, p):
    m, k, t, al, beta = parse(name, p)
    x = 1 + z
    if name == "LCDM":
        return np.sqrt(m * x**3 + 1 - m)
    a = 1 / x
    sh = np.sinh(k * a) / np.sinh(k) * np.cosh(k * (1 - t)) / np.cosh(k * (a - t))
    return np.sqrt(m * x**3 + al * x**beta + (1 - m - al) * sh)


def mu(name, p, old=False, N=2000):
    if N not in grid:
        grid[N] = np.linspace(0, sn.z.max() * 1.05, N)
    g = grid[N]
    y = 1 / expansion(g, name, p)
    if old:
        d = np.cumsum(y) * g[1]
        d[0] = 0
        return 5 * np.log10((1 + sn.z) * np.interp(sn.z, g, d))
    d = cumulative_simpson(y, dx=g[1], initial=0)
    return 5 * np.log10((1 + sn.zhel) * CubicSpline(g, d)(sn.z))


def block(name, p, n=160):
    g, w = bao.nodes(n)
    v = 1 / expansion(g, name, p)
    dh = v[:7][bao.IZ]
    dm = (w * v[7:].reshape(w.shape)).sum(axis=1)[bao.IZ]
    pred = np.where(bao.T == "DM_over_rs", dm, dh)
    pred[0] = np.cbrt(bao.Z[0] * dh[0] * dm[0] ** 2)
    b = sn.white(pred, sn.Lb)
    z = (b @ sn.bobs) / (b @ b)
    return z * b - sn.bobs, z


def res(name, p, ds, old=False, N=2000):
    delta = sn.mags - mu(name, p, old, N)
    if ds == "diag":
        v, a = delta / sn.sig, sn.ones_diag
    else:
        v, a = sn.white(delta), sn.ones
    r = v - (v @ a) / (a @ a) * a
    if ds == "joint":
        r = np.r_[r, block(name, p)[0]]
    return r


def solve(name, ds, old=False, initial=()):
    box = np.array(BOX[name])

    def f(t, N=2000):
        return res(name, t, ds, old, N)

    def score(p):
        r = f(p)
        return r @ r

    trials = []
    ix = 1 if name in ("CRM_I", "B") else 0
    starts = list(initial)
    for seed, log in [(42, False), (131226, True), (80315, True)]:
        limits = box.copy()
        if log:
            limits[ix] = np.log(limits[ix])

        def unpack(a):
            p = np.array(a, copy=True)
            if log:
                p[ix] = np.exp(a[ix])
            return p

        r = differential_evolution(
            lambda a: score(unpack(a)),
            limits,
            seed=seed,
            tol=1.0e-9,
            atol=1.0e-9,
            popsize=12,
            maxiter=300,
            polish=False,
        )
        starts.append(unpack(r.x))
    for p in starts:
        r = least_squares(
            f,
            np.clip(p, *box.T),
            bounds=box.T,
            x_scale="jac",
            max_nfev=1200,
            ftol=2.0e-13,
            xtol=2.0e-13,
            gtol=2.0e-13,
        )
        trials.append(
            dict(start=list(p), params=r.x.tolist(), chi2=2 * r.cost, success=bool(r.success))
        )
    good = [q for q in trials if q["success"]]
    assert good
    b = min(good, key=lambda q: q["chi2"])
    p = np.asarray(b["params"])
    final_N = 2000 if old else 7201
    r = least_squares(
        lambda a: f(a, final_N),
        p,
        bounds=box.T,
        x_scale="jac",
        max_nfev=1500,
        ftol=2.0e-13,
        xtol=2.0e-13,
        gtol=2.0e-13,
    )
    assert r.success
    p = r.x
    chi = r.fun @ r.fun
    k = len(p) + (2 if ds == "joint" else 1)
    out = dict(
        chi2=chi,
        params=p.tolist(),
        npar=k,
        aic=chi + 2 * k,
        bic=chi + k * np.log(len(r.fun)),
        trials=trials,
        boundary=[i for i, (l, h) in enumerate(box) if min(p[i] - l, h - p[i]) < 1e-5 * (h - l)],
        n_points=final_N,
    )
    if ds == "joint":
        out["chi2_bao"] = r.fun[-13:] @ r.fun[-13:]
    if old and name in published:
        out["printed_gap"] = chi - published[name]
    return out


if __name__ == "__main__":
    report = dict(
        start_utc=dt.datetime.now(dt.timezone.utc).isoformat(),
        inputs={
            f: bao.digest(f)
            for f in ("paper2.py", "joint.py", "fit.py", "joint.json", "SN.cov", "SN.dat")
        },
        box=BOX,
        printed=published,
        runs={},
    )
    rng = np.random.default_rng(4113)
    check = []
    for j in range(128):
        k, t, al = rng.uniform([0.5, 0.20, 0.05], [50, 0.75, 0.45])
        z = np.r_[0.0, rng.uniform(0.01, 2.4, 512)]
        check.append(
            np.max(
                np.abs(
                    expansion(z, "CRM_I", [0.05 + al, k, t]) - expansion(z, "C", [k, t, al, 3.0])
                )
            )
        )
    report["beta3_max"] = max(check)
    assert max(check) < 5e-14
    for ds, old in [("diag", True), ("diag", False), ("full", False), ("joint", False)]:
        label = "old" if old else ds
        tbl = report["runs"][label] = {}
        for name in ("LCDM", "CRM_I", "A", "B", "C_beta3", "C", "C_mcmc"):
            initial = []
            if name == "B":
                initial.append([0.07, *tbl["A"]["params"]])
            if name == "C_beta3":
                m, k, t = tbl["CRM_I"]["params"]
                initial.append([k, t, m - 0.05])
            if name == "C" or name == "C_mcmc":
                initial.append([*tbl["C_beta3"]["params"], 3.0])
                if name == "C_mcmc":
                    initial.append(tbl["C"]["params"])
            row = tbl[name] = solve(name, ds, old, initial)
            for k in ("chi2", "aic", "bic"):
                row["delta_" + k] = row[k] - tbl["LCDM"][k]
            print(
                label,
                name,
                round(row["chi2"], 6),
                np.round(row["params"], 6),
                row["boundary"],
                flush=True,
            )
        assert tbl["C"]["chi2"] <= tbl["C_beta3"]["chi2"] + 1e-4
        assert tbl["C_beta3"]["chi2"] <= tbl["CRM_I"]["chi2"] + 1e-4
        report["elapsed"] = time.monotonic() - start
        Path("paper2.json").write_text(json.dumps(report, indent=2, allow_nan=False) + "\n")
    print("PAPER2_OK")
