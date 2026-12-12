"""Tests for the Olist ingestion (tiny fake CSVs, no real dataset needed)."""

import duckdb
import pytest

from retail_lakehouse.config import Settings
from retail_lakehouse.ingest import OLIST_FILES, ingest_all

SAMPLE_CSV = 'zip_code,note\n01046,"line one\nline two"\n02000,plain\n'


@pytest.fixture
def cfg(tmp_path):
    """Settings pointing at a temporary folder holding 9 tiny CSV files."""
    olist_dir = tmp_path / "olist"
    olist_dir.mkdir()
    for filename in OLIST_FILES:
        (olist_dir / filename).write_text(SAMPLE_CSV, encoding="utf-8")
    return Settings(
        duckdb_path=tmp_path / "test.duckdb",
        raw_data_dir=tmp_path / "raw",
        n_customers=1,
        n_products=1,
        n_orders=1,
        random_seed=1,
        olist_dir=olist_dir,
    )


def test_all_files_become_parquet(cfg):
    counts = ingest_all(cfg)
    assert set(counts) == set(OLIST_FILES.values())
    # Two rows per file, even though one row spans two lines.
    assert all(n == 2 for n in counts.values())
    assert (cfg.raw_data_dir / "orders.parquet").exists()


def test_leading_zeros_are_preserved(cfg):
    ingest_all(cfg)
    path = cfg.raw_data_dir / "customers.parquet"
    rows = duckdb.sql(f"SELECT zip_code FROM read_parquet('{path}') ORDER BY zip_code").fetchall()
    assert rows == [("01046",), ("02000",)]


def test_missing_file_raises_clear_error(cfg):
    (cfg.olist_dir / "olist_orders_dataset.csv").unlink()
    with pytest.raises(FileNotFoundError, match="olist_orders_dataset.csv"):
        ingest_all(cfg)