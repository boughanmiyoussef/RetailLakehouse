-- Gold dimension: one row per seller.
select
    seller_id,
    zip_code_prefix,
    city,
    state
from {{ ref('silver_sellers') }}