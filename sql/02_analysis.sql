-- c01: overall funnel
CREATE OR REPLACE TABLE c01_funnel AS
SELECT
    (SELECT COUNT(*) FROM stg_impressions)                       AS impressions,
    (SELECT COUNT(DISTINCT uid) FROM stg_impressions)            AS users,
    (SELECT COUNT(DISTINCT campaign) FROM stg_impressions)       AS campaigns,
    (SELECT SUM(click) FROM stg_impressions)                     AS clicks,
    (SELECT COUNT(*) FROM fact_conversions)                      AS conversions,
    (SELECT SUM(is_attributed) FROM fact_conversions)            AS attributed_conversions,
    (SELECT SUM(cost) FROM stg_impressions)                      AS cost_units;

-- c02: campaign funnel and efficiency
CREATE OR REPLACE TABLE c02_campaigns AS
WITH imp AS (
    SELECT campaign, COUNT(*) AS impressions, COUNT(DISTINCT uid) AS users, SUM(click) AS clicks,
           SUM(cost) AS cost_units
    FROM stg_impressions GROUP BY campaign
), conv AS (
    SELECT campaign, COUNT(*) AS conversions, SUM(is_attributed) AS attributed_conversions
    FROM fact_conversions GROUP BY campaign
)
SELECT imp.*,
       COALESCE(conv.conversions, 0)               AS conversions,
       COALESCE(conv.attributed_conversions, 0)    AS attributed_conversions,
       imp.clicks::DOUBLE / imp.impressions        AS ctr,
       COALESCE(conv.conversions, 0)::DOUBLE / NULLIF(imp.clicks, 0) AS cvr_per_click,
       imp.cost_units / NULLIF(imp.clicks, 0)      AS cost_per_click,
       imp.cost_units / NULLIF(conv.attributed_conversions, 0) AS cost_per_attributed_conversion,
       imp.cost_units * 1000 / imp.impressions     AS cost_per_1000_impressions
FROM imp LEFT JOIN conv USING (campaign);

-- c03: efficiency quartiles among campaigns with enough attributed conversions to rank (>= 100)
CREATE OR REPLACE TABLE c03_efficiency_quartiles AS
WITH ranked AS (
    SELECT *, NTILE(4) OVER (ORDER BY cost_per_attributed_conversion) AS efficiency_quartile
    FROM c02_campaigns WHERE attributed_conversions >= 100
)
SELECT efficiency_quartile,
       COUNT(*)                                      AS campaigns,
       SUM(cost_units)                               AS cost_units,
       SUM(attributed_conversions)                   AS attributed_conversions,
       SUM(cost_units) / SUM(attributed_conversions) AS cost_per_attributed_conversion,
       SUM(cost_units) / SUM(SUM(cost_units)) OVER ()                         AS cost_share,
       SUM(attributed_conversions)::DOUBLE / SUM(SUM(attributed_conversions)) OVER () AS conversion_share,
       MIN(cost_per_attributed_conversion)           AS min_campaign_cpa,
       MAX(cost_per_attributed_conversion)           AS max_campaign_cpa
FROM ranked GROUP BY efficiency_quartile ORDER BY efficiency_quartile;

-- c04: spend concentration (Pareto) across all campaigns
CREATE OR REPLACE TABLE c04_spend_pareto AS
SELECT campaign, cost_units, attributed_conversions,
       ROW_NUMBER() OVER (ORDER BY cost_units DESC)                                  AS spend_rank,
       SUM(cost_units) OVER (ORDER BY cost_units DESC ROWS UNBOUNDED PRECEDING) / SUM(cost_units) OVER () AS cum_cost_share,
       SUM(attributed_conversions) OVER (ORDER BY cost_units DESC ROWS UNBOUNDED PRECEDING)::DOUBLE
           / SUM(attributed_conversions) OVER ()                                     AS cum_conversion_share
FROM c02_campaigns;

-- c05: exposure frequency vs conversion (user x campaign; correlational, not causal)
CREATE OR REPLACE TABLE c05_frequency AS
SELECT CASE WHEN impressions = 1 THEN '01' WHEN impressions = 2 THEN '02' WHEN impressions <= 5 THEN '03-05'
            WHEN impressions <= 10 THEN '06-10' WHEN impressions <= 20 THEN '11-20' ELSE '21+' END AS frequency_band,
       COUNT(*)                         AS user_campaign_pairs,
       SUM(impressions)                 AS impressions,
       AVG(converted::DOUBLE)           AS conversion_rate,
       AVG(clicks::DOUBLE / impressions) AS ctr,
       SUM(cost)                        AS cost_units,
       SUM(cost) / NULLIF(SUM(attributed), 0) AS cost_per_attributed_user
FROM fact_user_campaign GROUP BY 1 ORDER BY 1;

-- c06: daily trend (conversions dated by conversion day)
CREATE OR REPLACE TABLE c06_daily AS
WITH d AS (
    SELECT day_index, COUNT(*) AS impressions, SUM(click) AS clicks, SUM(cost) AS cost_units
    FROM stg_impressions GROUP BY day_index
), c AS (
    SELECT conversion_day AS day_index, COUNT(*) AS conversions, SUM(is_attributed) AS attributed_conversions
    FROM fact_conversions GROUP BY 1
)
SELECT d.*, COALESCE(c.conversions, 0) AS conversions, COALESCE(c.attributed_conversions, 0) AS attributed_conversions,
       d.clicks::DOUBLE / d.impressions AS ctr
FROM d LEFT JOIN c USING (day_index) ORDER BY day_index;

-- c07: attribution: how many post-click conversions are credited to this channel, by clicks before conversion
CREATE OR REPLACE TABLE c07_attribution AS
SELECT CASE WHEN clicks_before_conversion >= 5 THEN '5+' ELSE CAST(clicks_before_conversion AS VARCHAR) END AS clicks_before,
       COUNT(*) AS conversions, SUM(is_attributed) AS attributed,
       AVG(is_attributed::DOUBLE) AS attributed_share,
       MEDIAN(hours_from_last_click) AS median_hours_from_last_click
FROM fact_conversions GROUP BY 1 ORDER BY 1;

-- c08: time from last click to conversion
CREATE OR REPLACE TABLE c08_time_to_convert AS
SELECT CASE WHEN hours_from_last_click < 1 THEN '1 under 1 hour' WHEN hours_from_last_click < 24 THEN '2 1-24 hours'
            WHEN hours_from_last_click < 72 THEN '3 1-3 days' WHEN hours_from_last_click < 168 THEN '4 3-7 days'
            ELSE '5 over 7 days' END AS lag_band,
       COUNT(*) AS conversions, AVG(is_attributed::DOUBLE) AS attributed_share
FROM fact_conversions GROUP BY 1 ORDER BY 1;
