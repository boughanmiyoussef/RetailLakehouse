-- Bronze: raw products, untouched (all columns as text), plus audit columns.
select
    *,
    current_timestamp as _loaded_at,
    'raw.products'        as _source
from {{ source('raw', 'products') }}
