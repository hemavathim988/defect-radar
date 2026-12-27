import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier
from model import df, X, train, test, top20, engine  # this also runs model.py

keys = ["as_of", "make", "model", "model_year", "component"]
words = ["n_fire_words", "n_stall_words", "n_brake_words"]

text_df = pd.read_sql("SELECT * FROM mart.text_signal WHERE n >= 3", engine)
text_df["as_of"] = pd.to_datetime(text_df["as_of"])
m = df[keys].merge(text_df, on=keys, how="left", validate="many_to_one")
m.index = df.index
print(f"\nRows with text data: {m['n'].notna().mean():.1%}")

X2 = X.copy()
for col in words:
    X2[col + "_count"] = np.log1p(m[col].fillna(0))
    X2[col + "_share"] = (m[col] / m["n"]).fillna(0)

print("\nGradient boosting (2020-2023)")
for name, data in [("Without words", X), ("With warning words", X2)]:
    boost = HistGradientBoostingClassifier(
        max_depth=3, learning_rate=0.05, max_iter=200,
        early_stopping=False, random_state=42,
    )
    boost.fit(data[train], df.loc[train, "hit"])
    t = df[test].copy()
    t["s"] = boost.predict_proba(data[test])[:, 1]
    top = top20(t, "s")
    parts = top.groupby(["make", "model", "model_year", "component"])["hit"].any()
    print(f"{name}: {top['hit'].mean():.1%}, parts right {parts.sum()} / {len(parts)}")