"""Two equal local updates of standard variables at four fixed gravity shapes."""

import sys, json, time, math, hashlib
from pathlib import Path
import numpy as np
from cmb85 import DATA, parameters, digest, classy


def observed():
    ans = {}
    for s, record in DATA.items():
        assert digest(record["filename"]) == record["sha"]
        ell, y, dm, dp = np.loadtxt(record["filename"]).T
        ok = (ell >= 30) & (ell <= 2500) & (dm + dp > 0)
        ans[s] = ell[ok].astype(int), y[ok], (dp[ok] + dm[ok]) / 2
    return ans


obs = observed()
start = np.array([0.12, np.log(21.0), 0.9649])
h = np.array([0.00016, 0.0015, 0.0012])


def residual(key, p, trace):
    par = parameters(key, "on")
    par.update(omega_cdm=float(p[0]), A_s=float(np.exp(p[1]) * 1.0e-10), n_s=float(p[2]))
    t = classy.Class()
    try:
        t.set(par)
        t.compute()
        d = t.lensed_cl(2500)
        values = {}
        for s, (ell, y, e) in obs.items():
            theory = d[s.lower()][ell] * ell * (ell + 1) * (par["T_cmb"] * 1e6) ** 2 / (2 * np.pi)
            values[s] = (theory - y) / e
        v = np.concatenate(list(values.values()))
        assert np.isfinite(v).all() and len(v) == 6405
        row = dict(
            x=p.tolist(),
            chi2=float(v @ v),
            parts={s: float(a @ a) for s, a in values.items()},
            sigma8=t.sigma8(),
            theta=t.theta_s_100(),
            rd=t.rs_drag(),
        )
        trace.append(row)
        print(key, len(trace), round(row["chi2"], 8), flush=True)
        return v
    finally:
        t.struct_cleanup()
        t.empty()


def run(key):
    x = start.copy()
    trace = []
    f = residual(key, x, trace)
    pivots = [0]
    for scale in [1.0, 0.5]:
        rows = []
        for delta in np.diag(scale * h):
            rows.append(
                (residual(key, x + delta, trace) - residual(key, x - delta, trace)) / (2 * scale)
            )
        J = np.array(rows).T
        step, _, rank, _ = np.linalg.lstsq(J, -f, rcond=None)
        assert rank == 3
        step *= min(1.0, 10 / np.max(abs(step)))
        for fac in [1.0, 0.5, 0.25]:
            y = np.clip(x + step * h * fac, [0.10, 2.5, 0.9], [0.14, 3.5, 1.02])
            g = residual(key, y, trace)
            if g @ g < f @ f:
                x, f = y, g
                pivots.append(len(trace) - 1)
                break
        else:
            pivots.append(pivots[-1])
    return dict(shape=parameters(key, "on"), trace=trace, accepted=pivots, best=trace[pivots[-1]])


if __name__ == "__main__":
    path = Path("cmb85_profile.json")
    assert not path.exists()
    obj = dict(
        version=classy.__version__,
        binary_sha=digest(classy.__file__),
        scripts={f: digest(f) for f in [__file__, "cmb85.py"]},
        data=DATA,
        reference=start.tolist(),
        delta=h.tolist(),
        results={},
    )
    for key in ["lcdm", "h10", "u10", "best"]:
        obj["results"][key] = run(key)
        path.write_text(json.dumps(obj, indent=2, allow_nan=False) + "\n")
    print("PROFILE_OK", flush=True)
