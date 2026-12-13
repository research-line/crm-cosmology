"""Independent fixed-point checks for the frozen distances and compressed observables.

Run in a new directory containing the public scripts, reference tables and inputs.
No download and no optimization. Contrasting this with a refit helps to distinguish
integration errors from the choice of search bounds and starting points.
"""

import hashlib
import json
from pathlib import Path
import math
import sys

import numpy as np
from scipy.linalg import cholesky, solve_triangular
from scipy.special import roots_legendre

from kernels import dust_ceiling, hybrid, shape, penalties, logistic


def read(name):
    return json.loads(Path(name).read_text(encoding="utf-8"))


def check_inputs(groups):
    manifest = read("data_sources.json")
    for group in groups:
        for name, info in manifest[group].items():
            if hashlib.sha256(Path(name).read_bytes()).hexdigest() != info["sha256"]:
                raise ValueError(f"{name} has a different SHA-256 digest")
        print(group, len(manifest[group]), "input checks passed")


def expansion(z, model, par):
    if model == "LCDM":
        return math.sqrt(1 + par[0] * ((1 + z) ** 3 - 1))
    if model == "CRM_I":
        return hybrid(z, *par, 1, 1, 0)
    if model == "QCD_EXP":
        m, q, d = par
        return hybrid(z, m, 1, 0, q, d, 1)
    if model == "constant_EXP":
        m, q, d, w = par
        b = (1 - m) * w * logistic(z, q, d) / 2
        return b + math.sqrt(b * b + m * (1 + z) ** 3 + (1 - m) * (1 - w))
    if model == "mix":
        return hybrid(z, *par)
    if model == "shared" or model == "a_times_H":
        m, k, t = par[:3]
        w = 1.0 if model == "a_times_H" else par[-1]
        s = shape(1 / (1 + z), k, t)
        b = (1 - m) * w * s / 2
        return b + math.sqrt(b * b + m * (1 + z) ** 3 + (1 - m) * (1 - w) * s)
    if model in ("linked", "tied"):
        m, q, d = par[:3]
        return hybrid(
            z, m, (1 + q) ** 2 / (2 * d), 1 / (1 + q), q, d, 0.0 if model == "linked" else par[-1]
        )
    if model not in ("A", "B", "C", "C_beta3", "C_mcmc"):
        raise ValueError(model)
    m, k, t, alpha, beta = {
        "A": lambda: (0.05, *par, 0, 3),
        "B": lambda: (*par, 0, 3),
        "C": lambda: (0.05, *par),
        "C_beta3": lambda: (0.05, *par, 3),
        "C_mcmc": lambda: (0.05, *par),
    }[model]()
    x = 1.0 + z
    return math.sqrt(m * x**3 + alpha * x**beta + (1 - m - alpha) * shape(1 / x, k, t))


def fixed_point_checks(ref):
    # The luminosity distance uses the heliocentric redshift in the prefactor.
    data = np.genfromtxt("SN.dat", names=True, usecols=("zHD", "zHEL", "m_b_corr"))
    keep = data["zHD"] > 0.01
    z, hel, y = [data[k][keep] for k in data.dtype.names]
    raw = np.loadtxt("SN.cov")
    assert len(data) == raw[0] == 1701 and len(z) == 1590
    matrix = raw[1:].reshape(len(data), -1)[np.ix_(keep, keep)]
    assert np.abs(matrix - matrix.T).max() < 3.1e-8
    sn = cholesky((matrix + matrix.T) / 2, lower=True)
    zb, yb, types = np.loadtxt("mean.txt", dtype=str, unpack=True)
    zb, yb = zb.astype(float), yb.astype(float)
    assert len(zb) == 13
    bao = cholesky(np.loadtxt("cov.txt"), lower=True)

    def score(obs, vector, lower):
        b, v = solve_triangular(lower, np.column_stack([obs, vector]), lower=True).T
        diff = b - v * (b @ v) / (v @ v)
        return diff @ diff

    # Fresh Gauss nodes at each z. Refine the integral near a sharp transition.
    nodes, weights = roots_legendre(64)

    def one(case, name, vec):
        def inv(u):
            return 1 / expansion(u, name, vec)

        def dm(end):
            # Pieces are short compared with the narrowest redshift feature.
            n = max(1, math.ceil(end / 0.25))
            step = end / (2 * n)
            return step * sum(
                weights @ np.fromiter((inv(float(u)) for u in step * (nodes + 2 * i + 1)), float)
                for i in range(n)
            )

        assert abs(inv(0) - 1) < 1e-12
        dist = np.array([dm(x) for x in z])
        chi = score(y - 5 * np.log10((1 + hel) * dist), np.ones(len(z)), sn)
        if case == "joint":
            pred = []
            for x, what in zip(zb, types, strict=True):
                radial, transverse = inv(x), dm(x)
                pred.append(
                    {"DV": (x * radial * transverse**2) ** (1 / 3), "DH": radial, "DM": transverse}[
                        what[:2]
                    ]
                )
            chi += score(yb, np.array(pred), bao)
        return float(chi)

    for case in ("sn", "joint"):
        for name, row in ref[case].items():
            value = one(case, name, row["p" if case == "joint" else "params"])
            error = abs(value - row["chi2"])
            print(case, name, round(value, 8), "absolute discrepancy", format(error, ".3g"))
            assert error < 4e-5, (case, name, error)


def early(ref):
    import r85fit_v2 as driver

    driver.use_mgs()
    for data, table in ref["running"].items():
        worst = 0
        for key, row in table.items():
            mode = "pp" if key.startswith("lc") else key[:2]
            current = driver.evalp(row["p"], key.endswith("1"), mode, data, True)
            for k in ("chi", "r_d", "R", "lA"):
                worst = max(worst, abs(current[k] - row[k]))
        print(data, len(table), "replayed, maximum discrepancy", worst)
        assert worst < 2e-6
    f = read("joint_bao_full.json")
    for mode, name in [("ee", "paper"), ("pp", "phys")]:
        row = f[name]
        calc = driver.evalp(list(row["params"].values()), False, mode, "old", True)
        assert abs(calc["chi"] - row["chi2"]) < 0.01 and abs(calc["r_d"] - row["rd"]) < 0.02
        delta = penalties(row["chi2"] - f["lcdm_chi2"], 6, 1601)
        print(mode, "H0, rd, delta AIC, delta BIC", row["params"]["H0"], row["rd"], *delta)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions for the checks")
    ref = read("reference.json")
    if len(sys.argv) > 1:
        check_inputs(sys.argv[1:])
    else:
        check_inputs(["distances", "mgs"])
        for name, row in ref["ceiling"].items():
            assert abs(dust_ceiling(*row["params"])[1] - row["ceiling"]) < 1e-12
        fixed_point_checks(ref)
        early(ref)
        print("FIXED_POINTS_OK")
