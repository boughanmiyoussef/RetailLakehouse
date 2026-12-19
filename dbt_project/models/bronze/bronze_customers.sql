-- Bronze: raw customers, untouched (all columns as text), plus audit columns.
select
    *,
    current_timestamp as _loaded_at,
    'raw.customers'        as _source
from {{ source('raw', 'customers') }}
