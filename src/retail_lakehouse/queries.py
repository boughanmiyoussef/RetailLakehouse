"""Read-only queries on the gold layer, used by the dashboard.

Keeping SQL here (not inside the UI file) makes it easy to test and reuse.
"""

from __future__ import annotations

from pathlib import Path

import duckdb
import pandas as pd

from retail_lakehouse.config import settings

ORDERS_SQL = """
    select
        o.order_id,
        o.order_date,
        o.order_status,
        o.is_revenue,
        o.n_items,
        cast(o.items_value as double)    as items_value,
        cast(o.freight_value as double)  as freight_value,
        cast(o.payment_value as double)  as payment_value,
        cast(o.review_score as double)   as review_score,
        o.delivery_days,
        o.delivery_delay_days,
        cast(o.is_late as integer)       as is_late,
        c.state                          as customer_state
    from gold.fct_orders as o
    join gold.dim_customers as c using (customer_unique_id)
"""

# One row per ORDER LINE, with category and the states of customer and seller.
ITEMS_SQL = """
    select
        i.order_id,
        i.order_date,
        i.is_revenue,
        cast(i.price as double)          as price,
        cast(i.freight_value as double)  as freight_value,
        p.category,
        c.state                          as customer_state,
        s.state                          as seller_state
    from gold.fct_order_items as i
    join gold.dim_products  as p using (product_id)
    join gold.dim_customers as c using (customer_unique_id)
    join gold.dim_sellers   as s using (seller_id)
"""


def _run(sql: str, db_path: Path | None) -> pd.DataFrame:
    """Run one SQL query on the warehouse and return a DataFrame.

    Raises FileNotFoundError if the warehouse has not been built yet.
    """
    path = Path(db_path) if db_path else settings.duckdb_path
    if not path.exists():
        raise FileNotFoundError(f"Warehouse not found at {path}. Run the dbt pipeline first.")

    # read_only=True: the dashboard can read but never modify the data.
    con = duckdb.connect(str(path), read_only=True)
    try:
        cursor = con.execute(sql)
        columns = [col[0] for col in cursor.description]  # column names
        # fetchall() + description is stable across DuckDB versions.
        return pd.DataFrame(cursor.fetchall(), columns=columns)
    finally:
        con.close()


def load_orders(db_path: Path | None = None) -> pd.DataFrame:
    """Order-level table: revenue, review score and delivery metrics."""
    df = _run(ORDERS_SQL, db_path)
    df["order_date"] = pd.to_datetime(df["order_date"])
    # Undelivered orders have NULL delivery fields, so coerce to numbers (NaN).
    for col in ["review_score", "delivery_days", "delivery_delay_days", "is_late"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    return df


def load_items(db_path: Path | None = None) -> pd.DataFrame:
    """Order-line table: price by category, customer state and seller state."""
    df = _run(ITEMS_SQL, db_path)
    df["order_date"] = pd.to_datetime(df["order_date"])
    return df