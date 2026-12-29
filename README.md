# DefectRadar: Vehicle Safety Early-Warning Analytics

 
**Live demo:** https://defect-radar-aegrdvhwdfmpdyslu5qvpp.streamlit.app

Can owner complaints flag a vehicle component before it is recalled?

## Results (2020-2023 test, top 20 alerts per month)

| Method | Alerts followed by a recall within 18 months |
|---|---|
| Logistic regression | 19.7% |
| PRR | 7.7% |
| Complaint count | 3.3% |
| All candidates | 2.5% |

The model hit 36 of 120 unique vehicle-component groups, with a median warning of 7.4 months. On 2016-2019, PRR (2.6%) lost to complaint count (8.9%).

## Data and tools

NHTSA complaints (2015-2026) and recalls (2010 onward). 91.8% of complaint rows match a vehicle with at least one recall. PostgreSQL, Python (pandas, scikit-learn), Power BI.

## Method

Monthly scores use only complaints from the previous 12 months. The model trains on alerts before August 2018 and is tested on 2020-2023.

## Why was this flagged?

`src/explain.py` shows the top two inputs that raised each alert's score, for the latest month. Results are saved in `docs/alert_reasons.csv`. Vehicle age and component type often appear as top reasons, so the model does not rely on complaints alone. These reasons explain the model's score, not the actual cause of a defect.

## Which inputs matter?

| Inputs used | Top-20 result (2020-2023) |
|---|---|
| All inputs | 19.7% |
| Without complaint inputs | 13.8% |
| Only complaint inputs | 3.8% |

Complaints add useful information, but vehicle age and component type carry much of the model's strength. Run `python src/ablation.py` to repeat this test.

## Model comparison (2020-2023)

| Model | Top-20 alerts followed by a recall | Different vehicle parts right |
|---|---|---|
| Logistic regression | 19.7% | 36 of 120 |
| Gradient boosting | 30.8% | 47 of 122 |

Gradient boosting was added after the logistic regression results were known, using one fixed set of settings. The alert reasons and input test above apply to logistic regression only. Run `python src/boosting.py` to repeat this comparison.

## Experiment: warning words from complaint text

I added counts and shares of complaints mentioning fire or smoke, stalling, or brake failure to gradient boosting. The result on 2020-2023 fell from 30.8% (47 of 122 parts) to 25.7% (43 of 128), so the final model does not use them. The matching is simple (for example, "no fire" still counts), and some complaint text may have been updated after filing. Code: `sql/08_text_signals.sql` and `src/text_model.py`.

## Web app

A Streamlit app replays the 2020-2023 gradient boosting alerts by month and car brand, and can show which were followed by a recall. It needs the project database set up first. Run it with `streamlit run src/app.py`.

## Limitations

- Many alerts had no matching recall: about 4 in 5 for logistic regression and 7 in 10 for gradient boosting.
- A match means same vehicle and component group, not a proven same defect.
- Hybrid models are mapped to base models, which is an assumption.
- Name mapping and the component list use the full recall file.
- US data with no sales figures; complaints are unverified.

## How to run

Install requirements.txt. Create a PostgreSQL database with schemas raw, core and mart, set DB_URL in .env, put the NHTSA text files in data/, then run: python src/run_all.py

## Dashboard

![Dashboard](dashboard/dashboard.png)
