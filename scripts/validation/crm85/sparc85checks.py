"""Independent fixed-mask verification using only the two plain MRT files.
No imports from the ZIP replay or its optimizer. Compare residuals and profile minima.
"""

from pathlib import Path
import math, hashlib, json
import numpy as np
from scipy.optimize import brentq
import scipy

T = json.loads(Path("sparc85fit.json").read_text())
raw = {}
for line in Path("MassModels_Lelli2016c.mrt").read_text("ascii", errors="replace").splitlines():
    f = line.split()
    if len(f) != 10 or f[0].endswith(":"):
        continue
    try:
        rows = [int(round(float(t) * 100)) for t in f[2:8]]
    except ValueError:
        continue
    raw.setdefault(f[0], []).append(rows)
assert len(raw) == 175 and sum(map(len, raw.values())) == 3391
props = {}
for line in Path("SPARC_Lelli2016c.mrt").read_text("ascii", errors="replace").splitlines()[-175:]:
    g = line.split()
    assert g[0] in raw
    props[g[0]] = float(g[5]), int(g[17])
assert len(props) == 175


def make(clean, bound):
    sample = {}
    for name in sorted(raw):
        rows = raw[name]
        inc, flag = props[name]
        if len(rows) < 5 or (clean and (inc < 30 or flag == 3)):
            continue
        matched = []
        for i, (r, v, e, vg, vd, vb) in enumerate(rows):
            if clean and (v <= 0 or 10 * e > v):
                continue
            u0 = 10 * vg * abs(vg) + 7 * vb * abs(vb)
            u1 = vd * abs(vd)
            if min(4 * u0 + d * u1 for d in bound) <= 0:
                continue
            matched.append(
                [
                    i,
                    u0 / 1e5,
                    u1 / 1e4,
                    v * 0.01,
                    1 / max(1.0, 0.01 * e) ** 2,
                    r * 3.0856775814e17 * 1e-16,
                ]
            )
        if len(matched) >= 3:
            sample[name] = matched
    return sample


def compare(name, block):
    clean = name.startswith("clean")
    tag = name.split("_")[1]
    sel = (20, 20) if tag == "fixed" else (10, 40) if tag == "medium" else (5, 80)
    data = make(clean, sel)
    ix = {k: [l[0] for l in v] for k, v in data.items()}
    assert (
        ix == block["indices"]
        and len(data) == block["g"]
        and sum(map(len, data.values())) == block["n"]
    )
    group = np.repeat(np.arange(len(data)), list(map(len, data.values())))
    _, a, b, v, weight, scale = np.array([row for rows in data.values() for row in rows]).T
    lo, hi = (0.5, 0.5) if "fixed" in tag else ((0.25, 1.0) if "med" in tag else (0.125, 2.0))
    assert [lo, hi] == block["disk"]

    def evaluate(u, acc):
        q = a + b * u[group]
        t = np.sqrt(q / (scale * acc))
        model = np.sqrt(q / (1.0 - np.exp(-t)))
        diff = model - v
        score = np.bincount(group, weights=diff * diff * weight)
        b0 = t / np.expm1(t)
        common = weight * diff * model
        grad_u = np.bincount(group, weights=common * b / q * (1.0 - 0.5 * b0))
        grad_a = np.bincount(group, weights=common * 0.5 * b0 / acc)
        return score, grad_u, grad_a

    left = np.full(len(data), lo)
    right = np.full(len(data), hi)

    def profile(acc, omit=None):
        low, high = left, right
        if lo < hi:
            # independent bounded score-equation search using the signs of derivatives
            for _ in range(47):
                mid = 0.5 * (low + high)
                g = evaluate(mid, acc)[1]
                low, high = np.where(g <= 0, mid, low), np.where(g > 0, mid, high)
            u = 0.5 * (low + high)
        else:
            u = left
        val, _, der = evaluate(u, acc)
        if omit is not None:
            val, der = np.delete(val, omit), np.delete(der, omit)
        return math.fsum(val), math.fsum(der), val

    def solve(omit=None):
        bounds = (10 ** (-0.5), 10.0)
        x = brentq(lambda acc: profile(acc, omit)[1], *bounds, xtol=1.0e-11, rtol=1.0e-12)
        return x, profile(x, omit)[0]

    saved = block["runs"]
    rawdelta = profdelta = 0.0
    for key in ["fixed", "obs", "opt"]:
        entry = saved[key]
        val = evaluate(np.array(entry["disk"]), entry["a"])[0]
        rawdelta = max(
            rawdelta,
            float(np.max(abs(val - np.array(entry["chi2"])))),
            abs(math.fsum(val) - entry["total"]),
        )
        alt = profile(entry["a"])
        profdelta = max(
            profdelta,
            float(np.max(abs(alt[2] - np.array(entry["chi2"])))),
            abs(alt[0] - entry["total"]),
        )
    x, v0 = solve()
    j = list(data).index(block["largest"])
    x1, v1 = solve(j)
    chk = block["without_largest"]
    da = max(abs(x - saved["opt"]["a"]), abs(x1 - chk["a"]))
    gap = profile(saved["fixed"]["a"], j)[0] - v1
    ds = max(abs(chk["gap"] - gap), abs(v0 - saved["opt"]["total"]))
    return dict(
        raw=rawdelta,
        profile=profdelta,
        scale=da,
        opt_score=ds,
        loo_scale=x1,
        loo_gap=gap,
        estimate=x,
    )


obj = {}
for k, v in T["cases"].items():
    obj[k] = compare(k, v)
    print(
        k,
        {name: "%.3g" % obj[k][name] for name in ("raw", "profile", "scale", "opt_score")},
        flush=True,
    )
d = dict(
    cases=obj,
    numpy=np.__version__,
    scipy=scipy.__version__,
    script=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
)
with open("sparc85checks.json", "x") as f:
    json.dump(d, f, indent=2, allow_nan=False)
assert max(v[k] for v in obj.values() for k in ("raw", "profile", "scale", "opt_score")) < 1.0e-5
print("CHECK_SPARC_OK")
