WITH cohort AS (
    SELECT method, make, model, model_year, component,
           BOOL_OR(hit) AS hit,
           (MIN(as_of) FILTER (WHERE hit))::date AS first_hit_alert
    FROM mart.test_alerts
    GROUP BY 1, 2, 3, 4, 5
),
timed AS (
    SELECT c.*,
           (SELECT MIN(r.report_date)
            FROM core.recall r
            WHERE r.make = c.make AND r.model = c.model
              AND r.model_year = c.model_year
              AND r.component = c.component
              AND r.report_date >= c.first_hit_alert) AS recall_date
    FROM cohort c
)
SELECT method,
       COUNT(*) AS unique_alerted,
       COUNT(*) FILTER (WHERE hit) AS unique_hits,
       ROUND(100.0 * AVG(hit::int), 1) AS unique_hit_pct,
       ROUND((percentile_cont(0.5) WITHIN GROUP (
           ORDER BY recall_date - first_hit_alert) / 30.44)::numeric, 1)
           AS median_lead_months
FROM timed
GROUP BY method
ORDER BY unique_hit_pct DESC;