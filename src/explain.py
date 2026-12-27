import pandas as pd
from model import df, X, model, test, top20  # this also runs model.py

# top 20 alerts of the latest month
top = top20(df[test], "score")
latest = top[top["as_of"] == top["as_of"].max()]

# how much each input pushed the score up or down
scaled = model[:-1].transform(X.loc[latest.index])
push = pd.DataFrame(scaled * model[-1].coef_[0], index=latest.index, columns=X.columns)

names = {
    "log_count": "number of complaints",
    "log_prr": "unusually high share of complaints (PRR)",
    "log_chi": "strength of that pattern (chi-square)",
    "vehicle_age": "vehicle age",
}
reasons = push[list(names)].rename(columns=names)
reasons["type of component"] = push.drop(columns=list(names)).sum(axis=1)

def why(row):
    good = row[row > 0].sort_values(ascending=False).head(2)
    return " + ".join(good.index)

out = latest[["as_of", "make", "model", "model_year", "component", "score"]].copy()
out["why_flagged"] = reasons.apply(why, axis=1)
out.to_csv("docs/alert_reasons.csv", index=False)
print(out[["make", "model", "component", "why_flagged"]].to_string(index=False))