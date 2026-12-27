from sklearn.base import clone
from model import df, X, model, train, test, top20  # this also runs model.py

complaint = ["log_count", "log_prr", "log_chi"]
tests = {
    "All inputs": list(X.columns),
    "Without complaint inputs": [c for c in X.columns if c not in complaint],
    "Only complaint inputs": complaint,
}

print("\nWhich inputs matter?")
for name, cols in tests.items():
    m = clone(model)
    m.fit(X.loc[train, cols], df.loc[train, "hit"])
    t = df[test].copy()
    t["score"] = m.predict_proba(X.loc[test, cols])[:, 1]
    print(f"{name}: {top20(t, 'score')['hit'].mean():.1%}")