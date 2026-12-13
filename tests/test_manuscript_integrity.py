"""Automated manuscript integrity and publication artifact contract tests for crm-cosmology."""

from pathlib import Path
import re
import hashlib
import json
import pytest

try:
    import fitz
except ImportError:
    fitz = None

REPO_ROOT = Path(__file__).resolve().parent.parent
PAPERS_DIR = REPO_ROOT / "papers"

PAPERS = [
    ("Paper1_DE", 11),
    ("Paper1_EN", 11),
    ("Paper2_DE", 11),
    ("Paper2_EN", 10),
    ("Paper3_DE", 14),
    ("Paper3_EN", 13),
    ("Paper4_DE", 12),
    ("Paper4_EN", 11),
]


def test_manuscript_artifacts_presence_and_sizes():
    """Verify that all 8 canonical manuscript TeX files and PDFs exist and are non-empty."""
    assert PAPERS_DIR.is_dir(), "papers/ directory must exist"
    for stem, _min_pages in PAPERS:
        tex_path = PAPERS_DIR / f"{stem}.tex"
        pdf_path = PAPERS_DIR / f"{stem}.pdf"

        assert tex_path.is_file(), f"Missing TeX manuscript: {tex_path.name}"
        assert tex_path.stat().st_size > 50_000, f"TeX manuscript too small: {tex_path.name}"

        assert pdf_path.is_file(), f"Missing PDF publication: {pdf_path.name}"
        assert pdf_path.stat().st_size > 200_000, f"PDF file too small: {pdf_path.name}"


def test_edition_manifest():
    """Identify both the published PDFs and their LF-normalized TeX sources."""
    path = REPO_ROOT / "scripts" / "validation" / "crm85" / "papers.json"
    manifest = json.loads(path.read_text(encoding="utf-8"))
    assert manifest["version"] == "8.5"
    assert set(manifest["files"]) == {stem for stem, _ in PAPERS}
    for stem, pages in PAPERS:
        pdf = (PAPERS_DIR / f"{stem}.pdf").read_bytes()
        tex = (PAPERS_DIR / f"{stem}.tex").read_bytes().replace(b"\r\n", b"\n")
        record = manifest["files"][stem]
        assert pages == record["pages"]
        assert len(pdf) == record["bytes"]
        assert hashlib.sha256(pdf).hexdigest() == record["pdf_sha256"]
        assert hashlib.sha256(tex).hexdigest() == record["tex_sha256"]
        assert tex.count(b"\\begin{document}") == tex.count(b"\\end{document}") == 1
        assert tex.count(b"\\bibitem") == record["citations"]


def _pages(path):
    if fitz is not None:
        with fitz.open(path) as doc:
            return [page.get_text() for page in doc]
    reader = pytest.importorskip("pypdf", reason="install the pdf extra for text checks").PdfReader(path)
    return [page.extract_text() for page in reader.pages]


def test_manuscript_pdf_page_counts_and_textlayer():
    """Check each edition-specific page count, each page's text and the two languages."""
    total_pages = 0
    total_chars = 0
    for stem, expected in PAPERS:
        pages = _pages(PAPERS_DIR / f"{stem}.pdf")
        assert len(pages) == expected, stem
        total_pages += len(pages)
        text = "\n".join(pages)
        total_chars += len(text)
        assert all(len(page.strip()) > 850 for page in pages), stem
        assert "\ufffd" not in text, stem
        assert "[?]" not in text and "??" not in text, stem
        assert "Lukas Geiger" in text, stem
        if stem.endswith("_DE"):
            assert text.count(" und ") > 70, stem
            assert len(re.findall(r"[äöüÄÖÜß]", text)) > 360, stem
        else:
            assert text.count(" the ") > 180 and text.count(" und ") < 10, stem
    assert total_pages == 93
    assert total_chars > 360_000


def test_manuscript_tex_zero_sensitive_leaks():
    """Verify that no internal scratchpads, private proof notes or personal mail addresses leak into TeX files."""
    forbidden = [
        re.compile(r"BEWEISNOTIZ", re.IGNORECASE),
        re.compile(r"_proof-notes", re.IGNORECASE),
        re.compile(r"PROJEKTPLAN", re.IGNORECASE),
        re.compile(r"AKTIONSPLAN", re.IGNORECASE),
        re.compile(r"C:\\Users\\", re.IGNORECASE),
        re.compile(r"/Users/lukas", re.IGNORECASE),
        re.compile(r"lukas\.geiger@", re.IGNORECASE),
    ]

    for stem, _ in PAPERS:
        tex_path = PAPERS_DIR / f"{stem}.tex"
        content = tex_path.read_text(encoding="utf-8", errors="ignore")
        for pattern in forbidden:
            matches = pattern.findall(content)
            assert len(matches) == 0, f"Leak of pattern '{pattern.pattern}' found in {tex_path.name}"
