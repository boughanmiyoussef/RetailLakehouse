"""Central configuration for RetailLakehouse.

All paths and tunable numbers live here. Other modules do:

    from retail_lakehouse.config import settings
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

# python-dotenv reads key=value lines from a .env file and puts them
# into the process environment (os.environ).
from dotenv import load_dotenv

# This file is  <root>/src/retail_lakehouse/config.py
#   parents[0] = retail_lakehouse, parents[1] = src, parents[2] = <root>
PROJECT_ROOT: Path = Path(__file__).resolve().parents[2]

# Load <root>/.env if it exists. If it doesn't, we simply use the defaults below.
load_dotenv(PROJECT_ROOT / ".env")


def _resolve(path_str: str) -> Path:
    """Turn a path from the environment into an absolute path.

    Relative paths (like 'data/raw') are interpreted from the project root, so
    the code works no matter which folder you launch it from.
    """
    path = Path(path_str)
    return path if path.is_absolute() else PROJECT_ROOT / path


@dataclass(frozen=True)
class Settings:
    """Immutable bundle of settings (frozen=True forbids accidental changes)."""

    duckdb_path: Path
    raw_data_dir: Path
    n_customers: int
    n_products: int
    n_orders: int
    random_seed: int


def load_settings() -> Settings:
    """Build a Settings object from environment variables, with safe defaults."""
    return Settings(
        duckdb_path=_resolve(os.getenv("DUCKDB_PATH", "data/retail.duckdb")),
        raw_data_dir=_resolve(os.getenv("RAW_DATA_DIR", "data/raw")),
        n_customers=int(os.getenv("N_CUSTOMERS", "2000")),
        n_products=int(os.getenv("N_PRODUCTS", "200")),
        n_orders=int(os.getenv("N_ORDERS", "20000")),
        random_seed=int(os.getenv("RANDOM_SEED", "42")),
    )


# A ready-to-use instance. Importing this gives you the configuration.
settings: Settings = load_settings()