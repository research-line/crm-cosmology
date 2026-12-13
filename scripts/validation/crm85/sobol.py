"""Independent scrambled Sobol posterior integration, using analytic magnitude projection."""

from pathlib import Path
import numpy as np
from scipy.interpolate import CubicSpline
from scipy.linalg import cholesky, solve_triangular
from scipy.stats import qmc
import json, time, hashlib, sys


def sha(f):
    return hashlib.sha256(Path(f).read_bytes()).hexdigest()


t0 = time.monotonic()
Z = np.array([0.0, 0.3, 0.5, 0.8, 1.0, 1.5, 2.0])
files = ["SN.dat", "SN.cov", "paper2.json", "sobol.py"]
tab = json.loads(Path("paper2.json").read_text())
assert all(tab["inputs"][f] == sha(f) for f in files[:2])
data = np.genfromtxt("SN.dat", names=True, usecols=("zHD", "zHEL", "m_b_corr", "m_b_corr_err_DIAG"))
ix = np.flatnonzero(data["zHD"] > 0.01)
sn = data[ix]
z = sn["zHD"]
mags = sn["m_b_corr"]
ze = sn["zHEL"]
err = sn["m_b_corr_err_DIAG"]
n = len(data)
assert len(z) == 1590 and np.all(err > 0) and np.all(np.isfinite(z * ze * err * mags))
cov = np.loadtxt("SN.cov", skiprows=1).reshape(n, n)[np.ix_(ix, ix)]
L = cholesky((cov + cov.T) / 2, lower=True)
unit = solve_triangular(L, np.ones(len(z)), lower=True)
grid = np.linspace(0, z.max() * 1.05, 2000)
ind = np.floor(z / grid[1]).astype(int)
alpha = z / grid[1] - ind
a = 1 / (1 + grid)
a3 = (1 + grid) ** 3


def project(y, h):
    r = y - np.outer(h, (h @ y) / (h @ h))
    return np.einsum("ij,ij->j", r, r)


def chi(r):
    y = solve_triangular(L, r, lower=True, check_finite=False)
    return project(r / err[:, None], 1 / err), project(y, unit)


def ev(pts, model):
    if model == "II":
        k, t, al, be = pts.T[:, :, None]
        m = 0.05
    else:
        m, k, t = pts.T[:, :, None]
        al = 0.0
    h = np.tanh(k * t)
    j = np.tanh(k * (1 - t))
    phi = (1 - m - al) * (1 + h) / (h + j)
    S = (np.tanh(k * (a - t)) + h) / (h + j)
    E2 = m * a3 + (1 - m - al) * S
    if model == "II":
        E2 = E2 + al * np.exp(np.log1p(grid) * be)
    assert np.max(abs(E2[:, 0] - 1)) < 2e-13 and E2.min() > 0 and np.all((phi > 0) & (phi < 5))
    Y = 1 / np.sqrt(E2)
    ds = Y.cumsum(axis=1) * grid[1]
    ds[:, 0] = 0
    dist = ((1 - alpha) * ds[:, ind] + alpha * ds[:, ind + 1]) * (1 + z)
    ld = (mags - 5 * np.log10(dist)).T
    if model == "fixed":
        return np.c_[pts, phi, 1 / t - 1], project(ld / err[:, None], 1 / err)[:, None]
    anti = CubicSpline(grid, Y, axis=1, extrapolate=False).antiderivative()
    dist = (anti(z) - anti(0)[:, None]) * (1 + ze)
    rd = (mags - 5 * np.log10(dist)).T
    y, b = chi(np.c_[ld, rd])
    old, diag = np.split(y, 2)
    legacy, full = np.split(b, 2)
    if model == "I":
        aw = 1 / (1 + Z)
        v = (
            np.log(aw * k / 3)
            + np.log(np.cosh(k * t))
            - np.log(np.sinh(k * aw))
            - np.log(np.cosh(k * (aw - t)))
        )
        vals = np.c_[pts, phi, 1 - m, 1 / t - 1, v]
    else:
        vals = np.c_[pts, phi]
    return vals, np.column_stack([old, legacy, diag, full, full])


def gridpts(model, u):
    if model == "I" or model == "fixed":
        return np.c_[
            0.1 + 0.4 * u[:, 0],
            0.3 * np.exp(np.log(50 / 0.3) * u[:, 1]),
            0.2 + 0.55 * u[:, 2] if model == "I" else np.full(len(u), 0.74),
        ]
    return np.c_[
        0.5 * np.exp(np.log(100) * u[:, 0]),
        0.05 + 0.94 * u[:, 1],
        0.05 + 0.65 * u[:, 2],
        1 + 2.5 * u[:, 3],
    ]


