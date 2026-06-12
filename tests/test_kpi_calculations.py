"""
Tests for kpi_calculations.py, data_cleaning.py, feature_engineering.py,
and sql_analysis.py.
"""

from __future__ import annotations
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import pytest
import pandas as pd

from src.data_cleaning import clean
from src.feature_engineering import engineer
from src.kpi_calculations import (
    compute_kpis, monthly_trend, category_kpis, region_kpis,
    subcategory_kpis, yoy_growth, high_revenue_loss_products,
    discount_profit_buckets,
)
from src.sql_analysis import get_connection, run_query, run_all_queries, QUERIES


# ── Shared fixtures ────────────────────────────────────────────────────────────

def _make_raw():
    return pd.DataFrame({
        "Order ID":    ["CA-2021-001", "CA-2021-002", "CA-2022-003", "CA-2022-004"],
        "Order Date":  ["01/05/2021", "06/15/2021", "03/10/2022", "09/20/2022"],
        "Ship Date":   ["01/08/2021", "06/18/2021", "03/14/2022", "09/25/2022"],
        "Ship Mode":   ["Standard Class"] * 4,
        "Customer ID": ["C-1", "C-2", "C-1", "C-3"],
        "Customer Name": ["A", "B", "A", "C"],
        "Segment": ["Consumer", "Corporate", "Consumer", "Home Office"],
        "Country": ["United States"] * 4,
        "City":    ["New York", "Los Angeles", "Chicago", "Houston"],
        "State":   ["New York", "California", "Illinois", "Texas"],
        "Postal Code": ["10001", "90001", "60601", "77001"],
        "Region": ["East", "West", "Central", "South"],
        "Product ID":   ["F-1", "O-2", "T-3", "F-4"],
        "Category":     ["Furniture", "Office Supplies", "Technology", "Furniture"],
        "Sub-Category": ["Tables", "Paper", "Phones", "Chairs"],
        "Product Name": ["Table A", "Paper B", "Phone C", "Chair D"],
        "Sales":    [800.0, 120.0, 450.0, 600.0],
        "Quantity": [2, 5, 1, 3],
        "Discount": [0.5, 0.0, 0.1, 0.3],
        "Profit":   [-120.0, 40.0, 90.0, 30.0],
    })


@pytest.fixture
def sample_df():
    return engineer(clean(_make_raw()))


@pytest.fixture
def mem_conn(sample_df):
    return get_connection(sample_df, db_path=":memory:")


# ── data_cleaning tests ───────────────────────────────────────────────────────

class TestClean:
    def test_order_date_is_datetime(self):
        df = clean(_make_raw())
        assert pd.api.types.is_datetime64_any_dtype(df["Order Date"])

    def test_ship_date_is_datetime(self):
        df = clean(_make_raw())
        assert pd.api.types.is_datetime64_any_dtype(df["Ship Date"])

    def test_no_negative_sales(self):
        df = clean(_make_raw())
        assert (df["Sales"] >= 0).all()

    def test_discount_bounded(self):
        df = clean(_make_raw())
        assert (df["Discount"] >= 0).all() and (df["Discount"] <= 1).all()

    def test_quantity_at_least_one(self):
        df = clean(_make_raw())
        assert (df["Quantity"] >= 1).all()

    def test_strips_whitespace_in_categorical(self):
        raw = _make_raw()
        raw.loc[0, "Region"] = "  East  "
        df = clean(raw)
        assert df.loc[0, "Region"] == "East"

    def test_drops_invalid_date_rows(self):
        raw = _make_raw()
        raw.loc[0, "Order Date"] = "not-a-date"
        df = clean(raw)
        assert len(df) == len(_make_raw()) - 1


# ── feature_engineering tests ─────────────────────────────────────────────────

class TestEngineer:
    def test_profit_margin_exists(self, sample_df):
        assert "Profit Margin" in sample_df.columns

    def test_profit_margin_value(self, sample_df):
        row = sample_df[sample_df["Sales"] == 800.0].iloc[0]
        assert abs(row["Profit Margin"] - (-120.0 / 800.0)) < 1e-6

    def test_is_loss_flag(self, sample_df):
        assert sample_df[sample_df["Profit"] < 0]["Is Loss"].all()
        assert not sample_df[sample_df["Profit"] >= 0]["Is Loss"].any()

    def test_days_to_ship_non_negative(self, sample_df):
        assert (sample_df["Days to Ship"] >= 0).all()

    def test_temporal_columns_exist(self, sample_df):
        for col in ["Year", "Month", "Quarter", "YearMonth", "YearQuarter"]:
            assert col in sample_df.columns

    def test_discount_tier_categorical(self, sample_df):
        assert "Discount Tier" in sample_df.columns

    def test_zero_sales_margin_is_zero(self):
        raw = pd.DataFrame({
            "Order ID": ["Z-1"], "Order Date": ["01/01/2021"],
            "Ship Date": ["01/03/2021"], "Ship Mode": ["Standard Class"],
            "Customer ID": ["C-1"], "Customer Name": ["A"],
            "Segment": ["Consumer"], "Country": ["US"],
            "City": ["NYC"], "State": ["NY"], "Postal Code": ["10001"],
            "Region": ["East"], "Product ID": ["P-1"],
            "Category": ["Furniture"], "Sub-Category": ["Chairs"],
            "Product Name": ["Chair"],
            "Sales": [0.0], "Quantity": [1], "Discount": [0.0], "Profit": [0.0],
        })
        df = engineer(clean(raw))
        assert df["Profit Margin"].iloc[0] == 0.0


