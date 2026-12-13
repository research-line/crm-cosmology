"""Recheck selected diagonal high-ell scores. Requires the legacy patched hi_class.
One model per subprocess. A failed solver is data, never a zero score.
"""

import csv, hashlib, json, os, sys, subprocess, time
from pathlib import Path
import numpy as np
import classy

DATA = json.loads(Path("planck85.json").read_text())


def digest(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def points():
    return dict(
        lcdm=("lcdm", 0, 0),
        o2=("propto_omega", 0.0002, 0),
        o5=("propto_omega", 0.0005, 0),
        o10=("propto_omega", 0.001, 0),
        s5=("propto_scale", 0.0005, 0),
        s10=("propto_scale", 0.001, 0),
        h3=("cfm_fR", 0.0003, 0.5),
        h5=("cfm_fR", 0.0005, 0.5),
        h10=("cfm_fR", 0.001, 0.5),
        u5=("cfm_fR", 0.0005, 1),
        u10=("cfm_fR", 0.001, 1),
        a15=("cfm_fR", 0.001, 1.5),
        a20=("cfm_fR", 0.001, 2.0),
        bad=("cfm_fR", -0.001, 1),
        best=("cfm_fR", 0.002338, 0.273327),
    )


def parameters(key, mode):
    f, b, n = points()[key]
    par = dict(
        output="tCl,pCl,lCl,mPk",
        l_max_scalars=2500,
        lensing="yes",
        h=0.6732,
        T_cmb=2.7255,
        omega_b=0.02237,
        omega_cdm=0.12,
        N_ur=2.0328,
        N_ncdm=1,
        m_ncdm=0.06,
        tau_reio=0.0544,
        A_s=2.1e-9,
        n_s=0.9649,
    )
    if f == "lcdm":
        return par
    par.update(
        Omega_Lambda=0,
        Omega_fld=0,
        Omega_smg=-1,
        expansion_model="lcdm",
        expansion_smg="0.5",
        method_qs_smg="quasi_static",
        gravity_model=f,
        parameters_smg=f"{b}, {n}, 1.0" if f == "cfm_fR" else f"0.0, {-b / 2}, {b}, 0.0, 1.0",
    )
    if mode in ["ic", "old"]:
        par.update(pert_qs_ic_tolerance_test_smg=-1)
    if mode == "old":
        par.update(skip_stability_tests_smg="yes")
    if key == "best":
        par.update(omega_cdm=0.120022, A_s=float(np.exp(3.044268)) * 1e-10, n_s=0.965962)
    return par


def solve(key, mode):
    p = parameters(key, mode)
    trial = classy.Class()
    trial.set(p)
    trial.compute()
    ell = np.arange(2, 2501)
    cls = trial.lensed_cl(2500)
    bg = trial.get_background()
    out = dict(
        ok=True, theta=trial.theta_s_100(), s8=trial.sigma8(), rd=trial.rs_drag(), parts={}, N={}
    )
    out["background"] = {}
    for name in bg:
        if any(
            s in name.lower()
            for s in ("braid", "kineticity", "smg", "cs2", "run_m", "m^2", "m2_", "c_s^2")
        ):
            z = bg["z"]
            a = np.asarray(bg[name], float)
            cut = (z <= 1e5) & (z >= 0)
            if np.isfinite(a[cut]).all() and cut.any():
                out["background"][name] = [float(a[cut].min()), float(a[cut].max()), float(a[-1])]
    theory = [ell]
    for s, record in DATA.items():
        fname = record["filename"]
        assert digest(fname) == record["sha"]
        table = np.loadtxt(fname)
        error = (table[:, 2] + table[:, 3]) / 2
        ok = (table[:, 0] >= 30) & (table[:, 0] <= 2500) & (error > 0)
        values = cls[s.lower()][2:2501] * ell * (ell + 1) / (2 * np.pi) * (p["T_cmb"] * 1.0e6) ** 2
        theory.append(values)
        dy = (np.interp(table[ok, 0], ell, values) - table[ok, 1]) / error[ok]
        out["parts"][s] = float(dy @ dy)
        out["N"][s] = int(ok.sum())
    out["total"] = sum(out["parts"].values())
    assert np.isfinite(out["total"])
    fn = "cmb85_" + mode + "_" + key + ".dat"
    np.savetxt(
        fn,
        np.array(theory).T,
        header="ell " + " ".join(DATA.keys()),
        fmt=["%d", "%.17e", "%.17e", "%.17e"],
    )
    out.update(spectrum=digest(fn), file=fn)
    trial.struct_cleanup()
    trial.empty()
    return out


def one(key, mode):
    try:
        result = solve(key, mode)
    except Exception as e:
        result = dict(ok=False, reason=str(e)[-1400:], kind=type(e).__name__)
    print("REPORT_" + json.dumps(result, allow_nan=False), flush=True)


def driver(tag, modes, models):
    if not tag.isidentifier():
        raise ValueError("Invalid run label")
    dest = Path("cmb85_" + tag + ".json")
    assert not dest.exists()
    obj = dict(
        version=classy.__version__,
        binary_sha=digest(classy.__file__),
        python=sys.version,
        numpy=np.__version__,
        script=digest(__file__),
        data=DATA,
        results={},
    )
    for mode in modes:
        for key in models:
            if key == "lcdm" and mode != "on":
                continue
            if key == "bad" and mode == "old":
                continue
            assert key in points() and mode in ["on", "old", "ic"]
            label = mode + "_" + key
            t0 = time.time()
            p = subprocess.run(
                [sys.executable, "-B", __file__, "one", key, mode],
                capture_output=True,
                text=True,
                timeout=140,
            )
            msg = [x[len("REPORT_") :] for x in p.stdout.splitlines() if x.startswith("REPORT_")]
            r = (
                json.loads(msg[-1])
                if msg
                else dict(ok=False, kind="unexpected", reason=(p.stdout + p.stderr)[-550:])
            )
            r.update(seconds=time.time() - t0, params=parameters(key, mode), rc=p.returncode)
            obj["results"][label] = r
            print(
                label,
                round(r["seconds"], 2),
                round(r["total"], 5) if r["ok"] else r["reason"][-170:],
                flush=True,
            )
            dest.write_text(json.dumps(obj, indent=2, allow_nan=False) + "\n")
    print("FINISHED", tag, len(obj["results"]), flush=True)


if __name__ == "__main__":
    if sys.argv[1] == "one":
        one(*sys.argv[2:])
    else:
        driver(sys.argv[1], sys.argv[2].split(","), sys.argv[3:] or list(points()))
