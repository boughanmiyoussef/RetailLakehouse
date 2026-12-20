-- Gold fact table: one row per ORDER (the grain).
-- Holds order-level measures: payment, review score, delivery performance.
-- Items, payments and reviews are summed PER ORDER before joining, so the join
-- cannot multiply rows (fan-out) and double-count money.
with items as (
    select
        order_id,
        count(*)            as n_items,
        sum(price)          as items_value,
        sum(freight_value)  as freight_value
    from {{ ref('silver_order_items') }}
    group by 1
),

payments as (
    select order_id, sum(payment_value) as payment_value
    from {{ ref('silver_order_payments') }}
    group by 1
),

reviews as (
    -- An order can have more than one review, so we average its scores.
    select order_id, avg(review_score) as review_score
    from {{ ref('silver_order_reviews') }}
    group by 1
)

select
    o.order_id,
    c.customer_unique_id,
    cast(o.purchase_ts as date)                          as order_date,
    o.order_status,
    o.order_status not in ('canceled', 'unavailable')    as is_revenue,
    coalesce(i.n_items, 0)                               as n_items,
    i.items_value,
    i.freight_value,
    p.payment_value,
    r.review_score,
    o.delivery_days,
    o.delivery_delay_days,
    o.is_late
from {{ ref('silver_orders') }}    as o
join {{ ref('silver_customers') }} as c on o.customer_id = c.customer_id
left join items    as i on o.order_id = i.order_id
left join payments as p on o.order_id = p.order_id
left join reviews  as r on o.order_id = r.order_id