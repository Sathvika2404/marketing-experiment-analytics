# 04 · Pipeline and transformation

```
etl/download_data.py ─► data/raw/ (gitignored, SHA-256 in data/MANIFEST.json)
  ├─ hillstrom.csv ─► python/ab_test.py ─► outputs/ab_results.json, outputs/tables/ab_*.csv
  └─ criteo .tsv.gz ─► DuckDB raw_criteo ─► sql/01_staging.sql ─► sql/02_analysis.sql ─► sql/03_validation.sql
                                          └► python/run_pipeline.py ─► outputs/tables/c0*.csv, tableau/data/
python/make_figures.py ─► outputs/figures/      tableau/build_twb.py ─► tableau/MarketingAnalytics.twb
```
- **No row-level data leaves the pipeline**: Tableau reads campaign/segment aggregates only (a test enforces it).
- **Criteo grain fix:** the raw file repeats each conversion on every impression before it; summing `conversion`
  would count 806K "conversions" instead of 438,730.
- **A/B test:** no cleaning was needed; the work is in the checks (SRM, balance) and in choosing tests that fit the
  data (spend is 99% zeros).
