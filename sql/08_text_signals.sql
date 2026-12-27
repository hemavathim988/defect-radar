DROP TABLE IF EXISTS mart.text_signal;

CREATE TABLE mart.text_signal AS
WITH words AS (          -- one row per complaint
    SELECT odino,
           BOOL_OR(cdescr ~* '\m(fire|flames?|smoke|smoking)\M') AS w_fire,
           BOOL_OR(cdescr ~* '\mstall(s|ed|ing)?\M')             AS w_stall,
           BOOL_OR(cdescr ~* '\mbrakes? (failed|failure)\M')     AS w_brake
    FROM raw.complaints
    WHERE prod_type = 'V'
    GROUP BY odino
),
base AS (                -- same model names as your signals
    SELECT c.odino, c.make, COALESCE(m.match_model, c.model) AS model,
           c.model_year, c.component, MIN(c.date_added) AS date_added
    FROM core.complaint c
    LEFT JOIN core.model_map m
      ON m.make = c.make AND m.model = c.model AND m.model_year = c.model_year
    WHERE c.model_year IS NOT NULL
    GROUP BY 1, 2, 3, 4, 5
)
SELECT d.as_of, b.make, b.model, b.model_year, b.component,
       COUNT(*)                          AS n,
       COUNT(*) FILTER (WHERE w.w_fire)  AS n_fire_words,
       COUNT(*) FILTER (WHERE w.w_stall) AS n_stall_words,
       COUNT(*) FILTER (WHERE w.w_brake) AS n_brake_words
FROM (SELECT g::date AS as_of
      FROM generate_series(DATE '2016-01-01', DATE '2023-12-01',
                           INTERVAL '1 month') AS g) d
JOIN base b
  ON b.date_added >= d.as_of - INTERVAL '12 months'
 AND b.date_added < d.as_of
JOIN words w ON w.odino = b.odino
GROUP BY 1, 2, 3, 4, 5;

SELECT COUNT(*) AS row_count, SUM(n_fire_words) AS fire_word_hits
FROM mart.text_signal;