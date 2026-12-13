"""Reconstruction checks for the running-index fit in Paper II.
CMB entries are diagnostic targets, not a physical likelihood for these models.
Requires NumPy, SciPy, the public data and the two archived reference grids.
"""

from pathlib import Path
import numpy as np
from scipy.special import roots_legendre, expit
from scipy.linalg import solve_triangular, cholesky, block_diag
from scipy.interpolate import CubicSpline, PchipInterpolator
from scipy.optimize import least_squares
import sys, time, json, hashlib, datetime, platform
import scipy
import joint as sn
from fit import digest, C, Z, Y, T, IZ, UZ

if not __debug__:
    raise RuntimeError("Assertions required")
C0 = 299792.458
WB = 0.02237
WG = 2.4728e-5
WR = WG * (1.0 + 0.2271 * 3.046)
AS = 1 / 1090.80
AD = 1 / 1060.94
AL = np.sqrt(np.pi)
N = np.array([0.38, 0.51, 0.61, 0.15, 2.334])
MEANS = np.array([1518.0, 81.5, 1977.0, 90.4, 2283.0, 97.3])
STD = np.array([22.0, 1.9, 27.0, 1.9, 32.0, 2.1])
COR = (
    np.array(
        [
            [10000, 0, 0, 0, 0, 0],
            [2280, 10000, 0, 0, 0, 0],
            [4970, 1536, 10000, 0, 0, 0],
            [1117, 4873, 2326, 10000, 0, 0],
            [1991, 984, 5120, 1571, 10000, 0],
            [520, 2307, 1211, 5449, 2408, 10000],
        ]
    )
    / 1.0e4
)
BOSS = (COR + COR.T - np.eye(6)) * np.outer(STD, STD)
LYA = np.array([[0.195**2, -0.45 * 0.195 * 1.15], [-0.45 * 0.195 * 1.15, 1.15**2]])
CBOSS = cholesky(BOSS, lower=True)
CLYA = cholesky(LYA, lower=True)
CCMB = cholesky(
    [[0.0895**2, 0.46 * 0.0895 * 0.0046], [0.46 * 0.0895 * 0.0046, 0.0046**2]], lower=True
)


def white(L, t):
    return solve_triangular(L, t, lower=True, check_finite=False)


one = sn.white(np.ones_like(sn.z))
hh = one @ one
lows = np.array([2.0, 1.0e-3, 0.0, 50.0, 1.0e-5, 0.5, 0.05, 1.0])
highs = np.array([3.5, 1.0, 1.2, 90.0, 1.0e-2, 100.0, 1.5, 12.0])
logix = [1, 4, 5]


def enc(p):
    u = np.array(p, float)
    if len(u) > 2:
        u[logix] = np.log(u[logix])
    return u


def dec(u):
    p = np.array(u, float)
    if len(p) > 2:
        p[logix] = np.exp(p[logix])
    return p


def rules(lo, hi, nk, degree):
    ab = np.exp(np.linspace(np.log(lo), np.log(hi), nk + 1))
    u, v = roots_legendre(degree)
    a = np.diff(ab)[:, None] / 2
    return (a * (1 + u) + ab[:-1, None]).ravel(), (a * v).ravel()


# Sound horizon from 1e-9 and distance to last scattering in scale factor.
a1, w1 = rules(1.0e-9, AS, 6, 24)
a2, w2 = rules(AS, AD, 1, 16)
a3, w3 = rules(AS, 1.0, 22, 36)
lores = np.linspace(0, max(sn.z) * 1.02, 4000)
reg = np.linspace(0.0, 2.34, 1601)
both = np.r_[a1, a2, a3]


def bg(par, sup):
    if len(par) == 2:
        m, H = par
        b = WB / (H / 100) ** 2
        r = WR / (H / 100) ** 2
        return lambda a: r + m * a + (1.0 - r - m) * a**4, lambda a: 1.0, b, m, H, 1 - r - m
    be, at, al, H, am, k, t, n = par
    b = WB / (H / 100) ** 2
    r = WR / (H / 100) ** 2

    def mu(a):
        return AL + (1.0 - AL) / (1.0 + (a / am) ** 4)

    def beta(a):
        return 2.02 + (be - 2.02) / (1 + (a / at) ** n)

    def sub(a):
        return b * a / (b * a + r) if sup else 1.0

    def F(a):
        return -np.expm1(-2 * k * a) * expit(2 * k * (a - t))

    phi = (1.0 - mu(1.0) * b - r - al * sub(1.0)) / F(1.0)

    def D(a):
        return r + mu(a) * b * a + al * sub(a) * a ** (4.0 - beta(a)) + phi * F(a) * a**4

    m = mu(AS) * b + al * sub(AS) * AS ** (3.0 - beta(AS))
    return D, mu, b, m, H, phi