# ── kpi_calculations tests ────────────────────────────────────────────────────

class TestComputeKpis:
    def test_total_sales(self, sample_df):
        assert compute_kpis(sample_df)["total_sales"] == pytest.approx(1970.0)

    def test_total_profit(self, sample_df):
        assert compute_kpis(sample_df)["total_profit"] == pytest.approx(40.0)

    def test_unique_orders(self, sample_df):
        assert compute_kpis(sample_df)["total_orders"] == 4

    def test_unique_customers(self, sample_df):
        assert compute_kpis(sample_df)["total_customers"] == 3

    def test_profit_margin_range(self, sample_df):
        m = compute_kpis(sample_df)["profit_margin"]
        assert -1.0 <= m <= 1.0

    def test_loss_rate_range(self, sample_df):
        lr = compute_kpis(sample_df)["loss_rate"]
        assert 0 <= lr <= 1.0


class TestMonthlyTrend:
    def test_returns_dataframe(self, sample_df):
        assert isinstance(monthly_trend(sample_df), pd.DataFrame)

    def test_required_columns(self, sample_df):
        result = monthly_trend(sample_df)
        assert {"YearMonth", "Sales", "Profit", "Orders"}.issubset(result.columns)

    def test_sales_sum_matches(self, sample_df):
        result = monthly_trend(sample_df)
        assert result["Sales"].sum() == pytest.approx(sample_df["Sales"].sum())


class TestCategoryKpis:
    def test_all_categories_present(self, sample_df):
        result = category_kpis(sample_df)
        assert set(result["Category"]) == set(sample_df["Category"].unique())

    def test_profit_margin_column(self, sample_df):
        assert "Profit_Margin" in category_kpis(sample_df).columns


class TestRegionKpis:
    def test_all_regions_present(self, sample_df):
        result = region_kpis(sample_df)
        assert set(result["Region"]) == set(sample_df["Region"].unique())


class TestYoyGrowth:
    def test_first_year_nan(self, sample_df):
        result = yoy_growth(sample_df, "Sales")
        assert pd.isna(result.loc[result["Year"] == 2021, "YoY Growth %"].iloc[0])

    def test_growth_calculation(self, sample_df):
        result = yoy_growth(sample_df, "Sales")
        s21 = sample_df[sample_df["Year"] == 2021]["Sales"].sum()
        s22 = sample_df[sample_df["Year"] == 2022]["Sales"].sum()
        expected = (s22 - s21) / s21 * 100
        actual = result.loc[result["Year"] == 2022, "YoY Growth %"].iloc[0]
        assert actual == pytest.approx(expected)


class TestHighRevenueLossProducts:
    def test_only_loss_products(self, sample_df):
        result = high_revenue_loss_products(sample_df)
        assert (result["Profit"] < 0).all()

    def test_sorted_by_sales(self, sample_df):
        result = high_revenue_loss_products(sample_df)
        if len(result) > 1:
            assert result["Sales"].is_monotonic_decreasing


class TestDiscountBuckets:
    def test_returns_dataframe(self, sample_df):
        assert isinstance(discount_profit_buckets(sample_df), pd.DataFrame)

    def test_required_columns(self, sample_df):
        result = discount_profit_buckets(sample_df)
        assert {"Discount Tier", "Sales", "Profit", "Orders"}.issubset(result.columns)


# ── sql_analysis tests ────────────────────────────────────────────────────────

class TestSqlConnection:
    def test_connection_not_none(self, mem_conn):
        assert mem_conn is not None

    def test_orders_table_exists(self, mem_conn):
        result = run_query(mem_conn,
            "SELECT name FROM sqlite_master WHERE type='table' AND name='orders'")
        assert len(result) == 1

    def test_row_count(self, mem_conn):
        result = run_query(mem_conn, "SELECT COUNT(*) AS cnt FROM orders")
        assert result["cnt"].iloc[0] == 4


class TestSqlQueries:
    def test_annual_growth_query(self, mem_conn):
        result = run_query(mem_conn, QUERIES["annual_growth"])
        assert {"Year", "Total_Sales"}.issubset(result.columns)

    def test_regional_profit_rank(self, mem_conn):
        result = run_query(mem_conn, QUERIES["regional_profit_rank"])
        assert "Region" in result.columns
        assert len(result) == 4

    def test_loss_products_are_loss(self, mem_conn):
        result = run_query(mem_conn, QUERIES["high_revenue_loss_products"])
        if len(result) > 0:
            assert (result["Total_Profit"] < 0).all()

    def test_run_all_returns_dict(self, mem_conn):
        results = run_all_queries(mem_conn)
        assert isinstance(results, dict)
        assert len(results) == len(QUERIES)
        for name, df in results.items():
            assert isinstance(df, pd.DataFrame), f"Query '{name}' did not return a DataFrame"
