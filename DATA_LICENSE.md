# Data sources, licenses and what is (not) published

| Source | License / terms | In this repo |
|---|---|---|
| **Hillstrom MineThatData E-Mail Analytics and Data Mining Challenge** (Kevin Hillstrom, March 2008), http://www.minethatdata.com/ | **No license stated** by the publisher. Widely used in research and teaching. | Raw file **not** committed (`data/raw/` is gitignored; `etl/download_data.py` fetches it). Aggregates in `outputs/` and `tableau/data/`. |
| **Criteo Attribution Modeling for Bidding Dataset** (Diemert, Meynet, Galland, Lefortier, AdKDD 2017), https://huggingface.co/datasets/criteo/criteo-attribution-dataset | **CC BY-NC-SA 4.0**: attribution, non-commercial use, derivatives under the same license | Raw file **not** committed. Campaign-level aggregates in `outputs/` and `tableau/data/`; these derived tables are CC BY-NC-SA 4.0. |

Citation for Criteo: Diemert E., Meynet J., Galland P., Lefortier D. *Attribution Modeling Increases Efficiency of
Bidding in Display Advertising.* AdKDD & TargetAd Workshop, KDD 2017. arXiv:1707.06409.

**Publication status:** the repository is private. Before it is made public, the owner must approve publishing
the derived aggregate tables (Hillstrom's terms are unstated; Criteo's derived data carries CC BY-NC-SA 4.0).
If not approved, remove `outputs/tables/`, `outputs/*.json` and `tableau/data/` before publishing, and keep only
code, documentation and charts.

Checksums of the files used are in `data/MANIFEST.json` (downloaded 2026-12-24).
