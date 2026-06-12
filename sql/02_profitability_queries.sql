-- ============================================================
-- 02_profitability_queries.sql
-- Product and regional profitability analysis
-- Table: orders
-- ============================================================

-- 1. Category-level profitability
SELECT
    Category,
    ROUND(SUM(Sales), 2)   AS Total_Revenue,
    ROUND(SUM(Profit), 2)  AS Total_Profit,
    ROUND(SUM(Profit) * 100.0 / NULLIF(SUM(Sales), 0), 1) AS Margin_Pct,
    COUNT(DISTINCT [Order ID])  AS Orders,
    ROUND(AVG(Discount) * 100, 1) AS Avg_Discount_Pct
FROM orders
GROUP BY Category
ORDER BY Total_Profit DESC;


-- 2. Sub-category profitability ranked
SELECT
    Category,
    [Sub-Category],
    ROUND(SUM(Sales), 2)   AS Total_Revenue,
    ROUND(SUM(Profit), 2)  AS Total_Profit,
    ROUND(SUM(Profit) * 100.0 / NULLIF(SUM(Sales), 0), 1) AS Margin_Pct,
    ROUND(AVG(Discount) * 100, 1) AS Avg_Discount_Pct,
    SUM(Quantity) AS Units_Sold
FROM orders
GROUP BY Category, [Sub-Category]
ORDER BY Total_Profit DESC;


-- 3. Loss-making sub-categories
SELECT
    Category,
    [Sub-Category],
    ROUND(SUM(Sales), 2)   AS Total_Revenue,
    ROUND(SUM(Profit), 2)  AS Total_Profit,
    COUNT(*)               AS Orders
FROM orders
GROUP BY Category, [Sub-Category]
HAVING Total_Profit < 0
ORDER BY Total_Profit ASC;


-- 4. Top 15 most profitable products
SELECT
    [Product Name],
    Category,
    [Sub-Category],
    ROUND(SUM(Sales), 2)   AS Total_Revenue,
    ROUND(SUM(Profit), 2)  AS Total_Profit,
    ROUND(SUM(Profit) * 100.0 / NULLIF(SUM(Sales), 0), 1) AS Margin_Pct
FROM orders
GROUP BY [Product Name], Category, [Sub-Category]
ORDER BY Total_Profit DESC
LIMIT 15;


-- 5. Top 15 high-revenue loss-making products
SELECT
    [Product Name],
    Category,
    [Sub-Category],
    ROUND(SUM(Sales), 2)   AS Total_Revenue,
    ROUND(SUM(Profit), 2)  AS Total_Profit,
    ROUND(SUM(Profit) * 100.0 / NULLIF(SUM(Sales), 0), 1) AS Margin_Pct
FROM orders
GROUP BY [Product Name], Category, [Sub-Category]
HAVING Total_Profit < 0
ORDER BY Total_Revenue DESC
LIMIT 15;


-- 6. Regional profitability ranking
SELECT
    Region,
    ROUND(SUM(Sales), 2)   AS Total_Revenue,
    ROUND(SUM(Profit), 2)  AS Total_Profit,
    ROUND(SUM(Profit) * 100.0 / NULLIF(SUM(Sales), 0), 1) AS Margin_Pct,
    COUNT(DISTINCT [Order ID]) AS Orders,
    COUNT(DISTINCT [Customer ID]) AS Customers
FROM orders
GROUP BY Region
ORDER BY Total_Profit DESC;


-- 7. State-level profitability
SELECT
    State,
    Region,
    ROUND(SUM(Sales), 2)   AS Total_Revenue,
    ROUND(SUM(Profit), 2)  AS Total_Profit,
    ROUND(SUM(Profit) * 100.0 / NULLIF(SUM(Sales), 0), 1) AS Margin_Pct
FROM orders
GROUP BY State, Region
ORDER BY Total_Profit DESC;


-- 8. Profit by ship mode
SELECT
    [Ship Mode],
    ROUND(SUM(Sales), 2)   AS Total_Revenue,
    ROUND(SUM(Profit), 2)  AS Total_Profit,
    ROUND(AVG([Days to Ship]), 1) AS Avg_Days_To_Ship,
    COUNT(DISTINCT [Order ID])   AS Orders
FROM orders
GROUP BY [Ship Mode]
ORDER BY Total_Profit DESC;
