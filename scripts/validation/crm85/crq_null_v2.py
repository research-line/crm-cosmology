"""Constant replacement controls for a direct, H-dependent or tangential G term."""

import json, sys, time
from pathlib import Path
import numpy as np
from scipy.special import expit, logsumexp
from scipy.stats import qmc
from scipy.linalg import solve_triangular
from crq import sn, bao, base, hashes, now
import crq_int as I
from crq_int import R, order, likelihood, details, raw, merge

tic = time.monotonic()
if not __debug__:
    raise RuntimeError("Assertions required")
files = (
    "crq_null_v2.py crq_int.py cv_vier.py cv_v3.json mar_LCDM.json cv_vier_CRM_I_17.json".split()
)
seeds = [84590, 32414, 533551, 822782, 97, 163, 1084323, 7006]
BOUNDS = {
    k: np.array(
        [
            (0.05, 0.6),
            (0.05, 12) if k == "tgc" else (0.0, 3.0),
            (0, 1.2) if k == "tgc" else (0.05, 3.0),
            (0.0, 1.0),
        ]
    )
    for k in ("tgc", "eg", "g")
}


def parts(kind, p):
    m, u, v, w = p.T
    q, d = (1 - v, 0.5 / u) if kind == "tgc" else (u, v)
    return m, q, d, w


def value(z, kind, p):
    x = 1 + np.atleast_1d(z)
    m, q, d, w = (u[:, None] for u in parts(kind, p))
    G = expit((q - z) / d) / expit(q / d)
    y = m * x**3 + (1 - m) * (1 - w)
    b = (1 - m) * w * G
    if kind == "g":
        return np.sqrt(y + b)
    return 0.5 * (b + np.sqrt(b * b + 4 * y))


def quantities(kind, p):
    E = value(base.grid, kind, p)
    assert np.min(E) > 0 and max(abs(E[:, 0] - 1)) < 5.0e-13
    anti = base.CubicSpline(base.grid, 1 / E, axis=1, extrapolate=False).antiderivative()
    dist = anti(base.allz) - anti(0)[:, None]
    S = sn.mags[:, None] - 5 * np.log10(dist[:, : len(sn.z)] * (1 + sn.zhel)).T
    dm = dist[:, -len(bao.UZ) :][:, bao.IZ]
    dh = (1 / value(bao.UZ, kind, p))[:, bao.IZ]
    pred = np.where(bao.T == "DM_over_rs", dm, dh)
    pred[:, 0] = np.cbrt(bao.Z[0] * dh[:, 0] * dm[:, 0] ** 2)
    B = solve_triangular(sn.Lb, pred.T, lower=True, check_finite=False)
    return S, B


def model(p, kind):
    S, B = quantities(kind, p)
    V = likelihood(S)
    b = base.marg(sn.bobs[:, None], B, 5.0, 80.0)[3]
    assert np.isfinite(V).all() and np.isfinite(b).all()
    return np.column_stack([V, V + b[:, None], b])


def evaluate(p, kind):
    return np.vstack([model(p[i : i + 128], kind) for i in range(0, len(p), 128)])


def draw(kind, u):
    lo, hi = BOUNDS[kind].T
    p = lo + (hi - lo) * u
    if kind == "tgc":
        p[:, 1], lin, lg = I.measure(u[:, 1], 12.0)
    else:
        p[:, 2], lin, lg = I.measure(u[:, 2], 3.0)
    _, q, d, w = parts(kind, p)
    x = 1.5
    h0 = np.sqrt(1 + 0.313 * (x**3 - 1))
    g = expit((q + 1 - x) / d) / expit(q / d)
    r = 1 - w + w * (h0 if kind != "g" else 1.0) * g
    mp = (h0 * h0 - r) / (x**3 - r)
    p[:, 0], wm = I.matter(u[:, 0], mp)
    return p, {"base": wm * lin, "base_log": wm * lg}


def history(kind, p, x):
    m, q, d, w = parts(kind, p)
    G = expit((q + 1 - x) / d) / expit(q / d)
    ug = x / d * expit((x - 1 - q) / d)
    M = m * x**3
    U = (1 - m) * (1 - w)
    E = value(x - 1, kind, p)[:, 0]
    Q = (1 - m) * w * G
    if kind == "g":
        return -Q * ug / (3 * (U + Q)), (3 * M - Q * ug) / (2 * E * E)
    Q *= E
    return (3 * M * Q - 2 * E * E * (Q * ug)) / (3 * (U + Q) * (2 * E * E - Q)), (
        3 * M - Q * ug
    ) / (2 * E * E - Q)


