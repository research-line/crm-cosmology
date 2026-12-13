"""Independent scrambled quadrature with analytically inverted, full-support mixtures."""

import json, sys, time
from pathlib import Path
import numpy as np
from scipy.special import ndtr
from scipy.stats import qmc
import marginal as m

seeds = [235700, 190965, 96113, 113659, 99, 971, 936611, 151188]


# rho is relative to the proposal in marginal.py, not to the physical parameter.
def matter(u):
    lo = ndtr((0.05 - 0.32) / 0.07)
    den = ndtr(4.0) - lo

    def fd(x):
        t = (x - 0.32) / 0.07
        return (
            0.25 * (x - 0.05) / 0.55 + 0.75 * (ndtr(t) - lo) / den,
            0.25 / 0.55 + 0.75 * np.exp(-0.5 * t * t) / (0.07 * den * np.sqrt(2 * np.pi)),
        )

    grid = np.linspace(0.05, 0.6, 10001)
    x = np.interp(u, fd(grid)[0], grid)
    for _ in range(3):
        F, f = fd(x)
        x -= (F - u) / f
    F, f = fd(x)
    assert np.max(abs(F - u)) < 1e-13 and np.all((0.05 < x) & (x < 0.6))
    return x, f * 0.55


def scale(u, b, c):
    a = 0.05
    l = np.log(c / a)

    def fd(x):
        y = 0.4 * np.log(x / a) / l + 0.6 * np.minimum(1.0, (x - a) / (b - a))
        f = 0.4 / (l * x) + 0.6 * (x < b) / (b - a)
        return y, f

    grid = np.r_[np.geomspace(0.05, b, 10001), np.geomspace(b, c, 5001)[1:]]
    x = np.interp(u, fd(grid)[0], grid)
    for _ in range(3):
        F, f = fd(x)
        x -= (F - u) / f
    F, f = fd(x)
    assert np.max(abs(F - u)) < 1e-13 and np.all((a < x) & (x < c))
    return x, f * x * l


def draw(kind, u):
    x, r = matter(u[:, 0])
    if kind in ("CRM_I", "a_times_H"):
        k, g = scale(u[:, 1], 12.0, 50.0)
        return np.c_[x, k, 1.2 * u[:, 2]], r * g
    v = u[:, 1]
    q = np.where(v < 0.84, v / 0.28, (v - 0.60) / 0.08)
    assert np.max(abs(0.08 * q + 0.6 * np.minimum(1.0, q / 3.0) - v)) < 1e-13 and np.all(
        (0 < q) & (q < 5)
    )
    d, h = scale(u[:, 2], 3.0, 5.0)
    return np.c_[x, q, d], r * np.where(q < 3, 1.4, 0.4) * h


def evaluate(kind, exp=17):
    tic = time.monotonic()
    lcd = json.loads(Path("mar_LCDM.json").read_text())
    first = json.loads(Path("mar_" + kind + ".json").read_text())
    src = first["hashes"]
    assert all(m.bao.digest(k) == v for k, v in src.items()) and lcd["hashes"] == src
    out = dict(
        kind=kind,
        inputs={
            k: m.bao.digest(k)
            for k in ["marginal_focus.py", "mar_LCDM.json", "mar_" + kind + ".json"] + list(src)
        },
        seeds=seeds,
        power=exp,
        replicates=[],
    )
    rows = []
    obs = []
    rho = []

    def compute(P, V, r, H=None):
        s = m.metrics(V, m.priors(kind, P), 1 / (len(P) * r), H)
        m.loo_integrals(s, lcd["fine"])
        return s

    def history(P):
        return m.history(P) if kind == "QCD_EXP" else None

    for seed in seeds:
        u = qmc.Sobol(3, scramble=True, seed=seed).random_base2(exp)
        P, r = draw(kind, u)
        assert np.min(r) > 0.03 and np.isfinite(r).all()
        V = np.vstack([m.evaluate(kind, P[i : i + 64]) for i in range(0, len(P), 64)])
        assert np.isfinite(V).all()
        rows.append(P)
        obs.append(V)
        rho.append(r)
        s = compute(P, V, r, history(P))
        out["replicates"].append(s)
        print(kind, seed, s["base"]["lnB"][2], round(time.monotonic() - tic, 1), flush=True)
    P, V, r = np.vstack(rows), np.vstack(obs), np.concatenate(rho)
    id = np.arange(len(P)) % (2**exp) < 2 ** (exp - 2)
    out.update(
        coarse=compute(P[id], V[id], r[id], history(P[id])),
        fine=compute(P, V, r, history(P)),
        n=len(P),
        edge_min=[float(V[:, 4].min()), float(V[:, 9].min())],
    )
    for key, a in out["fine"].items():
        b = out["coarse"][key]
        rr = [h[key] for h in out["replicates"]]
        prev = first["fine"][key]
        d = abs(np.array(a["lnB"]) - b["lnB"])
        gap = abs(np.array(a["lnB"]) - prev["lnB"])
        re = np.exp(np.array([s["log_z"] for s in rr]) - a["log_z"])
        assert max(abs(re.mean(0) - 1)) < 2e-8
        se = re.std(0, ddof=1) / np.sqrt(len(rr))
        pe = np.array([[h["predict_bao"], h["predict_sn"]] for h in rr]).std(0, ddof=1) / np.sqrt(
            len(rr)
        )
        a.update(
            dlog=d.tolist(), against_first=gap.tolist(), rel_se=se.tolist(), pred_se=pe.tolist()
        )
        ok = max(gap) < 0.03 and max(d) < 0.05 and max(se) < 0.015 and min(a["ess"]) > 500
        if kind == "QCD_EXP":
            v = {
                k: [a[k] - b[k], a[k] - prev[k]]
                for k in ["both", "positive", "bracket", "conditional"]
            }
            ok = ok and np.max(np.abs(list(v.values()))) < 0.02 and a["z_ess"] > 500
            a["dprob"] = v
        a["stable"] = bool(ok)
        print(
            key,
            np.round(a["lnB"], 5),
            round(min(a["ess"])),
            round(max(d), 5),
            round(max(gap), 5),
            a["stable"],
            flush=True,
        )
    out["runtime_s"] = time.monotonic() - tic
    f = Path("mar2_" + kind + ".json")
    assert not f.exists()
    f.write_text(json.dumps(out, indent=2, allow_nan=False) + "\n")
    print("MARGINAL2_COMPLETE", kind, round(out["runtime_s"]), flush=True)


if __name__ == "__main__":
    evaluate(sys.argv[1])
