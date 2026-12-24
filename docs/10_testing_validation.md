# 10 · Testing and validation

| Layer | What | Result |
|---|---|---|
| Randomization | Sample-ratio χ²; covariate SMD | p = 0.90; max \|SMD\| 0.014 |
| SQL | `sql/03_validation.sql`: 8 blocking + 3 documented checks | 8/8 pass |
| Python tests | `tests/test_analysis.py`: conversion rates from raw; z² = χ² (independent test gives identical p); Holm ≥ raw and monotone; CIs contain estimates; Criteo conversion counts re-derived with a different query; cost totals and quartile shares; Tableau extracts contain no row-level data | 8/8 pass |
| Tableau | Workbook XML parses; **not yet opened in Tableau** | Pending |

## Defect caught
Summing the Criteo `conversion` column gives 806K, because each conversion is repeated on every impression before
it. Counting distinct (user, conversion id) gives 438,730.

## Reproduce
```powershell
python etl/download_data.py        # ~650 MB
python python/ab_test.py
python python/run_pipeline.py      # ~2 min
python python/make_figures.py
pytest -q
python tableau/build_twb.py
```
