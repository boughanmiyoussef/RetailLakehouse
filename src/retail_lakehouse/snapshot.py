"""Small anonymous snapshot of the gold layer, used by the public demo.

The full lakehouse cannot be published (the real CSVs are not redistributed and are
large). This module exports only the columns the dashboard charts use, with no
order, customer, product or seller IDs, and loads them back.

Export it with:   python -m retail_lakehouse.snapshot
Data credit: Olist Brazilian E-Commerce Public Dataset (CC BY-NC-SA 4.0).
"""

from __future__ import annotations

from pathlib import Path

import duckdb
import pandas as pd

from retail_lakehouse.config import PROJECT_ROOT
from retail_lakehouse.queries import connect_gold

# Folder committed to Git (the .gitignore has an exception for it).
SNAPSHOT_DIR: Path = PROJECT_ROOT / "demo_data"

# Only the columns the charts need. No identifiers on purpose.
ORDERS_SQL = """
    select
        o.order_date,
        o.is_revenue,
        cast(o.items_value as double)   as items_value,
        cast(o.review_score as double)  as review_score,
        o.delivery_days,
        cast(o.is_late as integer)      as is_late,
        c.state                         as customer_state
    from gold.fct_orders as o
    join gold.dim_customers as c using (customer_unique_id)
"""

ITEMS_SQL = """
    select
        i.order_date,
        i.is_revenue,
        cast(i.price as double)  as price,
        p.category,
        c.state                  as customer_state,
        s.state                  as seller_state
    from gold.fct_order_items as i
    join gold.dim_products  as p using (product_id)
    join gold.dim_customers as c using (customer_unique_id)
    join gold.dim_sellers   as s using (seller_id)
"""


def _sql_path(path: Path) -> str:
    """Escape single quotes so a path can sit safely inside a SQL string."""
    return str(path).replace("'", "''")


def export_snapshot(db_path: Path | None = None, out_dir: Path | None = None) -> dict[str, int]:
    """Write orders.parquet and items.parquet and return {name: row count}.

    Raises FileNotFoundError if the warehouse has not been built yet.
    """
    con = connect_gold(db_path)  # read-only: we never change the warehouse
    out = Path(out_dir) if out_dir else SNAPSHOT_DIR
    out.mkdir(parents=True, exist_ok=True)

    counts: dict[str, int] = {}
    try:
        for name, sql in (("orders", ORDERS_SQL), ("items", ITEMS_SQL)):
            target = out / f"{name}.parquet"
            # ZSTD compression keeps the files small enough to commit.
            con.execute(f"COPY ({sql}) TO '{_sql_path(target)}' (FORMAT PARQUET, COMPRESSION ZSTD)")
            rows = con.execute(f"select count(*) from read_parquet('{_sql_path(target)}')")
            counts[name] = int(rows.fetchall()[0][0])
    finally:
        con.close()
    return counts


def _read(name: str, snapshot_dir: Path | None) -> pd.DataFrame:
    """Read one snapshot file into a DataFrame."""
    folder = Path(snapshot_dir) if snapshot_dir else SNAPSHOT_DIR
    path = folder / f"{name}.parquet"
    if not path.exists():
        raise FileNotFoundError(f"Demo snapshot not found at {path}.")

    con = duckdb.connect()  # temporary in-memory database
    try:
        cursor = con.execute(f"select * from read_parquet('{_sql_path(path)}')")
        columns = [col[0] for col in cursor.description]
        df = pd.DataFrame(cursor.fetchall(), columns=columns)
    finally:
        con.close()
    df["order_date"] = pd.to_datetime(df["order_date"])
    return df


def load_orders_snapshot(snapshot_dir: Path | None = None) -> pd.DataFrame:
    """Order-level snapshot, same column names the dashboard uses."""
    df = _read("orders", snapshot_dir)
    # Undelivered orders have NULL delivery fields, so coerce to numbers (NaN).
    for col in ["review_score", "delivery_days", "is_late"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    return df


def load_items_snapshot(snapshot_dir: Path | None = None) -> pd.DataFrame:
    """Order-line snapshot, same column names the dashboard uses."""
    return _read("items", snapshot_dir)


def main() -> None:
    """Command-line entry point: export the snapshot and print the row counts."""
    for name, count in export_snapshot().items():
        print(f"{name:8s} {count:>8,} rows -> {SNAPSHOT_DIR / (name + '.parquet')}")


if __name__ == "__main__":
    main()