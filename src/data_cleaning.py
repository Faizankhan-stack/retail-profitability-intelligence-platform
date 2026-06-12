"""Cleans and type-casts the raw DataFrame (renamed from data_cleaner.py)."""

from __future__ import annotations
import pandas as pd
from src.config import DATE_FORMAT


def clean(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    df["Order Date"] = pd.to_datetime(df["Order Date"], format=DATE_FORMAT, errors="coerce")
    df["Ship Date"]  = pd.to_datetime(df["Ship Date"],  format=DATE_FORMAT, errors="coerce")

    df.dropna(subset=["Order Date", "Ship Date", "Sales", "Profit"], inplace=True)

    for col in ["Sales", "Profit", "Discount", "Quantity"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    df.dropna(subset=["Sales", "Profit"], inplace=True)

    df = df[df["Sales"] >= 0]
    df = df[(df["Discount"] >= 0) & (df["Discount"] <= 1)]
    df = df[df["Quantity"] >= 1]

    for col in ["Segment", "Region", "Category", "Sub-Category", "Ship Mode"]:
        df[col] = df[col].str.strip()

    df.reset_index(drop=True, inplace=True)
    return df
