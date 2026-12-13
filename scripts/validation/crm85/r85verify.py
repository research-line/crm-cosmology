"""Independent scalar cross-check of the Paper II reconstruction.
Uses direct adaptive quadrature and the raw covariance for every light curve,
except for the deliberately matched old 4000-node trapezoid on the SN part.
No import from either fitting code. MGS interpolation is PCHIP as in the fit.
"""

from pathlib import Path
from math import sqrt, tanh, pi, log10
import hashlib, json, time, sys, datetime
import numpy as np
from scipy.integrate import quad, cumulative_trapezoid
from scipy.interpolate import PchipInterpolator
from scipy.linalg import solve

if not __debug__:
    raise RuntimeError("Assertions required")


def sha(f):
    return hashlib.sha256(Path(f).read_bytes()).hexdigest()


t0 = time.monotonic()
with open("SN.dat") as h:
    head = next(h).split()
    data = np.array(
        [
            [float(r[head.index(u)]) for u in ["zHD", "zHEL", "m_b_corr", "m_b_corr_err_DIAG"]]
            for r in map(str.split, h)
            if r
        ]
    )
keep = np.where(data[:, 0] > 0.01)[0]
assert len(data) == 1701 and len(keep) == 1590
z, hel, mags, sigma = data[keep].T
with open("SN.cov") as h:
    assert int(next(h)) == len(data)
    mat = np.fromiter((float(s) for s in h if s.strip()), float).reshape(1701, 1701)[
        np.ix_(keep, keep)
    ]
sym = 0.5 * (mat + mat.T)
desi = [
    line.split()
    for line in Path("mean.txt").read_text().splitlines()
    if line.strip() and not line.startswith("#")
]
dcov = np.loadtxt("cov.txt")
assert len(desi) == 13 and dcov.shape == (13, 13)
# Table 8 in upper triangle order after marginalizing growth.
u = np.eye(6)
u[np.triu_indices(6, 1)] = [
    0.228,
    0.497,
    0.1117,
    0.1991,
    0.052,
    0.1536,
    0.4873,
    0.0984,
    0.2307,
    0.2326,
    0.512,
    0.1211,
    0.1571,
    0.5449,
    0.2408,
]
corr = u + u.T - np.eye(6)
mg, vals = np.loadtxt("mgs85.txt", unpack=True)
mgfun = PchipInterpolator(mg, vals, extrapolate=False)
a0 = 1 / 1090.8
ad = 1 / 1060.94


def qq(a, b, rho):
    return (a * a + b * b - 2 * rho * a * b) / (1 - rho * rho)


