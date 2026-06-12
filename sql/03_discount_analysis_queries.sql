-- ============================================================
-- 03_discount_analysis_queries.sql
-- Discount risk and impact analysis
-- Table: orders
-- ============================================================

-- 1. Profit margin by discount tier
SELECT
    [Discount Tier],
    COUNT(*)                              AS Orders,
    ROUND(SUM(Sales), 2)                  AS Total_Revenue,
    ROUND(SUM(Profit), 2)                 AS Total_Profit,
    ROUND(AVG([Profit Margin]) * 100, 1)  AS Avg_Margin_Pct
FROM orders
GROUP BY [Discount Tier]
ORDER BY [Discount Tier];


-- 2. Revenue and profit by exact discount rate
SELECT
    Discount,
    COUNT(*)                              AS Orders,
    ROUND(SUM(Sales), 2)                  AS Total_Revenue,
    ROUND(SUM(Profit), 2)                 AS Total_Profit,
    ROUND(AVG([Profit Margin]) * 100, 1)  AS Avg_Margin_Pct
FROM orders
GROUP BY Discount
ORDER BY Discount;


-- 3. Revenue at risk: orders with discount above 30%
SELECT
    COUNT(*)                   AS High_Discount_Orders,
    ROUND(SUM(Sales), 2)       AS Revenue_at_Risk,
    ROUND(SUM(Profit), 2)      AS Total_Profit_on_Risk_Orders,
    ROUND(SUM(CASE WHEN Profit < 0 THEN ABS(Profit) ELSE 0 END), 2) AS Total_Loss_Amount
FROM orders
WHERE Discount > 0.30;


-- 4. Category discount profile
SELECT
    Category,
    ROUND(AVG(Discount) * 100, 1)         AS Avg_Discount_Pct,
    ROUND(MAX(Discount) * 100, 1)         AS Max_Discount_Pct,
    SUM(CASE WHEN Discount > 0.30 THEN 1 ELSE 0 END) AS High_Discount_Orders,
    ROUND(SUM(CASE WHEN Discount > 0.30 THEN Sales ELSE 0 END), 2) AS Revenue_at_Risk
FROM orders
GROUP BY Category
ORDER BY Avg_Discount_Pct DESC;


-- 5. Sub-category discount vs. margin correlation summary
SELECT
    Category,
    [Sub-Category],
    ROUND(AVG(Discount) * 100, 1)                          AS Avg_Discount_Pct,
    ROUND(AVG([Profit Margin]) * 100, 1)                   AS Avg_Margin_Pct,
    SUM(CASE WHEN Profit < 0 THEN 1 ELSE 0 END) * 100.0
        / COUNT(*)                                         AS Loss_Order_Rate_Pct
FROM orders
GROUP BY Category, [Sub-Category]
ORDER BY Avg_Discount_Pct DESC;


-- 6. Monthly average discount trend
SELECT
    YearMonth,
    ROUND(AVG(Discount) * 100, 2)  AS Avg_Discount_Pct,
    ROUND(SUM(Sales), 2)           AS Monthly_Revenue,
    ROUND(SUM(Profit), 2)          AS Monthly_Profit
FROM orders
GROUP BY YearMonth
ORDER BY YearMonth;


-- 7. Orders with highest discount that are still profitable
SELECT
    [Order ID],
    [Product Name],
    Category,
    Discount,
    ROUND(Sales, 2)   AS Sales,
    ROUND(Profit, 2)  AS Profit,
    ROUND([Profit Margin] * 100, 1) AS Margin_Pct
FROM orders
WHERE Discount >= 0.30
  AND Profit > 0
ORDER BY Discount DESC, Profit DESC
LIMIT 20;
