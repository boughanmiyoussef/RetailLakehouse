-- Gold dimension: ONE row per real person (customer_unique_id).
-- In Olist, customer_id is unique per ORDER, so the same person has several
-- customer_ids. We keep the location from their most recent order.
with orders_per_customer as (
    select
        c.customer_unique_id,
        c.zip_code_prefix,
        c.city,
        c.state,
        o.purchase_ts,
        row_number() over (
            partition by c.customer_unique_id
            order by o.purchase_ts desc
        )                                                   as rn,
        count(*) over (partition by c.customer_unique_id)   as n_orders,
        min(o.purchase_ts) over (partition by c.customer_unique_id) as first_order_ts
    from {{ ref('silver_customers') }} as c
    join {{ ref('silver_orders') }}    as o using (customer_id)
)

select
    customer_unique_id,
    zip_code_prefix,
    city,
    state,
    n_orders,
    cast(first_order_ts as date) as first_order_date
from orders_per_customer
where rn = 1