-- ============================================================================
-- analysis.sql — credit card default risk analysis
-- ============================================================================

-- Q1. Portfolio headline
SELECT
    COUNT(*)                                                        AS total_customers,
    SUM(defaulted_next_month)                                       AS defaults,
    ROUND(100.0*SUM(defaulted_next_month)/COUNT(*),2)               AS default_rate_pct,
    ROUND(AVG(current_utilization_pct),1)                           AS avg_utilization_pct,
    ROUND(AVG(credit_limit),0)                                      AS avg_credit_limit
FROM customers;

-- Q2. Default rate by utilization band
SELECT
    CASE
        WHEN current_utilization_pct < 30 THEN '0-30%'
        WHEN current_utilization_pct < 60 THEN '30-60%'
        WHEN current_utilization_pct < 85 THEN '60-85%'
        ELSE '85-100%'
    END                                                              AS utilization_band,
    COUNT(*)                                                         AS customers,
    ROUND(100.0*SUM(defaulted_next_month)/COUNT(*),2)                AS default_rate_pct
FROM customers
GROUP BY utilization_band
ORDER BY default_rate_pct;

-- Q3. Default rate by past-due history bucket
SELECT
    CASE
        WHEN months_past_due_history = 0 THEN 'No past-due history'
        WHEN months_past_due_history <= 3 THEN '1-3 months'
        ELSE '4+ months'
    END                                                              AS past_due_bucket,
    COUNT(*)                                                         AS customers,
    ROUND(100.0*SUM(defaulted_next_month)/COUNT(*),2)                AS default_rate_pct
FROM customers
GROUP BY past_due_bucket
ORDER BY default_rate_pct;

-- Q4. Default rate by income band
SELECT
    CASE
        WHEN income < 20000 THEN 'Low (<20K)'
        WHEN income < 60000 THEN 'Mid (20K-60K)'
        ELSE 'High (60K+)'
    END                                                              AS income_band,
    COUNT(*)                                                         AS customers,
    ROUND(100.0*SUM(defaulted_next_month)/COUNT(*),2)                AS default_rate_pct
FROM customers
GROUP BY income_band
ORDER BY default_rate_pct;

-- Q5. Employment type ranking (window function)
WITH emp_stats AS (
    SELECT employment_type, COUNT(*) AS customers, SUM(defaulted_next_month) AS defaults
    FROM customers GROUP BY employment_type
)
SELECT
    employment_type, customers, defaults,
    ROUND(100.0*defaults/customers,2)                                AS default_rate_pct,
    RANK() OVER (ORDER BY 100.0*defaults/customers DESC)             AS risk_rank
FROM emp_stats
ORDER BY risk_rank;
