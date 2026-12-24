-- Each check returns check_name, failures, severity. 'error' must be 0.
CREATE OR REPLACE TABLE validation_results AS
SELECT 'impressions loaded = raw rows' AS check_name,
       ABS((SELECT COUNT(*) FROM stg_impressions) - (SELECT COUNT(*) FROM raw_criteo)) AS failures, 'error' AS severity
UNION ALL SELECT 'conversion only on clicked impressions',
       (SELECT COUNT(*) FROM stg_impressions WHERE conversion = 1 AND click = 0), 'error'
UNION ALL SELECT 'attribution only on converting impressions',
       (SELECT COUNT(*) FROM stg_impressions WHERE attribution = 1 AND conversion = 0), 'error'
UNION ALL SELECT 'conversion without id',
       (SELECT COUNT(*) FROM stg_impressions WHERE conversion = 1 AND conversion_id IS NULL), 'error'
UNION ALL SELECT 'negative cost', (SELECT COUNT(*) FROM stg_impressions WHERE cost < 0), 'error'
UNION ALL SELECT 'conversion before its last impression',
       (SELECT COUNT(*) FROM fact_conversions WHERE hours_from_last_click < 0), 'error'
UNION ALL SELECT 'campaign cost sums to total',
       CAST(ABS((SELECT SUM(cost_units) FROM c02_campaigns) - (SELECT SUM(cost) FROM stg_impressions)) > 1e-6 AS INTEGER), 'error'
UNION ALL SELECT 'campaign conversions sum to total',
       ABS((SELECT SUM(conversions) FROM c02_campaigns) - (SELECT COUNT(*) FROM fact_conversions)), 'error'
UNION ALL SELECT 'conversions touching more than one campaign (assigned to lowest id)',
       (SELECT COUNT(*) FROM fact_conversions WHERE campaigns_touched > 1), 'warn'
UNION ALL SELECT 'conversion ids shared by more than one user',
       (SELECT COUNT(*) FROM (SELECT conversion_id FROM fact_conversions GROUP BY 1 HAVING COUNT(*) > 1)), 'warn'
UNION ALL SELECT 'campaigns with no attributed conversion',
       (SELECT COUNT(*) FROM c02_campaigns WHERE attributed_conversions = 0), 'warn';
