"""Tests for the dashboard queries, using a tiny temporary warehouse."""

import duckdb
import pandas as pd
import pytest

from retail_lakehouse.queries import load_items, load_orders


@pytest.fixture
def db(tmp_path):
    """Build a minimal gold schema with one order, one customer, one seller."""
    path = tmp_path / "test.duckdb"
    con = duckdb.connect(str(path))
    con.execute("create schema gold")
    con.execute(
        "create table gold.dim_customers as select 'c1' as customer_unique_id, 'SP' as state"
    )    
    con.execute("create table gold.dim_products as select 'p1' as product_id, 'toys' as category")
    con.execute("create table gold.dim_sellers as select 's1' as seller_id, 'RJ' as state")
    con.execute(
        """
        create table gold.fct_orders as select
            'o1' as order_id, 'c1' as customer_unique_id,
            date '2017-05-01' as order_date, 'delivered' as order_status,
            true as is_revenue, 1 as n_items,
            cast(10.50 as decimal(10, 2)) as items_value,
            cast(2.00 as decimal(10, 2)) as freight_value,
            cast(12.50 as decimal(10, 2)) as payment_value,
            cast(5 as double) as review_score,
            8 as delivery_days, -3 as delivery_delay_days, false as is_late
        """
    )
    con.execute(
        """
        create table gold.fct_order_items as select
            'o1' as order_id, date '2017-05-01' as order_date, true as is_revenue,
            'p1' as product_id, 's1' as seller_id, 'c1' as customer_unique_id,
            cast(10.50 as decimal(10, 2)) as price,
            cast(2.00 as decimal(10, 2)) as freight_value
        """
    )
    con.close()
    return path


def test_load_orders(db):
    df = load_orders(db)
    assert len(df) == 1
    assert df["items_value"].dtype == "float64"
    assert df["customer_state"].iloc[0] == "SP"
    assert pd.api.types.is_datetime64_any_dtype(df["order_date"])
    assert df["is_late"].iloc[0] == 0


def test_load_items(db):
    df = load_items(db)
    assert len(df) == 1
    assert df["category"].iloc[0] == "toys"
    assert df["seller_state"].iloc[0] == "RJ"
    assert df["price"].iloc[0] == 10.5


def test_missing_warehouse_raises_clear_error(tmp_path):
    with pytest.raises(FileNotFoundError, match="Warehouse not found"):
        load_orders(tmp_path / "does_not_exist.duckdb")