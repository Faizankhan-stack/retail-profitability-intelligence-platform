"""Derives business-relevant features from the cleaned DataFrame."""

from __future__ import annotations
import pandas as pd
from src.config import DATE_FORMAT, HIGH_DISCOUNT_THRESHOLD


def engineer(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    df["Profit Margin"]    = df["Profit"] / df["Sales"].replace(0, float("nan"))
    df["Profit Margin"]    = df["Profit Margin"].fillna(0)
    df["Revenue Per Unit"] = df["Sales"] / df["Quantity"]
    df["Days to Ship"]     = (df["Ship Date"] - df["Order Date"]).dt.days.clip(lower=0)
    df["Is Loss"]          = df["Profit"] < 0
    df["Is High Discount"] = df["Discount"] > HIGH_DISCOUNT_THRESHOLD

    df["Discount Tier"] = pd.cut(
        df["Discount"],
        bins=[-0.001, 0.0, 0.15, 0.30, 0.50, 1.01],
        labels=[
            "No Discount",
            "Low (1-15%)",
            "Medium (16-30%)",
            "High (31-50%)",
            "Very High (>50%)",
        ],
    )

    df["Year"]        = df["Order Date"].dt.year
    df["Month"]       = df["Order Date"].dt.month
    df["Quarter"]     = df["Order Date"].dt.quarter
    df["YearMonth"]   = df["Order Date"].dt.to_period("M").astype(str)
    df["YearQuarter"] = df["Order Date"].dt.to_period("Q").astype(str)

    try:
        df["Sales Tier"] = pd.qcut(
            df["Sales"], q=4,
            labels=["Low", "Medium", "High", "Premium"],
            duplicates="drop",
        )
    except ValueError:
        df["Sales Tier"] = "Low"

    return df
