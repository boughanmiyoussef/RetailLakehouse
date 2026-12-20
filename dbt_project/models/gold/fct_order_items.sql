-- Gold fact table: one row per ORDER LINE (the grain).
-- Use it for revenue by product category, seller or customer.
-- is_revenue is false for canceled/unavailable orders; they stay in the table
-- so nothing is silently dropped, and dashboards choose what to include.
select
    i.order_id || '-' || cast(i.order_item_id as varchar)   as order_item_key,
    i.order_id,
    i.order_item_id,
    c.customer_unique_id,
    i.product_id,
    i.seller_id,
    cast(o.purchase_ts as date)                              as order_date,
    o.order_status,
    o.order_status not in ('canceled', 'unavailable')        as is_revenue,
    i.price,
    i.freight_value,
    i.total_value
from {{ ref('silver_order_items') }} as i
join {{ ref('silver_orders') }}      as o using (order_id)
join {{ ref('silver_customers') }}   as c on o.customer_id = c.customer_id