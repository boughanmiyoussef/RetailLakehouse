# RetailLakehouse: End-to-End Lakehouse Analytics Platform on Real E-Commerce Data

![CI](https://github.com/boughanmiyoussef/RetailLakehouse/actions/workflows/ci.yml/badge.svg)
![Python](https://img.shields.io/badge/python-3.12-blue)
![DuckDB](https://img.shields.io/badge/DuckDB-engine-yellow)
![DuckLake](https://img.shields.io/badge/DuckLake-lakehouse-teal)
![dbt](https://img.shields.io/badge/dbt-medallion-orange)
![Streamlit](https://img.shields.io/badge/Streamlit-dashboard-red)
![License](https://img.shields.io/badge/license-MIT-green)

## 📌 Project Overview

**Live demo:** [retaillakehouse.onrender.com](https://retaillakehouse.onrender.com)
*(free tier: the first load after a quiet period can take about a minute while the service wakes up)*

RetailLakehouse is a complete, local, 100% free analytics platform built on the real **Olist Brazilian e-commerce dataset** (about 100,000 orders, 2016-2018). It loads 9 raw CSV files into Parquet, transforms them with dbt through a **bronze → silver → gold (medallion)** architecture into a star schema, and stores every layer in a **DuckLake lakehouse**: open Parquet files plus a metadata catalog that records every snapshot, which enables time travel. Every layer is validated by automated tests, and the results are served in an interactive Streamlit dashboard.

The project was engineered for **resource-constrained hardware** (8 GB RAM, dual-core CPU, no GPU) and uses no cloud account and no paid service. It covers the full data lifecycle: ingestion, cleaning, modeling, lakehouse storage, testing, automation (CI), visualization, and deployment.

![Sales tab](docs/dashboard_sales.png)
![Delivery tab](docs/dashboard_delivery.png)

### Headline finding

Late deliveries are expensive: orders delivered after the promised date average **2.27 / 5** in review score, against **4.29 / 5** for on-time orders.

## 🚀 Key Features

- **Real data, real problems:** the pipeline handles genuine data issues found in Olist (see the table below), not artificial ones.
- **Lakehouse storage with DuckLake:** bronze, silver and gold tables are stored as Parquet files tracked by a metadata catalog, with snapshots and time travel.
- **Medallion architecture:** raw data is preserved in bronze, cleaned and typed in silver, and modeled as a star schema in gold.
- **Two fact tables at the right grain:** one row per order line for revenue analysis, and one row per order for payment, review and delivery metrics.
- **Layered data quality:** 68 dbt tests (generic and custom), including reconciliation tests that prove the fact tables match silver exactly.
- **CI on every push:** lint, unit tests and the full dbt pipeline run on GitHub Actions using a small synthetic sample, so no real data is needed in the repository.
- **Interactive dashboard:** KPIs, filters, and two tabs (Sales, Delivery and satisfaction) served through a read-only connection to the lake.
- **Live demo on a free tier:** a small anonymous snapshot of the gold layer (no identifiers) lets the dashboard run on Render without the real dataset.

## 🏗 Architecture & Design

```mermaid
flowchart LR
    A[Olist CSV files<br/>9 files] -->|ingest.py| B[(Raw Parquet<br/>data/raw)]
    B -->|dbt| C[Bronze<br/>raw text + audit columns]
    C --> D[Silver<br/>typed, cleaned, deduplicated]
    D --> E[Gold<br/>star schema]
    E --> F[Streamlit dashboard<br/>local, reads the lake]
    E -->|snapshot.py| G[(demo_data<br/>anonymous snapshot)]
    G --> H[Streamlit dashboard<br/>live demo on Render]
    subgraph DuckLake lakehouse
        C
        D
        E
    end
```

### Layers

| Layer | Content | Key work |
|---|---|---|
| **Raw** | 9 Parquet files, one per CSV | Every column kept as text, so nothing is changed or lost (zip codes keep leading zeros) |
| **Bronze** | Raw tables plus `_loaded_at` and `_source` | No cleaning |
| **Silver** | 8 cleaned, typed tables | `try_cast` typing, normalized text, English categories, review deduplication, delivery metrics |
| **Gold** | `dim_customers`, `dim_products`, `dim_sellers`, `dim_date`, `fct_order_items`, `fct_orders` | Star schema ready for analysis |

All three dbt layers are stored in the DuckLake catalog `lake`.

### Star schema

```text
              dim_customers      dim_sellers
                    \               /
 dim_date ------ fct_order_items ------ dim_products

 fct_orders  (one row per order: payment, review score, delivery)
```

### Real data problems found and handled

| Finding in the real data | How it is handled |
|---|---|
| 814 `review_id` values appear on more than one order (99,224 rows, 98,410 distinct ids) | Silver deduplicates on `(review_id, order_id)`. Deduplicating on `review_id` alone would delete real reviews |
| `customer_id` is unique per *order*, not per person | `dim_customers` is built on `customer_unique_id` |
| Geolocation has 1,000,163 rows with repeated zip prefixes | Reduced to one row per prefix (19,015 rows) with averaged coordinates |
| 2,965 orders have no delivery date (not delivered) | Delivery fields stay `NULL`, and metrics ignore them |
| 610 products have no category | Labeled `unknown` |
| Category names are in Portuguese | Joined with the translation table to get English names |
| Column typos (`product_name_lenght`) | Renamed in silver |
| Zip codes with leading zeros | Stored as text |

## 🏞 Lakehouse Layer (DuckLake)

[DuckLake](https://ducklake.select) is an open lakehouse table format built into DuckDB. Table data is stored as **Parquet files** (`data/lake/`), while a **metadata catalog** (`data/lakehouse.ducklake`) records every change as a snapshot. dbt writes the whole medallion into it through the dbt-duckdb adapter:

```yaml
# dbt_project/profiles.yml
extensions:
  - ducklake
attach:
  - path: "ducklake:data/lakehouse.ducklake"
    alias: lake
    options:
      data_path: data/lake/
```

Every `dbt run` creates new snapshots, so any table can be queried **as of an earlier version** (time travel):

```sql
select count(*) from lake.gold.fct_orders at (version => 69);
```

`scripts/lake_demo.py` lists the schemas and snapshots and counts the rows of `fct_orders` at each of the latest versions. Example output after two full `dbt run`s:

```text
schemas in the lake: ['bronze', 'gold', 'silver']
snapshots: 73
  v69 (11:53:38): 99,441 rows in fct_orders
  v70 (11:53:38): 99,441 rows in fct_orders
  v71 (11:53:38): 99,441 rows in fct_orders
  v72 (11:53:38): 99,441 rows in fct_orders
```

The dashboard attaches the lake **read-only**, so it can never modify the data.

## 🧰 Tech Stack

| Purpose | Tool |
|---|---|
| Language | Python 3.12, SQL |
| Ingestion | DuckDB (CSV to Parquet) |
| Query engine | DuckDB |
| Lakehouse table format | DuckLake (Parquet files + metadata catalog) |
| Transformation and tests | dbt-core, dbt-duckdb |
| Dashboard | Streamlit, Plotly |
| Code quality | pytest, ruff |
| Automation | GitHub Actions |
| Deployment | Render (free tier) |

## 📦 Data

This project uses the **Brazilian E-Commerce Public Dataset by Olist** (Kaggle, `olistbr/brazilian-ecommerce`), released under **CC BY-NC-SA 4.0**. It contains anonymized orders, items, payments, reviews, products and sellers.

- The full dataset is **not included** in this repository. Download it from Kaggle (a free account is required).
- The repository contains only a small anonymous snapshot (`demo_data/`) with the columns the dashboard charts use and no order, customer, product or seller identifiers. It is shared under the same license (see `demo_data/DATA_LICENSE.md`).
- Credit: Olist, for releasing the dataset.
- Use is non-commercial, in line with the license.

## 🛠 System Requirements & Setup

### Prerequisites

- Python 3.10+ (developed and tested on 3.12)
- Git
- Linux, macOS, or Windows (WSL recommended)
- About 1 GB of free RAM
- Internet access on the first run, so DuckDB can download the DuckLake extension once

### Installation

```bash
git clone https://github.com/boughanmiyoussef/RetailLakehouse.git
cd RetailLakehouse

python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
pip install -e .

cp .env.example .env
```

## 🏃 Usage Guide

Run every command from the repository root, because the lake paths are relative.

### 1. Download the dataset

Download the dataset from Kaggle and unzip the 9 CSV files into `data/external/olist/`:

```text
data/external/olist/
├── olist_customers_dataset.csv
├── olist_geolocation_dataset.csv
├── olist_order_items_dataset.csv
├── olist_order_payments_dataset.csv
├── olist_order_reviews_dataset.csv
├── olist_orders_dataset.csv
├── olist_products_dataset.csv
├── olist_sellers_dataset.csv
└── product_category_name_translation.csv
```

### 2. Run the pipeline

```bash
python -m retail_lakehouse.ingest
dbt run  --project-dir dbt_project --profiles-dir dbt_project
dbt test --project-dir dbt_project --profiles-dir dbt_project
```

Always run `dbt run` before `dbt test`. The tests read the tables that `run` builds. The lakehouse files (`data/lakehouse.ducklake` and `data/lake/`) are generated and git-ignored.

### 3. Explore the lakehouse

```bash
python scripts/lake_demo.py
```

### 4. Launch the dashboard

```bash
streamlit run app/dashboard.py
```

Open the local URL that Streamlit prints (usually `http://localhost:8501`). The dashboard reads the lake when it exists. If no lake is found, it falls back to the snapshot in `demo_data/` and shows a "Demo mode" banner.

### 5. Try it without downloading the real data

A small synthetic sample with the same files and columns is included for testing:

```bash
python -m retail_lakehouse.sample_data data/external/olist_sample
OLIST_DIR=data/external/olist_sample python -m retail_lakehouse.ingest
dbt run  --project-dir dbt_project --profiles-dir dbt_project
dbt test --project-dir dbt_project --profiles-dir dbt_project
```

### 6. Regenerate the demo snapshot

After rebuilding the lake, export a fresh anonymous snapshot:

```bash
python -m retail_lakehouse.snapshot
```

### 7. Developer commands

```bash
pytest            # 15 unit tests
ruff check .      # style and bug checks
```

### 8. Configuration (`.env`)

| Variable | Default | Description |
|---|---|---|
| `RAW_DATA_DIR` | `data/raw` | Where Parquet files are written |
| `OLIST_DIR` | `data/external/olist` | Where the downloaded CSV files are |

The lake location is set in `dbt_project/profiles.yml`.

## 📊 Results & Metrics

### Raw tables loaded

| Table | Rows |
|---|---|
| customers | 99,441 |
| geolocation | 1,000,163 |
| order_items | 112,650 |
| order_payments | 103,886 |
| order_reviews | 99,224 |
| orders | 99,441 |
| products | 32,951 |
| sellers | 3,095 |
| category_translation | 71 |

### Pipeline verification

| Check | Result |
|---|---|
| dbt models built | 23 (9 bronze, 8 silver, 6 gold), all stored in the lake |
| dbt data tests | 68 passing |
| Python unit tests | 15 passing |
| Lake snapshots after two full runs | 73 |
| Geolocation reduction | 1,000,163 → 19,015 rows |
| Reviews kept after deduplication | 99,224 of 99,224 |

### Business results

Revenue means item prices (freight excluded) of orders that were not canceled or unavailable.

| Metric | Value |
|---|---|
| Total revenue | R$ 13,494,401 |
| Customers with more than one order | 2,997 |
| Late deliveries (of delivered orders) | 6.8% |
| Average delivery time | 12.5 days |
| Average review score, on-time orders | 4.29 / 5 (89,941 orders) |
| Average review score, late orders | 2.27 / 5 (6,535 orders) |

| Top categories by revenue | Revenue (R$) | Orders |
|---|---|---|
| health_beauty | 1,255,695 | 8,800 |
| watches_gifts | 1,198,185 | 5,604 |
| bed_bath_table | 1,035,964 | 9,399 |
| sports_leisure | 979,741 | 7,673 |
| computers_accessories | 904,322 | 6,654 |

## ✅ Data Quality Strategy

| Type | Examples |
|---|---|
| **Generic dbt tests** | `not_null`, `unique`, `accepted_values`, `relationships` (foreign keys) on every layer |
| **Singular dbt tests** | Reviews unique per `(review_id, order_id)`, no negative prices, delivery never before purchase (warning), fact tables reconcile with silver row counts and totals |
| **Python unit tests** | Ingestion with leading zeros and multi-line text, sample generator, dashboard queries, snapshot export without identifiers |
| **CI gates** | Lint, unit tests, and the full dbt pipeline on every push |

## 🔁 Continuous Integration

Every push runs on GitHub Actions: lint, unit tests, then the entire pipeline (sample data → ingest → `dbt run` → `dbt test`), including the DuckLake lakehouse. The real dataset cannot be committed because of its license and size, so CI uses a small, seeded synthetic dataset with the exact file and column names of the real one. **Real data is used for analysis; synthetic data is used only to test the pipeline.**

## ☁️ Deployment

The live demo runs on **Render's free tier** as a Python web service. The lake and the real CSV files are not published, so the app reads a small anonymous snapshot (`demo_data/`) when no lake is found.

| Setting | Value |
|---|---|
| Build command | `pip install -r app/requirements.txt` |
| Start command | `streamlit run app/dashboard.py --server.port $PORT --server.address 0.0.0.0 --server.headless true` |
| Python | Render default at deploy time (3.14); developed and tested on 3.12 |
| Dependencies | `app/requirements.txt` (5 packages, pinned), separate from the development requirements |

The free tier spins the service down after 15 idle minutes, so the first request after a quiet period takes about a minute.

## 📁 Repository Structure

```text
RetailLakehouse/
├── .github/workflows/ci.yml     # CI pipeline
├── app/
│   ├── dashboard.py             # Streamlit dashboard (UI only)
│   └── requirements.txt         # Light dependencies for the deployed app
├── data/                        # Downloaded data, raw Parquet and the lake (git-ignored)
├── demo_data/                   # Anonymous snapshot for the live demo
├── dbt_project/
│   ├── dbt_project.yml          # dbt configuration (all layers go to the lake)
│   ├── profiles.yml             # DuckDB connection + DuckLake attachment
│   ├── macros/                  # Custom schema naming (bronze/silver/gold)
│   ├── models/
│   │   ├── bronze/              # Raw layer + sources
│   │   ├── silver/              # Cleaned layer
│   │   └── gold/                # Star schema
│   └── tests/                   # Singular data tests
├── docs/                        # Screenshots
├── scripts/
│   └── lake_demo.py             # Snapshots and time travel on the lake
├── src/retail_lakehouse/
│   ├── config.py                # Central settings (.env aware)
│   ├── ingest.py                # CSV to Parquet
│   ├── queries.py               # Read-only SQL on the lake for the dashboard
│   ├── sample_data.py           # Synthetic Olist-shaped sample for CI
│   └── snapshot.py              # Anonymous snapshot export and loader
├── tests/                       # pytest unit tests
├── .env.example                 # Safe configuration template
├── LICENSE                      # MIT license (code)
├── pyproject.toml               # Package and tool configuration
├── requirements.txt             # Libraries chosen
├── requirements-dev.txt         # Development tools
├── requirements.lock.txt        # Exact versions used in CI
└── order.txt                    # Build notes: commands, files, decisions
```

## 🧠 Design Decisions

- **DuckDB as the engine, DuckLake as the table format:** no server to run, very light on RAM, and the data stays in open Parquet files with snapshot history.
- **All columns stay text in raw and bronze:** the raw layer never alters data. Types are applied in silver with `try_cast`, so one bad value becomes `NULL` instead of crashing the build.
- **Two fact tables:** payments and reviews live at the order grain. Aggregating them per order before joining prevents row multiplication and double-counted money.
- **`is_revenue` flag:** canceled and unavailable orders stay in the facts, and the dashboard decides whether to include them.
- **Reconciliation tests:** the fact tables must match silver row counts and totals exactly.
- **Real data for analysis, synthetic data for CI:** tests never depend on a download, and results never come from fake data.
- **Anonymous snapshot for the live demo:** only the columns the charts use are exported, with all identifiers removed, so the public app needs neither the full dataset nor the lake.
- **dbt flags after the subcommand:** `dbt run --project-dir ...` works across dbt versions.
- **SQL in `src/`, not in the UI file:** the logic stays testable and reusable.
- **Read-only lake connection** in the dashboard.

## ⚠️ Limitations

- Olist is a **2016-2018 sample from one Brazilian marketplace**, anonymized, so results describe that dataset and not retail in general.
- It runs on **one machine** at a scale of about 100,000 orders. It demonstrates design and engineering practices, not big-data scale.
- **DuckLake is newer and less widespread than Apache Iceberg or Delta Lake**, so fewer external tools can read it. The metadata catalog is a local DuckDB file, which suits one user. Several users would need a shared catalog database.
- Revenue excludes freight and ignores currency effects and inflation.
- The live demo runs on a free tier, so it sleeps when idle, and it shows a snapshot rather than the lake.

## 📄 License

Code: MIT License. Data: Olist dataset under CC BY-NC-SA 4.0. The full dataset is not redistributed, and the anonymous snapshot in `demo_data/` is shared under the same license.

## 👤 Author

**Youssef Boughanmi**

- Email: yussefboughanmy@gmail.com
- Phone: +216 26 068 101
- LinkedIn: [linkedin.com/in/youssef-boughanmi-4990222a0](https://linkedin.com/in/youssef-boughanmi-4990222a0)
- GitHub: [github.com/boughanmiyoussef](https://github.com/boughanmiyoussef)
- Portfolio: [boughanmiyoussef.github.io](https://boughanmiyoussef.github.io)