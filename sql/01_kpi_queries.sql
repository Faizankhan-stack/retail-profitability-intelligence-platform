-- ============================================================
-- 01_kpi_queries.sql
-- Executive-level KPI queries for the Retail Profitability
-- Intelligence Platform
-- Table: orders
-- ============================================================

-- 1. Total Revenue, Profit, and Orders (overall)
SELECT
    ROUND(SUM(Sales), 2)                                     AS Total_Revenue,
    ROUND(SUM(Profit), 2)                                    AS Total_Profit,
    ROUND(SUM(Profit) * 100.0 / NULLIF(SUM(Sales), 0), 2)   AS Profit_Margin_Pct,
    COUNT(DISTINCT [Order ID])                               AS Total_Orders,
    COUNT(DISTINCT [Customer ID])                            AS Total_Customers,
    ROUND(AVG(Sales), 2)                                     AS Avg_Order_Value,
    ROUND(AVG(Discount) * 100, 2)                            AS Avg_Discount_Pct
FROM orders;


-- 2. Annual revenue and profit with year-over-year growth
SELECT
    Year,
    ROUND(SUM(Sales), 2)   AS Total_Revenue,
    ROUND(SUM(Profit), 2)  AS Total_Profit,
    COUNT(DISTINCT [Order ID]) AS Orders,
    ROUND(SUM(Profit) * 100.0 / NULLIF(SUM(Sales), 0), 1) AS Margin_Pct
FROM orders
GROUP BY Year
ORDER BY Year;


-- 3. Monthly revenue trend
SELECT
    YearMonth,
    ROUND(SUM(Sales), 2)   AS Monthly_Revenue,
    ROUND(SUM(Profit), 2)  AS Monthly_Profit,
    COUNT(DISTINCT [Order ID]) AS Orders
FROM orders
GROUP BY YearMonth
ORDER BY YearMonth;


-- 4. Quarterly performance
SELECT
    YearQuarter,
    ROUND(SUM(Sales), 2)   AS Quarterly_Revenue,
    ROUND(SUM(Profit), 2)  AS Quarterly_Profit,
    ROUND(SUM(Profit) * 100.0 / NULLIF(SUM(Sales), 0), 1) AS Margin_Pct
FROM orders
GROUP BY YearQuarter
ORDER BY YearQuarter;


-- 5. Loss-making orders count and proportion
SELECT
    COUNT(*)                                          AS Total_Orders,
    SUM(CASE WHEN Profit < 0 THEN 1 ELSE 0 END)      AS Loss_Orders,
    ROUND(
        SUM(CASE WHEN Profit < 0 THEN 1 ELSE 0 END) * 100.0 / COUNT(*),
        1
    )                                                 AS Loss_Order_Pct
FROM orders;


-- 6. Customer segment KPIs
SELECT
    Segment,
    ROUND(SUM(Sales), 2)   AS Total_Revenue,
    ROUND(SUM(Profit), 2)  AS Total_Profit,
    ROUND(SUM(Profit) * 100.0 / NULLIF(SUM(Sales), 0), 1) AS Margin_Pct,
    COUNT(DISTINCT [Customer ID]) AS Customers,
    COUNT(DISTINCT [Order ID])    AS Orders
FROM orders
GROUP BY Segment
ORDER BY Total_Profit DESC;
