-- Silver: orders with real timestamps and delivery metrics.
-- Orders that were never delivered keep NULL delivery fields (that is the truth).
with typed as (
    select
        order_id,
        customer_id,
        order_status,
        try_cast(order_purchase_timestamp as timestamp)        as purchase_ts,
        try_cast(order_approved_at as timestamp)               as approved_ts,
        try_cast(order_delivered_carrier_date as timestamp)    as carrier_ts,
        try_cast(order_delivered_customer_date as timestamp)   as delivered_ts,
        try_cast(order_estimated_delivery_date as timestamp)   as estimated_delivery_ts
    from {{ ref('bronze_orders') }}
)

select
    *,
    -- Days from purchase to delivery (NULL if not delivered).
    date_diff('day', purchase_ts, delivered_ts) as delivery_days,
    -- Positive = delivered after the promised date, negative = early.
    date_diff('day', cast(estimated_delivery_ts as date), cast(delivered_ts as date)) as delivery_delay_days,
    -- NULL when not delivered, otherwise true/false.
    case
        when delivered_ts is null then null
        else cast(delivered_ts as date) > cast(estimated_delivery_ts as date)
    end as is_late
from typed
