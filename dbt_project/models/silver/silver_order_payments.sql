-- Silver: payments. An order can have several payment rows (installments, vouchers).
select
    order_id,
    try_cast(payment_sequential as integer)       as payment_sequential,
    payment_type,
    try_cast(payment_installments as integer)    as payment_installments,
    try_cast(payment_value as decimal(10, 2))    as payment_value
from {{ ref('bronze_order_payments') }}
