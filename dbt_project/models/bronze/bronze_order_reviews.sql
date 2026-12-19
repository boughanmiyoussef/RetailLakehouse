-- Bronze: raw order_reviews, untouched (all columns as text), plus audit columns.
select
    *,
    current_timestamp as _loaded_at,
    'raw.order_reviews'        as _source
from {{ source('raw', 'order_reviews') }}
