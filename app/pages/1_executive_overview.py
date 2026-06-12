"""Executive Overview — KPI cards, revenue/profit trend, category and region summary."""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

import streamlit as st

from src.config import APP_TITLE, APP_ICON
from src.data_loader import load_raw
from src.data_cleaning import clean
from src.feature_engineering import engineer
from src.kpi_calculations import (
    compute_kpis, monthly_trend, category_kpis, region_kpis, yoy_growth
)
from src.sql_analysis import get_connection
from src.charts import sales_profit_trend, annual_bar, category_donut, region_grouped_bar
from src.utils import fmt_currency, inject_css

st.set_page_config(
    page_title=f"Executive Overview | {APP_TITLE}",
    page_icon=APP_ICON,
    layout="wide",
    initial_sidebar_state="expanded",
)
inject_css()


@st.cache_data(show_spinner="Loading dataset...")
def load_data():
    return engineer(clean(load_raw()))


@st.cache_resource(show_spinner="Initialising database...")
def get_db(_df):
    return get_connection(_df)


try:
    df = load_data()
except FileNotFoundError as e:
    st.error(str(e))
    st.stop()

conn = get_db(df)

# ── Sidebar filters ───────────────────────────────────────────────────────────
with st.sidebar:
    st.image("https://img.icons8.com/fluency/48/combo-chart.png", width=40)
    st.title("Retail Platform")
    st.markdown("---")
    st.subheader("Filters")
    years    = sorted(df["Year"].unique())
    sel_years= st.multiselect("Year", years, default=years)
    regions  = sorted(df["Region"].unique())
    sel_regs = st.multiselect("Region", regions, default=regions)
    cats     = sorted(df["Category"].unique())
    sel_cats = st.multiselect("Category", cats, default=cats)
    st.markdown("---")
    st.caption("Dataset: Kaggle Superstore  \n2021 – 2024")

filtered = df[
    df["Year"].isin(sel_years) &
    df["Region"].isin(sel_regs) &
    df["Category"].isin(sel_cats)
]

# ── Page header ───────────────────────────────────────────────────────────────
st.title("📊 Executive Overview")
st.caption("High-level KPIs and business health snapshot")

# ── KPI cards ─────────────────────────────────────────────────────────────────
kpis   = compute_kpis(filtered)
annual = yoy_growth(filtered, "Sales")
last_growth = annual["YoY Growth %"].iloc[-1] if len(annual) > 1 else None

c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("Total Revenue",    fmt_currency(kpis["total_sales"]),
          f"{last_growth:+.1f}% YoY" if last_growth is not None else None)
c2.metric("Total Profit",     fmt_currency(kpis["total_profit"]))
c3.metric("Profit Margin",    f"{kpis['profit_margin']*100:.1f}%")
c4.metric("Total Orders",     f"{kpis['total_orders']:,}")
c5.metric("Avg Order Value",  fmt_currency(kpis["avg_order_value"]))

st.markdown("---")

# ── Revenue & profit trend + category donut ────────────────────────────────────
col_l, col_r = st.columns([2, 1])
with col_l:
    st.plotly_chart(sales_profit_trend(monthly_trend(filtered)), use_container_width=True)
with col_r:
    st.plotly_chart(category_donut(category_kpis(filtered)), use_container_width=True)

# ── Annual bar + region grouped bar ───────────────────────────────────────────
col_a, col_b = st.columns(2)
with col_a:
    ann_df = (
        filtered.groupby("Year")
        .agg(Sales=("Sales","sum"), Profit=("Profit","sum"))
        .reset_index()
    )
    st.plotly_chart(annual_bar(ann_df), use_container_width=True)
with col_b:
    st.plotly_chart(region_grouped_bar(region_kpis(filtered)), use_container_width=True)

# ── Quick insight chips ────────────────────────────────────────────────────────
st.markdown("---")
st.subheader("Quick Insights")

loss_pct = kpis["loss_rate"] * 100
avg_disc  = kpis["avg_discount"] * 100
margin    = kpis["profit_margin"] * 100

i1, i2, i3 = st.columns(3)
with i1:
    icon = "🔴" if loss_pct > 30 else "🟡" if loss_pct > 15 else "🟢"
    st.info(f"{icon} **{loss_pct:.1f}%** of orders are loss-making")
with i2:
    icon = "🔴" if avg_disc > 25 else "🟡" if avg_disc > 15 else "🟢"
    st.info(f"{icon} Average discount rate: **{avg_disc:.1f}%**")
with i3:
    icon = "🔴" if margin < 5 else "🟡" if margin < 12 else "🟢"
    st.info(f"{icon} Overall profit margin: **{margin:.1f}%**")
