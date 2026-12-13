"""SPARC archive of Lelli et al., https://doi.org/10.5281/zenodo.16284118.
The legacy scoring functions below follow research-line/crm-cosmology,
revision 3a8a65a4c59fb535586829a94cd9f15c01eaaf82, scripts/paper4/sparc_full_analysis.py.
Only the four scoring functions are used. No network or notifications.
"""

from pathlib import Path
import numpy as np
from scipy.optimize import minimize, minimize_scalar
import io, hashlib, zipfile, math, json, sys

KPC = 3.0856775814e19
C_LIGHT = 2.99792458e8
UPSILON_DISK = 0.5
UPSILON_BUL = 0.7
A0_OBS = 1.20e-10
A0_CFM = C_LIGHT * (67.36e3 / (KPC * 1e3)) / (2 * np.pi)


def mcgaugh_interpolation(g_bar, a0):
    """McGaugh et al. (2016) RAR: g_obs = g_bar / (1 - exp(-sqrt(g_bar/a0)))"""
    x = np.sqrt(np.maximum(g_bar / a0, 1e-30))
    denom = 1.0 - np.exp(-x)
    denom = np.maximum(denom, 1e-30)
    return g_bar / denom


def compute_g_bar(R_kpc, Vgas, Vdisk, Vbul, Upsilon_disk=UPSILON_DISK, Upsilon_bul=UPSILON_BUL):
    """Compute baryonic acceleration from SPARC velocity components."""
    R_m = R_kpc * KPC
    V_gas_sq = np.sign(Vgas) * Vgas**2
    V_disk_sq = np.sign(Vdisk) * Vdisk**2
    V_bul_sq = np.sign(Vbul) * Vbul**2
    V_bar_sq = V_gas_sq + Upsilon_disk * V_disk_sq + Upsilon_bul * V_bul_sq
    g_bar = V_bar_sq * 1e6 / R_m
    return g_bar, V_bar_sq


def chi2_galaxy(params, R_kpc, Vobs, errV, Vgas, Vdisk, Vbul, a0, fit_a0=False):
    """Chi^2 for a single galaxy."""
    Y_scale = 10 ** (params[0])

    if fit_a0:
        a0_use = params[1]
        if a0_use < 1e-12 or a0_use > 1e-8:
            return 1e10
    else:
        a0_use = a0

    R_m = R_kpc * KPC
    g_bar, _ = compute_g_bar(
        R_kpc, Vgas, Vdisk, Vbul, Upsilon_disk=UPSILON_DISK * Y_scale, Upsilon_bul=UPSILON_BUL
    )

    pos = g_bar > 0
    if np.sum(pos) < 3:
        return 1e10

    g_obs_model = mcgaugh_interpolation(g_bar[pos], a0_use)
    V_model = np.sqrt(np.maximum(g_obs_model * R_m[pos], 0)) / 1e3
    V_obs_pos = Vobs[pos]
    errV_pos = np.maximum(errV[pos], 1.0)

    return np.sum(((V_obs_pos - V_model) / errV_pos) ** 2)


def fit_galaxy(R_kpc, Vobs, errV, Vgas, Vdisk, Vbul, a0, fit_a0=False):
    """Fit a single galaxy rotation curve."""
    if fit_a0:
        x0 = [0.0, A0_OBS]
        result = minimize(
            chi2_galaxy,
            x0,
            args=(R_kpc, Vobs, errV, Vgas, Vdisk, Vbul, a0, True),
            method="Nelder-Mead",
            options={"maxiter": 5000, "xatol": 1e-6},
        )
        a0_fit = result.x[1]
    else:
        x0 = [0.0]
        result = minimize(
            chi2_galaxy,
            x0,
            args=(R_kpc, Vobs, errV, Vgas, Vdisk, Vbul, a0, False),
            method="Nelder-Mead",
            options={"maxiter": 2000, "xatol": 1e-6},
        )
        a0_fit = a0

    chi2 = result.fun
    ndf = max(len(Vobs) - len(result.x), 1)

    return {
        "chi2": chi2,
        "ndf": ndf,
        "chi2_red": chi2 / ndf,
        "Upsilon_scale": 10 ** (result.x[0]),
        "a0_fit": a0_fit,
        "success": result.success,
    }


