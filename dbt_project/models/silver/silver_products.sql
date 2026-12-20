-- Silver: products with English category names and typed numbers.
-- The source columns "product_name_lenght" / "product_description_lenght" contain a typo,
-- so we rename them. Missing categories become 'unknown'; categories without an English
-- translation keep their Portuguese name.
select
    p.product_id,
    coalesce(t.product_category_name_english, p.product_category_name, 'unknown') as category,
    p.product_category_name                              as category_pt,
    try_cast(p.product_name_lenght as integer)           as name_length,
    try_cast(p.product_description_lenght as integer)    as description_length,
    try_cast(p.product_photos_qty as integer)            as photos_qty,
    try_cast(p.product_weight_g as double)               as weight_g,
    try_cast(p.product_length_cm as double)              as length_cm,
    try_cast(p.product_height_cm as double)              as height_cm,
    try_cast(p.product_width_cm as double)               as width_cm
from {{ ref('bronze_products') }} as p
left join {{ ref('bronze_category_translation') }} as t
    on p.product_category_name = t.product_category_name
