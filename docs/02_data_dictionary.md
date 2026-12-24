# 02 · Data dictionary

## Hillstrom (64,000 rows; one per customer)
| Field | Meaning |
|---|---|
| recency | Months since last purchase (1–12) |
| history_segment / history | Spend in the past year (band / dollars) |
| mens, womens | 1 if bought men's / women's merchandise in the past year |
| zip_code | Urban, Suburban (spelled "Surburban" in the file), Rural |
| newbie | 1 if a new customer in the past 12 months |
| channel | Purchase channels in the past year: Phone, Web, Multichannel |
| segment | **Treatment:** Mens E-Mail, Womens E-Mail, No E-Mail |
| visit, conversion, spend | Outcomes in the two weeks after the e-mail |

## Criteo Attribution (16,468,027 rows; one per ad impression; 30 days)
| Field | Meaning |
|---|---|
| timestamp | Seconds since the first impression |
| uid, campaign | Anonymous user and campaign ids |
| click | 1 if the impression was clicked |
| conversion, conversion_id, conversion_timestamp | Conversion within 30 days after the impression (only on clicked impressions in this sample) |
| attribution | 1 if the conversion was credited to Criteo (last-touch by the advertiser) |
| click_pos, click_nb | Position of this click before the conversion; number of clicks before it |
| cost | Price paid for the display, **transformed** (not real money) |
| cpo, cat1–cat9, time_since_last_click | Not used (cpo meaning ambiguous in the file; cat* undisclosed) |

## Derived tables
| Table | Grain | Key fields |
|---|---|---|
| stg_impressions | impression | day_index, conversion_id only when converted |
| fact_conversions | (uid, conversion_id) | campaign, is_attributed, clicks_before_conversion, hours_from_last_click |
| fact_user_campaign | user × campaign | impressions, clicks, converted, cost |
| c02_campaigns | campaign | impressions, clicks, conversions, attributed_conversions, cost_units, CTR, cost per attributed conversion |
| c03–c08 | various | efficiency quartiles, Pareto, frequency, daily, attribution, time to convert |