def posterior(kind, p, logs, weights, fine=True):
    # The three columns correspond to SN, BAO, and the joint data vector.
    m, q, d, w = parts(kind, p)
    a0, h = history(kind, p, 1.0)
    a2, _ = history(kind, p, 3.33)
    extra = {"m": m, "w0": a0 - 1, "q0": h - 1}
    vals = {"lambda": w}
    if fine:
        vals.update(extra)
    ix = {k: np.argsort(t) for k, t in vals.items()}
    J = (a0 > 0) & (a2 < 0)
    out = {}
    for key, v in weights.items():
        z = logsumexp(logs, b=v[:, None], axis=0)
        W = v[:, None] * np.exp(logs - z)
        assert np.max(abs(W.sum(0) - 1)) < 2.0e-8
        rec = dict(
            prob_low=(w < 0.1) @ W,
            prob_high=(w > 0.9) @ W,
            mean=w @ W,
            pJ=J @ W,
            priorJ=(v @ J) / v.sum(),
        )
        for name, xx in vals.items():
            idx = ix[name]
            cw = np.cumsum(W[idx, :], axis=0)
            rec[name] = np.array(
                [xx[idx[np.searchsorted(cw[:, j], [0.16, 0.5, 0.84])]] for j in range(3)]
            )
        out[key] = rec
    return out


def main(kind, power):
    if kind not in BOUNDS:
        raise ValueError(kind)
    out = dict(kind=kind, inputs=hashes(files), utc=now(), seeds=seeds, power=power, order=order)
    rows = []
    coarse = []
    mini = []
    points = []
    logs = []
    rates = []
    for seed in seeds:
        u = qmc.Sobol(len(BOUNDS[kind]), scramble=True, seed=seed).random_base2(power)
        pts, w = draw(kind, u)
        V = evaluate(pts, kind)
        d = raw(V, w)
        rows.append(d)
        cut = len(V) // 4
        coarse.append(raw(V[:cut], {k: v[:cut] for k, v in w.items()}))
        mini.append({k: details(v["z"]) for k, v in d.items()})
        points.append(pts)
        rates.append(w)
        logs.append(V[:, [0, -1, 36]].copy())
        print(
            kind,
            seed,
            np.round(mini[-1]["base"]["lnB"], 4),
            round(min(d["base"]["ess"])),
            round(time.monotonic() - tic, 2),
            flush=True,
        )
        del V
    out["reps"] = mini
    out["coarse"] = merge(coarse)
    out["fine"] = merge(rows)
    for key, cut in [("coarse", 2 ** (power - 2)), ("fine", 2**power)]:
        w = {k: np.concatenate([r[k][:cut] for r in rates]) for k in rates[0]}
        post = posterior(
            kind,
            np.vstack([r[:cut] for r in points]),
            np.vstack([r[:cut] for r in logs]),
            w,
            key == "fine",
        )
        for k, r in post.items():
            out[key][k]["post"] = r
    for name, a in out["fine"].items():
        c = out["coarse"][name]

        def lim(key):
            y = np.array([v[name][key] for v in mini])
            return abs(np.array(c[key]) - a[key]), y.std(0, ddof=1) / np.sqrt(len(y))

        d, se = lim("score")
        dl, sel = lim("lnB")
        gap = float(abs(a["post"]["lambda"] - c["post"]["lambda"]).max())
        ok = (
            max(dl) < 0.05
            and max(sel) < 0.025
            and d.max() < 0.10
            and se.max() < 0.05
            and gap < 0.02
            and a["ess_min"] > 500
            and abs(a["prior"] - 1) < 0.01
        )
        a.update(delta=d, se=se, ln_delta=dl, ln_se=sel, qgap=gap, stable=bool(ok))
        print(
            kind,
            name,
            round(a["ess_min"]),
            np.round(a["lnB"], 4),
            np.round(a["post"]["lambda"][2], 3),
            np.round(np.array(a["score"])[:, [1, 6]], 4).tolist(),
            np.round([d.max(), se.max(), max(dl), max(sel), gap], 5),
            a["stable"],
            flush=True,
        )
    out.update(runtime_s=time.monotonic() - tic, n=len(seeds) * 2**power)
    f = Path("crq_null_" + kind + "_" + str(power) + ".json")
    with f.open("x") as h:
        json.dump(out, h, indent=2, allow_nan=False, default=lambda u: u.tolist())
    print("CRQ_NULL_OK", kind, power, round(out["runtime_s"]), flush=True)


if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[2]))
