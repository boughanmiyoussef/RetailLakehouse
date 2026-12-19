-- Bronze: raw category_translation, untouched (all columns as text), plus audit columns.
select
    *,
    current_timestamp as _loaded_at,
    'raw.category_translation'        as _source
from {{ source('raw', 'category_translation') }}