def process(model, seeds, ex, custom=None):
    labels = (
        ["k", "t", "alpha", "beta", "Phi0"]
        if model == "II"
        else ["m", "k", "t", "Phi0", "X0", "z_t"] + ["log_abs_wplus1_" + str(zz) for zz in Z]
    )
    names = ["old", "legacy_full", "diag", "full", "log_k"]
    if model == "fixed":
        labels = ["m", "k", "t", "Phi0", "z_t"]
        names = ["fixed"]
    case = "C_mcmc" if model == "II" else "CRM_I"
    dim = {"fixed": 2, "I": 3, "II": 4}[model]
    stats = dict(
        model=model,
        columns=labels,
        seed=seeds,
        power=ex,
        methods=names,
        checks={},
        sources={s: sha(s) for s in files},
    )
    if model != "fixed":
        for mode, j in [("old", 0), ("diag", 2), ("full", 3)]:
            v = tab["runs"][mode][case]
            delta = float(abs(ev(np.array([v["params"]]), model)[1][0, j] - v["chi2"]))
            stats["checks"][mode] = delta
            assert delta < 1e-5
    kidx = 0 if model == "II" else 1
    pools = []
    raw = []
    imp = []
    for seed in seeds:
        u = qmc.Sobol(dim, scramble=True, seed=seed).random_base2(ex)
        if custom is None:
            pts = gridpts(model, u)
            density = np.ones(len(u))
        else:
            pts, density = custom(u)
        a = []
        b = []
        for i in range(0, len(u), 64):
            p, c = ev(pts[i : i + 64], model)
            a.append(p)
            b.append(c)
        pools.append(np.vstack(a))
        raw.append(np.vstack(b))
        imp.append(density)
        print(model, "SOBOL", seed, round(time.monotonic() - t0, 1), flush=True)
    stats["run_s"] = time.monotonic() - t0
    P = np.vstack(pools)
    chi2 = np.vstack(raw)
    proposal = np.concatenate(imp)
    K = P[:, kidx]
    assert np.isfinite(chi2).all() and np.isfinite(P).all() and np.min(proposal) > 0
    W = np.exp(-0.5 * (chi2 - chi2.min(0))) * K[:, None] / proposal[:, None]
    if model != "fixed":
        W[:, -1] /= K
    assert np.all(W.sum(0) > 0)

    def summary(w, h):
        val = dict()
        for i, name in enumerate(names):
            wi = w[:, i]
            tot = wi.sum()
            assert tot > 0 and np.isfinite(tot)
            wi = wi / tot
            s = h.T @ wi
            q = dict(
                ess=float(1 / (wi @ wi)),
                mean=s.tolist(),
                sd=np.sqrt(((h - s) ** 2).T @ wi).tolist(),
                prob=float(wi @ (h[:, 3] < 3 if model == "II" else h[:, 1] > 10)),
                max_weight=float(wi.max()),
                mass=float(tot / len(wi)),
                q=[],
            )
            val[name] = q
        for line in h.T:
            ix = np.argsort(line)
            v = line[ix]
            weights = w[ix]
            cdf = np.cumsum(weights, axis=0)
            for i, name in enumerate(names):
                indexes = np.searchsorted(cdf[:, i], cdf[-1, i] * np.array([0.16, 0.5, 0.84]))
                val[name]["q"].append(v[indexes].tolist())
        return val

    ids = np.arange(len(P)) % (2**ex) < 2 ** (ex - 2)
    stats.update(
        n=len(P),
        minimum=chi2.min(0).tolist(),
        fine=summary(W, P),
        coarse=summary(W[ids], P[ids]),
        replicates=[],
    )
    for w, h in zip(np.split(W, len(seeds)), pools):
        stats["replicates"].append(summary(w, h))
    for k in names:
        f = stats["fine"][k]
        g = stats["coarse"][k]
        x = np.array(f["q"])
        y = np.array(g["q"])
        width = x[:, 2] - x[:, 0]
        s = np.array(f["sd"])
        dm = np.abs(np.array(f["mean"]) - g["mean"]) / np.where(s > 1e-10, s, 1.0)
        dq = np.max(abs(x - y), axis=1) / np.where(width > 1e-10, width, 1.0)
        md = np.array([r[k]["mean"] for r in stats["replicates"]])
        se = md.std(axis=0, ddof=1) / np.sqrt(len(md))
        r = np.array([v[k]["mass"] for v in stats["replicates"]])
        f.update(
            dmean=dm.tolist(),
            dquantile=dq.tolist(),
            se=se.tolist(),
            norm_se=float(r.std(ddof=1) / np.sqrt(len(md)) / r.mean()),
        )
        print(
            k,
            int(f["ess"]),
            round(max(dm), 5),
            round(max(dq), 5),
            round(f["norm_se"], 6),
            np.round(x[:4, 1], 6),
            flush=True,
        )
    stats["runtime_s"] = time.monotonic() - t0
    return stats


if __name__ == "__main__":
    model = sys.argv[1]
    stats = process(
        model, [181313, 62388, 90773, 1067, 726621, 42641, 793, 11804], 18 if model == "II" else 17
    )
    Path("sobol_" + model + ".json").write_text(json.dumps(stats, indent=2, allow_nan=False) + "\n")
    print("SOBOL_COMPLETE", model, stats["runtime_s"])
