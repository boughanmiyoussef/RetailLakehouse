"""Show lakehouse features of the gold layer: snapshots and time travel.

Run with:   python scripts/lake_demo.py
"""

import duckdb

LAKE = "data/lakehouse.ducklake"

con = duckdb.connect()
con.execute("INSTALL ducklake")
con.execute("LOAD ducklake")
con.execute(f"ATTACH 'ducklake:{LAKE}' AS lake (READ_ONLY)")

tables = con.execute("show all tables").fetchall()
print("schemas in the lake:", sorted({row[1] for row in tables if row[0] == "lake"}))

snapshots = sorted(con.execute("select * from ducklake_snapshots('lake')").fetchall())
print("snapshots:", len(snapshots))

for snap in snapshots[-4:]:
    snapshot_id, snapshot_time = snap[0], snap[1]
    sql = f"select count(*) from lake.gold.fct_orders at (version => {snapshot_id})"
    try:
        rows = con.execute(sql).fetchall()[0][0]
        print(f"  v{snapshot_id} ({snapshot_time:%H:%M:%S}): {rows:,} rows in fct_orders")
    except duckdb.Error:
        print(f"  v{snapshot_id}: fct_orders did not exist yet")

con.close()