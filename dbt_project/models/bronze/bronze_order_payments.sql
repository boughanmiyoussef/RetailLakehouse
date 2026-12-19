-- Bronze: raw order_payments, untouched (all columns as text), plus audit columns.
select
    *,
    current_timestamp as _loaded_at,
    'raw.order_payments'        as _source
from {{ source('raw', 'order_payments') }}
