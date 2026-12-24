DROP TABLE IF EXISTS core.complaint;

CREATE TABLE core.complaint AS
SELECT
    odino,
    UPPER(TRIM(maketxt))                  AS make,
    UPPER(TRIM(modeltxt))                 AS model,
    NULLIF(yeartxt, '9999')::int          AS model_year,
    TRIM(split_part(compdesc, ':', 1))    AS component,
    MIN(to_date(datea, 'YYYYMMDD'))       AS date_added,
    BOOL_OR(crash = 'Y')                  AS crash,
    BOOL_OR(fire = 'Y')                   AS fire,
    MAX(injured::int)                     AS injured,
    MAX(deaths::int)                      AS deaths
FROM raw.complaints
WHERE prod_type = 'V'
GROUP BY 1, 2, 3, 4, 5;

SELECT COUNT(*)              AS row_count,
       COUNT(DISTINCT odino) AS complaints
FROM core.complaint;