"""Distribution contract for CRM Paper V. No network or scientific extras needed."""

from collections import Counter
import hashlib
import json
import math
from pathlib import Path
import re


ROOT = Path(__file__).resolve().parents[1]
PAPERS = ROOT / "papers" / "extensions"
CHECKS = ROOT / "scripts" / "validation" / "crm5"
LANGUAGES = ("EN", "DE")


def source(language):
    return (PAPERS / f"Paper5_{language}.tex").read_text(encoding="utf-8")


def test_revision_45_files():
    record = json.loads((CHECKS / "manifest.json").read_text(encoding="utf-8"))
    assert record["version"] == "4.5"
    assert record["concept_doi"] == "10.5281/zenodo.19036188"
    assert record["pages"] == {"EN": 13, "DE": 14}
    assert set(record["sha256"]) == {
        f"Paper5_{language}.{extension}" for language in LANGUAGES for extension in ("tex", "pdf")
    }
    for name, digest in record["sha256"].items():
        data = (PAPERS / name).read_bytes()
        if name.endswith(".tex"):
            data = data.replace(b"\r\n", b"\n")
        else:
            assert data.startswith(b"%PDF-")
            assert data.rstrip().endswith(b"%%EOF")
            assert len(data) > 500000
        assert hashlib.sha256(data).hexdigest() == digest


def test_revision_45_bilingual_anchors():
    for pattern, count in (
        (r"\\bibitem\{([^}]+)\}", 23),
        (r"\\label\{([^}]+)\}", 60),
        (r"\\cite(?:\[[^\]]+\])?\{([^}]+)\}", 27),
        (r"(https?://[^{}\s]+)", 29),
        (r"plot coordinates\s*\{([^}]+)\}", 3),
    ):
        en, de = (re.findall(pattern, source(lang)) for lang in LANGUAGES)
        assert len(en) == len(de) == count
        assert Counter(en) == Counter(de)
    for lang in LANGUAGES:
        tex = source(lang)
        assert len(re.findall(r"\\begin\{table\*?\}", tex)) == 5
        assert len(re.findall(r"\\begin\{figure\*?\}", tex)) == 2
        assert "https://doi.org/10.5281/zenodo.25166700" in tex
        assert "https://doi.org/10.5281/zenodo.19036188" in tex
        assert "\\label{lem:scalar}" in tex
        assert "\\label{eq:sound}" in tex


def normalized_blocks(language):
    raw = re.findall(
        r"\\begin\{(?:equation|align|gather)\*?\}([\s\S]*?)\\end\{(?:equation|align|gather)\*?\}",
        source(language),
    )
    translations = (("{,}", "."), ("algebraisch", "algebraic"),
                    ("Arkustangens", "arctangent"), ("fastüberall", "almosteverywhere"))
    for block in raw:
        clean = "".join(block.split())
        for original, normalized in translations:
            clean = clean.replace(original, normalized)
        yield clean


def test_revision_45_equations():
    en, de = (list(normalized_blocks(language)) for language in LANGUAGES)
    assert len(en) == len(de) == 50
    assert en == de


def test_revision_45_guides():
    for filename in ("CRM5_45.md", "CRM5_45_DE.md"):
        text = (PAPERS / filename).read_text(encoding="utf-8")
        assert "python scripts/validation/crm5/reproduce.py" in text
        for path in re.findall(r"\]\((?!https?://)([^)#]+)\)", text):
            linked = (PAPERS / path).resolve()
            assert linked.is_relative_to(ROOT)
            assert linked.is_file()
    assert "Sättigungstheorem" in source("DE")
    assert "AI disclosure" in source("EN")
    assert "KI-Offenlegung" in source("DE")


def test_signed_amplitude_and_intensity():
    for x in (0.125, 0.25, 0.5, 0.75):
        values = []
        for y in (x, -x):
            assert y**2 == x**2
            amplitude = (x + y) / (1 + x * y)
            assert math.isclose(math.atanh(amplitude), math.atanh(x) + math.atanh(y), abs_tol=1e-14)
            ratio = (1 + amplitude) / (1 - amplitude)
            assert math.isclose(ratio, (1 + x) * (1 + y) / ((1 - x) * (1 - y)), rel_tol=1e-14)
            values.append(amplitude**2)
        assert values[0] > values[1] == 0


def test_smooth_deformation_in_fixed_coordinate():
    # Solve theta(c) + eps*c = theta(x) + theta(y) + eps*(x+y).
    for eps in (-0.5, 0.25, 0.5):
        defect = []
        for x, y in ((-0.8, 0.4), (0.01, 0.1), (0.5, 0.5), (0.8, 0.9), (0.99, 0.99)):
            rhs = math.atanh(x) + math.atanh(y) + eps * (x + y)
            lo, hi = -1.0, 1.0
            for _ in range(52):
                c = (lo + hi) / 2
                if math.atanh(c) + eps * c < rhs:
                    lo = c
                else:
                    hi = c
            delta = 2 * (math.atanh(c) - math.atanh(x) - math.atanh(y))
            assert math.isclose(delta, 2 * eps * (x + y - c), abs_tol=2e-10)
            defect.append(abs(delta))
        boundary = 2 * abs(eps)
        assert 0.975 * boundary < max(defect) < boundary
        assert max(defect) < 3 * boundary


def test_entropy_clock_power_law_and_curvature():
    for p in (0.0, 0.125, 1.0, 3.0, 8.0):
        ratio = 0.8
        delta_y = -math.log(ratio)
        delta_x = math.log((ratio**p * ratio**3) ** (-1 / 3))
        slope = delta_y / delta_x
        assert math.isclose(slope, 3 / (3 + p), abs_tol=1e-14)
        if p == 3:
            assert math.isclose(slope, 0.5, abs_tol=1e-14)
    # g(T)/g(T0) = exp(log(T/T0)**2), on the regular part of the cooling branch.
    y0, y1, y2 = (0.0, 0.25, 0.5)
    x0, x1, x2 = (y - y**2 / 3 for y in (y0, y1, y2))
    assert (y1 - y0) / (x1 - x0) < (y2 - y1) / (x2 - x1)
