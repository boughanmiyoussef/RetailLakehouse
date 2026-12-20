-- Rule: the fact table must have exactly the same row count and total price as silver.
-- If a join drops or duplicates rows, the numbers differ and this test fails.
select
    f.n as fact_rows, s.n as silver_rows,
    f.total as fact_total, s.total as silver_total
from
    (select count(*) as n, sum(price) as total from {{ ref('fct_order_items') }})   as f,
    (select count(*) as n, sum(price) as total from {{ ref('silver_order_items') }}) as s
where f.n <> s.n or f.total <> s.total