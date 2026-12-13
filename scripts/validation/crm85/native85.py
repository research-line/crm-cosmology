"""Check the sound speed in the actual hi_class background and in a comparison family."""

from pathlib import Path
import numpy as np
import sys, math, json, time, subprocess
from cmb85 import DATA, parameters, digest, classy
import os


def plan():
    for k in ("h10", "u10", "best"):
        yield k, 0, "quasi_static"
    for k in ("h10", "u10", "best"):
        n = float(parameters(k, "on")["parameters_smg"].split(",")[1])
        q = 4 / n + (5 - n) / 2 + 0.0015 * n
        for method in ["quasi_static", "automatic", "fully_dynamic"]:
            yield k, q, method


def run(key, w, method):
    params = parameters(key, "on")
    params["method_qs_smg"] = method
    family = params["gravity_model"]
    native = family == "cfm_fR"
    if native:
        u, n, _ = map(float, params["parameters_smg"].split(","))
        os.environ["CRM85_K"] = str(w)
        assert w >= 0 and math.isfinite(w)
    else:
        _, _, u, _, _ = map(float, params["parameters_smg"].split(","))
        params["parameters_smg"] = f"{w * u}, {-u / 2}, {u}, 0.0, 1.0"
        n = 1
    t = classy.Class()
    t.set(params)
    t.compute()
    d = t.get_background()
    a = 1 / (1 + d["z"])
    ai = float(a.min())
    e = 1.5 * (d["(.)rho_tot"] + d["(.)p_tot"]) / d["(.)rho_crit"]
    r = d["M2_running_smg"]
    B = d["braiding_smg"]
    K = d["kineticity_smg"]
    Q = d["M*^2_smg"]
    ss = d["c_s^2"]
    D = K + 1.5 * B * B
    assert np.allclose(K, w * r, rtol=1.0e-10, atol=1.0e-27)
    assert np.allclose(B, -r / 2, rtol=1.0e-10, atol=1.0e-18)
    assert np.allclose(
        r, n * u * a**n / (1 + u * a**n) if native else u * a, rtol=1.0e-10, atol=1.0e-18
    )
    H1 = 2 * e * (1 - 1 / Q) + 0.5 * (e + 3 - n) * r + (7 / 8 if native else 3 / 8) * r * r
    if native:
        ideal = u * (a**n - ai**n) / (1 + u * a**n)
    else:
        ideal = -np.expm1(-u * (a - ai))
    H2 = 2 * e * ideal + 0.5 * (e + 3 - n) * r + (7 / 8 if native else 3 / 8) * r * r

    def stats(x):
        return [float(x.min()), float(x.max())]

    ranges = {}
    for v in (2.33, 1.0e3, 1.0e5):
        cut = (d["z"] >= 0) & (d["z"] <= v)
        assert np.all(D[cut] > 0)
        t1 = H1[cut] / D[cut]
        t2 = H2[cut] / D[cut]
        p = ss[cut]
        ranges[str(v)] = dict(
            count=int(cut.sum()),
            e=stats(e[cut]),
            solver=stats(p),
            from_Q=stats(t1),
            ideal=stats(t2),
            Q_defect=float(np.max(abs((1 - 1 / Q[cut]) - ideal[cut]))),
            solver_vs_Q=float(np.max(abs(p / t1 - 1))),
            solver_vs_exact=float(np.max(abs(p / t2 - 1))),
            c_today=float(p[-1]),
            exact_today=float(t2[-1]),
            min_kappa=float((H2[-1] - 3 * r[-1] * r[-1] / 8) / r[-1]),
        )
    cls = t.lensed_cl(2500)
    bits = {}
    for sk, row in DATA.items():
        assert digest(row["filename"]) == row["sha"]
        ell, y, dm, dp = np.loadtxt(row["filename"]).T
        ix = (ell >= 30) & (ell <= 2500) & (dm + dp > 0)
        l = ell[ix].astype(int)
        pred = cls[sk.lower()][l] * l * (l + 1) * (2.7255e6) ** 2 / (2 * np.pi)
        bits[sk] = math.fsum((2 * (pred - y[ix]) / (dm[ix] + dp[ix])) ** 2)
    result = dict(
        ok=True,
        ai=ai,
        params=params,
        ranges=ranges,
        sigma8=t.sigma8(),
        theta=t.theta_s_100(),
        parts=bits,
        total=math.fsum(bits.values()),
    )
    t.struct_cleanup()
    t.empty()
    return result


if __name__ == "__main__":
    if len(sys.argv) > 1:
        key, weight, method = sys.argv[1:]
        try:
            answer = run(key, float(weight), method)
        except Exception as exc:
            answer = dict(ok=False, kind=type(exc).__name__, reason=str(exc)[-1200:])
        print("ROW_" + json.dumps(answer, allow_nan=False), flush=True)
    else:
        target = Path("native85.json")
        prev = json.loads(Path("cs85.json").read_text())["rows"]
        build = json.loads(Path("native85build.json").read_text())
        assert digest(classy.__file__) == build["binary"]
        assert (
            Path(classy.__file__)
            .resolve()
            .is_relative_to(Path("cfm85_native").resolve(strict=True))
        )
        assert not target.exists()
        obj = dict(
            build=digest("native85build.json"),
            version=classy.__version__,
            binary_sha=digest(classy.__file__),
            scripts={f: digest(f) for f in [Path(__file__).name, "cmb85.py"]},
            rows={},
        )
        for key, w, method in plan():
            tag = f"{key}_{int(bool(w))}_{method}"
            t0 = time.time()
            try:
                p = subprocess.run(
                    [sys.executable, "-B", __file__, key, str(w), method],
                    capture_output=True,
                    text=True,
                    timeout=155,
                )
                rows = [s[4:] for s in p.stdout.splitlines() if s.startswith("ROW_")]
                ans = (
                    json.loads(rows[-1])
                    if rows
                    else dict(ok=False, kind="unexpected", reason=(p.stdout + p.stderr)[-550:])
                )
                ans["rc"] = p.returncode
            except subprocess.TimeoutExpired:
                ans = dict(ok=False, kind="timeout", reason="155s")
            ans["seconds"] = time.time() - t0
            ans["q"] = w
            if w == 0:
                assert ans["ok"] and prev[tag]["ok"]
                ans["checks"] = {
                    k: abs(ans[k] - prev[tag][k]) for k in ["total", "sigma8", "theta"]
                }
                for field, tolerance in zip(["total", "sigma8", "theta"], [1.0e-4, 1.0e-6, 1.0e-6]):
                    assert ans["checks"][field] < tolerance
            obj["rows"][tag] = ans
            print(
                tag,
                round(ans["seconds"], 2),
                round(ans["total"], 5) if ans["ok"] else ans["reason"][-130:],
                flush=True,
            )
            target.write_text(json.dumps(obj, indent=2, allow_nan=False) + "\n")
        print("CS85_OK", len(obj["rows"]), flush=True)
