"""Low-redshift BAO shape comparison. No early-universe calibration, no other data.
Run with Python >=3.11, NumPy and SciPy from this directory. See README.md.
"""

from pathlib import Path
import datetime as dt
import hashlib, json, os, platform, sys, time
import numpy as np
from scipy import __version__ as scipy_version
from scipy.optimize import differential_evolution, least_squares, minimize_scalar
from scipy.special import expit, roots_legendre


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def read_data():
    src = json.loads(Path("inputs.json").read_text())
    for item in src["entries"]:
        file = item["path"].split("_")[-1]
        data = Path(file).read_bytes()
        assert hashlib.sha1(f"blob {len(data)}\0".encode() + data).hexdigest() == item["git_sha"], (
            file
        )
    z, y, typ = np.loadtxt("mean.txt", dtype=str, unpack=True)
    z, y = z.astype(float), y.astype(float)
    c = np.loadtxt("cov.txt")
    assert len(y) == 13 and c.shape == (13, 13) and np.array_equal(c, c.T)
    assert np.min(np.linalg.eigvalsh(c)) > 0 and np.all(c[z[:, None] != z[None, :]] == 0)
    assert np.allclose(
        z, [0.295, 0.510, 0.510, 0.706, 0.706, 0.934, 0.934, 1.321, 1.321, 1.484, 1.484, 2.33, 2.33]
    )
    assert [t[:2] for t in typ] == ["DV"] + ["DM", "DH"] * 5 + ["DH", "DM"]
    return z, y, typ, c


Z, Y, T, C = read_data()
UZ, IZ = np.unique(Z, return_inverse=True)
BASE = {
    "LCDM": [(0.05, 0.60)],
    "linear_H": [(0.05, 0.60)],
    "CRM_I": [(0.05, 0.60), (0.05, 12), (0, 1.2)],
    "QCD_EXP": [(0.05, 0.60), (0, 3), (0.05, 3)],
    "CPL": [(0.05, 0.60), (-3, 0), (-5, 3)],
}
WIDE = {
    "CRM_I": [(0.05, 0.60), (0.01, 60), (-0.35, 1.8)],
    "QCD_EXP": [(0.05, 0.60), (0, 5), (0.01, 5)],
}
FIXED = {"CRM_I": [0.368, 1.44, 0.75], "QCD_EXP": [0.3109, 0.68, 0.82]}
SEEDS = [131226, 7351, 41031]
# a_direct and a_times_H use exactly the same boundary-shifted shape.
# z_direct and z_times_H use the same normalized logistic.
NODES = {}


def nodes(n):
    if n not in NODES:
        t, w = roots_legendre(n)
        grid = UZ[:, None] * (1 + t[None, :]) / 2
        NODES[n] = (np.concatenate([UZ, grid.ravel()]), UZ[:, None] * w[None, :] / 2)
    return NODES[n]


def expansion(z, kind, par, rad=0.0):
    m = par[0]
    x = 1 + z
    M = (m + rad * x) * x**3
    c = 1 - m - rad
    if kind == "LCDM":
        return np.sqrt(M + c)
    if kind == "CPL":
        w, wa = par[1:]
        return np.sqrt(M + c * np.exp(3 * ((1 + w + wa) * np.log(x) - wa * z / x)))
    if kind in ("QCD_EXP", "z_direct"):
        q, d = par[1:]
        shape = expit((q - z) / d) / expit(q / d)
    elif kind in ("CRM_I", "a_times_H"):
        k, t = par[1:]
        a = 1 / x
        shape = (np.sinh(k * a) / np.sinh(k)) * (np.cosh(k * (1 - t)) / np.cosh(k * (a - t)))
    elif kind == "linear_H":
        shape = 1.0
    else:
        raise ValueError(kind)
    if kind in ("CRM_I", "z_direct"):
        return np.sqrt(M + c * shape)
    h = c * shape / 2
    return h + np.sqrt(h * h + M)


def distances(kind, par, rad=0.0, n=80):
    z, w = nodes(n)
    v = 1 / expansion(z, kind, par, rad)
    dh = v[:7][IZ]
    dm = (w * v[7:].reshape(w.shape)).sum(axis=1)[IZ]
    pred = np.where(T == "DM_over_rs", dm, dh)
    pred[0] = np.cbrt(Z[0] * dh[0] * dm[0] ** 2)
    return pred


