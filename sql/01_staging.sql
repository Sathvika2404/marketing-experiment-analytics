-- Criteo Attribution dataset: one row per ad impression (16.5M), 30 days, ~675 campaigns.
-- raw_criteo is created by python/run_pipeline.py from data/raw/criteo_attribution_dataset.tsv.gz.
-- Grain notes (verified in sql/03_validation.sql):
--   * conversion = 1 only on clicked impressions: conversions here are post-click.
--   * one conversion is repeated on every impression that preceded it; the unit of a conversion is
--     (uid, conversion_id). attribution is copied onto every impression of an attributed conversion.
--   * cost and cpo are transformed by Criteo ("not the real price"); cost is used only for relative
--     comparisons in "cost units". cpo appears on non-attributed impressions too, so it is not used.
CREATE OR REPLACE TABLE stg_impressions AS
SELECT
    timestamp                                   AS ts_seconds,
    CAST(floor(timestamp / 86400) AS INTEGER)   AS day_index,          -- 0 .. 30
    uid, campaign,
    click,
    conversion,
    CASE WHEN conversion = 1 THEN conversion_id END          AS conversion_id,
    CASE WHEN conversion = 1 THEN conversion_timestamp END   AS conversion_ts,
    attribution,
    click_pos, click_nb,
    cost
FROM raw_criteo;

-- one row per conversion (user x conversion id)
CREATE OR REPLACE TABLE fact_conversions AS
SELECT uid, conversion_id,
       MIN(campaign)                         AS campaign,          -- 99.3% of conversions touch one campaign
       COUNT(DISTINCT campaign)              AS campaigns_touched,
       MAX(attribution)                      AS is_attributed,
       MIN(conversion_ts)                    AS conversion_ts,
       CAST(floor(MIN(conversion_ts) / 86400) AS INTEGER) AS conversion_day,
       MAX(click_nb)                         AS clicks_before_conversion,
       (MIN(conversion_ts) - MAX(ts_seconds)) / 3600.0 AS hours_from_last_click
FROM stg_impressions
WHERE conversion = 1
GROUP BY uid, conversion_id;

-- one row per user x campaign (exposure)
CREATE OR REPLACE TABLE fact_user_campaign AS
SELECT uid, campaign,
       COUNT(*)            AS impressions,
       SUM(click)          AS clicks,
       MAX(conversion)     AS converted,
       MAX(attribution)    AS attributed,
       SUM(cost)           AS cost
FROM stg_impressions
GROUP BY uid, campaign;
