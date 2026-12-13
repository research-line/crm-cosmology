"""Conditional predictive scores and prior averages for CRQCM. All scales integrated."""

import time, sys, json
from pathlib import Path
import numpy as np
from scipy.special import expit, ndtr, logsumexp
from scipy.stats import qmc
from scipy.linalg import solve_triangular, cholesky, cho_solve
import crq as c
from crq import sn, bao, base, hashes, now

BOUNDS = {
    "wide": c.M + [(0.05, 50.0), (0.0, 1.2), (0.0, 5.0), (0.05, 5.0)] + c.Z,
    "carbon": c.M + c.C + c.Z,
    "carbon_end": c.M + c.C,
}


def mapped(kind, p):
    if kind == "wide":
        return p
    if kind in ("carbon", "carbon_end"):
        m, k, t = p.T[:3]
        w = p[:, 3] if kind == "carbon" else np.ones(len(m))
        return np.c_[m, k, t, 1 - t, 0.5 / k, w]
    raise ValueError(kind)


def parts(kind, p):
    return c.parts("mix", mapped(kind, p))


def quantities(kind, p):
    return c.quantities("mix", mapped(kind, p))


def value(z, kind, p):
    return c.value(z, "mix", mapped(kind, p))


if not __debug__:
    raise RuntimeError("Assertions required")
tic = time.monotonic()
first = json.loads(Path("cv_v3.json").read_text())
assert first["complete"] and len(first["sets"]) == 9
assert all(bao.digest(k) == v for k, v in first["hashes"].items())
files = "crq_plus.py crq_int.py cv_vier.py cv_v3.json mar_LCDM.json cv_vier_CRM_I_17.json".split()
seeds = [42398, 77894, 4695, 972361, 5338, 72018, 3518, 38774]
splits = {k: v["folds"] for k, v in first["sets"].items() if "conditional" in v["summary"]}
assert len(splits) == 7
order = list(splits)
n = len(sn.z)
one = np.ones(n)
P = cho_solve((sn.L, True), np.eye(n))
P = (P + P.T) / 2
a = P @ one
h = one @ a
blocks = []
for k, rows in splits.items():
    for r in rows:
        te = np.array(r["held"])
        L = cholesky(P[np.ix_(te, te)], lower=True)
        s = solve_triangular(L, a[te], lower=True, check_finite=False)
        blocks.append((te, L, s, h - s @ s))
assert len(blocks) == 35


def score(Q, z, h):
    v = 23.8 + z / h
    b = np.sqrt(h)
    mass = ndtr((30 - v) * b) - ndtr((15 - v) * b)
    assert np.min(mass) > 0.9999999
    return -0.5 * (Q - z**2 / h) + 0.5 * np.log(2 * np.pi) - np.log(15 * b) + np.log(mass)


def likelihood(R):
    y = R - 23.8
    u = P @ y
    z = a @ y
    Q = (y * u).sum(0)
    ans = [score(Q, z, h)]
    for te, L, s, t in blocks:
        q = solve_triangular(L, u[te], lower=True, check_finite=False)
        ans.append(score(Q - (q * q).sum(0), z - s @ q, t))
    return np.column_stack(ans)


R0 = json.loads(Path("cv_vier_CRM_I_17.json").read_text())
ref = json.loads(Path("mar_LCDM.json").read_text())["fine"]["base"]["log_z"]
R = np.r_[R0["lcd"]["log_z"], ref[1]]
assert R0["order"] == order and abs(R[0] - ref[0]) < 1e-7 and abs(R[36] - ref[2]) < 1e-7


def model(p, kind):
    S, B = quantities(kind, p)
    V = likelihood(S)
    b = base.marg(sn.bobs[:, None], B, 5.0, 80.0)[3]
    assert np.isfinite(V).all() and np.isfinite(b).all()
    return np.column_stack([V, V + b[:, None], b])


def evaluate(p, kind):
    return np.vstack([model(p[i : i + 128], kind) for i in range(0, len(p), 128)])


def measure(u, hi):
    # Equal mixture of a flat density on the scale and a flat density in its logarithm.
    lo = 0.05
    A = np.log(hi / lo)

    def f(x):
        return 0.5 * ((x - lo) / (hi - lo) + np.log(x / lo) / A)

    y = np.geomspace(lo, hi, 20001)
    x = np.interp(u, f(y), y)
    for i in range(4):
        x -= (f(x) - u) / (0.5 / (hi - lo) + 0.5 / (x * A))
    assert max(abs(f(x) - u)) < 2e-13 and np.all((x >= lo) & (x <= hi))
    r = 0.5 / (hi - lo) + 0.5 / (x * A)
    return x, 1 / ((hi - lo) * r), 1 / (x * A * r)


