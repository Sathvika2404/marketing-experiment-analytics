# 03 · Data quality assessment

## Hillstrom
| Check | Result | Handling |
|---|---|---|
| Missing values | 0 | — |
| Spend without conversion / conversion without visit / negative spend | 0 / 0 / 0 | Outcomes are internally consistent |
| Exact duplicate rows | 6,562 | **Kept.** There is no customer id, and many non-buying customers share the same few attributes, so identical rows are expected for distinct customers |
| Sample ratio (21,306 / 21,307 / 21,387) | χ² p = 0.90 | No sample-ratio mismatch |
| Covariate balance | max \|SMD\| = 0.014 (threshold 0.1) | Groups are comparable; randomization worked |
| Spend distribution | 99.1% zeros, long right tail | Welch t-test plus bootstrap CI (5,000 resamples) |

## Criteo
`sql/03_validation.sql`: 8 blocking checks pass; 3 characteristics documented.
| Check | Result |
|---|---|
| Rows loaded = raw rows | ✅ 16,468,027 |
| Conversion only on clicked impressions; attribution only on converting impressions; every conversion has an id | ✅ 0 exceptions |
| No negative cost; no conversion before its impression | ✅ |
| Campaign totals sum to overall totals | ✅ |
| **Grain:** a conversion repeats on every impression before it | Handled: conversions counted as distinct (uid, conversion_id) |
| Conversion ids shared by 2–3 users | 2,910 ids (anonymization collisions); counted per user |
| Dataset card says "45K conversions"; the file contains **438,730** distinct user conversions | Reported as found; the card figure could not be reproduced |
| Sub-sampled: CTR is 36%, far above real display CTRs | Absolute rates are not representative; compare campaigns relative to each other |
| Cost transformed | Reported in "cost units", only as ratios and rankings |
