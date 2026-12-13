"""Pointwise marginal likelihood check. No use of marginal.py, joint.py or fit.py computations."""

import sys, json, time
from pathlib import Path
import numpy as np
from scipy.integrate import quad
from scipy.linalg import solve
from verify_sn import direct, checksum, z, hel, mags, sym
import verify as b


def numeric(y, x, C, lo, hi):
    a, d = solve(C, np.column_stack([y, x]), assume_a="pos").T
    width = 1 / np.sqrt(x @ d)
    center = (x @ a) / (x @ d)

    def score(p):
        return (y - p * x) @ (a - p * d)

    f0 = score(center)
    assert lo < center < hi
    knots = [center + j * width for j in [-12, -6, -2, 0, 2, 6, 12] if lo < center + j * width < hi]
    val, err = quad(
        lambda p: np.exp((f0 - score(p)) / 2), lo, hi, epsabs=2.0e-11, epsrel=5.0e-10, points=knots
    )
    assert err < 1e-8 * val
    return [f0, center, 1 / width, -0.5 * f0 + np.log(val / (hi - lo))]


def independent(kind, p):
    y = mags - 5 * np.log10((1 + hel) * direct(kind, p, z))
    s = numeric(y, np.ones_like(y), sym, 15, 30)
    d = direct(kind, p, b.z)
    h = np.array([1 / b.scalar(zi, kind, p, 0) for zi in b.z])
    X = np.where([t[2][:2] == "DM" for t in b.data], d, h)
    X[0] = (b.z[0] * h[0] * d[0] ** 2) ** (1 / 3)
    a = numeric(b.obs, X, b.cov, 5, 80)
    return np.array(s + a)


if __name__ == "__main__":
    start = time.monotonic()
    report = {
        "inputs": {
            f: checksum(f)
            for f in [
                "verify_marginal.py",
                "verify.py",
                "verify_sn.py",
                "SN.dat",
                "SN.cov",
                "mean.txt",
                "cov.txt",
            ]
        },
        "cases": {},
    }
    n = 0
    worst = 0.0
    for model in ["LCDM", "CRM_I", "QCD_EXP", "a_times_H", "z_direct"]:
        f = "mar_" + model + ".json"
        row = json.loads(Path(f).read_text())
        assert all(checksum(k) == h for k, h in row["hashes"].items())
        report["inputs"][f] = checksum(f)
        table = report["cases"][model] = []
        for q in row["checks"]:
            r = independent(model, q["params"])
            val = np.delete(q["result"], [4, 9])
            gap = abs(r - val)
            table.append(dict(params=q["params"], independent=r.tolist(), errors=gap.tolist()))
            worst = max(worst, max(gap))
            n += 1
        print(model, n, worst, flush=True)
    assert n == 48 and worst < 1.0e-4
    report.update(n=n, max_gap=worst, runtime_s=time.monotonic() - start)
    Path("verified_marginal.json").write_text(json.dumps(report, indent=2, allow_nan=False) + "\n")
    print("MARGINAL_VERIFIED", n, worst)
