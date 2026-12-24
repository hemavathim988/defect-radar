import csv
import os
import pandas as pd
from dotenv import load_dotenv
from sqlalchemy import create_engine

load_dotenv()
engine = create_engine(os.environ["DB_URL"])
path = "data/COMPLAINTS_RECEIVED_2025-2026.txt"

# Field names, in the order given in NHTSA's CMPL.txt
cols = """cmplid odino mfr_name maketxt modeltxt yeartxt crash faildate fire
injured deaths compdesc city state vin datea ldate miles occurences cdescr
cmpl_type police_rpt_yn purch_dt orig_owner_yn anti_brakes_yn cruise_cont_yn
num_cyls drive_train fuel_sys fuel_type trans_type veh_speed dot tire_size
loc_of_tire tire_fail_type orig_equip_yn manuf_dt seat_type restraint_type
dealer_name dealer_tel dealer_city dealer_state dealer_zip prod_type
repaired_yn medical_attn vehicles_towed_yn state_of_incident
vehicle_operator""".split()

total = 0
chunks = pd.read_csv(path, sep="\t", header=None, names=cols, dtype=str,
                     encoding="latin-1", quoting=csv.QUOTE_NONE,
                     keep_default_na=False, na_values=[""],
                     chunksize=20_000)

for i, chunk in enumerate(chunks):
    chunk.to_sql("complaints", engine, schema="raw", index=False,
                 if_exists="replace" if i == 0 else "append")
    total += len(chunk)
    print(f"Loaded {total:,} rows")

with open(path, "rb") as f:
    lines = sum(1 for _ in f)

print(f"Lines in file: {lines:,} | Rows loaded: {total:,}")