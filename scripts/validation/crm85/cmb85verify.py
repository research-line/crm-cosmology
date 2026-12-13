"""Recheck diagonal sums on exported multipoles. No CLASS or NumPy used."""

from pathlib import Path
import json, hashlib, sys, math
from decimal import Decimal as D, getcontext

getcontext().prec = 42


def read_rows(fname):
    for line in Path(fname).read_text().splitlines():
        if line.strip() and not line.startswith("#"):
            yield [D(k) for k in line.split()]


def dig(f):
    return hashlib.sha256(Path(f).read_bytes()).hexdigest()


def examine(g):
    data = g["data"]
    obs = {}
    for s, record in data.items():
        name = record["filename"]
        assert dig(name) == record["sha"]
        cols = [
            (int(l), y, 2 / (d + u))
            for l, y, d, u in read_rows(name)
            if D(30) <= l <= D(2500) and d + u > 0
        ]
        assert len(cols) == record["selected"]
        obs[s] = cols
    assert sum(map(len, obs.values())) == 6405
    output = {}
    for label, r in g["results"].items():
        if r["ok"]:
            fn = r["file"]
            assert dig(fn) == r["spectrum"]
            keys = Path(fn).read_text().splitlines()[0].split()[2:]
            spec = {int(l): dict(zip(keys, t)) for l, *t in read_rows(fn)}
            assert len(spec) == 2499
            bits = {}
            for s, table in obs.items():
                bits[s] = sum(((spec[l][s] - y) * w) ** 2 for l, y, w in table)
            diff = max(abs(v - D(str(r["parts"][s]))) for s, v in bits.items())
            dtot = abs(sum(bits.values()) - D(str(r["total"])))
            assert max(diff, dtot) < D("2e-8")
            output[label] = dict(
                terms={k: str(v) for k, v in bits.items()}, maxabs=float(max(diff, dtot))
            )
    return output


if __name__ == "__main__":
    for tag in sys.argv[1:]:
        f = Path("cmb85_" + tag + ".json")
        v = json.loads(f.read_text())
        checks = examine(v)
        ct = sum(r["ok"] for r in v["results"].values())
        assert len(checks) == ct and ct > 0
        out = dict(
            checks=checks,
            source=dig(f),
            script=dig(__file__),
            python=sys.version,
            precision=getcontext().prec,
        )
        out["maxerr"] = max(r["maxabs"] for r in checks.values())
        print(tag, ct, out["maxerr"])
        Path("cmb85_verify_" + tag + ".json").write_text(json.dumps(out, indent=2) + "\n")
