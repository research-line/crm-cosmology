"""Prepare the historical hi_class proxy from a local copy of its upstream source.

Usage: python prepare_solver.py PATH_TO_HICLASS_GIT PATH_TO_CRM_REPOSITORY
The input repositories are read-only. Work in a fresh directory.
"""

from pathlib import Path
import hashlib
import subprocess
import sys

REVISION = "50f447c4085f90f220c84e5a257bf57f9eb631ca"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def prepare(source, repo):
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    dst = Path.cwd() / "cfm85_base"
    if dst.exists() or dst.is_symlink() or source in dst.parents or repo in dst.parents:
        raise ValueError("Use a new work directory outside both repositories")
    patch = repo / "scripts" / "patch_cfm.py"
    if not source.is_dir() or not patch.is_file():
        raise FileNotFoundError("Pass existing source and CRM repository paths")
    subprocess.run(
        ["git", "clone", "--no-local", "--no-checkout", "--no-tags", str(source), str(dst)],
        check=True,
    )
    subprocess.run(["git", "switch", "--detach", REVISION], cwd=dst, check=True)
    assert (
        subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=dst, text=True).strip()
        == REVISION
    )
    setup = dst / "python" / "setup.py"
    assert sha(setup) == "60082fd9ceb1381b7328509b5748a732ca61ed4186b69cf12885c3bdd8ccd098"
    subprocess.run([sys.executable, "-B", str(patch)], cwd=dst, check=True)
    assert (
        sha(dst / "include/background.h")
        == "dfc225c65da3a23019103c618dcdad59f030e64819ddaa8434b5c02d43d68b71"
    )
    assert (
        sha(dst / "gravity_smg/gravity_models_smg.c")
        == "56864539c9ecc6b391ea95ba34823d18bed125c4c0470093149dbad4279a0859"
    )
    code = setup.read_text(encoding="utf-8")
    code = code.replace("from distutils.core import setup", "from setuptools import setup")
    code = code.replace(
        "from distutils.extension import Extension", "from setuptools.extension import Extension"
    )
    setup.write_text(code, encoding="utf-8")
    subprocess.run(["make", "-j2", "libclass.a"], cwd=dst, check=True)
    subprocess.run(
        [sys.executable, "-B", "setup.py", "build_ext", "--inplace"], cwd=dst / "python", check=True
    )
    extensions = list((dst / "python").glob("classy*.so"))
    assert len(extensions) == 1
    print("Solver built", extensions[0].name, sha(extensions[0]))


if __name__ == "__main__":
    prepare(Path(sys.argv[1]).resolve(strict=True), Path(sys.argv[2]).resolve(strict=True))
