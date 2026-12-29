from sklearn.ensemble import HistGradientBoostingClassifier
from model import df, X, train, test  # this also runs model.py

boost = HistGradientBoostingClassifier(
    max_depth=3, learning_rate=0.05, max_iter=200,
    early_stopping=False, random_state=42,
)
boost.fit(X[train], df.loc[train, "hit"])

t = df[test].copy()
t["score"] = boost.predict_proba(X[test])[:, 1]

cols = ["as_of", "make", "model", "model_year", "component", "a", "score", "hit"]
t[cols].to_csv("docs/alerts.csv", index=False)
print(f"Saved {len(t):,} rows to docs/alerts.csv")