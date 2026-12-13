"""Independent, proper-prior marginalization for the two low-redshift blocks only."""

import os, sys, time, json, datetime as dt
from pathlib import Path
import numpy as np
from scipy.special import expit, ndtr, roots_legendre, logsumexp
from scipy.stats import qmc
from scipy.interpolate import CubicSpline
from scipy.linalg import solve_triangular, cholesky
import fit as bao
import joint as sn

files = "marginal.py fit.py joint.py joint.json SN.dat SN.cov mean.txt cov.txt inputs.json".split()
ref = json.loads(Path("joint.json").read_text())
N = 2001
grid = np.linspace(0, max(sn.z.max() * 1.05, 2.34), N)
allz = np.r_[sn.z, bao.UZ]
const = np.log(2 * np.pi) / 2
datasets = ["sn", "bao", "joint"]
seeds = [4873, 90824, 199570, 466541, 80917, 581911, 84206, 71013]


def value(z, kind, u):
    x = 1 + np.atleast_1d(z)
    m = u[:, 0:1]
    M = m * x**3
    if kind == "LCDM":
        return np.sqrt(M + (1 - m))
    if kind in ("QCD_EXP", "z_direct"):
        q, d = u[:, 1:2], u[:, 2:3]
        p = expit((q - z) / d) / expit(q / d)
    else:
        k, t = u[:, 1:2], u[:, 2:3]
        a = 1 / x
        p = np.sinh(k * a) / np.sinh(k) * (np.cosh(k * (1 - t)) / np.cosh(k * (a - t)))
    h = (1 - m) * p
    if kind in ("CRM_I", "z_direct"):
        return np.sqrt(M + h)
    return (h + np.sqrt(h * h + 4 * M)) / 2


def marg(y, b, lo, hi):
    h = (b * b).sum(axis=0)
    center = (b * y).sum(axis=0) / h
    res = y - b * center
    chi = (res**2).sum(axis=0)
    scale = np.sqrt(h)
    left = (lo - center) * scale
    right = (hi - center) * scale
    # In these boxes the fitted offset is well inside the interval.
    boundary = ndtr(right) - ndtr(left)
    assert np.min(boundary) > 0
    return (
        chi,
        center,
        np.broadcast_to(scale, chi.shape),
        -0.5 * chi + const - np.log(scale * (hi - lo)) + np.log(boundary),
        boundary,
    )


def evaluate(kind, pts):
    Y = 1 / value(grid, kind, pts)
    assert np.isfinite(Y).all() and (Y > 0).all() and max(abs(Y[:, 0] - 1)) < 2e-14
    anti = CubicSpline(grid, Y, axis=1, extrapolate=False).antiderivative()
    dist = anti(allz) - anti(0)[:, None]
    mag = 5 * np.log10(dist[:, : len(sn.z)] * (1 + sn.zhel))
    V = solve_triangular(sn.L, (sn.mags - mag).T, lower=True, check_finite=False)
    s = marg(V, sn.ones[:, None], 15.0, 30.0)
    dm = dist[:, len(sn.z) :][:, bao.IZ]
    dh = (1 / value(bao.UZ, kind, pts))[:, bao.IZ]
    D = np.where(bao.T == "DM_over_rs", dm, dh)
    D[:, 0] = np.cbrt(bao.Z[0] * dh[:, 0] * dm[:, 0] ** 2)
    B = solve_triangular(sn.Lb, D.T, lower=True, check_finite=False)
    g = marg(sn.bobs[:, None], B, 5.0, 80.0)
    return np.column_stack(s + g)


def check(kind):
    pts = [ref["joint"][kind]["params"]]
    rng = np.random.default_rng(8151)
    lo, hi = np.asarray(sn.BOX[kind]).T
    pts += rng.uniform(lo, hi, (7, len(lo))).tolist()
    if kind in ("CRM_I", "a_times_H"):
        pts += [[0.23, 50, 0.6], [0.51, 0.05, 1.2]]
    if kind in ("QCD_EXP", "z_direct"):
        pts += [[0.26, 0.3, 0.05], [0.45, 5.0, 5.0]]
    vals = evaluate(kind, np.array(pts))
    run = []
    for p, r in zip(pts, vals):
        _, a = sn.calc(kind, p, "joint", N=10001)
        err = np.abs(
            r[[0, 1, 5, 6]] - np.array([a["chi2_sn"], a["M"], a["chi2_bao"], 2997.92458 / a["hrd"]])
        )
        run.append(dict(params=p, result=r.tolist(), err=err.tolist()))
    d = max(max(t["err"]) for t in run)
    assert d < 1.0e-4, (kind, d)
    assert abs(vals[0, 0] + vals[0, 5] - ref["joint"][kind]["chi2"]) < 1.0e-5
    return run


