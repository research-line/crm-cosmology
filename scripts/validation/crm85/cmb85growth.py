"""Separate growth observables. No observed redshift-space or flux spectra are fitted."""

import json, sys, math
from pathlib import Path
import numpy as np
from cmb85 import parameters, digest, classy


def run(key):
    p = parameters(key, "on")
    p.update({"z_max_pk": 2.5, "P_k_max_h/Mpc": 4.0})
    t = classy.Class()
    t.set(p)
    t.compute()
    d = dict(p=p, sigma8=t.sigma8(), omega_m=t.Omega_m(), theta=t.theta_s_100())
    d["S8"] = d["sigma8"] * np.sqrt(d["omega_m"] / 0.3)
    h = p["h"]
    rate = {}
    for z in [0.38, 0.51, 0.61]:
        values = []
        for step in [0.01, 0.005]:
            a = t.sigma(8 / h, (1 + z) * math.exp(-step) - 1)
            b = t.sigma(8 / h, (1 + z) * math.exp(step) - 1)
            values.append((a - b) / (2 * step))
        rate[str(z)] = values
    d["D_sigma8"] = rate
    d["linear_Mpc3"] = {
        str(z): [t.pk_lin(k * h, z) for k in [0.01, 0.1, 0.5, 1.0]] for z in [0.0, 2.3]
    }
    d["sigma_check"] = t.sigma(8 / h, 0.0)
    t.struct_cleanup()
    t.empty()
    return d


if __name__ == "__main__":
    path = Path("cmb85_growth.json")
    assert not path.exists()
    obj = dict(
        version=classy.__version__,
        binary_sha=digest(classy.__file__),
        scripts={f: digest(f) for f in [__file__, "cmb85.py"]},
        ks=[0.01, 0.1, 0.5, 1.0],
        results={},
    )
    for key in ["lcdm", "o2", "o5", "h3", "h10", "u10", "best"]:
        d = obj["results"][key] = run(key)
        d["ratios"] = {
            z: (np.array(t) / obj["results"]["lcdm"]["linear_Mpc3"][z]).tolist()
            for z, t in d["linear_Mpc3"].items()
        }
        print(key, d["sigma8"], d["S8"], d["D_sigma8"]["0.38"], d["ratios"]["2.3"], flush=True)
        path.write_text(json.dumps(obj, indent=2, allow_nan=False) + "\n")
    print("GROWTH_OK")
