"""Tests for the anonymous demo snapshot (tiny temporary warehouse)."""

import duckdb
import pandas as pd
import pytest

from retail_lakehouse.snapshot import export_snapshot, load_items_snapshot, load_orders_snapshot

IDENTIFIERS = {"order_id", "customer_unique_id", "product_id", "seller_id"}


@pytest.fixture
def db(tmp_path):
    """Minimal gold schema with one order, one customer, one product, one seller."""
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
            date '2017-05-01' as order_date, true as is_revenue,
            cast(10.50 as decimal(10, 2)) as items_value,
            cast(5 as double) as review_score,
            8 as delivery_days, false as is_late
        """
    )
    con.execute(
        """
        create table gold.fct_order_items as select
            'o1' as order_id, date '2017-05-01' as order_date, true as is_revenue,
            'p1' as product_id, 's1' as seller_id, 'c1' as customer_unique_id,
            cast(10.50 as decimal(10, 2)) as price
        """
    )
    con.close()
    return path


def test_export_and_load_roundtrip(db, tmp_path):
    out = tmp_path / "demo"
    assert export_snapshot(db, out) == {"orders": 1, "items": 1}

    orders = load_orders_snapshot(out)
    items = load_items_snapshot(out)
    assert orders["items_value"].iloc[0] == 10.5
    assert orders["customer_state"].iloc[0] == "SP"
    assert items["category"].iloc[0] == "toys"
    assert items["seller_state"].iloc[0] == "RJ"
    assert pd.api.types.is_datetime64_any_dtype(orders["order_date"])


def test_snapshot_contains_no_identifiers(db, tmp_path):
    out = tmp_path / "demo"
    export_snapshot(db, out)
    for df in (load_orders_snapshot(out), load_items_snapshot(out)):
        assert not IDENTIFIERS & set(df.columns)


def test_missing_snapshot_raises_clear_error(tmp_path):
    with pytest.raises(FileNotFoundError, match="snapshot"):
        load_orders_snapshot(tmp_path / "nope")