DROP TABLE IF EXISTS mart.triage;
CREATE TABLE mart.triage AS
SELECT to_char(as_of, 'YYYY-MM') AS alert_month, make, model,
       model_year::text AS model_year, component, a::int AS complaints,
       ROUND(score::numeric, 3)::text AS risk_score,
       CASE WHEN hit THEN 'Yes' ELSE 'No' END AS recalled_within_18m
FROM mart.test_alerts
WHERE method = 'Logistic regression';
