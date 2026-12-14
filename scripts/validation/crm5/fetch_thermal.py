"""Fetch only the two pinned, public thermal inputs for the Paper V check.

Run in an empty working directory. Supply --offline DIR with the source
bundle and HotQCD PDF already there to perform no network requests.
No archive is unpacked. Only the single named data member is read.
"""
from pathlib import Path
import argparse
import hashlib
import io
import json
import re
import tarfile
import time
from urllib.request import Request, urlopen

BUNDLE = "01c780a5bb4666145a05bafef984705bb0b25c6a6c87aa48715c43c654a178ec"
TABLE = "a4bf5f18dacb084a00e7202a29c689b4ae385950cfeb00be69c98aeb30e8014b"
HOT = "622a1f1e050dd2e1e9c97f5f31f459c56307b1bc0e158c40f702e2a31597a000"


def checked(data, expected):
    digest = hashlib.sha256(data).hexdigest()
    if digest != expected:
        raise ValueError(f"Data revision or transfer error: {digest} != {expected}")
    return data


def get(parent, name, uri, digest):
    if parent:
        return checked((parent/name).read_bytes(), digest)
    req = Request(uri, headers={"User-Agent": "CRM-paper-V-thermal-repro/1.0"})
    with urlopen(req, timeout=60) as response:
        return checked(response.read(10_000_000), digest)


def parse_hot(data):
    import pymupdf
    with pymupdf.open(stream=data, filetype="pdf") as doc:
        page = doc[9].get_text("text")
        if "Table I" not in page or "speed of sound" not in page:
            raise ValueError("Unexpected content on page 10")
    words = re.sub(r"\s+", " ", page)
    cell = r"(\d+\.\d+)\(-[0-9.]+\)\(\+[0-9.]+\)"
    row = re.compile(r"(?<!\d)(1[3-9][05]|2[0-9][05]|300) +" + " +".join([cell]*6))
    result = []
    for m in row.finditer(words):
        t, _, _, _, s, cv, c2 = m.groups()
        result.append(dict(MeV=t, s_over_T3=s, C_V_over_T3=cv, cs2=c2))
    if [int(v["MeV"]) for v in result] != list(range(130,301,5)):
        raise ValueError(f"Check all 35 rows of Table I with PyMuPDF. Found {len(result)}")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--offline", type=Path)
    opt = parser.parse_args()
    f = Path("standardmodel2018.dat")
    g = Path("hotqcd_t1_23.json")
    if any(p.exists() or p.is_symlink() for p in (f, g)):
        raise FileExistsError("Use a fresh output directory")
    raw = get(opt.offline,"1803.01038v2.tar.gz","https://arxiv.org/src/1803.01038v2",BUNDLE)
    with tarfile.open(fileobj=io.BytesIO(raw),mode="r:*") as stream:
        member, = [e for e in stream.getmembers() if e.name.lstrip("./")=="anc/standardmodel2018.dat"
                   and e.isfile() and e.size==545033]
        with stream.extractfile(member) as source:
            table = checked(source.read(), TABLE)
    if not opt.offline:
        time.sleep(3.2)
    pdf = get(opt.offline,"hot_1407.6387.pdf","https://arxiv.org/pdf/1407.6387v2",HOT)
    rows = parse_hot(pdf)
    record = dict(sources={"1407.6387v2":{"sha256": HOT}}, sha256_tabulated_SM=TABLE,
                  sha256_source_bundle=BUNDLE, table1=rows)
    with f.open("xb") as out:
        out.write(table)
    with g.open("x", encoding="utf-8") as out:
        json.dump(record,out,indent=2)
        out.write("\n")
    print(f"Verified bundle, table and PDF. Extracted {len(rows)} HotQCD rows.")


if __name__=="__main__":
    main()