def load_data():
    checks = json.loads(Path("sparc85files.json").read_text())
    for name, item in checks.items():
        assert hashlib.sha256(Path(name).read_bytes()).hexdigest() == item["sha256"]
    data = {}
    with zipfile.ZipFile("Rotmod_LTG.zip") as z:
        for path in sorted(z.namelist()):
            assert path.endswith("_rotmod.dat")
            key = path.split("_rotmod")[0]
            assert key not in data
            t = np.loadtxt(io.BytesIO(z.read(path)), usecols=range(6), ndmin=2)
            assert np.isfinite(t).all() and (t[:, 0] > 0).all()
            data[key] = t
    props = {}
    for line in Path("SPARC_Lelli2016c.mrt").read_text("ascii", errors="replace").splitlines():
        cols = line.split()
        if cols and cols[0] in data:
            assert len(cols) >= 18 and cols[0] not in props and cols[17] in ("1", "2", "3")
            props[cols[0]] = (int(cols[17]), float(cols[5]))
            assert 0 < props[cols[0]][1] <= 90
    assert len(props) == 175
    assert len(data) == 175
    print(
        "DATA",
        len(data),
        sum(map(len, data.values())),
        "MISSING",
        set(data) - set(props),
        flush=True,
    )
    table = {}
    for line in Path("MassModels_Lelli2016c.mrt").read_text("ascii", errors="replace").splitlines():
        fields = line.split()
        if len(fields) != 10:
            continue
        try:
            r = [float(q) for q in fields[2:8]]
        except ValueError:
            continue
        table.setdefault(fields[0], []).append(r)
    issues = {}
    for k, t in data.items():
        v = np.asarray(table.get(k, []))
        if v.shape != t.shape:
            issues[k] = dict(length=[len(t), len(v)])
        elif not np.array_equal(v, t):
            ix = np.flatnonzero((v != t).any(1))
            issues[k] = dict(
                diff=len(ix),
                maxdiff=list(np.max(abs(v - t), axis=0)),
                samples=[[list(t[i, :]), list(v[i, :])] for i in ix[:2]],
            )
    check = dict(
        n_gal=len(data),
        n=sum(map(len, data.values())),
        diff=issues,
        missing=sorted(set(data) - set(props)),
        table_gal=len(table),
        table_n=sum(map(len, table.values())),
        table_extra=sorted(set(table) - set(data)),
    )
    return {k: v for k, v in data.items() if len(v) >= 5}, props, check


def legacy(data):
    def one(name, a, free=False):
        X = data[name].T
        r = fit_galaxy(*X, a0=a, fit_a0=free)
        bar, _ = compute_g_bar(X[0], *X[3:], Upsilon_disk=0.5 * r["Upsilon_scale"])
        return dict(
            r,
            success=bool(r["success"]),
            N=int(len(bar)),
            dropped=np.flatnonzero(bar <= 0).tolist(),
        )

    def profile(loga):
        return sum(one(k, 10.0**loga)["chi2"] for k in data)

    scans = {}
    opt = minimize_scalar(profile, bounds=(-10.5, -9.0), method="bounded", options={"xatol": 0.001})
    assert opt.success
    for tag, a, free in [("A", A0_OBS, True), ("B", A0_CFM, False), ("C", 10.0**opt.x, False)]:
        rows = {k: one(k, a, free) for k in data}

        def aggregate(name):
            return sum(r[name] for r in rows.values())

        a0s = [r["a0_fit"] for r in rows.values()]
        full = aggregate("N")
        n = full - sum(len(r["dropped"]) for r in rows.values())
        scales = [r["Upsilon_scale"] for r in rows.values()]
        scans[tag] = dict(
            a0=a,
            median=float(np.median(a0s)),
            total=aggregate("chi2"),
            ndf=aggregate("ndf"),
            original_n=full,
            used_n=n,
            success=aggregate("success"),
            scales=[min(scales), max(scales)],
            affected=sum(int(len(r["dropped"]) > 0) for r in rows.values()),
            rows=rows,
        )
        print(tag, {k: v for k, v in scans[tag].items() if k != "rows"}, flush=True)
    for i, j in [("A", "B"), ("B", "C"), ("A", "C")]:

        def mask(t):
            return set((k, d) for k, v in scans[t]["rows"].items() for d in v["dropped"])

        diff = sorted(mask(i) ^ mask(j))
        print("MASK", i, j, len(diff), diff[:10], flush=True)
        scans[i + j] = diff
    return scans


if __name__ == "__main__":
    data, props, check = load_data()
    print("TABLE", str(check)[:480], flush=True)
    results = legacy(data)
    obj = dict(
        check=check,
        signals=results,
        n_gal=len(data),
        a0=A0_CFM,
        script_sha=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
    )
    with open("sparc85replay.json", "x") as f:
        json.dump(obj, f, allow_nan=False, indent=2)
    print("SPARC85_OK", len(data))
