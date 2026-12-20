-- Silver: order lines with typed money columns and a total.
select
    order_id,
    cast(order_item_id as integer)                         as order_item_id,
    product_id,
    seller_id,
    try_cast(shipping_limit_date as timestamp)             as shipping_limit_ts,
    try_cast(price as decimal(10, 2))                      as price,
    try_cast(freight_value as decimal(10, 2))              as freight_value,
    try_cast(price as decimal(10, 2)) + try_cast(freight_value as decimal(10, 2)) as total_value
from {{ ref('bronze_order_items') }}
