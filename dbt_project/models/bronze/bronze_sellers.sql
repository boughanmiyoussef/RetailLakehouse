-- Bronze: raw sellers, untouched (all columns as text), plus audit columns.
select
    *,
    current_timestamp as _loaded_at,
    'raw.sellers'        as _source
from {{ source('raw', 'sellers') }}
