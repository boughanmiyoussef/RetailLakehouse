"""Tiny fake Olist dataset (9 CSV files with the real column names).

Why it exists: the real Olist data cannot be committed (license, size), but CI
needs *some* data to prove that the whole pipeline works. This module creates a
small, consistent, seeded dataset with the same files and columns as the real one.

Run it with:   python -m retail_lakehouse.sample_data data/external/olist_sample
"""

from __future__ import annotations

import csv
import random
import sys
from datetime import datetime, timedelta
from pathlib import Path

SEED = 42
N_PEOPLE = 60
N_SELLERS = 8
N_PRODUCTS = 25
N_ORDERS = 120

STATES = ["SP", "RJ", "MG", "RS", "BA"]
CITIES = ["sao paulo", "rio de janeiro", "belo horizonte", "porto alegre", "salvador"]
ZIPS = ["01046", "20000", "30100", "90010", "40020"]

CATEGORIES = {
    "beleza_saude": "health_beauty",
    "esporte_lazer": "sports_leisure",
    "informatica_acessorios": "computers_accessories",
    "brinquedos": "toys",
}


def ts(value: datetime | None) -> str:
    """Format a datetime like Olist does, or an empty string when missing."""
    return "" if value is None else value.strftime("%Y-%m-%d %H:%M:%S")


def write_csv(folder: Path, name: str, header: list[str], rows: list[list]) -> None:
    """Write one CSV file with every value quoted, like the real Olist files."""
    with open(folder / name, "w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle, quoting=csv.QUOTE_ALL)
        writer.writerow(header)
        writer.writerows(rows)


def generate_sample(folder: Path, seed: int = SEED) -> None:
    """Create all 9 Olist CSV files inside `folder` (same seed = same data)."""
    rng = random.Random(seed)
    folder.mkdir(parents=True, exist_ok=True)
    people = [f"person_{n:03d}" for n in range(1, N_PEOPLE + 1)]

    customers = []
    for i in range(1, N_ORDERS + 1):
        place = rng.randrange(len(STATES))
        customers.append(
            [f"cust_{i:04d}", rng.choice(people), ZIPS[place], CITIES[place], STATES[place]]
        )

    sellers = []
    for n in range(1, N_SELLERS + 1):
        place = rng.randrange(len(STATES))
        sellers.append([f"seller_{n:03d}", ZIPS[place], CITIES[place], STATES[place]])

    products = []
    for n in range(1, N_PRODUCTS + 1):
        category = "" if n % 10 == 0 else rng.choice(list(CATEGORIES))
        products.append(
            [
                f"prod_{n:03d}", category, rng.randint(20, 60), rng.randint(100, 900),
                rng.randint(1, 5), rng.randint(100, 5000), rng.randint(10, 60),
                rng.randint(5, 40), rng.randint(10, 50),
            ]
        )

    geolocation = []
    for zip_code, city, state in zip(ZIPS, CITIES, STATES, strict=True):
        for _ in range(3):
            lat = -23.0 + rng.uniform(-1, 1)
            lng = -46.0 + rng.uniform(-1, 1)
            geolocation.append([zip_code, f"{lat:.6f}", f"{lng:.6f}", city, state])

    orders, items, payments, reviews = [], [], [], []
    for i in range(1, N_ORDERS + 1):
        order_id = f"order_{i:04d}"
        purchase = datetime(2017, 1, 1) + timedelta(
            days=rng.randint(0, 364), hours=rng.randint(0, 23), minutes=rng.randint(0, 59)
        )
        status = rng.choices(["delivered", "shipped", "canceled"], weights=[85, 10, 5])[0]
        delivered = None
        if status == "delivered":
            delivered = purchase + timedelta(days=rng.randint(4, 25))
        orders.append(
            [
                order_id, f"cust_{i:04d}", status, ts(purchase),
                ts(purchase + timedelta(hours=1)), ts(purchase + timedelta(days=2)),
                ts(delivered), ts(purchase + timedelta(days=20)),
            ]
        )

        total = 0.0
        for line in range(1, rng.randint(1, 3) + 1):
            price = round(rng.uniform(5, 200), 2)
            freight = round(rng.uniform(2, 30), 2)
            total += price + freight
            items.append(
                [
                    order_id, line, f"prod_{rng.randint(1, N_PRODUCTS):03d}",
                    f"seller_{rng.randint(1, N_SELLERS):03d}",
                    ts(purchase + timedelta(days=3)), price, freight,
                ]
            )

        payments.append(
            [
                order_id, 1, rng.choice(["credit_card", "boleto", "voucher"]),
                rng.randint(1, 6), round(total, 2),
            ]
        )
        reviews.append(
            [
                f"review_{i:04d}", order_id, rng.randint(1, 5), "", "",
                ts(purchase + timedelta(days=6)), ts(purchase + timedelta(days=7)),
            ]
        )

    write_csv(
        folder, "olist_customers_dataset.csv",
        ["customer_id", "customer_unique_id", "customer_zip_code_prefix",
         "customer_city", "customer_state"],
        customers,
    )
    write_csv(
        folder, "olist_geolocation_dataset.csv",
        ["geolocation_zip_code_prefix", "geolocation_lat", "geolocation_lng",
         "geolocation_city", "geolocation_state"],
        geolocation,
    )
    write_csv(
        folder, "olist_order_items_dataset.csv",
        ["order_id", "order_item_id", "product_id", "seller_id",
         "shipping_limit_date", "price", "freight_value"],
        items,
    )
    write_csv(
        folder, "olist_order_payments_dataset.csv",
        ["order_id", "payment_sequential", "payment_type",
         "payment_installments", "payment_value"],
        payments,
    )
    write_csv(
        folder, "olist_order_reviews_dataset.csv",
        ["review_id", "order_id", "review_score", "review_comment_title",
         "review_comment_message", "review_creation_date", "review_answer_timestamp"],
        reviews,
    )
    write_csv(
        folder, "olist_orders_dataset.csv",
        ["order_id", "customer_id", "order_status", "order_purchase_timestamp",
         "order_approved_at", "order_delivered_carrier_date",
         "order_delivered_customer_date", "order_estimated_delivery_date"],
        orders,
    )
    write_csv(
        folder, "olist_products_dataset.csv",
        ["product_id", "product_category_name", "product_name_lenght",
         "product_description_lenght", "product_photos_qty", "product_weight_g",
         "product_length_cm", "product_height_cm", "product_width_cm"],
        products,
    )
    write_csv(
        folder, "olist_sellers_dataset.csv",
        ["seller_id", "seller_zip_code_prefix", "seller_city", "seller_state"],
        sellers,
    )
    write_csv(
        folder, "product_category_name_translation.csv",
        ["product_category_name", "product_category_name_english"],
        [[pt, en] for pt, en in CATEGORIES.items()],
    )


def main() -> None:
    """Command-line entry point: write the sample dataset and say where."""
    folder = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("data/external/olist_sample")
    generate_sample(folder)
    print(f"Sample Olist dataset written to {folder}")


if __name__ == "__main__":
    main()