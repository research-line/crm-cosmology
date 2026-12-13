"""Assemble a local English/German reading copy of Paper II.

Run python papers/build_kombi_pdf.py with the optional pypdf dependency.
The inputs and any existing reading copy are never overwritten.
"""
from __future__ import annotations

import io
from pathlib import Path

import pypdf

ROOT = Path(__file__).resolve().parent


def resolve_local_links(reader: pypdf.PdfReader) -> None:
    """Resolve named jumps before merging. Both editions may use e.g. 'section.1'."""
    destinations = reader.named_destinations

    def resolve(item):
        action = item.get("/A")
        if action is not None and action.get_object().get("/S") == "/GoTo":
            target, key = action.get_object(), "/D"
        elif "/Dest" in item:
            target, key = item, "/Dest"
        else:
            return
        dest = target[key]
        if isinstance(dest, str):
            name = dest.removeprefix("/")
            if name not in destinations:
                raise ValueError(f"Unresolved local destination: {dest}")
            target[pypdf.generic.NameObject(key)] = destinations[name].dest_array

    for page in reader.pages:
        for annotation in page.get("/Annots", []):
            resolve(annotation.get_object())

    # Outlines also carry GoTo actions. Each sibling list is linked via /Next.
    root = reader.root_object.get("/Outlines")
    pending = [root.get_object().get("/First")] if root else []
    visited = set()
    while pending:
        ref = pending.pop()
        if ref is None:
            continue
        node = ref.get_object()
        if id(node) in visited:
            raise ValueError("Cycle in the input PDF outline")
        visited.add(id(node))
        resolve(node)
        pending.extend((node.get("/Next"), node.get("/First")))


def build(root: Path = ROOT) -> Path:
    en_pdf = root / "Paper2_EN.pdf"
    de_pdf = root / "Paper2_DE.pdf"
    kombi_pdf = root / "Paper2_kombi.pdf"

    for pdf in (en_pdf, de_pdf):
        if not pdf.is_file():
            raise FileNotFoundError(f"Missing input PDF: {pdf}")

    # Import each document's own outlines and links, including destination offsets.
    # Hard-coded subtitles can go stale across editions.
    writer = pypdf.PdfWriter()
    for pdf, label in ((en_pdf, "Part I: English version"), (de_pdf, "Teil II: Deutsche Fassung")):
        reader = pypdf.PdfReader(str(pdf))
        if not reader.pages:
            raise ValueError(f"Empty input PDF: {pdf}")
        resolve_local_links(reader)
        writer.append(reader, outline_item=label, import_outline=True)

    writer.add_metadata({
        "/Title": "Curvature Relaxation Model — Paper II (EN + DE)",
        "/Author": "Lukas Geiger",
        "/Subject": "Bilingual reading copy / Zweisprachige Lesefassung",
    })
    pdf_buffer = io.BytesIO()
    writer.write(pdf_buffer)
    with kombi_pdf.open("xb") as target:
        target.write(pdf_buffer.getbuffer())

    print(f"Generated {kombi_pdf.name} ({len(writer.pages)} pages)")
    return kombi_pdf


if __name__ == "__main__":
    build()
