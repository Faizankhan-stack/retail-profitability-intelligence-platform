"""Regional Performance — revenue, profit, and margin analysis across US regions and states."""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

import streamlit as st
import plotly.express as px

from src.config import APP_TITLE, APP_ICON
from src.data_loader import load_raw
from src.data_cleaning import clean
from src.feature_engineering import engineer
from src.kpi_calculations import region_kpis
from src.sql_analysis import get_connection, run_query, QUERIES
from src.charts import region_grouped_bar, region_margin_bar, state_choropleth
from src.utils import inject_css

st.set_page_config(
    page_title=f"Regional Performance | {APP_TITLE}",
    page_icon=APP_ICON, layout="wide",
)
inject_css()


@st.cache_data(show_spinner="Loading...")
def load_data():
    return engineer(clean(load_raw()))


@st.cache_resource(show_spinner="Initialising DB...")
def get_db(_df):
    return get_connection(_df)


try:
    df = load_data()
except FileNotFoundError as e:
    st.error(str(e)); st.stop()

conn = get_db(df)

# ── Sidebar ────────────────────────────────────────────────────────────────────
with st.sidebar:
    st.title("Filters")
    sel_years = st.multiselect("Year",     sorted(df["Year"].unique()),    default=sorted(df["Year"].unique()))
    sel_segs  = st.multiselect("Segment",  sorted(df["Segment"].unique()), default=sorted(df["Segment"].unique()))
    sel_cats  = st.multiselect("Category", sorted(df["Category"].unique()),default=sorted(df["Category"].unique()))

filtered = df[
    df["Year"].isin(sel_years) &
    df["Segment"].isin(sel_segs) &
    df["Category"].isin(sel_cats)
]

st.title("🗺️ Regional Performance")
st.caption("Revenue, profit, and margin analysis across US regions and states")

# ── KPI row ────────────────────────────────────────────────────────────────────
reg = region_kpis(filtered)
best_r  = reg.loc[reg["Profit"].idxmax(), "Region"]
worst_r = reg.loc[reg["Profit"].idxmin(), "Region"]

c1, c2, c3, c4 = st.columns(4)
c1.metric("Regions Tracked",        len(reg))
c2.metric("Most Profitable Region", best_r)
c3.metric("Least Profitable Region",worst_r)
c4.metric("Best Margin",
          f"{reg['Profit_Margin'].max()*100:.1f}%",
          f"({reg.loc[reg['Profit_Margin'].idxmax(),'Region']})")

st.markdown("---")

col_l, col_r = st.columns(2)
with col_l:
    st.plotly_chart(region_grouped_bar(reg), use_container_width=True)
with col_r:
    st.plotly_chart(region_margin_bar(reg), use_container_width=True)

# ── Choropleth ─────────────────────────────────────────────────────────────────
state_filtered = (
    filtered.groupby(["State","Region"])
    .agg(Total_Sales=("Sales","sum"), Total_Profit=("Profit","sum"))
    .assign(Margin_Pct=lambda x: x["Total_Profit"]/x["Total_Sales"]*100)
    .reset_index()
)
st.plotly_chart(state_choropleth(state_filtered), use_container_width=True)

# ── Segment mix by region ──────────────────────────────────────────────────────
st.markdown("---")
st.subheader("Segment Mix by Region")
seg_reg = (
    filtered.groupby(["Region","Segment"])
    .agg(Sales=("Sales","sum"))
    .reset_index()
)
fig_seg = px.bar(seg_reg, x="Region", y="Sales", color="Segment",
    barmode="group", color_discrete_sequence=px.colors.qualitative.Set2,
    labels={"Sales":"Revenue ($)"})
fig_seg.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
    margin=dict(l=40,r=20,t=50,b=40),
    legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1))
fig_seg.update_xaxes(showgrid=False)
fig_seg.update_yaxes(gridcolor="#E2E8F0")
st.plotly_chart(fig_seg, use_container_width=True)

# ── Top / bottom states ────────────────────────────────────────────────────────
st.markdown("---")
col_top, col_bot = st.columns(2)
with col_top:
    st.subheader("Top 10 States by Profit")
    t = state_filtered.nlargest(10,"Total_Profit")[
        ["State","Region","Total_Sales","Total_Profit","Margin_Pct"]].copy()
    t["Total_Sales"]  = t["Total_Sales"].apply(lambda v: f"${v:,.0f}")
    t["Total_Profit"] = t["Total_Profit"].apply(lambda v: f"${v:,.0f}")
    t["Margin_Pct"]   = t["Margin_Pct"].apply(lambda v: f"{v:.1f}%")
    st.dataframe(t, use_container_width=True, hide_index=True)
with col_bot:
    st.subheader("Bottom 10 States by Profit")
    b = state_filtered.nsmallest(10,"Total_Profit")[
        ["State","Region","Total_Sales","Total_Profit","Margin_Pct"]].copy()
    b["Total_Sales"]  = b["Total_Sales"].apply(lambda v: f"${v:,.0f}")
    b["Total_Profit"] = b["Total_Profit"].apply(lambda v: f"${v:,.0f}")
    b["Margin_Pct"]   = b["Margin_Pct"].apply(lambda v: f"{v:.1f}%")
    st.dataframe(b, use_container_width=True, hide_index=True)

# ── Regional revenue trend ────────────────────────────────────────────────────
st.markdown("---")
st.subheader("Regional Revenue Trend")
reg_trend = (
    filtered.groupby(["YearMonth","Region"])
    .agg(Sales=("Sales","sum"))
    .reset_index().sort_values("YearMonth")
)
fig_trend = px.line(reg_trend, x="YearMonth", y="Sales", color="Region",
    color_discrete_map={"East":"#6366F1","West":"#0EA5E9","Central":"#F59E0B","South":"#EF4444"})
fig_trend.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
    margin=dict(l=40,r=20,t=50,b=40),
    legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1))
fig_trend.update_xaxes(showgrid=False)
fig_trend.update_yaxes(gridcolor="#E2E8F0")
st.plotly_chart(fig_trend, use_container_width=True)
