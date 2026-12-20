-- Silver: ONE row per zip prefix. The raw table has ~1M rows with many repeated
-- zip codes, so we average the coordinates and keep the number of raw points.
select
    geolocation_zip_code_prefix                   as zip_code_prefix,
    avg(try_cast(geolocation_lat as double))      as lat,
    avg(try_cast(geolocation_lng as double))      as lng,
    count(*)                                      as n_points
from {{ ref('bronze_geolocation') }}
group by 1
