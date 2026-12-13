"""Replay the released random row CV. Refit the shape using training folds only."""

from pathlib import Path
import tempfile, importlib.util, hashlib, sys, shutil, time, os, json, datetime as dt
import numpy as np
from scipy.linalg import solve, cho_solve, solve_triangular, cholesky
from scipy.interpolate import CubicSpline
from scipy.optimize import least_squares, differential_evolution, minimize_scalar
import fit as bao
import joint as sn
import pandas as pd

if not __debug__:
    raise RuntimeError("Assertions required")
tic = time.monotonic()
ROOT = Path(sys.argv[1]).resolve()
files = ["cv_v3.py", "fit.py", "joint.py", "SN.dat", "SN.cov"]
models = ["LCDM", "CRM_I"]
f = ROOT / "scripts" / "paper3" / "cfm_enhanced_analysis.py"
info = dict(
    utc=dt.datetime.now(dt.timezone.utc).isoformat(),
    hashes={i: bao.digest(i) for i in files},
    source=bao.digest(f),
    pandas=pd.__version__,
    numpy=np.__version__,
    sets={},
    complete=False,
)
assert info["source"] == "f2ce150eb4846d625da9fbb9d643000d2bf38875e0e87940a81a7548d22ee6ec"


def offline(event, args):
    if event == "socket.connect" or event == "socket.getaddrinfo":
        raise RuntimeError("offline")


sys.addaudithook(offline)
df = pd.read_csv("SN.dat", sep=r"\s+", comment="#", dtype={"CID": str})
df = df.loc[df.zHD > 0.01].reset_index(drop=True)
assert len(df) == 1590 and not df.CID.isna().any()
assert (
    np.max(abs(df.zHD.to_numpy() - sn.z)) < 1e-14
    and np.max(abs(df.m_b_corr.to_numpy() - sn.mags)) < 1e-13
)
cid = df.CID.to_numpy()
cids = np.array(sorted(set(cid)))
info["n"] = n = len(df)
info["ids"] = len(cids)
info["multiplicity"] = {str(i): int(j) for i, j in df.CID.value_counts().value_counts().items()}
idx = df.sort_values("zHD").index.to_numpy()


def shuffle(seq, seed):
    a = seq.copy()
    np.random.RandomState(seed).shuffle(a)
    return np.array_split(a, 5)


folds = shuffle(np.arange(n), 42)
rowfolds = [idx[y] for y in folds]


def grouped(seed):
    if seed == "block":
        raw = sorted(cids, key=lambda c: (np.median(sn.z[cid == c]), c))
        pieces = np.array_split(np.array(raw), 5)
    else:
        pieces = shuffle(cids, seed)
    return [np.flatnonzero(np.isin(cid, p)) for p in pieces]


def meta(tr, te):
    cross = sorted(set(cid[tr]).intersection(cid[te]))
    assert len(tr) + len(te) == n and len(set(tr) & set(te)) == 0
    return dict(
        train=len(tr),
        test=len(te),
        overlap_id=len(cross),
        test_rows_with_seen_id=int(np.isin(cid[te], cross).sum()),
        range_z=sn.z[te][[np.argmin(sn.z[te]), np.argmax(sn.z[te])]].tolist(),
        held=te.tolist(),
    )


def old():
    with tempfile.TemporaryDirectory(dir=Path.cwd()) as temp:
        dest = Path(temp) / "mod" / "scripts" / "paper3" / f.name
        dest.parent.mkdir(parents=True)
        shutil.copyfile(f, dest)
        assert bao.digest(dest) == info["source"]
        spec = importlib.util.spec_from_file_location("legacy", dest)
        a = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(a)
        a.DATA_FILE = str(Path("SN.dat").resolve())
        z, y, e = a.load_data()
        assert np.all(y == df.m_b_corr.to_numpy()[idx]) and np.all(z == df.zHD.to_numpy()[idx])
        direct = a.cross_validate(z, y, e, n_folds=5)
        info["legacy_source"] = direct
        out = []
        for i, te in enumerate(folds):
            tr = np.concatenate([t for j, t in enumerate(folds) if j != i])
            r = meta(idx[tr], idx[te])
            out.append(r)
            r["steps"] = [float(max(z[ix]) * 1.05 / 1999) for ix in (tr, te)]
            for k in models:

                def dist(ix, p):
                    if k == "LCDM":
                        return a.distance_modulus_lcdm(z[ix], p[0])
                    m, sharp, t = p
                    return a.distance_modulus_cfm(z[ix], m, a.phi0_from_flatness(*p), sharp, t)

                def fun(p):
                    if k == "CRM_I" and not (0 <= a.phi0_from_flatness(*p) <= 5):
                        return 1e10
                    mu = dist(tr, p)
                    if np.isnan(mu).any():
                        return 1e10
                    return a.chi2_marginalized(mu, y[tr], e[tr])[0]

                res = differential_evolution(
                    fun,
                    sn.REPL[k],
                    seed=42,
                    maxiter=(50 if k == "LCDM" else 80),
                    tol=1e-6,
                    popsize=15,
                    polish=True,
                )
                p = res.x
                train, b = a.chi2_marginalized(dist(tr, p), y[tr], e[tr])
                mu = dist(te, p)
                oracle, bte = a.chi2_marginalized(mu, y[te], e[te])
                fixed = np.sum(((y[te] - mu - b) / e[te]) ** 2)
                pen = ((b - bte) ** 2) * sum(e[te] ** -2)
                assert abs(fixed - oracle - pen) < 1.0e-7
                r[k] = dict(
                    params=p.tolist(),
                    train=train,
                    train_M=b,
                    test_M=bte,
                    oracle=oracle,
                    fixed=fixed,
                    penalty=pen,
                    optimizer_success=bool(res.success),
                )
        for k, tag in zip(models, ["lcdm", "cfm_flat"]):
            values = np.array([r[k]["oracle"] / r["test"] for r in out])
            assert (
                abs(values.mean() - direct[tag]["mean"]) < 1.0e-8
                and abs(values.std() - direct[tag]["std"]) < 1.0e-8
            )
        return out