def evalp(par, sup=False, mode="ee", dataset="old", diagnostic=False):
    # First letter: e effective, p physical. 2nd: e external, p model-defined.
    old = dataset == "old"
    des = dataset.startswith("desi")
    tab = dataset.startswith("tab")
    cor = dataset.endswith("_corr")
    LCD = len(par) == 2
    D, mu, b, m, H, phi = bg(par, sup)
    scale = C0 / H
    a = 1.0 / (1.0 + (lores if old else reg))
    inv = np.sqrt(D(both))
    ia = a * a / np.sqrt(D(a))
    sound = np.r_[a1, a2]
    load = mu(sound) if mode[0] == "e" else 1.0
    sh = (1 + (0.75 * WB / WG) * load * sound) ** (-0.5) / inv[: len(sound)] / np.sqrt(3.0)
    rs = scale * (w1 @ sh[: len(w1)])
    rd = rs + scale * (w2 @ sh[len(w1) :])
    dm0 = w3 @ (1.0 / inv[-len(w3) :])
    mR = 0.143 / (H / 100.0) ** 2 if mode[1] == "e" and not LCD else m
    la = np.pi * scale * dm0 / rs
    R = np.sqrt(mR) * dm0
    cm = np.array([la - 301.471, R - 1.7502])
    cm = white(CCMB, cm) if cor else cm / [0.14, 0.0046]
    if old:
        I = np.r_[0, np.cumsum(0.5 * np.diff(lores) * (ia[1:] + ia[:-1]))]
        d = sn.mags - 5 * np.log10((1 + sn.z) * np.interp(sn.z, lores, I))
        mag = np.average(d, weights=1 / sn.sig**2)
        r = (d - mag) / sn.sig
        ar = 1.0 / (1.0 + reg)
        ia = ar * ar / np.sqrt(D(ar))
    curve = CubicSpline(reg, ia).antiderivative()
    if not old:
        d = sn.mags - 5 * np.log10((1 + sn.zhel) * curve(sn.z))
        y = sn.white(d)
        mag = (one @ y) / hh
        r = y - mag * one
    z = UZ if des else N
    dm = scale * curve(z)
    az = 1.0 / (1.0 + z)
    he = H * np.sqrt(D(az)) / az**2
    dv = dm * (z * C0 / (dm * he)) ** (1 / 3)
    alpha = None
    if des:
        pred = np.where(T == "DM_over_rs", dm[IZ], C0 / he[IZ])
        pred[0] = dv[0]
        ba = white(sn.Lb, pred / rd - Y)
    else:
        pred = np.stack([dm[:3] * 147.78 / rd, he[:3] * rd / 147.78], 1).ravel()
        alpha = dv[3] * 148.69 / (638.95 * rd)
        mgs = (alpha * 638.95 - 664.0) / 25.0
        if tab:
            if not (mgx[0] <= alpha <= mgx[-1]):
                return np.full(len(sn.z) + 11, 1.0e5)
            mgs = np.sign(alpha - mgopt) * np.sqrt(max(mgfun(alpha), 0.0))
        ba = np.r_[
            white(CBOSS, pred - MEANS),
            mgs,
            white(CLYA, np.array([C0 / he[4] / rd - 8.99, dm[4] / rd - 37.5])),
        ]
    if not diagnostic:
        return np.concatenate((r, cm, ba))
    cc = np.array([r @ r, cm @ cm, ba @ ba])
    return dict(
        p=par,
        chi=cc.sum(),
        chi_parts=cc,
        H=H,
        R=R,
        lA=la,
        r_star=rs,
        r_d=rd,
        mR=mR,
        mu_star=mu(AS),
        M=mag,
        phi=phi,
        alpha_mgs=alpha,
        closure=D(1.0),
        min_a4E2=inv.min() ** 2,
    )


def use_mgs():
    global mgx, mgopt, mgfun
    mgx, mgc = np.loadtxt("mgs85.txt", unpack=True)
    assert (
        abs(mgx[0] - 0.8015) < 1.0e-8
        and abs(mgc[0] - 7.80363740636) < 1.0e-7
        and np.allclose(np.diff(mgx), 0.001)
    )
    # Subtract a common additive constant in the digitized Delta chi-square.
    mgopt = mgx[np.argmin(mgc)]
    mgfun = PchipInterpolator(mgx, mgc - np.min(mgc), extrapolate=False)


orig = [json.loads(Path(f).read_text()) for f in ("joint_bao_full.json", "joint_bao_suppr.json")]


def preset(sup, mode):
    return np.array(list(orig[int(sup)]["paper" if mode == "ee" else "phys"]["params"].values()))