def variables(kind, u):
    m = 0.05 + 0.55 * u[:, 0]
    if kind in ("CRM_I", "a_times_H"):
        k = 0.05 * np.exp(np.log(1000) * u[:, 1])
        return np.c_[m, k, 1.2 * u[:, 2]]
    return np.c_[m, 5 * u[:, 1], 0.05 * np.exp(np.log(100) * u[:, 2])]


def priors(kind, P):
    if kind == "LCDM":
        return {"base": np.ones(len(P))}
    if kind in ("CRM_I", "a_times_H"):
        m, k, t = P.T
        priors = {}
        for name, lo, hi, lt, ht in [
            ("base", 0.05, 12, 0, 1.2),
            ("wide", 0.05, 50, 0, 1.2),
            ("hist_shape", 0.3, 50, 0.2, 0.75),
        ]:
            v = ((k >= lo) & (k <= hi) & (t >= lt) & (t <= ht)) * ((1.2 / (ht - lt)) * np.log(1000))
            priors[name] = v * k / (hi - lo)
            priors[name + "_log"] = v / np.log(hi / lo)
    else:
        m, q, d = P.T
        priors = {}
        for name, hi in [("base", 3), ("wide", 5)]:
            v = ((q <= hi) & (d <= hi)) * (5 / hi) * np.log(100)
            priors[name] = v * d / (hi - 0.05)
            priors[name + "_log"] = v / np.log(hi / 0.05)
    return priors


def history(P):
    m, q, d = P.T

    def wsign(x):
        z = x - 1
        e = expit((q - z) / d)
        M = m * x**3
        h = (1 - m) * e / expit(q / d)
        H = (h + np.sqrt(h * h + 4 * M)) / 2
        f = M / H**2
        return (3 * f - 2 * x * expit((z - q) / d) / d) / (3 * (1 + f))

    # For pure dust the unique maximizer solves x(1+p)=2d.
    L = d.copy()
    R = 2 * d
    for _ in range(45):
        x = (L + R) / 2
        a = x * (1 + expit((x - 1 - q) / d)) < 2 * d
        L = np.where(a, x, L)
        R = np.where(a, R, x)
    x = (L + R) / 2
    both = wsign(x) > 0
    positive = wsign(1) > 0
    past = positive & (wsign(3.33) < 0)
    assert not np.any(positive & ~both)
    ids = np.flatnonzero(past)
    xs = np.zeros(len(P))
    xs[ids] = 1
    # Only for a bracketed descending root. Other entries carry the mask False.
    l = np.ones(len(P))
    r = l + 2.33
    for _ in range(35):
        y = (l + r) / 2
        mask = wsign(y) > 0
        l = np.where(mask, y, l)
        r = np.where(mask, r, y)
    a = (l + r) / 2
    assert np.max(abs(wsign(a)[ids])) < 1e-7
    xs[ids] = a[ids] - 1
    return np.column_stack([both, positive, past, wsign(1), xs])


def metrics(v, dens, base, H=None):
    vals = np.column_stack([v[:, 3], v[:, 8], v[:, 3] + v[:, 8]])
    z = {}
    for name, p in dens.items():
        w = p * base
        assert np.isfinite(w).all() and (w >= 0).all() and w.sum() > 0
        norm = w.sum()
        assert abs(norm - 1) < 0.01, (name, norm)
        mx = np.max(vals, axis=0)
        A = np.exp(vals - mx) * w[:, None]
        sums = A.sum(axis=0)
        W = A / sums
        Z = np.log(sums) + mx
        x = z[name] = dict(
            log_z=Z.tolist(), prior_sum=float(norm), ess=(1 / (W * W).sum(axis=0)).tolist()
        )
        if H is not None:
            data = W[:, 2] @ H[:, :4]
            assert data[1] > 0 and data[2] > 0
            x.update(
                both=float(data[0]),
                positive=float(data[1]),
                bracket=float(data[2]),
                conditional=float(data[2] / data[1]),
                w0_mean=float(data[3] - 1),
            )
            for lab, vector, sub in [("z", H[:, 4], H[:, 2]), ("w0", H[:, 3] - 1, np.ones(len(H)))]:
                s = W[:, 2] * sub
                s = s / s.sum()
                ix = np.argsort(vector)
                x[lab + "_q"] = vector[ix][
                    np.searchsorted(np.cumsum(s[ix]), [0.16, 0.5, 0.84])
                ].tolist()
                x[lab + "_ess"] = float(1 / (s @ s))
    return z


