-- Session-level cart-to-purchase funnel, computed two independent ways.
-- Both queries MUST return the same rate. If they disagree, stop and investigate.
-- Grain: one row per session (user_session). Event-level ratios are NOT valid funnels.

-- Method 1: CTE with conditional aggregation
WITH session_flags AS (
    SELECT
        user_session,
        MAX(IFF(event_type = 'cart', 1, 0))     AS carted,
        MAX(IFF(event_type = 'purchase', 1, 0)) AS purchased
    FROM ECOMMERCE_USER_BEHAVIOUR.CLEANED.EVENTS_CLEAN_FINAL
    GROUP BY user_session
)
SELECT
    SUM(carted)                                              AS sessions_with_cart,
    SUM(IFF(carted = 1 AND purchased = 1, 1, 0))             AS cart_sessions_purchased,
    ROUND(100.0 * SUM(IFF(carted = 1 AND purchased = 1, 1, 0))
          / NULLIF(SUM(carted), 0), 2)                       AS session_cart_to_purchase_pct
FROM session_flags;

-- Method 2: LEFT JOIN of step populations (structurally different, must agree)
WITH cart_sessions AS (
    SELECT DISTINCT user_session
    FROM ECOMMERCE_USER_BEHAVIOUR.CLEANED.EVENTS_CLEAN_FINAL
    WHERE event_type = 'cart'
),
purchase_sessions AS (
    SELECT DISTINCT user_session
    FROM ECOMMERCE_USER_BEHAVIOUR.CLEANED.EVENTS_CLEAN_FINAL
    WHERE event_type = 'purchase'
)
SELECT
    COUNT(*)                                                 AS sessions_with_cart,
    COUNT(p.user_session)                                    AS cart_sessions_purchased,
    ROUND(100.0 * COUNT(p.user_session) / NULLIF(COUNT(*), 0), 2)
                                                             AS session_cart_to_purchase_pct
FROM cart_sessions c
LEFT JOIN purchase_sessions p ON c.user_session = p.user_session;

-- For contrast only: the naive event-level ratio. Do not report this as a funnel.
SELECT
    ROUND(100.0 * COUNT_IF(event_type = 'purchase')
          / NULLIF(COUNT_IF(event_type = 'cart'), 0), 2)     AS event_level_ratio_do_not_ship
FROM ECOMMERCE_USER_BEHAVIOUR.CLEANED.EVENTS_CLEAN_FINAL;
