-- Revenue reconciliation: catches dashboard visuals built on the wrong event scope.
-- The classic failure: a KPI card sums price over PURCHASE events while a bar chart
-- sums price over ALL events (views included), producing numbers that cannot be compared.

-- 1. The two totals, side by side
SELECT
    ROUND(SUM(IFF(event_type = 'purchase', price, 0)), 2) AS purchase_only_revenue,
    ROUND(SUM(price), 2)                                  AS all_event_price_total
FROM ECOMMERCE_USER_BEHAVIOUR.CLEANED.EVENTS_CLEAN_FINAL;

-- 2. Per brand: if a chart's values match the left column it is scoped correctly;
--    if they match the right column it is summing browse activity, not revenue.
SELECT
    brand,
    ROUND(SUM(IFF(event_type = 'purchase', price, 0)), 2) AS purchase_revenue,
    ROUND(SUM(price), 2)                                  AS all_event_price
FROM ECOMMERCE_USER_BEHAVIOUR.CLEANED.EVENTS_CLEAN_FINAL
WHERE brand IS NOT NULL
GROUP BY brand
ORDER BY purchase_revenue DESC
LIMIT 20;

-- 3. Same check per category
SELECT
    category_code,
    ROUND(SUM(IFF(event_type = 'purchase', price, 0)), 2) AS purchase_revenue,
    ROUND(SUM(price), 2)                                  AS all_event_price
FROM ECOMMERCE_USER_BEHAVIOUR.CLEANED.EVENTS_CLEAN_FINAL
WHERE category_code IS NOT NULL
GROUP BY category_code
ORDER BY purchase_revenue DESC
LIMIT 20;
