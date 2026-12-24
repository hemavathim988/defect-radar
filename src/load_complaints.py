import csv
import os
import pandas as pd
from dotenv import load_dotenv
from sqlalchemy import create_engine

load_dotenv()
engine = create_engine(os.environ["DB_URL"])
paths = [f"data/COMPLAINTS_RECEIVED_{years}.txt"
         for years in ("2015-2019", "2020-2024", "2025-2026")]

# Field names, in the order given in NHTSA's CMPL.txt
cols = """cmplid odino mfr_name maketxt modeltxt yeartxt crash faildate fire
injured deaths compdesc city state vin datea ldate miles occurences cdescr
cmpl_type police_rpt_yn purch_dt orig_owner_yn anti_brakes_yn cruise_cont_yn
num_cyls drive_train fuel_sys fuel_type trans_type veh_speed dot tire_size
loc_of_tire tire_fail_type orig_equip_yn manuf_dt seat_type restraint_type
dealer_name dealer_tel dealer_city dealer_state dealer_zip prod_type
repaired_yn medical_attn vehicles_towed_yn state_of_incident
vehicle_operator""".split()

# Check all files before replacing anything
line_counts = {}
for path in paths:
    lines = bad = 0
    with open(path, "rb") as f:
        for line in f:
            lines += 1
            bad += line.count(b"\t") != len(cols) - 1
    line_counts[path] = lines
    print(f"{path}: {lines:,} lines, {bad:,} badly formed")
    if bad:
        raise SystemExit("Stopped: nothing was changed.")

first = True
for path in paths:
    total = 0
    chunks = pd.read_csv(path, sep="\t", header=None, names=cols, dtype=str,
                         encoding="latin-1", quoting=csv.QUOTE_NONE,
                         keep_default_na=False, na_values=[""],
                         chunksize=20_000)
    for chunk in chunks:
        chunk.to_sql("complaints", engine, schema="raw", index=False,
                     if_exists="replace" if first else "append")
        first = False
        total += len(chunk)
        print(f"  {total:,} rows", end="\r")
    print(f"{path}: {total:,} of {line_counts[path]:,} rows loaded")