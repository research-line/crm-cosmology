import json, hashlib
from pathlib import Path

load = lambda f: json.loads(Path(f).read_text())["cases"]
p = load("sparc85fit.json")
d = load("sparc85loo.json")
names = [
    "all_commonfixed",
    "all_commonmed",
    "all_wide",
    "clean_fixed",
    "clean_medium",
    "clean_wide",
    "clean_commonfixed",
    "clean_commonmed",
]
rows = {}
for name in names:
    u = p[name]
    mask = sorted(u["indices"].items())
    sha = hashlib.sha256(json.dumps(mask, separators=(",", ":")).encode()).hexdigest()
    info = rows[name] = dict(
        mask=sha,
        n=sum(len(v) for _, v in mask),
        g=len(mask),
        largest=u["largest"],
        contribution=u["contribution"],
        delta=u["delta"],
        a=u["runs"]["opt"]["a"],
        edge=u["runs"]["opt"]["edge"],
    )
    if name not in d:
        continue
    q = d[name]
    assert list(u["indices"]) == q["galaxies"]
    info["influence"] = {
        k: [a, b, u["contributions"][i]]
        for i, (k, a, b) in enumerate(zip(q["galaxies"], q["scales"], q["diffs"]))
        if a in q["a_range"] or b in (q["best"], q["worst"]) or k == u["largest"]
    }
    info["a_span"] = q["a_range"][1] - q["a_range"][0]
    info["a_span_percent"] = 100 * info["a_span"] / info["a"]
for group in [names[:3], names[3:]]:
    assert len({rows[n]["mask"] for n in group}) == 1
res = Path("sparc85masks.json")
assert not res.exists()
res.write_text(json.dumps(rows, indent=2, allow_nan=False) + "\n")
print("SPARC_MASK_OK")