grid = np.linspace(0, 2.50, 2501)
assert max(sn.z) < grid[-1]


def residual(k, p):
    Y = 1 / bao.expansion(grid, k, p)
    a = CubicSpline(grid, Y, extrapolate=False).antiderivative()
    return sn.mags - 5 * np.log10((1 + sn.zhel) * (a(sn.z) - a(0.0)))


def white(L, y):
    return solve_triangular(L, y, lower=True, check_finite=False)


def profile(x, b):
    b0 = b @ x / (b @ b)
    return x - b * b0, b0


def jacobian(k, p):
    x = 1 + grid
    a = 1 / x
    m = p[0]
    if k == "LCDM":
        M = x**3 * m + 1 - m
        J = (x**3 - 1)[:, None]
    else:
        _, K, t = p
        S = (np.sinh(K * a) / np.sinh(K)) * (np.cosh(K * (1 - t)) / np.cosh(K * (a - t)))
        M = x**3 * m + (1 - m) * S
        g = (
            a / np.tanh(K * a)
            - 1 / np.tanh(K)
            + (1 - t) * np.tanh(K * (1 - t))
            - (a - t) * np.tanh(K * (a - t))
        )
        b = K * (np.tanh(K * (a - t)) - np.tanh(K * (1 - t)))
        J = np.column_stack([x**3 - S, (1 - m) * S * g, (1 - m) * S * b])
    mat = np.column_stack([M ** (-0.5), J * M[:, None] ** (-1.5)])
    F = CubicSpline(grid, mat, axis=0, extrapolate=False).antiderivative()
    data = F(sn.z) - F(0.0)
    return (2.5 / np.log(10.0)) * data[:, 1:] / data[:, 0, None]


def solve_fold(tr, te, k, full, L=None):
    if full:

        def transform(v):
            return white(L, v[tr])
    else:

        def transform(v):
            return v[tr] / sn.sig[tr]

    h = transform(np.ones(n))

    def fun(p):
        return profile(transform(residual(k, p)), h)[0]

    def jac(p):
        j = jacobian(k, p)[tr]
        j = white(L, j) if full else j / sn.sig[tr, None]
        return j - np.outer(h, (h @ j) / (h @ h))

    def obj(p):
        r = fun(p)
        return r @ r

    box = np.array(sn.REPL[k])
    starts = []
    if k == "LCDM":
        a = minimize_scalar(
            lambda m: obj([m]), method="bounded", bounds=box[0], options={"xatol": 1.0e-12}
        )
        starts = [[a.x]]
    else:
        # Fixed starting points and a bounded global search. No held-out fitted parameters.
        starts = [
            [0.18, 1.0, 0.4],
            [0.4, 1.0, 0.7],
            [0.3, 8.0, 0.3],
            [0.3, 10.0, 0.6],
            [0.4, 48.0, 0.7],
            [0.35, 48.0, 0.4],
        ]
        a = differential_evolution(
            obj, box, seed=6109, maxiter=180, popsize=11, polish=False, tol=1.0e-8
        )
        starts.append(a.x)
        logbox = box.copy()
        logbox[1] = np.log(box[1])

        def unpack(v):
            return [v[0], np.exp(v[1]), v[2]]

        logfit = differential_evolution(
            lambda v: obj(unpack(v)),
            logbox,
            seed=682,
            polish=False,
            maxiter=180,
            popsize=11,
            tol=1.0e-8,
        )
        starts.append(unpack(logfit.x))
    trials = []
    failed = []
    for p0 in starts:
        r = least_squares(
            fun,
            np.clip(p0, *box.T),
            jac=jac,
            bounds=box.T,
            x_scale=(np.array([0.2, 10.0, 0.3]) if k == "CRM_I" else 1.0),
            ftol=1.0e-11,
            gtol=1.0e-10,
            xtol=1.0e-11,
            max_nfev=420,
        )
        if not r.success:
            failed.append(dict(start=list(p0), chi2=obj(r.x), end=r.x.tolist(), msg=str(r.message)))
        else:
            trials.append((obj(r.x), r.x.tolist()))
    assert trials and (k == "LCDM" or len(trials) >= 2)
    val, p = min(trials)
    assert all(v["chi2"] >= val - 1.0e-6 for v in failed)
    assert all(obj(start) >= val - 1.0e-6 for start in starts)
    raw = residual(k, p)
    res, offset = profile(transform(raw), h)
    o = dict(params=p, train=val, train_M=offset, starts=trials, nonconverged=failed)
    if full:
        H = sn.cov[np.ix_(te, tr)]
        K = cho_solve((L, True), H.T).T
        S = sn.cov[np.ix_(te, te)] - K @ H.T
        d = np.ones(len(te)) - K @ np.ones(len(tr))
        s2 = h @ h
        S = (S + S.T) * 0.5
        pred = S + np.outer(d, d) / s2
        q = raw[te] - K @ raw[tr] - d * offset
        R = white(cholesky(pred, lower=True), q)
        squared = R @ R
        allr, _ = profile(white(sn.L, raw), sn.ones)
        gap = abs(squared - ((allr @ allr) - val))
        assert gap < 1.0e-6
        o.update(conditional=squared, schur_check=gap)
    else:
        q = raw[te]
        err = sn.sig[te]
        r, te_offset = profile(q / err, 1 / err)
        v = (q - offset) / err
        pen = (offset - te_offset) ** 2 * sum(err**-2)
        assert abs(v @ v - r @ r - pen) < 1.0e-7
        o.update(oracle=r @ r, fixed=v @ v, test_M=te_offset, penalty=pen)
    return o


