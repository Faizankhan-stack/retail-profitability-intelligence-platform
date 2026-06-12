"""
Business KPI calculations (renamed from kpi_calculator.py).
All public functions accept an engineered DataFrame and return either a scalar
dict or a tidy DataFrame ready for charting.
"""

from __future__ import annotations
import pandas as pd


def compute_kpis(df: pd.DataFrame) -> dict:
    total_sales    = df["Sales"].sum()
    total_profit   = df["Profit"].sum()
    total_orders   = df["Order ID"].nunique()
    total_customers= df["Customer ID"].nunique()
    total_quantity = df["Quantity"].sum()
    profit_margin  = total_profit / total_sales if total_sales else 0
    loss_orders    = df[df["Is Loss"]]["Order ID"].nunique()
    loss_rate      = loss_orders / total_orders if total_orders else 0
    avg_order_value= total_sales / total_orders if total_orders else 0
    avg_discount   = df["Discount"].mean()

    return {
        "total_sales":       round(total_sales, 2),
        "total_profit":      round(total_profit, 2),
        "total_orders":      total_orders,
        "total_customers":   total_customers,
        "total_quantity":    int(total_quantity),
        "profit_margin":     round(profit_margin, 4),
        "loss_orders":       loss_orders,
        "loss_rate":         round(loss_rate, 4),
        "avg_order_value":   round(avg_order_value, 2),
        "avg_discount":      round(avg_discount, 4),
    }


def yoy_growth(df: pd.DataFrame, metric: str = "Sales") -> pd.DataFrame:
    annual = df.groupby("Year")[metric].sum().reset_index()
    annual["YoY Growth %"] = annual[metric].pct_change() * 100
    return annual


def monthly_trend(df: pd.DataFrame) -> pd.DataFrame:
    return (
        df.groupby("YearMonth")
        .agg(Sales=("Sales","sum"), Profit=("Profit","sum"), Orders=("Order ID","nunique"))
        .reset_index()
        .sort_values("YearMonth")
    )


def category_kpis(df: pd.DataFrame) -> pd.DataFrame:
    return (
        df.groupby("Category")
        .agg(
            Sales=("Sales","sum"),
            Profit=("Profit","sum"),
            Orders=("Order ID","nunique"),
            Avg_Discount=("Discount","mean"),
        )
        .assign(Profit_Margin=lambda x: x["Profit"] / x["Sales"])
        .reset_index()
    )


def region_kpis(df: pd.DataFrame) -> pd.DataFrame:
    return (
        df.groupby("Region")
        .agg(
            Sales=("Sales","sum"),
            Profit=("Profit","sum"),
            Orders=("Order ID","nunique"),
            Customers=("Customer ID","nunique"),
        )
        .assign(Profit_Margin=lambda x: x["Profit"] / x["Sales"])
        .reset_index()
    )


def subcategory_kpis(df: pd.DataFrame) -> pd.DataFrame:
    return (
        df.groupby(["Category","Sub-Category"])
        .agg(
            Sales=("Sales","sum"),
            Profit=("Profit","sum"),
            Quantity=("Quantity","sum"),
            Avg_Discount=("Discount","mean"),
        )
        .assign(Profit_Margin=lambda x: x["Profit"] / x["Sales"])
        .reset_index()
        .sort_values("Profit", ascending=True)
    )


def high_revenue_loss_products(df: pd.DataFrame, top_n: int = 15) -> pd.DataFrame:
    prod = (
        df.groupby(["Product Name","Category","Sub-Category"])
        .agg(Sales=("Sales","sum"), Profit=("Profit","sum"))
        .assign(Profit_Margin=lambda x: x["Profit"] / x["Sales"])
        .reset_index()
    )
    return (
        prod[prod["Profit"] < 0]
        .sort_values("Sales", ascending=False)
        .head(top_n)
    )


def discount_profit_buckets(df: pd.DataFrame) -> pd.DataFrame:
    return (
        df.groupby("Discount Tier", observed=True)
        .agg(
            Sales=("Sales","sum"),
            Profit=("Profit","sum"),
            Orders=("Order ID","nunique"),
            Avg_Margin=("Profit Margin","mean"),
        )
        .reset_index()
    )
