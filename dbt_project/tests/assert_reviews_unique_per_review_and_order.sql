-- Rule: after deduplication, each (review_id, order_id) pair appears once.
-- Any row returned here is a violation.
select review_id, order_id, count(*) as n
from {{ ref('silver_order_reviews') }}
group by 1, 2
having count(*) > 1