DROP TABLE IF EXISTS core.recall;

CREATE TABLE core.recall AS
SELECT
    campno,
    UPPER(TRIM(maketxt))                  AS make,
    UPPER(TRIM(modeltxt))                 AS model,
    NULLIF(yeartxt, '9999')::int          AS model_year,
    TRIM(split_part(compname, ':', 1))    AS component,
    MIN(to_date(rcdate, 'YYYYMMDD'))      AS report_date,
    MAX(potaff::bigint)                   AS units_affected
FROM raw.recalls
WHERE rcltypecd = 'V'
GROUP BY 1, 2, 3, 4, 5;

SELECT COUNT(*)               AS row_count,
       COUNT(DISTINCT campno) AS campaigns
FROM core.recall;