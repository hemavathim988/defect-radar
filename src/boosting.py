from sklearn.ensemble import HistGradientBoostingClassifier
from model import df, X, train, test, top20  # this also runs model.py

boost = HistGradientBoostingClassifier(
    max_depth=3, learning_rate=0.05, max_iter=200,
    early_stopping=False, random_state=42,
)
boost.fit(X[train], df.loc[train, "hit"])

t = df[test].copy()
t["boost_score"] = boost.predict_proba(X[test])[:, 1]

print("\nModel comparison (2020-2023)")
print(f"Logistic regression: {top20(t, 'score')['hit'].mean():.1%}")
print(f"Gradient boosting:   {top20(t, 'boost_score')['hit'].mean():.1%}")
keys = ["make", "model", "model_year", "component"]
print("\nDifferent vehicle parts: right / alerted")
for name, col in [("Logistic regression", "score"), ("Gradient boosting", "boost_score")]:
    groups = top20(t, col).groupby(keys)["hit"].any()
    print(f"{name}: {groups.sum()} / {len(groups)}")