def experiment(groups, full, strict):
    assert np.array_equal(np.sort(np.concatenate(groups)), np.arange(n))
    out = []
    for i, te in enumerate(groups):
        tr = np.sort(np.concatenate([t for j, t in enumerate(groups) if j != i]))
        te = np.sort(te)
        r = meta(tr, te)
        out.append(r)
        if strict:
            assert r["overlap_id"] == 0
        L = cholesky(sn.cov[np.ix_(tr, tr)], lower=True) if full else None
        for k in models:
            r[k] = solve_fold(tr, te, k, full, L)
        if full:
            print(
                "FOLD",
                i,
                len(te),
                round(r["CRM_I"]["conditional"] - r["LCDM"]["conditional"], 5),
                r["CRM_I"]["params"],
                flush=True,
            )
    return out


def store(name, out):
    summary = dict(rows_with_seen_id=sum(r["test_rows_with_seen_id"] for r in out))
    for k in ("oracle", "fixed", "conditional"):
        if k not in out[0]["LCDM"]:
            continue
        L = np.array([[r[m][k] for m in models] for r in out])
        total = L.sum(0)
        diffs = L[:, 1] - L[:, 0]
        summary[k] = dict(
            totals=total.tolist(),
            per_row=(total / n).tolist(),
            paired=diffs.tolist(),
            change=float(sum(diffs)),
        )
    info["sets"][name] = dict(folds=out, summary=summary)
    print(
        "REPORT",
        name,
        summary["rows_with_seen_id"],
        [(m, round(q["change"], 6)) for m, q in summary.items() if isinstance(q, dict)],
        round(time.monotonic() - tic, 1),
        flush=True,
    )
    Path("cv_v3_partial.json").write_text(json.dumps(info, indent=2, allow_nan=False) + "\n")


if __name__ == "__main__":
    info["jac_errors"] = []
    for k, ps in [
        ("LCDM", [[0.38]]),
        ("CRM_I", [[0.31, 0.53, 0.2], [0.4, 8.0, 0.54], [0.3, 49.0, 0.72]]),
    ]:
        for p in ps:
            P = np.asarray(p)
            J = jacobian(k, p)
            for i, v in enumerate(np.eye(len(p))):
                deriv = (residual(k, P + 1.0e-5 * v) - residual(k, P - 1.0e-5 * v)) / 2.0e-5
                d = float(max(abs(deriv - J[:, i])))
                info["jac_errors"].append(d)
                assert d < 2.0e-6, (k, p, i, d)
    store("legacy", old())
    store("correct_diag", experiment(rowfolds, False, False))
    store("correct_full_rows", experiment(rowfolds, True, False))
    for k in [42, 116, 6859, 82421, 64513, "block"]:
        store("CID_" + str(k), experiment(grouped(k), True, True))
    info.update(runtime_s=time.monotonic() - tic, complete=True)
    Path("cv_v3.json").write_text(json.dumps(info, indent=2, allow_nan=False) + "\n")
    print("CV_COMPLETE", info["ids"], round(info["runtime_s"]), flush=True)
