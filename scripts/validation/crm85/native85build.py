"""Build the kinetic comparison in an isolated copy. Source path is a read-only argument.
Run from an empty child workspace with the Python environment used for hi_class.
"""

import json, subprocess, sys, hashlib, os, shutil, difflib
from pathlib import Path

src = Path(sys.argv[1]).resolve(strict=True)
dst = Path(sys.argv[2]).absolute()
assert dst.parent.resolve() == Path.cwd() and not dst.exists() and not dst.is_symlink()
assert src not in dst.parents


def git(*args):
    return subprocess.check_output(["git", "-C", str(src), *args])


def sha(f):
    return hashlib.sha256(f.read_bytes()).hexdigest()


rev = git("rev-parse", "HEAD").decode().strip()
assert rev == "50f447c4085f90f220c84e5a257bf57f9eb631ca"
files = git("ls-files", "-z").decode().rstrip("\0").split("\0")
changes = git("diff", "--name-only", "HEAD").decode().splitlines()
cfile = "gravity_smg/gravity_models_smg.c"
assert sorted(changes) == sorted([cfile, "include/background.h", "python/setup.py"])


def manifest():
    return {f: sha(src / f) for f in files}


for f in files:
    assert not Path(f).is_absolute() and ".." not in Path(f).parts and (src / f).is_file()
    assert (src / f).resolve(strict=True) == src / f
before = manifest()
assert before[cfile] == "56864539c9ecc6b391ea95ba34823d18bed125c4c0470093149dbad4279a0859"
dst.mkdir(mode=0o700)
for f in files:
    (dst / f).parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(src / f, dst / f)
    assert sha(dst / f) == before[f]
path = dst / cfile
old = path.read_text()
needle = """    double alpha_B = -alpha_M/2.;

    pvecback[pba->index_bg_kineticity_smg] = 0.;"""
replace = """    double alpha_B = -alpha_M/2.;
    /* Isolated kinetic test. This is a phenomenological EFT, not metric f(R). */
    const char *test_ratio = getenv("CRM85_K");
    double q_test = test_ratio ? strtod(test_ratio, NULL) : 0.;
    pvecback[pba->index_bg_kineticity_smg] = q_test * alpha_M;"""
assert old.count(needle) == 1
new = "#include <stdlib.h>\n" + old.replace(needle, replace)
path.write_text(new)
patch = "".join(
    difflib.unified_diff(old.splitlines(True), new.splitlines(True), "a/" + cfile, "b/" + cfile)
)
print("NATIVE_PATCH", sha(path), flush=True)
subprocess.run(["make", "-j2", "libclass.a"], cwd=dst, check=True)
subprocess.run(
    [sys.executable, "-B", "setup.py", "build_ext", "--inplace"], cwd=dst / "python", check=True
)
mods = list((dst / "python").glob("classy*.so"))
assert len(mods) == 1
assert before == manifest()
obj = dict(
    revision=rev,
    files=len(files),
    changed={f: before[f] for f in changes},
    inputs_hash=hashlib.sha256(json.dumps(before, sort_keys=True).encode()).hexdigest(),
    patch=patch,
    modified=sha(path),
    source_unchanged=True,
    python=sys.version,
    host=os.uname().machine,
    binary=sha(mods[0]),
    script=sha(Path(__file__)),
)
with open("native85build.json", "x") as fp:
    json.dump(obj, fp, indent=2)
print("NATIVE_READY", obj["binary"], flush=True)
