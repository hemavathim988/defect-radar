DROP TABLE IF EXISTS core.model_map;

CREATE TABLE core.model_map AS
WITH recalled AS (
    SELECT DISTINCT make, model, model_year FROM core.recall
),
names AS (
    SELECT DISTINCT make, model, model_year FROM core.complaint
)
SELECT n.make, n.model, n.model_year, b.model AS match_model
FROM names n
JOIN recalled b
  ON  b.make = n.make
  AND b.model_year = n.model_year
  AND b.model = regexp_replace(n.model, ' HYBRID$', '')
WHERE n.model LIKE '% HYBRID'
  AND NOT EXISTS (
      SELECT 1 FROM recalled h
      WHERE h.make = n.make
        AND h.model = n.model
        AND h.model_year = n.model_year
  );

WITH recalled AS (
    SELECT DISTINCT make, model, model_year FROM core.recall
)
SELECT ROUND(100.0 * COUNT(r.make) / COUNT(*), 1) AS matched_pct
FROM core.complaint c
LEFT JOIN core.model_map m
  ON  m.make = c.make
  AND m.model = c.model
  AND m.model_year = c.model_year
LEFT JOIN recalled r
  ON  r.make = c.make
  AND r.model = COALESCE(m.match_model, c.model)
  AND r.model_year = c.model_year;