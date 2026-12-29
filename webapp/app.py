from pathlib import Path
import pandas as pd
import streamlit as st

@st.cache_data  # read the file once
def load_alerts():
    path = Path(__file__).parent.parent / "docs" / "alerts.csv"
    return pd.read_csv(path, parse_dates=["as_of"])

st.title("DefectRadar")
st.caption("Replay of past alerts (2020-2023). Not a live warning system.")

t = load_alerts()
months = sorted(t["as_of"].dt.strftime("%Y-%m").unique(), reverse=True)
month = st.selectbox("Month", months)
data = t[t["as_of"].dt.strftime("%Y-%m") == month]

brand = st.selectbox("Car brand", ["All brands"] + sorted(data["make"].unique()))
if brand != "All brands":
    data = data[data["make"] == brand]

top = data.sort_values(["score", "a"], ascending=False).head(20)
table = top[["make", "model", "model_year", "component", "a", "score"]].copy()
table.columns = ["Brand", "Model", "Year", "Part", "Complaints (12 months)", "Risk score"]
st.dataframe(table, hide_index=True)

if st.checkbox("Show what happened later"):
    table["Recall within 18 months"] = top["hit"].map({True: "Yes", False: "No"})
    st.dataframe(table[["Brand", "Model", "Part", "Recall within 18 months"]], hide_index=True)