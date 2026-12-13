"""Paper I four-shape replay and derived background diagnostics. Run from a fresh analysis directory."""

from pathlib import Path
import numpy as np
from scipy.special import erf, expit
from scipy.optimize import brentq, minimize_scalar
import tempfile, importlib.util, sys, time, json, datetime as dt, shutil
import fit as bao
import joint as sn

if not __debug__:
    raise RuntimeError("Assertions required")
tic = time.monotonic()
source = Path(sys.argv[1]).resolve() / "scripts" / "paper3" / "cfm_enhanced_analysis.py"
files = "formen.py fit.py joint.py SN.dat SN.cov mean.txt cov.txt inputs.json".split()
out = dict(
    utc=dt.datetime.now(dt.timezone.utc).isoformat(),
    source=bao.digest(source),
    inputs={k: bao.digest(k) for k in files},
    direct={},
    cases={},
    extra={},
)
assert out["source"] == "f2ce150eb4846d625da9fbb9d643000d2bf38875e0e87940a81a7548d22ee6ec"


def guard(event, args):
    if event == "socket.connect" or event == "socket.getaddrinfo":
        raise RuntimeError("offline")


sys.addaudithook(guard)


def shape(a, k, t, name, deriv=False):
    if name == "tanh":
        s = np.tanh(k * t)
        v = s + np.tanh(k * (1 - t))
        if deriv:
            return k / v / np.cosh(k * (a - t)) ** 2
        return (np.tanh(k * (a - t)) + s) / v
    if name == "logistic":
        v = expit(2 * k * (a - t)) / expit(2 * k * (1 - t))
        if deriv:
            return 2 * k * v * expit(-2 * k * (a - t))
        return v
    if name == "erf":
        s = erf(k * t / np.sqrt(2))
        v = s + erf(k * (1 - t) / np.sqrt(2))
        if deriv:
            return np.sqrt(2 / np.pi) * k * np.exp(-0.5 * (k * (a - t)) ** 2) / v
        return (s + erf(k * (a - t) / np.sqrt(2))) / v
    if name == "power":
        u = k * np.log(a / t)
        v = expit(u) * (1 + t**k)
        if deriv:
            return k * v * expit(-u) / a
        return v
    raise ValueError(name)


def expansion(z, kind, p, rad=0.0):
    assert rad == 0.0
    m = p[0]
    return np.sqrt(
        m * (1 + z) ** 3 + (1 - m) * (shape(1 / (1 + z), *p[1:], kind) if kind != "LCDM" else 1)
    )


def q(z, kind, p):
    m = p[0]
    a = 1 / (1 + z)
    Ds = a * shape(a, *p[1:], kind, True) if kind != "LCDM" else 0
    return -1 + (3 * m / a**3 - (1 - m) * Ds) / (2 * expansion(z, kind, p) ** 2)


def points(kind, p, M):
    z = np.linspace(0, 2.33, 23301)
    v = q(z, kind, p)

    def roots(level):
        ids = np.flatnonzero((v[:-1] - level) * (v[1:] - level) < 0)
        return [brentq(lambda x: q(x, kind, p) - level, z[i], z[i + 1], xtol=5.0e-15) for i in ids]

    m = p[0]
    j = np.argmin(v)
    extra = []
    if j in (0, len(v) - 1):
        u = z[j]
    else:
        u = minimize_scalar(
            lambda x: q(x, kind, p),
            bounds=(z[j - 1], z[j + 1]),
            method="bounded",
            options={"xatol": 1.0e-13},
        ).x
    if kind == "tanh":
        _, k, t = p
        left = 1 / 3.33
        right = 1.0

        def g(a):
            return 4 / a - 2 * k * np.tanh(k * (a - t))

        def R(a):
            return (1 - m) * a**4 * shape(a, k, t, "tanh", True) / (3 * m)

        center = right if g(right) >= 0 else (left if g(left) <= 0 else brentq(g, left, right))
        for a, b in [(left, center), (center, right)]:
            if (R(a) - 1) * (R(b) - 1) < 0:
                extra.append(1 / brentq(lambda x: R(x) - 1, a, b, xtol=5.0e-15) - 1)
        assert abs(R(center) - 1) > 1.0e-8 and np.allclose(
            sorted(extra), roots(-1), rtol=0, atol=1.0e-10
        )
    return dict(
        q=q(np.array([0.0, 0.5, 1.0, 2.0]), kind, p).tolist(),
        acceleration=roots(0.0),
        turns=roots(-1),
        alternate=sorted(extra),
        zmin=u,
        qmin=q(u, kind, p),
        conditional_h0=299792.458 * 10 ** ((25.0 - 19.253 - M) / 5),
    )


bao.expansion = expansion
keys = ["tanh", "logistic", "erf", "power"]
with tempfile.TemporaryDirectory(dir=Path.cwd()) as temp:
    d = Path(temp) / "mod" / "scripts" / "paper3" / source.name
    d.parent.mkdir(parents=True)
    shutil.copyfile(source, d)
    assert bao.digest(d) == out["source"]
    s = importlib.util.spec_from_file_location("legacy", d)
    a = importlib.util.module_from_spec(s)
    s.loader.exec_module(a)
    a.DATA_FILE = str(Path("SN.dat").resolve())
    z, y, e = a.load_data()
    for k in keys:
        method = getattr(a, "omega_phi_" + k)
        r = a.fit_cfm_flat(z, y, e, phi_func=method, label=k)
        t = r["params"]
        p = [t["Omega_m"], t["k_param"], t["a_trans"]]
        out["direct"][k] = dict(
            params=p, chi2=r["chi2"], M=t["M"], phi=t["Phi0"], diagnostics=points(k, p, t["M"])
        )
        A = np.linspace(0.25, 1.0, 1024)
        assert (
            max(abs((1 - p[0]) * shape(A, p[1], p[2], k) - method(A, t["Phi0"], p[1], p[2])))
            < 1.0e-12
        )
methods = {
    "legacy": ("sn", dict(mode="diag", method="legacy", hel=False, N=2000)),
    "diag": ("sn", dict(mode="diag", N=4001)),
    "full": ("sn", dict(mode="full", N=4001)),
    "joint": ("joint", dict(mode="full", N=4001)),
}
for case, (ds, kw) in methods.items():
    opt = out["cases"][case] = {}
    for k in ["LCDM"] + keys:
        for high in [50] if k == "LCDM" or case == "legacy" else [12, 50]:
            box = [(0.05, 0.6)] if k == "LCDM" else [(0.10, 0.50), (0.5, high), (0.20, 0.75)]
            name = k if k == "LCDM" else k + str(high)
            r = sn.opt(k, box, dataset=ds, seeds=[14, 7198], **kw)
            r["diagnostics"] = points(k, r["params"], r["M"])
            r["family"] = k
            r["hi"] = high
            if high == 50 and k != "LCDM" and case != "legacy":
                r["dchi_wide"] = r["chi2"] - opt[k + "12"]["chi2"]
            opt[name] = r
            print(
                case,
                name,
                round(r["chi2"], 7),
                np.round(r["params"], 6),
                r["diagnostics"]["turns"],
                flush=True,
            )
out["runtime_s"] = time.monotonic() - tic
f = Path("formen.json")
assert not f.exists()
f.write_text(json.dumps(out, indent=2, allow_nan=False, default=lambda u: u.item()) + "\n")
print("FORM_OK", out["runtime_s"], flush=True)