def optimal(kind, box, rad=0.0, omit=None, n=80, seeds=SEEDS, point=None):
    use = np.ones(Z.size, bool) if omit is None else Z != omit
    W = np.linalg.inv(np.linalg.cholesky(C[use][:, use]))
    yw = W @ Y[use]

    def calc(t):
        v = distances(kind, t, rad, n)
        vw = W @ v[use]
        alpha = (vw @ yw) / (vw @ vw)
        return alpha * vw - yw, alpha, v * alpha

    def objective(t):
        r = calc(t)[0]
        return r @ r

    def residual(t):
        return calc(t)[0]

    attempts = []
    if point is not None:
        theta = np.array(point)
        count = 1
    elif len(box) == 1:
        opt = minimize_scalar(
            lambda t: objective([t]), bounds=box[0], method="bounded", options=dict(xatol=1.0e-13)
        )
        assert opt.success and opt.x > box[0][0] and opt.x < box[0][1]
        theta = np.array([opt.x])
        count = 2
    else:
        count = 1 + len(box)
        for seed in seeds:
            raw = differential_evolution(
                objective,
                box,
                seed=seed,
                tol=2e-8,
                atol=1.0e-9,
                maxiter=210,
                popsize=10,
                polish=False,
                workers=1,
            )
            ref = least_squares(
                residual,
                raw.x,
                bounds=np.array(box).T,
                ftol=1.0e-12,
                xtol=1.0e-12,
                gtol=1.0e-12,
                max_nfev=1000,
                x_scale="jac",
            )
            assert ref.success
            attempts.append(
                dict(
                    seed=seed,
                    global_converged=bool(raw.success),
                    global_chi2=raw.fun,
                    chi2=objective(ref.x),
                    params=ref.x.tolist(),
                )
            )
        theta = np.array(min(attempts, key=lambda s: s["chi2"])["params"])
    res, scale, pred = calc(theta)
    chi2 = res @ res
    assert scale > 0 and np.isfinite(chi2) and abs(expansion(0.0, kind, theta, rad) - 1.0) < 2e-14
    flags = (
        []
        if point is not None
        else [
            j
            for j, (lo, hi) in enumerate(box)
            if min(theta[j] - lo, hi - theta[j]) < 1e-5 * (hi - lo)
        ]
    )
    rec = dict(
        params=theta.tolist(),
        rad=rad,
        chi2=chi2,
        alpha=scale,
        hrd_Mpc=2997.92458 / scale,
        k=count,
        nominal_aic=chi2 + 2 * count,
        boundary_indices=flags,
        attempts=attempts,
        observables=int(use.sum()),
        prediction=pred.tolist(),
    )
    if omit is not None:
        ro = pred[~use] - Y[~use]
        rec.update(omitted_chi2_fixed=ro @ np.linalg.solve(C[~use][:, ~use], ro))
    return rec


def compare(models, base):
    for k, row in models.items():
        row["delta_chi2"] = row["chi2"] - base["chi2"]
        row["delta_aic"] = row["nominal_aic"] - base["nominal_aic"]
    return models


def run():
    begin = time.monotonic()
    report = {
        "python": platform.python_version(),
        "numpy": np.__version__,
        "scipy": scipy_version,
        "start_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "sha256": {
            f: digest(f) for f in ("fit.py", "verify.py", "mean.txt", "cov.txt", "inputs.json")
        },
        "bounds": BASE,
        "sensitivity_bounds": WIDE,
        "seeds": SEEDS,
        "cov_min_ev": np.linalg.eigvalsh(C).min(),
        "z": Z.tolist(),
        "values": Y.tolist(),
        "obs": T.tolist(),
        "std": np.sqrt(np.diag(C)).tolist(),
    }
    main = {}
    for k, v in BASE.items():
        row = main[k] = optimal(k, v)
        print(k, row["chi2"], row["hrd_Mpc"], row["params"], row["boundary_indices"], flush=True)
        if k == "LCDM":
            assert (
                abs(row["params"][0] - 0.2975) < 0.01
                and abs(row["hrd_Mpc"] - 101.54) < 1.0
                and abs(row["chi2"] - 10.2) < 0.5
            ), "DESI LCDM control failed"
    report["main"] = compare(main, main["LCDM"])
    report["points"] = {k: optimal(k, [], point=pt) for k, pt in FIXED.items()}
    for key, rad in [("radiation", 0.00009), ("wide", 0.0)]:
        bd = BASE if rad else WIDE
        rows = {
            k: optimal(k, v, rad=rad, n=(80 if rad else 240), seeds=SEEDS[:2])
            for k, v in bd.items()
        }
        report[key] = compare(rows, rows.get("LCDM", main["LCDM"]))
    report["omit"] = {}
    for z in UZ:
        rows = {k: optimal(k, v, omit=z, seeds=SEEDS[:2]) for k, v in BASE.items()}
        report["omit"][str(z)] = compare(rows, rows["LCDM"])
        print("omit", z, {k: round(p["delta_chi2"], 4) for k, p in rows.items()}, flush=True)
    report["runtime_s"] = time.monotonic() - begin
    Path("fit.json").write_text(json.dumps(report, indent=2, allow_nan=False) + "\n")
    print("FIT_OK", digest("fit.json"), flush=True)


if __name__ == "__main__":
    run()
