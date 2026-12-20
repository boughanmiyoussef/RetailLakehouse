-- Rule: prices and freight can never be negative.
select order_id, order_item_id, price, freight_value
from {{ ref('silver_order_items') }}
where price < 0 or freight_value < 0