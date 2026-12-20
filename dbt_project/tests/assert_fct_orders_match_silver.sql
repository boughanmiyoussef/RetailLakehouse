-- Rule: fct_orders must have exactly one row per silver order, and the money
-- must not be multiplied by the joins.
select
    f.n as fact_rows, s.n as silver_rows,
    f.payments as fact_payments, s.payments as silver_payments
from
    (select count(*) as n, sum(payment_value) as payments from {{ ref('fct_orders') }})        as f,
    (select (select count(*) from {{ ref('silver_orders') }}) as n,
            (select sum(payment_value) from {{ ref('silver_order_payments') }}) as payments)   as s
where f.n <> s.n or f.payments <> s.payments