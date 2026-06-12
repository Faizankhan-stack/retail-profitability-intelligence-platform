"""Sales Trend Analysis — monthly/annual patterns, seasonality, YoY growth."""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots

from src.config import APP_TITLE, APP_ICON
from src.data_loader import load_raw
from src.data_cleaning import clean
from src.feature_engineering import engineer
from src.kpi_calculations import monthly_trend, yoy_growth
from src.charts import sales_profit_trend, annual_bar, _apply
from src.utils import inject_css

st.set_page_config(
    page_title=f"Sales Trends | {APP_TITLE}",
    page_icon=APP_ICON, layout="wide",
)
inject_css()


@st.cache_data(show_spinner="Loading...")
def load_data():
    return engineer(clean(load_raw()))


try:
    df = load_data()
except FileNotFoundError as e:
    st.error(str(e)); st.stop()

# ── Sidebar ────────────────────────────────────────────────────────────────────
with st.sidebar:
    st.title("Filters")
    sel_years = st.multiselect("Year",     sorted(df["Year"].unique()),    default=sorted(df["Year"].unique()))
    sel_regs  = st.multiselect("Region",   sorted(df["Region"].unique()),  default=sorted(df["Region"].unique()))
    sel_cats  = st.multiselect("Category", sorted(df["Category"].unique()),default=sorted(df["Category"].unique()))

filtered = df[
    df["Year"].isin(sel_years) &
    df["Region"].isin(sel_regs) &
    df["Category"].isin(sel_cats)
]

st.title("📈 Sales Trend Analysis")
st.caption("Monthly and annual patterns, seasonality, and year-over-year growth")

# ── KPI row ────────────────────────────────────────────────────────────────────
annual = (
    filtered.groupby("Year")
    .agg(Sales=("Sales","sum"), Profit=("Profit","sum"), Orders=("Order ID","nunique"))
    .reset_index()
)
annual["Sales Growth %"]  = annual["Sales"].pct_change() * 100
annual["Profit Growth %"] = annual["Profit"].pct_change() * 100

last_growth = annual["Sales Growth %"].iloc[-1] if len(annual) > 1 else None
c1, c2, c3, c4 = st.columns(4)
c1.metric("Total Revenue", f"${filtered['Sales'].sum():,.0f}")
c2.metric("Total Profit",  f"${filtered['Profit'].sum():,.0f}")
c3.metric("Total Orders",  f"{filtered['Order ID'].nunique():,}")
c4.metric("Revenue Growth (latest YoY)", f"{last_growth:+.1f}%" if last_growth is not None else "N/A")

st.markdown("---")

# ── Monthly trend ──────────────────────────────────────────────────────────────
st.plotly_chart(sales_profit_trend(monthly_trend(filtered)), use_container_width=True)

# ── Rolling average ────────────────────────────────────────────────────────────
ms = monthly_trend(filtered).sort_values("YearMonth")
ms["Rolling 3M Sales"] = ms["Sales"].rolling(3, min_periods=1).mean()

fig_roll = go.Figure()
fig_roll.add_trace(go.Scatter(x=ms["YearMonth"], y=ms["Sales"],
    name="Monthly Revenue", mode="lines", line=dict(color="#94A3B8", width=1), opacity=0.5))
fig_roll.add_trace(go.Scatter(x=ms["YearMonth"], y=ms["Rolling 3M Sales"],
    name="3-Month Rolling Avg", mode="lines", line=dict(color="#2563EB", width=2.5)))
_apply(fig_roll, "Revenue with 3-Month Rolling Average")
st.plotly_chart(fig_roll, use_container_width=True)

# ── Annual bar + YoY table ─────────────────────────────────────────────────────
col_l, col_r = st.columns([3, 2])
with col_l:
    st.plotly_chart(annual_bar(annual), use_container_width=True)
with col_r:
    st.subheader("Year-over-Year Summary")
    disp = annual.copy()
    disp["Sales"]          = disp["Sales"].apply(lambda v: f"${v:,.0f}")
    disp["Profit"]         = disp["Profit"].apply(lambda v: f"${v:,.0f}")
    disp["Sales Growth %"] = disp["Sales Growth %"].apply(
        lambda v: f"{v:+.1f}%" if pd.notna(v) else "—")
    disp["Profit Growth %"]= disp["Profit Growth %"].apply(
        lambda v: f"{v:+.1f}%" if pd.notna(v) else "—")
    st.dataframe(disp, use_container_width=True, hide_index=True)

# ── Seasonality heatmap ────────────────────────────────────────────────────────
st.markdown("---")
st.subheader("Seasonality — Monthly Revenue Heatmap")
pivot = filtered.pivot_table(values="Sales", index="Year", columns="Month", aggfunc="sum")
pivot.columns = ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"]
fig_heat = px.imshow(pivot, color_continuous_scale="Blues",
    labels=dict(x="Month", y="Year", color="Revenue ($)"), text_auto=".0f")
fig_heat.update_layout(paper_bgcolor="rgba(0,0,0,0)", margin=dict(l=40,r=20,t=40,b=40))
st.plotly_chart(fig_heat, use_container_width=True)

# ── Quarterly trend ────────────────────────────────────────────────────────────
st.markdown("---")
st.subheader("Quarterly Performance")
quarterly = (
    filtered.groupby("YearQuarter")
    .agg(Sales=("Sales","sum"), Profit=("Profit","sum"))
    .reset_index().sort_values("YearQuarter")
)
quarterly["Margin %"] = quarterly["Profit"] / quarterly["Sales"] * 100

fig_q = make_subplots(specs=[[{"secondary_y": True}]])
fig_q.add_trace(go.Bar(x=quarterly["YearQuarter"], y=quarterly["Sales"],
    name="Revenue", marker_color="#2563EB", opacity=0.7), secondary_y=False)
fig_q.add_trace(go.Scatter(x=quarterly["YearQuarter"], y=quarterly["Margin %"],
    name="Margin %", line=dict(color="#16A34A", width=2.5), mode="lines+markers"),
    secondary_y=True)
fig_q.update_yaxes(title_text="Revenue ($)", secondary_y=False)
fig_q.update_yaxes(title_text="Profit Margin (%)", secondary_y=True,
                   showgrid=False, ticksuffix="%")
_apply(fig_q, "Quarterly Revenue & Margin")
st.plotly_chart(fig_q, use_container_width=True)
