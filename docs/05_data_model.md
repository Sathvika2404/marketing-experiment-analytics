# 05 · Data model and architecture

```mermaid
erDiagram
    stg_impressions }o--|| c02_campaigns : campaign
    stg_impressions ||--o{ fact_conversions : "uid + conversion_id"
    stg_impressions }o--|| fact_user_campaign : "uid + campaign"
    fact_conversions }o--|| c02_campaigns : campaign
```
- `stg_impressions` (16.5M) is the only row-level table; everything else is aggregated in DuckDB.
- `fact_conversions` fixes the conversion grain; `fact_user_campaign` supports frequency analysis.
- The Tableau workbook uses eight small, independent extracts (one per view), so no joins happen in Tableau and
  every number in it equals a row in `outputs/tables/`.