def score(row, mode, ds):
    p = row["p"]
    lcd = len(p) == 2
    if lcd:
        m, H = p
    else:
        be, at, al, H, am, k, t, n = p
    b = 0.02237 * 10000 / H**2
    r = 0.24728 * (1 + 0.2271 * 3.046) / H**2

    def mu(a):
        return 1 if lcd else 1 + (sqrt(pi) - 1) / (1 + (am / a) ** 4)

    def f(a):
        return (tanh(k * (a - t)) + tanh(k * t)) / (1 + tanh(k * t))

    def slope(a):
        return be + (2.02 - be) / (1 + (at / a) ** n)

    def matter(a):
        if lcd:
            return m
        sup = 1 / (1 + r / (a * b)) if mode[-1] == "1" else 1
        return mu(a) * b + al * sup * a ** (3 - slope(a))

    phi = 1 - r - m if lcd else (1 - r - matter(1)) / f(1)

    def e(a):
        return sqrt(r / a**4 + matter(a) / a**3 + phi * (1 if lcd else f(a)))

    def d(a):
        return 1 / (a * a * e(a))

    def snd(a):
        v = b / (0.24728 / H**2) * 0.75 * a * (mu(a) if mode[0] == "e" else 1)
        return d(a) / sqrt(3 + 3 * v)

    def Q(fun, lo, hi):
        points = [] if lcd else [v for v in [am, t, at] if lo < v < hi]
        return quad(fun, lo, hi, epsabs=1.0e-13, epsrel=8.0e-13, points=points, limit=250)[0]

    c = 299792.458 / H
    rs = c * Q(snd, 1e-9, a0)
    rd = c * Q(snd, 1e-9, ad)
    y = Q(d, a0, 1.0)
    la = pi * y * c / rs
    R = y * sqrt(matter(a0) if lcd or mode[1] == "p" else 1430 / H**2)
    cr = ds.endswith("_corr")
    cm = qq((R - 1.7502) / 0.0046, (la - 301.471) / (0.0895 if cr else 0.14), 0.46 if cr else 0)

    def dm(x):
        return Q(d, 1 / (1 + x), 1.0)

    def eh(x):
        return e(1 / (1 + x))

    if ds == "old":
        grid = np.linspace(0, z.max() * 1.02, 4000)
        vec = cumulative_trapezoid([1 / eh(x) for x in grid], grid, initial=0)
        v = mags - 5 * np.log10((1 + z) * np.interp(z, grid, vec))
        off = np.average(v, weights=sigma ** (-2))
        sn = np.sum(((v - off) / sigma) ** 2)
    else:
        lookup = {zi: dm(zi) for zi in set(z)}
        v = mags - np.array([5 * log10((1 + x) * lookup[w]) for w, x in zip(z, hel)])
        a, h = solve(sym, np.stack([v, np.ones_like(v)], axis=1), assume_a="pos").T
        off = sum(a) / sum(h)
        sn = (v - off) @ (a - off * h)

    def dv(x):
        return c * (x * dm(x) ** 2 / eh(x)) ** (1 / 3) / rd

    if ds.startswith("desi"):
        vv = []
        for zz, yobs, typ in desi:
            x = float(zz)
            pred = {"DV": dv(x), "DH": c / eh(x) / rd, "DM": dm(x) * c / rd}
            vv.append(pred[typ[:2]] - float(yobs))
        ba = np.dot(vv, solve(dcov, vv))
    else:
        o = []
        for x in (0.38, 0.51, 0.61):
            o.extend([c * dm(x) / (rd / 147.78), H * eh(x) * (rd / 147.78)])
        v = (np.array(o) - [1518, 81.5, 1977, 90.4, 2283, 97.3]) / [22, 1.9, 27, 1.9, 32, 2.1]
        ba = v @ solve(corr, v)
        ba += qq((c / (eh(2.334) * rd) - 8.99) / 0.195, (dm(2.334) * c / rd - 37.5) / 1.15, -0.45)
        pr = dv(0.15) * 148.69
        ba += (
            float(mgfun(pr / 638.95) - min(vals))
            if ds.startswith("tab")
            else ((pr - 664) / 25) ** 2
        )
    x = dict(chi=sn + ba + cm, r_star=rs, r_d=rd, phi=phi, R=R, lA=la, M=off)
    diff = {k: abs(x[k] - row[k]) for k in x}
    diff["part_max"] = max(abs(row["chi_parts"] - np.array([sn, cm, ba])))
    return dict(
        result=x,
        components=[sn, cm, ba],
        error=diff,
        closure=abs(e(1) - 1),
        success=row.get("success", True),
    )


out = dict(
    start=datetime.datetime.now(datetime.timezone.utc).isoformat(),
    files={
        p: sha(p) for p in ["r85verify.py", "SN.dat", "SN.cov", "mean.txt", "cov.txt", "mgs85.txt"]
    },
    runs={},
)
addon = len(sys.argv) > 1
files = (
    ["more_desi.json", "more_desi_corr.json"]
    if addon
    else [
        "r85fit_" + s + ".json"
        for s in ("old", "full", "desi", "full_corr", "desi_corr", "tab_corr")
    ]
)
for f in files:
    info = json.loads(Path(f).read_text())
    assert all(sha(k) == v for k, v in info["inputs"].items())
    out["files"][f] = sha(f)
    for name, row in info["best"].items():
        key = info["dataset"] + "_" + name
        x = out["runs"][key] = score(row, name, info["dataset"])
        print(key, x["error"]["chi"], x["error"]["r_d"], flush=True)
d = list(out["runs"].values())
out["max"] = {k: max(w["error"][k] for w in d) for k in d[0]["error"]}
out["time"] = time.monotonic() - t0
out["unconverged"] = [k for k, u in out["runs"].items() if not u["success"]]
out["pass"] = all(
    a["error"]["chi"] < 0.01 and a["error"]["r_d"] < 0.02 and a["closure"] < 1e-10 for a in d
)
with open("r85verify" + ("_more" if addon else "") + ".json", "x") as h:
    json.dump(out, h, indent=2, allow_nan=False)
print("VERIFY85", out["pass"], out["max"], out["unconverged"])
