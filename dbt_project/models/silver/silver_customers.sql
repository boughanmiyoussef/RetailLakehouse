-- Silver: customers. Text is normalized; zip prefix stays TEXT to keep leading zeros.
-- Note: customer_id is unique PER ORDER; customer_unique_id identifies the real person.
select
    customer_id,
    customer_unique_id,
    customer_zip_code_prefix       as zip_code_prefix,
    lower(trim(customer_city))     as city,
    upper(trim(customer_state))    as state
from {{ ref('bronze_customers') }}
