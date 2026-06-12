"""
Retail Profitability Intelligence Platform
Entry point — run with: streamlit run app/main.py
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import streamlit as st
from src.config import APP_TITLE, APP_ICON
from src.utils import inject_css

st.set_page_config(
    page_title=APP_TITLE,
    page_icon=APP_ICON,
    layout="wide",
    initial_sidebar_state="expanded",
)

inject_css()

# ── Sidebar ────────────────────────────────────────────────────────────────────
with st.sidebar:
    st.image("https://img.icons8.com/fluency/48/combo-chart.png", width=40)
    st.title("Retail Platform")
    st.markdown("---")
    st.markdown("""
**Navigate using the pages above.**

1. Executive Overview
2. Sales Trends
3. Regional Performance
4. Product Profitability
5. Discount Impact
6. Business Recommendations
""")
    st.markdown("---")
    st.caption("Dataset: Kaggle Sample Superstore  \nPeriod: 2021 – 2024")

# ── Hero ───────────────────────────────────────────────────────────────────────
st.markdown(f"# {APP_ICON} {APP_TITLE}")
st.markdown(
    "**An end-to-end business analytics solution** built with Python, SQL, Plotly, "
    "and Streamlit — analysing retail sales data to uncover revenue trends, "
    "profit leakage, discount risk, regional gaps, and product-level margin issues."
)
st.markdown("---")

# ── Feature cards ─────────────────────────────────────────────────────────────
st.subheader("What this platform covers")
c1, c2, c3 = st.columns(3)
with c1:
    st.info("**Executive Overview**\nKPI cards, revenue vs profit trend, category and region summary.")
    st.info("**Sales Trends**\nMonthly trend, seasonality heatmap, rolling averages, YoY growth.")
with c2:
    st.info("**Regional Performance**\nUS choropleth map, state rankings, region-level margin comparison.")
    st.info("**Product Profitability**\nCategory drill-down, loss-making products, profit margin heatmap.")
with c3:
    st.info("**Discount Impact**\nDiscount-vs-margin scatter, revenue at risk, tier analysis.")
    st.info("**Recommendations**\nHealth score gauge, prioritised action cards, impact-effort matrix.")

st.markdown("---")

# ── Tech stack ─────────────────────────────────────────────────────────────────
st.subheader("Tech Stack")
t1, t2, t3, t4, t5 = st.columns(5)
t1.metric("Language", "Python 3.x")
t2.metric("Dashboard", "Streamlit")
t3.metric("Charts", "Plotly")
t4.metric("Data", "pandas / SQL")
t5.metric("Tests", "pytest")

st.markdown("---")

# ── Architecture diagram (text) ────────────────────────────────────────────────
st.subheader("Data Pipeline Architecture")
st.code("""
CSV Dataset (data/raw/superstore.csv)
        |
  src/data_loader.py        — schema validation
        |
  src/data_cleaning.py      — type casting, null removal
        |
  src/feature_engineering.py — profit margin, discount tiers, seasonality
        |
  src/kpi_calculations.py   — business KPIs
  src/sql_analysis.py       — SQLite queries
  src/charts.py             — reusable Plotly figures
        |
  app/pages/                — Streamlit multi-page dashboard
        |
  Streamlit Cloud           — deployment
""", language="text")

# ── Getting started ────────────────────────────────────────────────────────────
st.markdown("---")
st.subheader("Getting Started")
st.markdown("""
1. Download the **Sample Superstore** dataset from Kaggle and place it at `data/raw/superstore.csv`.
2. Install dependencies:  `pip install -r requirements.txt`
3. Run the app:  `streamlit run app/main.py`  (or use `run_app.ps1` on Windows)

To generate **synthetic demo data** instead:
```
python generate_data.py
```
""")
