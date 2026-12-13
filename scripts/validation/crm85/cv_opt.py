"""Independent optimizer diagnostic using explicit projected precision and SLSQP."""

import json, sys, time
from pathlib import Path
import numpy as np
from scipy.optimize import minimize
from scipy.linalg import solve
import cv_v3 as a
from cv_v3 import sn, bao, residual, jacobian

if not __debug__:
    raise RuntimeError("Assertions required")
tic = time.monotonic()
run = json.loads(Path("cv_v3.json").read_text())
assert run["complete"] and all(bao.digest(k) == v for k, v in run["hashes"].items())
files = ["cv_opt.py", "cv_v3.json", "cv_v3.py", "SN.dat", "SN.cov"]
out = dict(sha={k: bao.digest(k) for k in files}, groups={})


def check(r, full):
    te = np.array(r["held"])
    tr = np.setdiff1d(np.arange(a.n), te)
    if full:
        P = solve(sn.cov[np.ix_(tr, tr)], np.eye(len(tr)), assume_a="pos")
    else:
        P = np.diag(sn.sig[tr] ** -2)
    u = P.sum(0)
    G = P - np.outer(u, u) / u.sum()
    G = (G + G.T) / 2
    assert max(abs(G @ np.ones(len(tr)))) < 1.0e-7
    row = {}
    for k in ["LCDM", "CRM_I"]:
        lo, hi = np.array(sn.REPL[k]).T
        p = np.array(r[k]["params"])
        assert np.all((lo <= p) & (p <= hi))
        scale = hi - lo

        def value(t):
            y = residual(k, t)[tr] - 23.8
            h = G @ y
            return y @ h, 2 * jacobian(k, t)[tr].T @ h

        count = 0
        ok = []
        tries = []

        def attempt(seed, frozen=None):
            ind = np.arange(len(lo))
            if frozen is not None:
                ind = ind[ind != frozen]
            base = p.copy()
            if frozen is not None:
                base[frozen] = hi[frozen]

            # Scale variables to the unit cube. Optimize the training criterion only.
            def f(z):
                t = base.copy()
                t[ind] = lo[ind] + scale[ind] * z
                V, J = value(t)
                return V, J[ind] * scale[ind]

            z = (np.array(seed) - lo) / scale
            r = minimize(
                f,
                z[ind],
                method="SLSQP",
                jac=True,
                bounds=[(0.0, 1.0)] * len(ind),
                options={"ftol": 1.0e-11, "maxiter": 360},
            )
            base[ind] = lo[ind] + r.x * scale[ind]
            y = dict(
                p=base.tolist(),
                chi2=float(r.fun),
                success=bool(r.success),
                status=int(r.status),
                held=frozen,
            )
            if r.success:
                ok.append(r.fun)
            tries.append(y)

        attempt(p)
        if k == "CRM_I":
            active = int(np.argmin((hi - p) / scale))
            assert (hi[active] - p[active]) / scale[active] < 1.0e-5
            for seed in (
                [0.21, 4.0, 0.56],
                [0.42, 43.0, 0.45],
                [0.22, 19.0, 0.74],
                [0.4, 1.3, 0.22],
            ):
                attempt(seed)
            attempt(p, active)
            attempt([0.32, 10.0, 0.50], active)
        else:
            active = None
            attempt([0.32])
        val, grad = value(p)
        err = abs(val - r[k]["train"])
        assert err < 1.0e-6
        g = grad * scale
        q = np.minimum(p - lo, hi - p) / scale
        kt = np.where(
            (p - lo) / scale < 1.0e-5,
            np.minimum(g, 0),
            np.where((hi - p) / scale < 1.0e-5, np.maximum(g, 0), g),
        )
        best = min([v["chi2"] for v in tries])
        row[k] = dict(
            d_achieved=float(val - best),
            d_success=float(val - min(ok)) if ok else None,
            max_grad_KKT=float(max(abs(kt))),
            raw_gradient=g.tolist(),
            active=active,
            close_active=bool(
                any(
                    t["held"] is not None and t["success"] and abs(t["chi2"] - val) < 1e-5
                    for t in tries
                )
            ),
            checked=err,
            trials=tries,
        )
    return row


for name, t in run["sets"].items():
    if name == "legacy":
        continue
    rows = [check(r, name != "correct_diag") for r in t["folds"]]
    out["groups"][name] = rows
    print(
        name,
        max(r["CRM_I"]["d_achieved"] for r in rows),
        max(r["CRM_I"]["max_grad_KKT"] for r in rows),
        sum(r["CRM_I"]["close_active"] for r in rows),
        flush=True,
    )
rows = [q[k] for t in out["groups"].values() for q in t for k in ["CRM_I", "LCDM"]]
out["max_change"] = max(x["d_achieved"] for x in rows)
out["max_gap"] = max(x["checked"] for x in rows)
out["max_grad"] = max(x["max_grad_KKT"] for x in rows)
out["success"] = sum(1 for x in rows if x["d_success"] is not None and abs(x["d_success"]) < 1e-5)
out["runtime_s"] = time.monotonic() - tic
Path("cv_opt.json").write_text(json.dumps(out, indent=2, allow_nan=False) + "\n")
print("OPT_RESULTS", out["max_change"], out["max_gap"], out["max_grad"], out["success"])
