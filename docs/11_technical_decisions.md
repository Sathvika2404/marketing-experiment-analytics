# 02 · Technical decisions

| Decision | Why |
|---|---|
| Pooled z-test for the p-value, unpooled SE for the CI | Standard practice: pooled under H0 for testing, unpooled for estimating the difference |
| Bootstrap CI for spend | Spend is 99% zeros and skewed; the bootstrap doesn't assume normality |
| Holm instead of Bonferroni | Same error control, more power |
| Segments in a separate, separately corrected family | Keeps the primary decision clean; segments become hypotheses |
| Report Cohen's h but judge on business impact | h = 0.07 looks "negligible" but doubles purchases |
| DuckDB for Criteo | 16.5M rows in ~2 minutes on a laptop, SQL that transfers to any warehouse |
| Distinct (uid, conversion_id) as the conversion unit | The raw file repeats conversions on every preceding impression |
| Rank only campaigns with ≥100 attributed conversions | Avoids ranking noise from tiny campaigns |
| Tableau reads aggregates only | Keeps workbook small and avoids redistributing raw data |
