import os
import subprocess
import sys
from pathlib import Path
from dotenv import load_dotenv
from sqlalchemy import create_engine

load_dotenv()
engine = create_engine(os.environ["DB_URL"])

def python_step(name):
    print(f"\n=== {name} ===", flush=True)
    subprocess.run([sys.executable, f"src/{name}"], check=True)

def sql_step(name):
    print(f"\n=== {name} ===", flush=True)
    sql = Path("sql", name).read_text(encoding="utf-8-sig")
    conn = engine.raw_connection()
    try:
        cur = conn.cursor()
        cur.execute(sql)
        while True:
            if cur.description:
                for row in cur.fetchall():
                    print(*row, sep=" | ")
            if not cur.nextset():
                break
        conn.commit()
    finally:
        conn.close()

python_step("load_complaints.py")
python_step("load_recalls.py")
for name in ["01_core_complaint.sql", "02_core_recall.sql",
             "03_model_map.sql", "04_signals.sql", "05_backtest.sql"]:
    sql_step(name)
python_step("model.py")
sql_step("06_lead_time.sql")