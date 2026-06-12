"""Discount Impact Analysis — how discounting drives profit leakage and margin erosion."""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

import streamlit as st
import plotly.express as px
import plotly.graph_objects as go

from src.config import APP_TITLE, APP_ICON, HIGH_DISCOUNT_THRESHOLD
from src.data_loader import load_raw
from src.data_cleaning import clean
from src.feature_engineering import engineer
from src.kpi_calculations import discount_profit_buckets, subcategory_kpis
from src.charts import (
    discount_scatter, discount_tier_bars, discount_category_box, CATEGORY_COLORS
)
from src.utils import inject_css

st.set_page_config(
    page_title=f"Discount Impact | {APP_TITLE}",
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

st.title("🏷️ Discount Impact Analysis")
st.caption("How discounting behaviour drives profit leakage and margin erosion")

# ── KPI row ────────────────────────────────────────────────────────────────────
heavy       = filtered[filtered["Discount"] > HIGH_DISCOUNT_THRESHOLD]
rev_risk    = heavy["Sales"].sum()
loss_profit = filtered[(filtered["Discount"] > HIGH_DISCOUNT_THRESHOLD) &
                       (filtered["Profit"] < 0)]["Profit"].sum()
avg_disc    = filtered["Discount"].mean() * 100

c1, c2, c3, c4 = st.columns(4)
c1.metric("Avg Discount Rate",             f"{avg_disc:.1f}%")
c2.metric(f"Orders with >{HIGH_DISCOUNT_THRESHOLD*100:.0f}% Discount", f"{len(heavy):,}",
          f"{len(heavy)/len(filtered)*100:.1f}% of all orders")
c3.metric(f"Revenue at Risk (>{HIGH_DISCOUNT_THRESHOLD*100:.0f}% disc)", f"${rev_risk:,.0f}")
c4.metric("Profit Lost (loss orders, high disc)", f"${loss_profit:,.0f}")

st.markdown("---")

st.plotly_chart(discount_scatter(filtered), use_container_width=True)
st.plotly_chart(discount_tier_bars(discount_profit_buckets(filtered)), use_container_width=True)

# ── Tier summary table ─────────────────────────────────────────────────────────
st.markdown("---")
st.subheader("Discount Tier Breakdown")
tiers = discount_profit_buckets(filtered)
td = tiers[tiers["Discount Tier"].astype(str) != "nan"].copy()
td["Sales"]      = td["Sales"].apply(lambda v: f"${v:,.0f}")
td["Profit"]     = td["Profit"].apply(lambda v: f"${v:,.0f}")
td["Avg_Margin"] = td["Avg_Margin"].apply(lambda v: f"{v*100:.1f}%")
td.columns = ["Discount Tier","Revenue","Profit","Orders","Avg Margin %"]
st.dataframe(td, use_container_width=True, hide_index=True)

# ── Box + sub-category scatter ─────────────────────────────────────────────────
st.markdown("---")
col_l, col_r = st.columns(2)
with col_l:
    st.plotly_chart(discount_category_box(filtered), use_container_width=True)
with col_r:
    st.subheader("Sub-Category Discount vs Margin")
    sub = subcategory_kpis(filtered)
    fig_sub = px.scatter(sub, x="Avg_Discount", y="Profit_Margin",
        size="Sales", color="Category", text="Sub-Category",
        color_discrete_map=CATEGORY_COLORS,
        labels={"Avg_Discount":"Avg Discount","Profit_Margin":"Profit Margin"})
    fig_sub.add_hline(y=0, line_color="#DC2626", line_dash="dash")
    fig_sub.update_xaxes(tickformat=".0%")
    fig_sub.update_yaxes(tickformat=".0%")
    fig_sub.update_traces(textposition="top center", textfont_size=9)
    fig_sub.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=40,r=20,t=50,b=40),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1))
    fig_sub.update_xaxes(showgrid=False)
    fig_sub.update_yaxes(gridcolor="#E2E8F0")
    st.plotly_chart(fig_sub, use_container_width=True)

# ── Discount over time ─────────────────────────────────────────────────────────
st.markdown("---")
st.subheader("Average Discount Rate Over Time")
disc_trend = (
    filtered.groupby("YearMonth")
    .agg(Avg_Discount=("Discount","mean"))
    .reset_index().sort_values("YearMonth")
)
fig_dt = go.Figure()
fig_dt.add_trace(go.Scatter(x=disc_trend["YearMonth"], y=disc_trend["Avg_Discount"]*100,
    mode="lines+markers", name="Avg Discount %", line=dict(color="#D97706", width=2)))
fig_dt.add_hline(y=HIGH_DISCOUNT_THRESHOLD*100, line_color="#DC2626", line_dash="dash",
    annotation_text=f"{HIGH_DISCOUNT_THRESHOLD*100:.0f}% Risk Threshold")
fig_dt.update_yaxes(ticksuffix="%")
fig_dt.update_layout(yaxis_title="Average Discount (%)",
    paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
    margin=dict(l=40,r=20,t=50,b=40))
fig_dt.update_xaxes(showgrid=False)
fig_dt.update_yaxes(gridcolor="#E2E8F0")
st.plotly_chart(fig_dt, use_container_width=True)

# ── Revenue at risk by category ────────────────────────────────────────────────
st.markdown("---")
st.subheader(f"Revenue at Risk by Category (Discount > {HIGH_DISCOUNT_THRESHOLD*100:.0f}%)")
risk = (
    filtered[filtered["Discount"] > HIGH_DISCOUNT_THRESHOLD]
    .groupby("Category")
    .agg(Revenue_at_Risk=("Sales","sum"), Loss=("Profit","sum"))
    .reset_index()
)
fig_risk = px.bar(risk, x="Category", y="Revenue_at_Risk",
    color="Category", color_discrete_map=CATEGORY_COLORS,
    text=risk["Revenue_at_Risk"].apply(lambda v: f"${v:,.0f}"),
    labels={"Revenue_at_Risk":"Revenue at Risk ($)"})
fig_risk.update_traces(textposition="outside")
fig_risk.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
    showlegend=False, margin=dict(l=40,r=20,t=50,b=40))
fig_risk.update_xaxes(showgrid=False)
fig_risk.update_yaxes(gridcolor="#E2E8F0")
st.plotly_chart(fig_risk, use_container_width=True)
