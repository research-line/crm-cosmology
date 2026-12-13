"""Independent restarts for the two DESI scenarios, same likelihood, same bounds.
Seed transfer after inspecting the first runs, with a larger evaluation budget."""

import r85fit_v2 as base
import numpy as np
from scipy.optimize import least_squares
from pathlib import Path
import time, sys, json

assert __debug__
ds = sys.argv[1]
assert ds in ("desi", "desi_corr")
t0 = time.monotonic()
files = ["r85fit_" + n + ".json" for n in ("desi", "desi_corr", "full_corr")]
first = [json.loads(Path(f).read_text())["best"] for f in files]
ori = first[int(ds == "desi_corr")]
out = dict(
    inputs={p: base.digest(p) for p in files + ["r85fit_v2.py", "r85_more.py"]},
    best={"lc0": ori["lc0"]},
    trials={},
    dataset=ds,
)
bounds = base.enc(base.lows), base.enc(base.highs)
for link in ["ep0", "pe0", "ee0", "pp0", "pp1", "ep1", "pe1", "ee1"]:
    mode = link[:2]
    sup = int(link[2])

    def res(a):
        return base.evalp(base.dec(a), sup, mode, ds)

    seq = [ori[link]["p"]] + [d[link]["p"] for d in first if d is not ori]
    seq += [ori[l]["p"] for l in ori if l not in ("lc0", link)]
    seq += [
        d["p"]
        for d in out["best"].values()
        if len(d["p"]) > 2 and d["chi"] < ori[link]["chi"] - 0.05
    ]
    results = []
    for i, p in enumerate(seq):
        a = least_squares(
            res,
            base.enc(p).clip(*bounds),
            bounds=bounds,
            ftol=1.0e-10,
            xtol=4.0e-11,
            gtol=4.0e-10,
            x_scale="jac",
            max_nfev=3500 if i == 0 else 1150,
        )
        row = base.evalp(base.dec(a.x), sup, mode, ds, True)
        assert abs(row["chi"] - 2 * a.cost) < 1.0e-7
        row.update(
            seed=i,
            evals=a.nfev,
            optimality=a.optimality,
            success=a.success,
            mask=a.active_mask,
            svd=np.linalg.svd(a.jac, compute_uv=False),
        )
        results.append(row)
    results.sort(key=lambda t: t["chi"])
    best = next((x for x in results if x["success"]), results[0])
    out["best"][link] = best
    out["trials"][link] = results
    print(
        link,
        results[0]["chi"],
        best["chi"],
        ori[link]["chi"],
        best["success"],
        time.monotonic() - t0,
        flush=True,
    )
out["runtime_s"] = time.monotonic() - t0
base.write(out, "more_" + ds + ".json")
print("MORE_OK", ds)
