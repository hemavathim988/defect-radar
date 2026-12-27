import os
import matplotlib.pyplot as plt
import pandas as pd
from dotenv import load_dotenv
from sqlalchemy import create_engine, text

load_dotenv()
engine = create_engine(os.environ["DB_URL"])

def chart(sql, title, filename, kind="barh"):
    data = pd.read_sql(text(sql), engine).set_index("label")["value"]
    if kind == "barh":
        data = data.iloc[::-1]  # biggest bar at the top
    data.plot(kind=kind, figsize=(9, 5), title=title)
    plt.xlabel("")
    plt.ylabel("")
    plt.tight_layout()
    plt.savefig(f"docs/{filename}")
    plt.close()
    print("Saved", filename)

chart("""
    SELECT EXTRACT(YEAR FROM date_added)::int AS label,
           COUNT(DISTINCT odino) AS value
    FROM core.complaint GROUP BY 1 ORDER BY 1
""", "Vehicle complaints per year", "complaints_by_year.png", kind="bar")

chart("""
    SELECT component AS label, COUNT(DISTINCT odino) AS value
    FROM core.complaint
    WHERE component <> 'UNKNOWN OR OTHER'
    GROUP BY 1 ORDER BY 2 DESC LIMIT 10
""", "Top 10 components by complaints", "top_components.png")

chart("""
    SELECT component AS label,
           100.0 * COUNT(DISTINCT odino) FILTER (WHERE fire)
                 / COUNT(DISTINCT odino) AS value
    FROM core.complaint
    WHERE component <> 'UNKNOWN OR OTHER'
    GROUP BY 1 HAVING COUNT(DISTINCT odino) >= 1000
    ORDER BY 2 DESC LIMIT 10
""", "Share of complaints reporting a fire (%)", "fire_share.png")