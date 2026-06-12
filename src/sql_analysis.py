"""
Loads the cleaned DataFrame into SQLite and exposes business queries.
The DB is written to data/processed/retail.db at runtime.
"""

from __future__ import annotations
import sqlite3
import os
import pandas as pd
from src.config import DB_PATH


def get_connection(df: pd.DataFrame = None, db_path: str = DB_PATH) -> sqlite3.Connection:
    """Return a SQLite connection, optionally seeding it from a DataFrame."""
    os.makedirs(os.path.dirname(os.path.abspath(db_path)), exist_ok=True)
    conn = sqlite3.connect(db_path)
    if df is not None:
        _seed_db(conn, df)
    return conn


def _seed_db(conn: sqlite3.Connection, df: pd.DataFrame) -> None:
    export = df.copy()
    export["Order Date"]    = export["Order Date"].astype(str)
    export["Ship Date"]     = export["Ship Date"].astype(str)
    export["Discount Tier"] = export["Discount Tier"].astype(str)
    export["Sales Tier"]    = export["Sales Tier"].astype(str)
    export.to_sql("orders", conn, if_exists="replace", index=False)


def run_query(conn: sqlite3.Connection, sql: str) -> pd.DataFrame:
    return pd.read_sql_query(sql, conn)


QUERIES: dict = {
    "top_profitable_subcategories": """
        SELECT Category, [Sub-Category],
               ROUND(SUM(Sales), 2)  AS Total_Sales,
               ROUND(SUM(Profit), 2) AS Total_Profit,
               ROUND(SUM(Profit)*100.0 / NULLIF(SUM(Sales),0), 1) AS Profit_Margin_Pct
        FROM orders
        GROUP BY Category, [Sub-Category]
        ORDER BY Total_Profit DESC
        LIMIT 10
    """,
    "loss_making_subcategories": """
        SELECT Category, [Sub-Category],
               ROUND(SUM(Sales), 2)  AS Total_Sales,
               ROUND(SUM(Profit), 2) AS Total_Profit,
               COUNT(*)              AS Orders
        FROM orders
        GROUP BY Category, [Sub-Category]
        HAVING Total_Profit < 0
        ORDER BY Total_Profit ASC
    """,
    "regional_profit_rank": """
        SELECT Region,
               ROUND(SUM(Sales), 2)  AS Total_Sales,
               ROUND(SUM(Profit), 2) AS Total_Profit,
               ROUND(SUM(Profit)*100.0 / NULLIF(SUM(Sales),0), 1) AS Margin_Pct,
               COUNT(DISTINCT [Order ID]) AS Orders
        FROM orders
        GROUP BY Region
        ORDER BY Total_Profit DESC
    """,
    "discount_impact": """
        SELECT [Discount Tier],
               COUNT(*)                          AS Orders,
               ROUND(SUM(Sales), 2)              AS Total_Sales,
               ROUND(SUM(Profit), 2)             AS Total_Profit,
               ROUND(AVG([Profit Margin])*100, 1) AS Avg_Margin_Pct
        FROM orders
        GROUP BY [Discount Tier]
        ORDER BY [Discount Tier]
    """,
    "high_revenue_loss_products": """
        SELECT [Product Name], Category, [Sub-Category],
               ROUND(SUM(Sales), 2)  AS Total_Sales,
               ROUND(SUM(Profit), 2) AS Total_Profit
        FROM orders
        GROUP BY [Product Name], Category, [Sub-Category]
        HAVING Total_Profit < 0
        ORDER BY Total_Sales DESC
        LIMIT 15
    """,
    "segment_performance": """
        SELECT Segment,
               ROUND(SUM(Sales), 2)  AS Total_Sales,
               ROUND(SUM(Profit), 2) AS Total_Profit,
               ROUND(SUM(Profit)*100.0 / NULLIF(SUM(Sales),0), 1) AS Margin_Pct,
               COUNT(DISTINCT [Customer ID]) AS Customers
        FROM orders
        GROUP BY Segment
        ORDER BY Total_Profit DESC
    """,
    "annual_growth": """
        SELECT Year,
               ROUND(SUM(Sales), 2)  AS Total_Sales,
               ROUND(SUM(Profit), 2) AS Total_Profit,
               COUNT(DISTINCT [Order ID]) AS Orders
        FROM orders
        GROUP BY Year
        ORDER BY Year
    """,
    "state_performance": """
        SELECT State, Region,
               ROUND(SUM(Sales), 2)  AS Total_Sales,
               ROUND(SUM(Profit), 2) AS Total_Profit,
               ROUND(SUM(Profit)*100.0 / NULLIF(SUM(Sales),0), 1) AS Margin_Pct
        FROM orders
        GROUP BY State, Region
        ORDER BY Total_Profit DESC
    """,
}


def run_all_queries(conn: sqlite3.Connection) -> dict:
    return {name: run_query(conn, sql) for name, sql in QUERIES.items()}
