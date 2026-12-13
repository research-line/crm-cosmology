"""Independent checks for skalar85.json and for the rapid phase in Paper III."""

from pathlib import Path
import math, hashlib, json, sys
import numpy as np
from scipy import __version__ as scipy_version
from scipy.optimize import minimize_scalar
from scipy.integrate import solve_ivp, quad
from scipy.special import expit


def geometry(item):
    m, k, t = np.array(item["params"], float)
    low = 1 / 3.33
    den = expit(2 * k * (1 - t)) - expit(-2 * k * t)

    def density(a):
        return (1 - m) * (expit(2 * k * (a - t)) - expit(-2 * k * t)) / den

    def allowed(a):
        return m - 2 * k * (1 - m) * a**4 * expit(2 * k * (a - t)) * expit(-2 * k * (a - t)) / (
            3 * den
        )

    x = np.linspace(low, 1, 1_000_001)
    i = np.argmin(allowed(x))
    a = x[i]
    if 0 < i < len(x) - 1:
        sol = minimize_scalar(
            allowed, bounds=(x[i - 1], x[i + 1]), method="bounded", options=dict(xatol=1e-14)
        )
        assert sol.success
        a = sol.x
    diffs = []
    for p in item["tests"].values():
        d = float(p["d"])
        r = density(x) + (m - d) / x**3
        gain = float((r - np.minimum.accumulate(r)).max())
        b = max(gain / 2, float(r[-1] - r.min()))
        diffs.append(abs(b - float(p["lower_E2"])))
    row = dict(
        a=a,
        ceiling=allowed(a),
        da=abs(a - float(item["a_max"])),
        dd=abs(allowed(a) - float(item["ceiling"])),
        dh=max(diffs),
    )
    assert row["da"] < 1e-7 and row["dd"] < 1e-11 and row["dh"] < 5e-9, row
    return row


def mean(q):
    def w(x):
        return 1 / (math.cos(x) ** 2 + (1 - q) * math.sin(x) ** 2)

    num = quad(lambda x: w(x) * math.cos(x) ** 2, 0, math.pi / 2, epsabs=1e-13, epsrel=1e-13)[0]
    den = quad(w, 0, math.pi / 2, epsabs=1e-13, epsrel=1e-13)[0]
    s = math.sqrt(1 - q)
    return abs(num / den - s / (1 + s))


def oscillations(lam, angle):
    # Direct Klein-Gordon equation, no phase coordinate in the solver.
    B = 2.4
    sig = math.sqrt(B) / lam
    d = 0.32
    R0 = 1 - d
    init = [sig * np.arctanh(np.sqrt(R0 / B) * np.sin(angle)), np.sqrt(2 * R0) * np.cos(angle)]

    def f(n, x):
        psi, v = x
        t = np.tanh(psi / sig)
        E = np.sqrt(d * np.exp(-3 * n) + B * t * t + v * v / 2)
        return [v / E, -3 * v - 2 * B * t * (1 - t * t) / (sig * E)]

    N = np.linspace(0, np.log(0.90), 3001)
    sol = solve_ivp(
        f,
        (N[0], N[-1]),
        init,
        t_eval=N,
        method="DOP853",
        rtol=3e-12,
        atol=[1e-13 * sig, 1e-13],
        max_step=0.25 / lam,
    )
    assert sol.success
    psi, v = sol.y
    P = np.sqrt(B) * np.tanh(psi / sig)
    R = P * P + v * v / 2
    assert np.max(R / B) < 0.75
    E = np.sqrt(d * np.exp(-3 * N) + R)
    dp, dv = f(N, (psi, v))
    Dtheta = (v * np.sqrt(B) * (1 - P**2 / B) * dp / sig - P * dv) / (np.sqrt(2) * R)
    via_angle = np.sqrt(2) * lam * (1 - P**2 / B) / E + 3 * P * v / (np.sqrt(2) * R)
    de = float(np.max(abs(Dtheta - via_angle)))
    assert de < 1e-9
    W = (1 - np.sqrt(1 - R0 / B)) * np.exp(-3 * N)
    avg = B * (2 * W - W * W)
    return dict(
        lam=lam,
        phase=angle,
        nfev=sol.nfev,
        dtheta=de,
        q_max=float(np.max(R / B)),
        err=float(np.max(abs(R - avg))),
    )


if __name__ == "__main__":
    src = Path("skalar85.json")
    rows = json.loads(src.read_text())["rows"]
    check = {name: geometry(row) for name, row in rows.items()}
    quaderr = max(mean(q) for q in [*np.linspace(0, 0.99, 100), 0.999, 0.9999, 0.99999, 0.999999])
    assert quaderr < 1.0e-11
    trials = [oscillations(l, ph) for l in (10, 100, 1000, 5000) for ph in (0.0, 0.61, 1.42)]
    result = dict(
        source=hashlib.sha256(src.read_bytes()).hexdigest(),
        python=sys.version,
        scipy=scipy_version,
        numpy=np.__version__,
        geometry=check,
        mean_error=quaderr,
        phase_checks=trials,
    )
    Path("skalar85check.json").write_text(json.dumps(result, indent=2) + "\n")
    print(
        "maxima",
        *(max(r[k] for r in check.values()) for k in ("da", "dd", "dh")),
        quaderr,
        max(r["dtheta"] for r in trials),
    )
    for l in (10, 100, 1000, 5000):
        print(l, max(r["err"] for r in trials if r["lam"] == l))
