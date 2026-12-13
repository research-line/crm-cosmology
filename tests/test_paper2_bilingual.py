"""Exercise the optional Paper II assembler on tiny, self-contained files."""
from pathlib import Path

import pytest

pypdf = pytest.importorskip("pypdf")
from papers.build_kombi_pdf import build  # noqa: E402


def make_paper(path: Path, label: str) -> None:
    from pypdf.annotations import Link

    writer = pypdf.PdfWriter()
    writer.add_blank_page(80, 90)
    writer.add_blank_page(80, 90)
    writer.add_outline_item(title=label, page_number=1)
    writer.add_annotation(0, Link(rect=(5, 5, 10, 10), target_page_index=1))
    writer.add_annotation(1, Link(rect=(5, 5, 10, 10), url=f"https://example.org/{label}"))
    writer.write(str(path))


def test_bilingual_outline_and_destinations(tmp_path):
    inputs = [tmp_path / f"Paper2_{lang}.pdf" for lang in ("EN", "DE")]
    for pdf, lang in zip(inputs, ("EN", "DE"), strict=True):
        make_paper(pdf, lang)
    original = [p.read_bytes() for p in inputs]
    out = build(tmp_path)
    assert out == tmp_path / "Paper2_kombi.pdf"
    reader = pypdf.PdfReader(str(out))
    assert len(reader.pages) == 4
    outline = reader.outline
    assert [reader.get_destination_page_number(outline[i]) for i in (0, 2)] == [0, 2]
    for first, lang in ((0, "EN"), (2, "DE")):
        child = outline[first + 1][0]
        assert child.title == lang
        assert reader.get_destination_page_number(child) == first + 1
        jump = reader.pages[first]["/Annots"][0].get_object()
        dest = jump.get("/Dest") or jump["/A"]["/D"]
        assert dest[0] == reader.pages[first + 1].indirect_reference
        url = reader.pages[first + 1]["/Annots"][0].get_object()["/A"]["/URI"]
        assert url == f"https://example.org/{lang}"
    assert [p.read_bytes() for p in inputs] == original
    saved = out.read_bytes()
    with pytest.raises(FileExistsError):
        build(tmp_path)
    assert out.read_bytes() == saved


def test_missing_input_creates_no_output(tmp_path):
    make_paper(tmp_path / "Paper2_EN.pdf", "EN")
    with pytest.raises(FileNotFoundError, match="Paper2_DE"):
        build(tmp_path)
    assert not (tmp_path / "Paper2_kombi.pdf").exists()


def test_empty_input_creates_no_output(tmp_path):
    make_paper(tmp_path / "Paper2_EN.pdf", "EN")
    pypdf.PdfWriter().write(str(tmp_path / "Paper2_DE.pdf"))
    with pytest.raises(ValueError, match="Empty input"):
        build(tmp_path)
    assert not (tmp_path / "Paper2_kombi.pdf").exists()

@pytest.mark.parametrize("name", ["section.1", "/section.1"])
def test_same_destination_name_in_both_languages(tmp_path, name):
    from pypdf.annotations import Link
    from pypdf.generic import DictionaryObject, NameObject, TextStringObject

    for lang in ("EN", "DE"):
        writer = pypdf.PdfWriter()
        writer.add_blank_page(80, 90)
        writer.add_blank_page(80, 90)
        writer.add_named_destination(title=name, page_number=1)
        ref = writer.add_outline_item(title=lang, page_number=1)
        action = DictionaryObject({
            NameObject("/S"): NameObject("/GoTo"),
            NameObject("/D"): TextStringObject(name),
        })
        ref.get_object()[NameObject("/A")] = action
        link = Link(rect=(5, 5, 10, 10), url="https://example.org")
        link[NameObject("/A")] = action
        writer.add_annotation(0, link)
        writer.write(str(tmp_path / f"Paper2_{lang}.pdf"))

    reader = pypdf.PdfReader(str(build(tmp_path)))
    assert set(reader.named_destinations) == {f"EN:{name}", f"DE:{name}"}
    for lang, first in (("EN", 0), ("DE", 2)):
        destination = reader.named_destinations[f"{lang}:{name}"]
        assert reader.get_destination_page_number(destination) == first + 1
        jump = reader.pages[first]["/Annots"][0].get_object()
        dest = jump.get("/Dest") or jump["/A"]["/D"]
        assert dest[0] == reader.pages[first + 1].indirect_reference
        child = reader.outline[first + 1][0]
        assert reader.get_destination_page_number(child) == first + 1


@pytest.mark.parametrize("binary", [False, True])
def test_unresolved_destinations_never_silently_cross_languages(tmp_path, binary):
    from pypdf.annotations import Link
    from pypdf.generic import ByteStringObject, NameObject, TextStringObject

    writer = pypdf.PdfWriter()
    writer.add_blank_page(80, 90)
    link = Link(rect=(5, 5, 10, 10), url="https://example.org")
    del link["/A"]
    dest = ByteStringObject(b"\x00\x9f") if binary else TextStringObject("missing")
    link[NameObject("/Dest")] = dest
    writer.add_annotation(0, link)
    writer.write(str(tmp_path / "Paper2_EN.pdf"))
    make_paper(tmp_path / "Paper2_DE.pdf", "DE")
    with pytest.raises(ValueError, match="destination"):
        build(tmp_path)
    assert not (tmp_path / "Paper2_kombi.pdf").exists()
