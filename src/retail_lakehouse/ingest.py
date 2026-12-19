"""Ingest the Olist CSV files into Parquet (the raw layer).

Dataset: "Brazilian E-Commerce Public Dataset by Olist" (Kaggle, CC BY-NC-SA 4.0).
It must be downloaded manually and unzipped into data/external/olist/.

Run it with:   python -m retail_lakehouse.ingest
"""

from __future__ import annotations

from pathlib import Path

import duckdb

from retail_lakehouse.config import Settings, settings

OLIST_FILES: dict[str, str] = {
    "olist_customers_dataset.csv": "customers",
    "olist_geolocation_dataset.csv": "geolocation",
    "olist_order_items_dataset.csv": "order_items",
    "olist_order_payments_dataset.csv": "order_payments",
    "olist_order_reviews_dataset.csv": "order_reviews",
    "olist_orders_dataset.csv": "orders",
    "olist_products_dataset.csv": "products",
    "olist_sellers_dataset.csv": "sellers",
    "product_category_name_translation.csv": "category_translation",
}


def _sql_path(path: Path) -> str:
    """Escape single quotes so a path can sit safely inside a SQL string."""
    return str(path).replace("'", "''")


def csv_to_parquet(con: duckdb.DuckDBPyConnection, csv_path: Path, parquet_path: Path) -> int:
    """Convert one CSV file to Parquet and return the number of rows written.

    all_varchar=true keeps every column as text, so nothing is changed or lost
    (for example zip codes keep their leading zeros). Types are applied in silver.
    """
    parquet_path.parent.mkdir(parents=True, exist_ok=True)
    con.execute(
        f"""
        COPY (
            SELECT * FROM read_csv('{_sql_path(csv_path)}', header = true, all_varchar = true)
        ) TO '{_sql_path(parquet_path)}' (FORMAT PARQUET)
        """
    )
    rows = con.execute(f"SELECT count(*) FROM read_parquet('{_sql_path(parquet_path)}')")
    return int(rows.fetchall()[0][0])


def ingest_all(cfg: Settings = settings) -> dict[str, int]:
    """Convert every Olist CSV to <raw_data_dir>/<table>.parquet.

    Returns a dict {table name: row count}.
    Raises FileNotFoundError, listing every missing file, if the download is incomplete.
    """
    missing = [name for name in OLIST_FILES if not (cfg.olist_dir / name).exists()]
    if missing:
        raise FileNotFoundError(
            f"Missing Olist files in {cfg.olist_dir}: {', '.join(missing)}. "
            "Download the dataset from kaggle.com/datasets/olistbr/brazilian-ecommerce "
            "and unzip it there."
        )

    counts: dict[str, int] = {}
    con = duckdb.connect()  # temporary in-memory database
    try:
        for filename, table in OLIST_FILES.items():
            target = cfg.raw_data_dir / f"{table}.parquet"
            counts[table] = csv_to_parquet(con, cfg.olist_dir / filename, target)
    finally:
        con.close()
    return counts


def main() -> None:
    """Command-line entry point: ingest and print a summary."""
    for table, count in ingest_all().items():
        print(f"{table:22s} {count:>10,} rows -> {settings.raw_data_dir / (table + '.parquet')}")


if __name__ == "__main__":
    main()