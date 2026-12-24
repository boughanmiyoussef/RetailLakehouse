"""RetailLakehouse dashboard (Streamlit), built on the gold layer.

Run with:   streamlit run app/dashboard.py

Locally it reads the full DuckDB warehouse. When no warehouse exists (for example on
Streamlit Community Cloud) it falls back to a small anonymous snapshot in demo_data/.
"""

import sys
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from retail_lakehouse.queries import load_items, load_orders  # noqa: E402
from retail_lakehouse.snapshot import load_items_snapshot, load_orders_snapshot  # noqa: E402

st.set_page_config(page_title="RetailLakehouse", page_icon="🛒", layout="wide")


@st.cache_data
def get_orders() -> pd.DataFrame:
    return load_orders()


@st.cache_data
def get_items() -> pd.DataFrame:
    return load_items()


@st.cache_data
def get_orders_demo() -> pd.DataFrame:
    return load_orders_snapshot()


@st.cache_data
def get_items_demo() -> pd.DataFrame:
    return load_items_snapshot()


def fmt(value: float, pattern: str) -> str:
    """Format a number for a KPI card, or 'n/a' if it is missing."""
    return "n/a" if pd.isna(value) else pattern.format(value)


st.title("🛒 RetailLakehouse")
st.caption(
    "Real e-commerce data (Olist, Brazil, 2016-2018) · DuckDB + dbt · bronze → silver → gold"
)

try:
    orders = get_orders()
    items = get_items()
    demo_mode = False
except FileNotFoundError:
    try:
        orders = get_orders_demo()
        items = get_items_demo()
        demo_mode = True
    except FileNotFoundError as error:
        st.error(f"No data found: {error}")
        st.stop()
except Exception as error:
    st.error(f"Could not load the warehouse: {error}")
    st.stop()

if demo_mode:
    st.info(
        "Demo mode: this app shows an anonymous snapshot of the gold layer "
        "(no order, customer or seller IDs). The full pipeline is in the GitHub repository."
    )

#  sidebar
st.sidebar.header("Filters")

years = sorted(int(y) for y in orders["order_date"].dt.year.unique())
selected_years = st.sidebar.multiselect("Year", years, default=years)

states = sorted(orders["customer_state"].dropna().unique())
selected_states = st.sidebar.multiselect("Customer state", states, default=states)

include_all = st.sidebar.checkbox("Include canceled and unavailable orders", value=False)

# Apply the same filters to both tables.
o = orders[
    orders["order_date"].dt.year.isin(selected_years)
    & orders["customer_state"].isin(selected_states)
]
i = items[
    items["order_date"].dt.year.isin(selected_years)
    & items["customer_state"].isin(selected_states)
]
if not include_all:
    o = o[o["is_revenue"]]
    i = i[i["is_revenue"]]

if o.empty:
    st.warning("No data for these filters.")
    st.stop()

revenue = o["items_value"].sum()
n_orders = len(o)
on_time = 100 - o["is_late"].mean() * 100

c1, c2, c3, c4, c5, c6 = st.columns(6)
c1.metric("Revenue (R$)", fmt(revenue, "{:,.0f}"))
c2.metric("Orders", f"{n_orders:,}")
c3.metric("Avg order value (R$)", fmt(revenue / n_orders, "{:,.2f}"))
c4.metric("Avg review score", fmt(o["review_score"].mean(), "{:.2f} / 5"))
c5.metric("On-time delivery", fmt(on_time, "{:.1f}%"))
c6.metric("Avg delivery time", fmt(o["delivery_days"].mean(), "{:.1f} days"))

tab_sales, tab_delivery = st.tabs(["💰 Sales", "🚚 Delivery & satisfaction"])

with tab_sales:
    left, right = st.columns(2)

    monthly = o.assign(month=o["order_date"].dt.to_period("M").dt.to_timestamp())
    monthly = monthly.groupby("month", as_index=False)["items_value"].sum()
    left.plotly_chart(
        px.line(monthly, x="month", y="items_value", title="Monthly revenue (R$)"),
    )

    by_category = i.groupby("category")["price"].sum().nlargest(10).reset_index()
    fig = px.bar(
        by_category, x="price", y="category", orientation="h",
        title="Top 10 categories by revenue (R$)",
    )
    fig.update_layout(yaxis={"categoryorder": "total ascending"})
    right.plotly_chart(fig)

    # Top 10 customer states by revenue.
    by_state = o.groupby("customer_state")["items_value"].sum().nlargest(10).reset_index()
    left.plotly_chart(
        px.bar(by_state, x="customer_state", y="items_value",
               title="Top 10 customer states by revenue (R$)"),
    )

    # Top 10 seller states by revenue.
    by_seller = i.groupby("seller_state")["price"].sum().nlargest(10).reset_index()
    right.plotly_chart(
        px.bar(by_seller, x="seller_state", y="price",
               title="Top 10 seller states by revenue (R$)"),
    )

with tab_delivery:
    delivered = o.dropna(subset=["is_late"])
    left, right = st.columns(2)

    reviews = delivered.dropna(subset=["review_score"]).copy()
    reviews["delivery"] = reviews["is_late"].map({0.0: "On time", 1.0: "Late"})
    by_delivery = reviews.groupby("delivery", as_index=False)["review_score"].mean()
    left.plotly_chart(
        px.bar(by_delivery, x="delivery", y="review_score",
               title="Average review score: on time vs late", range_y=[0, 5]),
    )

    right.plotly_chart(
        px.histogram(
            delivered[delivered["delivery_days"] <= 60],
            x="delivery_days", nbins=30,
            title="Delivery time distribution (days, capped at 60)",
        ),
    )

    # Late-delivery rate by state (only states with at least 100 delivered orders).
    by_late = delivered.groupby("customer_state").agg(
        late_rate=("is_late", "mean"), n=("is_late", "size")
    )
    by_late = by_late[by_late["n"] >= 100]
    by_late["late_rate"] = by_late["late_rate"] * 100
    by_late = by_late.sort_values("late_rate", ascending=False).head(10).reset_index()
    left.plotly_chart(
        px.bar(by_late, x="customer_state", y="late_rate",
               title="Late-delivery rate by state (%, states with 100+ orders)"),
    )

    by_days = delivered.groupby("customer_state").agg(
        days=("delivery_days", "mean"), n=("is_late", "size")
    )
    by_days = by_days[by_days["n"] >= 100].sort_values("days", ascending=False).head(10)
    right.plotly_chart(
        px.bar(by_days.reset_index(), x="customer_state", y="days",
               title="Slowest states: average delivery time (days)"),
    )

st.divider()
st.caption(
    "Data: Olist Brazilian E-Commerce Public Dataset (Kaggle), licensed CC BY-NC-SA 4.0. "
    "Non-commercial portfolio project."
)