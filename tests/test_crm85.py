"""Offline release checks. These tests require no observational inputs or solver."""
import importlib.util
import json
import math
import re
from datetime import date
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
PACKAGE = ROOT / "scripts" / "validation" / "crm85"
REF = json.loads((PACKAGE / "reference.json").read_text(encoding="utf-8"))
SPEC = importlib.util.spec_from_file_location("kernels85", PACKAGE / "kernels.py")
MODEL = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODEL)


def test_archive_matches_repository_metadata():
    data = json.loads((PACKAGE / "papers.json").read_text(encoding="utf-8"))
    doi = data["doi"]
    assert re.fullmatch(r"10\.5281/zenodo\.[0-9]+", doi)
    assert doi not in {"10.5281/zenodo.18728935", "10.5281/zenodo.21946248"}
    citation = (ROOT / "CITATION.cff").read_text(encoding="utf-8")
    assert 'version: "8.5"' in citation and f"doi: {doi}" in citation
    day = date.fromisoformat(data["date"])
    assert f'date-released: "{day}"' in citation
    for name in ("README.md", "README_de.md", "llms.txt", "CHANGELOG.md", "pyproject.toml"):
        text = (ROOT / name).read_text(encoding="utf-8")
        assert f"https://doi.org/{doi}" in text, name
        if name.startswith("README"):
            assert all(f"papers/{f}.pdf" in text for f in data["files"]), name
            assert str(day).replace("-", "--") in text, name


@pytest.mark.parametrize("redshift", [0.0, 0.1, 0.73, 1.48, 2.33])
def test_mixed_model_endpoints_and_positive_root(redshift):
    m, k, t, q, d, w = REF["joint"]["mix"]["p"]
    dust = m * (1 + redshift) ** 3
    a = 1 / (1 + redshift)
    profile = (math.tanh(k * (a - t)) + math.tanh(k*t)) / (math.tanh(k*(1-t)) + math.tanh(k*t))
    logistic = (1 + math.exp(-q/d)) / (1 + math.exp((redshift-q)/d))
    for weight in (0, w, 1):
        e = MODEL.hybrid(redshift, m, k, t, q, d, weight)
        rhs = dust + (1-m) * ((1-weight)*profile + weight*logistic*e)
        assert e > 0 and math.isclose(e**2, rhs, rel_tol=1e-13)
        if redshift == 0:
            assert math.isclose(e, 1.0, abs_tol=1e-14)
    assert MODEL.shape(0.0,k,t) == 0
    with pytest.raises(ValueError):
        MODEL.hybrid(redshift, m, k, t, q, d, 1.1)


def test_nominal_model_choice_and_charge_ceiling():
    sn, joint = REF["sn"], REF["joint"]
    da, db = MODEL.penalties(sn["CRM_I"]["chi2"]-sn["LCDM"]["chi2"], 2, 1590)
    assert da == pytest.approx(0.21490432, abs=1e-6)
    assert db == pytest.approx(10.95788291, abs=1e-6)
    gain = joint["mix"]["chi2"]-joint["CRM_I"]["chi2"]
    assert gain < 0 and MODEL.penalties(gain, 3, 1603)[0] == pytest.approx(2.13615, abs=1e-5)
    for name, row in REF["ceiling"].items():
        a, d = MODEL.dust_ceiling(*row["params"])
        assert 1/3.33 <= a <= 1
        assert d == pytest.approx(row["ceiling"], abs=1e-12), name
    assert REF["ceiling"]["full_tanh50"]["ceiling"] < 0
    assert 0 < REF["ceiling"]["joint_tanh50"]["ceiling"] < 0.274


def test_constant_control():
    joint = REF["joint"]
    loss = joint["constant_EXP"]["chi2"] - joint["mix"]["chi2"]
    assert loss == pytest.approx(0.28979206, abs=1e-6)
    delta = joint["constant_EXP"]["chi2"] - joint["LCDM"]["chi2"]
    assert round(MODEL.penalties(delta, 3, 1603)[0], 2) == -3.65


def test_compressed_reconstruction():
    full = json.loads((PACKAGE / "joint_bao_full.json").read_text(encoding="utf-8"))
    for key in ("paper", "phys"):
        delta = full[key]["chi2"] - full["lcdm_chi2"]
        aic, bic = MODEL.penalties(delta, 8 - 2, 1590 + 9 + 2)
        assert round(aic, 2) == 1.71
        assert round(bic, 2) == 33.98
    assert full["phys"]["params"]["H0"] < full["paper"]["params"]["H0"]
    assert full["phys"]["rd"] > full["paper"]["rd"]


def test_diagonal_scores_and_missing_pairs():
    diag = REF["diagonal"]
    assert len(diag) == 42 and sum(row["ok"] for row in diag.values()) == 37
    for row in diag.values():
        if row["ok"]:
            assert math.fsum(row["parts"].values()) == pytest.approx(row["total"], abs=1e-8)
        else:
            assert "total" not in row
    ref = diag["on_lcdm"]["total"]
    records = REF["kinetic"]
    labels = ["s5_6", "s5_7", "s10_6", "s10_7", "h10_1", "u10_1", "best_1"]
    pairs = []
    for label in labels:
        qs = records[label + "_quasi_static"]
        fd = records[label + "_fully_dynamic"]
        auto = records[label + "_automatic"]
        assert fd["ok"] and auto["ok"] and fd["total"] > ref
        assert fd["total"] == pytest.approx(auto["total"], abs=1e-6)
        if qs["ok"]:
            assert qs["total"] < ref
            pairs.append(label)
        else:
            assert "total" not in qs
    assert len(pairs) == 6 and "best_1" not in pairs


def test_same_radii_and_held_out_sign_change():
    gal = REF["galaxies"]
    assert sum(row["withheld"] for row in gal.values()) == 933
    for key, n, g in [("all_", 3365, 171), ("clean_", 2684, 140)]:
        rows = [r for label, r in gal.items() if label.startswith(key)]
        assert len(rows) == 3 and len({r["mask"] for r in rows}) == 1
        assert all(r["n"] == n and r["g"] == g and r["delta"] > 0 for r in rows)
        assert min(r["held_delta"] for r in rows) < 0 < max(r["held_delta"] for r in rows)
