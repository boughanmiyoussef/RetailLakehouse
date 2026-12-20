-- Silver: reviews, exact duplicates removed.
-- We deduplicate on (review_id, order_id), NOT on review_id alone, because the same
-- review_id can legitimately appear on different orders. We keep the latest answer.
with ranked as (
    select
        *,
        row_number() over (
            partition by review_id, order_id
            order by review_answer_timestamp desc
        ) as rn
    from {{ ref('bronze_order_reviews') }}
)

select
    review_id,
    order_id,
    try_cast(review_score as integer)                 as review_score,
    review_comment_title                              as comment_title,
    review_comment_message                            as comment_message,
    try_cast(review_creation_date as timestamp)       as created_ts,
    try_cast(review_answer_timestamp as timestamp)    as answered_ts
from ranked
where rn = 1
