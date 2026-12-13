"""Independent adaptive-quadrature and covariance check for CRQCM at fixed parameters.
Independent reference uses no expansion, integration or score routines from CRQCM.
"""

import math, json, sys, time
from pathlib import Path
import numpy as np
from scipy.integrate import quad
from verify_sn import checksum, z, hel, mags, sym
from verify_marginal import numeric
from verify import scalar
import verify as b
from mpmath import mp

mp.dps = 55


def independent(kind, P, check_cv):
    p = list(map(float, P))
    breaks = []
    if kind in ("mix", "shared", "tied", "linked"):
        if kind == "mix":
            m, k, t, q, d, w = p
        if kind == "shared":
            m, k, t, w = p
            q = d = None
        if kind in ("tied", "linked"):
            m, q, d = p[:3]
            w = p[3] if kind == "tied" else 0
            k = (1 + q) ** 2 / (2 * d)
            t = 1 / (1 + q)
        if t > 0:
            breaks.append(1 / t - 1)
        if q != None:
            breaks.append(q)

        def h(z, num=math):
            x = 1 + z
            C = (
                num.expm1(-2 * k / x)
                / num.expm1(-2 * k)
                * (1 + num.exp(2 * k * (t - 1)))
                / (1 + num.exp(2 * k * (t - 1 / x)))
            )
            G = C if kind == "shared" else (1 + num.exp(-q / d)) / (1 + num.exp((z - q) / d))
            R = (1 - m) * G * w / 2
            return R + num.sqrt(R * R + m * x**3 + (1 - m) * (1 - w) * C)

        X = lambda u: h(u, mp) ** 2 - m * (1 + u) ** 3
        hist = []
        for x in [mp.mpf("0"), mp.mpf("2.33")]:
            hist.append(
                [
                    float((1 + x) * mp.diff(X, x) / (3 * X(x))),
                    float((1 + x) * mp.diff(lambda z: h(z, mp), x) / h(x, mp)),
                ]
            )
    else:

        def h(z):
            return scalar(z, kind, p, 0.0)

        hist = None

    def dist(v):
        d, e = quad(
            lambda u: 1 / h(u),
            0,
            float(v),
            points=[r for r in breaks if 0 < r < v],
            epsabs=2.0e-12,
            epsrel=2.0e-12,
        )
        assert e < 1.0e-9
        return d

    y = mags - 5 * np.log10((1 + hel) * np.array([dist(v) for v in z]))
    dm = np.array([dist(r) for r in b.z])
    dh = np.array([1 / h(float(r)) for r in b.z])
    D = np.where([t[2][:2] == "DM" for t in b.data], dm, dh)
    D[0] = (b.z[0] * dh[0] * dm[0] ** 2) ** (1 / 3)
    a = numeric(b.obs, D, b.cov, 5, 80)
    s = numeric(y, np.ones_like(y), sym, 15, 30)
    vals = [s[-1]]
    if check_cv:
        for te in ix:
            train = np.ones(len(z), dtype=bool)
            train[te] = False
            ys = y[train]
            f = numeric(ys, np.ones_like(ys), sym[np.ix_(train, train)], 15, 30)
            vals.append(f[-1])
    return s, a, np.r_[vals, np.array(vals) + a[-1], a[-1]], hist


if __name__ == "__main__":
    tic = time.monotonic()
    import crq_int as c
    from crq import profiles

    src = json.loads(Path("cv_v3.json").read_text())
    ix = [
        r["held"]
        for k, s in src["sets"].items()
        if "conditional" in s["summary"]
        for r in s["folds"]
    ]
    assert len(ix) == 35
    data = json.loads(Path("crq_profile_all.json").read_text())
    assert all(checksum(k) == v for k, v in data["hashes"].items())
    out = dict(
        inputs={
            k: checksum(k)
            for k in [
                "crq_profile_all.json",
                "crq.py",
                "crq_int.py",
                "verify_crq.py",
                "verify_marginal.py",
                "verify.py",
                "verify_sn.py",
                "SN.dat",
                "SN.cov",
                "mean.txt",
                "cov.txt",
                "cv_v3.json",
            ]
        },
        cases=[],
    )
    w = 0.0
    n = 0
    worst = 0.0

    def probe(kind, p, label, all_sets, ds=None, best=None):
        global n, w, worst
        s, a, vals, hh = independent(kind, p, all_sets)
        pt = np.array([p])
        obs = c.evaluate(pt, kind)[0]
        if not all_sets:
            obs = obs[[0, 36, -1]]
        err = float(max(abs(vals - obs)))
        check = profiles(kind, pt)[0][0]
        err = max(err, float(max(abs(np.r_[s, a] - np.delete(check, [4, 9])))))
        if best is not None:
            chi = {"sn": s[0], "joint": s[0] + a[0], "bao": a[0]}[ds]
            err = max(err, abs(chi - best))
        if hh is not None:
            hd = [[t.item() for t in c.history(kind, pt, x)] for x in (1.0, 3.33)]
            w = max(w, float(np.max(abs(np.array(hh) - hd))))
        worst = max(err, worst)
        n += len(vals)
        out["cases"].append(
            dict(
                kind=kind,
                tag=label,
                params=p,
                maxerr=err,
                s=s,
                a=a,
                values=vals.tolist(),
                history=hh,
            )
        )

    for ds in ["joint", "sn", "bao"]:
        for kind, s in data["models"][ds].items():
            probe(kind, s["p"], ds, ds == "joint", ds, s["chi2"])
            if "curve" in s:
                for label, row in s["curve"].items():
                    probe(kind, row["p"], ds + "_" + label, False, ds, row["chi2"])
        print(ds, len(out["cases"]), n, worst, w, flush=True)
    for k, p in [
        ("mix", [0.3, 0.05, 1.2, 0.0, 0.05, 0.81]),
        ("mix", [0.37, 12.0, 0.66, 1.47, 0.05, 0.22]),
        ("tied", [0.4, 3.0, 0.05, 0.5]),
        ("shared", [0.28, 12.0, 1.2, 0.65]),
        ("linked", [0.34, 2.1, 0.05]),
    ]:
        probe(k, p, "edge", True)
    out.update(
        n_points=len(out["cases"]),
        n_scores=n,
        maxerr=worst,
        max_history_error=w,
        runtime_s=time.monotonic() - tic,
    )
    print("RESULT", len(out["cases"]), n, worst, w, flush=True)
    assert worst < 1.0e-4 and w < 1.0e-8
    with open("verified_crq.json", "x") as h:
        json.dump(out, h, indent=2, allow_nan=False)
    print("CRQ_VERIFY_OK", flush=True)
