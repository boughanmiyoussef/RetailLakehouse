-- Bronze: raw orders, untouched (all columns as text), plus audit columns.
select
    *,
    current_timestamp as _loaded_at,
    'raw.orders'        as _source
from {{ source('raw', 'orders') }}
