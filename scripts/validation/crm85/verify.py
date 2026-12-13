"""Independent recomputation. Scalar formulas, adaptive quadrature and linear solves.
No import of fit.py. Evaluates parameters as delivered rather than optimizing them.
"""

import math as m, json, hashlib
from pathlib import Path
import numpy as np
from scipy.integrate import quad
from scipy.linalg import solve


def scalar(z, model, th, r):
    om = th[0]
    a = 1 / (1 + z)
    bg = om / a**3 + r / a**4
    s = 1 - r - om
    if model == "LCDM":
        return m.sqrt(bg + s)
    if model == "CPL":
        w, wa = th[1:]
        return m.sqrt(bg + s * a ** (-3 * (1 + w + wa)) * m.exp(3 * wa * (a - 1)))
    if model in ["CRM_I", "a_times_H"]:
        k, t = th[1:]
        # tanh(k*(a-t))+tanh(k*t) normalized at a=1, written without cancellation
        s *= (
            m.expm1(-2 * k * a)
            / m.expm1(-2 * k)
            * (1 + m.exp(-2 * k * (1 - t)))
            / (1 + m.exp(-2 * k * (a - t)))
        )
    elif model in ["QCD_EXP", "z_direct"]:
        q, d = th[1:]
        s *= (1 + m.exp(-q / d)) / (1 + m.exp((z - q) / d))
    elif model != "linear_H":
        raise ValueError(model)
    if model in ["CRM_I", "z_direct"]:
        return m.sqrt(bg + s)
    return (s + m.hypot(s, 2 * m.sqrt(bg))) * 0.5


data = [
    line.split()
    for line in Path("mean.txt").read_text().splitlines()
    if line.strip() and not line.startswith("#")
]
z = np.array([float(line[0]) for line in data])
obs = np.array([float(line[1]) for line in data])
cov = np.array(
    [
        [float(x) for x in line.split()]
        for line in Path("cov.txt").read_text().splitlines()
        if line.strip() and not line.startswith("#")
    ]
)


def check(name, row, omit=-2):
    def f(t):
        return 1 / scalar(t, name, row["params"], row["rad"])

    pred = []
    for zi, (_, _, typ) in zip(z, data):
        rad = f(zi)
        points = []
        if name in ["CRM_I", "a_times_H"]:
            at = row["params"][2]
            if 1 / (zi + 1) < at < 1:
                points = [1 / at - 1]
        if name in ["QCD_EXP", "z_direct"] and 0 < row["params"][1] < zi:
            points = [row["params"][1]]
        dm, err = quad(f, 0.0, zi, points=points, epsabs=2e-13, epsrel=2e-13, limit=250)
        assert err < 1e-10
        pred.append({"DM": dm, "DH": rad, "DV": (zi * rad * dm * dm) ** (1 / 3)}[typ[:2]])
    mask = z != omit
    c = cov[mask][:, mask]
    v = np.array(pred)[mask]
    a = solve(c, v, assume_a="pos")
    scale = (a @ obs[mask]) / (a @ v)
    err = obs[mask] - scale * v
    chi = err @ solve(c, err, assume_a="pos")
    res = {
        "d_chi2": abs(chi - row["chi2"]),
        "d_hrd": abs(2997.92458 / scale - row["hrd_Mpc"]),
        "d_pred": max(abs(np.array(pred) * scale - row["prediction"])),
        "d_holdout": 0.0,
    }
    if not mask.all():
        d = obs[~mask] - scale * np.array(pred)[~mask]
        res["d_holdout"] = abs(d @ solve(cov[~mask][:, ~mask], d) - row["omitted_chi2_fixed"])
    return res


def recompute(result):
    tests = {}
    for part in ("main", "radiation", "points", "wide"):
        for name, row in result.get(part, {}).items():
            tests[part + "/" + name] = check(name, row)
    for skip, rows in result.get("omit", {}).items():
        for name, row in rows.items():
            tests[skip + "/" + name] = check(name, row, float(skip))
    return tests


if __name__ == "__main__":
    report = json.loads(Path("fit.json").read_text())
    for k, h in report["sha256"].items():
        assert hashlib.sha256(Path(k).read_bytes()).hexdigest() == h
    tests = recompute(report)
    assert len(tests) == 49
    worst = {key: max(x[key] for x in tests.values()) for key in next(iter(tests.values()))}
    print(worst, flush=True)
    for n, r in tests.items():
        assert max(r.values()) < 2e-7, (n, r)
    out = dict(
        checked=len(tests),
        max_absolute_difference=worst,
        sha256=hashlib.sha256(Path("fit.json").read_bytes()).hexdigest(),
        tests=tests,
    )
    Path("verified.json").write_text(json.dumps(out, indent=2, allow_nan=False) + "\n")
    print("VERIFY_OK")
