"""Tests for the central configuration module."""

from retail_lakehouse.config import PROJECT_ROOT, load_settings


def test_project_root_contains_pyproject():
    # If our "parents[2]" logic is right, pyproject.toml sits in the root.
    assert (PROJECT_ROOT / "pyproject.toml").exists()


def test_paths_are_absolute():
    s = load_settings()
    assert s.duckdb_path.is_absolute()
    assert s.raw_data_dir.is_absolute()


def test_env_override(monkeypatch):
    # monkeypatch temporarily sets an environment variable for this test only.
    monkeypatch.setenv("N_CUSTOMERS", "5")
    assert load_settings().n_customers == 5


def test_sizes_are_positive():
    s = load_settings()
    assert s.n_customers > 0 and s.n_products > 0 and s.n_orders > 0
