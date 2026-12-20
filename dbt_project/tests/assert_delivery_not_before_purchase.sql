{{ config(severity='warn') }}
-- Rule: an order cannot be delivered before it was purchased.
-- Severity is "warn": real data may contain a few violations, which we report
-- without blocking the build.
select order_id, purchase_ts, delivered_ts
from {{ ref('silver_orders') }}
where delivered_ts < purchase_ts