def fit(dataset, sup, mode, seedset=None, quick=False):
    lc = mode == "lc"
    if lc:
        bounds = [(0.1, 50.0), (0.6, 90.0)]
        pp = [[0.31, 67.0], [0.27, 72.0], [0.4, 64.0]]
    else:
        bounds = (enc(lows), enc(highs))
        pp = [preset(sup, t) for t in ("ee", "pp")]
        pp += list(seedset or [])
        pp += [
            [2.81, 0.1, 0.59, 68.0, 0.00024, 13.0, 0.6, 4.0],
            [2.91, 0.145, 0.69, 63.0, 0.0009, 8.0, 0.78, 1.04],
            [2.96, 0.07, 0.63, 66.0, 0.00006, 36.0, 0.58, 2.8],
            [2.86, 0.017, 0.66, 68.0, 0.0006, 9.0, 0.47, 6.0],
        ]
        if sup:
            pp.append([3.34, 0.036, 0.69, 67.0, 0.0003, 15.0, 0.69, 1.21])
    if quick:
        pp = pp[: 3 if seedset else 2]

    def obj(y):
        return evalp(dec(y), sup, mode if not lc else "pp", dataset)

    rows = []
    for i, p in enumerate(pp):
        try:
            a = least_squares(
                obj,
                enc(p).clip(*bounds),
                bounds=bounds,
                ftol=3.0e-10,
                xtol=1.0e-10,
                gtol=1.0e-9,
                x_scale="jac",
                max_nfev=1000,
            )
        except (ValueError, FloatingPointError):
            if dataset.startswith("tab"):
                continue
            raise
        if a.cost > 1.0e7:
            continue
        row = evalp(dec(a.x), sup, mode if not lc else "pp", dataset, True)
        assert abs(row["chi"] - 2 * a.cost) < 1.0e-7
        row.update(
            seed=i, evals=a.nfev, optimality=a.optimality, success=a.success, mask=a.active_mask
        )
        rows.append(row)
    assert rows
    rows.sort(key=lambda t: t["chi"])
    return rows


def write(j, f):
    with open(f, "x") as h:
        json.dump(j, h, indent=2, default=lambda u: u.tolist(), allow_nan=False)


def main(dataset):
    if dataset not in ("old", "full", "desi", "full_corr", "desi_corr", "tab_corr"):
        raise ValueError(dataset)
    t0 = time.monotonic()
    files = [
        "r85fit_v2.py",
        "joint_bao_full.json",
        "joint_bao_suppr.json",
        "SN.dat",
        "SN.cov",
        "joint.py",
        "fit.py",
        "fetch_sn.py",
        "mean.txt",
        "cov.txt",
        "inputs.json",
    ]
    if dataset.startswith("tab"):
        use_mgs()
        files += ["mgs85.txt"]
        assert (
            digest("mgs85.txt")
            == "4857e0bd9c06218cd4b9a048301a7879df58cddd4480167f1c4cc68a90fea58a"
        )
    out = dict(
        dataset=dataset,
        start=datetime.datetime.now(datetime.timezone.utc).isoformat(),
        versions=[platform.python_version(), np.__version__, scipy.__version__],
        inputs={f: digest(f) for f in files},
        reference={},
        best={},
        trials={},
    )
    if dataset == "old":
        for s in (False, True):
            for m, k in [("ee", "paper"), ("pp", "phys")]:
                par = preset(s, m)
                info = {u: evalp(par, s, u, "old", True) for u in ["ee", "ep", "pe", "pp"]}
                out["reference"][k + str(int(s))] = info
                prev = orig[int(s)][k]
                d1 = abs(info[m]["chi"] - prev["chi2"])
                d2 = abs(info[m]["r_d"] - prev["rd"])
                print("REPLAY", s, m, d1, d2, flush=True)
                assert d1 < 0.01 and d2 < 0.02, (prev, info[m])
    for s, m in [(False, "lc")] + [(bool(s), m) for s in (0, 1) for m in ["ee", "pp", "ep", "pe"]]:
        link = m + str(int(s))
        pp = []
        if m not in ("lc", "ee", "pp"):
            pp = [out["best"]["ee" + str(int(s))]["p"], out["best"]["pp" + str(int(s))]["p"]]
        if dataset.startswith("tab"):
            initial = json.loads(Path("r85fit_full_corr.json").read_text())
            pp = [initial["best"][link]["p"]] + pp
        u = fit(dataset, s, m, seedset=pp)
        b = u[0]
        out["best"][link] = b
        out["trials"][link] = u
        print(
            dataset,
            link,
            np.round([b["chi"], b["H"], b["r_d"], b["p"][-1]], 5),
            sum(int(k["success"]) for k in u),
            len(u),
            round(time.monotonic() - t0, 1),
            flush=True,
        )
        if dataset == "old" and m == "lc":
            assert abs(b["chi"] - orig[0]["lcdm_chi2"]) < 0.01
    out["runtime_s"] = time.monotonic() - t0
    write(out, "r85fit_" + dataset + ".json")
    print("FIT85_OK", dataset, flush=True)


if __name__ == "__main__":
    main(sys.argv[1])
