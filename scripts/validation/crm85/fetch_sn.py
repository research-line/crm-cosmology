"""Check the two public Pantheon+ inputs locally. No network access."""

from pathlib import Path
import json
import hashlib

files = [
    {
        "url": "https://raw.githubusercontent.com/PantheonPlusSH0ES/DataRelease/82af1443540fa9e046c317545c9b93cbbad573f8/Pantheon%2B_Data/4_DISTANCES_AND_COVAR/Pantheon%2BSH0ES.dat",
        "sha": "cce857db0c15e9ce7a0e0ce77452b6ff62af969a",
        "size": 579283,
        "file": "SN.dat",
        "sha256": "1cb0fc379ef066afdc2ffd1857681cc478024570d8a3eba284fb645775198cf8",
    },
    {
        "url": "https://raw.githubusercontent.com/PantheonPlusSH0ES/DataRelease/82af1443540fa9e046c317545c9b93cbbad573f8/Pantheon%2B_Data/4_DISTANCES_AND_COVAR/Pantheon%2BSH0ES_STAT%2BSYS.cov",
        "sha": "d1a1498154e7ba826df14bdbef35ebcb7f5efba1",
        "size": 33284960,
        "file": "SN.cov",
        "sha256": "abf806d966485e64afdb359c87bffc0ecc00d05eff0a31ced66f247385df0fdc",
    },
]


def get_inputs(fetch=False):
    if fetch:
        raise ValueError("Offline only. See README.md for data sources.")
    for item in files:
        data = Path(item["file"]).read_bytes()
        if len(data) != item["size"] or hashlib.sha256(data).hexdigest() != item["sha256"]:
            raise ValueError("Input mismatch: " + item["file"])
    return files


if __name__ == "__main__":
    for item in get_inputs():
        print(item["file"], item["sha256"])
