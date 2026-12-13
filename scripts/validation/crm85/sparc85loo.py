"""Delete one entire galaxy at a time for the global scale.
Local disk factors are profiled separately under either scale, including at the held-out galaxy.
"""

from pathlib import Path
import math, hashlib, json
import numpy as np
from sparc85fit import Profile, select, cases
from sparc85replayb import load_data, A0_CFM, KPC


def verify(P, acc, out):
    saved, u = P.profile(acc)
    err = grad = gradscale = 0.0
    # independently express velocities via log derivative and square root
    X = P.t
    j = P.ids
    b = X[:, 3] * abs(X[:, 3]) + 0.7 * abs(X[:, 5]) * X[:, 5] + u[j] * abs(X[:, 4]) * X[:, 4]
    t = np.sqrt(b * 1.0e16 / (acc * KPC * X[:, 0]))
    model = np.sqrt(b) / np.sqrt(1 - np.exp(-t))
    obs = X[:, 1]
    sigma = np.maximum(X[:, 2], 1.0)
    errors = np.bincount(j, weights=((model - obs) / sigma) ** 2)
    err = float(max(abs(errors - saved)))
    base = (model - obs) * model / (sigma * sigma)
    W = t / (2 * np.expm1(t))
    da = np.bincount(j, weights=base * W)
    grad = abs(math.fsum(np.delete(da, out)))
    gradscale = grad / max(1.0, math.fsum(abs(np.delete(da, out))))
    kval = 0.0
    if P.hi > P.lo:
        deriv = base * (1.0 - W) * X[:, 4] * abs(X[:, 4]) / b
        du = np.bincount(j, weights=deriv)
        residual = np.where(
            u <= P.lo + 1.0e-6,
            np.minimum(du, 0.0),
            np.where(u >= P.hi - 1.0e-6, np.maximum(du, 0.0), du),
        )
        # Augment denominator by velocity sensitivity so nearly perfect fits remain well-defined.
        sensitivity = (model / sigma) ** 2 * (1.0 - W) * (X[:, 4] ** 2) / b
        denom = 1.0 + np.bincount(j, weights=sensitivity + abs(deriv))
        kval = float(max(abs(residual) / denom))
    return err, grad, gradscale, kval


def calc(name, P, base):
    assert list(base["indices"]) == P.names
    anchor = P.profile(A0_CFM * 1.0e10)[0]
    assert np.max(abs(anchor - base["runs"]["fixed"]["chi2"])) < 1.0e-8
    scales = []
    effects = []
    scores = []
    test = []
    for j, key in enumerate(P.names):
        opt, obj, grid = P.fit(j)
        assert obj <= min(v for x, v in grid) + 1.0e-7
        held = P.profile(opt)[0][j]
        assert abs(obj - math.fsum(np.delete(P.profile(opt)[0], j))) < 1.0e-8
        effects.append(float(anchor[j] - held))
        scores.append(float(held))
        scales.append(float(opt))
        test.append(verify(P, opt, j))
        if key == base["largest"]:
            chk = base["without_largest"]
            assert abs(opt - chk["a"]) < 1.0e-7
            assert abs(math.fsum(np.delete(anchor, j)) - obj - chk["gap"]) < 1.0e-6
    D = np.array(effects)
    row = dict(
        n=P.count,
        anchor=math.fsum(anchor),
        held=math.fsum(scores),
        a_range=[min(scales), max(scales)],
        delta=math.fsum(D),
        both=list(np.max(np.array(test), axis=0)),
        wins=int((D > 0).sum()),
        loss=int((D < 0).sum()),
        largest_pos=P.names[D.argmax()],
        largest_neg=P.names[D.argmin()],
        best=float(D.max()),
        worst=float(D.min()),
    )
    print(name, row, flush=True)
    assert abs(row["anchor"] - row["held"] - row["delta"]) < 1.0e-8
    return dict(row, galaxies=P.names, scales=scales, diffs=effects, checks=test)


data, props, check = load_data()
base = json.loads(Path("sparc85fit.json").read_text())
out = Path("sparc85loo.json")
assert not out.exists()
d = dict(script=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(), cases={})
for name, quality, a, b, c, h in cases():
    if name not in (
        "all_commonfixed",
        "all_commonmed",
        "all_wide",
        "clean_fixed",
        "clean_medium",
        "clean_wide",
    ):
        continue
    group = select(data, props, a, b, quality)
    P = Profile(group, c, h)
    d["cases"][name] = calc(name, P, base["cases"][name])
    out.write_text(json.dumps(d, allow_nan=False, separators=(",", ":")) + "\n")
print("SPARC_LOO_OK", sum(v["n"] for v in d["cases"].values()))
