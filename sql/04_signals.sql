DROP TABLE IF EXISTS mart.signal;

CREATE TABLE mart.signal AS
WITH base AS (
    SELECT c.odino, c.make, COALESCE(m.match_model, c.model) AS model,
           c.model_year, c.component, MIN(c.date_added) AS date_added
    FROM core.complaint c
    LEFT JOIN core.model_map m
      ON m.make = c.make AND m.model = c.model
     AND m.model_year = c.model_year
    WHERE c.model_year IS NOT NULL
      AND c.component <> 'UNKNOWN OR OTHER'
      AND EXISTS (SELECT 1 FROM core.recall r
                  WHERE r.component = c.component)
    GROUP BY 1, 2, 3, 4, 5
),
monthly AS (
    SELECT make, model, model_year, component,
           date_trunc('month', date_added)::date AS month,
           COUNT(*) AS n
    FROM base
    GROUP BY 1, 2, 3, 4, 5
),
dates AS (
    SELECT d::date AS as_of
    FROM generate_series(DATE '2016-01-01', DATE '2023-12-01',
                         INTERVAL '1 month') AS d
),
w AS (
    SELECT d.as_of, x.make, x.model, x.model_year, x.component,
           SUM(x.n)::float8 AS a
    FROM dates d
    JOIN monthly x
      ON x.month >= d.as_of - INTERVAL '12 months'
     AND x.month < d.as_of
    GROUP BY 1, 2, 3, 4, 5
),
t AS (
    SELECT *,
        SUM(a) OVER (PARTITION BY as_of, make, model, model_year) AS veh_n,
        SUM(a) OVER (PARTITION BY as_of, component) AS comp_n,
        SUM(a) OVER (PARTITION BY as_of) AS total_n
    FROM w
),
s AS (
    SELECT *,
        (a / veh_n) / NULLIF((comp_n - a)
            / NULLIF(total_n - veh_n, 0), 0) AS prr,
        total_n * power(a * (total_n - veh_n - comp_n + a)
                        - (veh_n - a) * (comp_n - a), 2)
          / NULLIF(veh_n * (total_n - veh_n)
                   * comp_n * (total_n - comp_n), 0) AS chi_sq
    FROM t
)
SELECT as_of, make, model, model_year, component, a, prr, chi_sq,
       COALESCE(prr >= 2 AND chi_sq >= 4, FALSE) AS is_signal
FROM s
WHERE a >= 3;

SELECT COUNT(DISTINCT as_of)             AS months,
       COUNT(*)                          AS scored_rows,
       COUNT(*) FILTER (WHERE is_signal) AS signal_rows
FROM mart.signal;