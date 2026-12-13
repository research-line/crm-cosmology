"""Cross-check without joint.py or fit.py. Separate parsing, quadrature, GLS, and permutation.
Runs at delivered parameters. Uses verify.scalar and the pinned public data files.
"""

import json, csv, hashlib, math
from pathlib import Path
import numpy as np
from scipy.integrate import quad
from scipy.linalg import solve
from verify import scalar, check
from fetch_sn import get_inputs


def checksum(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


raw = json.loads(Path("joint.json").read_text())
assert raw["inputs"] == get_inputs() and all(checksum(f) == h for f, h in raw["scripts"].items())
with open("SN.dat") as f:
    col = f.readline().split()
    dat = np.array(
        [
            [
                float(line.split()[col.index(k)])
                for k in ("zHD", "zHEL", "m_b_corr", "m_b_corr_err_DIAG")
            ]
            for line in f
            if line.strip()
        ]
    )
n = len(dat)
keep = np.flatnonzero(dat[:, 0] > 0.01)
assert n == 1701 and len(keep) == 1590
z, hel, mags, sig = dat[keep].T
with open("SN.cov") as f:
    assert int(f.readline()) == n
    cov = np.fromiter((float(s) for s in f if s.strip()), float).reshape(n, n)[np.ix_(keep, keep)]
sym = (cov + cov.T) / 2


def gls(d, c):
    one = np.ones_like(d)
    yd, y1 = solve(c, np.stack([d, one], axis=1), assume_a="pos").T
    off = sum(yd) / sum(y1)
    return (d - off) @ (yd - off * y1), off


def direct(model, p, z, method="ref"):
    if method == "ref":

        def intg(zi):
            pts = []
            if model in ["a_times_H", "CRM_I"] and 1 / (1 + zi) < p[2] < 1:
                pts = [1 / p[2] - 1]
            if model in ["QCD_EXP", "z_direct"] and 0 < p[1] < zi:
                pts = [p[1]]
            v, err = quad(
                lambda u: 1.0 / scalar(u, model, p, 0),
                0.0,
                zi,
                points=pts,
                epsabs=5.0e-13,
                epsrel=5.0e-13,
            )
            assert err < 1e-10
            return v

        return np.array([intg(zi) for zi in z])
    count = 2000
    dz = max(z) * 1.05 / (count - 1)
    inv = [1.0 / scalar(u * dz, model, p, 0.0) for u in range(count)]
    terms = [(a + b) * 0.5 * dz for a, b in zip(inv, inv[1:])]
    dist = np.r_[0, np.add.accumulate(terms)]
    if method == "legacy":
        dist[1:] += np.array([0.5 * dz * (inv[0] + u) for u in inv[1:]])
    j = (z / dz).astype(int)
    return dist[j] + (z / dz - j) * (dist[j + 1] - dist[j])


def verify_ss(name, row, mode="full", method="ref", helio=True):
    p = row["params"]
    dist = direct(name, p, z, method)
    d = mags - 5 * np.log10(dist * (1 + (hel if helio else z)))
    if mode == "diag":
        offset = np.average(d, weights=sig**-2)
        chi = np.linalg.norm((d - offset) / sig) ** 2
    else:
        if mode == "wrong":
            d = d[np.argsort(z, kind="quicksort")]
        chi, offset = gls(d, sym)
    return abs(chi - row["chi2_sn"]), abs(offset - row["M"])


if __name__ == "__main__":
    results = {}
    for key, rows in raw["historical"].items():
        mode, method, src = key.split("_")
        for k, r in rows.items():
            results[key + "/" + k] = verify_ss(
                k, r, mode, method if method != "simpson" else "ref", src == "hel"
            )
    for key in ["sn", "joint", "points"]:
        for k, r in raw[key].items():
            results[key + "/" + k] = verify_ss(k, r)
    # Independent BAO predictions at the joint best-fit points.
    from verify import data as baorows, cov as bcov, z as bz, obs as y

    joint_bao = {}
    for part in ("joint", "bao", "points"):
        for k, r in raw[part].items():
            v = []
            for zi, (_, _, typ) in zip(bz, baorows):
                dh = 1.0 / scalar(zi, k, r["params"], 0.0)
                dm = direct(k, r["params"], np.array([zi]))[0]
                v.append({"DH": dh, "DM": dm, "DV": (zi * dm**2 * dh) ** (1 / 3)}[typ[:2]])
            v = np.array(v)
            wv = solve(bcov, v)
            scale = y @ wv / (v @ wv)
            delta = y - scale * v
            joint_bao[part + "/" + k] = abs(delta @ solve(bcov, delta) - r["chi2_bao"])
    p = raw["joint"]["CRM_I"]["params"]
    d = mags - 5 * np.log10(direct("CRM_I", p, z) * (1 + hel))
    ref = gls(d, sym)
    perm = np.random.default_rng(1337).permutation(len(d))
    same = gls(d[perm], sym[np.ix_(perm, perm)])
    mismatch = gls(d[perm], sym)
    assert abs(ref[0] - same[0]) < 1e-7 and abs(ref[0] - mismatch[0]) > 0.1
    maxchi = max(x[0] for x in results.values())
    maxoff = max(x[1] for x in results.values())
    maxbao = max(joint_bao.values())
    print("MAX", maxchi, maxoff, maxbao, "perm", ref[0], same[0], mismatch[0], flush=True)
    assert maxchi < 3e-5 and maxoff < 1e-7 and maxbao < 1e-7
    out = dict(
        sha256=checksum("joint.json"),
        checked_sn=len(results),
        checked_bao=len(joint_bao),
        max_dchi_sn=maxchi,
        max_dchi_bao=maxbao,
        max_offset=maxoff,
        permutation=[ref[0], same[0], mismatch[0]],
        detail_sn=results,
        detail_bao=joint_bao,
    )
    Path("joint_verified.json").write_text(json.dumps(out, indent=2, allow_nan=False) + "\n")
    print("JOINT_VERIFY_OK")