def loo_integrals(z, lcd):
    for k, row in z.items():
        b = np.array(row["log_z"]) - np.array(lcd["base"]["log_z"])
        row.update(lnB=b.tolist(), predict_bao=float(b[2] - b[0]), predict_sn=float(b[2] - b[1]))


def run(kind, exp=17):
    tic = time.monotonic()
    report = dict(
        kind=kind,
        exp=exp,
        start=dt.datetime.now(dt.timezone.utc).isoformat(),
        hashes={f: bao.digest(f) for f in files},
        order=datasets,
        seeds=seeds,
        checks=check(kind),
        replicates=[],
    )
    if kind == "LCDM":
        for name, n in [("coarse", 192), ("fine", 768)]:
            x, w = roots_legendre(n)
            P = (0.05 + 0.55 * (x + 1) / 2)[:, None]
            vals = np.vstack([evaluate(kind, t) for t in np.array_split(P, n // 64)])
            report[name] = metrics(vals, priors(kind, P), w / 2)
        assert (
            np.max(
                np.abs(
                    np.array(report["fine"]["base"]["log_z"]) - report["coarse"]["base"]["log_z"]
                )
            )
            < 1e-8
        )
        report["n"] = n
    else:
        lcd = json.loads(Path("mar_LCDM.json").read_text())
        assert lcd["hashes"] == report["hashes"]
        parts = []
        obs = []
        for seed in seeds:
            u = qmc.Sobol(3, scramble=True, seed=seed).random_base2(exp)
            pts = variables(kind, u)
            parts.append(pts)
            vals = np.vstack([evaluate(kind, pts[i : i + 64]) for i in range(0, len(pts), 64)])
            assert np.isfinite(vals).all()
            obs.append(vals)
            summary = metrics(
                vals, priors(kind, pts), 1 / len(pts), history(pts) if kind == "QCD_EXP" else None
            )
            loo_integrals(summary, lcd["fine"])
            report["replicates"].append(summary)
            print(kind, seed, round(time.monotonic() - tic, 2), flush=True)
        P = np.vstack(parts)
        V = np.vstack(obs)
        H = history(P) if kind == "QCD_EXP" else None
        report["n"] = len(P)
        report["edge_min"] = [float(np.min(V[:, 4])), float(np.min(V[:, 9]))]
        report["center_range"] = [V[:, [1, 6]].min(0).tolist(), V[:, [1, 6]].max(0).tolist()]
        for name, id in [
            ("coarse", np.arange(len(P)) % (2**exp) < 2 ** (exp - 2)),
            ("fine", slice(None)),
        ]:
            s = metrics(
                V[id], priors(kind, P[id]), 1 / len(P[id]), H[id] if H is not None else None
            )
            loo_integrals(s, lcd[name])
            report[name] = s
        for key, a in report["fine"].items():
            b = report["coarse"][key]
            rr = [r[key] for r in report["replicates"]]
            A = np.array(a["log_z"])
            B = np.array([r["log_z"] for r in rr])
            re = np.exp(B - A)
            assert np.max(np.abs(re.mean(0) - 1)) < 2.0e-8
            delta = np.abs(A - b["log_z"])
            se = re.std(0, ddof=1) / np.sqrt(len(rr))
            pe = np.array([[r["predict_bao"], r["predict_sn"]] for r in rr]).std(
                0, ddof=1
            ) / np.sqrt(len(rr))
            a.update(dlog=delta.tolist(), rel_se=se.tolist(), pred_se=pe.tolist())
            good = min(a["ess"]) > 500 and max(delta) < 0.05 and max(se) < 0.015
            if H is not None:
                d = {
                    i: float(abs(a[i] - b[i]))
                    for i in ["both", "positive", "bracket", "conditional"]
                }
                a["dprob"] = d
                good = good and max(d.values()) < 0.02 and a["z_ess"] > 500
            a["stable"] = bool(good)
            print(
                key,
                np.round(a["lnB"], 4),
                round(min(a["ess"])),
                round(max(delta), 4),
                round(max(se), 5),
                a["stable"],
                flush=True,
            )
    report["time"] = time.monotonic() - tic
    f = Path("mar_" + kind + ".json")
    assert not f.exists()
    f.write_text(json.dumps(report, indent=2, allow_nan=False) + "\n")
    print("MARGINAL_COMPLETE", kind, round(report["time"]), flush=True)


if __name__ == "__main__":
    run(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 17)
