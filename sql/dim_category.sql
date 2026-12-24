-- dim_category: one row per payment-type category, standing in for "complaint category"
CREATE TABLE dim_category AS
SELECT DISTINCT
    payment_type AS category_id,
    CASE payment_type
        WHEN 1 THEN 'Credit card'
        WHEN 2 THEN 'Cash'
        WHEN 3 THEN 'No charge'
        WHEN 4 THEN 'Dispute'
        WHEN 5 THEN 'Unknown'
        WHEN 6 THEN 'Voided trip'
        ELSE 'Other'
    END AS category_name
FROM loaded;