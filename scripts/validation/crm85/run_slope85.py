"""Conditional diagnostics for the running-index profile.
No perturbation or abundance prediction. Output for the bilingual paper.
"""

from pathlib import Path
import math, json, hashlib
import numpy as np
from scipy.optimize import minimize_scalar
import mpmath as mp


def sha(f):
    return hashlib.sha256(Path(f).read_bytes()).hexdigest()


files = [
    "run_slope85.py",
    "joint_bao_full.json",
    "joint_bao_suppr.json",
    "more_desi_corr.json",
    "r85fit_tab_corr.json",
]
out = {"source": {f: sha(f) for f in files}, "cases": {}}
for f in files[1:]:
    raw = json.loads(Path(f).read_text())
    if "best" in raw:
        seq = [(key, raw["best"][key]["p"], key[-1] == "1") for key in ["ee0", "pp0", "ee1", "pp1"]]
    else:
        seq = [(key, list(raw[key]["params"].values()), "suppr" in f) for key in ["paper", "phys"]]
    for key, p, sup in seq:
        be, at, al, H, am, k, t, n = p
        b = 0.02237 / (H / 100) ** 2
        r = 2.4728e-5 * (1 + 0.2271 * 3.046) / (H / 100) ** 2

        def phys(a):
            k1 = (a / at) ** n
            B = 2.02 + (be - 2.02) / (1 + k1)
            Bt = (2.02 - be) * n * k1 / (1 + k1) ** 2
            W = b * a / (b * a + r) if sup else 1.0
            mu = (1 + np.sqrt(np.pi) * (a / am) ** 4) / (1 + (a / am) ** 4)
            return dict(
                beta=B,
                mu=mu,
                W=W,
                local=B + np.log(a) * Bt - (1 - W),
                ratio=al * W / r * a ** (4 - B),
            )

        with mp.workdps(55):

            def logdens(y):
                a = mp.exp(y)
                return (
                    mp.log(al)
                    + (mp.log(b * a / (b * a + r)) if sup else 0)
                    - (mp.mpf("2.02") + (be - mp.mpf("2.02")) / (1 + (a / at) ** n)) * y
                )

            def err(a):
                return float(abs(mp.diff(logdens, mp.log(float(a))) + phys(float(a))["local"]))

            grid = np.unique(np.r_[np.geomspace(1e-9, 1, 451), at, am, t])
            worst = max(err(a) for a in grid)
            assert worst < 2.0e-13, worst
        j = np.argmax([phys(x)["local"] for x in grid if x <= 1])
        a = grid[j]
        peak = minimize_scalar(
            lambda y: -phys(math.exp(y))["local"],
            bounds=np.log([grid[max(0, j - 1)], grid[min(j + 1, len(grid) - 1)]]),
            method="bounded",
            options={"xatol": 1.0e-13},
        )
        vals = {
            name: phys(x)
            for name, x in [
                ("bbn_scale", 1e-9),
                ("recomb", 1 / 1090.8),
                ("at", at),
                ("amu", am),
                ("today", 1.0),
            ]
        }
        row = dict(
            p=p,
            points=vals,
            max_deriv_error=worst,
            tested=len(grid),
            max_sample=[math.exp(peak.x), -peak.fun],
        )
        if key == "paper" and f == files[1]:
            row["profiles"] = [
                [float(a), float(phys(a)["beta"]), float(phys(a)["local"]), float(phys(a)["mu"])]
                for a in np.geomspace(0.0001, 1, 201)
            ]
        out["cases"][f + "_" + key] = row
print(
    "SLOPE85",
    len(out["cases"]),
    sum(x["tested"] for x in out["cases"].values()),
    max(x["max_deriv_error"] for x in out["cases"].values()),
)
with open("run_slope85.json", "x") as h:
    json.dump(out, h, indent=2, allow_nan=False)