def matter(u, m0):
    # Normalized mixture of uniform and two truncated normals.
    lo = 0.05
    hi = 0.60
    mu = np.clip(m0, 0.16, 0.51)
    coeff = [(0.27, 0.317, 0.059), (0.55, mu, 0.040)]
    const = [
        (w, b, r, ndtr((lo - b) / r), ndtr((hi - b) / r) - ndtr((lo - b) / r)) for w, b, r in coeff
    ]

    def F(x):
        c = 0.18 * (x - lo) / (hi - lo)
        for w, b, r, g, j in const:
            c += w * (ndtr((x - b) / r) - g) / j
        return c

    l = np.full_like(u, lo)
    h = np.full_like(u, hi)
    for _ in range(46):
        x = (l + h) / 2
        inc = F(x) < u
        l, h = np.where(inc, x, l), np.where(inc, h, x)
    x = (l + h) / 2
    r = 0.18 / (hi - lo)
    for w, b, s, g, j in const:
        r += w * np.exp(-0.5 * ((x - b) / s) ** 2) / (np.sqrt(2 * np.pi) * s * j)
    assert max(abs(F(x) - u)) < 2.0e-12
    return x, 1 / (r * (hi - lo))


def draw(kind, u):
    lo, hi = np.array(BOUNDS[kind]).T
    p = lo + (hi - lo) * u
    linK = linD = logK = logD = 1.0
    p[:, 1], linK, logK = measure(u[:, 1], hi[1])
    if kind == "wide":
        p[:, 4], linD, logD = measure(u[:, 4], hi[4])
    _, k, t, q, d, w = (None if r is None else r[:, 0] for r in parts(kind, p))
    x = 1.5
    h0 = np.sqrt(1 + 0.313 * (x**3 - 1))
    c = np.sinh(k / x) / np.sinh(k) * np.cosh(k * (1 - t)) / np.cosh(k * (1 / x - t))
    g = c if kind == "shared" else expit((q + 1 - x) / d) / expit(q / d)
    r = (1 - w) * c + w * h0 * g
    mp = (h0 * h0 - r) / (x**3 - r)
    p[:, 0], wm = matter(u[:, 0], mp)
    weights = {"base": wm * linK * linD, "base_log": wm * logK * logD}
    return p, weights


def history(kind, p, x):
    m, k, t, q, d, w = (None if r is None else r[:, 0] for r in parts(kind, p))
    a = 1 / x
    C = np.sinh(k * a) / np.sinh(k) * np.cosh(k * (1 - t)) / np.cosh(k * (a - t))
    U = (1 - m) * (1 - w) * C
    # Stable a*dlnC/da
    uc = k * a * np.cosh(k * t) / (np.sinh(k * a) * np.cosh(k * (a - t)))
    if kind == "shared":
        G = C
        ug = uc
    else:
        G = expit((q + 1 - x) / d) / expit(q / d)
        ug = x / d * expit((x - 1 - q) / d)
    M = m * x**3
    E = value(x - 1, kind, p)[:, 0]
    Q = (1 - m) * w * E * G
    r = (3 * M - U * uc - Q * ug) / (2 * E * E - Q)
    return (3 * M * Q - 2 * E * E * (U * uc + Q * ug)) / (3 * (U + Q) * (2 * E * E - Q)), r


def details(z):
    B = (z[:-1] - R[:-1]).reshape(2, 36)
    folds = -2 * (B[:, 0:1] - B[:, 1:]).reshape(2, -1, 5)
    return dict(
        lnB=(z - R)[[0, -1, 36]].tolist(), score=folds.sum(axis=2).tolist(), per_fold=folds.tolist()
    )


def raw(V, density):
    data = {}
    for name, p in density.items():
        w = p[:, None] / len(p)
        z = logsumexp(V, axis=0, b=w)
        s = np.exp(V - z) * w
        assert np.allclose(s.sum(0), 1.0, atol=2.0e-9, rtol=0.0)
        data[name] = dict(z=z, ess=1 / (s * s).sum(0), count=w.sum())
    return data


def posterior(kind, p, logs, weights, fine=True):
    # The three columns correspond to SN, BAO, and the joint data vector.
    m, k, t, q, d, w = (None if r is None else r[:, 0] for r in parts(kind, p))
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


def merge(rows):
    data = {}
    for name in rows[0]:
        parts = [r[name] for r in rows]
        m = len(rows)
        Z = np.array([p["z"] for p in parts])
        z = logsumexp(Z, axis=0) - np.log(m)
        ess = 1 / np.sum(np.exp(2 * (Z - z)) / np.array([p["ess"] for p in parts]) / m**2, axis=0)
        prior = np.mean([p["count"] for p in parts])
        data[name] = dict(
            log_z=z.tolist(),
            ess_min=float(min(ess)),
            ess_all=ess[[0, -1, 36]],
            prior=float(prior),
            **details(z),
        )
    return data


def main(kind, power):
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
    f = Path("crq_plus_" + kind + "_" + str(power) + ".json")
    with f.open("x") as h:
        json.dump(out, h, indent=2, allow_nan=False, default=lambda u: u.tolist())
    print("CRQ_PLUS_OK", kind, power, round(out["runtime_s"]), flush=True)


if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[2]))
