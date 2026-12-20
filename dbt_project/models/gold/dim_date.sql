-- Gold dimension: one row per calendar day, covering the whole Olist period.
-- generate_series builds the list of dates; no source table is needed.
with days as (
    select cast(d as date) as date_day
    from generate_series(date '2016-01-01', date '2018-12-31', interval 1 day) as t(d)
)

select
    date_day,
    extract(year from date_day)        as year,
    extract(quarter from date_day)     as quarter,
    extract(month from date_day)       as month,
    strftime(date_day, '%B')           as month_name,
    extract(isodow from date_day)      as iso_weekday,    -- 1 = Monday ... 7 = Sunday
    strftime(date_day, '%A')           as weekday_name,
    extract(isodow from date_day) >= 6 as is_weekend
from days