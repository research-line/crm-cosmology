"""Reproduce the two figures, analytic checks and optional thermal samples.

From any working directory:
    python scripts/validation/crm5/reproduce.py
    python scripts/validation/crm5/reproduce.py --thermal
    python scripts/validation/crm5/reproduce.py --offline /path/to/inputs

Only --thermal uses the network. The optional JSON output directory must be new.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile


SOURCE = Path(__file__).resolve().parent
PAPERS = SOURCE.parents[2] / "papers" / "extensions"
CHECKS = ("saturation_checks", "calibrated_switches", "common_pair", "saturation_coords")
THERMAL = ("fetch_thermal", "entropy_clock")


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def require(test, label):
    if not test:
        raise ValueError(f"Mismatch in {label}")


def replay(work, name, *args):
    source = SOURCE / (name + ".py")
    dest = work / source.name
    shutil.copyfile(source, dest)
    require(digest(dest) == digest(source), source.name)
    env = dict(os.environ, PYTHONIOENCODING="utf-8", PYTHONDONTWRITEBYTECODE="1")
    env.pop("PYTHONOPTIMIZE", None)
    subprocess.run(
        [sys.executable, "-B", dest.name, *args],
        cwd=work, env=env, check=True, timeout=360,
    )


def compare(work, thermal):
    sat = read(work / "saturation_checks.json")
    cal = read(work / "calibrated_switches.json")
    enclosure = read(work / "common_pair.json")
    fig = read(work / "v5_coords.json")
    for record, filename, key in (
        (sat, "saturation_checks.py", "script"),
        (cal, "calibrated_switches.py", "source"),
        (enclosure, "common_pair.py", "source"),
    ):
        require(record[key] == digest(SOURCE / filename), filename)
    require(len(sat["zeros"]) == 26 and set(sat["zeros"].values()) == {"0"}, "symbolic checks")
    require(len(sat["upper"]) == 2 and all(float(t["D_over_E"]) == 3 for t in sat["upper"]), "upper factor")
    require(sum(t["n"] for t in sat["lower"]) == 196, "lower example")
    require(cal["symbolic_zeros"] == 5 and cal["roundtrips"] == 72, "profile inversions")
    require(float(cal["max_parameter_error"]) < 1e-95, "inversion residual")
    require(len(cal["shared"]) == 39, "shared grid cases")
    require(enclosure["bits"] == 420 and enclosure["symbolic_zeros"] == 7, "interval setup")
    require(len(enclosure["enclosures"]) == 12, "interval checks")
    test = cal["shared"][0]
    require(test["background"] == ["0.31", "0.0"] and test["test_z"] == "0.72", "sample")
    c, e = map(float, test["forecast"])
    for z, k in ((c, "crm72"), (e, "exp72")):
        lo, _, hi = enclosure["enclosures"][k]
        require(float(lo) < z < float(hi), "third point")
    require(0.1530 < 100 * (e / c - 1) < 0.1532, "relative separation")
    for lang in ("EN", "DE"):
        tex = (PAPERS / f"Paper5_{lang}.tex").read_text(encoding="utf-8")
        compact = "".join(tex.split())
        for key in ("b", "delta", "pct"):
            coords = "".join(fig[key].split())
            require("plotcoordinates{" + coords + "}" in compact, f"{lang} plot {key}")
    if thermal:
        table = read(work / "entropy_clock.json")
        require(table["rows"] == 10000 and table["all_adjacent"]["count"] == 9999, "SM table")
        bands = table["QCD_band_SM"]
        fine, coarse = (next(g for g in bands if g["stride"] == k) for k in (1, 4))
        require(fine["count"] == 264 and coarse["count"] == 261, "band sizes")
        require(0.4922 < fine["dy_dx_min"]["dy_over_dx"] < 0.4923, "stride 1")
        require(0.6325 < coarse["dy_dx_min"]["dy_over_dx"] < 0.6327, "stride 4")
        ties = table["hotqcd_only"]["softest_ties"]
        require([(v["MeV"], v["cs2"]) for v in ties] == [(145, 0.144), (150, 0.144)], "HotQCD")
    print(f"PASS: both languages, 3 curves, 72 round trips, 39 shared cases, thermal={thermal}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group()
    source.add_argument("--thermal", action="store_true", help="download the pinned thermal inputs")
    source.add_argument("--offline", type=Path, help="directory with the two thermal sources")
    parser.add_argument("--out", type=Path, help="new directory for JSON results")
    args = parser.parse_args()
    if not __debug__ or os.environ.get("PYTHONOPTIMIZE"):
        parser.error("Use a Python interpreter with assertions enabled.")
    if args.out and (args.out.exists() or args.out.is_symlink()):
        parser.error("--out must be a new directory")
    if args.offline and not args.offline.is_dir():
        parser.error("missing --offline directory")
    thermal = args.thermal or args.offline is not None
    with tempfile.TemporaryDirectory(prefix="crm5-") as tmp:
        work = Path(tmp)
        for name in CHECKS:
            replay(work, name)
        if thermal:
            flags = ("--offline", str(args.offline.resolve())) if args.offline else ()
            replay(work, THERMAL[0], *flags)
            replay(work, THERMAL[1])
        compare(work, thermal)
        if args.out:
            args.out.mkdir(parents=True, exist_ok=False)
            for name in ("saturation_checks", "calibrated_switches", "common_pair", "v5_coords",
                         *(["entropy_clock"] if thermal else [])):
                output = work / (name + ".json")
                with (args.out / output.name).open("xb") as file:
                    file.write(output.read_bytes())


if __name__ == "__main__":
    main()
