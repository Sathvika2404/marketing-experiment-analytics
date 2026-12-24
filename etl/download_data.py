"""Download the two P5 source files into data/raw/ (gitignored) and record SHA-256 checksums.

    python etl/download_data.py

Neither file is redistributed in this repository:
- Hillstrom MineThatData E-Mail Analytics Challenge (2008): no license stated by the publisher.
- Criteo Attribution Modeling for Bidding dataset: CC BY-NC-SA 4.0 (non-commercial, share-alike).
"""
from __future__ import annotations

import hashlib
import json
import urllib.request
from datetime import date
from pathlib import Path

RAW = Path(__file__).resolve().parents[1] / "data" / "raw"
SOURCES = {
    "hillstrom.csv": "http://www.minethatdata.com/Kevin_Hillstrom_MineThatData_E-MailAnalytics_DataMiningChallenge_2008.03.20.csv",
    "criteo_attribution_dataset.tsv.gz": "https://huggingface.co/datasets/criteo/criteo-attribution-dataset/resolve/main/criteo_attribution_dataset.tsv.gz",
}


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> None:
    RAW.mkdir(parents=True, exist_ok=True)
    manifest = {}
    for name, url in SOURCES.items():
        dest = RAW / name
        if not dest.exists():
            print(f"downloading {name} ...")
            urllib.request.urlretrieve(url, dest)
        manifest[name] = {"url": url, "bytes": dest.stat().st_size, "sha256": sha256(dest),
                          "checked": date.today().isoformat()}
        print(name, manifest[name]["bytes"], manifest[name]["sha256"][:16])
    (RAW.parent / "MANIFEST.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
