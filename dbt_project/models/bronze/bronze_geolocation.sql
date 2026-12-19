-- Bronze: raw geolocation, untouched (all columns as text), plus audit columns.
select
    *,
    current_timestamp as _loaded_at,
    'raw.geolocation'        as _source
from {{ source('raw', 'geolocation') }}
