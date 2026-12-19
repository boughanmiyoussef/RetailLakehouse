-- Bronze: raw order_items, untouched (all columns as text), plus audit columns.
select
    *,
    current_timestamp as _loaded_at,
    'raw.order_items'        as _source
from {{ source('raw', 'order_items') }}
