"""Tests for the fake Olist sample dataset used by CI."""

from retail_lakehouse.config import Settings
from retail_lakehouse.ingest import OLIST_FILES, ingest_all
from retail_lakehouse.sample_data import N_ORDERS, generate_sample


def test_sample_dataset_has_all_files_and_ingests(tmp_path):
    olist_dir = tmp_path / "olist"
    generate_sample(olist_dir)

    assert all((olist_dir / name).exists() for name in OLIST_FILES)

    cfg = Settings(
        duckdb_path=tmp_path / "test.duckdb",
        raw_data_dir=tmp_path / "raw",
        n_customers=1,
        n_products=1,
        n_orders=1,
        random_seed=1,
        olist_dir=olist_dir,
    )
    counts = ingest_all(cfg)
    assert counts["orders"] == N_ORDERS
    assert counts["customers"] == N_ORDERS


def test_same_seed_gives_same_files(tmp_path):
    generate_sample(tmp_path / "a", seed=7)
    generate_sample(tmp_path / "b", seed=7)
    for name in OLIST_FILES:
        assert (tmp_path / "a" / name).read_text() == (tmp_path / "b" / name).read_text()