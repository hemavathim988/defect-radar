import csv
import os
import pandas as pd
from dotenv import load_dotenv
from sqlalchemy import create_engine

load_dotenv()
engine = create_engine(os.environ["DB_URL"])
path = "data/FLAT_RCL_POST_2010.txt"

# Field names, in the order given in NHTSA's RCL.txt
cols = """record_id campno maketxt modeltxt yeartxt mfgcampno compname
mfgname bgman endman rcltypecd potaff odate influenced_by mfgtxt rcdate
datea rpno fmvss desc_defect conequence_defect corrective_action notes
rcl_cmpt_id mfr_comp_name mfr_comp_desc mfr_comp_ptno do_not_drive
park_outside""".split()

# Check every line has the expected number of fields before loading
with open(path, "rb") as f:
    bad = sum(1 for line in f if line.count(b"\t") != len(cols) - 1)
print(f"Lines with the wrong number of fields: {bad:,}")
if bad:
    raise SystemExit("Stopped: nothing was loaded.")

total = 0
chunks = pd.read_csv(path, sep="\t", header=None, names=cols, dtype=str,
                     encoding="latin-1", quoting=csv.QUOTE_NONE,
                     keep_default_na=False, na_values=[""],
                     chunksize=20_000)

for i, chunk in enumerate(chunks):
    chunk.to_sql("recalls", engine, schema="raw", index=False,
                 if_exists="replace" if i == 0 else "append")
    total += len(chunk)
    print(f"Loaded {total:,} rows")

with open(path, "rb") as f:
    lines = sum(1 for _ in f)

print(f"Lines in file: {lines:,} | Rows loaded: {total:,}")