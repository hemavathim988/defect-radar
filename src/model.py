import os
import numpy as np
import pandas as pd
from dotenv import load_dotenv
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sqlalchemy import create_engine, text

load_dotenv()
engine = create_engine(os.environ["DB_URL"])

match = """r.make = s.make AND r.model = s.model
    AND r.model_year = s.model_year AND r.component = s.component"""
query = f"""
SELECT s.*, EXISTS (
    SELECT 1 FROM core.recall r WHERE {match}
      AND r.report_date >= s.as_of
      AND r.report_date < s.as_of + INTERVAL '18 months') AS hit
FROM mart.signal s
WHERE NOT EXISTS (
    SELECT 1 FROM core.recall r WHERE {match}
      AND r.report_date < s.as_of)
"""
df = pd.read_sql(text(query), engine)
df["as_of"] = pd.to_datetime(df["as_of"])

X = pd.DataFrame({
    "log_count": np.log(df["a"]),
    "log_prr": np.log1p(df["prr"].fillna(0)),
    "log_chi": np.log1p(df["chi_sq"].fillna(0)),
    "vehicle_age": df["as_of"].dt.year - df["model_year"],
})
X = X.join(pd.get_dummies(df["component"], dtype=float))

train = df["as_of"] < "2018-08-01"
test = df["as_of"] >= "2020-01-01"
model = make_pipeline(StandardScaler(), LogisticRegression(max_iter=2000))
model.fit(X[train], df.loc[train, "hit"])
df.loc[test, "score"] = model.predict_proba(X[test])[:, 1]

def top20(data, column):
    order = [column, "a", "make", "model", "model_year", "component"]
    data = data.sort_values(order, ascending=[False, False] + [True] * 4)
    return data.groupby("as_of").head(20)

t = df[test]
results = {
    "Logistic regression": top20(t, "score"),
    "Complaint count": top20(t, "a"),
    "PRR": top20(t[t["is_signal"]], "prr"),
}
for name, alerts in results.items():
    print(f"{name}: {100 * alerts['hit'].mean():.1f}% of {len(alerts)} alerts")
print(f"All candidates: {100 * t['hit'].mean():.1f}%")

pd.concat([a.assign(method=n) for n, a in results.items()]).to_sql(
    "test_alerts", engine, schema="mart", index=False, if_exists="replace")