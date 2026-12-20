-- Gold dimension: one row per product, with the English category name.
select
    product_id,
    category,
    category_pt,
    photos_qty,
    weight_g,
    length_cm,
    height_cm,
    width_cm
from {{ ref('silver_products') }}