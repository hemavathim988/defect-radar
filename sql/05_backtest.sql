CREATE INDEX IF NOT EXISTS recall_cohort_idx
    ON core.recall (make, model, model_year, component, report_date);

DROP TABLE IF EXISTS mart.backtest;

CREATE TABLE mart.backtest AS
WITH eligible AS (
    SELECT s.*,
        EXISTS (
            SELECT 1 FROM core.recall r
            WHERE r.make = s.make AND r.model = s.model
              AND r.model_year = s.model_year
              AND r.component = s.component
              AND r.report_date >= s.as_of
              AND r.report_date < s.as_of + INTERVAL '18 months'
        ) AS hit
    FROM mart.signal s
    WHERE NOT EXISTS (
        SELECT 1 FROM core.recall r
        WHERE r.make = s.make AND r.model = s.model
          AND r.model_year = s.model_year
          AND r.component = s.component
          AND r.report_date < s.as_of
    )
),
ranked AS (
    SELECT 'PRR' AS method, e.*, row_number() OVER (
        PARTITION BY as_of
        ORDER BY prr DESC, a DESC, make, model, model_year, component) AS rnk
    FROM eligible e WHERE is_signal
    UNION ALL
    SELECT 'Chi-square', e.*, row_number() OVER (
        PARTITION BY as_of
        ORDER BY chi_sq DESC, a DESC, make, model, model_year, component)
    FROM eligible e WHERE is_signal
    UNION ALL
    SELECT 'Complaint count', e.*, row_number() OVER (
        PARTITION BY as_of
        ORDER BY a DESC, make, model, model_year, component)
    FROM eligible e
    UNION ALL
    SELECT 'All candidates', e.*, 1
    FROM eligible e
)
SELECT * FROM ranked WHERE rnk <= 20;

SELECT method,
       COUNT(*) AS alerts,
       ROUND(100.0 * AVG(hit::int), 1) AS hit_pct
FROM mart.backtest
WHERE as_of < DATE '2020-01-01'
GROUP BY method
ORDER BY hit_pct DESC;