"""Sampler source fingerprint and affine degeneracy diagnostics."""

import emcee, numpy as np, inspect, json, hashlib
from pathlib import Path
from emcee.ensemble import walkers_independent

f = emcee.moves.StretchMove.get_proposal
o = dict(
    emcee=emcee.__version__,
    numpy=np.__version__,
    proposal_hash=hashlib.sha256(inspect.getsource(f).encode()).hexdigest(),
)
p = np.array([0.363491, 1.300075, 0.75]) + 1.0e-3 * np.random.RandomState(42).randn(32, 3)
v = np.clip(p, [0.11, 0.4, 0.21], [0.49, 49, 0.74])
half = v[:16]
q, k = emcee.moves.StretchMove().get_proposal(half, [v[16:]], np.random.RandomState(1457))
zz = ((2 - 1) * np.random.RandomState(1457).rand(16) + 1) ** 2 / 2
o.update(
    max_movement=float(np.max(abs(q[:, 2] - 0.74))),
    max_power_error=float(np.max(abs(k - 2 * np.log(zz)))),
    max_power_difference_2d=float(np.max(abs(k - np.log(zz)))),
    allowed=bool(walkers_independent(v)),
    affine_rank=int(np.linalg.matrix_rank(v - v[0])),
    rangemean=float(v.mean(axis=0)[-1] - 0.74),
)
assert (
    o["max_movement"] == 0 and o["max_power_error"] < 1.0e-14 and o["max_power_difference_2d"] > 0.1
)
Path("stretch.json").write_text(json.dumps(o, indent=2) + "\n")
print(o)
print("STRETCH_OK")
