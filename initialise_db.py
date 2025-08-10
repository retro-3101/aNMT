import sqlite3

# Testing db
con = sqlite3.connect("temp2.db")
# # Actual db
# con = sqlite3.connect("main.db")

cur = con.cursor()
delete = True

if delete:
    cur.execute("""drop table aggragate;""")


cur.execute("""CREATE TABLE IF NOT EXISTS aggragate (
    project TEXT,
    subject TEXT,
    action_name TEXT,
    is_left BOOLEAN,
    chunk INTEGER,
    cycle INTEGER,
    index_start INTEGER,
    index_end INTEGER,
    index_flexion_peak INTEGER,
    index_abduction_ROM_start INTEGER,
    index_abduction_ROM_end INTEGER,
    index_adduction_ROM_start INTEGER,
    index_adduction_ROM_end INTEGER,
    flexion_start REAL,
    flexion_end REAL,
    flexion_peak REAL,
    flexion_ROM REAL,
    extension_ROM REAL,
    abduction_start REAL,
    abduction_end REAL,
    abduction_ROM_start REAL,
    abduction_ROM_end REAL,
    adduction_ROM_start REAL,
    adduction_ROM_end REAL,
    abduction_ROM REAL,
    adduction_ROM REAL
)
""")


con.close()
